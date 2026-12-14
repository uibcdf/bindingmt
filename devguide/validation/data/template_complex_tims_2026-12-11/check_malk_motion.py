"""Replay the MalK contact and domain comparisons without a molecular backend."""

import argparse
import json
from hashlib import sha256
from pathlib import Path

import numpy as np
from check_s100a6_motion import (
    _ZERO,
    _cos,
    _directions,
    _equal,
    _gradient,
    _motion,
    _project,
)

_OPEN = '1q1e-assembly1'
_DOMAINS = np.array([np.arange(232), 367 + np.arange(232)])


def _read(folder, key):
    data = json.loads((folder / (key + '.json')).read_text())
    axis = data['axis']
    assert axis['source'] == key and axis['chains'] == list(
        'AB' if key.endswith('1') else 'CD'
    )
    assert (
        axis['sha256']
        == sha256((folder / 'inputs' / (key + '.cif')).read_bytes()).hexdigest()
    )
    atoms = axis['atom_identity_per_copy']
    assert len(atoms) == len(set(map(tuple, atoms))) == 2853
    ids = axis['selected_input_atoms']
    assert len(ids) == 5706 and ids == sorted(set(ids)) and ids[0] >= 0
    ca = [i for i, (_, _, name) in enumerate(atoms * 2) if name == 'CA']
    assert ca == axis['ca']
    assert [atoms[i % 2853][0] for i in ca] == list(range(4, 371)) * 2
    assert np.array_equal(np.asarray(ca)[_DOMAINS], axis['domain_ca'])
    x = np.asarray(axis['xyz_nm'])
    assert x.shape == (734, 3) and np.isfinite(x).all()
    _equal(x[_DOMAINS].mean(axis=1), axis['centers_nm'])
    return data


def _domain(x):
    a, b = x[_DOMAINS].mean(axis=1)
    distance = np.linalg.norm(b - a)
    assert distance > 0
    g = np.zeros_like(x)
    g[_DOMAINS[1]] = (b - a) / (len(_DOMAINS[1]) * distance)
    g[_DOMAINS[0]] = -g[_DOMAINS[1]]
    return float(distance), g


def _nbd_count(pair):
    return sum(i % 367 < 232 for i in pair)


def _mapped(base, observed, name):
    axis, ref = observed['axis'], base['axis']
    assert axis['atom_identity_per_copy'] == ref['atom_identity_per_copy']
    n = 367 if name == 'swapped' else 0
    order = (np.arange(734) + n) % 734
    fit = observed['fits'][name]
    compare = observed['comparison']
    row = compare['assignments'][name]
    report = fit['report']
    assert row['status'] == 'evaluated' and report['status'] == 'ok'
    assert not any(row['coverage'].values())
    assert report['moving_atom_indices'] == list(range(5706))
    assert (
        row['group_pairs']
        == report['group_correspondence']
        == [[i, int(j)] for i, j in enumerate(order)]
    )
    assert report['atom_correspondence'] == [
        [axis['ca'][i], ref['ca'][j]] for i, j in enumerate(order)
    ]
    tr = report['transforms'][0]
    assert tr['length_unit'] == 'nm'
    r = np.asarray(tr['rotation'])
    _equal(r.T @ r, np.eye(3))
    _equal(np.linalg.det(r), 1)
    c = np.asarray(tr['rotation_center'])
    x = np.asarray(ref['xyz_nm'])
    y = np.asarray(fit['mapped_xyz_nm'])
    assert y.shape == x.shape
    _equal(y[order], (np.asarray(axis['xyz_nm']) - c) @ r.T + c + tr['translation'])
    _equal(np.linalg.norm(y - x) / np.sqrt(len(x)), tr['rmsd'])
    # A whole-dimer least-squares fit must leave no translation or rigid rotation.
    _equal((y - x).sum(axis=0), 0)
    _equal(np.cross(x, y - x).sum(axis=0), 0)
    _equal(_domain(y)[0], np.linalg.norm(np.subtract(*axis['centers_nm'])))
    assert base['contacts']['5'] == compare['reference']['contact_pairs']
    native = set(map(tuple, base['contacts']['5']))
    projected = {
        tuple(sorted((int(order[a]), int(order[b]))))
        for a, b in compare['model']['contact_pairs']
    }
    fnat = row['fnat']
    assert fnat['status'] == 'evaluated'
    assert sorted(map(list, projected)) == sorted(fnat['projected_model_contacts'])
    assert sorted(map(list, native & projected)) == sorted(fnat['recovered'])
    assert sorted(map(list, native - projected)) == sorted(fnat['lost'])
    assert fnat['numerator'] == len(native & projected)
    assert fnat['n_assessable'] == fnat['denominator'] == len(native)
    _equal(fnat['value'], len(native & projected) / len(native))
    return y, dict(
        ca_fit_rmsd_nm=tr['rmsd'],
        partner_rmsd_nm={k: v['rmsd_nm'] for k, v in row['partner_rmsd'].items()},
        retained=len(native & projected),
        lost=len(native - projected),
        gained=sorted(map(list, projected - native)),
        nbd_pairs=sum(_nbd_count(p) == 2 for p in projected),
        new_nbd_pairs=sum(_nbd_count(p) == 2 for p in projected - native),
    )


