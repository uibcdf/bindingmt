"""Read the canonical saved evaluations and compare the two registered cases."""

import argparse
import json
from hashlib import file_digest
from pathlib import Path

data = Path('devguide/validation/data/panel_0.4.0')
registration_path = data / 'registration_2026-11-30.json'
output_path = data / 'saved_panel_comparison_2026-12-01.json'
RECOVERY_KEYS = ('rank_one_recovered', 'top_five_recovered', 'any_returned_recovered')
first_receipts = (
    'execution_row_000_2026-11-30.json',
    'execution_row_001_2026-12-01.json',
)
batch_receipts = (
    'execution_rows_002_003_2026-12-01.json',
    'execution_rows_004_005_2026-12-01.json',
    'execution_rows_006_007_2026-12-01.json',
    'execution_rows_008_009_2026-12-01.json',
    'execution_rows_010_011_2026-12-01.json',
    'execution_rows_012_013_2026-12-01.json',
    'execution_row_014_2026-12-01.json',
    'execution_row_015_2026-12-01.json',
    'execution_rows_016_017_2026-12-01.json',
    'execution_rows_018_019_2026-12-01.json',
    'execution_rows_020_023_2026-12-01.json',
)


def read(path):
    return json.loads(path.read_bytes())


def artifact(path, expected=None):
    with path.open('rb') as stream:
        digest = file_digest(stream, 'sha256').hexdigest()
    record = {'path': str(path), 'sha256': digest, 'bytes': path.stat().st_size}
    if expected is not None:
        assert record['sha256'] == expected['sha256'], path
        if 'bytes' in expected:
            assert record['bytes'] == expected['bytes'], path
    return record


def file_for(receipt, name):
    declared = receipt['retained_files'][name]
    path = (
        Path(declared['path'])
        if 'path' in declared
        else Path(receipt['local_directory']) / name
    )
    return path, artifact(path, declared)


def compare(left, right):
    return {
        'left_row': left['index'],
        'right_row': right['index'],
        **{
            key: [left[key], right[key]]
            for key in (
                'rank_one_rmsd_angstrom',
                'minimum_rmsd_angstrom',
                *RECOVERY_KEYS,
            )
        },
    }


def verify_case_inputs(case):
    """Bind the saved comparison to the registered reference and backend axes."""
    frozen = {}
    for key in (
        'observed',
        'observed_h5msm',
        'receptor_summary',
        'ligand_summary',
        'expanded_receptor',
        'expanded_ligand',
        'receptor_pdbqt',
    ):
        expected = case[key]
        frozen[key] = artifact(Path(expected['path']), expected)
    arms = {}
    for arm in ('rigid', 'cut'):
        arms[arm] = {}
        for key in ('ligand_pdbqt', 'written_to_observed', 'writer_map'):
            expected = case[key][arm]
            arms[arm][key] = artifact(Path(expected['path']), expected)
    frozen['arms'] = arms
    frozen['box'] = case['box']
    return frozen


def index_receipts(registration_digest):
    indexed = {}
    receipts = {}
    for index, filename in enumerate(first_receipts):
        path = data / filename
        doc = read(path)
        assert doc['registration']['sha256'] == registration_digest, path
        indexed[index] = (path, doc)
        receipts[path] = artifact(path)
    for filename in batch_receipts:
        path = data / filename
        doc = read(path)
        assert doc['registration']['sha256'] == registration_digest, path
        for row in doc['completed_rows']:
            index = row['index']
            assert index not in indexed
            indexed[index] = (path, row)
        receipts[path] = artifact(path)
    assert set(indexed) == set(range(24)), sorted(indexed)
    return indexed, receipts


