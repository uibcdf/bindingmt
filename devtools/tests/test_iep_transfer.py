"""Check the registered populations and observed comparison, with no engine."""

import json
from hashlib import sha256
from pathlib import Path

FILES = (
    Path(__file__).resolve().parents[2]
    / 'devguide/validation/data/iep_transfer_2026-12-29'
)


def load(name, checksum):
    data = (FILES / name).read_bytes()
    assert sha256(data).hexdigest() == checksum
    return json.loads(data)


def test_registered_iep_transfer():
    frozen = '7f5120a49b95f3f4c272a8657c58a8f215d36dcb86a59ac9829d3f8fb2db3cdc'
    plan = load('protocol.json', frozen)
    observed = load(
        'observations.json',
        '0b22b5c4df8014a41d146fc0c091383e4de21bd797d0907f00972caa96ccebf4',
    )
    assert observed['protocol_sha256'] == frozen
    assert len(set(plan['ligand']['reference_indices'])) == 37
    assert len(set(plan['ligand']['heavy_indices'])) == 37
    assert plan['ligand']['generated_serials'] == [4, 5, 19, 21, 28, 30, 32, 43, 49]
    oxygen = [r['atom_index'] for r in plan['waters']]
    assert len(set(oxygen)) == 15
    assert [
        r['atom_index'] for r in plan['waters'] if r['box_position'] == 'boundary'
    ] == [4621]
    searches = observed['searches']
    assert [(s['seed'], s['arm']) for s in searches] == [
        (s, a) for s in (123, 124, 125) for a in ('dry', 'hydrated')
    ]
    assert observed['n_pairs'] == 3 and not observed['incomplete_seeds']
    for search in searches:
        assert search['exit_status'] == 0 and search['seconds'] > 0
        assert len(search['rmsd_angstrom']) == search['returned'] <= 2
        if search['arm'] == 'dry':
            assert 'water' not in search
            continue
        poses = search['water']['poses']
        counts = search['water']['counts']
        assert len(poses) == search['returned']
        assert sum(counts.values()) == 9 * len(poses)
        assert sum(len(p['retained_serials']) for p in poses) == counts['retained']
        assert sum(len(p['unresolved']) for p in poses) == counts['unresolved']
        for pose in poses:
            assert len(pose['labels']) == 9 and not pose['overlap_eligible']
            retained = pose['retained_serials']
            nearest = dict(
                zip(
                    retained,
                    zip(
                        pose['nearest_oxygen_indices'],
                        pose['nearest_angstrom'],
                        strict=True,
                    ),
                    strict=True,
                )
            )
            pairs = pose['matches']
            for pair in pairs:
                idx, distance = nearest[pair['serial']]
                assert idx == pair['oxygen_index'] and 0 <= distance <= 1.5
            assert sorted(
                [p['serial'] for p in pairs] + pose['unmatched_serials']
            ) == sorted(retained)
            assert sorted(
                [p['oxygen_index'] for p in pairs] + pose['missed_oxygen_indices']
            ) == sorted(oxygen)
    wet_poses = [p for s in searches if 'water' in s for p in s['water']['poses']]
    assert len(wet_poses) == 5
    assert sum(len(p['retained_serials']) for p in wet_poses) == 33
    assert [p for pose in wet_poses for p in pose['matches']] == [
        {'serial': 21, 'oxygen_index': 4582}
    ] * 3
    for row in observed['top_n']:
        groups = {k: [] for k in ('both', 'baseline_only', 'candidate_only', 'neither')}
        for dry, wet in zip(searches[::2], searches[1::2], strict=True):
            hit = [
                any(v <= 2 for v in arm['rmsd_angstrom'][: row['requested']])
                for arm in (dry, wet)
            ]
            key = (
                'both'
                if all(hit)
                else 'baseline_only'
                if hit[0]
                else 'candidate_only'
                if hit[1]
                else 'neither'
            )
            groups[key].append(str(dry['seed']))
        assert row == dict(requested=row['requested'], **groups)
    assert observed['top_n'][1] == dict(requested=2, **observed['any_returned'])
