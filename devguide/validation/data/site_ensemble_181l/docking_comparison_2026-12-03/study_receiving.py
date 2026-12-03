"""Verify a portable 181L study and recompute its registered comparisons."""

import argparse
import json
from hashlib import file_digest, sha256
from math import isfinite
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import bindingmt as bmt

ARMS = ('ensemble', 'reference_only')
SEARCH_LEVELS = ('first', 'top_three', 'any')
TIMES = ('process_cpu_seconds', 'wall_seconds')


def read_json(path):
    return json.loads(path.read_bytes())


def file_sha(path):
    with path.open('rb') as stream:
        return file_digest(stream, 'sha256').hexdigest()


def aggregate(prescription, records, evaluations, preparation):
    """Recalculate search outcomes and CPU parity using the registered blocks."""
    by_id = {row['job']['id']: row for row in records}
    totals, blocks = {}, {}
    for ligand in prescription['ligands']:
        subset = [
            job
            for job in prescription['jobs_in_execution_order']
            if job['ligand'] == ligand
        ]
        totals[ligand] = {}
        blocks[ligand] = {}
        for descriptor in prescription['paired_blocks']:
            block = descriptor['id']
            arms = {}
            for arm in ARMS:
                selection = [
                    job
                    for job in subset
                    if job['block'] == block and arm in job['arms']
                ]
                present = [job for job in selection if job['id'] in by_id]
                row = arm_details(present, by_id, evaluations)
                row['planned'] = len(selection)
                row['complete'] = len(selection) == len(present)
                arms[arm] = row
            blocks[ligand][block] = {
                'arms': arms,
                'ensemble_to_reference_cpu_ratio': cpu_ratio(arms),
            }
        for arm in ARMS:
            selection = [job for job in subset if arm in job['arms']]
            present = [job for job in selection if job['id'] in by_id]
            row = arm_details(present, by_id, evaluations)
            row['planned'] = len(selection)
            row['complete'] = len(selection) == len(present)
            receptor_ids = {job['occurrence_id'] for job in selection}
            row['cold_preparation'] = {
                key: preparation['ligands'][ligand][key]
                + sum(
                    preparation['receptors'][occ][key] for occ in sorted(receptor_ids)
                )
                for key in TIMES
            }
            row['cold_cost'] = {
                key: row['cold_preparation'][key] + row['dock_time'][key]
                for key in TIMES
            }
            totals[ligand][arm] = row

    benzene = blocks['benzene']
    complete = all(
        arms['complete'] for data in benzene.values() for arms in data['arms'].values()
    )
    ratio = cpu_ratio(totals['benzene']) if complete else None
    parity = 0.90 <= ratio <= 1.10 if ratio is not None else None
    paired = []
    for block, data in benzene.items():
        ensemble, reference = (data['arms'][arm]['recovery']['any'] for arm in ARMS)
        paired.append(
            {
                'block': block,
                'ensemble_recovered': bool(ensemble),
                'reference_only_recovered': bool(reference),
                'complete': all(row['complete'] for row in data['arms'].values()),
            }
        )
    ensemble_wins = sum(
        row['ensemble_recovered'] and not row['reference_only_recovered']
        for row in paired
    )
    reference_wins = sum(
        row['reference_only_recovered'] and not row['ensemble_recovered']
        for row in paired
    )
    return {
        'distinct_completed_jobs': len(by_id),
        'total_original_poses': sum(
            len(record['result']['poses']) for record in records
        ),
        'totals': totals,
        'blocks': blocks,
        'benzene_primary': {
            'paired_blocks': paired,
            'ensemble_only_blocks': ensemble_wins,
            'reference_only_blocks': reference_wins,
            'cpu_ratio': ratio,
            'cost_parity': parity,
            'registered_benefit_met': bool(
                ensemble_wins and not reference_wins and parity
            )
            if complete
            else None,
        },
    }


def arm_details(jobs, by_id, evaluations):
    results = [by_id[job['id']] for job in jobs]
    row = {
        'completed': len(jobs),
        'pose_count': sum(len(item['result']['poses']) for item in results),
        'empty_results': sum(not item['result']['poses'] for item in results),
        'native_docking_wall_seconds': sum(
            item['result']['provenance']['timings']['phases']['native_docking']
            for item in results
        ),
        'dock_time': {
            key: sum(item['dock_time'][key] for item in results) for key in TIMES
        },
        'recovery': None,
        'fixed_name_recovery': None,
    }
    evaluated = [
        evaluations[job['id']]
        for job in jobs
        if evaluations[job['id']]['recovery'] is not None
    ]
    if evaluated:
        for field in ('recovery', 'fixed_name_recovery'):
            row[field] = {
                level: sum(item[field][level] for item in evaluated)
                for level in SEARCH_LEVELS
            }
    return row


def cpu_ratio(arms):
    ensemble, reference = (
        arms[arm]['dock_time']['process_cpu_seconds'] for arm in ARMS
    )
    return ensemble / reference if reference else None


