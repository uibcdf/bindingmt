"""Review the six registered chains and make separate, explicit dry hypotheses.

This receiver only recognizes the inputs pinned by the earlier checkpoint.
Structural chemistry, correspondence and distances belong to MolSysMT.
"""

import json
from hashlib import sha256
from pathlib import Path

import molsysmt as msm
import numpy as np
import pyunitwizard as puw

BASE = Path(__file__).resolve().parent.parent / 'docking_workflows_2026-12-31'
SLOTS = BASE / 'slots.json'


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def write(path, value):
    with path.open('x') as f:
        print(
            json.dumps(value, indent=2, allow_nan=False, default=lambda x: x.tolist()),
            file=f,
        )


def atoms(model, field):
    return np.asarray(msm.get(model, element='atom', **{field: True}))


def groups(model, field):
    return list(msm.get(model, element='group', **{field: True}))


def angstrom(value):
    return puw.get_value(value, to_unit='angstrom')


def xyz(model):
    (frame,) = angstrom(msm.get(model, coordinates=True))
    assert np.isfinite(frame).all()
    return frame


def distances(source, ligand):
    _, result = msm.structure.get_minimum_distances(
        source, molecular_system_2=ligand, as_entity=False, pbc=False
    )
    return angstrom(result)[0]


def bijection(template, observed, *, per_group=False):
    n = msm.get(template, n_atoms=True)
    assert msm.get(observed, n_atoms=True) == n
    if per_group:
        a, b = (atoms(x, 'group_index') for x in (template, observed))
        selections = [
            (np.flatnonzero(a == i), np.flatnonzero(b == i)) for i in np.unique(a)
        ]
    else:
        selections = [('all', 'all')]
    pairs = np.vstack(
        [
            msm.topology.get_atom_name_correspondence(
                template,
                selection=i,
                reference_molecular_system=observed,
                reference_selection=j,
            )
            for i, j in selections
        ]
    )
    axis = np.arange(n)
    np.testing.assert_array_equal(pairs[:, 0], axis)
    np.testing.assert_array_equal(np.sort(pairs[:, 1]), axis)
    for field in ('atom_type', 'atom_name'):
        np.testing.assert_array_equal(
            atoms(template, field), atoms(observed, field)[pairs[:, 1]]
        )
    return pairs[:, 1]


def inventory(model):
    report = msm.physchem.get_hydrogen_inventory(model)
    assert report['status'] == 'available' and not report['issues']
    assert not np.any(report['indexed_hydrogen_counts'])
    return report['total_hydrogen_counts']


def descriptors(path, model):
    # Only normalize the encoding of already known H on comparison copies.
    definitions = msm.convert(str(path), to_form='mmcif.PdbxContainers.DataContainer')
    data = definitions.getObj('pdbx_chem_comp_descriptor')
    results = {}
    for i in range(data.getRowCount()):
        if data.getValue('type', i) != 'SMILES_CANONICAL':
            continue
        label = data.getValue('program', i)
        candidate = msm.convert(
            'smiles:' + data.getValue('descriptor', i), to_form='molsysmt.MolSys'
        )
        counts = inventory(candidate)
        msm.set(
            candidate,
            element='atom',
            n_implicit_hydrogens=[0] * len(counts),
            n_explicit_hydrogens=counts.tolist(),
            allows_implicit_hydrogens=[False] * len(counts),
        )
        np.testing.assert_array_equal(inventory(candidate), counts)
        result = msm.chemical_states.get_atom_correspondences(
            candidate, reference_molecular_system=model, max_matches=128
        )
        matches = result['atom_correspondences']
        assert result['search_complete'] and len(matches) > 0
        results[label] = len(matches)
    assert set(results) == {'CACTVS', 'OpenEye OEToolkits'}
    return results


def ligand_model(path, observed):
    # Source aromaticity or alternate descriptor assignments must never be
    # overwritten. Positional identity comes from CCD names, never a best fit.
    raw = msm.physchem.get_chemical_template(
        path.stem,
        source=path.read_bytes(),
        method='ccd_tables',
        hydrogen_policy='stored_counts',
    )['template']
    row = bijection(raw, observed)
    raw.structures = msm.native.Structures(
        coordinates=msm.get(observed, coordinates=True)[:, row, :]
    )
    model = msm.convert(
        msm.convert(raw, to_form='rdkit.Mol'), to_form='molsysmt.MolSys'
    )
    np.testing.assert_array_equal(bijection(model, observed), row)
    np.testing.assert_array_equal(inventory(raw), inventory(model))
    np.testing.assert_allclose(xyz(model), xyz(observed)[row], rtol=0, atol=1e-10)
    assert not atoms(model, 'allows_implicit_hydrogens').any()
    assert not atoms(model, 'n_unpaired_electrons').any()
    assert not atoms(model, 'n_implicit_hydrogens').any()
    for name in ('formal_charge',):
        np.testing.assert_array_equal(atoms(raw, name), atoms(model, name))
    cip = msm.physchem.get_cip_stereochemistry
    declared = cip(raw)['atom_stereochemistry']
    np.testing.assert_array_equal(declared, cip(model)['atom_stereochemistry'])
    np.testing.assert_array_equal(
        declared, cip(model, from_coordinates=True)['atom_stereochemistry']
    )
    changed = atoms(raw, 'atom_is_aromatic') != atoms(model, 'atom_is_aromatic')
    report = dict(
        heavy_atoms=len(row),
        n_hydrogens=int(inventory(model).sum()),
        formal_charge=int(atoms(model, 'formal_charge').sum()),
        stereocenters=sum(x is not None for x in declared),
        aromaticity_changes=atoms(model, 'atom_name')[changed].tolist(),
        complete_matches=descriptors(path, model),
    )
    return model, row, report


