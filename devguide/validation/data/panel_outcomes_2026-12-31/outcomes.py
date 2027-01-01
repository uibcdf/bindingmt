"""Bind the committed receiver choices to the original dry control, once."""

import json
import sys
from hashlib import sha256
from pathlib import Path

from deliver import SLOTS, inputs

from devtools.blind_handoff import inspect_choices, write_outcomes

CHOICES = '249690775fa9ec31b439eb7ec620e7dc1c3e3cdc5f5f7a05c918d4c50ed1585a'
SEARCHES = '691bd4ce32780634ef6212916f7176b41cec8003583a7e249ae3507a1f4bac90'
REGISTRATION = 'cd41d3c42c9f4b3c699dc09f8a96a78dd5ed2fdde63d48785aa5dba0f25c07cf'
PRODUCER = 'cd15a10949ba9ad0c72a615edfb5f85555f5303653d8466e9f22aecd59cc4da5'


def checked(path, expected):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != expected:
        raise ValueError(f'Unexpected digest for {path.name}')
    return raw


def produce(data, choices, output, report):
    checked(choices, CHOICES)
    checked(SLOTS, REGISTRATION)
    searches = data / 'blind-searches-20261231/searches.json'
    checked(searches, SEARCHES)
    diversity = inspect_choices(SLOTS, searches, choices, CHOICES)
    with report.open('x') as stream:
        print(json.dumps(diversity, indent=2, allow_nan=False), file=stream)
    producer = data / 'independent-panel-20261231'
    manifest = checked(producer / 'SHA256SUMS', PRODUCER).decode().splitlines()
    for line in manifest:
        digest, name = line.split('  ', 1)
        checked(producer / name, digest)
    root = producer / 'producer'
    sources, reviewed = inputs(root)
    refs = {key: root / 'inputs' / key[:4] / 'private.json' for key in reviewed}
    print('Verified choice, registration, searches, producer inputs', len(manifest))
    print(
        write_outcomes(
            SLOTS, sources, reviewed, searches, choices, CHOICES, refs, output
        )
    )


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    sys.modules['vina'] = None
    produce(*(Path(a) for a in sys.argv[1:]))
