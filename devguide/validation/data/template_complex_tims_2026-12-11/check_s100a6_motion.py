"""Offline checks of the S100A6 evidence, independent of the network solver."""

import argparse
import json
from hashlib import sha256
from pathlib import Path

import numpy as np

_ZERO = 1e-12


def _equal(x, y):
    np.testing.assert_allclose(x, y, atol=1e-10, rtol=0)


def _cos(a, b):
    norm = np.linalg.norm(a) * np.linalg.norm(b)
    return float(np.sum(a * b) / norm) if norm > _ZERO else None


def _directions(x, pairs):
    i, j = np.asarray(pairs).T
    d = x[j] - x[i]
    lengths = np.linalg.norm(d, axis=1)
    assert np.all(lengths > 0)
    return lengths, d / lengths[:, None]


def _project(u, pairs, axes):
    i, j = np.asarray(pairs).T
    return np.sum((u[j] - u[i]) * axes, axis=1)


def _gradient(x, pairs):
    g = np.zeros_like(x)
    for (a, b), axis in zip(pairs, _directions(x, pairs)[1], strict=True):
        g[a] -= axis
        g[b] += axis
    return g / len(pairs)


def _motion(x, y, pairs):
    lengths, axes = _directions(x, pairs)
    finite = _directions(y, pairs)[0] - lengths
    tangent = _project(y - x, pairs, axes)
    assert np.all(finite >= tangent - _ZERO)
    _equal(tangent.mean(), np.sum((y - x) * _gradient(x, pairs)))
    return dict(
        n_pairs=len(pairs),
        q0_nm=float(lengths.mean()),
        delta_q_nm=float(finite.mean()),
        tangent_nm=float(tangent.mean()),
        finite_pair_nm=finite.tolist(),
        tangent_pair_nm=tangent.tolist(),
        positive=int(np.sum(finite > _ZERO)),
        negative=int(np.sum(finite < -_ZERO)),
        opposite=int(
            np.sum(
                (finite * tangent < 0) & (abs(finite) > _ZERO) & (abs(tangent) > _ZERO)
            )
        ),
    )


def _mapped(base, other, name):
    compare = other['comparison']
    row = compare['assignments'][name]
    assert row['status'] == 'evaluated' and not any(row['coverage'].values())
    expected = [[i, i if name == 'fixed' else (i + 89) % 178] for i in range(178)]
    assert row['group_pairs'] == expected
    fit = other['fits'][name]
    report = fit['report']
    assert report['status'] == 'ok' and report['moving_atom_indices'] == list(
        range(1414)
    )
    assert report['group_correspondence'] == expected
    ca_pairs = []
    for i, j in expected:
        a, b = other['axis']['groups'][i], base['axis']['groups'][j]
        assert a['group_index'] == i and b['group_index'] == j
        assert (a['author_id'], a['residue'], a['atoms'].keys()) == (
            b['author_id'],
            b['residue'],
            b['atoms'].keys(),
        )
        ca_pairs.append([a['atoms']['CA'], b['atoms']['CA']])
    assert report['atom_correspondence'] == ca_pairs
    tr = report['transforms'][0]
    assert tr['length_unit'] == 'nm'
    rotation = np.asarray(tr['rotation'])
    _equal(rotation.T @ rotation, np.eye(3))
    _equal(np.linalg.det(rotation), 1.0)
    center = np.asarray(tr['rotation_center'])
    source = np.asarray(other['xyz_nm'])
    reconstructed = (source - center) @ rotation.T + center + tr['translation']
    y = np.asarray(fit['mapped_xyz_nm'])
    assert y.shape == source.shape == (178, 3)
    order = np.asarray(expected)[:, 1]
    _equal(y[order], reconstructed)
    u = y - base['xyz_nm']
    _equal(np.linalg.norm(u) / np.sqrt(178), tr['rmsd'])
    _equal(u.mean(axis=0), 0)
    _equal(np.cross(base['xyz_nm'], u).sum(axis=0), 0)
    native = set(map(tuple, base['contacts']['5']))
    assert compare['reference']['contact_pairs'] == base['contacts']['5']
    projected = {
        tuple(sorted((int(order[a]), int(order[b]))))
        for a, b in compare['model']['contact_pairs']
    }
    fnat = row['fnat']
    assert fnat['status'] == 'evaluated' and fnat['n_assessable'] == len(native)
    assert len(projected) == len(compare['model']['contact_pairs'])
    assert sorted(map(list, projected)) == sorted(fnat['projected_model_contacts'])
    assert set(map(tuple, fnat['recovered'])) == native & projected
    assert set(map(tuple, fnat['lost'])) == native - projected
    assert fnat['denominator'] == len(native) and fnat['numerator'] == len(
        native & projected
    )
    _equal(fnat['value'], len(native & projected) / len(native))
    orientation = {k: v['rmsd_nm'] for k, v in row['partner_rmsd'].items()}
    return y, dict(
        ca_fit_rmsd_nm=tr['rmsd'],
        partner_rmsd_nm=orientation,
        retained=fnat['numerator'],
        lost=len(native - projected),
        gained=sorted(map(list, projected - native)),
    )


