"""Check the archived #102 results and reject deliberately damaged copies in memory."""

import argparse
import json
from pathlib import Path
from statistics import correlation

import numpy as np
from compare_mechanical_panel import (
    _RELEASE,
    FixtureSKEMPIClient,
    _check_axes,
    _eligibility,
    compare,
)
from summarize_mechanics import _geometry, _rho, _springs, profile, summarize


def reject(f, *args):
    try:
        f(*args)
    except AssertionError:
        return
    raise AssertionError(f'{f.__name__} accepted damaged evidence')


def check(folder, fixtures):
    def read(stem):
        return json.loads((folder / f'{stem}.json').read_text())

    assert summarize(folder) == read('summary')
    base = read('12')
    for change in ('pairs', 'nullity', 'response'):
        data = read('12')
        if change == 'pairs':
            data['node_pairs'][0].reverse()
        elif change == 'nullity':
            data['network']['nullity'] = 7
        else:
            data['windows']['all']['phi'][0] += 0.01
        reject(profile, data)
    blocks = [read(f'12-{i}') for i in range(4)]
    reject(_springs, base, blocks[:-1])
    blocks[0]['sites'][0]['pair_positions'] = []
    reject(_springs, base, blocks)
    example = read('minimum12')
    example['provenance']['source_atom_indices'].reverse()
    reject(_geometry, example, base, int(np.argmin(base['windows']['all']['phi'])))
    assert _rho([1, 1, 1], [1, 2, 3]) is None and _rho([], []) is None

    raw = FixtureSKEMPIClient(fixtures).mutations(['1A22', '1A4Y'])
    saved = read('comparison')
    assert raw['checksum'] == saved['skempi_sha256'] == _RELEASE
    assert raw['version'] == saved['version'] and not raw['missing']
    for name, count, n in [('1a4y', 45, 21), ('1a22', 251, 42)]:
        rows = raw['record'][name.upper()]
        result = compare(folder / (name + '.json'), rows)
        assert result == saved['results'][name]
        assert sum(result['counts'].values()) == len(rows) == count
        assert len(result['sites']) == result['counts']['included'] == n
        assert len(result['predictions']) == 8
        for score in result['predictions'].values():
            # Independent tie handling with the standard library.
            rho = correlation(
                score['values'], result['ddg_median_kcal_mol'], method='ranked'
            )
            np.testing.assert_allclose(score['rho'], rho, rtol=0, atol=1e-12)
            assert (
                sum(score[key] for key in ('concordant', 'discordant', 'ties'))
                == n * (n - 1) // 2
            )
        altered = read(name)
        altered['networks']['15']['atom_indices'].reverse()
        reject(_check_axes, altered, name.upper())
        i = next(
            x['pdb_row_index'] for x in result['ledger'] if x['status'] == 'included'
        )
        row = dict(rows[i], **{'#Pdb': name.upper() + '_B_A'})
        assert (
            _eligibility(row, name.upper(), {}, set())[0] == 'other_partner_assignment'
        )
    print(
        'Replayed all summaries and panel ranks. Eight corruptions and two swapped chain assignments rejected.'
    )


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('fixtures', type=Path)
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError('Enable Python assertions for the study.')
    check(args.folder, args.fixtures)
