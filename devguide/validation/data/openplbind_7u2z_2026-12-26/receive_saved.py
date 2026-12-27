"""Independently receive the one saved 7U2Z search after the Python equality failure."""

import argparse
import json
import runpy
from hashlib import file_digest
from pathlib import Path

import bindingmt as bmt

SEARCH = {
    'result.json': '783a861cb5be60a777635585d9dfa74d3998db433b6892ebc090700563ac1795',
    'requested.json': 'da9ff14fa1b07d9e1a36ccc9dd83fef18de0763336ef865b680b9e46463c8a62',
    'reference.json': '5d03e713f1847f2baed2eda70d62d9e10ea27866d5fe341a43485cd24faaa6d9',
}


def digest(path):
    with path.open('rb') as stream:
        return file_digest(stream, 'sha256').hexdigest()


def receive(inputs, original, output):
    """Create a separate receipt without changing the producer or requesting docking."""
    for name, expected in SEARCH.items():
        if digest(original / name) != expected:
            raise ValueError(f'Unexpected 7U2Z payload {name}')
    assert not (original / 'receipt.json').exists()
    request = json.loads((original / 'requested.json').read_bytes())
    producer = Path(__file__).resolve().with_name('redock.py')
    assert digest(producer) == request['recipe']
    operations = runpy.run_path(str(producer))
    plan, domain, protocol, _ = operations['registration'](inputs)
    assert plan == request['plan']
    record = json.loads((original / 'result.json').read_bytes())
    assert bmt.audit_result(record)['status'] == 'consistent'
    result = bmt.DockingResult.from_dict(record)
    # Compare to the bytes actually read, including every provenance field.
    dumped = json.dumps(result.to_dict(), indent=2, allow_nan=False) + '\n'
    assert dumped.encode() == (original / 'result.json').read_bytes()
    assert len(result.poses) == 5
    operations['verify_result'](inputs, result, plan, domain, protocol)
    native = record['provenance']['backend_output']
    assert native['energy_unit'] == 'kcal/mol'
    for pose, row in zip(result.poses, native['energies'], strict=True):
        assert len(row) == 5
        assert [pose.scores[k] for k in ('vina', 'inter', 'intra', 'torsion')] == row[
            :4
        ]
    output.mkdir()
    for name in SEARCH:
        (output / name).symlink_to((original / name).resolve())
    operations['save'](
        output / 'receipt.json',
        dict(
            result_sha256=SEARCH['result.json'],
            plan_sha256=digest(inputs / 'plan.json'),
            resolved_plan_sha256=digest(inputs / 'resolved-plan.json'),
            poses=len(result.poses),
            searches=1,
            runtime=request['runtime'],
            bindingmt=result.provenance['bindingmt_version'],
            molsysmt=result.provenance['molsysmt_version'],
            evidence='independent_readback_after_producer_assertion',
            receiver_sha256=digest(Path(__file__)),
            additional_searches=0,
            original_exit=1,
        ),
    )
    print('Five verified poses, byte-identical JSON and consistent captured inputs.')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Verification requires assertions.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('inputs', type=Path)
    parser.add_argument('original', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    receive(args.inputs, args.original, args.output)
