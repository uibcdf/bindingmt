"""Keep water matches one to one within each pose."""

import pytest
import pyunitwizard as puw

from bindingmt.water_evaluation import _compare


def example(*retained):
    return dict(
        model_id='1',
        pose_id='pose_1',
        rank=1,
        receptor_state_id='A',
        partner_state_id='STI',
        sites=[
            dict(serial=1, status='unresolved', coordinates_nm=[0, 0, 0]),
            dict(serial=2, status='displaced', coordinates_nm=[0, 0, 0]),
            *[
                dict(serial=s, status='retained', coordinates_nm=[x, 0, 0])
                for s, x in retained
            ],
        ],
    )


def test_empty_retained_axis_misses_all_observations():
    observed = puw.quantity([[[0, 0, 0]]], 'angstrom')
    result = _compare(example(), [9], observed, 1.5)
    assert result['status'] == 'compared'
    assert result['nearest_distances'] is None and not result['matches']
    assert result['unmatched_serials'] == []
    assert result['missed_oxygen_indices'] == [9]


def test_first_local_ties_and_inclusive_cutoff_with_competition():
    observed = puw.quantity([[[0, 0, 0], [0, 0, 0], [10, 0, 0]]], 'angstrom')
    pose = example((8, 0.15), (5, -0.15), (6, 1.151))
    result = _compare(pose, [9, 7, 3], observed, 1.5)
    assert result['retained_serials'] == [8, 5, 6]
    assert result['nearest_oxygen_indices'] == [9, 9, 3]
    assert result['nearest_distances']['values'] == pytest.approx([1.5, 1.5, 1.51])
    assert result['matches'] == [dict(serial=8, oxygen_index=9)]
    assert result['unmatched_serials'] == [5, 6]
    assert result['missed_oxygen_indices'] == [7, 3]


def test_mutual_nearest_does_not_assign_second_choice():
    observed = puw.quantity([[[0, 0, 0], [2, 0, 0]]], 'angstrom')
    result = _compare(example((4, 0.09), (5, 0.03)), [8, 9], observed, 1.5)
    assert result['nearest_oxygen_indices'] == [8, 8]
    assert result['matches'] == [dict(serial=5, oxygen_index=8)]
    assert result['unmatched_serials'] == [4]
    assert result['missed_oxygen_indices'] == [9]