def read_saved_row(index, cfg, case, receipt_path, receipt):
    for param in ('case', 'arm', 'seed', 'exhaustiveness'):
        assert receipt.get(param, cfg[param]) == cfg[param]
    result_path, result_ref = file_for(receipt, 'row/result.json')
    eval_path, eval_ref = file_for(receipt, 'row/redocking.json')
    result = read(result_path)
    evaluation = read(eval_path)
    reference = evaluation['reference']['declared_info']
    assert reference['observed_h5msm_sha256'] == case['observed_h5msm']['sha256']
    assert reference['parent_result_sha256'] == result_ref['sha256']
    assert (
        reference['atom_map_sha256']
        == case['written_to_observed'][cfg['arm']]['sha256']
    )
    orbit = evaluation['criterion']
    assert (
        orbit['cutoff'] == 2.0
        and orbit['unit'] == 'angstrom'
        and orbit['comparison'] == '<='
    )
    assert orbit['alignment'] == orbit['symmetry_correction'] == 'none'
    assert (
        result['provenance']['backend_artifacts']['receptor']['sha256']
        == case['receptor_pdbqt']['sha256']
    )
    assert (
        result['provenance']['backend_artifacts']['partner']['sha256']
        == case['ligand_pdbqt'][cfg['arm']]['sha256']
    )
    poses = evaluation['poses']
    n_atoms = {'1HSG': 45, '1STP': 16}[cfg['case']]
    assert len(poses) == evaluation['n_poses'] == len(result['poses'])
    assert all(p['n_atoms'] == n_atoms for p in poses)
    flags = [p['rmsd'] <= orbit['cutoff'] for p in poses]
    assert flags == [p['recovered'] for p in poses]
    flags_by_rank = dict(
        zip(RECOVERY_KEYS, (any(flags[:1]), any(flags[:5]), any(flags)), strict=True)
    )
    assert [event['recovered'] for event in evaluation['top_n']] == list(
        flags_by_rank.values()
    )[:2]
    archive_key = [
        name
        for name in receipt['retained_files']
        if name.endswith('/relocated/docking.h5bdm')
    ]
    if poses:
        [name] = archive_key
        _, archive = file_for(receipt, name)
        result_replay = [
            name
            for name in receipt['retained_files']
            if name.startswith('replay-') and name.endswith('/result.json')
        ]
        evaluation_replay = [
            name
            for name in receipt['retained_files']
            if name.startswith('replay-') and name.endswith('/redocking.json')
        ]
        [rkey] = result_replay
        [ekey] = evaluation_replay
        _, saved_result_replay = file_for(receipt, rkey)
        _, saved_evaluation_replay = file_for(receipt, ekey)
        assert result_ref['sha256'] == saved_result_replay['sha256']
        assert eval_ref['sha256'] == saved_evaluation_replay['sha256']
        reopen = {
            'h5bdm': archive,
            'result': saved_result_replay,
            'evaluation': saved_evaluation_replay,
        }
    else:
        assert not archive_key
        [ekey] = [
            name
            for name in receipt['retained_files']
            if name.startswith('replay-') and name.endswith('/redocking.json')
        ]
        _, saved_evaluation_replay = file_for(receipt, ekey)
        assert eval_ref['sha256'] == saved_evaluation_replay['sha256']
        reopen = {
            'h5bdm': 'unavailable_empty_pose_set',
            'evaluation': saved_evaluation_replay,
        }
    return {
        'index': index,
        **{k: cfg[k] for k in ('case', 'arm', 'seed', 'exhaustiveness')},
        'status': 'completed_evaluated',
        'pose_count': len(poses),
        'comparison_atom_count': n_atoms,
        'rank_one_rmsd_angstrom': poses[0]['rmsd'] if poses else None,
        'minimum_rmsd_angstrom': min((p['rmsd'] for p in poses), default=None),
        **flags_by_rank,
        'receipt': str(receipt_path),
        'result': result_ref,
        'evaluation': eval_ref,
        'relocated_readback': reopen,
    }


def summarize_case(case, registered_case, all_rows):
    selected = [row for row in all_rows if row['case'] == case]
    assert len(selected) == 12
    groups = {(row['arm'], row['seed'], row['exhaustiveness']): row for row in selected}
    arms = {}
    for arm in ('rigid', 'cut'):
        arms[arm] = {}
        for effort in (1, 8):
            matching = [groups[arm, seed, effort] for seed in (7, 42, 2026)]
            arms[arm][str(effort)] = {
                'evaluated': len(matching),
                **{key: sum(row[key] for row in matching) for key in RECOVERY_KEYS},
            }
    arm_pairs = [
        dict(
            seed=seed,
            exhaustiveness=effort,
            **compare(groups['rigid', seed, effort], groups['cut', seed, effort]),
        )
        for seed in (7, 42, 2026)
        for effort in (1, 8)
    ]
    effort_pairs = [
        dict(arm=arm, seed=seed, **compare(groups[arm, seed, 1], groups[arm, seed, 8]))
        for arm in ('rigid', 'cut')
        for seed in (7, 42, 2026)
    ]
    first = selected[0]
    return {
        'registered_inputs': verify_case_inputs(registered_case),
        'planned': 12,
        'evaluated': len(selected),
        'returned_and_measured_poses': sum(row['pose_count'] for row in selected),
        'recovery_counts': arms,
        'matched_arms_rigid_then_cut': arm_pairs,
        'matched_effort_1_then_8': effort_pairs,
        'missing_pairs': {'arms': 0, 'effort': 0},
        'first_evaluable_row': first['index'],
        'first_independent_relocated_readback': first['relocated_readback'],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        '--check', action='store_true', help='verify the existing report byte for byte'
    )
    args = parser.parse_args()
    reg = read(registration_path)
    reg_file = artifact(registration_path)
    assert len(reg['rows']) == reg['planned_rows'] == 24
    indexed, receipts = index_receipts(reg_file['sha256'])
    all_rows = [
        read_saved_row(index, cfg, reg['cases'][cfg['case']], *indexed[index])
        for index, cfg in enumerate(reg['rows'])
    ]
    cases = {
        case: summarize_case(case, registered_case, all_rows)
        for case, registered_case in reg['cases'].items()
    }
    report = {
        'schema': 'bindingmt.dev.panel_0.4.0_saved_comparison@1',
        'date': '2026-12-01',
        'owner_issue': reg['owner_issue'],
        'registration': reg_file,
        'execution_receipts': [receipts[path] for path in sorted(receipts)],
        'ledger': {
            'planned': 24,
            'eligible': 24,
            'attempted': 24,
            'completed': 24,
            'evaluated': 24,
            'returned_and_measured_poses': sum(row['pose_count'] for row in all_rows),
        },
        'cases': cases,
        'rows': all_rows,
        'scope': {
            'comparison': 'positional RMSD within each registered complex, seed, arm and effort',
            'molecular_plausibility': 'unassessed by this panel comparison',
            'archive_custody': 'verified local checkout archives; shared custody pending',
            'source_candidate': 'full candidate qualification pending',
        },
    }

    encoded = json.dumps(report, indent=2, allow_nan=False) + '\n'
    if args.check:
        if output_path.read_bytes() != encoded.encode():
            parser.exit(1, f'{output_path} differs from the saved evaluations.\n')
    else:
        with output_path.open('x') as stream:
            stream.write(encoded)
    print(report['ledger'])
    for case, values in cases.items():
        print(case, values['returned_and_measured_poses'], values['recovery_counts'])


if __name__ == '__main__':
    main()
