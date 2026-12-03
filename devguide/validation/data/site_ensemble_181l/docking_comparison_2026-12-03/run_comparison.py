"""Execute the frozen 181L job matrix, preserving each native outcome."""

import argparse
import json
import os
import platform
import sys
from fcntl import LOCK_EX, LOCK_NB, flock
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory
from time import perf_counter_ns, process_time_ns
from zipfile import ZipFile

import molsysmt as msm
import numpy as np
import pyunitwizard as puw
from preflight import (
    HERE,
    SPEC,
    digest,
    prepare_ligand_and_box,
    prepare_occurrence,
    prepare_p_xylene,
    validate_jobs,
)

import bindingmt as bmt

RECEIPT = json.loads((HERE / 'preflight-receipt.json').read_bytes())
PRESCRIPTION = HERE / 'prescription.json'


def read_json(path):
    return json.loads(path.read_bytes())


def write_record(path, payload):
    """Publish one validated-JSON payload atomically in the output filesystem."""
    if path.exists():
        raise FileExistsError(path)
    with NamedTemporaryFile(
        mode='w',
        encoding='utf-8',
        dir=path.parent,
        prefix=f'.{path.name}.',
        delete=False,
    ) as stream:
        temporary = Path(stream.name)
    try:
        with temporary.open('w', encoding='utf-8') as stream:
            json.dump(payload, stream, indent=2, allow_nan=False)
            stream.write('\n')
            stream.flush()
            os.fsync(stream.fileno())
        temporary.rename(path)
    finally:
        temporary.unlink(missing_ok=True)


def measure(function, *args, **kwargs):
    start_wall, start_cpu = perf_counter_ns(), process_time_ns()
    value = function(*args, **kwargs)
    return value, {
        'process_cpu_seconds': (process_time_ns() - start_cpu) / 1e9,
        'wall_seconds': (perf_counter_ns() - start_wall) / 1e9,
    }


def load_prepared(ensemble_zip, crystals_zip):
    """Rebuild all registered inputs and check their previously audited PDBQT."""
    ensemble_spec = SPEC['ensemble']
    assert digest(ensemble_zip) == ensemble_spec['zip_sha256']
    assert digest(PRESCRIPTION) == RECEIPT['prescription_sha256']
    assert version('vina') == SPEC['engine']['version']

    with TemporaryDirectory(prefix='bmt-181l-comparison-') as directory:
        scratch = Path(directory)
        with ZipFile(ensemble_zip) as archive:
            archive.extractall(scratch)
        manifest = scratch / '181l-site-ensemble-0.1/ensemble.json'
        archive = bmt.read_site_ensemble(
            manifest,
            manifest_sha256=ensemble_spec['manifest_sha256'],
            experimental=True,
        )
        assert (
            archive['reference_occurrence_id']
            == ensemble_spec['reference_occurrence_id']
        )
        assert set(archive['occurrences']) == set(ensemble_spec['occurrence_ids'])

        (observed, benzene, box), benzene_time = measure(prepare_ligand_and_box)
        (_, xylene, _), xylene_time = measure(prepare_p_xylene, crystals_zip, scratch)
        ligands = {'benzene': benzene, 'p-xylene': xylene}
        times = {
            'ligands': {'benzene': benzene_time, 'p-xylene': xylene_time},
            'receptors': {},
        }
        for name, ligand in ligands.items():
            assert ligand.state_id == SPEC['ligands'][name]['state_id']
            assert (
                sha256(ligand.to_pdbqt().encode()).hexdigest()
                == (RECEIPT['ligands'][name]['pdbqt_sha256'])
            )

        receptors = {}
        for member in archive['members']:
            identity = member['id']
            (prepared, admission), times['receptors'][identity] = measure(
                prepare_occurrence,
                manifest.parent / member['directory'],
                archive['occurrences'][identity],
                box,
            )
            expected = RECEIPT['occurrence_admission'][identity]
            assert all(
                admission[key] == expected[key]
                for key in ('carrier_sha256', 'structure_index', 'chemical_state_index')
            )
            assert [
                list(pair) for pair in admission['site_source_and_written_indices']
            ] == (expected['site_source_and_written_indices'])
            assert (
                sha256(prepared.to_pdbqt().encode()).hexdigest()
                == expected['pdbqt_sha256']
            )
            receptors[identity] = prepared
    return observed, ligands, receptors, box, times


