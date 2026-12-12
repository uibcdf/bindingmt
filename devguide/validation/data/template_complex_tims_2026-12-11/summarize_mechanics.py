"""Reopen #102 numerical records without a solver or a molecular system."""

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.stats import rankdata

_WINDOWS = ('20', '50', 'all')
_ZERO = 1.0e-12


def _rank(values):
    x = np.asarray(values, dtype=float)
    assert x.ndim == 1 and np.isfinite(x).all()
    return rankdata(-x, method='average')


def _rho(a, b):
    a, b = _rank(a), _rank(b)
    if len(a) < 3 or np.ptp(a) == 0 or np.ptp(b) == 0:
        return None
    return float(np.corrcoef(a, b)[0, 1])


def profile(record):
    groups = np.asarray(record['group_pairs'], dtype=int)
    nodes = record['nodes']
    assert (
        record['network']['status'] == 'evaluated' and record['network']['nullity'] == 6
    )
    assert len(set(map(tuple, groups))) == len(groups)
    members = [n['group_index'] for n in nodes]
    assert sorted(members) == np.unique(groups).tolist()
    assert len(set(record['atom_indices'])) == len(record['atom_indices'])
    if 'group_indices' in record:
        axis = np.asarray(record['group_indices'])
        assert len(set(axis)) == len(axis) == len(record['atom_indices'])
        pairs = np.asarray(record['node_pairs'])
        assert pairs.min() >= 0 and pairs.max() < len(axis)
        np.testing.assert_array_equal(axis[pairs], groups)
        atoms = dict(zip(axis, record['atom_indices'], strict=True))
        assert all(atoms[n['group_index']] == n['atom_index'] for n in nodes)
    incidence = (np.asarray(members)[:, None, None] == groups[None, :, :]).any(axis=2)
    counts = incidence.sum(axis=1)
    np.testing.assert_array_equal(counts, [n['contacts'] for n in nodes])
    assert counts.sum() == 2 * len(groups)
    burial = [n['burial_nm2'] for n in nodes]
    result = {}
    for window in _WINDOWS:
        row = record['windows'][window]
        phi = np.asarray(row['phi'])
        assert len(phi) == len(groups) and np.isfinite(phi).all()
        assert row['zero_response'] == 0 and row['max_reciprocity_error'] < 1.0e-10
        np.testing.assert_allclose(phi.mean(), row['compliance'], atol=1.0e-12, rtol=0)
        signed = (incidence @ phi) / counts
        rms = np.sqrt((incidence @ (phi**2)) / counts)
        ranks = _rank(rms)
        result[window] = dict(
            compliance=row['compliance'],
            n_modes=row['n_modes'],
            pair_positive=int((phi > _ZERO).sum()),
            pair_negative=int((phi < -_ZERO).sum()),
            pair_null=int((abs(phi) <= _ZERO).sum()),
            site_negative=int((signed < -_ZERO).sum()),
            sites=[
                dict(**node, mean=float(mean), rms=float(score), rank=float(rank))
                for node, mean, score, rank in zip(
                    nodes, signed, rms, ranks, strict=True
                )
            ],
            rho_contacts=_rho(rms, counts),
            rho_burial=_rho(rms, burial),
        )
    return result


def _springs(base, blocks):
    for block in blocks:
        for key in (
            'nodes',
            'coordinates_sha256_nm',
            'manifest',
            'network',
            'atom_indices',
            'group_indices',
            'active_springs',
            'group_pairs',
            'node_pairs',
            'cutoff_angstrom',
            'bindingmt',
            'elastnetmt',
            'molsysmt',
        ):
            assert block[key] == base[key], key
        np.testing.assert_allclose(
            block['baseline'],
            base['windows']['all']['compliance'],
            rtol=1e-11,
            atol=1e-13,
        )
    sites = [s for block in blocks for s in block['sites']]
    assert [s['group_index'] for s in sites] == [
        s['group_index'] for s in base['nodes']
    ]
    assert base['disconnect']['network']['status'] == 'invalid_network'
    assert base['disconnect']['compliance'] is None
    baseline = base['windows']['all']['compliance']
    np.testing.assert_allclose(baseline, base['unchanged']['compliance'], rtol=1e-11)
    changes = []
    for site in sites:
        g = site['group_index']
        active = [
            i
            for i, pair in enumerate(base['group_pairs'])
            if g in pair and base['active_springs'][i]
        ]
        assert site['pair_positions'] == active
        row = dict(group_index=g, status=site['status'], n_springs=len(active))
        if site['status'] == 'evaluated':
            assert active and [x['factor'] for x in site['changes']] == [0.5, 1.5]
            # On the fixed non-rigid subspace dC/dk = -sum_e (f_e.T H+ g)^2.
            row['relative_slope'] = (
                -sum(base['windows']['all']['phi'][i] ** 2 for i in active) / baseline
            )
            for key, x in zip(
                ('weakening', 'stiffening'), site['changes'], strict=True
            ):
                assert x['network']['components'] == 1 and x['network']['nullity'] == 6
                assert x['credit']['ackredit']
                row[key] = float(x['compliance'] / baseline - 1)
            # A convex compliance brackets its tangent with left/right slopes.
            assert -2 * row['weakening'] <= row['relative_slope'] + 1e-11
            assert -2 * row['stiffening'] >= row['relative_slope'] - 1e-11
        changes.append(row)
    return changes


