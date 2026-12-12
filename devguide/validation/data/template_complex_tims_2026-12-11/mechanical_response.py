"""Reproduce the explicitly mapped 1TCD response controls for BindingMT #102."""

import argparse
import json
from hashlib import sha256
from pathlib import Path

import elastnetmt as enm
import molsysmt as msm
import numpy as np
import pyunitwizard as puw
from review_burial_sampling import _MANIFEST, _read
from scipy.sparse.csgraph import connected_components

import bindingmt as bmt
from bindingmt._private.interface_burial import area_values

_WINDOWS = (20, 50, 'all')
_FACTORS = (0.5, 1.5)


def _sha(array):
    return sha256(np.asarray(array, dtype='<f8').tobytes()).hexdigest()


def _model(system, cutoff, spring=1.0):
    return enm.AnisotropicNetworkModel(
        system,
        selection='atom_name == "CA"',
        cutoff=f'{cutoff} angstrom',
        spring=spring,
        pbc=False,
        engine='vectorized',
    )


def _reference(folder):
    frames, originals = _read(folder)
    system = msm.extract(frames, structure_indices=[1])
    ref = originals[960]
    groups = np.asarray(ref['reference_group_pairs'], dtype=int)
    assert groups.shape == (116, 2) and len(set(map(tuple, groups))) == len(groups)
    measured = ref['measurements']['1TCD/1']['surface']['values']
    burial = {}
    for role in 'AB':
        values = area_values(measured[f'region_loss_{role}'])
        burial.update(
            zip(ref['region'][role]['group_indices'], values.tolist(), strict=True)
        )
    assert len(burial) == 71 and set(groups.ravel()) == set(burial)
    return system, groups, burial


def _axes(model, groups):
    mapping = model.node_map()
    ca = np.asarray(mapping['atom_index'], dtype=int)
    group_ids = np.asarray(mapping['group_index'], dtype=int)
    chains = np.asarray(mapping['chain_id'])
    assert set(mapping['atom_name']) == {'CA'} and set(chains) == {'A', 'B'}
    assert len(set(ca)) == len(set(group_ids)) == model.n_nodes
    inverse = {g: i for i, g in enumerate(group_ids)}
    pairs = np.array([[inverse[a], inverse[b]] for a, b in groups])
    assert np.all(chains[pairs[:, 0]] == 'A') and np.all(chains[pairs[:, 1]] == 'B')
    xyz = msm.get(
        model.molecular_system, element='atom', selection=ca, coordinates=True
    )
    coords = np.asarray(puw.get_value(xyz, to_unit='nm'))[0]
    np.testing.assert_array_equal(ca, model.atom_indices)
    return ca, group_ids, chains, pairs, coords


def _load(coords, pairs):
    # The gradient of Q equals the mean of the 116 unit opening dipoles.
    i, j = pairs.T
    vectors = coords[j] - coords[i]
    lengths = np.linalg.norm(vectors, axis=1)
    assert np.all(lengths > 0)
    directions = vectors / lengths[:, None]
    gradient = np.zeros_like(coords, dtype=float)
    np.add.at(gradient, i, -directions / len(pairs))
    np.add.at(gradient, j, directions / len(pairs))
    np.testing.assert_allclose(gradient.sum(axis=0), 0, atol=1.0e-13)
    np.testing.assert_allclose(np.cross(coords, gradient).sum(axis=0), 0, atol=1.0e-13)
    return gradient, directions, lengths


