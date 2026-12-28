"""Adverse controls for the two Leu164 regions in the 7LA9 study."""

import runpy
from pathlib import Path

import numpy as np
import pytest

CASE = runpy.run_path(
    str(
        Path(__file__).resolve().parents[2]
        / 'devguide/validation/data/openplbind_7la9_leu164_2026-12-27/leu164.py'
    )
)
C, E = CASE['TARGETS'].values()


def screen(*pairs):
    return dict(
        n_pairs_unassessed=0,
        n_overlaps=len(pairs),
        witnesses=[dict(atom_indices=list(pair)) for pair in pairs],
    )


def trial(axis, shift, displacement, *remaining):
    return dict(
        axis=axis,
        degrees=shift,
        displacements_A=[displacement],
        observed_moved=[] if axis == 'C1' else CASE['MOBILE'][axis],
        screen=screen(*remaining),
    )


@pytest.mark.parametrize(
    'bad',
    [
        dict(n_pairs_unassessed=1),
        dict(n_overlaps=2),
        dict(witnesses_truncated=True),
        dict(witnesses=[dict(atom_indices=C), dict(atom_indices=C[::-1])]),
    ],
)
def test_incomplete_or_repeated_witnesses_are_rejected(bad):
    with pytest.raises(ValueError, match='Incomplete or repeated'):
        CASE['witnesses'](screen(C) | bad)


@pytest.mark.parametrize('remaining', [(C,), ((1790, 1794),), (E, (1790, 1794)), ()])
def test_generated_control_must_leave_only_the_original_e_pair(remaining):
    with pytest.raises(ValueError, match='No eligible'):
        CASE['choose']([trial('C1', 5, 0.2, *remaining)], 'C')


def test_chi_selection_prioritizes_fewer_changed_observations_then_displacement():
    rows = [
        trial('E1', 5, 0.217, C),
        trial('E2', 15, 0.388, C),
        trial('E2', 5, 0.130, C, E),
        trial('E2', 10, 0.259, C[::-1]),
        trial('C1', 5, 0.217, E),
    ]
    assert CASE['choose'](rows, 'E') == {'E2': 10}
    assert CASE['choose'](rows[::-1], 'C') == {'C1': 5}


def test_equal_displacements_have_a_stable_tie_break():
    rows = [trial('C1', s, 0.1, E) for s in (10, 5, -5)]
    assert CASE['choose'](rows, 'C') == {'C1': -5}


@pytest.mark.parametrize('fault', ['missing', 'swap', 'extra', 'nonfinite'])
def test_motion_mask_checks_positions_and_finite_values(fault):
    before = np.zeros((1, 1955, 3))
    after = before.copy()
    after[0, [892, 893, 894, 1794, 1795], 0] = 0.01
    shifts = {'C1': 5, 'E2': 10}
    assert CASE['check_motion'](before, after, shifts) == [892, 893, 894, 1794, 1795]
    if fault in ('missing', 'swap'):
        after[0, 1795, 0] = 0
    if fault in ('swap', 'extra'):
        after[0, 1793, 0] = 0.001
    if fault == 'nonfinite':
        after[0, 892, 0] = np.nan
    with pytest.raises(ValueError, match='Unexpected Leu164'):
        CASE['check_motion'](before, after, shifts)


def test_moved_positions_lose_only_their_own_annotations(monkeypatch):
    fields = {
        'occupancy': np.array([[1.0, 0.7, 1.0]]),
        'b_factor': CASE['puw'].quantity([[0.4, 0.6, 0.8]], 'nm**2'),
    }
    monkeypatch.setitem(CASE['CASE'], 'atom', lambda obj, key: obj[key])
    updates = {}

    def remember(model, **kwargs):
        updates.update(kwargs)

    monkeypatch.setattr(CASE['msm'], 'set', remember)
    source = np.array([2, 0, 1])
    assert CASE['observation_labels'](fields, [], source) == [] and not updates
    (record,) = CASE['observation_labels'](fields, [1], source)
    assert record == pytest.approx(
        dict(original=2, output=1, occupancy=0.7, b_factor_A2=60.0)
    )
    assert updates['selection'] == [1] and updates['structure_indices'] == 0
    assert np.isnan(updates['occupancy']).all()
    assert np.isnan(CASE['puw'].get_value(updates['b_factor'], to_unit='nm**2')).all()


def test_refuse_wrong_receptor_before_molecular_read(tmp_path):
    (tmp_path / 'protein').mkdir()
    (tmp_path / 'protein/tp-phi-60.h5msm').write_bytes(b'other model')
    with pytest.raises(ValueError, match='Unexpected model'):
        CASE['starting_point'](tmp_path, 'tp-phi-60', {}, None, None, None)
