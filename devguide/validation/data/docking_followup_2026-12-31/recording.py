"""Reopen two native decisions with caller-owned Recorda sessions."""

import gzip
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pyunitwizard as puw
import recorda

import bindingmt as bmt

BASE = Path(__file__).resolve().parent.parent / 'docking_workflows_2026-12-31'


def read(path):
    data = path.read_bytes()
    return json.loads(gzip.decompress(data) if path.suffix == '.gz' else data)


def core(data):
    folder = data / 'docking-workflows-20261231/results/extended/gal-amide'
    ligand = read(folder / 'poses.json')
    item = ligand['rows'][0]
    pose = bmt.DockingPose(
        puw.quantity(item['coordinates_nm'], 'nm'),
        pose_id=item['id'],
        partner_state_id='amide',
        receptor_state_id='three',
    )
    kwargs = dict(
        pose=pose,
        reference=puw.quantity(np.load(folder / 'reference_nm.npy'), 'nm'),
        pose_atom_indices=ligand['starts']['amide']['pose_atom_indices'],
        reference_atom_indices=ligand['source_indices'],
        reference_id=ligand['frame'],
        core_treatment='free',
        reference_info=dict(
            trace_sha256=ligand['trace_sha256'], water_triples=item['waters']
        ),
    )
    return kwargs, item['measurement']


def compare(data):
    ie = data / 'iep-transfer-20261229'
    sc = data / 'water-screen-20261231/results'
    runs = {
        '1UW6-123': dict(
            result=bmt.DockingResult.from_dict(
                read(data / 'ad4-adapter-20261229/results/hydrated.json.gz')
            ),
            classification=read(data / 'water-sites-20261229/results/sites.json'),
            screen=read(sc / '1UW6-123.json'),
        )
    }
    for seed, ligand in read(ie / 'analysis/ligand.json')['hydrated'].items():
        key = '1IEP-' + seed
        runs[key] = dict(
            result=bmt.DockingResult.from_dict(
                read(ie / f'results/hydrated-{seed}.json.gz')
            ),
            classification=read(ie / f'analysis/classification-{seed}.json'),
            evaluation=read(ie / f'analysis/water-{seed}.json'),
            screen=read(sc / (key + '.json')),
            ligand_evaluation=ligand,
        )
    return dict(water_runs=runs), read(BASE / 'comparison.json')


def capture(fn, kwargs, expected):
    assert fn(**kwargs) == expected
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / 'owner.jsonl'
        with recorda.session('owner', path=path):
            with recorda.call('before'):
                pass
            native, view = fn(**kwargs, return_recorda=True)
            with recorda.call('after'):
                pass
        assert native == expected
        assert view == recorda.inspect_operation(path, view.operation_id)
        root, *children = view.operations
        assert root['name'] == 'bindingmt.' + fn.__name__
        ids = {op['id'] for op in view.operations}
        assert not {'before', 'after'}.intersection(op['name'] for op in children)
        assert all(op['parent_id'] in ids for op in children)
        return dict(
            name=root['name'],
            implementation=root['implementation'],
            parameters=root['parameters'],
            inputs=root['inputs'],
            summary=root['outputs']['decision'],
            children=[op['name'] for op in children],
        )


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep checks enabled.')
    sys.modules['vina'] = None
    data = Path(sys.argv[1])
    rows = [
        capture(bmt.evaluate_core_motion, *core(data)),
        capture(bmt.compare_water_docking, *compare(data)),
    ]
    assert rows[0]['summary']['pairs'] == 44
    assert rows[1]['summary']['reference_status'] == {'compared': 5, 'not_supplied': 2}
    assert rows[1]['summary']['site_occurrences']['matches'] == 3
    print([len(r['children']) for r in rows])
    Path(sys.argv[2]).write_text(json.dumps(rows, indent=2, allow_nan=False) + '\n')
