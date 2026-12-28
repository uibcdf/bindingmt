"""1SUX control for BindingMT issue 118. Only the two pinned inputs apply."""

import argparse
import json
from hashlib import sha256
from pathlib import Path

import molsysmt as msm
from pyunitwizard.record import QuantityRecord

import bindingmt as bmt
from bindingmt import pyunitwizard as puw

PDB = 'f974f24b2a9212239266c7d6e55b65f7f7e9bb2f18f90e4057392df1007a8ac3'
SOURCE = 'f93910031088ea6000e31423f3e3510de9eb2b031fb73bc6c7e65aa9aa3eb404'
SYSTEM = dict(owner='PDB', id='1SUX', revision=PDB)
BTS = ['BTS', 'B', 401, None]
# Caller-supplied group witnesses on this exact MolSysMT import.
GROUPS = {('A', 71, None): 69, ('A', 75, None): 73, ('B', 102, None): 350}
NAMES = {69: 'ARG', 73: 'PHE', 350: 'TYR'}
LIGAND = 507
AXES = {'protein': 'amino acid', 'water': 'water'}
CUTOFFS = (4.0, 4.5)


def check_instance(ligand):
    if ligand != BTS:
        raise ValueError('Expected 1SUX BTS on author chain B at residue 401.')


def addresses(rows):
    return [
        dict(chain=chain, id=str(number), insertion_code=code)
        for chain, number, code in rows
    ]


def compare(rows, correspondence, contacts):
    """Keep omissions separate from assessed noncontacts."""
    result = dict(contact=[], absent=[], unmapped=[])
    for row in rows:
        group = correspondence.get(tuple(row))
        if group is None:
            result['unmapped'].append(row)
        else:
            result['contact' if group in contacts else 'absent'].append(row)
    if not result['unmapped']:
        members = {correspondence[tuple(row)] for row in rows}
        result['local_only'] = [
            hit['address'] for group, hit in contacts.items() if group not in members
        ]
    return result


def capture(ref):
    check_instance(ref['ligand'])
    path = Path(msm.__file__).parent / 'data/pdb/1sux.pdb'
    assert sha256(path.read_bytes()).hexdigest() == PDB
    system = msm.convert(str(path), to_form='molsysmt.MolSys', get_missing_bonds=False)
    assert msm.get(system, n_structures=True, n_chemical_states=True) == [1, 1]
    assert set(msm.get(system, element='atom', atom_type=True)) == {'C', 'N', 'O', 'S'}
    axes = [
        msm.get(system, element='group', **{field: True})
        for field in ('chain_id', 'group_id', 'group_name', 'group_type')
    ]
    labels = [list(row) for row in zip(*axes, strict=True)]
    assert len(labels) == 882
    for (chain, number, code), group in GROUPS.items():
        assert code is None
        assert labels[group] == [chain, str(number), NAMES[group], 'amino acid']
        assert sum(r[:2] == [chain, str(number)] for r in labels) == 1
    ligand = list(map(int, msm.select(system, 'group_name=="BTS"')))
    assert len(ligand) == 17
    assert labels[LIGAND] == ['B', '401', 'BTS', 'small molecule']
    assert set(msm.get(system, selection=ligand, element='atom', group_index=True)) == {
        LIGAND
    }
    bonds = msm.get(system, element='bond', bonded_atom_pairs=True, chemical_state=0)
    assert all((i in ligand) == (j in ligand) for i, j in bonds)
    bundle = dict(
        pdb=PDB,
        reference=SOURCE,
        ligand=ref['ligand'],
        labels=labels,
        sites={},
        contacts={},
    )
    for key in ('road', 'q_biolip'):
        rows = ref[key]['binding']
        site = bmt.BindingSite.from_residues(
            source=dict(owner=key, id=ref[key]['id'], revision=SOURCE),
            address_space='author_residue',
            residues=addresses(rows),
        )
        mapped = bmt.BindingSite.from_groups(
            source=SYSTEM, group_indices=[GROUPS[tuple(r)] for r in rows]
        )
        region = mapped.resolve_region(
            system, structure_index=0, expansion='source_members'
        )
        bundle['sites'][key] = dict(
            annotation=site.to_dict(), mapped=mapped.to_dict(), region=region
        )
    for role, kind in AXES.items():
        atoms = list(map(int, msm.select(system, f'group_type=="{kind}"')))
        assert len(atoms) == {'protein': 3818, 'water': 374}[role]
        for limit in CUTOFFS:
            result = bmt.calculate_interface_contacts(
                system,
                participants={role: atoms, 'ligand': ligand},
                cutoff=puw.quantity(limit, 'angstrom'),
                structure_index=0,
                source_id=PDB,
            )
            bundle['contacts'][f'{role}-{limit}'] = result.to_dict()
    return bundle