def _check_spectrum(model):
    components = connected_components(
        model.contacts, directed=False, return_labels=False
    )
    if components != 1:
        return dict(status='invalid_network', components=int(components), nullity=None)
    try:
        spectrum = model.get_eigenvalues()
    except (enm.DegenerateNetworkError, enm.InvalidSpectrumError) as exc:
        return dict(
            status='invalid_network',
            components=1,
            nullity=None,
            reason=type(exc).__name__,
        )
    assert (
        model.n_zero_modes == 6
        and len(spectrum) == 3 * model.n_nodes - 6
        and np.all(spectrum > 0)
    )
    return dict(
        status='evaluated',
        components=1,
        nullity=int(model.n_zero_modes),
        positive_modes=len(spectrum),
        first=float(spectrum[0]),
        last=float(spectrum[-1]),
        solver=model.solver_used,
        edges=int(model.contacts.sum() // 2),
    )


def _credit(data):
    assert data['ackredit'] and data['references']
    return data


def _node_rows(model, groups, burial):
    labels = model.node_map()
    return [
        dict(
            group_index=int(g),
            group_id=str(res),
            atom_index=int(i),
            chain_id=str(chain),
            contacts=int(np.count_nonzero(groups == g)),
            burial_nm2=burial[int(g)],
        )
        for g, res, i, chain in zip(
            labels['group_index'],
            labels['group_id'],
            labels['atom_index'],
            labels['chain_id'],
            strict=True,
        )
        if g in burial
    ]


def _scan(model, gradient, directions, pairs, window):
    ev = model.get_eigenvalues()
    n = len(ev) if window == 'all' else window
    if n < len(ev):
        assert not np.isclose(ev[n - 1], ev[n], rtol=1.0e-8, atol=1.0e-12)
    members = np.unique(pairs)
    direct = enm.directional_response(
        model,
        np.eye(3),
        sources=members,
        receivers=members,
        n_modes=window,
        include_vectors=True,
    )
    for axis in (direct.source_atoms, direct.receiver_atoms):
        np.testing.assert_array_equal(axis, model.atom_indices[members])
    # Contract the three independent trials at each source against dQ/dX.
    projections = np.einsum('sxrc,rc->sx', direct.displacements, gradient[members])
    a, b = np.searchsorted(members, pairs).T
    phi = np.einsum('ij,ij->i', directions, projections[b] - projections[a])
    response = model.respond_to_force(gradient, n_modes=window)
    credit = _credit(model.last_attribution)
    i, j = pairs.T
    reverse = np.einsum('ij,ij->i', directions, response[j] - response[i])
    np.testing.assert_allclose(phi, reverse, atol=1.0e-11, rtol=1.0e-10)
    compliance = float(np.sum(response * gradient))
    assert compliance > 0
    np.testing.assert_allclose(np.mean(phi), compliance, atol=1.0e-12)
    np.testing.assert_allclose(
        model.respond_to_force(-gradient, n_modes=window), -response, atol=1.0e-12
    )
    zero = model.respond_to_force(np.zeros_like(gradient), n_modes=window)
    np.testing.assert_array_equal(zero, np.zeros_like(zero))
    return dict(
        n_modes=n,
        compliance=compliance,
        phi=phi.tolist(),
        max_reciprocity_error=float(np.max(np.abs(phi - reverse))),
        directional_credit=_credit(direct.attribution),
        distributed_credit=credit,
        zero_response=float(np.max(abs(zero))),
        last_eigenvalue=float(ev[n - 1]),
        next_eigenvalue=float(ev[n]) if n < len(ev) else None,
    )


def _spring(system, cutoff, baseline, load, targets, factor):
    # ElastNetMT calls the law on pairs of original CA atom indices.
    def law(distances, pairs):
        selected = np.array([tuple(sorted(edge)) in targets for edge in pairs])
        assert selected.sum() == len(targets)
        return np.where(selected, factor, 1.0)

    model = _model(system, cutoff, law)
    np.testing.assert_array_equal(model.atom_indices, baseline.atom_indices)
    if factor > 0:
        np.testing.assert_array_equal(model.contacts, baseline.contacts)
    state = _check_spectrum(model)
    if state['status'] != 'evaluated':
        return dict(factor=factor, network=state, compliance=None)
    value = float(np.sum(load * model.respond_to_force(load)))
    assert value > 0
    return dict(
        factor=factor,
        network=state,
        compliance=value,
        credit=_credit(model.last_attribution),
    )


def calculate(folder, cutoff, block):
    system, groups, burial = _reference(folder)
    model = _model(system, cutoff)
    assert model.n_nodes == 502
    ca, group_ids, chains, pairs, coords = _axes(model, groups)
    gradient, directions, lengths = _load(coords, pairs)
    state = _check_spectrum(model)
    assert state['status'] == 'evaluated'
    spring_mask = model.contacts[tuple(pairs.T)]
    nodes = _node_rows(model, groups, burial)
    data = dict(
        source='1TCD/1',
        manifest=_MANIFEST,
        cutoff_angstrom=cutoff,
        bindingmt=bmt.__version__,
        elastnetmt=enm.__version__,
        molsysmt=msm.__version__,
        network=state,
        atom_indices=ca.tolist(),
        group_indices=group_ids.tolist(),
        coordinates_sha256_nm=_sha(coords),
        node_pairs=pairs.tolist(),
        group_pairs=groups.tolist(),
        active_springs=spring_mask.tolist(),
        nodes=nodes,
        reference_distances_nm=lengths.tolist(),
        baseline_credit=_credit(model.last_attribution),
    )
    if block is None:
        data['windows'] = {
            str(k): _scan(model, gradient, directions, pairs, k) for k in _WINDOWS
        }
        edges = np.transpose(np.nonzero(np.triu(model.contacts, 1)))
        cross = edges[chains[edges[:, 0]] != chains[edges[:, 1]]]
        removal = _spring(
            system, cutoff, model, gradient, {tuple(sorted(e)) for e in ca[cross]}, 0.0
        )
        assert removal['network']['components'] == 2 and removal['compliance'] is None
        data['disconnect'] = dict(removed_edges=len(cross), **removal)
        control = _spring(
            system,
            cutoff,
            model,
            gradient,
            {tuple(sorted(e)) for e in ca[pairs[spring_mask]]},
            1.0,
        )
        np.testing.assert_allclose(
            control['compliance'],
            data['windows']['all']['compliance'],
            rtol=1.0e-11,
            atol=1.0e-13,
        )
        data['unchanged'] = control
    else:
        baseline = float(np.sum(gradient * model.respond_to_force(gradient)))
        data['baseline'] = baseline
        data['sites'] = []
        for node in nodes[block * 18 : (block + 1) * 18]:
            group = node['group_index']
            positions = np.flatnonzero((groups == group).any(axis=1) & spring_mask)
            targets = {tuple(sorted(e)) for e in ca[pairs[positions]]}
            changes = (
                [
                    _spring(system, cutoff, model, gradient, targets, factor)
                    for factor in _FACTORS
                ]
                if targets
                else []
            )
            data['sites'].append(
                dict(
                    group_index=group,
                    pair_positions=positions.tolist(),
                    status='ineligible'
                    if not targets
                    else (
                        'evaluated'
                        if all(r['compliance'] is not None for r in changes)
                        else 'invalid_network'
                    ),
                    changes=changes,
                )
            )
            print(
                cutoff,
                group,
                len(targets),
                [c['compliance'] for c in changes],
                flush=True,
            )
    return data


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('series', type=Path)
    parser.add_argument('cutoff', type=int, choices=(12, 15))
    parser.add_argument('output', type=Path)
    parser.add_argument('--block', type=int, choices=range(4))
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError('Enable Python assertions for the study.')
    with enm.attribution():
        data = calculate(args.series, args.cutoff, args.block)
    with args.output.open('x') as stream:
        json.dump(data, stream, allow_nan=False, sort_keys=True, separators=(',', ':'))
        stream.write('\n')
