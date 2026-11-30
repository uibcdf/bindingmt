"""Receive the two BindingMT preparations and authenticate their native PDBQT exports."""

import argparse
import json
from collections import defaultdict
from pathlib import Path

import molsysmt as msm
import numpy as np
from apply_models import bond_pairs, encoded, h5msm_roundtrip, readiness, save, transfer
from molsysmt import _rust
from molsysmt import pyunitwizard as puw
from molsysmt.form.file_pdbqt import get_torsion_tree
from recover_assembly import CASES, coordinates, digest, get, git, labels

import bindingmt as bmt

PREPARATION = dict(
    selection='all',
    charge_options={'method': 'gasteiger_marsili'},
    typing_options={'typing_scheme': 'autodock4', 'method': 'chemical_environment'},
)
QUANTIZATION_ATOL_NM = 5.0001e-5


def verified_model(path, summary):
    sha = digest(path.read_bytes())
    assert sha == json.loads(summary.read_text())['h5msm_sha256']
    return msm.h5msm.read(path), sha


def complete_receptor_components(args, model, output):
    """Combine only whole, independently assessed covalent components."""
    observed_bonds = bond_pairs(model)
    chain_ids = np.asarray(get(model, element='atom', chain_index=True))
    np.testing.assert_array_equal(
        chain_ids[observed_bonds[:, 0]], chain_ids[observed_bonds[:, 1]]
    )
    completed = []
    parent = args.model.parent
    summary = json.loads((parent / 'summary.json').read_text())
    source = model
    if args.terminal_model is not None:
        source, _ = verified_model(
            args.terminal_model, args.terminal_model.with_name('terminal-summary.json')
        )
        assert encoded(labels(source)) == encoded(labels(model))
        np.testing.assert_array_equal(coordinates(source), coordinates(model))
        np.testing.assert_array_equal(bond_pairs(source), observed_bonds)
    for local_chain, assembly_chain in enumerate(CASES[args.case][4]):
        name = f'{args.case}-chain-{assembly_chain}'
        template_path = parent / f'{name}.h5msm'
        frozen_chain = summary['chain_applications'][local_chain]
        assert digest(template_path.read_bytes()) == frozen_chain['template_sha256']
        mapping_path = parent / f'{name}-map.json'
        assert (
            digest(mapping_path.read_bytes()) == frozen_chain['correspondence_sha256']
        )
        map_to_receptor = np.asarray(
            json.loads(mapping_path.read_text()), dtype=np.int64
        )
        receptor_indices = np.flatnonzero(chain_ids == local_chain)
        inside = msm.extract(source, selection=receptor_indices, structure_indices=0)
        mapping = map_to_receptor.copy()
        mapping[:, 1] = np.searchsorted(receptor_indices, mapping[:, 1])
        np.testing.assert_array_equal(
            receptor_indices[mapping[:, 1]], map_to_receptor[:, 1]
        )
        report_path = parent / f'{name}-application.json'
        assert (
            digest(report_path.read_bytes())
            == frozen_chain['selection']['application_sha256']
        )
        provenance = json.loads(report_path.read_text())['template_provenance']
        template = msm.h5msm.read(template_path)
        component, _ = transfer(inside, template, mapping, provenance, output, name)
        assert get(component, connectivity_completeness=True) == 'complete'
        completed.append((receptor_indices, component))
    merged = msm.merge([system for _, system in completed], keep_ids=True)
    assert get(merged, connectivity_completeness=True) == 'complete'
    assert encoded(labels(merged)) == encoded(labels(model))
    np.testing.assert_array_equal(coordinates(merged), coordinates(model))
    np.testing.assert_array_equal(bond_pairs(merged), observed_bonds)
    before_fields, after_fields = (
        readiness(model)['fields'],
        readiness(merged)['fields'],
    )
    for field in before_fields.keys() - {'bond_provenance_index'}:
        assert encoded(before_fields[field]['values']) == encoded(
            after_fields[field]['values']
        ), field
    reopened, sha = h5msm_roundtrip(merged, output, 'receptor-complete')
    return reopened, sha, completed


