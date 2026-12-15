"""Paired OpenMM Reference query-cost probe for the frozen p-xylene control."""

import json
import sys
from hashlib import sha256
from importlib.metadata import version
from math import fsum, isclose, isfinite
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter
from zipfile import ZipFile

import molsysmt as msm
import openmm

from bindingmt.free_energy._preparation import ROLES, admit_amber_models

TERMS = ('mm', 'gbsa', 'total')
ORDER = [3, 0, 2, 1]
ARCHIVES = {
    'positive': '4eb20c74b158587f86264d52338f933a5b80e9bd320f67abd69c1eb9c21eb462',
    'relaxation': '13e6694a0e5a73ad086b7744608d850ea42775f5486db7a38416efc404784725',
}


def unpack(root):
    data = Path(__file__).resolve().parents[1]
    for name, digest in ARCHIVES.items():
        path = data / f'free_energy_lysozyme_{name}_2026-12-02' / f'{name}.zip'
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(path)
        with ZipFile(path) as archive:
            files = (
                [f'{role}.prmtop' for role in ROLES]
                if name == 'positive'
                else ['preparation.json', 'series.h5msm', 'reference-frames.json']
            )
            for item in files:
                archive.extract(item, root)


def kj(quantity):
    return msm.pyunitwizard.get_value(quantity, to_unit='kJ/mol', value_type=float)


def measure(carrier, model, role):
    report = model['report']
    names = {force['index']: force['name'] for force in report['forces']}
    mm, gb = report['mm_groups'], report['gbsa_group']
    if (
        len(set(names.values())) != len(report['forces'])
        or len(names) != len(mm) + 1
        or set(names) != {*mm, gb}
    ):
        raise ValueError('The control requires a complete, disjoint force partition.')
    context = msm.convert(
        model['system'], to_form='openmm.Context', platform='Reference'
    )
    query = msm.molecular_mechanics.get_potential_energy

    def read(route):
        start = perf_counter()
        if route == 'decomposed':
            pieces = {
                key: kj(val) for key, val in query(context, decomposition=True).items()
            }
            if set(pieces) != set(names.values()):
                raise ValueError('Unexpected force inventory.')
            mechanical = fsum(pieces[names[g]] for g in mm)
            solvation = pieces[names[gb]]
        else:
            mechanical = kj(query(context, force_groups=mm))
            solvation = kj(query(context, force_groups=[gb]))
        total = kj(query(context))
        seconds = perf_counter() - start
        if not isfinite(total) or not isclose(
            fsum([mechanical, solvation]), total, rel_tol=1e-12, abs_tol=1e-8
        ):
            raise ValueError('Failed internal closure.')
        return dict(zip(TERMS, (mechanical, solvation, total), strict=True)), seconds

    routes = ['decomposed', 'grouped']
    for i, frame in enumerate(ORDER):
        xyz = msm.get(
            carrier,
            element='atom',
            selection=model['atom_map']['output_to_source_atom_indices'],
            structure_indices=[frame],
            coordinates=True,
        )
        msm.set(context, element='atom', coordinates=xyz)
        if i == 0:
            for route in routes:
                read(route)
        for repeat in range(2):
            for route in routes if (i + repeat) % 2 == 0 else routes[::-1]:
                terms, seconds = read(route)
                yield dict(
                    role=role,
                    frame=frame,
                    repeat=repeat,
                    route=route,
                    seconds=seconds,
                    terms=terms,
                )


def signed(rows, term):
    return fsum([rows['complex'][term], -rows['receptor'][term], -rows['ligand'][term]])


def run(root):
    unpack(root)
    golden = json.loads((root / 'reference-frames.json').read_bytes())
    reference = {s['structure_index']: s['roles'] for s in golden['structures']}
    _, carrier, models, _ = admit_amber_models(
        root / 'series.h5msm',
        {role: root / f'{role}.prmtop' for role in ROLES},
        json.loads((root / 'preparation.json').read_bytes()),
        ORDER,
    )
    rows = [row for role in ROLES for row in measure(carrier, models[role], role)]
    summary = {}
    for route in ('decomposed', 'grouped'):
        timed = [r for r in rows if r['route'] == route]
        errors, differences = [], []
        for repeat in range(2):
            for frame in ORDER:
                observed = {
                    r['role']: r['terms']
                    for r in timed
                    if r['frame'] == frame and r['repeat'] == repeat
                }
                for term in TERMS:
                    errors.extend(
                        abs(observed[role][term] - reference[frame][role][term])
                        for role in ROLES
                    )
                    differences.append(
                        abs(signed(observed, term) - signed(reference[frame], term))
                    )
        if max(errors + differences) > 1e-6:
            raise ValueError('Disagreement with archived Reference energies.')
        summary[route] = {
            'seconds_per_pass': [
                fsum(r['seconds'] for r in timed if r['repeat'] == i) for i in range(2)
            ],
            'max_role_error': max(errors),
            'max_signed_error': max(differences),
        }
    return {
        'archives': ARCHIVES,
        'bindingmt': version('bindingmt'),
        'molsysmt': version('molsysmt'),
        'openmm': openmm.version.full_version,
        'platform': 'Reference',
        'unit': 'kJ/mol',
        'forces': {role: models[role]['report']['forces'] for role in ROLES},
        'summary': summary,
        'rows': rows,
    }


if __name__ == '__main__':
    with TemporaryDirectory() as directory:
        report = run(Path(directory))
    with Path(sys.argv[1]).open('x') as stream:
        json.dump(report, stream, allow_nan=False, indent=2)
        stream.write('\n')
    print(json.dumps(report['summary']))
