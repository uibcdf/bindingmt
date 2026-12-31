"""Check the public receipts without reading a single private pose or reference."""

import json
from collections import Counter
from hashlib import sha256
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / 'devguide/validation/data'
PANEL = DATA / 'independent_panel_2026-12-31'
EARLIER = DATA / 'docking_workflows_2026-12-31'


def read(path):
    return json.loads(path.read_bytes())


def test_all_registered_ids_have_a_disposition_without_outcomes():
    raw = (EARLIER / 'slots.json').read_bytes()
    summary = read(PANEL / 'summary.json')
    states = read(PANEL / 'states.json')
    assert sha256(raw).hexdigest() == summary['registration_sha256']
    assert set(summary) == {
        'registration_sha256',
        'search_sha256',
        'counts',
        'per_slot',
    }
    slots = json.loads(raw)['slots']
    assert len(slots) == 18 and len({s['search_id'] for s in slots}) == 18
    counts = Counter()
    for s, measurement in zip(slots, summary['per_slot'], strict=True):
        assert set(measurement) == {'search_id', 'status', 'returned'}
        assert measurement['search_id'] == s['search_id']
        status = measurement['status']
        counts[status] += 1
        state = states[s['key']]
        if state['gaps']:
            assert state['status'] == 'not_admitted' and status == 'unavailable'
            assert measurement['returned'] == 0
        else:
            assert state['status'] == 'admitted' and status == 'returned'
            assert 1 <= measurement['returned'] <= 2
    assert counts == summary['counts'] == {'returned': 9, 'unavailable': 9}
    assert sum(x['returned'] for x in summary['per_slot']) == 16


def test_state_review_covers_the_exact_assemblies():
    states = read(PANEL / 'states.json')
    registered = read(EARLIER / 'intake.json')
    reviewed = read(PANEL / 'reviewed.json')['distances_angstrom']
    assert states.keys() == registered.keys()
    assert len({v['uniprot'] for v in states.values()}) == 6
    assert set(reviewed) == {
        key for key, v in states.items() if v['status'] == 'admitted'
    }
    for key, state in states.items():
        assert state['crystal_sha256'] == registered[key]['sha256']
        assert state['ligand']['heavy_atoms'] == len(registered[key]['ligand_indices'])
        matches = state['ligand']['complete_matches']
        assert (
            set(matches) == {'CACTVS', 'OpenEye OEToolkits'}
            and min(matches.values()) > 0
        )
        if key not in reviewed:
            assert all(x['distance'] > 1.7 for x in state['gaps'])
            continue
        assert state['n_donors'] > 0 and set(state['input_sha256']) == {
            'partner',
            'receptor',
        }
        assert len(reviewed[key]) == state['assembly_copies']
        for copy in reviewed[key]:
            assert copy['nearest_heavy'] > 2
            assert all(x > 10 for x in copy['nearest_repaired'])
            if state['terminal'] == 'NME':
                assert copy['nearest_cap'] > 10


def test_overlap_inventory_covers_both_normalizations_without_pose_labels():
    screen = read(PANEL / 'overlap.json')
    for control in screen['controls'].values():
        raw = (DATA.parents[2] / control['path']).read_bytes()
        assert sha256(raw).hexdigest() == control['sha256']
    states = read(PANEL / 'states.json')
    assert screen['comparisons'].keys() == states.keys()
    assert len(screen['control_ligands']) == 5
    for key, row in screen['comparisons'].items():
        assert (
            sum(row['heavy_elements'].values()) == states[key]['ligand']['heavy_atoms']
        )
        assert row['identical_inventories'] == []
        assert row['heavy_elements'] not in screen['control_ligands'].values()
        assert set(row['identity']) == {
            '1HSG/A',
            '1HSG/B',
            '1STP/A',
            '181L/A',
            '5X72/A',
        }
        for comparison in row['identity'].values():
            assert set(comparison) == {'candidate_percent', 'control_percent'}
            assert all(0 <= value < 100 for value in comparison.values())


def test_water_replay_agrees_with_saved_cross_run_counts():
    trace = read(PANEL / 'trace.json')
    summary = trace.pop('comparison')
    assert summary['parameters']['contact_cutoff_angstrom'] == 3.5
    assert summary['parameters']['overlap_cutoff_angstrom'] == 2.03
    assert set(trace) == {'1IEP-123', '1IEP-124', '1IEP-125'}
    compared = 0
    for key, row in trace.items():
        assert row['name'] == 'bindingmt.evaluate_water_sites'
        assert row['parameters']['site_cutoff_angstrom'] == 1.5
        assert (
            row['children'].count('molsysmt.form.string_pdbqt_text.read_hydrated_poses')
            == 2
        )
        counts = row['summary']['site_occurrences']
        assert counts['retained'] == counts['matches'] + counts['unmatched']
        assert counts['matches'] + counts['missed'] == 15 * row['summary']['poses']
        assert counts['matches'] == 1, key
        compared += row['summary']['poses']
    assert compared == summary['summary']['reference_status']['compared'] == 5


def test_keep_both_paired_starts_and_the_original_limit():
    report = read(PANEL / 'isobutyl.json')
    original = read(EARLIER / 'extended.json')
    assert report['trace_sha256'] == original['trace_sha256']
    assert report['selected'] == 364 and report['excluded'] == 129
    assert report['selected_minimum_angstrom'] > report['original_minimum_angstrom']
    old = [row for row in original['rows'] if row['ligand'] == 'isobutyl']
    assert [r['status']['code'] for r in old] == [1, 0]
    for before, after in zip(old, report['observations'], strict=True):
        assert before['waters'] == after['waters']
        assert after['status']['code'] == 0
        assert after['status']['iterations'] < original['protocol']['maxiter'] == 1500
        assert after['rmsd_angstrom'] > 4
