"""Rebuild the panel's terminal carriers and apply the archived chemical models."""

import argparse
import json
import warnings
from pathlib import Path

import molsysmt as msm
import numpy as np
from molsysmt import StructuralInconsistencyError
from recover_assembly import CASES, coordinates, digest, get, labels, open_frozen

ARCHIVE = 'panel_references_editable_2026-11-08'
CHAIN_OXT = {'1HSG': [757, 1515], '1STP': [901, 1803, 2705, 3607]}


def encode_native(value):
    if hasattr(value, 'tolist'):
        return value.tolist()
    raise TypeError(type(value).__name__)


def encoded(value):
    return json.dumps(value, indent=2, default=encode_native) + '\n'


def save(output, name, data):
    path = output / f'{name}.json'
    payload = encoded(data)
    path.write_text(payload)
    return digest(payload.encode())


def h5msm_roundtrip(system, output, name):
    path = output / f'{name}.h5msm'
    msm.h5msm.write(system, path, format_version='1.0')
    reopened = msm.h5msm.read(path)
    np.testing.assert_array_equal(coordinates(reopened), coordinates(system))
    assert encoded(reopened.chemical_states.get_preparation_history()) == encoded(
        system.chemical_states.get_preparation_history()
    )
    assert encoded(labels(reopened)) == encoded(labels(system))
    return reopened, digest(path.read_bytes())


def complete_receptor(entry, assembly, output):
    selected = np.asarray(msm.select(assembly, selection='group_type=="amino acid"'))
    protein = msm.extract(assembly, selection=selected, structure_indices=0)
    np.testing.assert_array_equal(
        coordinates(protein), coordinates(assembly)[:, selected]
    )
    np.testing.assert_array_equal(
        get(protein, occupancy=True), get(assembly, occupancy=True)[:, selected]
    )
    inferred = msm.build.infer_covalent_bonds(protein, return_report=True)
    bonded = inferred['molecular_system']
    groups = msm.build.get_missing_terminal_cappings(bonded)
    assert list(groups) == {'1HSG': [98, 197], '1STP': [120, 241, 362, 483]}[entry]
    assert all(names == ['OXT'] for names in groups.values())
    scope = msm.select(bonded, selection=f'group_index in {list(groups)}')
    options = dict(
        selection=scope, engine='MolSysMT', keep_ids=True, return_report=True
    )
    try:
        msm.build.add_missing_terminal_cappings(
            bonded, **options, attribute_policy='strict'
        )
    except StructuralInconsistencyError as error:
        strict = str(error)
    else:
        raise AssertionError(
            'Expected strict refusal for unavailable new-atom attributes'
        )

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter('always')
        completion = msm.build.add_missing_terminal_cappings(
            bonded, **options, attribute_policy='intersection'
        )
    report = completion['report']
    terminal = completion['molecular_system']
    assert sorted(report['dropped_attributes']) == ['b_factor', 'occupancy']
    assert any(
        item.category.__name__ == 'StructuralAttributeDropWarning' for item in caught
    )
    assert (
        get(terminal, b_factor=True) is None and get(terminal, occupancy=True) is None
    )
    source_to_protein = np.full(get(assembly, n_atoms=True), -1, dtype=np.int64)
    source_to_protein[selected] = np.arange(len(selected))
    mapping = msm.element.atom.compose_atom_maps(
        [
            {
                'schema': 'molsysmt.atom_map@1',
                'n_source_atoms': len(source_to_protein),
                'n_output_atoms': len(selected),
                'source_to_output_atom_indices': source_to_protein,
                'output_to_source_atom_indices': selected,
            },
            report,
        ]
    )
    output_to_source = np.asarray(mapping['output_to_source_atom_indices'])
    new = np.flatnonzero(output_to_source == -1)
    np.testing.assert_array_equal(new, CHAIN_OXT[entry])
    retained = np.flatnonzero(output_to_source != -1)
    np.testing.assert_array_equal(output_to_source[retained], selected)
    np.testing.assert_array_equal(
        coordinates(terminal)[:, retained], coordinates(assembly)[:, selected]
    )
    assert encoded(labels(terminal, retained)) == encoded(labels(assembly, selected))
    bonds = bond_pairs(terminal)
    atom_labels = get(
        terminal,
        element='atom',
        atom_name=True,
        group_index=True,
        output_type='dictionary',
    )
    for atom, group in zip(new, groups, strict=True):
        assert atom_labels['atom_name'][atom] == 'OXT'
        assert atom_labels['group_index'][atom] == group
        pairs = bonds[np.any(bonds == atom, axis=1)]
        assert len(pairs) == 1
        neighbor = int(pairs[pairs != atom][0])
        assert atom_labels['atom_name'][neighbor] == 'C'
        assert atom_labels['group_index'][neighbor] == group
        assert output_to_source[neighbor] >= 0
    reopened, h5_digest = h5msm_roundtrip(terminal, output, 'terminal')
    terminal_record = {
        'terminal_groups': list(groups),
        'generated_output_atom_indices': new,
        'strict_refusal': strict,
        'dropped_attributes': report['dropped_attributes'],
        'warnings': [
            {'category': item.category.__name__, 'message': str(item.message)}
            for item in caught
        ],
        'inference_report_sha256': save(output, 'inference', inferred['report']),
        'terminal_report_sha256': save(output, 'terminal', report),
        'assembly_to_terminal_map_sha256': save(
            output, 'assembly-to-terminal', mapping
        ),
        'h5msm_sha256': h5_digest,
    }
    save(output, 'terminal-summary', terminal_record)
    return reopened


