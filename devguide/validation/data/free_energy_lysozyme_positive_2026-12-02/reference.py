"""Check an externally prepared AMBER triplet on the original p-xylene frame."""

import json
import runpy
import sys
from hashlib import sha256
from math import fsum, isclose
from pathlib import Path

import openmm
import parmed
import pyunitwizard as puw

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / 'free_energy_lysozyme_2026-12-02'
ROLES = ('complex', 'receptor', 'ligand')


def check(value, expected, tolerance, label):
    if not isclose(value, expected, rel_tol=0, abs_tol=tolerance):
        raise ValueError(
            f'{label}: {value} differs from {expected} by more than {tolerance} kJ/mol.'
        )


def reference(inputs, sander_dir):
    oracle = runpy.run_path(str(ORIGINAL / 'openmm_reference.py'))
    amber = runpy.run_path(str(ORIGINAL / 'compare.py'))
    spec = json.loads((HERE / 'prescription.json').read_text())
    assert (
        sha256((ORIGINAL / 'openmm.json').read_bytes()).hexdigest()
        == spec['original_openmm_sha256']
    )
    limits = spec['absolute_tolerances_kJ_per_mol']
    hashes, parms = {}, {}
    for role in ROLES:
        topology, xyz = inputs / f'{role}.prmtop', inputs / f'{role}.inpcrd'
        hashes[role] = sha256(topology.read_bytes()).hexdigest()
        assert sha256(xyz.read_bytes()).hexdigest() == spec['coordinates_sha256'][role]
        parms[role] = parmed.load_file(str(topology), xyz=str(xyz))
    assert hashes['complex'] == spec['complex_prmtop_sha256']
    mapped = json.loads((ORIGINAL / 'prescription.json').read_text())[
        'roles_in_complex_order'
    ]
    n_receptor = oracle['verify_partition'](parms, mapped)
    for role, (first, last) in mapped.items():
        changed = oracle['changed_torsions'](parms['complex'], parms[role], first, last)
        if any(changed.values()):
            raise ValueError(f'{role} has changed intrapartner torsions: {changed}')
    pair = oracle['cross_pair_energies'](parms['complex'], n_receptor)
    rows, forces, amber_rows, printed = {}, {}, {}, {}
    for role in ROLES:
        rows[role], forces[role] = oracle['openmm_energies'](
            inputs / f'{role}.prmtop', inputs / f'{role}.inpcrd'
        )
        for term, value in rows[role].items():
            check(
                value,
                spec['expected_by_role'][role][term],
                limits['openmm_reference_replay_role'],
                f'{role} {term}',
            )
        terms = printed[role] = amber['sander_terms'](sander_dir / f'{role}.out')
        amber_rows[role] = {
            'mm': amber['kj'](fsum(terms[k] for k in amber['MM_TERMS'])),
            'polar_gb': amber['kj'](terms['EGB']),
        }
        for term, value in amber_rows[role].items():
            check(
                value,
                rows[role][term],
                limits['sander_mm_and_polar_each_role'],
                f'sander {role} {term}',
            )
    delta = {
        k: fsum((rows['complex'][k], -rows['receptor'][k], -rows['ligand'][k]))
        for k in rows['complex']
    }
    for term, value in spec['expected_difference'].items():
        check(
            delta[term],
            value,
            limits['openmm_reference_replay_difference'],
            f'difference {term}',
        )
    check(
        delta['mm'], pair['mm'], limits['cross_pair_sum_delta_mm'], 'cross-partner MM'
    )
    amber_delta = {
        term: amber['delta'](amber_rows, term) for term in amber_rows['complex']
    }
    for term, value in amber_delta.items():
        check(
            value,
            delta[term],
            limits['sander_mm_and_polar_each_difference'],
            f'sander difference {term}',
        )
    return {
        'case': spec['case'],
        'structure_index': 0,
        'unit': 'kJ/mol',
        'topology_sha256': hashes,
        'coordinates_sha256': spec['coordinates_sha256'],
        'openmm': openmm.version.full_version,
        'platform': 'Reference',
        'parmed': parmed.__version__,
        'prescription_sha256': sha256(
            (HERE / 'prescription.json').read_bytes()
        ).hexdigest(),
        'sander_input_sha256': sha256(
            (ORIGINAL / 'sander.in').read_bytes()
        ).hexdigest(),
        'roles': rows,
        'forces': forces,
        'difference': delta,
        'independent_cross_pairs': pair,
        'mm_minus_pair_sum': delta['mm'] - pair['mm'],
        'sander_printed_kcal_per_mol': printed,
        'sander_kJ_per_mol': amber_rows,
        'sander_difference_kJ_per_mol': amber_delta,
    }


if __name__ == '__main__':
    directory, sander_directory, output = map(Path, sys.argv[1:])
    with puw.context(
        default_form='pint', default_parser='pint', standard_units=['nm', 'ps']
    ):
        record = reference(directory, sander_directory)
    with output.open('x') as stream:
        stream.write(json.dumps(record, indent=2, allow_nan=False) + '\n')