def _network(folder, base, cutoff):
    info = base['networks'][cutoff]
    path = folder / f'modes-{cutoff}.npz'
    assert sha256(path.read_bytes()).hexdigest() == info['basis_sha256']
    assert info['spectrum']['nullity'] == 6 and info['spectrum']['components'] == 1
    x = np.asarray(base['xyz_nm'])
    pairs = base['contacts']['5']
    g = _gradient(x, pairs)
    with np.load(path, allow_pickle=False) as arrays:
        modes = arrays['modes'].reshape(528, 534)
        values = arrays['eigenvalues']
        assert np.all(values > 0) and np.all(np.diff(values) >= 0)
        _equal(modes @ modes.T, np.eye(528))
        for window in ('20', '50', 'all'):
            trial = info['windows'][window]
            n = 528 if window == 'all' else int(window)
            assert n == trial['n_modes'] and trial['zero_response'] == 0
            basis = modes[:n]
            response = arrays['response_' + window]
            # Reconstruct the inverse action from the positive modes alone.
            _equal(response.ravel(), ((basis @ g.ravel()) / values[:n]) @ basis)
            _equal(np.sum(response * g), trial['compliance'])
            _equal(_project(response, pairs, _directions(x, pairs)[1]), trial['phi'])
            yield window, basis, response, np.asarray(trial['phi'])


def analyze(folder):
    def read(key):
        data = json.loads((folder / f'{key}.json').read_text())
        axis = data['axis']
        assert axis['entry'] == key and axis['assembly'] == 1
        assert axis['selected_input_atoms'] == list(range(1414))
        assert len(axis['groups']) == 178
        assert sorted(i for g in axis['groups'] for i in g['atoms'].values()) == list(
            range(1414)
        )
        for i, site in enumerate(axis['groups']):
            chain = 'A' if i < 89 else ('B' if key == '1k9k' else 'A-2')
            assert site['chain_id'] == chain and site['author_id'] == 2 + i % 89
        assert (
            sha256((folder / 'inputs' / f'{key}.cif').read_bytes()).hexdigest()
            == data['axis']['sha256']
        )
        return data

    base = read('1k9p')
    digest = sha256((folder / '1k9p.json').read_bytes()).hexdigest()
    x = np.asarray(base['xyz_nm'])
    pairs = base['contacts']['5']
    g = _gradient(x, pairs)
    assert x.shape == (178, 3)
    previous = set()
    for k in ('4.5', '5', '5.5'):
        contacts = base['contacts'][k]
        assert len(set(map(tuple, contacts))) == len(contacts)
        assert all(0 <= a < 89 <= b < 178 for a, b in contacts)
        assert previous < set(map(tuple, contacts))
        previous = set(map(tuple, contacts))
    observations = {}
    displacements = {}
    for key in ('1k96', '1k9k'):
        endpoint = read(key)
        assert endpoint['apo_sha256'] == digest
        for name in ('fixed', 'swapped'):
            y, measurements = _mapped(base, endpoint, name)
            tag = key + '-' + name
            displacements[tag] = u = y - x
            observations[tag] = dict(
                **measurements,
                gradient_cosine=_cos(u, g),
                contacts={
                    k: _motion(x, y, contacts)
                    for k, contacts in base['contacts'].items()
                },
                responses={},
            )
    for cutoff in ('12', '15'):
        for window, modes, response, phi in _network(folder, base, cutoff):
            for tag, u in displacements.items():
                result = observations[tag]
                observed = np.asarray(result['contacts']['5']['finite_pair_nm'])
                fraction = float(np.sum((modes @ u.ravel()) ** 2) / np.sum(u * u))
                if window == 'all':
                    _equal(fraction, 1.0)
                cosine = _cos(u, response)
                assert cosine**2 <= fraction + _ZERO
                result['responses'][cutoff + '/' + window] = dict(
                    displacement_cosine=cosine,
                    squared_fraction=fraction,
                    pair_cosine=_cos(observed, phi),
                    pair_opposite=int(
                        np.sum(
                            (phi * observed < 0)
                            & (abs(phi) > _ZERO)
                            & (abs(observed) > _ZERO)
                        )
                    ),
                )
    differences = {}
    for name in ('fixed', 'swapped'):
        left, right = ['1k96-' + name, '1k9k-' + name]
        q = [observations[tag]['contacts']['5']['delta_q_nm'] for tag in (left, right)]
        differences[name] = dict(
            bound_displacement_cosine=_cos(displacements[left], displacements[right]),
            absolute_q_difference_nm=abs(q[0] - q[1]),
        )
    return dict(comparisons=observations, bound_spread=differences)


