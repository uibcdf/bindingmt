"""Recheck the saved controls without local shared data or a docking engine."""

import json
from copy import deepcopy
from hashlib import sha256
from pathlib import Path

import numpy as np
import pyunitwizard as puw
from pyunitwizard.record import QuantityRecord

ROOT = (
    Path(__file__).resolve().parents[2]
    / 'devguide/validation/data/water_probes_2026-12-28'
)


def read(name, digest):
    payload = (ROOT / name).read_bytes()
    assert sha256(payload).hexdigest() == digest
    return json.loads(payload)


def values(record, field, unit='angstrom'):
    q = QuantityRecord.from_dict(record).to_quantity(
        field='bindingmt.' + field, unit=unit
    )
    return puw.get_value(q, to_unit=unit)


def test_only_sampling_budget_and_pose_cap_change():
    small = read(
        'sites.json', 'cdeeb5003152fc668edf2b83b565910169bf813ca2cec955a18b4c395bbf1612'
    )
    big = read(
        'expanded.json',
        'dfcbc0a52a33c1f16b5839c45d9d99af2978cb256b51096b36364ce5a1cb7615',
    )
    assert small['seeds'] == big['seeds'] == [123, 124, 125]
    settings = deepcopy(small['conditions'])
    settings['protocol']['parameters'].update(exhaustiveness=20, n_poses=20)
    settings['resolved_calls']['dock'].update(exhaustiveness=20, n_poses=20)
    settings['resolved_calls']['energies']['n_poses'] = 20
    assert settings == big['conditions']
    for report, counts, sites, border, recurring in [
        (small, [2, 5, 4], 6, [], 2),
        (big, [20] * 3, 22, [2, 9, 20], 17),
    ]:
        assert report['poses_per_search'] == counts
        assert len(report['sites']) == sites
        assert values(report['centers'], 'water_probe.centers').shape == (sites, 3)
        np.testing.assert_allclose(
            values(report['cutoffs'], 'water_probe.cutoffs'), [0.5, 1.6]
        )
        assert [
            s['site_index'] for s in report['sites'] if s['box_position'] == 'boundary'
        ] == border
        assert not any(s['box_position'] == 'outside' for s in report['sites'])
        assert sum(s['n_seeds'] == 3 for s in report['sites']) == recurring
        pairs = [
            (m['seed'], m['pose_id']) for s in report['sites'] for m in s['members']
        ]
        assert len(pairs) == len(set(pairs)) == sum(counts)
    assert small['sites'][4]['seeds'] == [124]


def test_reciprocal_matches_with_and_without_the_box_faces():
    study = read(
        'crystals.json',
        'b651a61f9a91b974855501413f735e96ea57a98de96a3778910c17ea7c4bd5ba',
    )
    cutoff = values(study['cutoff'], 'water_reference.cutoff')
    assert cutoff == 1.5 and len(study['anchors']) == 24
    models = study['models']
    for code, count, sizes in [('1UW6', 8, [3, 7, 3, 6]), ('5BP0', 2, [1, 2, 1, 2])]:
        model = models[code]
        assert len(model['waters']) == count
        for check, n in zip(
            [
                model,
                model['expanded'],
                model['original_interior'],
                model['expanded_interior'],
            ],
            sizes,
            strict=True,
        ):
            distances = values(
                check['nearest_distance'], 'water_reference.nearest_distance'
            )
            matches = [
                dict(site=i, water=j)
                for i, j in enumerate(check['nearest_water'])
                if check['nearest_site'][j] == i and distances[i] <= cutoff
            ]
            assert matches == check['matches'] and len(matches) == n
            assert len(check['nearest_site']) == check['unmatched_waters'] + n
            assert len(check['nearest_water']) == check['unmatched_sites'] + n
    assert (
        models['1UV6']['status'] == 'no_oxygen_in_box'
        and models['1UV6']['unmatched_sites'] is None
    )
    assert models['5BP0']['against_1uw6']['matches'] == [
        dict(site=0, water=0),
        dict(site=5, water=1),
    ]
    for key, sites in [(None, {4}), ('expanded', {1, 8})]:

        def shared(code):
            source = models[code] if key is None else models[code][key]
            return {m['site'] for m in source['matches']}

        assert shared('1UW6') & shared('5BP0') == sites


def test_dry_control_preserves_the_physical_hydrogen_and_matching_grid_types():
    control = read(
        'control.json',
        '1e9a7b661a0bd486720ec8484556f28a4267636015b87e78d41abd74dad92eaa',
    )
    physical = control['physical_ligand']
    assert physical['atom_ids'] == [str(i) for i in (*range(1, 13), 14)]
    assert (
        physical['branches'] == [['1', '7'], ['2', '14']]
        and physical['types'][-1] == 'HD'
    )
    dry, wet = control['dry'], control['hydrated']
    assert dry['shape'] == [2, 13, 3] and wet['shape'] == [2, 15, 3]
    assert dry['weights'] == wet['weights']
    assert set(dry['map_types']) ^ set(wet['map_types']) == {'W'}
    assert control['dry_numeric_order_matches_text'] == [False, False]
    for name in ('dry', 'hydrated'):
        totals = values(control[name]['totals'], 'ad4.' + name + '.totals', 'kcal/mol')
        assert totals.shape == (2,) and np.isfinite(totals).all()
