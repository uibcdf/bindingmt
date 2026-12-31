"""Cross-check the workflow receipts without engines, private archives or network."""

import json
from collections import Counter
from pathlib import Path

import pytest

ROOT = (
    Path(__file__).resolve().parents[2]
    / 'devguide/validation/data/docking_workflows_2026-12-31'
)


def read(name):
    return json.loads((ROOT / (name + '.json')).read_bytes())


def test_crossed_probe_grid():
    rows = read('probe_grid')
    assert [
        (row['exhaustiveness'], row['cap'], row['sites'], row['all_seeds'])
        for row in rows
    ] == [(1, 5, 6, 2), (1, 20, 21, 3), (20, 5, 5, 5), (20, 20, 22, 17)]
    for row in rows:
        assert row['seeds'] == [123, 124, 125]
        assert all(0 < n <= row['cap'] for n in row['returned'])
        assert row['matches']['1UV6']['oxygens'] is None
    assert [len(x['matches']['1UW6']['oxygens']) for x in rows] == [3, 3, 3, 7]


def test_shared_water_axes():
    runs = read('comparison')['runs']
    assert len(runs) == 4
    counts = Counter()
    for name, run in runs.items():
        assert name.endswith(str(run['seed']))
        for pose in run['poses']:
            counts['poses'] += 1
            assert len(pose['sites']) == len({s['serial'] for s in pose['sites']})
            for site in pose['sites']:
                counts[site['status']] += 1
                counts['overlaps'] += bool(site['overlaps'])
                counts['candidate'] += bool(site['bridge_candidate'])
                if site['matched']:
                    counts['match'] += 1
                    assert pose['rank'] == 1 and pose['ligand']['recovered']
                    assert site['serial'] == 21 and site['oxygen_index'] == 4582
                    assert not site['bridge_candidate']
                if site['status'] != 'retained' or name.startswith('1UW6'):
                    assert site['matched'] is None
    assert counts == dict(
        poses=7,
        retained=36,
        displaced=12,
        unresolved=1,
        overlaps=18,
        candidate=8,
        match=3,
    )
    assert runs['1UW6-123']['counts']['matches'] is None
    recorded = read('recording')
    assert recorded['pins']['declared_capture_sha256'] == runs['1UW6-123']['ad4_sha256']
    assert (
        recorded['decision']['report_sha256']
        == runs['1UW6-123']['classification_sha256']
    )
    assert recorded['rejection']['rejection']['argument'] == 'water_map'


def test_caps_and_source_panel():
    caps = read('caps')
    assert len(caps) == 4
    for model in caps.values():
        assert model['atoms'] == 1955
        assert {
            (cap['chain'], cap['cap'], cap['assignments']) for cap in model['caps']
        } == {(c, t, 54) for c in 'CE' for t in ('ACE', 'NME')}
        assert model['readiness']['bond_order'] == 'partial'
    panel = read('panel')
    assert (panel['rows'], panel['pdb_ids']) == (219, 218)
    assert panel['3K97']['bridging'] == panel['3K97']['near_both'] == [237, 238]
    intake = read('intake')
    assert list(intake) == list(panel['selection'])
    assert len({r['uniprot'] for r in intake.values()}) == 6
    for key, row in intake.items():
        assert row['ligand_copies'] == 1 and row['water_hydrogens'] == 0
        assert key.split('/')[0] not in panel['development']
    assert Counter(min(x['bridges'], 2) for x in panel['selection'].values()) == {
        0: 2,
        1: 2,
        2: 2,
    }


def test_dry_pose_panel_is_registered_without_outcomes():
    record = read('slots')
    assert record['status'] == 'registered_before_preparation'
    assert record['protocol'] == dict(
        engine='vina',
        scoring='vina',
        receptor_water='dry',
        cpu=1,
        exhaustiveness=8,
        n_poses=2,
        energy_range_kcal_per_mol=3,
    )
    assert record['slots'] == [
        {
            'search_id': key.replace('/', '-') + f'-dry-vina-{seed}',
            'key': key,
            'seed': seed,
        }
        for key in read('panel')['selection']
        for seed in (123, 124, 125)
    ]
    assert len({row['search_id'] for row in record['slots']}) == 18