def expand_component(system, mode):
    state = msm.build.add_missing_hydrogens(
        system,
        pH=None,
        engine='RDKit',
        mode='fixed_chemical_state',
        attribute_policy=mode,
        return_report=True,
    )
    return state['molecular_system'], state['report']


def expand_receptor(components):
    # Fixed-state placement accepts an isolated connected component.
    # The complete input was verified to have one such component per chain.
    units, reports, maps, generated = [], [], [], []
    offset = 0
    for selection, component in components:
        expanded_unit, report = expand_component(component, 'strict')
        pair_map = np.asarray(report['atom_correspondence'])
        np.testing.assert_array_equal(pair_map[:, 0], np.arange(len(selection)))
        maps.append(np.column_stack((selection, pair_map[:, 1] + offset)))
        parents = np.asarray(report['parent_hydrogen_pairs'], dtype=np.int64)
        generated.extend((parents[:, 1] + offset).tolist())
        reports.append(
            {
                'source_atom_indices': selection,
                'expanded_atom_offset': offset,
                'report': report,
            }
        )
        units.append(expanded_unit)
        offset += get(expanded_unit, n_atoms=True)
    merged = msm.merge(units, keep_ids=True)
    assert get(merged, connectivity_completeness=True) == 'complete'
    return merged, np.concatenate(maps), generated, reports


def add_hydrogens(system, role, output, components):
    n_atoms = get(system, n_atoms=True)
    mode = 'strict' if role == 'receptor' else 'intersection'
    if components:
        expanded, correspondence, generated, reports = expand_receptor(components)
    else:
        expanded, report = expand_component(system, mode)
        correspondence = np.asarray(report['atom_correspondence'])
        generated = [int(pair[1]) for pair in report['parent_hydrogen_pairs']]
        reports = [
            {
                'source_atom_indices': np.arange(n_atoms),
                'expanded_atom_offset': 0,
                'report': report,
            }
        ]
    np.testing.assert_array_equal(correspondence[:, 0], np.arange(n_atoms))
    np.testing.assert_array_equal(
        coordinates(expanded)[:, correspondence[:, 1]], coordinates(system)
    )
    assert encoded(labels(expanded, correspondence[:, 1])) == encoded(labels(system))
    assert (
        len(generated)
        == len(set(generated))
        == sum(item['report']['n_added_hydrogens'] for item in reports)
    )
    assert np.all(
        np.asarray(get(expanded, element='atom', atom_type=True))[generated] == 'H'
    )
    assert sorted([*correspondence[:, 1], *generated]) == list(
        range(get(expanded, n_atoms=True))
    )
    name_updates = []
    if role == 'receptor':
        names = get(expanded, element='atom', selection=generated, atom_name=True)
        groups = get(expanded, element='atom', selection=generated, group_index=True)
        counts = defaultdict(int)
        export_names = []
        for group in groups:
            counts[group] += 1
            export_names.append(f'H{counts[group]:03d}')
        msm.set(expanded, element='atom', selection=generated, atom_name=export_names)
        name_updates = list(zip(generated, names, export_names, strict=True))
    reopened, h5_digest = h5msm_roundtrip(expanded, output, 'expanded')
    return (
        reopened,
        correspondence,
        {
            'n_added': len(generated),
            'attribute_policy': mode,
            'dropped_attributes': sorted(
                {
                    attr
                    for item in reports
                    for attr in item['report']['dropped_attributes']
                }
            ),
            'component_count': len(reports),
            'expansion_report_sha256': save(output, 'hydrogen-addition', reports),
            'hydrogen_labels_sha256': save(output, 'hydrogen-labels', name_updates),
            'expanded_h5msm_sha256': h5_digest,
        },
    )


