"""Receive the indexed 7QC5 AQI site and its symmetry mate, with a second-site control."""

import argparse
import json
from collections import Counter
from hashlib import sha256
from itertools import combinations
from pathlib import Path

import molsysmt as msm
import numpy as np
from pyunitwizard.record import QuantityRecord

import bindingmt as bmt
from bindingmt import pyunitwizard as puw

PDB = '2c0ccff7b2aec4548b7d441526bd413094e402a9a17e6b6130288dfffa989251'
PREVIOUS = '31a0db2b03de41b5d1fda06596e7b66380f2f4313d73dc28b5a71d8dae584105'
RECEIPT = (
    Path(__file__).resolve().parents[1] / 'openplbind_case_receiving_2026-11-26.json'
)
SOURCE = dict(
    id='RCSB:PDB:7QC5:assembly-1:model-1:primary', owner='RCSB PDB', revision=PDB
)
# Indexed author A / label C and the separate author B / label D.
OCCURRENCES = {'C': ('A', 'A', 0.50), 'D': ('B', 'B', 0.428)}
MATES = {'C': 'I', 'D': 'J'}
CPU = dict(use_gpu=False, parallel=False, num_threads=1)


def checked(path, expected):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != expected:
        raise ValueError(f'Unexpected digest for {path.name}')
    return raw


def category(document, name):
    table = document.getObj(name)
    return [
        dict(zip(table.getAttributeList(), row, strict=True))
        for row in table.getRowList()
    ]


def source_rows(document, source):
    """Check primary and alternate atom IDs against the original RCSB observations."""
    rows = {row['id']: row for row in category(document, 'atom_site')}
    assert len(rows) == 2135 and {r['pdbx_PDB_model_num'] for r in rows.values()} == {
        '1'
    }
    ids = msm.get(source, element='atom', atom_id=True)
    observed = [rows[str(i)] for i in ids]
    assert len(set(ids)) == len(ids) == 2070
    for key, field in (
        ('chain_id', 'label_asym_id'),
        ('chain_name', 'auth_asym_id'),
        ('group_name', 'label_comp_id'),
        ('group_id', 'auth_seq_id'),
        ('atom_name', 'label_atom_id'),
        ('atom_type', 'type_symbol'),
    ):
        assert list(map(str, msm.get(source, element='atom', **{key: True}))) == [
            r[field] for r in observed
        ]
    assert not {'H', 'D'} & {r['type_symbol'] for r in observed}
    (occ,) = msm.get(source, element='atom', occupancy=True)
    np.testing.assert_array_equal(occ, [float(r['occupancy']) for r in observed])
    (xyz,) = puw.get_value(msm.get(source, coordinates=True), to_unit='angstrom')
    np.testing.assert_allclose(
        xyz,
        [[float(r['Cartn_' + k]) for k in 'xyz'] for r in observed],
        rtol=0,
        atol=1e-9,
    )
    for chain, (author, label, occupancy) in OCCURRENCES.items():
        ligand = [r for r in observed if r['label_asym_id'] == chain]
        assert len(ligand) == len({r['label_atom_id'] for r in ligand}) == 21
        assert {
            (
                r['label_comp_id'],
                r['auth_seq_id'],
                r['auth_asym_id'],
                r['label_alt_id'],
                float(r['occupancy']),
            )
            for r in ligand
        } == {('AQI', '201', author, label, occupancy)}
    return observed


def check_operators(document, report):
    """Link operation positions to deposited IDs by the actual transforms and chain lists."""
    generators = category(document, 'pdbx_struct_assembly_gen')
    operations = {op['id']: op for op in category(document, 'pdbx_struct_oper_list')}
    assert report['schema'] == 'molsysmt.bioassembly@1' and report['assembly_id'] == '1'
    assert (
        list(report['source_structure_indices'])
        == list(report['output_structure_indices'])
        == [0]
    )
    assert [g['oper_expression'] for g in generators] == ['1', '2']
    for i, (actual, gen) in enumerate(
        zip(report['operations'], generators, strict=True)
    ):
        assert gen['assembly_id'] == '1' and gen['asym_id_list'] == 'A,B,C,D,E,F'
        op = operations[gen['oper_expression']]
        assert actual['operation_index'] == i and actual['is_identity'] == (i == 0)
        expected = [[float(op[f'matrix[{a}][{b}]']) for b in '123'] for a in '123']
        np.testing.assert_array_equal(actual['rotation'], expected)
        vector = [float(op[f'vector[{a}]']) for a in '123']
        np.testing.assert_allclose(
            puw.get_value(actual['translation'], to_unit='angstrom'),
            vector,
            rtol=0,
            atol=1e-10,
        )


