"""Project a verified producer archive to a fresh, search-only directory."""

import gzip
import json
import sys
from collections import Counter
from pathlib import Path

from search import verified
from states import SLOTS, digest, read, write

import bindingmt as bmt
from devtools.blind_handoff import write_searches


def inputs(root):
    states = verified(root)
    plan = read(SLOTS)
    requests = read(root / 'inputs/requests.json')
    captures = root / 'captures'
    reviewed = {}
    sources = {}
    expected = set()
    for slot in plan['slots']:
        name, key = slot['search_id'], slot['key']
        if states[key]['status'] == 'not_admitted':
            sources[name] = 'not_admitted'
            continue
        folder = root / 'inputs' / key[:4]
        if key not in reviewed:
            reviewed[key] = dict(
                read(folder / 'review.json'),
                input_indices={
                    r: read(folder / (r + '.axis.json'))
                    for r in ('partner', 'receptor')
                },
            )
        attempt = captures / (name + '.request')
        assert read(attempt) == requests[name]
        expected.add(attempt)
        raw = captures / (name + '.json.gz')
        failure = captures / (name + '.failure')
        if failure.exists():
            assert read(failure)['error'] and not raw.exists()
            expected.add(failure)
            sources[name] = 'failed'
            continue
        data = json.loads(gzip.decompress(raw.read_bytes()))
        expected.add(raw)
        assert data['protocol_info'] == requests[name]
        assert bmt.audit_result(data)['status'] == 'consistent'
        prep = data['provenance']['preparation']
        for role in ('partner', 'receptor'):
            assert prep[role]['state_id'] == key[:4] + '-dry-' + role
        sources[name] = data
    assert set(captures.iterdir()) == expected
    return sources, reviewed


def project(root, output, receipt):
    sources, reviewed = inputs(root)
    output.mkdir()
    dest = output / 'searches.json'
    checksum = write_searches(SLOTS, sources, reviewed, dest)
    rows = read(dest)['slots']
    assert checksum == digest(dest)
    assert [s['search_id'] for s in rows] == [
        s['search_id'] for s in read(SLOTS)['slots']
    ]
    result = dict(
        registration_sha256=digest(SLOTS),
        search_sha256=checksum,
        counts=dict(Counter(r['status'] for r in rows)),
        per_slot=[
            dict(
                search_id=row['search_id'],
                status=row['status'],
                returned=len(row.get('poses', [])),
            )
            for row in rows
        ],
    )
    write(receipt, result)
    print(checksum, result['counts'], sum(s['returned'] for s in result['per_slot']))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep checks enabled.')
    project(*map(Path, sys.argv[1:]))
