"""Stage a longer pair in new scratch or inspect a completed pair without OpenMM."""

import argparse
import json
from hashlib import file_digest
from pathlib import Path

PARENT = 'd5af01282eb41cb84a72271ac299c4f103694dae379e3d718f0759b3bf14e30f'
PRIOR = 'c41940f59ef4ddfa221cdb6302760b8ebf65420ccae3df71a0f4aa3215c365cc'
CASES = ('181L', '187L')


def sha(path):
    with path.open('rb') as stream:
        return file_digest(stream, 'sha256').hexdigest()


def stage(target):
    source = Path(__file__).resolve().with_name('convergence.py')
    assert sha(source) == PARENT
    recipe = source.read_bytes()
    for before, after in (
        (b'BUDGET = 2048', b'BUDGET = 8192'),
        (b'history_stride=25,', b'history_stride=50,'),
    ):
        assert recipe.count(before) == 1
        recipe = recipe.replace(before, after)
    target.mkdir()
    # The original reader resolves its related inputs relative to its own file.
    (target / 'receive.py').symlink_to(source.with_name('receive.py'))
    script = target / 'extended.py'
    script.write_bytes(recipe)
    print('Staged recipe', sha(script))


def read(path):
    return json.loads(path.read_bytes())


def inspect(folder, pdb, *, extended):
    import recorda

    base = folder / pdb
    item = read(base / 'minimize.json')
    projection = read(base / 'projection.json')
    maps = read(base / 'maps.json')
    assert item['pdb'] == projection['pdb'] == pdb and projection['steps'] == 0
    assert (
        projection['carrier_sha256']
        == maps['carrier_sha256']
        == sha(base / 'relaxed.h5msm')
    )
    journal = recorda.inspect_operation(base / 'minimize.jsonl', item['operation_id'])
    assert journal.status == 'succeeded'
    for key in ('minimization', 'solvent_relaxation'):
        assert journal.operations[0]['outputs'][key] == item[key]
    run = item['minimization']
    fixed = item['solvent_relaxation']
    assert fixed['initial_system_sha256'] == projection['system_sha256']
    assert fixed['max_solute_displacement_nm'] == 0
    assert fixed['relative_constraint_tolerance'] == projection['tolerance']
    assert 0 <= run['final_constraint_error'] <= projection['tolerance']
    assert run['max_iterations'] == (8192 if extended else 2048)
    assert run['method'] == 'L-BFGS' and run['platform'] == 'CPU'
    history = item['optimizer_history']
    assert not history['truncated_by_limit'] and history['stride'] == (
        50 if extended else 25
    )
    rows = history['rows']
    last = rows[-1]
    assert (
        last['callback']
        == run['iterations']
        == len(rows) + history['omitted_callbacks']
    )
    assert last['objective_gradient_rms'] == run['force_rms_kj_mol_nm']
    assert (
        last['max_relative_constraint_error'] == run['last_reported_constraint_error']
    )
    threshold = run['force_tolerance_kj_mol_nm']
    sampled = [
        row['callback']
        for row in rows
        if row['objective_gradient_rms'] <= threshold
        and row['max_relative_constraint_error'] <= max(1e-4, projection['tolerance'])
    ]
    print(pdb, run['iterations'], run['stop_reason'], 'converged', run['converged'])
    print('Sampled callbacks meeting both criteria', sampled)
    print('Last gradient / tolerance', last['objective_gradient_rms'] / threshold)
    print(
        'Last reported and final water errors',
        last['max_relative_constraint_error'],
        run['final_constraint_error'],
    )
    print(
        'Phase starts',
        [(r['callback'], r['penalty_strength']) for r in rows if r['phase_start']],
    )
    print(
        'Mobile physical RMS in kJ/(mol*nm)',
        fixed['final_mobile_physical_force_rms_kj_mol_nm'],
    )
    print('Restoration', projection['max_displacement'])
    if not extended:
        assert (
            not sampled
            and run['stop_reason'] == 'iteration_budget'
            and run['converged'] is False
        )
    return item


def review(prior, extended):
    manifest = prior / 'SHA256SUMS'
    assert sha(manifest) == PRIOR
    for line in manifest.read_text().splitlines():
        expected, name = line.split('  ', 1)
        assert sha(prior / name) == expected
    for pdb in CASES:
        previous = inspect(prior, pdb, extended=False)
        if extended:
            current = inspect(extended, pdb, extended=True)
            for key in ('input_manifest_sha256', 'ligand_particle_indices'):
                assert previous[key] == current[key]
            for key in ('engine_version', 'force_measure', 'force_tolerance_kj_mol_nm'):
                assert previous['minimization'][key] == current['minimization'][key]
            for key in (
                'initial_system_sha256',
                'working_system_sha256',
                'initial_coordinates_nm_sha256',
                'dry_to_wet_map_sha256',
                'wet_to_particle_map_sha256',
                'box_nm',
            ):
                assert (
                    previous['solvent_relaxation'][key]
                    == current['solvent_relaxation'][key]
                )


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Verification requires assertions.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('prior', type=Path)
    action = parser.add_mutually_exclusive_group()
    action.add_argument('--stage', type=Path)
    action.add_argument('--compare', type=Path)
    args = parser.parse_args()
    review(args.prior, args.compare)
    if args.stage:
        stage(args.stage)
