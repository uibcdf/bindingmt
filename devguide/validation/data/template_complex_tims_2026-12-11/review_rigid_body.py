"""Reproduce and reopen one local rigid-body screen with its complete report."""

import argparse
import json
from pathlib import Path

import molsysmt as msm
import numpy as np
from replay import _coordinates, _heavy, _verify
from review_interfaces import _CASES, read_models
from review_reference import _NON_TIM

import bindingmt as bmt

_EXPECTED = {'A0A1I7VC25': (28, 86), 'E0SA87': (33, 103), '1ycr': (27, 46)}


def _input(case, archive):
    if case != '1ycr':
        return read_models(archive)[case], f'{case}-{_CASES[case]}'
    path = Path(msm.__file__).parent / 'data/pdb/1ycr.pdb'
    _verify(path.read_bytes(), _NON_TIM, path)
    reference = _heavy(path)
    model = msm.structure.translate(
        reference,
        selection='chain_index==1',
        translation=bmt.pyunitwizard.quantity(np.array([[[0.1, -0.2, 0.0]]]), 'nm'),
    )
    return model, '1YCR-B-translated'


def _check_reopened(original, pose, report, row):
    xyz = _coordinates(pose)
    fixed, mobile = (item['atom_indices'] for item in report['occurrences'])
    for element in ('atom', 'group', 'chain'):
        axis = msm.select(pose, element=element, selection='all')
        np.testing.assert_array_equal(report[element + '_map'], axis)
    for occurrence in report['occurrences']:
        sel = f'chain_index == {occurrence["chain_index"]}'
        for element in ('atom', 'group'):
            axis = msm.select(pose, element=element, selection=sel)
            np.testing.assert_array_equal(occurrence[element + '_indices'], axis)
    np.testing.assert_array_equal(xyz[fixed], original[fixed])
    t = row['transform']
    c, rotation = t['rotation_center'], np.array(t['rotation'])
    np.testing.assert_allclose(rotation.T @ rotation, np.eye(3), rtol=0, atol=1e-12)
    assert abs(np.linalg.det(rotation) - 1) < 1e-12
    expected = (original[mobile] - c) @ rotation.T + c + t['translation']
    np.testing.assert_allclose(xyz[mobile], expected, rtol=0, atol=1e-10)

    # All three inputs are heavy-only. Check all pairs on the reopened axes.
    a, b = 'chain_index == 0', 'chain_index == 1'
    check = msm.structure.get_steric_overlaps(
        pose,
        a,
        b,
        include_hydrogens=False,
        overlap_threshold='0.4 angstrom',
        exclude_bonded_within=3,
        max_witnesses=0,
    )
    assert check['status'] == 'evaluated'
    for key in ('n_overlaps', 'max_overlap_nm', 'n_pairs_evaluated'):
        assert row['contacts'][key] == check[key]
    (pairs,) = msm.structure.get_contacts(
        pose,
        selection=a,
        selection_2=b,
        threshold='5 angstrom',
        pbc=False,
        output_type='pairs',
        output_indices='group',
        cell_list=False,
        parallel=False,
        num_threads=1,
        use_gpu=False,
    )
    current = set(map(tuple, pairs))
    baseline = set(map(tuple, report['baseline']['group_pairs']))
    assert set(map(tuple, row['contacts']['group_pairs'])) == current
    retained = len(current & baseline)
    assert row['retention'] == dict(
        numerator=retained, denominator=len(baseline), value=retained / len(baseline)
    )
    assert row['retention']['value'] >= report['min_contact_retention']
    return float(np.max(np.abs(xyz[mobile] - expected)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case', choices=_EXPECTED)
    parser.add_argument('output', type=Path)
    parser.add_argument('--archive', type=Path)
    args = parser.parse_args()
    if args.case != '1ycr' and not args.archive:
        parser.error('Supply the TIMs review archive with --archive.')
    model, source_id = _input(args.case, args.archive)
    before = _coordinates(model).copy()
    result = bmt.sample_rigid_body_poses(
        model,
        source_id=source_id,
        fixed_chain_index=0,
        mobile_chain_index=1,
        move_existing=True,
        max_translation='0.05 nm',
        max_rotation='2 degree',
        rotation_center='mobile_heavy_centroid',
        min_contact_retention=0.8,
        max_dense_pairs=5_000_000,
        return_report=True,
    )
    np.testing.assert_array_equal(_coordinates(model), before)
    target = args.output / args.case
    target.mkdir(parents=True)
    path = target / 'report.json'
    path.write_text(json.dumps(result['report'], allow_nan=False, indent=2) + '\n')
    report = json.loads(path.read_text())
    assert report == result['report'] and report['status'] == 'evaluated'
    assert report['budget_exhausted'] and report['attempts'] == 12
    baseline = report['baseline']
    assert (baseline['n_overlaps'], len(baseline['group_pairs'])) == _EXPECTED[
        args.case
    ]
    print(
        source_id, report['software'], _EXPECTED[args.case], baseline['max_overlap_nm']
    )
    assert report['candidates']
    for pose, row in zip(
        result['molecular_systems'], report['candidates'], strict=True
    ):
        path = target / f'attempt-{row["attempt"]}.h5msm'
        msm.h5msm.write(pose, str(path), format_version='1.0')
        restored = msm.h5msm.read(str(path))
        np.testing.assert_array_equal(_coordinates(restored), _coordinates(pose))
        error = _check_reopened(before, restored, report, row)
        print(
            row['attempt'],
            row['contacts']['n_overlaps'],
            row['contacts']['max_overlap_nm'],
            row['retention'],
            error,
            flush=True,
        )


if __name__ == '__main__':
    main()
