"""Summarize observed frame sensitivity and an independent equal-sphere control."""

import argparse
import json
from pathlib import Path

import molsysmt as msm
import numpy as np
import pyunitwizard as puw
from molsysmt.native import MolSys, Structures
from review_burial_sampling import _DENSITIES, _MANIFEST, _ROTATIONS, _sasa


def _analytic():
    # Two equal expanded spheres. For 0 < d < 2R each loses a cap of
    # height R-d/2. Above 2R the partners occlude no surface.
    separations = np.array([0.36, 0.37, 0.70])
    system = MolSys(n_atoms=2, n_groups=2)
    msm.set(system, element='atom', atom_type=['C', 'C'], group_index=[0, 1])
    xyz = np.zeros((3, 2, 3))
    xyz[:, 1, 2] = separations
    system.structures = Structures(coordinates=puw.quantity(xyz, 'nm'))
    radii = puw.get_value(
        msm.physchem.get_atomic_radius(system, definition='vdw'), to_unit='nm'
    )
    radius = float(radii[0]) + 0.14
    assert radii[0] == radii[1] and separations[1] < 2 * radius < separations[2]
    exact = 2 * np.pi * radius * np.maximum(radius - separations / 2, 0)
    samples = {}
    for label, rotation in _ROTATIONS.items():
        rotated = msm.structure.rotate(system, rotation=rotation)
        a, b = [msm.extract(rotated, selection=[i]) for i in (0, 1)]
        samples[label] = []
        for n in _DENSITIES:
            lost = (
                _sasa(a, n)[:, 0] + _sasa(b, n)[:, 0] - _sasa(rotated, n).sum(axis=1)
            ) / 2
            assert abs(lost[2]) < 1.0e-12
            samples[label].append(
                dict(
                    n_sphere_points=n,
                    mean_side_nm2=lost.tolist(),
                    error_nm2=(lost - exact).tolist(),
                    delta_error_nm2=float((lost[1] - lost[0]) - (exact[1] - exact[0])),
                )
            )
    return dict(
        radius_nm=radius,
        separations_nm=separations.tolist(),
        exact_mean_side_nm2=exact.tolist(),
        observations=samples,
    )


_ZERO_NM2 = 1.0e-12


def _reversals(values):
    return int(
        ((values.min(axis=0) < -_ZERO_NM2) & (values.max(axis=0) > _ZERO_NM2)).sum()
    )


def _stats(delta):
    return dict(
        minimum_nm2=float(delta.min()),
        maximum_nm2=float(delta.max()),
        span_nm2=float(np.ptp(delta)),
    )


def summarize(folder):
    series = [json.loads((folder / f'{name}.json').read_text()) for name in _ROTATIONS]
    original = series[0]
    for name, report in zip(_ROTATIONS, series, strict=True):
        assert (
            report['orientation'] == name
            and report['rotation'] == _ROTATIONS[name].tolist()
        )
        assert report['manifest_sha256'] == _MANIFEST
        assert report['area_unit'] == 'nm**2' and report['probe_radius_nm'] == 0.14
        for field in (
            'group_indices',
            'frame_ids',
            'reference_index',
            'molsysmt_version',
        ):
            assert report[field] == original[field]
        assert [x['n_sphere_points'] for x in report['observations']] == list(
            _DENSITIES
        )
    results = []
    control = _analytic()
    for pos, n in enumerate(_DENSITIES):
        runs = [r['observations'][pos] for r in series]
        spheres = [s[pos] for s in control['observations'].values()]
        result = dict(
            n_sphere_points=n,
            median_sasa_seconds=float(np.median([r['sasa_seconds'] for r in runs])),
            max_sphere_error_nm2=float(np.abs([s['error_nm2'] for s in spheres]).max()),
            max_sphere_delta_error_nm2=float(
                np.abs([s['delta_error_nm2'] for s in spheres]).max()
            ),
            proposals=[],
        )
        for frame in (0, 2):

            def delta(field):
                return np.stack(
                    [
                        np.asarray(run['values'][field][frame])
                        - np.asarray(run['values'][field][1])
                        for run in runs
                    ]
                )

            entry = dict(structure_index=frame, mean_side=_stats(delta('mean_side')))
            for key in ('loss', 'combined_area'):
                matrix = np.concatenate(
                    [delta(f'region_{key}_{r}') for r in 'AB'], axis=1
                )
                assert matrix.shape == (len(series), 71)
                entry[key] = dict(
                    reversals=_reversals(matrix),
                    median_span_nm2=float(np.median(np.ptp(matrix, axis=0))),
                )
            result['proposals'].append(entry)
        results.append(result)
    return dict(
        manifest_sha256=_MANIFEST,
        sign_zero_tolerance_nm2=_ZERO_NM2,
        orientations=list(_ROTATIONS),
        summary=results,
        analytic=control,
    )


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    args = parser.parse_args()
    record = summarize(args.folder)
    with (args.folder / 'summary.json').open('x') as output:
        json.dump(record, output, allow_nan=False, indent=2, sort_keys=True)
        output.write('\n')
    print(json.dumps(record['summary'], indent=2))
