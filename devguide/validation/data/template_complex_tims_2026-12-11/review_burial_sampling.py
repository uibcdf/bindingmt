"""Offline 1TCD sampling controls. Run once per common orientation, serially."""

import argparse
import json
from hashlib import sha256
from pathlib import Path
from time import perf_counter

import molsysmt as msm
import numpy as np
import pyunitwizard as puw
from elastnetmt import ModeSamples

from bindingmt._private.interface_burial import area_values
from bindingmt._private.interface_context import _geometry_digest
from bindingmt.interface_changes import _joint_frame

_MANIFEST = '5a5242496a16eb8a4ef33d7aa5531c3b1fb5400fd113747acfabbe97268502c1'
# The same proper rotation applies to the reference AND both alternatives.
_ROTATIONS = {
    'original': np.eye(3),
    'quarter_x': np.array([[1.0, 0, 0], [0, 0, -1], [0, 1, 0]]),
    'tilt_y': np.array([[3.0, 0, 4], [0, 5, 0], [-4, 0, 3]]) / 5,
    'oblique': np.array([[-10.0, 2, 11], [10, -5, 10], [5, 14, 2]]) / 15,
}
_DENSITIES = (240, 960, 3840)


def _read(folder):
    manifest = (folder / 'SHA256SUMS').read_bytes()
    assert sha256(manifest).hexdigest() == _MANIFEST
    for line in manifest.decode().splitlines():
        expected, filename = line.split()
        assert sha256((folder / filename).read_bytes()).hexdigest() == expected
    saved = {
        n: json.loads((folder / f'1tcd-{n}.json').read_text())['changes']
        for n in (240, 960)
    }
    base = saved[240]
    for field in ('comparison', 'region', 'reference_id', 'reference_group_pairs'):
        assert base[field] == saved[960][field]
    assert base['reference_id'] == '1TCD/1'
    samples = ModeSamples.load(folder / '1tcd.npz')
    np.testing.assert_array_equal(samples.atom_indices, np.arange(3850))
    frames = []
    for i in range(3):
        key = f'1TCD/{i}'
        model = base['comparison']['models'][key]
        frame = msm.extract(samples.molecular_system, structure_indices=[i])
        atoms = list(range(3850))
        assert (
            _geometry_digest(msm, frame, atoms, 0)
            == model['contacts']['context']['geometry_sha256_nm_float64']
        )
        if key != base['reference_id']:
            frame = _joint_frame(
                msm, frame, model['orientation']['B_after_fit_A']['transform']
            )
        assert (
            _geometry_digest(msm, frame, atoms, 0)
            == base['measurements'][key]['surface']['geometry_sha256_nm_float64']
        )
        frames.append(frame)
    system = msm.append_structures(frames[0], frames[1])
    msm.append_structures(system, frames[2], in_place=True)
    return system, saved


def _sasa(system, points):
    quantity = msm.physchem.get_sasa(
        system,
        selection='all',
        element='atom',
        engine='MolSysMT',
        n_sphere_points=points,
        probe_radius='1.4 angstrom',
        use_cell_list=True,
        pbc=False,
        use_gpu=False,
        parallel=False,
        num_threads=1,
    )
    return np.asarray(puw.get_value(quantity, to_unit='nm**2'))


def _observe(systems, axes, region, points):
    started = perf_counter()
    a, b, complex_area = [_sasa(system, points) for system in systems]
    seconds = perf_counter() - started
    assert a.shape == b.shape == (3, 1925) and complex_area.shape == (3, 3850)
    loss = np.concatenate((a, b), axis=1) - complex_area
    assert np.isfinite(loss).all() and loss.min() >= -1.0e-12
    sides = [loss[:, axis].sum(axis=1) for axis in axes]
    output = {'mean_side': (sides[0] + sides[1]) / 2}
    for role in 'AB':
        for name, values in [('loss', loss), ('combined_area', complex_area)]:
            output[f'region_{name}_{role}'] = np.stack(
                [
                    values[:, atoms].sum(axis=1)
                    for atoms in region[role]['atom_indices_by_group']
                ],
                axis=1,
            )
    return output, seconds


def measure(folder, orientation):
    system, saved = _read(folder)
    base = saved[240]
    axes = base['comparison']['models']['1TCD/1']['contacts']['heavy_atom_indices']
    assert axes[0] + axes[1] == list(range(3850))
    rotation = _ROTATIONS[orientation]
    np.testing.assert_allclose(rotation.T @ rotation, np.eye(3), atol=1.0e-14)
    np.testing.assert_allclose(np.linalg.det(rotation), 1.0, rtol=1.0e-14)
    if orientation != 'original':
        system = msm.structure.rotate(system, selection='all', rotation=rotation)
    systems = [msm.extract(system, selection=axis) for axis in axes] + [system]
    record = dict(
        manifest_sha256=_MANIFEST,
        orientation=orientation,
        rotation=rotation.tolist(),
        frame_ids=[f'1TCD/{i}' for i in range(3)],
        reference_index=1,
        group_indices={role: v['group_indices'] for role, v in base['region'].items()},
        probe_radius_nm=0.14,
        area_unit='nm**2',
        molsysmt_version=msm.__version__,
        observations=[],
    )
    for n in _DENSITIES:
        values, seconds = _observe(systems, axes, base['region'], n)
        if orientation == 'original' and n in saved:
            for i, key in enumerate(record['frame_ids']):
                expected = saved[n]['measurements'][key]['surface']['values']
                for field, vector in values.items():
                    np.testing.assert_allclose(
                        vector[i], area_values(expected[field]), rtol=0, atol=1.0e-12
                    )
        mean = values['mean_side']
        print(orientation, n, seconds, mean, mean - mean[1], flush=True)
        record['observations'].append(
            dict(
                n_sphere_points=n,
                sasa_seconds=seconds,
                values={k: v.tolist() for k, v in values.items()},
            )
        )
    return record


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('orientation', choices=_ROTATIONS)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    record = measure(args.folder, args.orientation)
    with args.output.open('x') as stream:
        json.dump(record, stream, allow_nan=False, sort_keys=True, indent=2)
        stream.write('\n')
