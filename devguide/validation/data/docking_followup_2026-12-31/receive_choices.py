"""Reproduce the old panel without using it to train or select a query."""

import json
import sys
from hashlib import sha256
from pathlib import Path

import numpy as np

from devtools.pose_choices import evaluate_choices, freeze_choices, search_ledger

MANIFEST = 'cf682006e41f620f65c9c85ef645102a74f235fb4ef39b47f758f20b9768a189'
HERE = Path(__file__).resolve().parent


def intake():
    """Keep every pre-registered search without assigning a docking outcome."""
    registration = json.loads(
        (HERE.parent / 'docking_workflows_2026-12-31/slots.json').read_bytes()
    )
    readiness = json.loads((HERE / 'admission.json').read_bytes())
    slots = registration['slots']
    assert len(slots) == 18 and {s['key'] for s in slots} == set(readiness)
    assert all(readiness[s['key']]['admitted'] is False for s in slots)
    return search_ledger(
        slots,
        {s['search_id']: 'not_admitted' for s in slots},
        protocol=registration['protocol'],
    )


def receive(root, out):
    assert sha256((root / 'manifest.json').read_bytes()).hexdigest() == MANIFEST
    files = json.loads((root / 'manifest.json').read_bytes())['files']

    def read(name):
        data = (root / name).read_bytes()
        assert sha256(data).hexdigest() == files[name]['sha256']
        return json.loads(data)

    rows = read('records/saved_panel_comparison_2026-12-01.json')['rows']
    assert [r['index'] for r in rows] == list(range(24))
    slots = [dict(search_id=f'{r["index"]:03}', seed=r['seed']) for r in rows]
    keys = [s['search_id'] for s in slots]
    panel = search_ledger(slots, {k: read(f'rows/{k}/result.json') for k in keys})
    out.mkdir()

    def save(name, data):
        f = out / (name + '.json')
        f.write_text(json.dumps(data, indent=2, allow_nan=False) + '\n')
        return json.loads(f.read_bytes())

    panel = save('searches', panel)
    assert save('pending', intake()) == intake()
    choices = {
        row['search_id']: row['poses'][0]['pose_id'] for row in panel['searches']
    }
    frozen = save('first', freeze_choices(panel, choices, 'native-first'))
    reports = {k: read(f'rows/{k}/redocking.json') for k in keys}
    refs = {}
    for k, doc in reports.items():
        info = doc['reference']['declared_info']
        assert info['parent_result_sha256'] == files[f'rows/{k}/result.json']['sha256']
        refs[k] = dict(
            pose_indices=info['pose_written_indices'],
            reference_indices=info['observed_atom_indices'],
            coordinates=doc['reference']['coordinates'],
        )
    private = save('private', refs)
    check = evaluate_choices(panel, frozen, private)
    for row in check['rows']:
        expected = reports[row['search_id']]['poses']
        for actual, old in zip(row['poses'], expected, strict=True):
            for k in ('pose_id', 'rank', 'recovered'):
                assert actual[k] == old[k]
            np.testing.assert_allclose(actual['rmsd'], old['rmsd'], rtol=0, atol=1e-12)
    assert sum(len(r['poses']) for r in check['rows']) == 91
    assert (
        check['change']['kept_success'] == 17
        and check['opportunity']['later_only'] == 0
    )
    save('replay', check)
    print(check['opportunity'], check['change'])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep assertions enabled.')
    receive(Path(sys.argv[1]), Path(sys.argv[2]))
