"""Inspect XR7 and the observed BRD4 dimer against the saved 7LA9 protein site."""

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
case = runpy.run_path(str(HERE.parent / 'openplbind_7la9_2026-12-27/reference.py'))
XR7 = '5fe79981ba6e0d2c8c6607ff1ab057a21dfee96a258ae4901d58353201b564a1'
RECORDS = '3121e125362644d8390815bb829a9dec03a5f50a2863218f1e4e248bb6317104'
PROTEIN = 'group_type=="amino acid"'


def component(raw, system, ligand, atoms):
    """Keep the two descriptor decisions separate from the declared CCD table map."""
    if sha256(raw).hexdigest() != XR7:
        raise ValueError('Unexpected XR7 component definition')
    descriptors = []
    for program in ('CACTVS', 'OpenEye OEToolkits'):
        for policy in ('stored_counts', 'explicit_atoms'):
            report = msm.physchem.get_chemical_template(
                'XR7',
                source=raw,
                method='ccd_canonical_descriptor',
                descriptor_program=program,
                hydrogen_policy=policy,
            )['report']
            d = report['descriptor']
            assert d['program'] == program and d['search_complete']
            descriptors.append(
                dict(
                    program=program,
                    version=d['program_version'],
                    hydrogens=policy,
                    status=report['status'],
                    issues=report['issues'],
                    matches=d['n_graph_matches'],
                    compatible=d['n_compatible_matches'],
                    consensus=d['assignment_consensus_complete'],
                )
            )

    table = msm.physchem.get_chemical_template(
        'XR7', source=raw, method='ccd_tables', hydrogen_policy='stored_counts'
    )
    report = table['report']
    assert report['source']['definition_sha256'] == XR7
    template = table['template']
    mapping = msm.topology.get_atom_name_correspondence(
        template, reference_molecular_system=system, reference_selection=ligand
    )
    assert len(mapping) == len(ligand) == 61
    assert sorted(mapping[:, 1]) == sorted(ligand)
    audit = msm.physchem.assess_chemical_template(
        system,
        selection=ligand,
        template=template,
        atom_correspondence=mapping,
        template_provenance=table['template_provenance'],
        connectivity_policy='require_same_graph',
    )
    coverage = audit['coverage']
    assert coverage['graph'] == 'same_stored_relationships' and not audit['added_bonds']
    assert coverage['boundary'] == 'no_stored_external_relationships'
    assert coverage['atom_map'] == 'exhaustive_bijection'
    crosswalk = []
    for i, j in mapping.tolist():
        row = int(report['atom_map']['output_to_source_atom_indices'][i])
        atom = atoms[j]
        assert report['source_atom_ids'][row] == atom['atom_name']
        assert (
            atom['chain_id'] == 'R'
            and atom['group_name'] == 'XR7'
            and atom['group_id'] == '201'
        )
        crosswalk.append(
            dict(
                name=atom['atom_name'],
                ccd_row=row,
                template=i,
                source=atom['index'],
                assembly=j,
            )
        )
    return dict(
        ccd=XR7,
        descriptors=descriptors,
        table=report['status'],
        table_issues=report['issues'],
        charge=report['component_formal_charge'],
        stored_h=report['n_stored_hydrogens'],
        heavy_bonds=len(report['output_to_source_bond_indices']),
        mapping=crosswalk,
        assessment=audit['status'],
        coverage={
            k: v.tolist() if isinstance(v, np.ndarray) else v
            for k, v in coverage.items()
        },
        issues=audit['issues'],
    )


