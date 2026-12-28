"""Offline adverse controls for the mapped 7LA9 ligand and receptor comparisons."""

import runpy
from pathlib import Path

import numpy as np
import pytest

from bindingmt import pyunitwizard as puw

SCRIPTS = (
    Path(__file__).resolve().parents[2]
    / 'devguide/validation/data/openplbind_xr7_model_2026-12-27'
)
ends = runpy.run_path(str(SCRIPTS / 'boundaries.py'))
case = ends['CASE']


def test_contacts_follow_source_positions_after_insertion():
    ends['verify_pairs']([(0, 2), (1, 2)], [(4, 5), (1, 5)], [1, 4, 5])


@pytest.mark.parametrize(
    'pairs',
    [[(1, 5), (1, 5)], [(1, 5), (3, 5)], [(1, 5), (5, 4)], [(1, 5)], [(0, 2), (1, 2)]],
)
def test_a_contact_count_cannot_substitute_for_mapped_partners(pairs):
    with pytest.raises(ValueError, match='contact identities'):
        ends['verify_pairs']([(0, 2), (1, 2)], pairs, [1, 4, 5])


def test_wrong_component_never_reaches_template_assessment():
    with pytest.raises(ValueError, match='XR7 definition'):
        case['named_seed'](b'data_other', None, None)


def test_changed_molecule_file_is_rejected_before_reading_a_descriptor(tmp_path):
    (tmp_path / 'CHEMBL5170488.json').write_text('{}')
    with pytest.raises(ValueError, match='CHEMBL5170488.json'):
        case['seeds'](tmp_path)


@pytest.mark.parametrize('fault', ['truncated', 'lost', 'duplicate', 'reused_atom'])
def test_eight_distinct_exhaustive_maps_are_required(monkeypatch, fault):
    q = np.arange(61)
    maps = np.array([np.column_stack([q, np.roll(q, i)]) for i in range(8)])
    if fault == 'lost':
        maps = maps[:-1]
    if fault == 'duplicate':
        maps[-1] = maps[0]
    if fault == 'reused_atom':
        maps[0, 0, 1] = maps[0, 1, 1]

    def proposed(*args, **kwargs):
        return dict(
            atom_correspondences=maps,
            search_complete=fault != 'truncated',
            correspondence_digest='example',
        )

    monkeypatch.setattr(
        case['msm'].chemical_states, 'get_atom_correspondences', proposed
    )
    with pytest.raises((AssertionError, ValueError)):
        case['strict_maps'](None, None)


@pytest.mark.parametrize(
    'fault',
    [
        None,
        'different_coordinate',
        'assigned_occupancy',
        'assigned_b_factor',
        'absent_generated_coordinate',
    ],
)
def test_generated_atoms_keep_observations_missing(monkeypatch, fault):
    check = case['check_observed_fields']
    monkeypatch.setitem(check.__globals__, 'atom', lambda obj, key: obj[key])
    old = dict(
        coordinates=puw.quantity([[[1.0, 2.0, 3.0]]], 'nm'),
        occupancy=np.array([[0.8]]),
        b_factor=puw.quantity([[0.15]], 'nm**2'),
    )
    new = dict(
        coordinates=puw.quantity(
            [
                [
                    [
                        np.nan if fault == 'absent_generated_coordinate' else 6.0,
                        3.0,
                        0.0,
                    ],
                    [11.0 if fault == 'different_coordinate' else 10.0, 20.0, 30.0],
                ]
            ],
            'angstrom',
        ),
        occupancy=np.array([[1.0 if fault == 'assigned_occupancy' else np.nan, 0.8]]),
        b_factor=puw.quantity(
            [[0.0 if fault == 'assigned_b_factor' else np.nan, 15.0]], 'angstrom**2'
        ),
    )
    if fault:
        with pytest.raises(AssertionError):
            check(old, new, np.array([1]))
    else:
        with puw.context(standard_units=['pm', 'ps']):
            check(old, new, np.array([1]))


@pytest.mark.parametrize('missing,short', [(1, False), (0, True)])
def test_partial_steric_results_cannot_clear_a_receptor(monkeypatch, missing, short):
    def partial(*args, **kwargs):
        return dict(n_pairs_unassessed=missing, witnesses_truncated=short)

    monkeypatch.setattr(ends['msm'].structure, 'get_steric_overlaps', partial)
    with pytest.raises(ValueError, match='Incomplete steric'):
        ends['screen'](None, [4])