def test_panel_templates_preserve_conflicts():
    intake = read('intake')
    rows = read('components')
    assert list(rows) == list(intake)
    conflicts = {
        '5HKO/A/62W': 'descriptor_assignment_ambiguous',
        '3SSJ/A/FNU': 'descriptor_chemistry_conflict',
    }
    for key, row in rows.items():
        tables = row['tables']
        assert tables['coverage']['graph'] == 'same_stored_relationships'
        assert tables['status'] == 'unassessed'
        assert {i['field'] for i in tables['issues']} == {'n_unpaired_electrons'}
        for program in ('CACTVS', 'OpenEye OEToolkits'):
            record = row[program]
            diagnostic = record['descriptor']
            assert diagnostic['search_complete']
            assert diagnostic['assignment_consensus_complete'] == (key not in conflicts)
            assert record['ccd_sha256'] == tables['ccd_sha256']
            assert sorted(j for _, j in record['template_to_deposit']) == sorted(
                intake[key]['ligand_indices']
            )
            if key in conflicts:
                assert record['source_status'] == 'conflict'
                assert record['source_issues'][0]['reason'] == conflicts[key]
                assert 'copied_fields' not in record
                assert diagnostic['n_graph_matches'] == 2
                if key == '5HKO/A/62W':
                    assert diagnostic['n_compatible_matches'] == 2
                else:
                    assert diagnostic['n_compatible_matches'] == 0
                    assert diagnostic['chemistry_conflicts']['matches_by_field'] == {
                        'atom_is_aromatic': 2
                    }
            else:
                assert record['source_status'] == 'constructed'
                assert record['status'] == 'compatible'
                assert record['copied_fields']['formal_charge'] == 'present'


def test_viewer_filter_keeps_camera_and_stored_interactions():
    result = read('viewer')
    assert result['browser']['automatic']
    assert result['browser']['errors'] == result['browser']['failures'] == []
    assert result['camera-all-families'] == result['camera-hydrophobic-filtered']
    before, after = result['3ptb-reordered'], result['filter']
    for record in (before, after):
        assert (record['position'], record['frame'], record['pose']) == (4, 0, 'pose_1')
        assert record['blocked_calls'] == 0
        assert record['stored'] == {'hbonds': 3, 'hydrophobic': 2}
    assert before['drawn'] == before['stored']
    assert after['drawn'] == {'hbonds': 3, 'hydrophobic': 0}


def test_ligand_ordering_is_a_sensitivity_measure():
    record = read('modes')
    assert len(record['pairs']) == 14 and record['short'] == 28
    assert (
        sum(
            arm['retained']
            for pair in record['pairs'].values()
            for arm in pair.values()
        )
        == 70
    )
    assert record['control']['weak']['aggregate'] == pytest.approx(-5.0, abs=0.001)
    for settings, changes in record['transitions'].items():
        labels = [p for members in changes.values() for p in members]
        assert len(labels) == 14 and set(labels) == set(record['pairs'])
        if settings.startswith('1/'):
            assert all(a == b for a, b in (s.split(' -> ') for s in changes))
    assert len(record['transitions']['5/1.0']['benzene -> p-xylene']) == 1
    assert len(record['transitions']['5/1.0']['p-xylene -> benzene']) == 1
    assert 'benzene -> p-xylene' not in record['transitions']['5/2.0']


def test_mapped_core_pairs():
    data = read('galectin')
    assert len(data['source_indices']) == 44 and 2273 not in data['source_indices']
    assert data['starts']['amide']['distance_47_497_angstrom'] == pytest.approx(
        1.58, abs=0.005
    )
    rows = data['rows']
    assert len(rows) == 24
    assert Counter(r['treatment'] for r in rows if r['status']['code']) == {'free': 7}
    for ligand in ('parent', 'methyl', 'amide', 'isobutyl'):
        for treatment in ('fixed', 'restrained', 'free'):
            pair = [
                r for r in rows if r['ligand'] == ligand and r['treatment'] == treatment
            ]
            assert len(pair) == 2
            wet, dry = pair
            assert wet['waters'] == dry['waters'] + [[19261, 19262, 19263]]
            assert dry['waters'] == [[8926, 8927, 8928], [8929, 8930, 8931]]
            for arm in pair:
                assert arm['status']['code'] in (0, 1)
                if arm['status']['code']:
                    assert arm['status']['iterations'] == 500
                assert arm['max_angstrom'] >= arm['rmsd_angstrom'] >= 0
                if treatment == 'fixed':
                    assert arm['max_angstrom'] < 1e-6


def test_budget_check_uses_every_free_start():
    baseline, later = read('galectin'), read('extended')
    for key in ('source_indices', 'starts', 'reference_sha256', 'trace_sha256'):
        assert later[key] == baseline[key]
    assert later['protocol'] == {**baseline['protocol'], 'maxiter': 1500}
    first = [r for r in baseline['rows'] if r['treatment'] == 'free']
    assert len(later['rows']) == len(first) == 8
    for original, repeat in zip(first, later['rows'], strict=True):
        for key in ('id', 'waters', 'ligand', 'treatment'):
            assert repeat[key] == original[key]
        if original['status']['code'] == 0:
            assert repeat == original
        else:
            assert repeat['status']['iterations'] > 500
        if repeat['status']['code']:
            assert repeat['status']['iterations'] == 1500