def _change(a, b):
    assert [x['group_index'] for x in a] == [x['group_index'] for x in b]
    return dict(
        rho=_rho([x['rms'] for x in a], [x['rms'] for x in b]),
        shared_top10=sum(
            x['rank'] <= 10 and y['rank'] <= 10 for x, y in zip(a, b, strict=True)
        ),
        signed_reversals=sum(
            min(x['mean'], y['mean']) < -_ZERO and max(x['mean'], y['mean']) > _ZERO
            for x, y in zip(a, b, strict=True)
        ),
    )


def _geometry(example, base, index):
    source = example['provenance']
    assert source['cutoff_angstrom'] == base['cutoff_angstrom']
    assert source['source_manifest_sha256'] == base['manifest']
    assert example['changes']['reference_group_pairs'] == base['group_pairs']
    assert source['source_groups'] == base['group_pairs'][index]
    assert source['source_nodes'] == base['node_pairs'][index]
    assert source['source_atom_indices'] == [
        base['atom_indices'][i] for i in source['source_nodes']
    ]
    assert example['changes']['ackredit']['status'] == 'tracked'
    assert source['credit']['ackredit']
    assert source['amplitudes_nm'] == [-0.005, 0, 0.005]
    phi = base['windows']['all']['phi'][index]
    np.testing.assert_allclose(source['raw_q_response'], phi, rtol=0, atol=1e-11)
    linear = np.asarray(source['amplitudes_nm']) * phi / source['raw_rms']
    np.testing.assert_allclose(source['linear_delta_q_nm'], linear, rtol=0, atol=1e-11)
    delta = np.asarray(source['delta_q_nm'])
    assert abs(delta[1]) < 1e-12 and np.isfinite(delta).all()
    # Each distance is convex along a straight-line displacement.
    assert np.all(delta >= linear - 1e-11)
    rows = example['rows']
    assert [row['is_reference'] for row in rows] == [False, True, False]
    assert rows[1]['n_contacts'] == 116 and rows[1]['b_after_fit_a_rmsd_nm'] < 1e-12
    for row in rows:
        assert row['n_contacts'] == 116 - row['n_lost'] + row['n_gained']
        np.testing.assert_allclose(row['contact_retention'], 1 - row['n_lost'] / 116)
    return dict(
        group_pair=source['source_groups'],
        odd_nm=float((delta[2] - delta[0]) / 2),
        even_nm=float((delta[2] + delta[0]) / 2 - delta[1]),
        opposite_sign=[
            i
            for i in (0, 2)
            if abs(linear[i]) > _ZERO
            and abs(delta[i]) > _ZERO
            and linear[i] * delta[i] < 0
        ],
    )


def summarize(folder):
    def read(stem):
        return json.loads((folder / f'{stem}.json').read_text())

    report = {}
    originals = {}
    rotations = read('rotation')
    for cutoff in ('12', '15'):
        base = read(cutoff)
        originals[cutoff] = base
        windows = profile(base)
        for k in _WINDOWS:
            trials = rotations[cutoff][k]
            observed = np.asarray(trials['phi'])
            error = np.max(np.abs(observed - base['windows'][k]['phi']))
            assert error == trials['max_error'] and error < 1e-10
        controls = originals['12']['windows']['all']['phi']
        examples = {
            label: _geometry(read(label + cutoff), base, int(pick(controls)))
            for label, pick in [('minimum', np.argmin), ('maximum', np.argmax)]
        }
        changes = _springs(base, [read(f'{cutoff}-{b}') for b in range(4)])
        sites = windows['all']['sites']
        ok = [
            (s, c)
            for s, c in zip(sites, changes, strict=True)
            if c['status'] == 'evaluated'
        ]
        finite = {}
        for name, sign in [('weakening', 1), ('stiffening', -1)]:
            values = [c[name] for s, c in ok]
            effect = [sign * x for x in values]
            finite[name] = dict(
                rho_slope=_rho([-c['relative_slope'] for _, c in ok], effect),
                rho_springs=_rho([c['n_springs'] for _, c in ok], effect),
                rho_burial=_rho([s['burial_nm2'] for s, _ in ok], effect),
                minimum=min(values),
                maximum=max(values),
                opposite=sum(sign * v < -_ZERO for v in values),
                null=sum(abs(v) <= _ZERO for v in values),
                rho_rms=_rho([s['rms'] for s, _ in ok], effect),
            )
        report[cutoff] = dict(
            examples=examples,
            windows=windows,
            changes=changes,
            finite=finite,
            eligible=len(ok),
            vs_full={k: _change(windows[k]['sites'], sites) for k in ('20', '50')},
        )
    for field in (
        'group_pairs',
        'atom_indices',
        'coordinates_sha256_nm',
        'nodes',
        'manifest',
    ):
        assert originals['12'][field] == originals['15'][field]
    report['between_cutoffs'] = {
        k: _change(
            report['12']['windows'][k]['sites'], report['15']['windows'][k]['sites']
        )
        for k in _WINDOWS
    }
    a, b = [s['changes'] for s in (report['12'], report['15'])]
    both = [
        (x, y)
        for x, y in zip(a, b, strict=True)
        if x['status'] == y['status'] == 'evaluated'
    ]
    report['finite_between_cutoffs'] = {
        key: _rho([x[key] for x, _ in both], [y[key] for _, y in both])
        for key in ('weakening', 'stiffening')
    }
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError('Enable Python assertions for the study.')
    print(json.dumps(summarize(args.folder), sort_keys=True, allow_nan=False, indent=2))
