"""Check paired recovery accounting independently of the retained results."""

import runpy
from pathlib import Path

import pytest

case = runpy.run_path(
    str(
        Path(__file__).resolve().parents[2]
        / 'devguide/validation/data/openplbind_7u2z_pairs_2026-12-27/pairs.py'
    )
)


def arm(*distances):
    return case['summarize'](
        [
            dict(rank=i, rmsd_angstrom=value, recovered=value <= 2.0)
            for i, value in enumerate(distances, 1)
        ]
    )


def test_registration_and_order():
    assert case['sha'](case['PLAN']) == case['REGISTRATION']
    assert list(case['ORDER'].items()) == [
        (7127, ['dry', 'wet']),
        (7128, ['wet', 'dry']),
        (7129, ['dry', 'wet']),
        (7130, ['wet', 'dry']),
    ]


def test_empty_return_has_no_first_pose_or_minimum():
    result = arm()
    assert not result['any_returned']
    assert result['first'] is result['best_rank'] is result['minimum_angstrom'] is None


def test_later_recovery_keeps_backend_order_and_first_minimum():
    result = arm(2.8, 2.0, 2.0)
    assert result['any_returned'] and not result['first']
    assert result['minimum_angstrom'] == 2.0 and result['best_rank'] == 2
    with pytest.raises(AssertionError):
        case['summarize'](result['poses'][::-1])


def test_tally_uses_complete_pairs_and_any_returned_pose():
    arms = {
        '7127-dry': arm(2.1, 1.9),
        '7127-wet': arm(),
        '7128-wet': arm(2.0),
        '7128-dry': arm(2.2),
        '7129-dry': arm(0.9),
        '7129-wet': arm(2.1, 0.5),
        '7130-wet': arm(),
        '7130-dry': arm(2.2),
    }
    assert case['tally'](arms) == dict(dry=1, wet=1, both=1, neither=1)
    del arms['7130-wet']
    with pytest.raises(KeyError):
        case['tally'](arms)
