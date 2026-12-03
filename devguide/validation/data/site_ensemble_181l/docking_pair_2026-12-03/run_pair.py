"""Exercise the archived 181L ensemble through native Vina and H5BDM."""

import argparse
import json
from hashlib import file_digest
from pathlib import Path
from zipfile import ZipFile

import molsysmt as msm
import numpy as np
import pyunitwizard as puw

import bindingmt as bmt
from bmt_test_support.qualify_chemical_templates import (
    load_181l_benzene,
    template_options,
)
from bmt_test_support.qualify_named_types import CHARGE, HYDROGEN, TYPING

HERE = Path(__file__).resolve().parent
SPEC = json.loads((HERE / 'prescription.json').read_bytes())


def digest(path):
    with path.open('rb') as stream:
        return file_digest(stream, 'sha256').hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def write(path, record):
    with path.open('x', encoding='utf-8') as stream:
        stream.write(json.dumps(record, indent=2, allow_nan=False) + '\n')


def coordinates(system, **options):
    return puw.get_value(msm.get(system, coordinates=True, **options), to_unit='nm')


def prepare_ligand_and_box():
    observed, template, _ = load_181l_benzene()
    match = np.column_stack((np.arange(6), np.arange(6)))
    applied = msm.physchem.apply_chemical_template(
        observed,
        **template_options(
            template,
            match,
            identity='Explicit heavy-only benzene SMILES template',
            uri='smiles:c1ccccc1',
            hydrogen_policy='stored_counts',
        ),
    )
    ligand = bmt.prepare_ligand(
        applied['molecular_system'],
        selection='all',
        state_id='181L-BNZ-explicit-benzene',
        hydrogen_options={**HYDROGEN, 'attribute_policy': 'intersection'},
        charge_options=CHARGE,
        typing_options=TYPING,
        active_torsion_bonds=[],
    )
    box = bmt.BoxRegion.from_points(
        msm.get(observed, coordinates=True)[0],
        padding=puw.quantity(**SPEC['search_box']['padding']),
    )
    return observed, ligand, box


def prepare_occurrence(folder, occurrence, box):
    path = folder / 'receptor.h5msm'
    system = msm.h5msm.read(str(path))
    site = read(folder / 'region.json')['projection']['exported_target_atom_indices']
    structure = occurrence['structure_index']
    assert structure == occurrence['chemical_state_index'] == 0 and len(site) == 35
    site_coordinates = coordinates(
        system, selection=site, structure_indices=[structure]
    )[0]
    assert all(box.contains(puw.quantity(point, 'nm')) for point in site_coordinates)
    names, elements = msm.get(system, element='atom', atom_name=True, atom_type=True)
    # PDBQT fixes the atom-name width. Retain original names on the archived carrier.
    rename = [
        {'atom_index': index, 'original': name, 'prepared': f'H{index:03X}'}
        for index, name in enumerate(names)
        if len(name) > 4
    ]
    assert all(elements[row['atom_index']] == 'H' for row in rename)
    if rename:
        msm.set(
            system,
            element='atom',
            selection=[row['atom_index'] for row in rename],
            atom_name=[row['prepared'] for row in rename],
        )
    prepared = bmt.prepare_receptor(
        system,
        selection='all',
        state_id=occurrence['occurrence_id'],
        charge_options=CHARGE,
        typing_options=TYPING,
    )
    charge = bmt.audit_preparation_charges(prepared)
    assert (
        charge['assessment'] == 'consistent' and abs(charge['total_charge'] - 8) < 1e-8
    )
    inverse = {
        atom: written
        for written, atom in enumerate(prepared.metadata['retained_atom_indices'])
    }
    written_site = [inverse[atom] for atom in site]
    np.testing.assert_array_equal(
        coordinates(prepared.to_molecular_system(), selection=written_site)[0],
        site_coordinates,
    )
    return prepared, {
        'occurrence_id': occurrence['occurrence_id'],
        'archive_structure_index': occurrence['archive_structure_index'],
        'structure_index': structure,
        'chemical_state_index': occurrence['chemical_state_index'],
        'carrier_sha256': digest(path),
        'site_source_and_written_indices': list(zip(site, written_site, strict=True)),
        'prepared_receptor_atoms': prepared.n_atoms,
        'generated_hydrogen_names_changed_for_pdbqt': len(rename),
        'total_charge_e': charge['total_charge'],
    }


def save_poses(target, result, receptor, ligand):
    if not len(result):
        return None
    protein = receptor.to_molecular_system()
    first = result.poses[0].metadata['prepared_atom_indices']
    atom_indices = [receptor.n_atoms + index for index in first]
    carrier = None
    for pose in result.poses:
        assert pose.metadata['prepared_atom_indices'] == first
        frame = msm.merge([protein, pose.to_molecular_system(ligand)], keep_ids=True)
        if carrier is None:
            carrier = frame
        else:
            msm.append_structures(
                carrier, frame, in_place=True, attribute_policy='strict'
            )
    return bmt.h5bdm.write_docking_result(
        target,
        result,
        carrier,
        pose_to_structure={index: index for index in range(len(result))},
        ligand_atom_indices=atom_indices,
    )


