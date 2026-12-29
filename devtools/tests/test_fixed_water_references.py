"""Read the two fixed-water controls without installing any shared molecular data."""

import runpy
from itertools import combinations
from pathlib import Path

import numpy as np
import pytest
import pyunitwizard as puw
from pyunitwizard.record import QuantityRecord

STUDY = (
    Path(__file__).resolve().parents[2]
    / 'devguide/validation/data/fixed_waters_2026-12-28'
)
positions = runpy.run_path(str(STUDY / 'positions.py'))
checked = positions['REF']['checked']


def test_same_h556_survives_two_distinct_selections():
    results = checked(
        STUDY / 'receptors.json',
        'e81c5b36eb2ab402370a1e56a4620e3293b3e0d42ef6701ce209162138185a41',
    )
    dry, one, three = [results[k] for k in ('dry', 'H556', 'three')]
    assert [r['n_atoms'] for r in (dry, one, three)] == [3408, 3411, 3417]
    plan = (STUDY.parent / 'openplbind_7u2z_shell_2026-12-27/paired.md').read_text()
    assert (
        dry['sha256'] in plan and three['sha256'] in plan and one['sha256'] not in plan
    )
    (site,) = one['sites']
    other = three['sites'][1]
    for s in (site, other):
        assert s['input_atom_indices'] == [5601, 5602, 5603]
        assert s['oxygen_chain_id'] == 'H' and s['oxygen_group_id'] == '556'
    assert site['pdbqt_serials'] == [3409, 3410, 3411]
    assert other['pdbqt_serials'] == [3412, 3413, 3414]


@pytest.mark.parametrize('unit', ['nm', 'pm'])
def test_distances_preserve_all_six_oxygen_identities_and_both_fits(unit):
    result = checked(
        STUDY / 'positions.json',
        '36a011ef62400f5fa1d36bbff25c1e78504af2551aa60e25e18c15ef9d4c0023',
    )
    waters = result['waters']
    assert result['pairs'] == [a + b for a, b in combinations('ABCDEF', 2)]
    assert {w['source_index'] for w in waters.values()} == {
        5570,
        5641,
        5690,
        5726,
        5779,
        5808,
    }
    assert '97TYR' not in result['residues']
    with puw.context(standard_units=[unit, 'ps']):
        for fit, n, ce in [('backbone', 48, 0.125795), ('ca', 12, 0.093981)]:
            assert result[fit]['n_atoms'] == n
            values = QuantityRecord.from_dict(result[fit]['oxygen']).to_quantity(
                field='7LA9.oxygen_separation',
                unit='angstrom',
                dimensionality={'[L]': 1},
            )
            distances = puw.get_value(values, to_unit='angstrom')
            assert len(distances) == 15 and np.isfinite(distances).all()
            assert distances[result['pairs'].index('CE')] == pytest.approx(ce)


def test_missing_or_reordered_fit_atoms_stop_before_superposition():
    atoms = [
        (chain, residue[:-3], residue[-3:], 'CA')
        for chain in 'ABCDEF'
        for residue in positions['RESIDUES']
    ]
    axes = positions['anchors'](atoms, ('CA',))
    assert axes['F'] == list(range(60, 72))
    for changed in (atoms[:-1], atoms[:-2] + atoms[-2:][::-1]):
        with pytest.raises(AssertionError, match='F'):
            positions['anchors'](changed, ('CA',))
