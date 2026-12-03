"""Evaluate the frozen search records and package the mapped 181L study."""

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

import molsysmt as msm
import pyunitwizard as puw
from run_comparison import (
    PRESCRIPTION,
    SPEC,
    digest,
    load_prepared,
    read_json,
    validate_result,
    write_record,
)
from run_pair import save_poses
from study_receiving import ARMS, SEARCH_LEVELS, aggregate

import bindingmt as bmt


def outcomes(rows):
    recovered = [row['recovered'] for row in rows]
    return dict(
        zip(
            SEARCH_LEVELS,
            (any(recovered[:1]), any(recovered[:3]), any(recovered)),
            strict=True,
        )
    )


def evaluate_record(record, benzene):
    result = bmt.DockingResult.from_dict(record['result'])
    scores = [
        {'pose_id': pose.pose_id, 'rank': pose.rank, 'native_scores': dict(pose.scores)}
        for pose in result.poses
    ]
    if record['job']['ligand'] != SPEC['recovery']['ligand']:
        return {'scores': scores, 'recovery': None, 'fixed_name_recovery': None}

    symmetry = {'molecular_system': benzene} if len(result) else None
    evaluation = bmt.evaluate_redocking(
        result,
        benzene,
        rmsd_cutoff=puw.quantity(**SPEC['recovery']['cutoff']),
        top_n=(1, 3, 5),
        reference_info={
            'pdb_id': '181L',
            'group_name': 'BNZ',
            'scope': 'observed_six_C',
        },
        symmetry_options=symmetry,
    )
    assert evaluation['n_poses'] == len(result)
    corrected = evaluation['symmetry_evaluation']['poses'] if len(result) else []
    if corrected:
        assert (
            len(
                evaluation['symmetry_evaluation']['correspondences'][
                    'atom_correspondences'
                ]
            )
            == 12
        )
    return {
        'scores': scores,
        'recovery': outcomes(corrected),
        'fixed_name_recovery': outcomes(evaluation['poses']),
        'evaluation': evaluation,
    }


def analysed_snapshot(path, result, receptor, ligand):
    """Study pose zero only, with the existing dry interfacial E4 methods."""
    pose = result.poses[0]
    partner = pose.to_molecular_system(ligand)
    carrier = msm.merge([receptor.to_molecular_system(), partner], keep_ids=True)
    pose_atoms = [
        receptor.n_atoms + index for index in pose.metadata['prepared_atom_indices']
    ]
    scope = {
        'selection': list(range(receptor.n_atoms)),
        'selection_2': pose_atoms,
        'selection_mode': 'between',
        'structure_indices': [0],
        'chemical_state': 'structure',
        'pbc': False,
    }
    carrier.interactions = {
        'hbonds': msm.interactions.hbonds.get_hbonds(
            carrier,
            **scope,
            method='baker_hubbard',
            profile='nitrogen_oxygen',
            distance_threshold=puw.quantity(0.25, 'nm'),
            angle_threshold=puw.quantity(120, 'degree'),
        ),
        'hydrophobic': msm.interactions.hydrophobic.get_hydrophobic_interactions(
            carrier,
            **scope,
            method='atom_pair_distance',
            profile='smarts_hydrophobic_atoms',
            distance_threshold=puw.quantity(0.45, 'nm'),
        ),
    }
    binding = bmt.bind_interactions(
        result,
        carrier,
        pose_index=0,
        pose_atom_indices=pose_atoms,
        partner_state_id=ligand.state_id,
        receptor_state_id=receptor.state_id,
        assume_aligned=True,
    )
    bmt.h5bdm.write_pose_interactions(path, binding)
    return {
        name: {
            'evaluated_frames': analysis.evaluated_structure_indices.tolist(),
            'occurrences': int(analysis.n_interactions),
        }
        for name, analysis in carrier.interactions.items()
    }


def put_snapshots(records, receptors, ligands, directory):
    # Choose first nonempty exclusive job in registration order per ligand and arm.
    # Benzene maps position zero for interactions; PXY retains all mapped positions.
    snapshots, entries = {}, {}
    for ligand_name, ligand in ligands.items():
        for arm in ARMS:
            record = next(
                row
                for row in records
                if row['job']['ligand'] == ligand_name
                and row['job']['arms'] == [arm]
                and row['result']['poses']
            )
            job = record['job']
            result = bmt.DockingResult.from_dict(record['result'])
            receptor = receptors[job['occurrence_id']]
            key = f'{ligand_name}_{arm}'
            path = directory / f'{key}.h5bdm'
            print(f'mapping {key}: {job["id"]}', flush=True)
            if ligand_name == 'benzene':
                analyses = analysed_snapshot(path, result, receptor, ligand)
                mapped_poses = 1
            else:
                save_poses(path, result, receptor, ligand)
                analyses = {}
                mapped_poses = len(result)
            entries[key] = {
                'job_id': job['id'],
                'original_poses': len(result),
                'mapped_poses': mapped_poses,
                'analyses': analyses,
            }
            snapshots[key] = path
    return snapshots, entries


def package(ensemble_zip, crystals_zip, native_directory, output):
    output.mkdir()
    profile_path = native_directory / 'execution-profile.json'
    fingerprint = digest(profile_path)
    jobs = []
    records = []
    with ZipFile(output / 'native_runs.zip', 'x', compression=ZIP_DEFLATED) as zipped:
        for job in SPEC['jobs_in_execution_order']:
            path = native_directory / 'jobs' / f'{job["id"]}.json'
            record = validate_result(read_json(path), job)
            assert record['execution_profile_sha256'] == fingerprint
            records.append(record)
            jobs.append({'job': job, 'source_sha256': digest(path)})
            zipped.write(path, f'jobs/{path.name}')

    _, ligands, receptors, _, _ = load_prepared(ensemble_zip, crystals_zip)
    benzene = ligands['benzene'].to_molecular_system()
    evaluations = {}
    for record in records:
        job_id = record['job']['id']
        evaluations[job_id] = evaluate_record(record, benzene)
        print(f'evaluated {job_id}', flush=True)

    # Use the first measured preparation of every required input, never
    # preparation timings from this packaging process.
    preparation = read_json(native_directory / 'preparation-01.json')
    summary = aggregate(SPEC, records, evaluations, preparation)
    write_record(output / 'summary.json', summary)
    with TemporaryDirectory(prefix='bmt-181l-snapshots-', dir=output) as directory:
        snapshots, entries = put_snapshots(records, receptors, ligands, Path(directory))
        ledger = {
            'prescription_sha256': digest(PRESCRIPTION),
            'execution_profile': read_json(profile_path),
            'execution_profile_sha256': fingerprint,
            'jobs': jobs,
            'cold_preparation': preparation,
            'evaluations': evaluations,
            'named_entries': entries,
        }
        ledger_path = output / 'ledger.json'
        write_record(ledger_path, ledger)
        sources = {
            'prescription': bmt.h5bdm.Asset(PRESCRIPTION, 'study_prescription'),
            'ledger': bmt.h5bdm.Asset(ledger_path, 'outcome_ledger'),
            'summary': bmt.h5bdm.Asset(output / 'summary.json', 'comparison_summary'),
            'native_runs': bmt.h5bdm.Asset(
                output / 'native_runs.zip', 'native_runs_zip'
            ),
        }
        bmt.h5bdm.write_docking_study(
            output / 'study.h5bdm', snapshots=snapshots, assets=sources
        )


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('ensemble_zip', type=Path)
    parser.add_argument('crystals_zip', type=Path)
    parser.add_argument('native_directory', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    package(args.ensemble_zip, args.crystals_zip, args.native_directory, args.output)
