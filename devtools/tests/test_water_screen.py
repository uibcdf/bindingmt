"""Reconcile the independent geometry check with the saved AD4 decisions."""

import json
from collections import Counter
from hashlib import sha256
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / 'devguide/validation/data'


def test_saved_site_populations():
    raw = (DATA / 'water_screen_2026-12-31/observations.json').read_bytes()
    assert (
        sha256(raw).hexdigest()
        == '531cec2470040f03a68bd4ffb3a2ec71033e6f71c8ca637defca5769dff76258'
    )
    screens = json.loads(raw)
    reference = json.loads(
        (DATA / 'iep_transfer_2026-12-29/observations.json').read_bytes()
    )
    comparisons = {
        s['seed']: s['water'] for s in reference['searches'] if s['arm'] == 'hydrated'
    }
    assert [(s['entry'], s['seed']) for s in screens] == [
        ('1UW6', 123),
        ('1IEP', 123),
        ('1IEP', 124),
        ('1IEP', 125),
    ]
    counts = Counter()
    conflicts = Counter()
    for screen in screens:
        poses = screen['poses']
        assert sum(len(p['retained']) for p in poses) == screen['counts']['retained']
        counts.update(screen['counts'])
        if screen['entry'] == '1IEP':
            expected = comparisons[screen['seed']]
            assert expected['counts'] == screen['counts']
            for pose, observed in zip(poses, expected['poses'], strict=True):
                assert pose['retained'] == observed['retained_serials']
                assert pose['oxygen_matches'] == observed['matches']
                if pose['rank'] == 1:
                    assert pose['candidates'] == [19]
                    assert pose['oxygen_matches'] == [
                        dict(serial=21, oxygen_index=4582)
                    ]
                    assert 21 not in pose['near_both']
        else:
            assert [p['retained'] for p in poses] == [[13, 15], [13]]
            assert all(
                p['candidates'] == [13] and p['oxygen_matches'] is None for p in poses
            )
        for pose in poses:
            clashes = {c['serial'] for c in pose['overlaps']}
            assert len(clashes) == len(pose['overlaps'])
            assert clashes | set(pose['near_both']) <= set(pose['retained'])
            assert set(pose['candidates']) == set(pose['near_both']) - clashes
            for row in pose['overlaps']:
                assert not row['other_serials']
                conflicts.update(row['with_partners'])
            counts.update(
                poses=1,
                overlaps=len(clashes),
                near_both=len(pose['near_both']),
                candidates=len(pose['candidates']),
            )
    assert counts == dict(
        poses=7,
        retained=36,
        displaced=12,
        unresolved=1,
        overlaps=18,
        near_both=21,
        candidates=8,
    )
    assert conflicts == dict(receptor=13, ligand=5)
