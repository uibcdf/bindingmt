"""Independent grid comparisons on small generated maps."""

import runpy
from pathlib import Path

import pytest

case = runpy.run_path(
    str(
        Path(__file__).resolve().parents[2]
        / 'devguide/validation/data/openplbind_7u2z_shell_2026-12-27/maps.py'
    )
)


def grid(path, values, center='0 0 0'):
    path.write_text(
        'GRID_PARAMETER_FILE NULL\nGRID_DATA_FILE NULL\nMACROMOLECULE NULL\n'
        f'SPACING 0.375\nNELEMENTS 2 2 2\nCENTER {center}\n'
        + ''.join(f'{v}\n' for v in values)
    )
    return {'O_A': path}


def test_same_numeric_values_and_same_export_are_distinct_checks(tmp_path):
    wet = grid(tmp_path / 'wet', range(27))
    dry = grid(tmp_path / 'dry', [*range(26), -1])
    rotated = grid(tmp_path / 'rotated', [float(v) for v in range(27)])
    row = case['compare'](wet, dry, rotated)['O_A']
    assert row['count'] == 27
    assert row['dry']['changed'] == 1 and row['dry']['max_abs'] == 27
    assert row['rotated']['changed'] == 0
    assert row['rotated']['sha256'] != row['sha256']


def test_incomplete_or_shifted_control_cannot_certify_equality(tmp_path):
    wet = grid(tmp_path / 'wet', range(27))
    for altered in (
        {},
        grid(tmp_path / 'short', range(26)),
        grid(tmp_path / 'nan', [*range(26), float('nan')]),
        grid(tmp_path / 'shifted', range(27), center='1 0 0'),
    ):
        with pytest.raises(AssertionError):
            case['compare'](wet, wet, altered)