def summarize(bundle, ref):
    check_instance(ref['ligand'])
    check_instance(bundle['ligand'])
    assert bundle['labels'][LIGAND] == ['B', '401', 'BTS', 'small molecule']
    assert bundle['pdb'] == PDB and bundle['reference'] == SOURCE
    summary = dict(sites={}, contacts={})
    for key in ('road', 'q_biolip'):
        item = bundle['sites'][key]
        site = bmt.BindingSite.from_dict(item['annotation'], experimental=True)
        assert site.inspect()['membership']['state'] == 'unresolved'
        rows = ref[key]['binding']
        assert site.views[0]['payload']['entries'] == addresses(rows)
        assert site.context['source'] == dict(
            owner=key, id=ref[key]['id'], revision=SOURCE
        )
        mapped = bmt.BindingSite.from_dict(item['mapped'], experimental=True)
        assert mapped.context['source'] == SYSTEM
        region = bmt.BindingSite.region_from_dict(item['region'], experimental=True)
        assert region['definition_ref'] == mapped.definition_ref
        projection = region['projection']
        groups = [r['source_index'] for r in projection['entries']]
        assert groups == [GROUPS[tuple(r)] for r in rows]
        assert projection['axes']['chemical_state_index'] == 0
        assert projection['coverage'] == 'complete'
        assert projection['axes']['source_structure_index'] == 0
        summary['sites'][key] = dict(
            groups=groups, atoms=len(projection['exported_target_atom_indices'])
        )
    for role, kind in AXES.items():
        for limit in CUTOFFS:
            key = f'{role}-{limit}'
            interface = bmt.BindingInterface.from_dict(
                bundle['contacts'][key], experimental=True
            )
            calculation = interface.contact_calculation
            assert calculation['context']['source_id'] == PDB
            assert calculation['context']['structure_index'] == 0
            assert calculation['context']['structure_chemical_state_index'] == 0
            assert calculation['group_coverage'] == 'complete'
            assert set(calculation['participants']['ligand']['group_indices']) == {
                LIGAND
            }
            assert set(calculation['participants']) == {role, 'ligand'}
            threshold = QuantityRecord.from_dict(calculation['cutoff']).to_quantity(
                field='bindingmt.contacts.cutoff', unit='nm', dimensionality={'[L]': 1}
            )
            assert puw.get_value(threshold, to_unit='angstrom') == limit
            distances = QuantityRecord.from_dict(calculation['distances']).to_quantity(
                field='bindingmt.contacts.distances',
                unit='nm',
                dimensionality={'[L]': 1},
            )
            lengths = puw.get_value(distances, to_unit='angstrom')
            hits = {}
            for (group, partner), indices in zip(
                calculation['group_pairs'],
                calculation['group_contributors'],
                strict=True,
            ):
                chain, number, name, category = bundle['labels'][group]
                assert partner == LIGAND and category == kind
                hits[group] = dict(
                    address=[chain, int(number), None],
                    name=name,
                    pairs=len(indices),
                    minimum_angstrom=round(float(min(lengths[indices])), 6),
                )
            row = dict(contacts=list(hits.values()), pairs=len(lengths))
            if role == 'protein':
                for source in ('road', 'q_biolip'):
                    row[source] = compare(ref[source]['binding'], GROUPS, hits)
                withheld = {k: v for k, v in GROUPS.items() if v != 73}
                row['partial_control'] = compare(ref['road']['binding'], withheld, hits)
            else:
                row['pdbe'] = ref['pdbe']['water']
            summary['contacts'][key] = row
    return summary


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Verification requires assertions.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['capture', 'read'])
    parser.add_argument('reference', type=Path)
    parser.add_argument('records', type=Path)
    args = parser.parse_args()
    raw = args.reference.read_bytes()
    assert sha256(raw).hexdigest() == SOURCE
    reference = json.loads(raw)
    if args.mode == 'capture':
        captured = capture(reference)
        summary = summarize(captured, reference)
        with args.records.open('x') as out:
            json.dump(captured, out, allow_nan=False)
    saved = json.loads(args.records.read_bytes())
    report = summarize(saved, reference)
    if args.mode == 'capture':
        assert report == summary
    print(json.dumps(report, indent=2, allow_nan=False))
