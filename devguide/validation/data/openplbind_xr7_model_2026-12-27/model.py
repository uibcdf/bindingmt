"""Test a separate neutral model of XR7 against the fixed 7LA9 observation."""

import argparse
import json
import runpy
from collections import Counter
from hashlib import sha256
from pathlib import Path

import molsysmt as msm
import numpy as np

import bindingmt as bmt
from bindingmt import pyunitwizard as puw

HERE = Path(__file__).resolve().parent
REFERENCE = runpy.run_path(str(HERE.parent / 'openplbind_7la9_2026-12-27/reference.py'))
RECORDS = '3121e125362644d8390815bb829a9dec03a5f50a2863218f1e4e248bb6317104'
CCD = '5fe79981ba6e0d2c8c6607ff1ab057a21dfee96a258ae4901d58353201b564a1'
PUBCHEM = '34b33cbadf35017f0706d3f1094e6680dd17edc4a1322c1fa0bd1325660966e1'
CHEMBL = 'a6928df5f12d2c1c4a6acc31a020c6fc58724b8af8408fd493f4bd3e7cc6e081'
ACTIVITY = '83e997fb23fc1091b604776b07fdd4fea222030d42d335e9b7f7b4c174903111'
KEY = 'VGOFJMULWAVDMV-UHFFFAOYSA-N'
PRESERVE = dict(occupancy='preserve', b_factor='preserve')
AXIS = np.arange(61)


def observation(data):
    directory = data / 'openplbind-7la9-20261227'
    saved = REFERENCE['checked'](directory / 'records.json', RECORDS)
    src, assembly = REFERENCE['recipe']['read_assembly'](directory / '7LA9.cif')
    system = assembly['molecular_system']
    assert REFERENCE['map_atoms'](src, system, assembly['report']) == saved['atoms']
    contacts = bmt.BindingInterface.from_dict(
        saved['interfaces']['dimer'], experimental=True
    )
    calc = contacts.contact_calculation
    ligand = np.array(calc['participants']['ligand']['local_atom_indices'])
    np.testing.assert_array_equal(
        ligand, msm.select(system, 'chain_id=="R" and group_name=="XR7"')
    )
    assert len(ligand) == 61
    return system, saved, ligand, calc['local_pairs']


def seeds(inputs):
    checked = REFERENCE['checked']
    molecule = checked(inputs / 'CHEMBL5170488.json', CHEMBL)
    assay = checked(inputs / 'activity.json', ACTIVITY)
    (cid,) = checked(inputs / 'pubchem.json', PUBCHEM)['PropertyTable']['Properties']
    desc = molecule['molecule_structures']
    assert (
        molecule['molecule_chembl_id'] == assay['molecule_chembl_id'] == 'CHEMBL5170488'
    )
    assert (
        assay['activity_id'] == 24769776 and assay['assay_chembl_id'] == 'CHEMBL5125910'
    )
    assert desc['canonical_smiles'] == assay['canonical_smiles']
    assert desc['standard_inchi_key'] == cid['InChIKey'] == KEY
    assert (
        cid['MolecularFormula']
        == molecule['molecule_properties']['full_molformula']
        == 'C44H50N4O11S2'
    )
    assert cid['CID'] == 162394475 and cid['Charge'] == 0
    return desc['canonical_smiles'], cid['SMILES']


def strict_maps(query, reference):
    result = msm.chemical_states.get_atom_correspondences(
        query, reference_molecular_system=reference, max_matches=128
    )
    maps = result['atom_correspondences']
    if not result['search_complete'] or maps.shape != (8, 61, 2):
        raise ValueError('Expected all eight XR7 correspondences')
    for pairs in maps:
        np.testing.assert_array_equal(pairs[:, 0], AXIS)
        np.testing.assert_array_equal(np.sort(pairs[:, 1]), AXIS)
    assert len({tuple(m) for m in maps[:, :, 1]}) == 8
    return maps[:, :, 1], result['correspondence_digest']


def atom(system, key):
    return msm.get(system, element='atom', **{key: True})


def check_observed_fields(source, derived, forward):
    """Compare the original observations and check coverage at generated positions."""
    for key, unit in [
        ('coordinates', 'nm'),
        ('b_factor', 'nm**2'),
        ('occupancy', None),
    ]:

        def values(obj, key=key, unit=unit):
            raw = atom(obj, key)
            return np.asarray(raw if unit is None else puw.get_value(raw, to_unit=unit))

        old, new = values(source), values(derived)
        np.testing.assert_allclose(new[:, forward], old, rtol=0, atol=1e-12)
        new_only = np.setdiff1d(np.arange(new.shape[1]), forward)
        if key == 'coordinates':
            assert np.isfinite(new[:, new_only]).all()
        else:
            assert np.isnan(new[:, new_only]).all()