def map_copies(report, output, observed):
    """Use the provider's atom correspondence. Repeated source IDs alone are ambiguous."""
    assert len(report['chain_copies']) == 12
    ids = msm.get(output, element='atom', atom_id=True)
    chains = msm.get(output, element='atom', chain_id=True)
    (occupancy,) = msm.get(output, element='atom', occupancy=True)
    mapping = {}
    for copy in report['chain_copies']:
        op = copy['operation_index']
        chain = copy['source_chain_id']
        name = copy['output_chain_id']
        assert op in (0, 1) and name not in mapping
        pairs = copy['atom_correspondence'].tolist()
        assert [i for i, _ in pairs] == [
            i for i, r in enumerate(observed) if r['label_asym_id'] == chain
        ]
        for i, j in pairs:
            row = observed[i]
            assert str(ids[j]) == row['id'] and chains[j] == name
            assert occupancy[j] == float(row['occupancy'])
        mapping[name] = dict(source=chain, operator=str(op + 1), pairs=pairs)
    assert sorted(j for item in mapping.values() for _, j in item['pairs']) == list(
        range(4140)
    )
    for first, mate in MATES.items():
        assert mapping[first]['source'] == mapping[mate]['source'] == first
        assert (mapping[first]['operator'], mapping[mate]['operator']) == ('1', '2')
    for op in ('1', '2'):
        assert sorted(
            v['source'] for v in mapping.values() if v['operator'] == op
        ) == list('ABCDEF')
    return mapping


def axis(mapping, key):
    return [j for _, j in mapping[key]['pairs']]


def compare_placements(system, mapping):
    result = {}
    names = msm.get(system, element='atom', atom_name=True)
    for a, b in combinations('CDIJ', 2):
        left, right = axis(mapping, a), axis(mapping, b)
        assert [names[i] for i in left] == [names[i] for i in right]
        kw = dict(selection=left, selection_2=right, structure_indices=[0], pbc=False)
        pair, minimum = msm.structure.get_minimum_distances(system, **kw)
        i, j = pair[0]
        center = msm.structure.get_distances(
            system, center_of_atoms=True, center_of_atoms_2=True, **kw, **CPU
        )
        overlaps = msm.structure.get_steric_overlaps(
            system,
            selection=left,
            selection_2=right,
            structure_index=0,
            radius_definition='vdw',
            overlap_threshold=puw.quantity(0.4, 'angstrom'),
            exclude_bonded_within=0,
            include_hydrogens=False,
            max_witnesses=441,
            pbc=False,
        )
        assert (
            overlaps['n_pairs_evaluated'] == 441 and overlaps['n_pairs_unassessed'] == 0
        )
        row = dict(
            closest=[names[left[i]], names[right[j]]],
            minimum=round(float(puw.get_value(minimum, to_unit='angstrom').item()), 6),
            center=round(float(puw.get_value(center, to_unit='angstrom').item()), 6),
            overlaps=overlaps['n_overlaps'],
        )
        if MATES.get(a) == b:
            assert row['overlaps'] > 0
            rmsd = msm.structure.get_rmsd(
                system,
                selection=left,
                reference_molecular_system=system,
                reference_selection=right,
                **CPU,
            )
            row['rmsd'] = round(
                float(puw.get_value(rmsd, to_unit='angstrom').item()), 6
            )
        else:
            assert row['overlaps'] == 0
        result[a + b] = row
    return result


def primary_records(system, mapping):
    protein = list(map(int, msm.select(system, 'group_type=="amino acid"')))
    water = list(map(int, msm.select(system, 'group_type=="water"')))
    assert (len(protein), len(water)) == (3584, 472)
    ligands = {i for k in 'CDIJ' for i in axis(mapping, k)}
    assert len(ligands) == 84
    bonds = msm.get(system, element='bond', bonded_atom_pairs=True, chemical_state=0)
    assert all((i in ligands) == (j in ligands) for i, j in bonds)
    records = {}
    for chain in 'CDIJ':
        ligand = axis(mapping, chain)
        item = {}
        for role, atoms in [('protein', protein), ('water', water)]:
            interface = bmt.calculate_interface_contacts(
                system,
                participants={role: atoms, 'ligand': ligand},
                cutoff=puw.quantity(4, 'angstrom'),
                structure_index=0,
                source_id=SOURCE['id'],
                max_dense_pairs=len(atoms) * len(ligand),
            )
            item[role] = interface.to_dict()
            if role == 'protein':
                footprint = interface.project_footprint(participant=role)
                site = footprint.to_binding_site(
                    source=SOURCE,
                    name=f'7QC5 AQI at assembly chain {chain}',
                    claim='Observed candidate site for one AQI placement',
                    reason='Compare pose contacts in the same assembly frame with this placement alone.',
                )
                item.update(footprint=footprint.to_dict(), site=site.to_dict())
        records[chain] = item
    return records


