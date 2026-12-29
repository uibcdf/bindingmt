"""Read the fixed 1UW6 summaries without Vina, full maps or shared data."""

import json
from collections import Counter
from hashlib import sha256
from pathlib import Path

import numpy as np
import pyunitwizard as puw
from pyunitwizard.record import QuantityRecord

STUDY = (
    Path(__file__).resolve().parents[2]
    / 'devguide/validation/data/autodock4_maps_2026-12-28'
)


def read(name, digest):
    payload = (STUDY / name).read_bytes()
    assert sha256(payload).hexdigest() == digest
    return json.loads(payload)


def length(saved, field):
    q = QuantityRecord.from_dict(saved).to_quantity(
        field='bindingmt.' + field, unit='angstrom'
    )
    return puw.get_value(q, to_unit='angstrom')


def test_external_1uw6_map_inventory_and_dimensions():
    report = read(
        'maps.json', 'e275d5a16969e00214a355e202036b88d9f89125e1f8ab8c2b74280d0e913770'
    )
    assert report['sha256_status'] == 'matched'
    assert len(report['sha256']) == 19
    assert (
        report['sha256']['1uw6_receptor.W.map']
        == '8f875bb5f74eff214d7a47cd5d51896d2b931d318d67c920fea89e2948242d20'
    )
    assert report['required_map_types'] == ['A', 'C', 'HD', 'N', 'NA', 'W', 'd', 'e']
    grid = report['grid']
    np.testing.assert_allclose(
        length(grid['center'], 'autodock4.center'), [83.64, 69.684, -10.124]
    )
    np.testing.assert_allclose(length(grid['size'], 'autodock4.size'), [15, 15, 15])
    assert length(grid['spacing'], 'autodock4.spacing') == 0.375
    assert grid['shape'] == [41] * 3 and grid['samples_per_map'] == 41**3


def test_candidates_count_seeds_separately_from_poses():
    report = read(
        'candidates.json',
        'ca4ed48d8bf49e1d870d28872841992e2f32b253190b72af3abb4fe187fea583',
    )
    centers = length(report['centers'], 'water_probe.centers')
    np.testing.assert_allclose(
        length(report['cutoffs'], 'water_probe.cutoffs'), [0.5, 1.6]
    )
    groups = report['member_seed_and_pose']
    assert centers.shape == (len(groups), 3) and np.isfinite(centers).all()
    assert [len(g) for g in groups] == [3, 4, 1, 1, 1, 1]
    assert [len({seed for seed, _ in g}) for g in groups] == [3, 3, 1, 1, 1, 1]
    pairs = [(seed, pose) for g in groups for seed, pose in g]
    assert len(pairs) == len(set(pairs)) == 11
    assert Counter(seed for seed, _ in pairs) == {123: 2, 124: 5, 125: 4}