def export_prepared(output, name, prepared, correspondence, source_map, cuts=None):
    from bindingmt.preparation._export import export_pdbqt

    ligand = cuts is not None
    actual = export_pdbqt(prepared, ligand=ligand)
    text_path = output / f'{name}.pdbqt'
    text_path.write_bytes(actual.text.encode('ascii'))
    assert actual.atom_map['payload_sha256'] == digest(text_path.read_bytes())
    order = np.asarray(actual.atom_map['output_to_source_atom_indices'])
    projected_to_expanded = np.asarray(prepared.metadata['retained_atom_indices'])
    written_to_expanded = projected_to_expanded[order]
    assert len(written_to_expanded) == len(set(written_to_expanded)) == prepared.n_atoms
    expanded_to_observed = {
        int(expanded): source_map[model] for model, expanded in correspondence
    }
    written_to_observed = [
        expanded_to_observed.get(index) for index in written_to_expanded
    ]
    assert sorted(i for i in written_to_observed if i is not None) == sorted(
        i for i in source_map if i is not None
    )

    parsed = msm.convert(
        text_path, to_form='molsysmt.MolSys', discard_torsion_tree=True
    )
    reference = coordinates(actual.molecular_system)[:, order]
    written = coordinates(parsed)
    np.testing.assert_allclose(written, reference, rtol=0, atol=QUANTIZATION_ATOL_NM)
    np.testing.assert_array_equal(
        get(parsed, element='atom', atom_name=True),
        np.asarray(prepared.atom_names)[order],
    )
    np.testing.assert_array_equal(
        get(parsed, element='atom', atom_ff_type=True),
        np.asarray(prepared.atom_types)[order],
    )
    partial = get(parsed, element='atom', partial_charge=True)
    if puw.is_quantity(partial):
        partial = puw.get_value(partial, to_unit='elementary_charge')
    np.testing.assert_allclose(
        partial, np.asarray(prepared.charges)[order], rtol=0, atol=0.00050001
    )
    tree = get_torsion_tree(text_path)
    if ligand:
        assert tree['torsdof'] == prepared.torsion_dof == len(cuts)
        read_cuts = [
            tuple(sorted(written_to_expanded[pair]))
            for pair in tree['branch_atom_pairs']
        ]
        assert sorted(read_cuts) == sorted(cuts)
    else:
        assert tree is None
    audit = bmt.audit_preparation_charges(prepared)
    assessment = bmt.assess_preparation(prepared)
    assert not assessment['provisional_reasons']
    return {
        'sha256': digest(text_path.read_bytes()),
        'n_written_atoms': prepared.n_atoms,
        'charge_audit': audit,
        'bindingmt_preparation_assessment': assessment['assessment'],
        'coordinates_nm': reference,
        'maximum_coordinate_error_nm': float(np.max(np.abs(written - reference))),
        'writer_map_sha256': save(output, f'{name}-writer-map', actual.atom_map),
        'written_to_observed_sha256': save(
            output, f'{name}-to-observed', written_to_observed
        ),
        'preparation_sha256': save(output, f'{name}-preparation', prepared.to_dict()),
        'tree_sha256': save(output, f'{name}-tree', tree),
    }


