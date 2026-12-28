"""Regression checks for the 7U2Z saved-geometry review using public test data."""

import runpy
from pathlib import Path

import molsysmt as msm
import numpy as np
import pytest

SCRIPT = (
    Path(__file__).resolve().parents[2]
    / 'devguide/validation/data/openplbind_7u2z_review_2026-12-27/review.py'
)
case = runpy.run_path(str(SCRIPT))
puw = msm.pyunitwizard


def test_written_axis_is_mapped_before_dropping_the_polar_hydrogen():
    order = [40, *reversed(range(25))]
    declaration = {
        'n_atoms': 26,
        'metadata': {'retained_atom_indices': order},
        'atom_names': ['H41', *[str(i) for i in order[1:]]],
    }
    positions = case['heavy_positions'](order, declaration)
    assert [order[i] for i in positions] == list(range(25))
    with pytest.raises(AssertionError):
        case['heavy_positions'](order[::-1], declaration)
    for invalid in (25, 24):
        order[0] = invalid
        with pytest.raises(AssertionError):
            case['heavy_positions'](order, declaration)


def test_same_residue_different_pair_counts_as_lost_and_gained():
    before, after = {(1, 50), (2, 51)}, {(3, 50), (2, 51)}
    labels = {1: 'VAL', 2: 'VAL', 3: 'VAL'}
    assert case['contacts'](before, after, labels, True) == {'VAL': [1, 1, 1]}
    assert case['contacts'](before, after, {50: 'O', 51: 'O1'}, False) == {
        'O': [0, 1, 1],
        'O1': [1, 0, 0],
    }


@pytest.mark.parametrize('length, time', [('nm', 'ps'), ('pm', 'fs')])
def test_shape_fit_cannot_hide_a_translation(length, time):
    source = msm.convert(
        msm.systems['pentalanine']['traj_pentalanine.h5msm'],
        structure_indices=[0],
        to_form='molsysmt.MolSys',
    )
    indices = list(range(25))
    names = [*sorted(case['FLUOROPHENYL']), *[f'X{i}' for i in range(18)]]
    with puw.context(standard_units=[length, time]):
        moved = msm.structure.translate(
            source, translation=puw.quantity([0, 0, 0.3], 'nm')
        )
        displacement = case['placement'](moved, source, indices)
        assert displacement['rmsd'] == pytest.approx(3.0)
        assert displacement['center_shift'] == pytest.approx(3.0)
        assert displacement['fitted_shape_rmsd'] < 1e-5
        assert displacement['centered_rmsd'] < 1e-5
        split = case['fragment_report'](moved, source, indices, names, displacement)
        assert split['fluorophenyl_fraction_squared_error'] == pytest.approx(7 / 25)
        assert split['other'] == pytest.approx(3.0)
        with pytest.raises(AssertionError):
            case['fragment_report'](moved, source, indices, names, {'rmsd': 0.0})


def test_water_contacts_use_both_oxygen_distances_and_the_correct_carbonyl(monkeypatch):
    distances = np.full((67, 25), 10.0)
    distances[:3, 0] = [3.5, 3.0, 3.6]
    distances[2, 1] = 2.0
    to_gln = np.full(67, 10.0)
    to_gln[:3] = [3.5, 3.6, 3.0]
    globs = case['water_report'].__globals__
    monkeypatch.setitem(globs, 'distances', lambda *args: distances)
    monkeypatch.setitem(globs, 'water_screen', lambda *args: {})
    ids = [str(i) for i in range(67)]
    names = ['O', 'O1', *[str(i) for i in range(23)]]
    wet = {
        'near_waters': [{'group_id': i} for i in ids[:3]],
        'joint_oxygen_cutoff_angstrom': 3.5,
        'ligand_shell_cutoff_angstrom': 4,
    }
    row = case['water_report'](None, [], [], names, ids, to_gln, wet)
    assert row['shell'] == ids[:3]
    assert row['joint'] == ['0']
    assert row['original_waters']['2']['nearest'] == 'O1'
    assert row['original_waters']['2']['carboxamide'] == 3.6


def test_changed_archive_stops_before_molecular_read(tmp_path):
    (tmp_path / 'SHA256SUMS').write_text('altered')
    with pytest.raises(AssertionError):
        case['inventory'](tmp_path, case['RESULT_SHA'])
