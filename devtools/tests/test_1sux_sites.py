"""The 1SUX comparison preserves unassessed addresses and ligand identity."""

import runpy
from pathlib import Path

import pytest

case = runpy.run_path(
    str(
        Path(__file__).resolve().parents[2]
        / 'devguide/validation/data/site_1sux_2026-12-27/compare.py'
    )
)


@pytest.mark.parametrize(
    'locator',
    [
        ['BTS', 'A', 401, None],
        ['BTS', 'B', 401, 'A'],
        ['BTS', 'B', 402, None],
        ['SO4', 'B', 401, None],
    ],
)
def test_unrelated_ligand_is_rejected_before_comparing_contacts(locator):
    with pytest.raises(ValueError, match='author chain B'):
        case['summarize']({'ligand': locator}, {'ligand': case['BTS']})


def test_unmapped_is_independent_of_measured_absence():
    rows = [['A', 71, None], ['A', 75, None], ['B', 102, None]]
    partial = {tuple(rows[0]): 69, tuple(rows[2]): 350}
    hits = {69: {'address': rows[0]}, 73: {'address': rows[1]}}
    assert case['compare'](rows, partial, hits) == {
        'contact': [rows[0]],
        'absent': [rows[2]],
        'unmapped': [rows[1]],
    }
    complete = case['compare']([rows[0], rows[2]], case['GROUPS'], hits)
    assert complete['unmapped'] == []
    assert complete['local_only'] == [rows[1]]
    assert complete['absent'] == [rows[2]]
