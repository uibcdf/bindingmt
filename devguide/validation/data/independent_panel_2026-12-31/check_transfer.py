"""Verify the recipient's search file using only the public receipt and Python."""

import json
import math
import sys
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent


def point(row):
    return (
        isinstance(row, list)
        and len(row) == 3
        and all(type(v) in (float, int) and math.isfinite(v) for v in row)
    )


def check(file):
    summary = json.loads((HERE / 'summary.json').read_bytes())
    data = file.read_bytes()
    assert sha256(data).hexdigest() == summary['search_sha256']
    table = json.loads(data)
    assert set(table) == {'slots'}
    for slot, expected in zip(table['slots'], summary['per_slot'], strict=True):
        assert (
            slot['search_id'] == expected['search_id']
            and slot['status'] == expected['status']
        )
        fields = {'search_id', 'status'}
        if slot['status'] != 'returned':
            assert set(slot) == fields and expected['returned'] == 0
            continue
        assert set(slot) == fields | {
            'unit',
            'box_center',
            'heavy_ids',
            'elements',
            'donors',
            'poses',
        }
        assert slot['unit'] == 'angstrom' and point(slot['box_center'])
        ids = slot['heavy_ids']
        assert (
            len(ids) == len(set(ids)) == len(slot['elements'])
            and 'H' not in slot['elements']
        )
        assert len(slot['poses']) == expected['returned']
        for rank, pose in enumerate(slot['poses'], 1):
            assert set(pose) == {'pose_id', 'rank', 'xyz'} and pose['rank'] == rank
            assert len(pose['xyz']) == len(ids) and all(map(point, pose['xyz']))
        assert slot['donors']
        for donor in slot['donors']:
            assert set(donor) == {'heavy_id', 'hydrogen_id', 'element', 'xyz'}
            assert donor['element'] in ('N', 'O')
            assert len(donor['xyz']) == 2 and all(map(point, donor['xyz']))
    print(summary['search_sha256'], summary['counts'])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep checks enabled.')
    check(Path(sys.argv[1]))
