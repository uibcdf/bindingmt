"""Freeze modeled states, writer axes and search requests. Never call Vina here."""

import sys
from pathlib import Path

import molsysmt as msm
import numpy as np
import pyunitwizard as puw
from states import (
    BASE,
    SLOTS,
    angstrom,
    atoms,
    digest,
    distances,
    explicit,
    intake,
    peptide,
    read,
    write,
    xyz,
)

import bindingmt as bmt

OPTIONS = dict(
    selection='all',
    charge_options=dict(method='gasteiger_marsili'),
    typing_options=dict(typing_scheme='autodock4', method='chemical_environment'),
)
REGISTERED = 'cd41d3c42c9f4b3c699dc09f8a96a78dd5ed2fdde63d48785aa5dba0f25c07cf'


def protocol(seed):
    assert digest(SLOTS) == REGISTERED
    spec = read(SLOTS)['protocol']
    return bmt.VinaProtocol(
        cpu=spec['cpu'],
        scoring=spec['scoring'],
        n_poses=spec['n_poses'],
        exhaustiveness=spec['exhaustiveness'],
        seed=seed,
        capture_backend_inputs=True,
        energy_range=puw.quantity(spec['energy_range_kcal_per_mol'], 'kcal/mol'),
    )


def prepare(folder, role):
    system = msm.h5msm.read(str(folder / (role + '.h5msm')))
    method = bmt.prepare_receptor if role == 'receptor' else bmt.prepare_ligand
    prepared = method(system, state_id=f'{folder.name}-dry-{role}', **OPTIONS)
    assert bmt.audit_preparation_charges(prepared)['assessment'] == 'consistent'
    assert not bmt.assess_preparation(prepared)['provisional_reasons']
    return prepared, system


def axis(prepared):
    return prepared.metadata['preparation_workflow']['pdbqt_to_input_atom_indices']


def exported(folder, role, model):
    msm.h5msm.write(model, str(folder / (role + '.h5msm')))
    prepared, system = prepare(folder, role)
    np.testing.assert_allclose(xyz(system), xyz(model), atol=1e-10, rtol=0)
    written = axis(prepared)
    assert len(written) == len(set(written)) and None not in written
    elements = atoms(system, 'atom_type')
    np.testing.assert_array_equal(
        sorted(i for i in written if elements[i] != 'H'),
        np.flatnonzero(elements != 'H'),
    )
    if role == 'partner':
        assert prepared.metadata['torsion_policy'] == 'rigid_only'
    text = prepared.to_pdbqt()
    reopened = msm.convert(
        'pdbqt_text:' + text, to_form='molsysmt.MolSys', discard_torsion_tree=True
    )
    np.testing.assert_array_equal(atoms(reopened, 'atom_type'), elements[written])
    np.testing.assert_array_equal(
        atoms(reopened, 'atom_name'), atoms(model, 'atom_name')[written]
    )
    np.testing.assert_allclose(
        xyz(reopened), xyz(system)[written], rtol=0, atol=0.000501
    )
    (folder / (role + '.pdbqt')).write_bytes(text.encode())
    write(folder / (role + '.axis.json'), written)
    return system, written, reopened


def donor_inventory(model, written, parsed):
    lookup = {old: i for i, old in enumerate(written)}
    elements = atoms(model, 'atom_type')
    inventory = msm.physchem.get_hydrogen_inventory(model)
    assert inventory['status'] == 'available'
    parents = inventory['parent_hydrogen_pairs']
    pairs = [(int(d), int(h)) for d, h in parents if elements[d] in ('N', 'O')]
    assert pairs and all(d in lookup and h in lookup for d, h in pairs)
    dd = msm.structure.get_distances(
        parsed,
        selection=[lookup[d] for d, _ in pairs],
        selection_2=[lookup[h] for _, h in pairs],
        pairs=True,
        pbc=False,
    )
    assert np.all((angstrom(dd) >= 0.8) & (angstrom(dd) <= 1.2))
    coords = xyz(parsed)
    return [
        dict(
            heavy_index=d,
            hydrogen_index=h,
            element=elements[d],
            coordinates=dict(value=coords[[lookup[d], lookup[h]]], unit='angstrom'),
        )
        for d, h in pairs
    ]