def primary_pairs(item, role, ligand):
    interface = bmt.BindingInterface.from_dict(item[role], experimental=True)
    calc = interface.contact_calculation
    assert calc['context']['source_id'] == SOURCE['id']
    assert (
        calc['context']['structure_chemical_state_index']
        == calc['context']['structure_index']
        == 0
    )
    assert calc['group_coverage'] == 'complete'
    assert calc['participants']['ligand']['local_atom_indices'] == ligand
    cutoff = QuantityRecord.from_dict(calc['cutoff']).to_quantity(
        field='bindingmt.contacts.cutoff', unit='nm', dimensionality={'[L]': 1}
    )
    assert puw.get_value(cutoff, to_unit='angstrom') == 4
    if role == 'protein':
        footprint = bmt.ContactFootprint.from_dict(item['footprint'], experimental=True)
        site = bmt.BindingSite.from_dict(item['site'], experimental=True)
        assert item['footprint']['parent_record_id'] == interface.record_id
        assert item['footprint']['calculation'] == calc
        assert site.to_dict()['footprint_origin']['record'] == footprint.to_dict()
        assert (
            site.views[0]['payload']['source_indices'] == footprint.source_atom_indices
        )
    return calc['local_pairs']


def check_exchange(mapping, pairs):
    """Demand the same atom pairs when both partners exchange assembly copies."""
    copies = {}
    for item in mapping.values():
        for i, j in item['pairs']:
            outputs = copies.setdefault(i, {})
            if item['operator'] in outputs:
                raise ValueError('Duplicate source atom for one assembly operation.')
            outputs[item['operator']] = j
    swap = {}
    for outputs in copies.values():
        if set(outputs) != {'1', '2'}:
            raise ValueError('Missing symmetry mate for a source atom.')
        a, b = outputs['1'], outputs['2']
        swap[a], swap[b] = b, a
    for first, second in MATES.items():
        expected = sorted((swap[i], swap[j]) for i, j in pairs[first])
        if expected != sorted(map(tuple, pairs[second])):
            raise ValueError('Contact identities changed under the assembly operation.')


def capture(inputs):
    path = inputs / '7QC5.cif'
    checked(path, PDB)
    source = msm.convert(str(path), to_form='molsysmt.MolSys', get_missing_bonds=False)
    document = msm.convert(str(path), to_form='mmcif.PdbxContainers.DataContainer')
    result = dict(pdb=PDB, previous=PREVIOUS, variants={})
    # Resolve only on the asymmetric unit. https://git.uibcdf.org/MolI/molsysmt/issues/800
    for choice in ['BB', 'AB', 'BA', 'AA']:
        selected = msm.copy(source)
        msm.build.solve_atoms_with_alternate_location(
            selected, structure_indices=0, location_id='occupancy'
        )
        requested = dict(zip(('117', '119'), choice, strict=True))
        for number, label in requested.items():
            if label == 'A':
                msm.build.solve_atoms_with_alternate_location(
                    selected,
                    structure_indices=0,
                    selection=f'group_id=="{number}" and group_type=="amino acid"',
                    location_id=label,
                )
        rows = source_rows(document, selected)
        changed = [
            i
            for i, r in enumerate(rows)
            if r['auth_seq_id'] in ('117', '119') and r['group_PDB'] == 'ATOM'
        ]
        assert len(changed) == 26
        assert all(
            rows[i]['label_alt_id'] == requested[rows[i]['auth_seq_id']]
            for i in changed
        )
        built = msm.build.make_bioassembly(
            selected, bioassembly='1', structure_indices=0, return_report=True
        )
        system, report = built['molecular_system'], built['report']
        check_operators(document, report)
        mapping = map_copies(report, system, rows)
        if choice == 'BB':
            assert rows == source_rows(document, source)
            result.update(
                mapping=mapping,
                primary_ids=[r['id'] for r in rows],
                labels=[
                    [r[k] for k in ('label_comp_id', 'auth_seq_id', 'label_atom_id')]
                    for r in rows
                ],
                separation=compare_placements(system, mapping),
                records=primary_records(system, mapping),
            )
        else:
            assert mapping == result['mapping']
            assert all(
                r['id'] == result['primary_ids'][i]
                for i, r in enumerate(rows)
                if i not in changed
            )
        controls = {}
        for chain in 'CDIJ':
            (pairs,) = msm.structure.get_contacts(
                system,
                selection='group_type=="amino acid"',
                selection_2=axis(mapping, chain),
                threshold=puw.quantity(4, 'angstrom'),
                structure_indices=[0],
                output_type='pairs',
                output_indices='atom',
                pbc=False,
                cell_list=False,
                **CPU,
            )
            controls[chain] = np.asarray(pairs).tolist()
        result['variants'][choice] = dict(
            source_rows={str(i): rows[i]['id'] for i in changed}, contacts=controls
        )
    checked(path, PDB)
    return result