def missing_segments(cif, atoms):
    """Compare the deposited sequences with the boundaries of the measured chains."""
    _, report = msm.build.get_missing_residues(
        str(cif), selection='chain_id=="C" or chain_id=="E"', return_report=True
    )
    assert report['reference_source'] == 'deposited'
    assert [c['chain_id'] for c in report['chains']] == ['C', 'E']
    for chain in report['chains']:
        assert (
            chain['status'] == 'evaluated' and chain['selection_covers_source_groups']
        )
        assert (
            chain['n_reference_residues'] == 125 and chain['n_observed_groups'] == 105
        )
        first, last = chain['gaps']
        assert (first['insertion_position'], last['insertion_position']) == (0, 105)
        observed = [a for a in atoms if a['chain_id'] == chain['chain_id']]
        for gap, end in [
            (first['next_group'], observed[0]),
            (last['previous_group'], observed[-1]),
        ]:
            assert (
                gap['source_group_index'] == end['group_index']
                and gap['group_id'] == end['group_id']
            )
    return report


def check_links(chain_groups, links, added):
    """Require every observed within-chain link and exactly those inferred atom pairs."""
    expected = Counter(pair for chain in chain_groups for pair in zip(chain, chain[1:]))
    if Counter(map(tuple, links['group_pairs'])) != expected:
        raise ValueError('Peptide candidates do not cover the observed chains')
    candidates = Counter(tuple(sorted(pair)) for pair in links['bonded_atom_pairs'])
    if candidates != Counter(tuple(sorted(pair)) for pair in added):
        raise ValueError('Inferred bonds differ from observed-chain candidates')


def endpoints(system):
    report = msm.chemical_states.get_peptide_termini(
        system, selection=PROTEIN, on_ambiguous='report'
    )
    return [
        {
            k: row[k]
            for k in (
                'chain_index',
                'status',
                'reason',
                'n_terminal_group_index',
                'c_terminal_group_index',
            )
        }
        for row in report['chains']
    ]


def backbone(system):
    """Keep the observed and inferred relationships on different molecular systems."""
    chains = [
        list(msm.select(system, f'chain_id=="{chain}"', element='group'))
        for chain in 'CE'
    ]
    links = msm.build.get_peptide_bond_candidates(
        system,
        selection=PROTEIN,
        structure_indices=0,
        chemical_state=0,
        pbc=False,
        max_bond_length=puw.quantity(2, 'angstrom'),
    )
    assert links['missing_mask'].all()
    (boundary,) = [link for link in links['links'] if link['status'] != 'candidate']
    assert boundary['reason_codes'] == ['different_source_chains']
    before = endpoints(system)
    stored = msm.get(system, element='bond', bonded_atom_pairs=True).copy()
    inferred = msm.build.infer_covalent_bonds(
        system,
        selection=PROTEIN,
        structure_indices=0,
        chemical_state=0,
        return_report=True,
    )
    report = inferred['report']
    copy = inferred['molecular_system']
    check_links(chains, links, report['added_bonded_atom_pairs'].tolist())
    np.testing.assert_array_equal(
        stored, msm.get(system, element='bond', bonded_atom_pairs=True)
    )
    for key in ('atom_id', 'atom_name', 'group_index', 'chain_id'):
        np.testing.assert_array_equal(
            *(msm.get(obj, element='atom', **{key: True}) for obj in (system, copy))
        )
    np.testing.assert_array_equal(
        *(
            puw.get_value(msm.get(obj, coordinates=True), to_unit='nm')
            for obj in (system, copy)
        )
    )
    distances = puw.get_value(links['distances'], to_unit='angstrom')
    return dict(
        observed=before,
        inferred=endpoints(copy),
        evidence=links['evidence'],
        different_chains=boundary['group_pair'],
        coverage=report['connectivity_completeness'],
        candidate_count=len(distances),
        range_angstrom=[round(float(x), 6) for x in (min(distances), max(distances))],
        conditional_terminal_atoms=msm.build.get_missing_terminal_cappings(
            copy, selection=PROTEIN
        ),
    )


