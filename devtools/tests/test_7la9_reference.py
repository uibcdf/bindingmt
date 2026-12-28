"""Small controls for the 7LA9 observations, independent of shared files."""

import runpy
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
case = runpy.run_path(
    str(ROOT / 'devguide/validation/data/openplbind_7la9_2026-12-27/reference.py')
)


def test_chain_comparison_uses_atom_pairs_and_allows_shared_ligand_atoms():
    case['check_union'](
        {'C': [[194, 1806]], 'E': [[1150, 1806]], 'dimer': [[1150, 1806], [194, 1806]]}
    )


@pytest.mark.parametrize(
    ('right', 'joint'),
    [
        ([[1150, 1806]], [[194, 1806], [1150, 1807]]),
        ([[1150, 1806]], [[194, 1806]]),
        ([[194, 1806]], [[194, 1806], [194, 1806]]),
        ([[1150, 1806]] * 2, [[194, 1806], [1150, 1806], [1150, 1806]]),
    ],
)
def test_dimer_refuses_replaced_missing_and_duplicate_pairs(right, joint):
    with pytest.raises(ValueError, match='disjoint union'):
        case['check_union']({'C': [[194, 1806]], 'E': right, 'dimer': joint})


def test_keep_complete_edo_and_only_the_observed_water():
    # EDO C1 does not touch XR7, but belongs to the same molecule as O1.
    atoms = [dict(group_index=g) for g in (652, 652, 652, 652, 768, 867)]
    pairs = {'waters': [[4, 1815]], 'EDO': [[1, 1783], [1, 1784]]}
    assert case['solvent_axis'](atoms, pairs) == [0, 1, 2, 3, 4]


def test_same_water_number_on_another_chain_is_a_different_observation():
    atoms = [
        dict(group_index=768, group_id='301', chain_id='JA'),
        dict(group_index=867, group_id='301', chain_id='LA'),
    ]
    prior = {'contact_groups': [dict(**atoms[0], n_atom_pairs=1)]}
    pairs = dict(waters=[[0, 1815]], EDO=[], ions=[], dimer=[])
    case['check_inventory'](atoms, pairs, prior)
    pairs['waters'] = [[1, 1815]]
    with pytest.raises(ValueError, match='group identities'):
        case['check_inventory'](atoms, pairs, prior)


def test_solvent_minimum_uses_all_contacts_and_preserves_absent_partners():
    atoms = [
        dict(chain_id='CA', group_name='EDO', group_id='201'),
        dict(chain_id='JA', group_name='HOH', group_id='301'),
        dict(chain_id='E'),
    ]
    # Retain a water even when the test supplies no protein contact for it.
    pairs = dict(waters=[[1, 1815]], EDO=[[0, 1783], [0, 1784]], environment=[[2, 0]])
    distances = dict(waters=[3.080185], EDO=[3.7, 2.951731], environment=[3.393489])
    assert case['solvent_minima'](atoms, pairs, distances) == {
        'CA:EDO201': {'XR7': 2.951731, 'E': 3.393489},
        'JA:HOH301': {'XR7': 3.080185},
    }


def test_reject_wrong_cif_before_conversion(tmp_path):
    cif = tmp_path / '7LA9.cif'
    cif.write_text('data_7LA9\n')
    with pytest.raises(ValueError, match='Unexpected 7LA9 input'):
        case['capture'](cif)


def test_reject_changed_full_crystal_inventory(tmp_path):
    inventory = tmp_path / 'previous.json'
    inventory.write_text('{}')
    with pytest.raises(ValueError, match='Unexpected digest'):
        case['previous'](inventory)
