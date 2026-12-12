"""Reconstruct the same two force trials at both cutoffs without changing chemistry."""

import argparse
import json
from pathlib import Path

import elastnetmt as enm
import molsysmt as msm
import numpy as np
import pyunitwizard as puw
from mechanical_response import (
    _MANIFEST,
    _axes,
    _check_spectrum,
    _credit,
    _load,
    _model,
    _reference,
    _scan,
)

import bindingmt as bmt


def measure(system, source, reference, points, provenance):
    result = bmt.analyze_interface_ensemble(
        system,
        source_id=source,
        reference_structure_index=reference,
        same_axis_chain_ids=('A', 'B'),
        cutoff='5 angstrom',
        probe_radius='1.4 angstrom',
        n_sphere_points=points,
        max_structures=3,
        max_dense_pairs=12_000_000,
        max_surface_evaluations=90_000_000_000,
        track_attribution=True,
        provenance=provenance,
    )
    saved = result.to_dict()
    assert saved['changes']['ackredit']['status'] == 'tracked'
    return saved


def reconstruct(series, folder, cutoff, extreme):
    system, groups, _ = _reference(series)
    first = json.loads((folder / '12.json').read_text())
    current = json.loads((folder / f'{cutoff}.json').read_text())
    assert current['manifest'] == first['manifest'] == _MANIFEST
    baseline = first['windows']['all']['phi']
    pos = int((np.argmin if extreme == 'minimum' else np.argmax)(baseline))
    model = _model(system, cutoff)
    ca, _, _, pairs, coords = _axes(model, groups)
    assert _check_spectrum(model)['status'] == 'evaluated'
    np.testing.assert_array_equal(current['group_pairs'], groups)
    gradient, directions, lengths = _load(coords, pairs)
    axis = pairs[pos]
    force = np.array([-directions[pos], directions[pos]])
    samples = enm.sample_force_response(
        model,
        force,
        sources=axis,
        amplitudes=puw.quantity(np.array([-0.005, 0.0, 0.005]), 'nm'),
        n_modes='all',
        output_selection='all',
        reconstruction='residue',
        max_structures=3,
    )
    np.testing.assert_array_equal(samples.atom_indices, np.arange(3850))
    np.testing.assert_array_equal(samples.node_indices_on_output, ca)
    np.testing.assert_array_equal(samples.source_node_indices, axis)
    np.testing.assert_allclose(samples.forces, force, atol=1.0e-13)
    phi = float(np.sum(samples.response * gradient))
    np.testing.assert_allclose(phi, current['windows']['all']['phi'][pos], atol=1.0e-11)
    rms = np.sqrt(np.mean(np.sum(samples.response**2, axis=-1)))
    xyz = msm.get(
        samples.molecular_system, element='atom', selection=ca, coordinates=True
    )
    xyz = puw.get_value(xyz, to_unit='nm')
    np.testing.assert_allclose(xyz[1], coords, rtol=0, atol=1.0e-13)
    np.testing.assert_allclose(xyz[0] + xyz[2], 2 * coords, rtol=0, atol=1.0e-12)
    np.testing.assert_allclose(
        np.sqrt(np.mean(np.sum((xyz - xyz[1]) ** 2, axis=2), axis=1)),
        [0.005, 0, 0.005],
        atol=1.0e-12,
    )
    delta = (
        np.linalg.norm(xyz[:, pairs[:, 1]] - xyz[:, pairs[:, 0]], axis=2).mean(axis=1)
        - lengths.mean()
    )
    linear = samples.amplitudes_nm * phi / rms
    source = f'1TCD-{cutoff}-{extreme}'
    provenance = dict(
        source_manifest_sha256=_MANIFEST,
        cutoff_angstrom=cutoff,
        source_groups=groups[pos].tolist(),
        source_nodes=axis.tolist(),
        source_atom_indices=ca[axis].tolist(),
        forces=force.tolist(),
        amplitudes_nm=samples.amplitudes_nm.tolist(),
        raw_q_response=phi,
        raw_rms=float(rms),
        linear_delta_q_nm=linear.tolist(),
        delta_q_nm=delta.tolist(),
        reconstruction='residue',
        credit=_credit(samples.attribution),
    )
    report = measure(samples.molecular_system, source, 1, 240, provenance)
    np.testing.assert_array_equal(groups, report['changes']['reference_group_pairs'])
    assert report['rows'][1]['n_contacts'] == 116
    print(source, phi, delta, linear, flush=True)
    for row in report['rows']:
        print(
            row['contact_retention'],
            row['n_gained'],
            row['b_after_fit_a_rmsd_nm'],
            flush=True,
        )
    return report


def rotate_check(series, folder):
    system, groups, _ = _reference(series)
    # Apply one proper rotation to the entire structure AND force construction.
    rotated = msm.structure.rotate(
        system, rotation=np.array([[0.0, -1.0, 0.0], [1.0, 0.0, 0.0], [0.0, 0.0, 1.0]])
    )
    result = {}
    for cutoff in (12, 15):
        original = json.loads((folder / f'{cutoff}.json').read_text())
        model = _model(rotated, cutoff)
        ca, _, _, pairs, coords = _axes(model, groups)
        np.testing.assert_array_equal(ca, original['atom_indices'])
        assert original['network']['edges'] == _check_spectrum(model)['edges']
        gradient, directions, lengths = _load(coords, pairs)
        np.testing.assert_allclose(
            lengths, original['reference_distances_nm'], atol=1.0e-12
        )
        result[cutoff] = {}
        for n in (20, 50, 'all'):
            view = _scan(model, gradient, directions, pairs, n)
            expected = original['windows'][str(n)]['phi']
            diff = np.max(np.abs(np.asarray(view['phi']) - expected))
            assert diff < 1.0e-10
            result[cutoff][str(n)] = dict(max_error=float(diff), **view)
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('series', type=Path)
    parser.add_argument('folder', type=Path)
    parser.add_argument('case', choices=['rotation', 'minimum', 'maximum'])
    parser.add_argument('--cutoff', type=int, choices=[12, 15])
    args = parser.parse_args()
    if not __debug__ or (args.cutoff is None) != (args.case == 'rotation'):
        parser.error(
            'Use Python assertions. Specify a cutoff for each reconstruction only.'
        )
    with enm.attribution():
        if args.case == 'rotation':
            data = rotate_check(args.series, args.folder)
        else:
            data = reconstruct(args.series, args.folder, args.cutoff, args.case)
    output = args.folder / f'{args.case}{args.cutoff or ""}.json'
    with output.open('x') as stream:
        json.dump(data, stream, allow_nan=False, sort_keys=True, separators=(',', ':'))
        stream.write('\n')
