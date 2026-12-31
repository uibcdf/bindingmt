"""Inspect a native parent, actual MolSysMT children and a refusal offline."""

import gzip
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import recorda

import bindingmt as bmt

READER = 'molsysmt.form.string_pdbqt_text.read_hydrated_poses'


def replay(data):
    example = data / 'water-docking-20261228/reference/example'
    result = bmt.DockingResult.from_dict(
        json.loads(
            gzip.decompress(
                (data / 'ad4-adapter-20261229/results/hydrated.json.gz').read_bytes()
            )
        )
    )
    expected = json.loads(
        (data / 'water-sites-20261229/results/sites.json').read_bytes()
    )
    script = example / 'autodock_scripts/dry.py'
    water = example / 'hydrated_docking/solution/1uw6_receptor.W.map'
    with TemporaryDirectory() as scratch:
        path = Path(scratch) / 'water.jsonl'
        with recorda.session('workflow', path=path):
            with recorda.call('before'):
                pass
            native, view = bmt.classify_water_sites(
                result, dry_script=script, water_map=water, return_recorda=True
            )
            with recorda.call('after'):
                pass
            try:
                bmt.classify_water_sites(result, dry_script=script, water_map=script)
            except bmt.exceptions.ArgumentError as exc:
                assert exc.extra['arg_name'] == 'water_map'
            else:
                raise AssertionError('Rejected map was accepted')
        assert native == expected
        reopened = recorda.inspect_operation(path, view.operation_id)
        assert reopened == view
        root = view.operations[0]
        assert root['name'] == 'bindingmt.classify_water_sites'
        assert root['inputs']['declared_raw_sha256'] == expected['raw_sha256']
        assert root['inputs']['declared_map_sha256'] == expected['water_map_sha256']
        assert root['parameters']['method'] == expected['method']
        summary = root['outputs']['decision']
        assert summary['counts'] == expected['counts'] and summary['models'] == 2
        children = view.operations[1:]
        assert all(c['name'].startswith('molsysmt.') for c in children)
        readers = [c for c in children if c['name'] == READER]
        assert len(readers) == 2
        for child in readers:
            assert child['parent_id'] == view.operation_id
            assert recorda.inspect_operation(path, child['id']).operations[0] == child
        owners = [
            op for op in recorda.inspect(path).operations if op['name'] == root['name']
        ]
        assert len(owners) == 2 and owners[1]['status'] == 'failed'
        return dict(
            recorda=recorda.__version__,
            implementation=root['implementation'],
            method=root['parameters'],
            pins=root['inputs'],
            decision=summary,
            provider_operations=[child['name'] for child in children],
            rejection=owners[1]['outputs'],
        )


if __name__ == '__main__':
    sys.modules['vina'] = None
    print(recorda.__file__)
    Path(sys.argv[2]).write_text(json.dumps(replay(Path(sys.argv[1])), indent=2) + '\n')