def inventory(system):
    report = msm.physchem.get_hydrogen_inventory(system)
    assert report['status'] == 'available' and not report['issues']
    return report


def named_seed(raw, observed, query):
    """Use the perceived CCD copy for atom names only. Keep its table and refusal."""
    if sha256(raw).hexdigest() != CCD or KEY.encode() not in raw:
        raise ValueError('Expected the reviewed XR7 definition')
    table = msm.physchem.get_chemical_template(
        'XR7', source=raw, method='ccd_tables', hydrogen_policy='stored_counts'
    )['template']
    # The SMILES grammar of this specific input is also a full SMARTS query.
    bridge = msm.convert(
        msm.convert(table, to_form='rdkit.Mol'), to_form='molsysmt.MolSys'
    )
    rows = msm.chemical_states.get_substructure_matches(bridge, query, max_matches=128)[
        'matches'
    ][0]
    assert rows.shape == (1, 61)
    (row,) = rows
    np.testing.assert_array_equal(np.sort(row), AXIS)
    names = msm.topology.get_atom_name_correspondence(
        bridge, reference_molecular_system=observed
    )
    np.testing.assert_array_equal(names[:, 0], AXIS)
    original = msm.topology.get_atom_name_correspondence(
        table, reference_molecular_system=observed
    )
    np.testing.assert_array_equal(original, names)
    return (
        table,
        names[row, 1],
        inventory(table)['total_hydrogen_counts'][np.argsort(names[:, 1])],
    )


def direct_check(observed, model, mapping):
    """Keep the conservative assessment even when a separate model maps."""

    def norm(system):
        return msm.physchem.normalize_aromatic_bond_orders(system)['molecular_system']

    report = msm.physchem.assess_chemical_template(
        norm(observed),
        template=norm(model),
        atom_correspondence=np.column_stack([AXIS, mapping]),
        template_provenance=dict(
            identity='CHEMBL5170488 canonical SMILES',
            version='2026-12-27',
            source_uri='https://www.ebi.ac.uk/chembl/api/data/molecule/CHEMBL5170488.json',
            checksum=CHEMBL,
            hydrogen_policy='stored_counts',
        ),
    )
    assert report['coverage']['graph'] == 'same_stored_relationships'
    assert report['status'] == 'unassessed'
    reasons = Counter(i['reason_code'] for i in report['issues'])
    assert reasons == {'aromatic_representation_requires_normalization': 10}
    return dict(status=report['status'], reasons=dict(reasons))


def place(model, observed, mapping):
    labelled = msm.copy(model)
    names = list(atom(observed, 'atom_name'))
    msm.set(labelled, element='atom', atom_name=[names[i] for i in mapping])
    permutation = msm.permute_atoms(labelled, np.argsort(mapping), return_report=True)
    aligned = permutation['molecular_system']
    np.testing.assert_array_equal(
        permutation['report']['source_to_output_atom_indices'], mapping
    )
    for key in ('atom_name', 'atom_type'):
        np.testing.assert_array_equal(atom(aligned, key), atom(observed, key))
    # Only structural data cross this boundary. Chemistry comes from ChEMBL.
    frame = msm.convert(observed, to_form='molsysmt.Structures')
    placed = msm.append_structures(aligned, frame)
    assert msm.get(placed, n_structures=True) == 1
    check_observed_fields(observed, placed, AXIS)
    return placed, permutation['report']


def reopen(system, path):
    if path.exists() or path.is_symlink():
        raise FileExistsError(path)
    msm.h5msm.write(system, str(path))
    return msm.h5msm.read(str(path))


