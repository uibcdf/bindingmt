"""Check a new measurement against a frozen evaluation without comparing version stamps."""

import argparse
import json
from pathlib import Path

import numpy as np
import pyunitwizard as puw

import bindingmt as bmt


def read(path):
    reports = json.loads(path.read_bytes())
    assert set(reports) == {'dry', 'hydrated'}
    comparison = bmt.compare_redocking(reports['dry'], reports['hydrated'])
    assert [p['seed'] for p in comparison['pairs']] == [123, 124, 125]
    assert comparison['policy']['criterion']['unit'] == 'angstrom'
    return reports, comparison


def verify(previous, fresh):
    old, expected = read(previous)
    new, actual = read(fresh)
    for key in ('methods', 'any_returned', 'top_n'):
        assert actual[key] == expected[key]
    assert actual['policy']['criterion'] == expected['policy']['criterion']
    n = 0
    for mode in old:
        for case, left in old[mode].items():
            right = new[mode][case]
            assert right['context'] == left['context']
            for key in ('declared_info', 'kind', 'selected_atom_indices', 'atom_keys'):
                assert left['reference'][key] == right['reference'][key]

            def coords(report):
                record = report['reference']['coordinates']
                return puw.get_value(
                    puw.quantity(record['value'], record['unit']), to_unit='angstrom'
                )

            np.testing.assert_allclose(coords(left), coords(right), atol=1e-10, rtol=0)
            for p, q in zip(left['poses'], right['poses'], strict=True):
                for key in ('pose_id', 'position', 'rank', 'n_atoms', 'recovered'):
                    assert p[key] == q[key]
                np.testing.assert_allclose(p['rmsd'], q['rmsd'], atol=1e-10, rtol=0)
                n += 1
    print(previous.name, n, 'poses', actual['top_n'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('previous', type=Path)
    parser.add_argument('fresh', type=Path)
    args = parser.parse_args()
    verify(args.previous, args.fresh)
