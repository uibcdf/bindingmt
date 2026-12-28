"""Check how far the 45 observed 7U2Z pairs lie from the fixed contact cutoff."""

import argparse
import json
import runpy
import sys
from hashlib import sha256
from pathlib import Path

import molsysmt as msm

from bindingmt import pyunitwizard as puw

PRODUCER = Path(__file__).with_name('contacts.py')
if not __debug__ or sha256(PRODUCER.read_bytes()).hexdigest() != (
    'c6b236fac5a370d6910df612da5a811e39699d6a5fa31e261d5ac6f6598a8307'
):
    raise RuntimeError('Require assertions and the original rank-one review.')
review = runpy.run_path(str(PRODUCER))
read, sha = review['read'], review['sha']


def measure(data, receipt):
    checked = read(
        receipt, '4553b6f0e0fcc2aefe8c66bfeff918724c0b62a92fde43edc985cfe7330ee95d'
    )
    study = data / 'openplbind-7u2z-pairs-20261227/study'
    record = read(study / 'read-search.json', checked['paired_receipt'])
    ticket = read(study / 'search/requests.json', record['requests_sha256'])
    controls = data / 'candidate-controls-3611a93c-20261226'
    frozen = read(
        controls / 'reference.json',
        '5d03e713f1847f2baed2eda70d62d9e10ea27866d5fe341a43485cd24faaa6d9',
    )
    inputs = controls / 'inputs'
    source = inputs / 'observed.h5msm'
    assert sha(source) == ticket['inputs'][source.name]
    system = msm.h5msm.read(str(source))
    axis = read(inputs / 'observed-axis.json', ticket['inputs']['observed-axis.json'])
    local = {
        original: i
        for i, original in enumerate(axis['output_to_original_atom_indices'])
    }
    ligand = msm.select(system, 'chain_id=="E"')
    catalog = checked['observed_pairs']
    left = sorted({local[p['pair'][0]] for p in catalog})
    right = sorted({local[p['pair'][1]] for p in catalog})
    assert set(right) <= set(ligand)
    indices = [
        (left.index(local[a]), right.index(local[b]))
        for a, b in (p['pair'] for p in catalog)
    ]
    assert len(set(indices)) == len(catalog) == 45
    assert checked['length_unit'] == 'angstrom' and checked['contact_cutoff'] == 4

    def distances(placed, seed=None, arm=None):
        matrix = review['prior']['distances'](placed, left, right)
        values = []
        for (i, j), pair in zip(indices, catalog, strict=True):
            value = float(matrix[i, j])
            assert (value <= 4) == (arm is None or seed in pair[arm])
            values.append(round(value, 6))
        return values

    results = {'observed': distances(system)}
    for key, request in ticket['requests'].items():
        pose, _ = review['ranked_pose'](study, key, record['arms'][key], request)
        placed = msm.copy(system)
        xyz = puw.get_value(pose.coordinates, to_unit='angstrom')
        msm.set(
            placed,
            selection=ligand,
            structure_indices=[0],
            coordinates=puw.quantity(xyz[frozen['ligand_positions']][None], 'angstrom'),
        )
        results[key] = distances(placed, request['seed'], request['arm'])
    assert len(results) == 9
    return dict(
        rank=1,
        length_unit='angstrom',
        receipt_sha256=sha(receipt),
        pairs=[row['pair'] for row in catalog],
        distances=results,
    )


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('local_data', type=Path)
    parser.add_argument('review', type=Path)
    args = parser.parse_args()
    output = measure(args.local_data, args.review)
    assert 'vina' not in sys.modules
    print(json.dumps(output, indent=2, allow_nan=False))
