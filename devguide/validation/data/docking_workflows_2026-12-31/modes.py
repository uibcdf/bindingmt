"""Inspect sensitivity of a two-ligand ordering without fitting a score model."""

import json
import sys
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import molsysmt as msm
import numpy as np
import pyunitwizard as puw
from scipy.special import logsumexp

import bindingmt as bmt

SOURCE = '44b295ff8915f9b89f3464017fb16a0decc2917b59be01cdd155db21a3bf50b2'
OLD = (
    Path(__file__).resolve().parent.parent
    / 'site_ensemble_181l/docking_comparison_2026-12-03'
)
LIGANDS = ('benzene', 'p-xylene')
CUTS = (0.5, 1.0, 2.0)
CAPS = (1, 2, 5)


def carrier(name, declared):
    rd = msm.convert(
        'smiles:' + declared.get('template_smiles', 'c1ccccc1'), to_form='rdkit.Mol'
    )
    template = msm.convert(rd, to_form='molsysmt.MolSys')
    if name == 'p-xylene':
        template = msm.permute_atoms(
            template, np.asarray(declared['template_indices_in_source_order'])
        )
    maps = msm.chemical_states.get_atom_correspondences(
        template, selection='all', reference_molecular_system=template
    )
    assert len(maps['atom_correspondences']) == (12 if name == 'benzene' else 4)
    return template


def pairwise(system, coords):
    system.structures = msm.native.Structures(
        coordinates=puw.quantity(coords, 'angstrom')
    )
    return msm.structure.get_pairwise_rmsd(
        system,
        selection='all',
        method='symmetry_corrected',
        parallel=False,
        num_threads=1,
    )['rmsd']


def compare(distances, scores, cut):
    clusters = msm.structure.get_distance_clusters(
        distances,
        cutoff_distance=puw.quantity(cut, 'angstrom'),
        method='complete_linkage',
    )
    labels = clusters['cluster_indices']
    positions = [
        min(np.flatnonzero(labels == i).tolist(), key=scores.__getitem__)
        for i in sorted(set(labels))
    ]
    best = min(scores)
    aggregate = best - float(logsumexp([best - scores[i] for i in positions]))
    return dict(positions=[p + 1 for p in positions], best=best, aggregate=aggregate)


def controls(template):
    c = np.array(
        [
            [1.4, 0.0, 0.0],
            [0.7, 1.2, 0.0],
            [-0.7, 1.2, 0.0],
            [-1.4, 0.0, 0.0],
            [-0.7, -1.2, 0.0],
            [0.7, -1.2, 0.0],
        ]
    )
    far = c + [0.0, 0.0, 3.0]
    d = pairwise(template, np.stack([c, c, c[::-1], far]))
    assert np.max(puw.get_value(d, to_unit='angstrom')[:3, :3]) < 1e-12
    for n in (1, 2, 3):
        assert compare(d[:n, :n], [-5.0] * n, 1.0) == dict(
            positions=[1], best=-5.0, aggregate=-5.0
        )
    equal = compare(d, [-5.0] * 4, 1.0)
    weak = compare(d, [-5.0, -5.0, -5.0, 2.0], 1.0)
    assert equal['positions'] == [1, 4] and np.isclose(
        equal['aggregate'], -5.0 - np.log(2.0)
    )
    assert 0.0 < -5.0 - weak['aggregate'] < 0.001
    assert equal['aggregate'] < -5.1 < -5.0
    return dict(equal=equal, weak=weak, cap_sensitive_competitor=-5.1)


def compute(f, spec):
    templates = {
        name: carrier(name, declared) for name, declared in spec['ligands'].items()
    }
    control = controls(templates['benzene'])
    rows = {}
    with ZipFile(f) as raw:
        for job in spec['jobs_in_execution_order']:
            name = job['ligand']
            key = job['occurrence_id'].split('/')[-1] + '-' + str(job['seed'])
            record = json.loads(raw.read('jobs/' + job['id'] + '.json'))
            assert record['job'] == job
            result = bmt.DockingResult.from_dict(record['result'])
            p = result.protocol_info['parameters']
            assert (
                p['seed'],
                p['scoring'],
                p['exhaustiveness'],
                p['n_poses'],
                p['energy_range']['value'],
            ) == (job['seed'], 'vina', 1, 5, 3.0)
            names = spec['ligands'][name].get(
                'source_atom_names', [f'C{i}' for i in range(1, 7)]
            )
            for pose in result:
                assert [
                    a['atom_name'] for a in pose.metadata['source_atom_keys']
                ] == names
            scores = [pose.scores['vina'] for pose in result]
            coords = np.stack(
                [puw.get_value(pose.coordinates, to_unit='angstrom') for pose in result]
            )
            distances = pairwise(templates[name], coords)
            result_rows = {}
            for cap in CAPS:
                for cut in CUTS:
                    result_rows[f'{cap}/{cut}'] = compare(
                        distances[:cap, :cap], scores[:cap], cut
                    )
            arm = rows.setdefault(key, {})
            assert name not in arm
            arm[name] = dict(
                id=job['id'], scores=scores, retained=len(result), reports=result_rows
            )
    assert (
        len(rows) == 14
        and sum(a['retained'] for r in rows.values() for a in r.values()) == 70
    )
    summary = {}
    for cap in CAPS:
        for cut in CUTS:
            key = f'{cap}/{cut}'

            def order(a, b):
                return 'tie' if abs(a - b) < 1e-12 else LIGANDS[int(a > b)]

            transitions = {}
            for pair, arms in rows.items():
                lhs, rhs = [arms[lig]['reports'][key] for lig in LIGANDS]
                before = order(lhs['best'], rhs['best'])
                after = order(lhs['aggregate'], rhs['aggregate'])
                transitions.setdefault(before + ' -> ' + after, []).append(pair)
            summary[key] = transitions
            print(key, {k: len(v) for k, v in transitions.items()})
    return dict(
        source=SOURCE,
        control=control,
        transitions=summary,
        short=sum(a['retained'] < 5 for r in rows.values() for a in r.values()),
        pairs=rows,
    )


def replay(study):
    assert sha256(study.read_bytes()).hexdigest() == SOURCE
    with TemporaryDirectory() as tmp:
        f = Path(tmp) / 'native.zip'
        with bmt.h5bdm.read(study) as archive:
            archive.extract_asset('native_runs', f)
        return compute(f, json.loads((OLD / 'prescription.json').read_bytes()))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep validation assertions enabled.')
    sys.modules['vina'] = None
    Path(sys.argv[2]).write_text(
        json.dumps(replay(Path(sys.argv[1])), indent=2, allow_nan=False) + '\n'
    )
