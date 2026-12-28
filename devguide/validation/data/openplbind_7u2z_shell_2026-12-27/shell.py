"""Check 7U2Z water identities, geometry and rigid receptor export without docking."""

import argparse
import runpy
from hashlib import sha256
from pathlib import Path

import molsysmt as msm
import numpy as np
import pyunitwizard as puw

import bindingmt as bmt

DATA = Path(__file__).resolve().parents[1]
previous = runpy.run_path(str(DATA / 'openplbind_7u2z_review_2026-12-27/review.py'))
sha, read, save = previous['sha'], previous['read'], previous['original']['save']
SHELL = ['501', '556', '565']
SMILES = 'smiles:[OH2]'
OPTIONS = dict(
    charge_options={'method': 'gasteiger_marsili'},
    typing_options={'typing_scheme': 'autodock4', 'method': 'chemical_environment'},
)


def inputs(root):
    folder = root / 'candidate-controls-3611a93c-20261226'
    manifest = previous['inventory'](folder, previous['CONTROL_SHA'])

    def checked(name):
        path = folder / 'inputs' / name
        assert sha(path) == manifest['inputs/' + name], name
        return path

    axis = read(checked('observed-axis.json'))['output_to_original_atom_indices']
    obs = msm.h5msm.read(str(checked('observed.h5msm')))
    context = read(
        DATA / 'openplbind_7u2z_water_context_2026-11-26.json', previous['WATER_SHA']
    )
    records = context['near_waters']
    indices = [axis.index(w['atom_index']) for w in records]
    assert [w['group_id'] for w in records] == SHELL
    assert len(axis) == len(set(axis)) == msm.get(obs, n_atoms=True)
    for key in ('chain_id', 'group_name', 'group_id', 'atom_name', 'atom_type'):
        values = column(obs, key, indices)
        assert list(values) == [w[key] for w in records]

    receipt = read(checked('receptor-receipt.json'))
    protein = msm.h5msm.read(str(checked('receptor-hydrogenated-source.h5msm')))
    assert (
        receipt['h_h5msm_sha256']
        == manifest['inputs/receptor-hydrogenated-source.h5msm']
    )
    dry = read(
        checked('receptor-prepared-declaration.json'), receipt['declaration_sha256']
    )
    assert dry['metadata']['retained_atom_indices'] == read(
        checked('receptor-axis.json'), receipt['pdbqt_retained_axis_sha256']
    )
    pdbqt = checked('receptor.pdbqt')
    assert sha(pdbqt) == receipt['pdbqt_sha256']
    return obs, indices, records, protein, dry, pdbqt


def column(system, key, selection='all'):
    return msm.get(system, element='atom', selection=selection, **{key: True})


def angstrom(quantity):
    return puw.get_value(quantity, to_unit='angstrom')


def hydrate(oxygen, template):
    """Complete one known oxygen with two explicitly declared, locally placed H."""
    provenance = dict(
        identity='Neutral water with two stored H',
        version='1',
        source_uri=SMILES,
        checksum='sha256:' + sha256(SMILES.encode()).hexdigest(),
        hydrogen_policy='stored_counts',
    )
    fixed = msm.physchem.apply_chemical_template(
        oxygen,
        template=template,
        atom_correspondence=np.array([[0, 0]]),
        template_provenance=provenance,
        connectivity_policy='complete_from_template',
    )
    assert fixed['report']['status'] == 'applied'
    result = msm.build.add_missing_hydrogens(
        fixed['molecular_system'],
        engine='RDKit',
        pH=None,
        mode='fixed_chemical_state',
        return_report=True,
        attribute_policy={'occupancy': 'preserve', 'b_factor': 'preserve'},
    )
    report = result['report']
    assert report['status'] == 'added' and report['n_added_hydrogens'] == 2
    np.testing.assert_array_equal(report['atom_correspondence'], [[0, 0]])
    np.testing.assert_array_equal(report['parent_hydrogen_pairs'], [[0, 1], [0, 2]])
    water = result['molecular_system']
    assert list(column(water, 'atom_type')) == ['O', 'H', 'H']
    assert list(column(water, 'formal_charge')) == [0, 0, 0]
    for field in ['occupancy', 'b_factor']:
        before, after = column(oxygen, field), column(water, field)
        if field == 'b_factor':
            before, after = (
                puw.get_value(q, to_unit='angstrom**2') for q in (before, after)
            )
        np.testing.assert_array_equal(before, after[:, :1])
        assert np.isnan(after[:, 1:]).all()
    return water