def _responses(folder, base, loads):
    pairs = base['contacts']['5']
    directions = _directions(np.asarray(base['axis']['xyz_nm']), pairs)[1]
    for cutoff in ('12', '15'):
        network = base['networks'][cutoff]
        state = network['spectrum']
        if state['status'] != 'evaluated':
            assert not network['windows']
            continue
        assert (
            state['components'] == 1
            and state['nullity'] == 6
            and state['positive_modes'] == 2196
        )
        path = folder / f'open-{cutoff}.npz'
        assert sha256(path.read_bytes()).hexdigest() == network['basis_sha256']
        with np.load(path, allow_pickle=False) as arrays:
            basis, values = arrays['modes'], arrays['eigenvalues']
            assert basis.shape == (50, 2202) and values.shape == (2196,)
            _equal(basis @ basis.T, np.eye(50))
            assert np.all(values > 0) and np.all(np.diff(values) >= 0)
            for w in ('20', '50', 'all'):
                trial = network['windows'][w]
                assert (
                    trial['zero_response'] == 0
                    and trial['max_reciprocity_error'] < 1e-10
                )
                n = trial['n_modes']
                assert n == (2196 if w == 'all' else int(w))
                response = {k: arrays[f'{k}_{w}'] for k in loads}
                for key, g in loads.items():
                    v = response[key]
                    if n <= 50:
                        b = basis[:n]
                        _equal(v.ravel(), -((b @ g.ravel()) / values[:n]) @ b)
                    else:
                        _equal(basis @ v.ravel(), -(basis @ g.ravel()) / values[:50])
                    assert (v * g).sum() < 0
                _equal(-(loads['Q'] * response['Q']).sum(), trial['compliance'])
                _equal(-_project(response['Q'], pairs, directions), trial['phi'])
                _equal(
                    (loads['D'] * response['Q']).sum(),
                    (loads['Q'] * response['D']).sum(),
                )
                yield f'{cutoff}/{w}', basis[:n] if n <= 50 else None, response


def _partition(row, pairs):
    """Post hoc decomposition of the same reference pairs without reselection."""
    q = row['contacts']['5']
    changes = np.asarray(q['finite_pair_nm'])
    types = np.array([_nbd_count(pair) for pair in pairs])
    parts = {}
    for count, label in enumerate(('regulatory', 'mixed', 'nucleotide_binding')):
        values = changes[types == count]
        parts[label] = dict(
            n=len(values),
            mean_nm=float(values.mean()) if len(values) else None,
            contribution_nm=float(values.sum() / len(pairs)),
            positive=int(sum(values > _ZERO)),
            negative=int(sum(values < -_ZERO)),
        )
    assert sum(r['n'] for r in parts.values()) == len(pairs)
    _equal(sum(r['contribution_nm'] for r in parts.values()), q['delta_q_nm'])
    return parts


