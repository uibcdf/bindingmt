"""Replay a joint motion and a known relative displacement on the original 1TCD."""

import argparse
import json
from hashlib import sha256
from pathlib import Path

import molsysmt as msm
import numpy as np
import pyunitwizard as puw

import bindingmt as bmt

_SHA256 = '40af13f83cd32034e99d52219513ae8def863a03fc7e82621c3d9edba79be9dd'


def review(path, track_attribution=False):
    assert sha256(path.read_bytes()).hexdigest() == _SHA256
    source = msm.extract(msm.h5msm.read(str(path)), selection='atom_type != "H"')
    assert msm.get(source, n_atoms=True) == 3850
    centers = [
        puw.get_value(
            msm.structure.get_center(
                source, selection=f'chain_index == {i}', parallel=False, num_threads=1
            ),
            to_unit='nm',
        ).reshape(3)
        for i in (0, 1)
    ]
    direction = centers[1] - centers[0]
    shift = 0.1 * direction / np.linalg.norm(direction)
    moved = msm.structure.translate(
        source,
        selection='chain_index == 1',
        translation=puw.quantity(shift.reshape(1, 1, 3), 'nm'),
    )
    turned = msm.structure.rotate(
        source, rotation=np.array([[0.0, -1.0, 0.0], [1.0, 0.0, 0.0], [0.0, 0.0, 1.0]])
    )
    joint = msm.structure.translate(
        turned, translation=puw.quantity(np.array([[[0.3, -0.4, 0.5]]]), 'nm')
    )
    report = bmt.measure_interface_changes(
        {
            name: dict(molecular_system=system)
            for name, system in [
                ('displaced', moved),
                ('1TCD', source),
                ('joint', joint),
            ]
        },
        reference_id='1TCD',
        same_axis_chain_ids=['A', 'B'],
        cutoff='5 angstrom',
        probe_radius='1.4 angstrom',
        n_sphere_points=240,
        max_dense_pairs=5_000_000,
        max_surface_evaluations=6_400_000_000,
        track_attribution=track_attribution,
    )
    if track_attribution:
        assert report['ackredit']['status'] == 'tracked'
        assert len(report['ackredit']['attribution']['uses']) == 3
    assert report == json.loads(json.dumps(report, allow_nan=False))
    pairs = report['reference_group_pairs']
    assert len(pairs) == 116
    rows = report['measurements']
    comparison = report['comparison']['models']
    assert comparison['joint']['contacts']['pairs'] == pairs
    diff = comparison['displaced']['vs_reference']
    assert [len(diff[k]) for k in ('shared', 'lost', 'gained')] == [92, 24, 3]
    assert [len(side['group_indices']) for side in report['region'].values()] == [
        36,
        35,
    ]
    for observable in ('distance_ids', 'surface_delta_ids'):
        assert report['coverage'][observable] == report['coverage']['model_ids']
    for key in ('joint', 'displaced'):
        rmsd = comparison[key]['orientation']['B_after_fit_A']['rmsd_nm']
        np.testing.assert_allclose(rmsd, 0 if key == 'joint' else 0.1, atol=1e-10)
        assert len(rows[key]['distances']['minimum']['values']) == len(pairs)
    np.testing.assert_allclose(
        rows['joint']['distances']['delta']['values'], 0, atol=1e-10
    )
    for record in rows['joint']['surface']['delta'].values():
        np.testing.assert_allclose(record['values'], 0, atol=1e-10)
    delta = rows['displaced']['surface']['delta']
    assert delta['mean_side']['values'] < 0
    # The reference pair axis survives even when the contact disappears.
    minima = rows['displaced']['distances']['minimum']['values']
    lost = {tuple(pair) for pair in diff['lost']}
    assert all(
        value > 0.5
        for pair, value in zip(pairs, minima, strict=True)
        if tuple(pair) in lost
    )
    assert (
        max(abs(x) for x in rows['displaced']['distances']['delta']['values'])
        <= 0.1 + 1e-10
    )
    assert all(
        sum(delta[f'region_combined_area_{role}']['values']) > 0 for role in 'AB'
    )
    print('versions', report['method']['producer'], 'translation_nm', shift.tolist())
    print(
        'region_groups',
        [len(side['group_indices']) for side in report['region'].values()],
    )
    for key, row in rows.items():
        diff = comparison[key]['vs_reference']
        values = row['surface']['values']
        print(
            key,
            'shared/lost/gained',
            [len(diff[k]) for k in ('shared', 'lost', 'gained')],
            'mean_side_nm2',
            values['mean_side']['values'],
            'region_combined_nm2',
            [sum(values[f'region_combined_area_{role}']['values']) for role in 'AB'],
            'mean_distance_change_nm',
            np.mean(row['distances']['delta']['values']),
        )
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('--track-attribution', action='store_true')
    output = parser.add_mutually_exclusive_group()
    output.add_argument('--save', type=Path)
    output.add_argument('--check', type=Path)
    args = parser.parse_args()
    result = review(args.source, args.track_attribution)
    if args.save:
        with args.save.open('x', encoding='utf-8') as stream:
            json.dump(result, stream, sort_keys=True, allow_nan=False)
    if args.check:
        assert result == json.loads(args.check.read_text(encoding='utf-8'))
        print('Full report reproduced', sha256(args.check.read_bytes()).hexdigest())