def checks(folder):
    result = analyze(folder)
    assert result == json.loads((folder / 'summary.json').read_text())
    base = json.loads((folder / '1k9p.json').read_text())
    endpoint = json.loads((folder / '1k96.json').read_text())
    x = np.array(base['xyz_nm'])
    for y in (x, x + np.array([1, -2, 3])):
        null = _motion(x, y, base['contacts']['5'])
        assert (
            abs(null['delta_q_nm']) <= _ZERO
            and not null['positive']
            and not null['negative']
        )
    for v in (0.99, 1.01):
        radial = _motion(x, x * v, base['contacts']['5'])
        _equal(radial['delta_q_nm'], (v - 1) * radial['q0_nm'])
        _equal(radial['tangent_nm'], radial['delta_q_nm'])
    # The deposited apo copies are related by a twofold symmetry operation.
    # Reversing them can exchange partner RMSDs and individual pair identities.
    for key in ('1k96', '1k9k'):
        a, b = [
            result['comparisons'][key + '-' + name] for name in ('fixed', 'swapped')
        ]
        assert (a['retained'], a['lost'], len(a['gained'])) == (
            b['retained'],
            b['lost'],
            len(b['gained']),
        )
        _equal(
            a['partner_rmsd_nm']['A_after_fit_B'], b['partner_rmsd_nm']['B_after_fit_A']
        )
        _equal(
            a['partner_rmsd_nm']['B_after_fit_A'], b['partner_rmsd_nm']['A_after_fit_B']
        )
        for cutoff in ('4.5', '5', '5.5'):
            for metric in ('delta_q_nm', 'tangent_nm'):
                _equal(a['contacts'][cutoff][metric], b['contacts'][cutoff][metric])
        for setting, measurement in a['responses'].items():
            for metric, value in measurement.items():
                _equal(value, b['responses'][setting][metric])
    for path in (
        ['fits', 'fixed', 'report', 'atom_correspondence'],
        ['fits', 'fixed', 'mapped_xyz_nm'],
        ['comparison', 'assignments', 'fixed', 'group_pairs'],
        ['comparison', 'assignments', 'fixed', 'fnat', 'recovered'],
    ):
        copy = json.loads(json.dumps(endpoint))
        item = copy
        for key in path:
            item = item[key]
        item.pop()
        try:
            _mapped(base, copy, 'fixed')
        except AssertionError:
            continue
        raise AssertionError(f'Damaged input accepted at {path}')
    print(
        'Replayed both structures and copy assignments. Four geometric controls and four rejection checks passed.'
    )


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError('Enable Python assertions for the study.')
    if args.check:
        checks(args.folder)
    else:
        report = analyze(args.folder)
        print(json.dumps(report, sort_keys=True, indent=2, allow_nan=False))