def analyze(folder):
    base = _read(folder, _OPEN)
    digest = sha256((folder / (_OPEN + '.json')).read_bytes()).hexdigest()
    x = np.asarray(base['axis']['xyz_nm'])
    start, d = _domain(x)
    q = _gradient(x, base['contacts']['5'])
    loads = {'D': d, 'Q': q}
    counts = {}
    previous = set()
    for k in ('4.5', '5', '5.5'):
        pairs = base['contacts'][k]
        current = set(map(tuple, pairs))
        assert len(current) == len(pairs) and previous < current
        assert all(0 <= i < 367 <= j < 734 for i, j in pairs)
        counts[k] = dict(
            total=len(pairs), nbd_pairs=sum(_nbd_count(p) == 2 for p in pairs)
        )
        previous = current
    results = {}
    displacement = {}
    for entry in ('1q1b', '1q12'):
        for assembly in ('1', '2'):
            key = entry + '-assembly' + assembly
            endpoint = _read(folder, key)
            assert endpoint['open_sha256'] == digest
            for order in ('fixed', 'swapped'):
                tag = key + '-' + order
                y, comparison = _mapped(base, endpoint, order)
                u = y - x
                displacement[tag] = u
                distance, _ = _domain(y)
                linear = float((u * d).sum())
                assert distance - start >= linear - _ZERO
                results[tag] = dict(
                    **comparison,
                    distance_nm=distance,
                    delta_d_nm=distance - start,
                    tangent_d_nm=linear,
                    contacts={
                        c: _motion(x, y, pairs) for c, pairs in base['contacts'].items()
                    },
                    raw_cosines={k: _cos(u, -g) for k, g in loads.items()},
                    responses={},
                )
                results[tag]['partition_exploratory'] = _partition(
                    results[tag], base['contacts']['5']
                )
    for setting, basis, vectors in _responses(folder, base, loads):
        for tag, u in displacement.items():
            # The full positive subspace is the complement of the six rigid modes.
            fraction = (
                1.0
                if basis is None
                else float(np.sum((basis @ u.ravel()) ** 2) / np.sum(u * u))
            )
            row = {k: _cos(u, v) for k, v in vectors.items()}
            assert all(score**2 <= fraction + _ZERO for score in row.values())
            results[tag]['responses'][setting] = dict(
                inward_cosines=row, subspace_fraction=fraction
            )
    differences = [
        cell['inward_cosines']['D'] - cell['inward_cosines']['Q']
        for result in results.values()
        for cell in result['responses'].values()
    ]
    return dict(
        reference_d_nm=start,
        reference_contacts=counts,
        comparisons=results,
        paired_settings=len(differences),
        domain_higher=sum(v > _ZERO for v in differences),
        domain_lower=sum(v < -_ZERO for v in differences),
        ties=sum(abs(v) <= _ZERO for v in differences),
    )


def check(folder):
    report = analyze(folder)
    assert report == json.loads((folder / 'summary.json').read_text())
    base = _read(folder, _OPEN)
    x = np.asarray(base['axis']['xyz_nm'])
    pairs = base['contacts']['5']
    start, d = _domain(x)
    # Isotropic expansion, contraction and zero-displacement controls.
    assert _cos(x, np.zeros_like(x)) is None
    _equal(_cos(d, -d), -1.0)
    for scale in (0.99, 1.01):
        y = x * scale
        _equal(_domain(y)[0] - start, (scale - 1) * start)
        _equal(np.sum(d * (y - x)), (scale - 1) * start)
        motion = _motion(x, y, pairs)
        _equal(motion['delta_q_nm'], (scale - 1) * motion['q0_nm'])
    for y in (x, x + np.array([1.0, -2.0, 3.0])):
        _equal(_domain(y)[0], start)
        _equal(_motion(x, y, pairs)['delta_q_nm'], 0)
    for path in (
        ['axis', 'atom_identity_per_copy'],
        ['fits', 'fixed', 'mapped_xyz_nm'],
        ['fits', 'fixed', 'report', 'atom_correspondence'],
        ['comparison', 'assignments', 'fixed', 'fnat', 'recovered'],
    ):
        item = endpoint = _read(folder, '1q12-assembly1')
        for k in path:
            item = item[k]
        item.pop()
        try:
            _mapped(base, endpoint, 'fixed')
        except AssertionError:
            continue
        raise AssertionError(f'Damaged input accepted at {path}')
    print('Assembly and copy order      D (nm)  change D  change Q  kept  lost  gained')
    for tag, row in report['comparisons'].items():
        print(
            f'{tag:27} {row["distance_nm"]:6.3f}  {row["delta_d_nm"]:+8.4f}  '
            f'{row["contacts"]["5"]["delta_q_nm"]:+8.4f}  {row["retained"]:4}  '
            f'{row["lost"]:4}  {len(row["gained"]):6}'
        )
    print(
        'Higher domain cosine in',
        report['domain_higher'],
        'of',
        report['paired_settings'],
        'paired settings.',
    )
    print(
        'Replayed four assemblies in both orders. Four geometry controls and four rejection checks passed.'
    )


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError('Enable Python assertions.')
    if args.check:
        check(args.folder)
    else:
        print(
            json.dumps(analyze(args.folder), allow_nan=False, sort_keys=True, indent=2)
        )
