"""The pinned dry.py decisions and removed rows have separate meanings."""

import pytest
import pyunitwizard as puw
from pyunitwizard.record import QuantityRecord

from bindingmt.exceptions import WaterSiteOutputError
from bindingmt.water_sites import _decisions

GRID = 'Grid range: 1.00 [ +/- 3 points : 1.12 ] '
STRONG = GRID + ' in getpoints, best: -0.50 \t [ Water STRONG ( -0.50 ) +++ ]'
WEAK = GRID + ' in getpoints, best: -0.30 \t [ Water  WEAK  ( -0.30 )  +  ]'
DISPLC = GRID + ' in getpoints, best: -0.30 \t [ Water DISPLC ( -0.30 )  D  ]'
OUTSIDE = GRID + '\t [ Water DISPLC ( 0.00 )  D  ]'
EMPTY = GRID + ' in getpoints, best: 999.00 \t [ Water DISPLC ( 999.00 )  D  ]'


def trace(folder, lig='', rec='', strong='', weak=''):
    for role, payload in [('lig', lig), ('rec', rec)]:
        (folder / f'DEBUG_{role}_overlap.pdb').write_text(f'MODEL\n{payload}ENDMDL\n')
    for label, payload in [('STRONG', strong), ('WEAK', weak)]:
        (folder / f'poses_ADT_{label}.pdb').write_text(payload)


def log(*lines):
    return '\n'.join([f'[ filtered pose contains {len(lines)} waters ]', *lines])


def raw(*names):
    return [{'atom_name': 'W', 'pdbqt_line': name} for name in names]


def test_overlap_rows_do_not_consume_scores_or_change_raw_order(tmp_path):
    trace(tmp_path, 'b\n', 'd\npartner\n', 'a\n', 'e\n')
    decisions = _decisions(
        tmp_path, log(STRONG, DISPLC, WEAK), raw('a ', 'b', 'c', 'd', 'e')
    )
    assert [(s['status'], s['reason'], s['provider_label']) for s in decisions] == [
        ('retained', 'water_map', 'STRONG'),
        ('unresolved', 'ligand_overlap', None),
        ('displaced', 'water_map', 'DISPLC'),
        ('unresolved', 'receptor_overlap', None),
        ('retained', 'water_map', 'WEAK'),
    ]
    assert decisions[1]['map_affinity'] is decisions[3]['map_affinity'] is None
    values = []
    for item in (decisions[0], decisions[2], decisions[4]):
        q = QuantityRecord.from_dict(item['map_affinity']).to_quantity(
            field='bindingmt.autodock4.water_affinity', unit='kcal/mol'
        )
        values.append(float(puw.get_value(q, to_unit='kcal/mol')))
    assert values == pytest.approx([-0.50, -0.30, -0.30])


def test_no_sample_and_measured_zero_are_distinct(tmp_path):
    trace(tmp_path)
    rows = _decisions(
        tmp_path,
        log(OUTSIDE, EMPTY, DISPLC.replace('-0.30', '0.00')),
        raw('a', 'b', 'c'),
    )
    assert [s['reason'] for s in rows] == ['outside_map', 'no_grid_sample', 'water_map']
    assert [s['status'] for s in rows] == ['unresolved', 'unresolved', 'displaced']
    assert all(s['provider_label'] == 'DISPLC' for s in rows)
    assert rows[0]['map_affinity'] is rows[1]['map_affinity'] is None


@pytest.mark.parametrize(
    'lines,sites,kwargs',
    [
        (log(), raw('a'), {}),
        (log(DISPLC, DISPLC), raw('a'), {}),
        (log(DISPLC), raw('a', 'a'), {}),
        (log(DISPLC), raw('a'), {'weak': 'a\n'}),
        (log(STRONG), raw('a'), {'strong': 'unknown\n'}),
        (log(WEAK), raw('a'), {}),
        (log(), raw('a'), {'lig': 'a\n', 'rec': 'a\npartner\n'}),
        (log(), raw('a'), {'rec': 'a\n'}),
        (log(), raw('a'), {'lig': 'other\n'}),
        (log(), [{'atom_name': 'WAT', 'pdbqt_line': 'a'}], {'lig': 'a\n'}),
        (log(OUTSIDE.replace('0.00', '-0.12')), raw('a'), {}),
        (log(STRONG.replace('-0.50', '-0.31', 1)), raw('a'), {'strong': 'a\n'}),
        (log(DISPLC.replace('DISPLC', 'OTHER')), raw('a'), {}),
    ],
)
def test_absent_or_conflicting_evidence_never_counts_as_displacement(
    tmp_path, lines, sites, kwargs
):
    trace(tmp_path, **kwargs)
    with pytest.raises(WaterSiteOutputError) as caught:
        _decisions(tmp_path, lines, sites)
    assert caught.value.code == 'BMT-E016'