def assemble(obs, indices, protein):
    template = msm.convert(
        msm.convert(SMILES, to_form='rdkit.Mol'), to_form='molsysmt.MolSys'
    )
    parts = [protein]
    ids = list(column(protein, 'atom_id'))
    assert len(ids) == len(set(ids)) == 5598
    start = max(map(int, ids)) + 1
    for index in indices:
        water = hydrate(msm.extract(obs, selection=[index]), template)
        msm.set(water, element='atom', atom_id=list(map(str, range(start, start + 3))))
        start += 3
        parts.append(water)
    joined = msm.merge(parts, return_report=True)
    system = joined['molecular_system']
    offset = 0
    for block, part in zip(joined['report']['occurrences'], parts, strict=True):
        source = range(msm.get(part, n_atoms=True))
        assert block['atom_correspondence'] == [[i, offset + i] for i in source]
        offset += len(source)
    water_indices = list(range(5598, 5607))
    assert offset == len(set(column(system, 'atom_id'))) == 5607
    assert list(msm.select(system, "molecule_type=='protein'")) == list(range(5598))
    assert list(msm.select(system, "molecule_type=='water'")) == water_indices
    assert list(column(system, 'chain_id', water_indices)) == ['H'] * 9
    assert (
        list(column(system, 'group_id', water_indices)) == np.repeat(SHELL, 3).tolist()
    )
    coords = angstrom(column(system, 'coordinates'))[0]
    np.testing.assert_array_equal(
        coords[:5598], angstrom(column(protein, 'coordinates'))[0]
    )
    np.testing.assert_array_equal(
        coords[5598::3], angstrom(column(obs, 'coordinates', indices))[0]
    )
    for i in water_indices[::3]:
        bonds = column(system, 'bonded_atoms', [i, i + 1, i + 2])
        assert [list(row) for row in bonds] == [[i + 1, i + 2], [i], [i]]
    return system, water_indices


def geometry(system, waters, obs):
    ligand = list(map(int, msm.select(obs, 'chain_id=="E"')))
    assert len(ligand) == 25
    coords = angstrom(column(system, 'coordinates', waters))[0].reshape(3, 3, 3)
    vectors = coords[:, 1:] - coords[:, :1]
    result = dict(
        length_unit='angstrom',
        oh_vectors=vectors.tolist(),
        common_orientation=bool(np.allclose(vectors, vectors[:1], atol=1e-10, rtol=0)),
    )
    for label, other, partners in [
        ('protein', system, list(range(5598))),
        ('other_waters', system, waters),
        ('observed_ligand', obs, ligand),
    ]:
        matrix = previous['distances'](
            system, waters, partners, molecular_system_2=other
        )
        assert matrix.shape == (9, len(partners))
        if label == 'other_waters':
            matrix = matrix.copy()
            for i in range(0, 9, 3):
                matrix[i : i + 3, i : i + 3] = np.inf
        names, groups, ids = (
            column(other, k, partners) for k in ('atom_name', 'group_name', 'group_id')
        )
        result[label] = [
            dict(
                index=partners[j],
                atom=names[j],
                group=groups[j],
                group_id=ids[j],
                distance=float(matrix[i, j]),
            )
            for i, j in enumerate(matrix.argmin(axis=1))
        ]
    return result


def check_waters(names, types, charges, groups):
    assert names == ['O', 'H2', 'H3'] * 3
    assert groups == np.repeat([501, 556, 565], 3).tolist()
    assert types == ['OA', 'HD', 'HD'] * 3
    q = np.asarray(charges).reshape(3, 3)
    assert np.isfinite(q).all() and np.all(q[:, 0] < 0) and np.all(q[:, 1:] > 0)
    np.testing.assert_allclose(q.sum(axis=1), 0, atol=1e-12)
    np.testing.assert_array_equal(q[:, 1], q[:, 2])


