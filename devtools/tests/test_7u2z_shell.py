"""Local controls for the water export reader. No archive or Vina needed."""

import runpy
from pathlib import Path

import numpy as np
import pytest
import pyunitwizard as puw

import bindingmt as bmt

CASE = (
    Path(__file__).resolve().parents[2]
    / 'devguide/validation/data/openplbind_7u2z_shell_2026-12-27'
)
shell = runpy.run_path(str(CASE / 'shell.py'))


def test_equal_total_charge_does_not_hide_a_cross_water_transfer():
    args = dict(
        names=['O', 'H2', 'H3'] * 3,
        types=['OA', 'HD', 'HD'] * 3,
        charges=[-0.4, 0.2, 0.2] * 3,
        groups=[501] * 3 + [556] * 3 + [565] * 3,
    )
    shell['check_waters'](**args)
    args['charges'][0], args['charges'][3] = -0.35, -0.45
    with pytest.raises(AssertionError):
        shell['check_waters'](**args)


@pytest.mark.parametrize('length,time', [('nm', 'ps'), ('pm', 'fs')])
def test_export_precision_and_damaged_readback(length, time):
    with puw.context(standard_units=[length, time]):
        rec = bmt.PreparedReceptor(
            state_id='one-water',
            atom_names=['O', 'H2', 'H3'],
            group_names=['HOH'] * 3,
            group_ids=[501] * 3,
            coordinates=puw.quantity(
                np.array([[0.00048, 0.0, 0.0], [0.0, 0.0, 0.99], [0.0, 0.93, -0.33]]),
                'angstrom',
            ),
            atom_types=['OA', 'HD', 'HD'],
            charges=[-0.4116, 0.2058, 0.2058],
        )
        text = rec.to_pdbqt()
        errors = shell['readback'](text, rec)
        assert errors == pytest.approx(
            dict(coordinates_angstrom=0.00048, charge_e=0.0004)
        )
        for before, after in [
            ('501', '556'),
            ('0.990', '0.991'),
            ('-0.412', '-0.410'),
            ('HD', ' H'),
        ]:
            assert before in text
            with pytest.raises(AssertionError):
                shell['readback'](text.replace(before, after, 1), rec)


def test_existing_target_survives(tmp_path):
    marker = tmp_path / 'report.json'
    marker.write_text('untouched')
    with pytest.raises(FileExistsError):
        shell['run'](tmp_path, tmp_path)
    assert marker.read_text() == 'untouched'