def frozen_json(filename):
    _, content, record = open_frozen(ARCHIVE, filename, 'files', 'decoded_sha256')
    return json.loads(content), record['decoded_sha256']


def frozen_h5msm(output, filename):
    _, content, record = open_frozen(
        ARCHIVE, filename + '.gz', 'files', 'decoded_sha256'
    )
    path = output / Path(filename).name
    path.write_bytes(content)
    return msm.h5msm.read(path), record['decoded_sha256']


def readiness(system, scope='all'):
    return msm.physchem.get_chemical_readiness(
        system, selection=scope, structure_indices=0
    )


def bond_pairs(system):
    return np.asarray(get(system, element='bond', bonded_atom_pairs=True))


def field_snapshot(system, scope):
    report = readiness(system, scope)
    # A selected transfer can expand the global state without assigning fields here.
    # Keep per-field values and selected bond identities instead of global completeness.
    bonds = bond_pairs(system)
    return encoded(
        {
            'fields': {
                name: field['values'] for name, field in report['fields'].items()
            },
            'bonds': bonds[np.all(np.isin(bonds, scope), axis=1)],
        }
    )


def transfer(system, template, mapping, provenance, output, name):
    scope = np.sort(mapping[:, 1])
    assert len(scope) == len(np.unique(scope)) == get(template, n_atoms=True)
    np.testing.assert_array_equal(np.sort(mapping[:, 0]), np.arange(len(scope)))
    other = np.setdiff1d(np.arange(get(system, n_atoms=True)), scope)
    original_labels = encoded(labels(system))
    original_xyz = coordinates(system).copy()
    outside = field_snapshot(system, other) if len(other) else None
    kwargs = dict(selection=scope, connectivity_policy='require_same_graph')
    assessment = msm.physchem.assess_chemical_template(
        system, template, mapping, provenance, **kwargs
    )
    assessment_digest = save(output, f'{name}-assessment', assessment)
    assert assessment['status'] == 'compatible', (name, assessment['status'])
    applied = msm.physchem.apply_chemical_template(
        system, template, mapping, provenance, **kwargs
    )
    applied_digest = save(output, f'{name}-application', applied['report'])
    assert applied['report']['status'] == 'applied'
    updated = applied['molecular_system']
    np.testing.assert_array_equal(coordinates(updated), original_xyz)
    assert encoded(labels(updated)) == original_labels
    if len(other):
        assert field_snapshot(updated, other) == outside
    fields = readiness(updated, scope)['fields']
    for name_in_report in (
        'formal_charge',
        'atom_is_aromatic',
        'n_unpaired_electrons',
        'n_implicit_hydrogens',
        'n_explicit_hydrogens',
    ):
        assert fields[name_in_report]['status'] == 'present'
    return updated, {
        'assessment_sha256': assessment_digest,
        'application_sha256': applied_digest,
        'mapped_atoms': len(scope),
        'field_coverage': {name: field['status'] for name, field in fields.items()},
    }