def run(zip_path, output):
    assert digest(zip_path) == SPEC['ensemble_zip_sha256']
    output.mkdir()
    relocated = output / 'source'
    with ZipFile(zip_path) as archive:
        # The expected digest admits this exact handoff before extracting it.
        archive.extractall(relocated)
    manifest = relocated / '181l-site-ensemble-0.1/ensemble.json'
    ensemble = bmt.read_site_ensemble(
        manifest, manifest_sha256=SPEC['ensemble_manifest_sha256'], experimental=True
    )
    assert len(ensemble['occurrences']) == 4
    assert ensemble['members'][1]['id'] == ensemble['reference_occurrence_id']
    assert ensemble['reference_occurrence_id'] == SPEC['jobs']['reference']
    observed, ligand, box = prepare_ligand_and_box()
    receptors = {}
    admission = {}
    for member in ensemble['members']:
        identity = member['id']
        receptors[identity], admission[identity] = prepare_occurrence(
            manifest.parent / member['directory'],
            ensemble['occurrences'][identity],
            box,
        )
    write(output / 'admission.json', {'box': box.to_dict(), 'occurrences': admission})

    settings = dict(SPEC['protocol'])
    settings['energy_range'] = puw.quantity(settings['energy_range'], 'kcal/mol')
    protocol = bmt.VinaProtocol(**settings)
    snapshots = {}
    ledger = {}
    for arm, identity in SPEC['jobs'].items():
        receptor = receptors[identity]
        problem = bmt.DockingProblem(
            receptor,
            ligand,
            box,
            metadata={'occurrence_id': identity, 'arm': arm, 'ligand': SPEC['ligand']},
        )
        result = bmt.dock(problem, protocol)
        write(output / f'{arm}-result.json', result.to_dict())
        bmt.verify_captured_inputs(result.provenance['backend_artifacts'])
        evaluation = bmt.evaluate_redocking(
            result,
            observed,
            rmsd_cutoff=puw.quantity(**SPEC['rmsd_cutoff']),
            reference_info={
                'pdb_id': '181L',
                'group_name': 'BNZ',
                'scope': 'observed_six_C',
            },
        )
        write(output / f'{arm}-evaluation.json', evaluation)
        snapshot = save_poses(output / f'{arm}.h5bdm', result, receptor, ligand)
        if snapshot is not None:
            snapshots[arm] = snapshot
        detail = {
            'occurrence_id': identity,
            'returned': len(result),
            'evaluated': evaluation['n_poses'],
            'backend': result.provenance['backend_version'],
            'backend_box': result.provenance['backend_box'],
            'timings': result.provenance['timings'],
            'first_pose': evaluation['first_pose'],
            'closest_pose': evaluation['closest_pose'],
            'snapshot_sha256': digest(snapshot) if snapshot is not None else None,
        }
        write(output / f'{arm}-outcome.json', detail)
        ledger[arm] = detail
    assert ledger['reference']['backend_box'] == ledger['sampled']['backend_box']
    ledger_path = output / 'pair-ledger.json'
    write(ledger_path, ledger)
    if len(snapshots) == 2:
        bmt.h5bdm.write_docking_study(
            output / 'study.h5bdm',
            snapshots=snapshots,
            assets={'pair_ledger': bmt.h5bdm.Asset(ledger_path, 'outcome_ledger')},
        )


def reopen(path):
    ledger = read(path / 'pair-ledger.json')
    receipt = {}
    for arm, record in ledger.items():
        if record['snapshot_sha256'] is None:
            receipt[arm] = {
                'occurrence_id': record['occurrence_id'],
                'verified_poses': 0,
            }
            continue
        source = path / f'{arm}.h5bdm'
        assert digest(source) == record['snapshot_sha256']
        with bmt.h5bdm.read(source) as archive:
            result = archive.read_docking_result()
            assert result.to_dict() == read(path / f'{arm}-result.json')
            assert (
                result.problem_info['metadata']['occurrence_id']
                == record['occurrence_id']
            )
            bindings = archive.verify_pose_bindings()
            assert len(bindings) == record['returned']
            receipt[arm] = {
                'occurrence_id': record['occurrence_id'],
                'verified_poses': len(bindings),
            }
    if (path / 'study.h5bdm').is_file():
        with bmt.h5bdm.read(path / 'study.h5bdm') as study:
            assert tuple(study.entry_names) == tuple(ledger)
            for arm, record in ledger.items():
                result = study.read_docking_result(entry=arm)
                assert result.to_dict() == read(path / f'{arm}-result.json')
                assert len(study.verify_pose_bindings(entry=arm)) == record['returned']
    write(path / 'readback.json', receipt)
    print(json.dumps(receipt, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    subcommands = parser.add_subparsers(dest='command', required=True)
    start = subcommands.add_parser('run')
    start.add_argument('zip_path', type=Path)
    start.add_argument('output', type=Path)
    readback = subcommands.add_parser('reopen')
    readback.add_argument('output', type=Path)
    args = parser.parse_args()
    if args.command == 'run':
        run(args.zip_path, args.output)
    else:
        reopen(args.output)