def summarize(bundle, prior):
    assert bundle['pdb'] == PDB and bundle['previous'] == PREVIOUS
    mapping = bundle['mapping']
    labels = bundle['labels']
    named = {
        j: (chain, *labels[i])
        for chain, copy in mapping.items()
        for i, j in copy['pairs']
    }

    def counts(pairs):
        return dict(
            sorted(
                Counter(
                    f'{named[i][0]}:{named[i][1]}{named[i][2]}' for i, _ in pairs
                ).items()
            )
        )

    primary = {}
    placements = {}
    for role in ('protein', 'water'):
        pairs = {}
        for chain in 'CDIJ':
            copy = mapping[chain]
            pairs[chain] = primary_pairs(
                bundle['records'][chain], role, axis(mapping, chain)
            )
            author, label, occupancy = OCCURRENCES[copy['source']]
            item = placements.setdefault(
                chain,
                dict(
                    author=author,
                    label=copy['source'],
                    operator=copy['operator'],
                    altloc=label,
                    occupancy=occupancy,
                    atom_site_ids=[bundle['primary_ids'][i] for i, _ in copy['pairs']],
                ),
            )
            item[role] = dict(
                pairs=len(pairs[chain]),
                groups=counts(pairs[chain]),
                atoms=len({i for i, _ in pairs[chain]}),
            )
        check_exchange(mapping, pairs)
        if role == 'protein':
            primary = pairs
    # Recover the original focal instance in just the identity half.
    original = {
        f'{r["chain_id"]}:{r["group_name"]}{r["group_id"]}': r['n_atom_pairs']
        for r in prior['contact_groups']
    }
    projected = {
        k: v
        for role in ('protein', 'water')
        for k, v in placements['C'][role]['groups'].items()
        if mapping[k.split(':')[0]]['operator'] == '1'
    }
    assert projected == original
    sensitivity = {}
    assert set(bundle['variants']) == {'BB', 'AB', 'BA', 'AA'}
    for key, item in bundle['variants'].items():
        sets = item['contacts']
        check_exchange(mapping, sets)
        sensitivity[key] = {}
        for chain, pairs in sets.items():
            base = set(map(tuple, primary[chain]))
            current = set(map(tuple, pairs))
            assert len(current) == len(pairs)
            assert counts(current).keys() == counts(base).keys()
            if key == 'BB':
                assert current == base
            sensitivity[key][chain] = dict(
                pairs=len(current),
                residues=len(counts(pairs)),
                gained=counts(current - base),
                lost=counts(base - current),
            )
    return dict(
        pdb=PDB,
        previous=PREVIOUS,
        frame=0,
        length_unit='angstrom',
        contact_cutoff=4,
        overlap_threshold=0.4,
        separation=bundle['separation'],
        placements=placements,
        protein_controls=sensitivity,
    )


def previous(inputs):
    saved = json.loads(
        checked(
            RECEIPT, 'cb3e18ca20bef392d0142da82c141410b15b5ee1b3c02fe4f5585d4a96d42b82'
        )
    )
    audit = json.loads(checked(inputs / 'previous.json', PREVIOUS))
    assert saved['environment_inventory_sha256'] == PREVIOUS
    assert audit['structure_index_sha256'] == saved['structure_index_sha256']
    (prior,) = [r for r in audit['cases'] if r['entry'] == '7QC5']
    (pinned,) = [r for r in saved['cases'] if r['entry'] == '7QC5']
    assert prior['sha256'] == pinned['sha256'] == PDB
    assert (
        prior['focal_group'] == pinned['focal_group']
        and prior['focal_group']['chain_id'] == 'C'
    )
    return prior


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Verification requires assertions.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['capture', 'read'])
    parser.add_argument('inputs', type=Path)
    parser.add_argument('records', type=Path)
    parser.add_argument('--digest')
    args = parser.parse_args()
    prior = previous(args.inputs)
    if args.mode == 'capture':
        data = capture(args.inputs)
    else:
        if not args.digest:
            parser.error('Supply the recorded SHA-256 with --digest for readback.')
        data = json.loads(checked(args.records, args.digest))
    summary = summarize(data, prior)
    if args.mode == 'capture':
        with args.records.open('x') as stream:
            json.dump(data, stream, allow_nan=False, separators=(',', ':'))
    print(json.dumps(summary, indent=2, allow_nan=False))
