"""Reproduce #102 S100A6 controls. Solve the apo network before scoring endpoints."""

import argparse
import json
from hashlib import sha256
from pathlib import Path

import elastnetmt as enm
import molsysmt as msm
import numpy as np
import pyunitwizard as puw
from mechanical_response import _WINDOWS, _check_spectrum, _credit, _load, _model, _scan

import bindingmt as bmt

_INPUTS = {
    '1k9p': 'ba6e8c630299a1e5f7e0ede33aac7ee627a829245b3fe9a52df0dea5d4a7a300',
    '1k96': '9a0abdab79f557cfc7281ecb811ffb3666ef58b9613429e9cb7296c2622f8865',
    '1k9k': 'ed22289c22edc99def1d1b512d2b1aca3344016dd552fb39d9078402b15d2c29',
}
_ROLES = {'A': 'chain_index == 0', 'B': 'chain_index == 1'}
_BUDGET = 707**2


def _xyz(system):
    return puw.get_value(
        msm.get(system, coordinates=True),
        to_unit='nm',
        dtype=float,
        value_type=np.ndarray,
    )[0]


def _read(folder, key):
    path = folder / 'inputs' / (key + '.cif')
    assert sha256(path.read_bytes()).hexdigest() == _INPUTS[key]
    source = msm.convert(str(path), to_form='molsysmt.MolSys')
    atoms = msm.select(
        source, selection='group_type == "amino acid" and atom_type != "H"'
    )
    system = msm.extract(source, selection=atoms)
    assert msm.get(system, n_structures=True) == 1 and len(atoms) == 1414
    np.testing.assert_array_equal(_xyz(system), _xyz(source)[atoms])
    labels = msm.get(
        system,
        element='atom',
        chain_id=True,
        group_id=True,
        group_name=True,
        group_index=True,
        atom_name=True,
        output_type='dictionary',
    )
    chains = ['A', 'B' if key == '1k9k' else 'A-2']
    groups = []
    for g in range(178):
        ids = np.flatnonzero(np.asarray(labels['group_index']) == g)
        names = [str(labels['atom_name'][i]) for i in ids]
        residues = {str(labels['group_name'][i]) for i in ids}
        assert len(names) == len(set(names)) and len(residues) == 1 and 'CA' in names
        assert {str(labels['chain_id'][i]) for i in ids} == {chains[g // 89]}
        assert {str(labels['group_id'][i]) for i in ids} == {str(g % 89 + 2)}
        groups.append(
            dict(
                group_index=g,
                chain_id=chains[g // 89],
                author_id=g % 89 + 2,
                residue=residues.pop(),
                atoms=dict(zip(names, ids.tolist(), strict=True)),
            )
        )
    assert sum(len(g['atoms']) for g in groups) == len(atoms)
    return system, dict(
        entry=key,
        assembly=1,
        sha256=_INPUTS[key],
        selected_input_atoms=list(map(int, atoms)),
        groups=groups,
    )


def _cas(axis):
    return [x['atoms']['CA'] for x in axis['groups']]


def _reference(folder):
    system, axis = _read(folder, '1k9p')
    contacts = {}
    for cutoff in ('4.5', '5', '5.5'):
        record = bmt.calculate_interface_contacts(
            system,
            participants=_ROLES,
            cutoff=f'{cutoff} angstrom',
            structure_index=0,
            source_id='1k9p',
            max_dense_pairs=_BUDGET,
        ).contact_calculation
        contacts[cutoff] = sorted(record['group_pairs'])
    pairs = np.asarray(contacts['5'])
    coords = _xyz(system)[_cas(axis)]
    gradient, directions, _ = _load(coords, pairs)
    data = dict(axis=axis, contacts=contacts, xyz_nm=coords.tolist(), networks={})
    for cutoff in (12, 15):
        model = _model(system, cutoff)
        mapping = model.node_map()
        np.testing.assert_array_equal(mapping['atom_index'], _cas(axis))
        np.testing.assert_array_equal(mapping['group_index'], np.arange(178))
        spectrum = _check_spectrum(model)
        assert spectrum['status'] == 'evaluated'
        metadata = dict(
            spectrum=spectrum, credit=_credit(model.last_attribution), windows={}
        )
        arrays = dict(modes=model.get_modes(), eigenvalues=model.get_eigenvalues())
        for window in _WINDOWS:
            metadata['windows'][str(window)] = _scan(
                model, gradient, directions, pairs, window
            )
            arrays[f'response_{window}'] = model.respond_to_force(
                gradient, n_modes=window
            )
        path = folder / f'modes-{cutoff}.npz'
        with path.open('xb') as stream:
            np.savez_compressed(stream, **arrays)
        metadata['basis_sha256'] = sha256(path.read_bytes()).hexdigest()
        data['networks'][str(cutoff)] = metadata
        print(cutoff, spectrum, flush=True)
    print('Reference pairs', {k: len(v) for k, v in contacts.items()})
    return data


def _assignments(axis, reference):
    cases = {}
    for name in ('fixed', 'swapped'):
        pairs = []
        for i, site in enumerate(axis['groups']):
            j = i if name == 'fixed' else (i + 89) % 178
            other = reference['groups'][j]
            assert site['author_id'] == other['author_id']
            assert site['residue'] == other['residue']
            assert set(site['atoms']) == set(other['atoms'])
            pairs.append([i, j])
        cases[name] = dict(
            group_pairs=pairs,
            provenance='S100A6 assembly 1, identical author residue and atom names under '
            + name
            + ' copy order',
        )
    return cases


def _endpoint(folder, key):
    archive = folder / '1k9p.json'
    base = json.loads(archive.read_text())
    ref, ref_axis = _read(folder, '1k9p')
    assert base['axis'] == ref_axis
    ref_ca = _cas(ref_axis)
    np.testing.assert_array_equal(_xyz(ref)[ref_ca], base['xyz_nm'])
    system, axis = _read(folder, key)
    cases = _assignments(axis, ref_axis)
    report = bmt.assess_interface_against_reference(
        system,
        ref,
        participants=_ROLES,
        reference_participants=_ROLES,
        source_id=key,
        reference_id='1k9p',
        assignments=cases,
        max_dense_pairs=_BUDGET,
    )
    assert report['status'] == 'evaluated'
    assert report['reference']['contact_pairs'] == base['contacts']['5']
    anchors = _cas(axis)
    result = dict(
        axis=axis,
        apo_sha256=sha256(archive.read_bytes()).hexdigest(),
        comparison=report,
        xyz_nm=_xyz(system)[anchors].tolist(),
        fits={},
    )
    for name, case in cases.items():
        pairs = case['group_pairs']
        target = [ref_ca[j] for _, j in pairs]
        aligned = msm.structure.least_rmsd_fit(
            system,
            selection='all',
            selection_fit=anchors,
            structure_indices=[0],
            reference_molecular_system=ref,
            reference_selection_fit=target,
            reference_structure_index=0,
            return_report=True,
            use_gpu=False,
            precision='double',
        )
        fit = aligned['report']
        assert fit['status'] == 'ok' and fit['moving_atom_indices'] == list(range(1414))
        assert fit['group_correspondence'] == pairs
        assert fit['atom_correspondence'] == [
            list(p) for p in zip(anchors, target, strict=True)
        ]
        order = np.argsort([j for _, j in pairs])
        mapped = _xyz(aligned['molecular_system'])[anchors][order]
        result['fits'][name] = dict(report=fit, mapped_xyz_nm=mapped.tolist())
        fnat = report['assignments'][name]['fnat']
        print(
            key,
            name,
            fnat['numerator'],
            fnat['denominator'],
            fit['transforms'][0]['rmsd'],
        )
    np.testing.assert_array_equal(_xyz(system)[anchors], result['xyz_nm'])
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('entry', choices=_INPUTS)
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError('Enable Python assertions for the study.')
    with enm.attribution():
        result = (
            _reference(args.folder)
            if args.entry == '1k9p'
            else _endpoint(args.folder, args.entry)
        )
    with (args.folder / (args.entry + '.json')).open('x') as stream:
        json.dump(
            result, stream, sort_keys=True, allow_nan=False, separators=(',', ':')
        )
        stream.write('\n')
