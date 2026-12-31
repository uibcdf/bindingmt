"""Replay the follow-up checks offline without private molecules or an engine."""

import json
from collections import Counter
from pathlib import Path

import pytest

from devtools.pose_choices import evaluate_choices, freeze_choices, search_ledger

DATA = Path(__file__).resolve().parents[2] / 'devguide/validation/data'
BASE = DATA / 'docking_workflows_2026-12-31'
FOLLOW = DATA / 'docking_followup_2026-12-31'


def read(name, folder=FOLLOW):
    return json.loads((folder / (name + '.json')).read_bytes())


def test_original_pdb_inventory():
    raw = read('raw_fragments', BASE)['entries']
    assert [r['atoms'] for r in raw.values()] == [1653, 23, 11, 2]
    ligand = raw['3K97_A_4CD.native.pdb']
    assert ligand['last_pair'] == [1694, 1700]
    assert ligand['bonds'] == ligand['literal_bonds'] == 25


def test_admission_keeps_all_slots_unmeasured():
    rows = read('admission')
    original = read('intake', BASE)
    registry = read('slots', BASE)
    assert rows.keys() == original.keys()
    for key, r in rows.items():
        assert r['deposit_sha256'] == original[key]['sha256']
        assert r['protein_hydrogens'] == r['all_water_hydrogens'] == 0
        assert r['protein_readiness']['formal_charge'] == 'missing'
        assert r['author_chain_protein_atoms'] == r['protein_atoms'] > 0
        assert not r['admitted']
    assert {k for k, r in rows.items() if r['ligand_source'] == 'conflict'} == {
        '5HKO/A/62W',
        '3SSJ/A/FNU',
    }
    slots = registry['slots']
    pending = {s['search_id']: 'not_admitted' for s in slots}
    panel = search_ledger(slots, pending, protocol=registry['protocol'])
    check = freeze_choices(panel, dict.fromkeys(pending), 'unavailable-control')
    outcome = evaluate_choices(panel, check, {})
    assert outcome['submitted'] == outcome['opportunity']['unavailable'] == 18
    assert outcome['opportunity']['no_recovery'] == 0


def test_ligand_conflicts_distinguish_mappings_from_atoms():
    rows = read('components', BASE)
    for program in ('CACTVS', 'OpenEye OEToolkits'):
        ambiguous = rows['5HKO/A/62W'][program]['descriptor']
        assert ambiguous['n_compatible_matches'] == 2
        assert not ambiguous['assignment_consensus_complete']
        fnu = rows['3SSJ/A/FNU'][program]['descriptor']
        assert fnu['n_graph_matches'] == 2 and fnu['n_compatible_matches'] == 0
        witnesses = fnu['chemistry_conflicts']['witnesses']
        assert {w['source_atom_id'] for w in witnesses} == {
            'N1',
            'C2',
            'N2',
            'C4',
            'C5',
            'C6',
        }
        assert all(
            w['field'] == 'atom_is_aromatic'
            and w['n_matches'] == 2
            and w['source_value'] is False
            and w['sanitized_ccd_value'] is True
            and w['descriptor_value'] is True
            for w in witnesses
        )


def test_first_policy_matches_each_historical_opportunity():
    report = read('replay')
    assert len(report['rows']) == report['submitted'] == 24
    assert sum(len(r['poses']) for r in report['rows']) == 91
    cases = Counter()
    for r in report['rows']:
        assert r['chosen'] == r['poses'][0]['pose_id']
        success = [x['rmsd'] <= 2 for x in r['poses']]
        assert success == [x['recovered'] for x in r['poses']]
        if all(success):
            expected = 'first_safe'
        elif success[0]:
            expected = 'first_at_risk'
        else:
            expected = 'later_only' if any(success) else 'no_recovery'
        assert r['opportunity'] == expected
        cases[expected] += 1
    assert cases == Counter(first_safe=5, first_at_risk=12, no_recovery=7)
    assert cases == Counter(report['opportunity'])
    assert report['change']['kept_success'] == 17
    assert report['change']['kept_miss'] == 7


def test_mapped_edges_are_checked_per_inventory():
    rows = read('contacts')
    assert len(rows) == 8
    for key, group in rows.items():
        assert len(group) == 5
        assert all(group[0]['trp'])
        for r in group:
            assert (r['arg_water'] is None) == key.endswith('-2')
            assert (r['amide_direct'] is not None) == key.startswith('amide-')
    for index in (1, 3):
        assert all(
            all(g[index]['trp']) for k, g in rows.items() if k.startswith('amide-')
        )
        assert rows['amide-2'][index]['amide_direct'] == [False, True]
        assert rows['amide-3'][index]['amide_direct'] == [False, False]
    assert rows['amide-2'][-1]['amide_direct'] == [True, True]
    assert not all(rows['amide-2'][-1]['trp'])
    for k in ('isobutyl-3', 'isobutyl-2'):
        closest = rows[k][0]['closest']
        assert closest['ligand_index'] == 49 and closest['environment_source'] == 8927
        assert closest['ligand_element'] == closest['environment_element'] == 'H'
        assert closest['angstrom'] == pytest.approx(0.32419, abs=1e-5)


def test_free_control_stopping_and_directional_derivative():
    runs = read('isobutyl')
    for n, final, status in [('3', 1500, 1), ('2', 763, 0)]:
        row = runs[n]
        trace = {obs['iteration']: obs for obs in row['trace']}
        assert max(trace) == final and row['status'] == status
        assert (
            trace[final]['energy_change_kcal_per_mol']
            < trace[500]['energy_change_kcal_per_mol']
        )
        for step in trace.values():
            assert step['gradient'] == pytest.approx(
                step['finite_difference'], abs=2e-4, rel=1e-4
            )
