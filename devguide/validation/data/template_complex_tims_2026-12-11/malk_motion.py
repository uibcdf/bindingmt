"""MalK controls for #102. Compute the reference before reading either endpoint."""

import argparse
import json
from hashlib import sha256
from pathlib import Path

import elastnetmt as enm
import molsysmt as msm
import numpy as np
import pyunitwizard as puw
from mechanical_response import _WINDOWS, _check_spectrum, _credit, _load, _model, _scan
from s100a6_motion import _ROLES, _xyz

import bindingmt as bmt

_OPEN = '1q1e-assembly1'
_INPUTS = {
    _OPEN: '92b064f09f5bae92c47e4cc948ce6a682bdbb908e065bc73667d2a87543f6bcb',
    '1q12-assembly1': '0ad261cac039b4c5ab77d03fedb725de2d1a3c6dc4545556e3e542cd1b7cfe85',
    '1q12-assembly2': '651c5e4a7253bf6ed99d187481b474ec376341ca2a5efe93b9fda02b49da8fb9',
    '1q1b-assembly1': '704baaff15ed516c82d98668791261bda83a8b47a4a149c554e0092d1aab3ce1',
    '1q1b-assembly2': '1b9066c8dbf9dbc1ccda66431f62d605bd4d0f408f2f5703f308ed0f9d6f5701',
}
_BUDGET = 2853**2


