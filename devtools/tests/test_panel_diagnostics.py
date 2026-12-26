"""Keep the archived search denominator separate from pose-level geometry."""

import runpy
from pathlib import Path

import molsysmt as msm
import pytest

SCRIPT = (
    Path(__file__).resolve().parents[2]
    / 'devguide/validation/data/panel_diagnostics_2026-12-26/review.py'
)
review = runpy.run_path(str(SCRIPT))


@pytest.mark.parametrize(
    'flags, expected',
    [
        ([True, False], 'first'),
        ([False, True], 'later_only'),
        ([False, False], 'absent_from_returned_set'),
    ],
)
def test_coverage_is_distinct_from_ranking(flags, expected):
    assert review['outcome'](flags) == expected


def test_overlap_control_preserves_the_nm_threshold_in_an_angstrom_session():
    puw = msm.pyunitwizard
    source = msm.convert(
        msm.systems['caffeine']['caffeine.sdf'], to_form='molsysmt.MolSys'
    )
    a, b = msm.select(source, selection='atom_type=="C"')[:2]
    scan = review['scan']
    with puw.context(standard_units=['angstrom', 'ps']):
        for distance, count in [(0.0, 1), (10.0, 0)]:
            coordinates = puw.quantity(
                [[[0.0, 0.0, 0.0], [distance, 0.0, 0.0]]], 'angstrom'
            )
            msm.set(source, element='atom', selection=[a, b], coordinates=coordinates)
            observed = scan(source, 0, [a], [b])
            assert observed['length_unit'] == 'nm'
            assert observed['overlap_threshold_nm'] == 0.04
            assert (
                observed['n_pairs_evaluated'] == 1 and observed['n_overlaps'] == count
            )