def apply_receptor(entry, assembly, protein, output):
    applications = []
    for receptor_chain, assembly_chain in enumerate(CASES[entry][4]):
        name = f'{entry}-chain-{assembly_chain}'
        prefix = f'attempts/templates-normal/{name}'
        template, template_digest = frozen_h5msm(output, f'{prefix}.h5msm')
        declaration, declaration_digest = frozen_json(
            f'{prefix}-group-declaration.json.gz'
        )
        factory, factory_digest = frozen_json(f'{prefix}-factory-report.json.gz')
        groups = declaration['source_groups']
        original = get(
            assembly,
            element='group',
            selection=f'chain_index=={assembly_chain}',
            group_name=True,
            group_id=True,
            group_index=True,
            output_type='dictionary',
        )
        for key in ('group_index', 'group_name', 'group_id'):
            np.testing.assert_array_equal(original[key], groups[key])
        local = np.asarray(
            msm.select(
                protein, element='group', selection=f'chain_index=={receptor_chain}'
            )
        )
        np.testing.assert_array_equal(
            get(protein, element='group', selection=local, group_name=True),
            groups['group_name'],
        )
        pairs = np.concatenate(
            [
                msm.topology.get_atom_name_correspondence(
                    template,
                    selection=f'group_index=={idx}',
                    reference_molecular_system=protein,
                    reference_selection=f'group_index=={group}',
                )
                for idx, group in enumerate(local)
            ]
        )
        mapped_atoms = msm.select(protein, selection=f'chain_index=={receptor_chain}')
        np.testing.assert_array_equal(np.sort(pairs[:, 1]), mapped_atoms)
        protein, receipt = transfer(
            protein, template, pairs, factory['template_provenance'], output, name
        )
        applications.append(
            {
                'assembly_chain': assembly_chain,
                'selection': receipt,
                'template_sha256': template_digest,
                'group_declaration_sha256': declaration_digest,
                'template_factory_report_sha256': factory_digest,
                'correspondence_sha256': save(output, f'{name}-map', pairs),
            }
        )
    reopened, h5_digest = h5msm_roundtrip(protein, output, 'receptor-model')
    assert encoded(readiness(reopened)) == encoded(readiness(protein))
    return {'chain_applications': applications, 'h5msm_sha256': h5_digest}


def ligand_template(entry, output):
    if entry == '1STP':
        template, sha = frozen_h5msm(
            output, 'attempts/ligand-normal/biotinate-reference.h5msm'
        )
        return (
            template,
            {
                'identity': 'Frozen BTN biotinate',
                'version': '2026-11-08',
                'source_uri': 'https://git.uibcdf.org/MolI/bindingmt/issues/8',
                'checksum': sha,
                'hydrogen_policy': 'stored_counts',
            },
            sha,
        )

    _, content, record = open_frozen(
        'panel_provider_receiving_2026-11-07',
        'inputs/MK1.cif.gz',
        'files',
        'decoded_sha256',
    )
    path = output / 'MK1.cif'
    path.write_bytes(content)
    built = msm.physchem.get_chemical_template(
        'MK1',
        source=path,
        method='ccd_canonical_descriptor',
        hydrogen_policy='stored_counts',
        descriptor_program='CACTVS',
        max_matches=4096,
    )
    save(output, 'MK1-construction', built['report'])
    return built['template'], built['template_provenance'], record['decoded_sha256']


def apply_ligand(entry, assembly, target, output):
    ligand = msm.extract(assembly, selection=np.asarray(target), structure_indices=0)
    np.testing.assert_array_equal(coordinates(ligand), coordinates(assembly)[:, target])
    template, provenance, source_digest = ligand_template(entry, output)
    pairs = msm.topology.get_atom_name_correspondence(
        template, reference_molecular_system=ligand, reference_selection='all'
    )
    modeled, receipt = transfer(ligand, template, pairs, provenance, output, 'ligand')
    reopened, h5_digest = h5msm_roundtrip(modeled, output, 'ligand-model')
    assert encoded(readiness(reopened)) == encoded(readiness(modeled))
    return receipt | {
        'template_source_sha256': source_digest,
        'h5msm_sha256': h5_digest,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('assembly_receipt', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('stage', choices=('terminal', 'receptor', 'ligand'))
    parser.add_argument('--terminal', type=Path)
    args = parser.parse_args()
    args.output.mkdir()
    observed = json.loads(args.assembly_receipt.read_text())
    input_file = args.assembly_receipt.with_name('observed.h5msm')
    assert digest(input_file.read_bytes()) == observed['observed_h5msm_sha256']
    assembly = msm.h5msm.read(input_file)
    if args.stage == 'terminal':
        complete_receptor(observed['case'], assembly, args.output)
        return
    if args.stage == 'receptor':
        terminal_summary = json.loads(
            args.terminal.with_name('terminal-summary.json').read_text()
        )
        assert digest(args.terminal.read_bytes()) == terminal_summary['h5msm_sha256']
        outcome = apply_receptor(
            observed['case'], assembly, msm.h5msm.read(args.terminal), args.output
        )
    else:
        outcome = apply_ligand(
            observed['case'],
            assembly,
            observed['verified']['target_atom_indices'],
            args.output,
        )
    save(args.output, 'summary', outcome)


if __name__ == '__main__':
    main()