def _read(folder, key):
    path = folder / 'inputs' / (key + '.cif')
    assert sha256(path.read_bytes()).hexdigest() == _INPUTS[key]
    raw = msm.convert(str(path), to_form='molsysmt.MolSys')
    selected = msm.select(
        raw, selection='group_type == "amino acid" and atom_type != "H"'
    )
    system = msm.extract(raw, selection=selected)
    assert msm.get(system, n_structures=True) == 1 and len(selected) == 5706
    xyz = _xyz(system)
    np.testing.assert_array_equal(xyz, _xyz(raw)[selected])
    labels = msm.get(
        system,
        element='atom',
        chain_id=True,
        group_id=True,
        group_index=True,
        group_name=True,
        atom_name=True,
        output_type='dictionary',
    )
    chains = list('AB' if key.endswith('1') else 'CD')
    identities = []
    ca = []
    for i, (ch, index, number, residue, atom) in enumerate(
        zip(
            *(
                labels[k]
                for k in (
                    'chain_id',
                    'group_index',
                    'group_id',
                    'group_name',
                    'atom_name',
                )
            ),
            strict=True,
        )
    ):
        assert (
            ch == chains[i // 2853] and int(index) == i // 2853 * 367 + int(number) - 4
        )
        identities.append([int(number), str(residue), str(atom)])
        if atom == 'CA':
            assert index == len(ca)
            ca.append(i)
    assert len(ca) == 734 and identities[:2853] == identities[2853:]
    assert len(set(map(tuple, identities[:2853]))) == 2853
    assert [identities[i][0] for i in ca] == list(range(4, 371)) * 2
    domains = [
        [i for i in ca[start : start + 367] if identities[i][0] <= 235]
        for start in (0, 367)
    ]
    centers = [
        puw.get_value(
            msm.structure.get_center(
                system, selection=indices, weights=None, num_threads=1, parallel=False
            ),
            to_unit='nm',
            value_type=np.ndarray,
        ).reshape(3)
        for indices in domains
    ]
    return system, dict(
        source=key,
        sha256=_INPUTS[key],
        chains=chains,
        selected_input_atoms=list(map(int, selected)),
        atom_identity_per_copy=identities[:2853],
        ca=ca,
        domain_ca=domains,
        centers_nm=np.asarray(centers).tolist(),
        xyz_nm=xyz[ca].tolist(),
    )


def _domain_gradient(axis):
    left, right = np.asarray(axis['centers_nm'])
    unit = (right - left) / np.linalg.norm(right - left)
    g = np.zeros((734, 3))
    for side, atoms in enumerate(axis['domain_ca']):
        g[np.searchsorted(axis['ca'], atoms)] = (2 * side - 1) * unit / len(atoms)
    np.testing.assert_allclose(g.sum(axis=0), 0, atol=1e-12)
    np.testing.assert_allclose(np.cross(axis['xyz_nm'], g).sum(axis=0), 0, atol=1e-12)
    return g


def _network(folder, system, axis, pairs, cutoff):
    q, directions, _ = _load(np.asarray(axis['xyz_nm']), pairs)
    d = _domain_gradient(axis)
    model = _model(system, cutoff)
    mapping = model.node_map()
    np.testing.assert_array_equal(mapping['atom_index'], axis['ca'])
    np.testing.assert_array_equal(mapping['group_index'], np.arange(734))
    state = _check_spectrum(model)
    info = dict(spectrum=state, windows={})
    print(cutoff, state, flush=True)
    if state['status'] != 'evaluated':
        return info
    info['credit'] = _credit(model.last_attribution)
    modes = model.get_modes().reshape(2196, 2202)
    values = model.get_eigenvalues()
    # Compact evidence retains the two truncated bases and every actual response.
    arrays = dict(modes=modes[:50], eigenvalues=values)
    for k in _WINDOWS:
        w = _scan(model, q, directions, pairs, k)
        basis = modes[: w['n_modes']]
        for label, load in [('Q', q), ('D', d)]:
            v = model.respond_to_force(-load, n_modes=k)
            w[label + '_credit'] = _credit(model.last_attribution)
            np.testing.assert_allclose(
                v.ravel(),
                -((basis @ load.ravel()) / values[: len(basis)]) @ basis,
                rtol=0,
                atol=1e-10,
            )
            arrays[f'{label}_{k}'] = v
        np.testing.assert_allclose(
            (d * arrays[f'Q_{k}']).sum(),
            (q * arrays[f'D_{k}']).sum(),
            atol=1e-12,
            rtol=0,
        )
        info['windows'][str(k)] = w
    path = folder / f'open-{cutoff}.npz'
    with path.open('xb') as stream:
        np.savez_compressed(stream, **arrays)
    info['basis_sha256'] = sha256(path.read_bytes()).hexdigest()
    return info


def _reference(folder):
    system, axis = _read(folder, _OPEN)
    contacts = {}
    for cutoff in ('4.5', '5', '5.5'):
        calculation = bmt.calculate_interface_contacts(
            system,
            participants=_ROLES,
            cutoff=cutoff + ' angstrom',
            structure_index=0,
            source_id=_OPEN,
            max_dense_pairs=_BUDGET,
        )
        contacts[cutoff] = sorted(calculation.contact_calculation['group_pairs'])
    print('Original contacts', {k: len(v) for k, v in contacts.items()}, flush=True)
    networks = {
        str(c): _network(folder, system, axis, np.asarray(contacts['5']), c)
        for c in (12, 15)
    }
    return dict(axis=axis, contacts=contacts, networks=networks)


def _endpoint(folder, key):
    archive = folder / (_OPEN + '.json')
    base = json.loads(archive.read_text())
    ref, reference = _read(folder, _OPEN)
    assert base['axis'] == reference
    system, axis = _read(folder, key)
    assert axis['atom_identity_per_copy'] == reference['atom_identity_per_copy']
    cases = {
        name: dict(
            group_pairs=[[i, (i + offset) % 734] for i in range(734)],
            provenance=f'MalK {key} to {_OPEN}, identical author residues and atom names, {name} order',
        )
        for name, offset in [('fixed', 0), ('swapped', 367)]
    }
    report = bmt.assess_interface_against_reference(
        system,
        ref,
        participants=_ROLES,
        reference_participants=_ROLES,
        source_id=key,
        reference_id=_OPEN,
        assignments=cases,
        max_dense_pairs=_BUDGET,
    )
    assert report['status'] == 'evaluated'
    assert report['reference']['contact_pairs'] == base['contacts']['5']
    result = dict(
        axis=axis,
        open_sha256=sha256(archive.read_bytes()).hexdigest(),
        comparison=report,
        fits={},
    )
    for name, case in cases.items():
        pairs = case['group_pairs']
        target = [reference['ca'][j] for _, j in pairs]
        aligned = msm.structure.least_rmsd_fit(
            system,
            selection='all',
            selection_fit=axis['ca'],
            reference_molecular_system=ref,
            reference_selection_fit=target,
            return_report=True,
            use_gpu=False,
            precision='double',
        )
        fit = aligned['report']
        assert fit['status'] == 'ok' and fit['moving_atom_indices'] == list(range(5706))
        assert fit['group_correspondence'] == pairs
        assert fit['atom_correspondence'] == [
            list(p) for p in zip(axis['ca'], target, strict=True)
        ]
        order = np.argsort([j for _, j in pairs])
        mapped = _xyz(aligned['molecular_system'])[axis['ca']][order]
        result['fits'][name] = dict(report=fit, mapped_xyz_nm=mapped.tolist())
        fnat = report['assignments'][name]['fnat']
        print(
            key,
            name,
            fnat['numerator'],
            fnat['denominator'],
            fit['transforms'][0]['rmsd'],
        )
    np.testing.assert_array_equal(_xyz(system)[axis['ca']], axis['xyz_nm'])
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('entry', choices=_INPUTS)
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError('Enable Python assertions.')
    with enm.attribution():
        data = (
            _reference(args.folder)
            if args.entry == _OPEN
            else _endpoint(args.folder, args.entry)
        )
    with (args.folder / (args.entry + '.json')).open('x') as stream:
        json.dump(data, stream, allow_nan=False, sort_keys=True, separators=(',', ':'))
        stream.write('\n')