def validate_result(record, job):
    assert record['job'] == job
    assert record['prescription_sha256'] == RECEIPT['prescription_sha256']
    result = record['result']
    audit = result['provenance']
    assert (
        audit['seed'] == job['seed']
        and audit['backend_version'] == SPEC['engine']['version']
    )
    assert result['problem_info']['metadata']['registered_job'] == job
    for field, key in (
        ('center', 'effective_center_angstrom'),
        ('size', 'effective_lengths_angstrom'),
    ):
        np.testing.assert_allclose(
            audit['backend_box'][field], SPEC['box'][key], rtol=0, atol=1e-10
        )
    assert audit['backend_box']['unit'] == 'angstrom'
    artifacts = audit['backend_artifacts']
    bmt.verify_captured_inputs(artifacts)
    assert (
        artifacts['receptor']['sha256']
        == (RECEIPT['occurrence_admission'][job['occurrence_id']]['pdbqt_sha256'])
    )
    assert (
        artifacts['partner']['sha256']
        == RECEIPT['ligands'][job['ligand']]['pdbqt_sha256']
    )
    assert len(result['poses']) <= SPEC['engine']['n_poses']
    assert record['dock_time']['process_cpu_seconds'] > 0
    return record


def run(ensemble_zip, crystals_zip, output):
    validate_jobs()
    affinity = sorted(os.sched_getaffinity(0))
    assert len(affinity) == 1
    output.mkdir(exist_ok=True)
    with (output / '.run.lock').open('a') as lock:
        flock(lock, LOCK_EX | LOCK_NB)
        jobs_dir = output / 'jobs'
        jobs_dir.mkdir(exist_ok=True)
        signature = {
            'prescription_sha256': digest(PRESCRIPTION),
            'recipe_sha256': digest(Path(__file__)),
            'host': platform.node(),
            'affinity': affinity,
            'nice': os.getpriority(os.PRIO_PROCESS, 0),
            'software': {
                'bindingmt': bmt.__version__,
                'molsysmt': msm.__version__,
                'vina': version('vina'),
                'rdkit': version('rdkit'),
                'python': sys.version.split()[0],
            },
        }
        signature_path = output / 'execution-profile.json'
        if signature_path.exists():
            assert read_json(signature_path) == signature
        else:
            write_record(signature_path, signature)

        _, ligands, receptors, box, times = load_prepared(ensemble_zip, crystals_zip)
        # Use a new numbered receipt for each preparation, including a resumed call.
        index = len(list(output.glob('preparation-*.json'))) + 1
        write_record(output / f'preparation-{index:02}.json', times)

        settings = {
            key: value
            for key, value in SPEC['engine'].items()
            if key not in {'name', 'version'}
        }
        settings['energy_range'] = puw.quantity(settings['energy_range'], 'kcal/mol')
        for number, job in enumerate(SPEC['jobs_in_execution_order'], 1):
            target = jobs_dir / f'{job["id"]}.json'
            if target.exists():
                validate_result(read_json(target), job)
                print(f'{number:02d}: verified existing {job["id"]}', flush=True)
                continue
            problem = bmt.DockingProblem(
                receptors[job['occurrence_id']],
                ligands[job['ligand']],
                box,
                metadata={
                    'occurrence_id': job['occurrence_id'],
                    'registered_job': job,
                    'ligand_state_id': ligands[job['ligand']].state_id,
                },
            )
            protocol = bmt.VinaProtocol(seed=job['seed'], **settings)
            print(f'{number:02d}: starting {job["id"]}', flush=True)
            result, timing = measure(bmt.dock, problem, protocol)
            record = {
                'job': job,
                'prescription_sha256': signature['prescription_sha256'],
                'execution_profile_sha256': digest(signature_path),
                'preparation_record': f'preparation-{index:02}.json',
                'dock_time': timing,
                'result': result.to_dict(),
            }
            write_record(target, record)
            validate_result(read_json(target), job)
            print(f'{number:02d}: saved {job["id"]} ({len(result)} poses)', flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('ensemble_zip', type=Path)
    parser.add_argument('crystals_zip', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    run(args.ensemble_zip, args.crystals_zip, args.output)


if __name__ == '__main__':
    main()