def assembly(receptor, ops, ligand, folder):
    model, end, placed = peptide(receptor)
    source, heavy, parents = explicit(model, protein=True)
    result = msm.build.make_bioassembly(source, bioassembly=ops, return_report=True)
    full = result['molecular_system']
    copies = result['report']['chain_copies']
    assert len(copies) == len(ops['rotations'])
    closest = []
    n = len(xyz(source))
    for i, copy in enumerate(copies):
        before, after = np.asarray(copy['atom_correspondence']).T
        np.testing.assert_array_equal(before, np.arange(n))
        np.testing.assert_array_equal(after, np.arange(n) + i * n)
        closest.append(
            float(distances(msm.extract(full, selection=after[heavy]), ligand).min())
        )
    np.testing.assert_allclose(xyz(full)[:n], xyz(source), atol=1e-10, rtol=0)
    write(
        folder / 'protein.json',
        dict(
            heavy_to_completed=placed,
            heavy_to_explicit=heavy,
            parent_hydrogen_pairs=parents,
            chain_copies=copies,
        ),
    )
    return full, end, closest


def build(source, folder, key):
    folder.mkdir()
    ligand, ids, receptor, ops, audit = intake(source, key)
    h, heavy, _ = explicit(ligand, protein=False)
    partner, order, _ = exported(folder, 'partner', h)
    axis_to_crystal = dict(zip(heavy.tolist(), ids.tolist(), strict=True))
    keep = [i for i, k in enumerate(order) if k in axis_to_crystal]
    assert len(keep) == len(ids)
    write(
        folder / 'private.json',
        dict(
            pose_indices=keep,
            reference_indices=[axis_to_crystal[order[i]] for i in keep],
            coordinates=dict(
                value=xyz(ligand)[[heavy.tolist().index(order[i]) for i in keep]],
                unit='angstrom',
            ),
        ),
    )
    if audit['gaps']:
        return dict(audit, status='not_admitted', reason='discontinuous_peptide')
    assert all(item['nearest_ligand'] > 10 for item in audit['missing_side_chains'])
    assert all(
        item['nearest_ligand'] > 9 for item in audit['extra_components'].values()
    )
    assert len(msm.build.get_disulfide_bonds(receptor, pbc=False)) == 0
    full, end, closest = assembly(receptor, ops, ligand, folder)
    protein, serials, parsed = exported(folder, 'receptor', full)
    donors = donor_inventory(protein, serials, parsed)
    box = bmt.BoxRegion.from_selection(ligand, padding=puw.quantity(8, 'angstrom'))
    backend = box.to_backend_box(unit='angstrom')
    normalized = {
        k: [round(float(v), 6) for v in backend[k]] for k in ('center', 'size')
    }
    elements = atoms(partner, 'atom_type')
    hashes = {k: digest(folder / (k + '.pdbqt')) for k in ('receptor', 'partner')}
    review = dict(
        input_sha256=hashes,
        backend_box=dict(normalized, unit='angstrom'),
        partner_elements={str(j): elements[j] for j in order},
        donors=donors,
    )
    write(folder / 'review.json', review)
    write(folder / 'box.json', box.to_dict())
    return dict(
        audit,
        status='admitted',
        input_sha256=hashes,
        terminal=end,
        nearest_by_copy=closest,
        n_donors=len(donors),
        n_receptor=len(serials),
        n_partner=len(order),
        size_angstrom=normalized['size'],
    )


def freeze(source, folder):
    assert digest(SLOTS) == REGISTERED
    folder.mkdir()
    audit = {}
    for key in read(BASE / 'intake.json'):
        dst = folder / key[:4]
        print('Preparing', key, flush=True)
        audit[key] = build(source, dst, key)
        print(key, audit[key]['status'], audit[key].get('n_donors'), flush=True)
    write(folder / 'states.json', audit)
    jobs = {s['search_id']: protocol(s['seed']).to_dict() for s in read(SLOTS)['slots']}
    write(folder / 'requests.json', jobs)
    manifest = {
        str(f.relative_to(folder)): digest(f)
        for f in sorted(folder.rglob('*'))
        if f.is_file()
    }
    write(folder / 'frozen.json', manifest)
    print(digest(folder / 'frozen.json'))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep checks enabled.')
    freeze(*map(Path, sys.argv[1:]))