def ligand(data, inputs, output, system, ligand_indices):
    obs = msm.extract(system, selection=ligand_indices)
    raw = (data / 'openplbind-chemical-references-20261227/XR7.cif').read_bytes()
    chem, pub = seeds(inputs)
    table, mapping, expected_h = named_seed(raw, obs, chem)
    model, other = (
        msm.convert('smiles:' + s, to_form='molsysmt.MolSys') for s in (chem, pub)
    )
    to_pubchem, cross = strict_maps(model, other)
    assessment = direct_check(obs, model, mapping)
    placed, perm = place(model, obs, mapping)
    point = reopen(placed, output / 'neutral.h5msm')
    check_observed_fields(obs, point, AXIS)
    maps, digest = strict_maps(model, point)
    np.testing.assert_array_equal(maps, strict_maps(model, placed)[0])
    assert any(np.array_equal(m, mapping) for m in maps)
    assert len(msm.get(point, element='bond', bonded_atom_pairs=True)) == 66
    assert list(atom(point, 'formal_charge')) == [0] * 61
    assert list(atom(point, 'n_unpaired_electrons')) == [0] * 61
    counts = inventory(model)['total_hydrogen_counts']
    for m in maps:
        np.testing.assert_array_equal(counts, expected_h[m])
        assert direct_check(obs, model, m) == assessment
    np.testing.assert_array_equal(inventory(point)['total_hydrogen_counts'], expected_h)
    arom = msm.physchem.get_aromaticity(point)
    flags = arom['atom_is_aromatic']
    np.testing.assert_array_equal(flags, atom(point, 'atom_is_aromatic'))
    assert sum(flags) == 32 and sum(arom['bond_is_aromatic']) == 34
    by_name = dict(
        zip(atom(table, 'atom_name'), atom(table, 'atom_is_aromatic'), strict=True)
    )
    names = list(atom(obs, 'atom_name'))
    changed = sorted(n for n, a in zip(names, flags, strict=True) if by_name[n] != a)
    assert changed == ['C04', 'C11', 'C13', 'C27', 'C28', 'C30', 'N02', 'N03']
    added = msm.build.add_missing_hydrogens(
        point,
        engine='RDKit',
        mode='fixed_chemical_state',
        pH=None,
        return_report=True,
        attribute_policy=PRESERVE,
    )
    report = added['report']
    assert (
        report['n_added_hydrogens'] == 50 and report['original_coordinates_preserved']
    )
    completed = reopen(added['molecular_system'], output / 'explicit.h5msm')
    np.testing.assert_allclose(
        puw.get_value(atom(completed, 'coordinates'), to_unit='nm'),
        puw.get_value(atom(added['molecular_system'], 'coordinates'), to_unit='nm'),
        rtol=0,
        atol=1e-12,
    )
    joint = msm.element.atom.compose_atom_maps([perm, report])
    forward = joint['source_to_output_atom_indices']
    assert joint['n_output_atoms'] == 111
    np.testing.assert_array_equal(joint['output_to_source_atom_indices'][forward], AXIS)
    heavy = forward[np.argsort(mapping)]
    check_observed_fields(obs, completed, heavy)
    h = inventory(completed)
    np.testing.assert_array_equal(h['indexed_hydrogen_counts'][heavy], expected_h)
    assert sum(h['missing_hydrogen_counts']) == 0
    assert list(atom(completed, 'formal_charge')) == [0] * 111
    assert list(atom(completed, 'n_unpaired_electrons')) == [0] * 111
    np.testing.assert_array_equal(
        np.array(atom(completed, 'atom_is_aromatic'))[heavy], flags
    )
    assert [atom(completed, 'atom_name')[i] for i in heavy] == names
    # The model must not change the status of the CCD descriptor route.
    refusal = msm.physchem.get_chemical_template(
        'XR7',
        source=raw,
        method='ccd_canonical_descriptor',
        descriptor_program='CACTVS',
        hydrogen_policy='stored_counts',
    )['report']
    assert (
        refusal['status'] == 'conflict'
        and refusal['descriptor']['n_compatible_matches'] == 0
    )
    return dict(
        identity=dict(
            inchi_key=KEY,
            model='CHEMBL5170488',
            check='CID 162394475',
            chembl_sha256=CHEMBL,
            pubchem_sha256=PUBCHEM,
            activity_sha256=ACTIVITY,
            ccd_sha256=CCD,
            reference_sha256=RECORDS,
        ),
        chembl_pubchem_digest=cross,
        chembl_to_pubchem=to_pubchem.tolist(),
        assessment=assessment,
        chembl_to_observation_order=maps.tolist(),
        selected=mapping.tolist(),
        observed_to_assembly=ligand_indices.tolist(),
        chembl_to_explicit=forward.tolist(),
        map_digest=digest,
        hydrogens=dict(zip(names, expected_h.tolist(), strict=True)),
        indexed_parent_pairs=h['parent_hydrogen_pairs'].tolist(),
        aromaticity_changes=changed,
    )


def main():
    if not __debug__:
        raise RuntimeError('Run with assertions enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data', type=Path)
    parser.add_argument('inputs', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    args.output.mkdir()
    system, _, selection, _ = observation(args.data)
    result = ligand(args.data, args.inputs, args.output, system, selection)
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