def intake(base, key):
    row = read(BASE / 'intake.json')[key]
    code, chain, name = key.split('/')
    crystal = base / 'crystals' / (code + '.cif')
    component = base / 'components' / (name + '.cif')
    assert digest(crystal) == row['sha256']
    assert (
        digest(component) == read(BASE / 'components.json')[key]['tables']['ccd_sha256']
    )
    src = msm.convert(str(crystal), to_form='molsysmt.MolSys', get_missing_bonds=False)
    selected = msm.select(src, f'chain_name=="{chain}" and group_name=="{name}"')
    np.testing.assert_array_equal(selected, row['ligand_indices'])
    observed = msm.extract(src, selection=selected)
    model, local, chemistry = ligand_model(component, observed)
    ids = np.asarray(selected)[local]
    protein = msm.select(src, 'molecule_type=="protein"')
    receptor = msm.extract(src, selection=protein)
    msm.build.solve_atoms_with_alternate_location(receptor, location_id='A')
    names = groups(receptor, 'group_name')
    numbers = groups(receptor, 'group_id')
    gs = atoms(receptor, 'group_index')
    c, n = (msm.select(receptor, f'atom_name=="{x}"') for x in ('C', 'N'))
    for serials in (c, n):
        np.testing.assert_array_equal(gs[serials], np.arange(len(names)))
    links = angstrom(
        msm.structure.get_distances(
            receptor, selection=c[:-1], selection_2=n[1:], pairs=True, pbc=False
        )
    )[0]
    assert len(links) == len(names) - 1 and np.isfinite(links).all()
    close = distances(receptor, model)
    gaps = [
        dict(
            after=numbers[i],
            before=numbers[i + 1],
            distance=links[i],
            nearest_ligand=float(close[(gs == i) | (gs == i + 1)].min()),
        )
        for i in np.flatnonzero((links < 1.1) | (links > 1.7))
    ]
    missing = msm.build.get_missing_heavy_atoms(receptor)
    repairs = [
        dict(
            group_id=numbers[i],
            atoms=missing[i],
            nearest_ligand=float(close[gs == i].min()),
        )
        for i in sorted(missing)
    ]
    other = msm.select(
        src, f'molecule_type!="protein" and group_name!="HOH" and group_name!="{name}"'
    )
    extras = {}
    if len(other):
        env = msm.extract(src, selection=other)
        d = distances(env, model)
        kinds = atoms(env, 'group_name')
        for label in sorted(set(kinds)):
            sel = kinds == label
            extras[label] = dict(
                n_atoms=int(sel.sum()), nearest_ligand=float(d[sel].min())
            )
    shell = msm.get(src, bioassembly=True)['1']
    assert 0 in shell['chain_indices']
    ops = dict(shell, chain_indices=[0])
    audit = dict(
        uniprot=row['uniprot'],
        crystal_sha256=digest(crystal),
        ccd_sha256=digest(component),
        ligand=chemistry,
        residues=len(names),
        gaps=gaps,
        missing_side_chains=repairs,
        extra_components=extras,
        assembly_copies=len(ops['rotations']),
    )
    return model, ids, receptor, ops, audit


def peptide(receptor):
    names = groups(receptor, 'group_name')
    states = ['HIE' if n == 'HIS' else n for n in names]
    end = 'carboxylate' if len(msm.select(receptor, 'atom_name=="OXT"')) else 'NME'
    if msm.build.get_missing_heavy_atoms(receptor):
        receptor = msm.build.add_missing_heavy_atoms(
            receptor, side_chain_method='rotamer'
        )
        assert not msm.build.get_missing_heavy_atoms(receptor)
    if end == 'NME':
        # Isolate the last residue for cap geometry. Raw deposits can lack
        # peptide links. The complete sequence below defines the actual graph.
        last = msm.extract(
            receptor,
            selection=np.flatnonzero(atoms(receptor, 'group_index') == len(names) - 1),
        )
        capped = msm.build.add_missing_terminal_cappings(last, C_terminal='NME')
        heavy = msm.extract(capped, selection='group_name=="NME" and atom_type!="H"')
        assert msm.get(heavy, n_atoms=True) == 2
        receptor = msm.merge([receptor, heavy])
    template = msm.physchem.get_peptide_chemical_template(states, 'ammonium', end)
    assert template['report']['status'] == 'constructed'
    model = template['template']
    order = bijection(model, receptor, per_group=True)
    model.structures = msm.native.Structures(
        coordinates=msm.get(receptor, coordinates=True)[:, order, :]
    )
    return model, end, order


def explicit(model, *, protein):
    result = msm.build.add_missing_hydrogens(
        model, engine='RDKit', mode='fixed_chemical_state', pH=None, return_report=True
    )
    report = result['report']
    output = result['molecular_system']
    axis = np.arange(msm.get(model, n_atoms=True))
    old, new = np.array(report['atom_correspondence']).T
    np.testing.assert_array_equal(old, axis)
    np.testing.assert_allclose(xyz(output)[new], xyz(model), rtol=0, atol=1e-10)
    parents = np.asarray(report['parent_hydrogen_pairs'])
    np.testing.assert_array_equal(
        np.sort(parents[:, 1]), msm.select(output, 'atom_type=="H"')
    )
    if protein:
        # Give the generated atoms short unique names within each residue.
        labels = atoms(output, 'atom_name').tolist()
        group = atoms(output, 'group_index')
        counts = {}
        for index in parents[:, 1]:
            i = group[index]
            counts[i] = counts.get(i, 0) + 1
            labels[index] = 'H' + str(counts[i])
        msm.set(output, element='atom', atom_name=labels)
    return output, new, parents
