"""Run one registered arm of the 1IEP transfer check with the public backend."""

import argparse
import gzip
import json
from pathlib import Path

import molsysmt as msm
from freeze import HERE, digest, search_box

import bindingmt as bmt

PROTOCOL = '7f5120a49b95f3f4c272a8657c58a8f215d36dcb86a59ac9829d3f8fb2db3cdc'


def registration():
    path = HERE / 'protocol.json'
    if digest(path) != PROTOCOL:
        raise ValueError('Registration changed')
    return json.loads(path.read_bytes())


def run(folder, destination, seed, arm):
    import vina

    plan = registration()
    protocol = plan['protocol']
    assert vina.__version__ == protocol['backend_version']
    assert seed in protocol['seeds'] and arm in protocol['arms']
    for name, checksum in plan['input_sha256'].items():
        assert digest(folder / name) == checksum
    wet = folder / 'hydrated.pdbqt'
    projection = msm.form.file_pdbqt.read_hydrated_poses(wet)
    assert projection['report']['physical_sha256'] == plan['ligand']['physical_sha256']
    hydrated = arm == 'hydrated'
    maps = plan['maps']
    problem = bmt.DockingProblem(
        folder / maps['receptor_pdbqt'],
        wet if hydrated else projection['physical_pdbqt_text'],
        search_box(maps),
        metadata={
            'receptor_state_id': '1iep-A',
            'partner_state_id': 'STI-A201-prepared',
        },
    )
    backend = bmt.VinaBackend.from_autodock4_maps(
        folder / maps['map_prefix'], expected_sha256=maps['sha256'], hydrated=hydrated
    )
    settings = bmt.VinaProtocol(seed=seed, **protocol['settings'])
    print(
        'Starting',
        arm,
        seed,
        'BindingMT',
        bmt.__file__,
        bmt.__version__,
        'Vina',
        vina.__file__,
        flush=True,
    )
    result = bmt.dock(problem, settings, backend=backend)
    record = result.to_dict()
    output = destination / f'{arm}-{seed}.json.gz'
    with output.open('xb') as stream:
        stream.write(
            gzip.compress(json.dumps(record, allow_nan=False).encode(), mtime=0)
        )
    assert bmt.audit_result(record)['status'] == 'consistent'
    print(
        arm,
        seed,
        'returned',
        len(result),
        'poses in',
        result.provenance['elapsed_seconds'],
        'seconds',
        digest(output),
    )


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    parser.add_argument('seed', type=int)
    parser.add_argument('arm')
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError('Keep validation assertions enabled.')
    run(args.folder.resolve(), args.destination.resolve(), args.seed, args.arm)
