"""Run a single registered target once. Keep all outputs on the producer side."""

import gzip
import json
import sys
from pathlib import Path

from freeze import axis, prepare, protocol
from review import verify
from states import SLOTS, digest, read, write

import bindingmt as bmt

REVIEW = 'ef97c0ed1984f9110624080e6e263f8edef5a6ac98b3730f37cfc194cdd477a9'


def verified(root):
    receipt = root / 'reviewed.json'
    if digest(receipt) != REVIEW:
        raise ValueError('Expected the registered pre-search review.')
    record = read(receipt)
    states = verify(root / 'inputs', record['frozen_sha256'])
    assert set(record['distances_angstrom']) == {
        k for k, v in states.items() if v['status'] == 'admitted'
    }
    return states


def restore(folder):
    components = {}
    for role in ('partner', 'receptor'):
        current, _ = prepare(folder, role)
        assert axis(current) == read(folder / (role + '.axis.json'))
        assert current.to_pdbqt().encode() == (folder / (role + '.pdbqt')).read_bytes()
        components[role] = current
    domain = bmt.BoxRegion.from_dict(read(folder / 'box.json'))
    assert domain.to_dict() == read(folder / 'box.json')
    ids = dict(
        receptor_state_id=components['receptor'].state_id,
        partner_state_id=components['partner'].state_id,
    )
    return bmt.DockingProblem(**components, search_domain=domain, metadata=ids)


def run(root, code):
    states = verified(root)
    (key,) = [k for k in states if k.split('/')[0] == code]
    assert states[key]['status'] == 'admitted'
    source = root / 'inputs'
    dst = root / 'captures'
    dst.mkdir(exist_ok=True)
    problem = restore(source / code)
    requests = read(source / 'requests.json')
    slots = [s for s in read(SLOTS)['slots'] if s['key'] == key]
    for slot in slots:
        name = slot['search_id']
        requested = protocol(slot['seed'])
        assert requested.to_dict() == requests[name]
        print('Starting', name, flush=True)
        write(dst / (name + '.request'), requests[name])
        try:
            result = bmt.dock(problem, protocol=requested)
        except Exception as err:
            # Never replace a failed search or recast a serialization failure as an engine miss.
            write(
                dst / (name + '.failure'),
                dict(error=type(err).__name__, reason=str(err)),
            )
            print(
                name,
                'refused or failed',
                type(err).__name__,
                str(err)[:200],
                flush=True,
            )
            continue
        raw = json.dumps(
            result.to_dict(), allow_nan=False, separators=(',', ':')
        ).encode()
        with (dst / (name + '.json.gz')).open('xb') as stream:
            stream.write(gzip.compress(raw, mtime=0))
        print(name, 'captured', flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep checks enabled.')
    run(Path(sys.argv[1]), sys.argv[2])
