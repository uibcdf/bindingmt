"""Check the 7LA9 oxygen comparisons without requiring the shared mmCIF."""

import runpy
from pathlib import Path

import numpy as np
import pytest
from pyunitwizard.record import QuantityRecord

from bindingmt import pyunitwizard as puw

STUDY = (
    Path(__file__).resolve().parents[2]
    / 'devguide/validation/data/openplbind_7la9_solvent_2026-12-28'
)
case = runpy.run_path(str(STUDY / 'solvent.py'))
match = case['compare_oxygens']


def test_distinct_edo_oxygens_do_not_supply_a_shared_atom():
    result = match({1843: 652, 1845: 652}, [(1845, 1)], [(1843, 2)])
    assert result == dict(shared_oxygen=[], shared_groups=[], group_only_rule=[652])


def test_two_oxygens_with_multiple_neighbors_count_as_one_group():
    result = match(
        {1843: 652, 1845: 652},
        [(1845, 1), (1843, 2), (1843, 3)],
        [(1843, 4), (1845, 4)],
    )
    assert result == dict(
        shared_oxygen=[1843, 1845], shared_groups=[652], group_only_rule=[652]
    )


def test_waters_numbered_301_are_on_different_chains():
    result = match({1847: 768, 1890: 867}, [(1847, 1)], [(1890, 2)])
    assert not result['shared_groups'] and not result['group_only_rule']


def test_protein_only_contact_outside_saved_groups_is_allowed():
    assert not match({1858: 779}, [(1907, 1)], [(1858, 2)])['shared_oxygen']


def test_unsampled_ligand_contact_invalidates_the_ten_group_comparison():
    with pytest.raises(ValueError, match='outside'):
        match({1858: 779}, [], [(1907, 2)])


@pytest.mark.parametrize(
    'current',
    [
        {},
        {(0, 2): 2.8},
        {(1, 0): 2.8},
        {(0, 1): 0.28},
        {(0, 1): float('nan')},
    ],
)
def test_equal_contact_counts_do_not_certify_labels_or_distances(current):
    with pytest.raises(ValueError, match='Changed'):
        case['verify_edges']({(0, 1): 2.8}, current)


def test_environment_pairs_change_direction_exactly_once():
    def table(pairs):
        return dict(
            context=dict(
                source_id=case['REF']['SOURCE']['id'],
                structure_index=0,
                structure_chemical_state_index=0,
                pbc=False,
            ),
            group_coverage='complete',
            local_pairs=pairs,
            distances=QuantityRecord.from_quantity(
                puw.quantity(np.array([0.3] * len(pairs)), 'nm'),
                field='bindingmt.contacts.distances',
            ).to_dict(),
        )

    assert case['edges'](table([(327, 1858)]), reverse=True) == pytest.approx(
        {(1858, 327): 3.0}
    )
    with pytest.raises(ValueError, match='Repeated'):
        case['edges'](table([(327, 1858)] * 2), reverse=True)


def test_atom_and_residue_coverage_differ():
    atoms = [dict(group_index=g) for g in (1, 1, 2)]
    assert case['direct_membership'](atoms, {0, 1, 2}, {0}) == {
        '0': dict(atom=True, group=True),
        '1': dict(atom=False, group=True),
        '2': dict(atom=False, group=False),
    }


def values(record, field):
    quantity = QuantityRecord.from_dict(record).to_quantity(
        field='7LA9.solvent.' + field, unit='angstrom', dimensionality={'[L]': 1}
    )
    return puw.get_value(quantity, to_unit='angstrom')


@pytest.mark.parametrize('unit', ['nm', 'pm'])
def test_all_saved_oxygen_memberships_and_thresholds(unit):
    report = case['REF']['checked'](
        STUDY / 'solvent.json',
        '5b323e1dad57f13d687b160bd9639a08f86a04582940533c8606e0e5fe903fa0',
    )
    atoms = report['atoms']
    groups = {i: atoms[str(i)]['group_index'] for i in report['oxygen_indices']}
    assert len(groups) == 11 and len(set(groups.values())) == 10
    assert report['site_size'] == 60 and report['direct_pairs'] == 115
    with puw.context(standard_units=[unit, 'ps']):
        cutoffs = values(report['cutoffs'], 'cutoffs')
        np.testing.assert_allclose(cutoffs, case['CUTOFFS'], rtol=0, atol=1e-12)
        for limit, screen, count in zip(
            cutoffs, report['screens'], [2, 3, 3, 4], strict=True
        ):
            sides = {}
            for role, record in report['contacts'].items():
                pairs = record['pairs']
                distances = values(record['distances'], 'distances')
                assert len(pairs) == len(distances)
                rows = screen['pair_rows'][role]
                assert rows == np.flatnonzero(distances <= limit).tolist()
                sides[role] = [pairs[j] for j in rows]
            result = match(groups, **sides)
            assert all(screen[k] == v for k, v in result.items())
            assert len(result['shared_groups']) == count
        assert report['screens'][2]['shared_oxygen'] == [1847, 1858, 1891]
        assert 15 not in report['screens'][2]['pair_rows']['protein']
        assert values(report['contacts']['protein']['distances'], 'distances')[
            15
        ] == pytest.approx(3.500823)
        assert report['direct_membership']['protein']['645'] == dict(
            atom=False, group=True
        )


@pytest.mark.parametrize(
    ('protein', 'ligand', 'matched'),
    [
        ([(1, 2)], [(3, 4)], []),
        ([(1, 2)], [(1, 4), (1, 5)], [(2, 1, 4), (2, 1, 5)]),
        ([(1, 2), (3, 6)], [(3, 4), (1, 5)], [(2, 1, 5), (6, 3, 4)]),
    ],
)
def test_tyr97_preserves_all_triples_for_the_same_water(protein, ligand, matched):
    followup = runpy.run_path(str(STUDY / 'tyr97.py'))
    assert followup['shared_water'](protein, ligand) == matched


def test_tyr97_uses_six_source_waters_and_actual_xr7_labels():
    report = case['REF']['checked'](
        STUDY / 'tyr97.json',
        '93333fa67b8a4d5da1902080e2fe353d1715ed74cf6290372a497017df0f70e4',
    )
    sources = set()
    names = {}
    for key, count in [('1', 114), ('2', 81), ('3', 73)]:
        row = report['assemblies'][key]
        assert row['water_count'] == count and row['direct_pairs'] == []
        first, second = row['screens']
        assert len(first['triples']) == 2 and first['triples'] == second['triples']
        for record, limit in zip(row['screens'], (3.0, 3.5), strict=True):
            assert case['REF']['angstrom'](record, 'cutoff') == pytest.approx(limit)
            distances = values(record['distances'], 'distances')
            assert distances.shape == (2, 2) and np.all(
                (distances > 0) & (distances <= limit)
            )
        for triple in first['triples']:
            tyr, water, ligand = [row['atoms'][str(i)] for i in triple]
            assert tyr['name'] == 'OH' and tyr['group'] == '97' and water['name'] == 'O'
            sources.add(water['source_index'])
            names[tyr['chain']] = ligand['chain'], ligand['name']
    assert len(sources) == 6
    assert names == {
        'A': ('G', 'O02'),
        'D': ('G', 'O08'),
        'B': ('O', 'O08'),
        'F': ('O', 'O02'),
        'C': ('R', 'O02'),
        'E': ('R', 'O08'),
    }