def readback(text, prepared):
    """Receive the formatted receptor independently on the PDBQT serial axis."""
    decoded = msm.convert('pdbqt_text:' + text, to_form='molsysmt.MolSys')
    assert list(map(int, column(decoded, 'atom_id'))) == list(
        range(1, prepared.n_atoms + 1)
    )
    assert list(column(decoded, 'atom_name')) == prepared.atom_names
    assert list(column(decoded, 'group_name')) == prepared.group_names
    assert list(map(int, column(decoded, 'group_id'))) == prepared.group_ids
    assert list(column(decoded, 'atom_ff_type')) == prepared.atom_types
    charges = column(decoded, 'partial_charge')
    if puw.is_quantity(charges):
        charges = puw.get_value(charges, to_unit='elementary_charge')
    delta = angstrom(column(decoded, 'coordinates'))[0] - angstrom(prepared.coordinates)
    errors = dict(
        coordinates_angstrom=float(np.max(np.abs(delta))),
        charge_e=float(np.max(np.abs(np.asarray(charges) - prepared.charges))),
    )
    assert all(error <= 0.0005000001 for error in errors.values())
    return errors


def prepare(system, waters, old, original):
    dry = bmt.prepare_receptor(system, **OPTIONS)
    assert dry.n_atoms == old['n_atoms'] == 3408
    assert dry.to_pdbqt().encode() == original.read_bytes()
    wet = bmt.prepare_receptor(
        system, selection='all', state_id='7U2Z-three-waters', **OPTIONS
    )
    assert wet.n_atoms == 3417
    for field in ('atom_names', 'group_names', 'group_ids', 'charges', 'atom_types'):
        assert getattr(wet, field)[:3408] == getattr(dry, field) == old[field]
    np.testing.assert_array_equal(
        angstrom(wet.coordinates)[:3408], angstrom(dry.coordinates)
    )
    for rec, extra in [(dry, []), (wet, waters)]:
        audit = bmt.audit_preparation_charges(rec)
        assert (
            audit['assessment'] == 'consistent'
            and abs(audit['total_charge'] - 6) < 1e-10
        )
        axis = old['metadata']['retained_atom_indices'] + extra
        assert rec.metadata['retained_atom_indices'] == axis
        assert (
            rec.metadata['atom_type_projection']['pdbqt_to_source_atom_indices'] == axis
        )
        np.testing.assert_array_equal(
            angstrom(rec.coordinates), angstrom(column(system, 'coordinates', axis))[0]
        )
    assert wet.group_names[3408:] == ['HOH'] * 9
    check_waters(
        wet.atom_names[3408:],
        wet.atom_types[3408:],
        wet.charges[3408:],
        wet.group_ids[3408:],
    )
    text = wet.to_pdbqt()

    def rows(value):
        return [s for s in value.splitlines() if s.startswith('ATOM  ')]

    assert len(rows(text)) == 3417 and rows(text)[:3408] == rows(original.read_text())
    return wet, text, readback(text, wet)


def run(root, out):
    out.mkdir()
    obs, indices, records, protein, old, original = inputs(root)
    system, waters = assemble(obs, indices, protein)
    distances = geometry(system, waters, obs)
    wet, text, errors = prepare(system, waters, old, original)
    ids = column(system, 'atom_id', waters)
    observed_ids = column(obs, 'atom_id', indices)
    mapping = []
    for k, index in enumerate(waters):
        site, offset = divmod(k, 3)
        pos = 3408 + k
        mapping.append(
            dict(
                chain='H',
                group_id=SHELL[site],
                oxygen_index=records[site]['atom_index'],
                assembly_oxygen=indices[site],
                original_oxygen_id=observed_ids[site],
                generated_h=offset != 0,
                merged_index=index,
                merged_id=ids[k],
                pdbqt_serial=pos + 1,
                name=wet.atom_names[pos],
                autodock4=wet.atom_types[pos],
                charge_e=wet.charges[pos],
            )
        )
    path = out / 'shell.pdbqt'
    with path.open('xb') as f:
        f.write(text.encode())
    save(
        out / 'report.json',
        dict(
            pdb='7U2Z',
            template=SMILES,
            protocol=OPTIONS,
            source_atoms=5607,
            dry_sha256=sha(original),
            wet_sha256=sha(path),
            protein_rows=3408,
            charge_audit='consistent',
            total_charge_e=sum(wet.charges),
            general_assessment=bmt.assess_preparation(wet)['assessment'],
            readback_max_error=errors,
            water_atoms=mapping,
            geometry=distances,
            searches=0,
        ),
    )
    print(sha(path))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('local_data', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    run(args.local_data, args.output)