def verify_evaluation(record, declared, criterion):
    poses = record['result']['poses']
    assert [(row['pose_id'], row['rank']) for row in poses] == [
        (row['pose_id'], row['rank']) for row in declared['scores']
    ]
    if record['job']['ligand'] != criterion['ligand']:
        assert declared['recovery'] is declared['fixed_name_recovery'] is None
        return
    evaluation = declared['evaluation']
    cutoff = criterion['cutoff']['value']
    assert criterion['cutoff']['unit'] == 'angstrom'
    assert evaluation['criterion']['cutoff'] == cutoff
    assert evaluation['n_poses'] == len(poses)
    corrected = evaluation['symmetry_evaluation']['poses'] if poses else []
    for rows, field in (
        (evaluation['poses'], 'fixed_name_recovery'),
        (corrected, 'recovery'),
    ):
        assert [(row['pose_id'], row['rank']) for row in rows] == [
            (row['pose_id'], row['rank']) for row in poses
        ]
        assert all(isfinite(row['rmsd']) and row['rmsd'] >= 0 for row in rows)
        recovered = [row['rmsd'] <= cutoff for row in rows]
        assert recovered == [row['recovered'] for row in rows]
        assert declared[field] == dict(
            zip(
                SEARCH_LEVELS,
                (any(recovered[:1]), any(recovered[:3]), any(recovered)),
                strict=True,
            )
        )


def verify_study(path, receipt):
    with TemporaryDirectory(prefix='bmt-181l-study-reader-') as directory:
        scratch = Path(directory)
        names = ('prescription', 'ledger', 'summary', 'native_runs')
        files = {name: scratch / name for name in names}
        with bmt.h5bdm.read(path) as study:
            for role, filename in files.items():
                study.extract_asset(role, filename)
            specification = read_json(files['prescription'])
            ledger = read_json(files['ledger'])
            assert ledger['prescription_sha256'] == file_sha(files['prescription'])
            with ZipFile(files['native_runs']) as native:
                jobs = specification['jobs_in_execution_order']
                assert len(jobs) == len(ledger['jobs'])
                assert set(native.namelist()) == {
                    f'jobs/{job["id"]}.json' for job in jobs
                }
                records = []
                for job, declaration in zip(jobs, ledger['jobs'], strict=True):
                    name = f'jobs/{job["id"]}.json'
                    raw = native.read(name)
                    assert (
                        declaration['job'] == job
                        and declaration['source_sha256'] == sha256(raw).hexdigest()
                    )
                    record = json.loads(raw)
                    assert record['job'] == job
                    assert (
                        record['prescription_sha256'] == ledger['prescription_sha256']
                    )
                    assert (
                        record['execution_profile_sha256']
                        == ledger['execution_profile_sha256']
                    )
                    assert (
                        record['result']['problem_info']['metadata']['registered_job']
                        == job
                    )
                    assert record['result']['provenance']['seed'] == job['seed']
                    bmt.verify_captured_inputs(
                        record['result']['provenance']['backend_artifacts']
                    )
                    verify_evaluation(
                        record,
                        ledger['evaluations'][job['id']],
                        specification['recovery'],
                    )
                    records.append(record)
            readbacks = {}
            by_id = {row['job']['id']: row for row in records}
            assert set(study.entry_names) == set(ledger['named_entries'])
            for entry in study.entry_names:
                expected = ledger['named_entries'][entry]
                original = by_id[expected['job_id']]['result']
                result = study.read_docking_result(entry=entry)
                assert result.to_dict() == original
                bindings = study.verify_pose_bindings(entry=entry)
                assert len(bindings) == expected['mapped_poses']
                carrier = study.read_molecular_system(entry=entry)
                analyses = {
                    name: {
                        'evaluated_frames': provider.evaluated_structure_indices.tolist(),
                        'occurrences': int(provider.n_interactions),
                    }
                    for name, provider in carrier.interactions.items()
                }
                assert analyses == expected['analyses']
                readbacks[entry] = {
                    'job_id': expected['job_id'],
                    'mapped_poses': len(bindings),
                    'original_poses': len(result),
                    'analyses': analyses,
                }
        rebuilt = aggregate(
            specification, records, ledger['evaluations'], ledger['cold_preparation']
        )
        assert read_json(files['summary']) == rebuilt
        with receipt.open('x', encoding='utf-8') as stream:
            json.dump(
                {
                    'bindingmt': bmt.__version__,
                    'study_sha256': file_sha(path),
                    'verified_native_jobs': len(records),
                    'verified_original_poses': rebuilt['total_original_poses'],
                    'verified_named_entries': readbacks,
                    'summary_recomputed': True,
                },
                stream,
                indent=2,
                allow_nan=False,
            )
            stream.write('\n')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('study', type=Path)
    cli.add_argument('receipt', type=Path)
    arguments = cli.parse_args()
    verify_study(arguments.study, arguments.receipt)
