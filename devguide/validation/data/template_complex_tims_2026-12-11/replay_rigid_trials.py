"""Replay a finite subset of the TIMs 1MO0 trial grid and two controls."""

import argparse
import json
from hashlib import sha256
from pathlib import Path
from tarfile import open as open_tar
from tempfile import TemporaryDirectory

import molsysmt as msm
import numpy as np
import pyunitwizard as puw

import bindingmt as bmt

_ARCHIVE = '941fc40019b51a6c2cd7504d309a0d4ec9c6550a0aff96a21a9ee2d68153ee71'


def load(path, key):
    if sha256(path.read_bytes()).hexdigest() != _ARCHIVE:
        raise ValueError('Expected the TIMs homodimer control archive.')
    with TemporaryDirectory() as tmp, open_tar(path) as data:
        target = Path(tmp) / '1MO0.h5msm'
        target.write_bytes(data.extractfile(f'./run/{key}/1MO0.h5msm').read())
        return msm.h5msm.read(str(target)), sha256(target.read_bytes()).hexdigest()


def pairs(system, a, b, threshold, axis):
    (result,) = msm.structure.get_contacts(
        system,
        selection=a,
        selection_2=b,
        threshold=threshold,
        output_type='sorted pairs',
        output_indices=axis,
        pbc=False,
        cell_list=True,
        use_gpu=False,
        parallel=False,
        num_threads=1,
    )
    return [list(map(int, p)) for p in result]


def center(system, selection):
    c = msm.structure.get_center(
        system, selection=selection, parallel=False, num_threads=1
    )
    return puw.get_value(c, to_unit='nm').reshape(3)


def grid(system, a, b):
    atoms = pairs(system, a, b, '5 angstrom', 'atom')
    pivot = center(system, np.unique(atoms))
    ab = center(system, b) - center(system, a)
    axes = {'AB': ab / np.linalg.norm(ab), **dict(zip('XYZ', np.eye(3), strict=True))}
    plan = [('AB', 0, 0)]
    plan.extend(('AB', 40, i) for i in range(21))
    plan.extend(
        [
            ('X', -10, 0),
            ('Y', 25, 4),
            ('Z', -75, 9),
            ('AB', -120, 0),
            ('X', 180, 20),
            ('AB', 0, 200),
        ]
    )
    return [
        dict(
            trial_id=f'{axis}/{angle}/{i * 50}pm',
            rotation=msm.structure.get_rotation_matrix_from_axis_angle(
                axes[axis], f'{angle} degrees'
            ),
            rotation_center=puw.quantity(pivot, 'nm'),
            translation=puw.quantity(i * 0.05 * axes['AB'], 'nm'),
        )
        for axis, angle, i in plan
    ]


def check(system, a, b, trials, report):
    assert report['status'] == 'evaluated' and report['n_evaluated'] == len(trials)
    for trial, row in zip(trials, report['trials'], strict=True):
        # Independent, single-structure MolSysMT operations on the source.
        candidate = msm.structure.rotate(
            system,
            selection=b,
            rotation=trial['rotation'],
            rotation_center=trial['rotation_center'].reshape(1, 1, 3),
        )
        msm.structure.translate(
            candidate,
            selection=b,
            translation=trial['translation'].reshape(1, 1, 3),
            in_place=True,
        )
        assert row['trial_id'] == trial['trial_id']
        expected = pairs(candidate, a, b, '5 angstrom', 'group')
        assert row['group_pairs'] == expected and row['n_group_pairs'] == len(expected)
        assert row['n_short_atom_pairs'] == len(
            pairs(candidate, a, b, '1.8 angstrom', 'atom')
        )
    for index in (0, 9, -1):
        copy = bmt.replay_rigid_body_trial(
            system, report=report, trial_id=trials[index]['trial_id']
        )
        assert (
            pairs(copy, a, b, '5 angstrom', 'group')
            == report['trials'][index]['group_pairs']
        )
    assert report['trials'][-1]['group_pairs'] == []
    assert any(row['n_short_atom_pairs'] for row in report['trials'])


def main():
    if not __debug__:
        raise RuntimeError('Enable Python assertions.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    parser.add_argument('accession', choices=['P04789', 'P52270', 'P60174'])
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    system, digest = load(args.archive, args.accession)
    assert list(msm.get(system, element='chain', chain_id=True)) == ['A', 'B']
    assert not len(msm.select(system, selection='atom_type in ["H","D","T"]'))
    a, b = [msm.select(system, selection=f'chain_index=={i}') for i in (0, 1)]
    trials = grid(system, a, b)
    report = bmt.screen_rigid_body_trials(
        system,
        source_id=f'{args.accession}/1MO0/{digest}',
        fixed_chain_index=0,
        mobile_chain_index=1,
        trials=trials,
        cutoff='5 angstrom',
        short_cutoff='1.8 angstrom',
        max_trials=len(trials),
        batch_size=4,
        max_dense_pairs=20_000_000,
    )
    report = json.loads(json.dumps(report, allow_nan=False))
    check(system, a, b, trials, report)
    rows = report['trials']
    print(args.accession, digest, report['software'])
    print(report['content_sha256'])
    print(
        'trials, identity groups, identity short, empty trials, trials with short pairs'
    )
    print(
        len(rows),
        rows[0]['n_group_pairs'],
        rows[0]['n_short_atom_pairs'],
        sum(not r['n_group_pairs'] for r in rows),
        sum(bool(r['n_short_atom_pairs']) for r in rows),
    )
    if args.output:
        with args.output.open('x', encoding='utf-8') as stream:
            json.dump(report, stream, allow_nan=False)


if __name__ == '__main__':
    main()