def receive(args, model, source_map, components):
    expanded, correspondence, hydrogen = add_hydrogens(
        model, args.role, args.output, components
    )
    if args.role == 'receptor':
        receptor = bmt.prepare_receptor(
            expanded, state_id=f'{args.case}-declared-receptor', **PREPARATION
        )
        result = export_prepared(
            args.output, 'receptor', receptor, correspondence, source_map
        )
        return {'hydrogen': hydrogen, 'receptor': result}

    box = bmt.BoxRegion.from_selection(
        model, selection='all', structure_indices=0, padding='8 angstrom'
    )
    box_lengths = puw.get_value(box.lengths, to_unit='angstrom')
    classification = msm.chemical_states.get_rotatable_bonds(
        expanded,
        method='conjugation_restricted',
        chemical_state='structure',
        structure_indices=0,
    )
    cuts = sorted(
        tuple(sorted(map(int, pair)))
        for pair in classification['rotatable_bonded_atom_pairs']
    )
    assert cuts
    expanded_to_model = {int(right): int(left) for left, right in correspondence}
    for first, second in cuts:
        assert first in expanded_to_model and second in expanded_to_model
    rigid = bmt.prepare_ligand(
        expanded,
        state_id=f'{args.case}-declared-ligand',
        active_torsion_bonds=[],
        **PREPARATION,
    )
    flexible = bmt.prepare_ligand(
        expanded,
        state_id=f'{args.case}-declared-ligand',
        active_torsion_bonds=cuts,
        **PREPARATION,
    )
    for field in ('atom_names', 'atom_types', 'group_ids', 'group_names', 'charges'):
        assert getattr(rigid, field) == getattr(flexible, field)
    assert (
        rigid.metadata['retained_atom_indices']
        == flexible.metadata['retained_atom_indices']
    )
    np.testing.assert_array_equal(
        puw.get_value(rigid.coordinates, to_unit='nm'),
        puw.get_value(flexible.coordinates, to_unit='nm'),
    )
    return {
        'hydrogen': hydrogen,
        'box': box.to_dict(),
        'box_lengths_angstrom': box_lengths,
        'box_axes_above_30_angstrom': np.flatnonzero(box_lengths > 30),
        'classification_sha256': save(
            args.output, 'torsion-classification', classification
        ),
        'cuts_on_expanded_axis': cuts,
        'cuts_on_observed_axis': [
            [source_map[expanded_to_model[a]], source_map[expanded_to_model[b]]]
            for a, b in cuts
        ],
        'rigid': export_prepared(
            args.output, 'rigid', rigid, correspondence, source_map, []
        ),
        'cut': export_prepared(
            args.output, 'cut', flexible, correspondence, source_map, cuts
        ),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case', choices=CASES)
    parser.add_argument('role', choices=('receptor', 'ligand'))
    parser.add_argument('model', type=Path)
    parser.add_argument('map', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--complete-components', action='store_true')
    parser.add_argument('--terminal-model', type=Path)
    args = parser.parse_args()
    args.output.mkdir()
    provider_root = Path(msm.__file__).resolve().parents[1]
    provider_commit = git(provider_root, 'rev-parse', 'HEAD')
    model, model_sha = verified_model(args.model, args.model.with_name('summary.json'))
    mapping = json.loads(args.map.read_text())
    if args.role == 'receptor':
        terminal = json.loads(args.map.with_name('terminal-summary.json').read_text())
        assert (
            digest(args.map.read_bytes()) == terminal['assembly_to_terminal_map_sha256']
        )
        source_map = [
            None if index < 0 else index
            for index in mapping['output_to_source_atom_indices']
        ]
    else:
        assert mapping['case'] == args.case
        source_map = mapping['verified']['target_atom_indices']
    assert len(source_map) == get(model, n_atoms=True)
    completeness = get(model, connectivity_completeness=True)
    admitted_model_sha = model_sha
    components = None
    if args.complete_components:
        assert args.role == 'receptor'
        model, admitted_model_sha, components = complete_receptor_components(
            args, model, args.output
        )
    if args.complete_components:
        save(args.output, 'component-model', {'h5msm_sha256': admitted_model_sha})
    result = receive(args, model, source_map, components)
    assert git(provider_root, 'rev-parse', 'HEAD') == provider_commit
    save(
        args.output,
        'summary',
        {
            'case': args.case,
            'source_model_sha256': model_sha,
            'input_map_sha256': digest(args.map.read_bytes()),
            'source_connectivity_completeness': completeness,
            'admitted_model_sha256': admitted_model_sha,
            'bindingmt': bmt.__version__,
            'molsysmt_commit': provider_commit,
            'molsysmt_extension_sha256': digest(Path(_rust.__file__).read_bytes()),
            'producer_sha256': digest(Path(__file__).read_bytes()),
            'preparation': result,
            'engine_attempts': 0,
        },
    )


if __name__ == '__main__':
    main()