def receptor(system, ligand, site):
    """Relate missing heavy atoms to the original receptor footprint without placing them."""
    missing = msm.build.get_missing_heavy_atoms(system, selection=PROTEIN)
    report = msm.build.get_residue_chemical_coverage(
        system, selection=PROTEIN, structure_indices=0
    )
    groups = msm.get(system, element='atom', group_index=True)
    contact_groups = {int(groups[i]) for i in site}
    assert len(contact_groups) == 26
    statuses = {int(row['group_index']): row['status'] for row in report['groups']}
    assert len(statuses) == 210
    assert {i for i, v in statuses.items() if v == 'incomplete'} == set(missing)
    details = []
    for group in sorted(missing):
        selection = msm.select(system, f'group_index=={group}')
        nearest = {}
        for label, axis in [('XR7', ligand), ('site', site)]:
            pair, distance = msm.structure.get_minimum_distances(
                system,
                selection=selection,
                selection_2=axis,
                structure_indices=0,
                pbc=False,
            )
            i, j = pair[0]
            nearest[label] = dict(
                pair=[int(selection[i]), int(axis[j])],
                angstrom=round(
                    float(puw.get_value(distance, to_unit='angstrom')[0]), 6
                ),
            )
        details.append(
            dict(group=int(group), missing=sorted(missing[group]), nearest=nearest)
        )
    return dict(
        statuses=dict(Counter(statuses.values())),
        site_statuses=dict(Counter(statuses[i] for i in contact_groups)),
        side_chains=details,
    )


def compare_deposition(cif, sequence, receptor, atoms):
    """Match the two sets of omissions to the original model 1 observations."""
    document = msm.convert(str(cif), to_form='mmcif.PdbxContainers.DataContainer')

    def recorded(category):
        table = document.getObj('pdbx_unobs_or_zero_occ_' + category)
        rows = []
        for row in table.getRowList():
            data = dict(zip(table.getAttributeList(), row, strict=True))
            if data['label_asym_id'] in ('C', 'E') and data['PDB_model_num'] == '1':
                rows.append(
                    (
                        data['label_asym_id'],
                        data['auth_comp_id'],
                        data['auth_seq_id'],
                        data.get('auth_atom_id'),
                    )
                )
        return Counter(rows)

    residues = Counter(
        (c['chain_id'], r['name'], r['pdb_sequence_id'], None)
        for c in sequence['chains']
        for gap in c['gaps']
        for r in gap['residues']
    )
    omitted = Counter()
    for row in receptor['side_chains']:
        observed = atoms[row['nearest']['XR7']['pair'][0]]
        omitted.update(
            (observed['chain_id'], observed['group_name'], observed['group_id'], name)
            for name in row['missing']
        )
    assert recorded('atoms') == omitted and recorded('residues') == residues


def measure(previous, ccd):
    cif = previous / '7LA9.cif'
    saved = case['checked'](previous / 'records.json', RECORDS)
    site = bmt.BindingSite.from_dict(saved['site'], experimental=True)
    contacts = bmt.BindingInterface.from_dict(
        saved['interfaces']['dimer'], experimental=True
    ).contact_calculation
    protein_atoms = site.views[0]['payload']['source_indices']
    assert sorted(protein_atoms) == sorted({i for i, _ in contacts['local_pairs']})
    source, assembly = case['recipe']['read_assembly'](cif)
    system = assembly['molecular_system']
    atoms = case['map_atoms'](source, system, assembly['report'])
    assert atoms == saved['atoms']
    ligand = msm.select(system, 'chain_id=="R" and group_name=="XR7"')
    assert list(ligand) == contacts['participants']['ligand']['local_atom_indices']
    sequence = missing_segments(cif, atoms)
    assessment = receptor(system, ligand, protein_atoms)
    compare_deposition(cif, sequence, assessment, atoms)
    return dict(
        source=saved['source'],
        records=RECORDS,
        ligand=component(ccd.read_bytes(), system, ligand, atoms),
        sequence=sequence,
        backbone=backbone(system),
        receptor=assessment,
    )


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('previous', type=Path)
    parser.add_argument('ccd', type=Path)
    args = parser.parse_args()
    print(json.dumps(measure(args.previous, args.ccd), indent=2, allow_nan=False))
