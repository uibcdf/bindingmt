"""Check the #110 matched controls and reduce the paired orientation panels offline."""

import argparse
import json
import math
from hashlib import sha256
from pathlib import Path

_PROFILES = ('wrapper', 'cpp5', 'cpp15', 'cpp30')
_FIELDS = ('sc', 'trimmed_area_angstrom2', 'median_distance_angstrom')
_PANELS = {
    '1ycr': (
        ('original', 'quarter_z', 'quarter_x', 'tilt_y', 'oblique'),
        ('native', 'small', 'large'),
    ),
    '1tcd': (('original', 'quarter_z'), ('1TCD/1', '1TCD/0', '1TCD/2')),
}


def _values(case):
    assert [c['settings']['dots_per_angstrom2'] for c in case['rosetta']] == [5, 15, 30]
    assert case['wrapper']['reported_atoms'] == case['submitted_atoms']
    for run in case['rosetta']:
        assert [side['atoms'] for side in run['partners']] == case['submitted_atoms']
        assert all(0 < side['trimmed_dots'] <= side['dots'] for side in run['partners'])
        for k in _FIELDS:
            total = sum(side[k] for side in run['partners'])
            if k != 'trimmed_area_angstrom2':
                total /= 2
            assert math.isclose(total, run[k], rel_tol=1.0e-6)
    values = [case['wrapper'], *case['rosetta']]
    for row in values:
        assert row['status'] == 'evaluated'
        assert all(math.isfinite(row[k]) for k in _FIELDS)
        assert (
            row['trimmed_area_angstrom2'] > 0 and row['median_distance_angstrom'] >= 0
        )
    return dict(zip(_PROFILES, values, strict=True))


def _range(values):
    return dict(
        values=values,
        minimum=min(values),
        maximum=max(values),
        span=max(values) - min(values),
        sign_reversal=min(values) < -1.0e-12 and max(values) > 1.0e-12,
    )


def _controls(measures):
    native = _values(measures['native'])
    exchanged = _values(measures['exchanged'])
    shifted = _values(measures['translation'])
    assert measures['exchanged']['order'] == 'BA'
    for name, profile in native.items():
        assert all(
            math.isclose(profile[k], exchanged[name][k], abs_tol=1.0e-12, rel_tol=0)
            for k in _FIELDS
        )
        if name != 'wrapper':
            assert profile['partners'] == exchanged[name]['partners'][::-1]
    separate = measures['separated']
    assert separate['no_pairs_within_08nm'] and separate['steric_overlaps_004nm'] == 0
    assert separate['wrapper']['status'] == 'provider_error'
    assert len(separate['rosetta']) == 3 and all(
        r['status'] == 'empty_patch' and r['dot_counts'] == [0, 0]
        for r in separate['rosetta']
    )
    overlap = measures['overlap']
    assert overlap['steric_overlaps_004nm'] > 0
    return dict(
        exchange_agreed=True,
        translation_delta_sc={k: shifted[k]['sc'] - v['sc'] for k, v in native.items()},
        overlap_sc={k: v['sc'] for k, v in _values(overlap).items()},
        separated_wrapper=separate['wrapper'],
        separated_cpp='empty_patch',
    )


def summarize(folder):
    reports = {}
    for path in sorted(folder.glob('1*.json')):
        reports[path.name] = json.loads(path.read_bytes())
    result = dict(
        inputs={
            name: sha256((folder / name).read_bytes()).hexdigest() for name in reports
        }
    )
    result['versions'] = reports['1ycr-original.json']['versions']
    rotations = {}
    for source, (orientations, poses) in _PANELS.items():
        runs = []
        common = None
        for label in orientations:
            raw = {}
            for frame in [''] if source == '1ycr' else ['-1', '-0', '-2']:
                record = reports.pop(f'{source}-{label}{frame}.json')
                assert (record['source'], record['orientation']) == (source, label)
                assert record['versions'] == result['versions']
                assert (
                    rotations.setdefault(label, record['rotation'])
                    == record['rotation']
                )
                assert (
                    record['chemical_state_index'] == 0
                    and record['hydrogens'] == 'excluded'
                )
                axes = (
                    record['axes'],
                    record['rosetta_radii_angstrom_AB'],
                    record['series_manifest_sha256'],
                    record['source_pdb_sha256'],
                )
                if common is None:
                    common = axes
                assert axes == common
                if frame:
                    assert list(record['measurements']) == ['1TCD/' + frame[1]]
                raw.update(record['measurements'])
            if source == '1ycr' and label == 'original':
                result['controls'] = _controls(raw)
            assert all(raw[k]['order'] == 'AB' for k in poses)
            runs.append({k: _values(raw[k]) for k in poses})
            for k in poses:
                case = raw[k]
                assert case['submitted_atoms'] == [
                    len(common[0][role]['atom_index']) for role in 'AB'
                ]
                if label == 'original':
                    result.setdefault('overlaps', {})[k] = case['steric_overlaps_004nm']
                assert result['overlaps'][k] == case['steric_overlaps_004nm']
        baseline = poses[0]
        result[source] = dict(
            orientations=orientations,
            density_delta_sc={
                pose: {
                    label: _range(
                        [
                            run[pose][key]['sc'] - run[baseline][key]['sc']
                            for key in _PROFILES[1:]
                        ]
                    )
                    for label, run in zip(orientations, runs, strict=True)
                }
                for pose in poses[1:]
            },
            scores={
                pose: {
                    key: _range([run[pose][key]['sc'] for run in runs])
                    for key in _PROFILES
                }
                for pose in poses
            },
            delta_sc={
                pose: {
                    key: _range(
                        [
                            run[pose][key]['sc'] - run[baseline][key]['sc']
                            for run in runs
                        ]
                    )
                    for key in _PROFILES
                }
                for pose in poses[1:]
            },
            max_abs_wrapper_minus_cpp15={
                k: max(
                    abs(run[p]['wrapper'][k] - run[p]['cpp15'][k])
                    for run in runs
                    for p in poses
                )
                for k in _FIELDS
            },
        )
        if source == '1tcd':
            # The protocol also needs to know if a ranking of the two
            # proposals survives a change in the external coordinate frame.
            result[source]['frame_2_minus_frame_0_sc'] = {
                key: _range(
                    [r['1TCD/2'][key]['sc'] - r['1TCD/0'][key]['sc'] for r in runs]
                )
                for key in _PROFILES
            }
    assert len({json.dumps(r) for r in rotations.values()}) == len(rotations)
    assert not reports
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError(
            'Run without Python optimization so that all checks execute.'
        )
    print(json.dumps(summarize(args.folder), indent=2, sort_keys=True, allow_nan=False))
