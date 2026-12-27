"""Verify the focused 27 December checks against their original producers offline."""

import argparse
import runpy
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree

from pytest_receptor import read_artifact

DATA = Path(__file__).resolve().parents[1]
INTEGRATED = runpy.run_path(str(DATA / 'candidate_2026-12-26/verify_integrated.py'))
LAB = INTEGRATED['LAB']
read, digest = LAB['read'], LAB['digest']
REVIEW = 'candidate-review-b12b1c07-20261227'
CHECKSUM = 'aa1121185c6a0b5093b87db5b17d7aed0f27c6a22c06b0a2dd16b8ef80e73be5'


def check_tests(candidate, evidence, sdk):
    INTEGRATED['cases'](candidate / 'junit.xml', 4493, 26)
    skipped = {
        (row.get('classname'), row.get('name'))
        for row in ElementTree.parse(candidate / 'junit.xml').iter('testcase')
        if row.find('skipped') is not None
    }
    assert Counter(module for module, _ in skipped) == {
        'tests.test_site_pharmacophore': 11,
        'tests.test_site_topomt': 15,
    }
    # The older wheel run included the temporary test directory in its class names.
    h5 = {
        ('tests.test_h5bdm', name)
        for name in LAB['passed_tests'](candidate / 'negative.xml')
    }
    assert len(h5) == 18
    source = read(evidence / 'source-cases.json')
    for mode, expected in [('source', skipped), ('wheel', skipped), ('h5', h5)]:
        assert INTEGRATED['cases'](evidence / f'{mode}.xml', len(expected)) == expected
        receipt = read(evidence / f'{mode}-cases.json')
        events = read_artifact(evidence / f'{mode}.jsonl')
        assert events.complete and events.integrity_valid
        assert not events.final.data['artifact_policy']['truncated']
        calls = Counter(
            event.data['nodeid']
            for event in events.events
            if event.type == 'phase'
            and event.data['phase'] == 'call'
            and event.data['outcome'] == 'passed'
        )
        assert calls == Counter(
            f'{module.replace(".", "/")}.py::{name}' for module, name in expected
        )
        counts = receipt['counts']
        assert events.final.data['counts'] == counts
        assert (
            counts['passed']
            == counts['executed']
            == counts['collected']
            == len(expected)
        )
        assert not any(counts[k] for k in ('errors', 'failed', 'skipped', 'warnings'))
        assert receipt['mode'] == mode
        installed = mode != 'source'
        origin = 'installed' if installed else 'source'
        assert receipt['origins']['bindingmt'] == f'{origin}/bindingmt/__init__.py'
        assert receipt['support'] == (sdk if installed else None)
        assert receipt['files'] == (719 if installed else 0)
        assert receipt['policy']['default_form'] == 'pint'
        assert receipt['policy']['standard_units'][:2] == ['nm', 'ps']
        if mode == 'wheel':
            assert receipt['case_sha256'] == source['case_sha256']
            for name in ('pharmacophoremt', 'topomt', 'molsysmt'):
                assert receipt['origins'][name] == source['origins'][name]
    print(
        '26 original skips matched on source and wheel. All 18 installed H5BDM cases matched.'
    )


def check_studies(evidence, pins):
    original = read(DATA.parents[1] / 'releases/0.5.0_candidate_receipt.json')
    extended = read(evidence / 'extended.json')
    for package in ('bindingmt', 'molsysmt'):
        assert extended[package] == pins[package]['version']
    assert extended['received'] == {
        k: original['installed_e1_e3'][k] for k in ('E1', 'E2', 'E3')
    }
    assert extended['inputs']['5x72-e2.h5bdm'] == extended['received']['E2']['sha256']
    pair = read(evidence / '1iep.json')
    producer = read(DATA / 'e5_candidate_replay_2026-12-04/receipt.json')
    assert pair['source'] == producer['source_commit'] != pins['bindingmt']['head']
    assert (
        pair['bindingmt'] == pins['bindingmt']['version'] and pair['new_searches'] == 0
    )
    report = producer['standalone_receiving_report']
    assert (
        set(pair['checks'])
        == set(report['runs'])
        == {'reference', 'displaced_box_control'}
    )
    for arm, check in pair['checks'].items():
        assert check['decoded_sha256'] == report['manifest_sha256'][arm]
        assert check['rows'] == report['runs'][arm]['recorded_poses']
        assert check['near_native'] == report['runs'][arm]['recorded_near_native_count']
    assert pair['refusals'] == [
        'The recorded and replayed source revisions differ.',
        'The recorded source-to-PDBQT atom map differs from the source.',
    ]
    print('Saved E1–E3, both 1IEP arms and both refusals matched. No new searches.')


def check_reference(evidence, prior, expected, version):
    hashes = LAB['inventory'](prior, expected)
    for name in ('received/gb/endpoint.json', 'received/gb/comparison.json'):
        assert digest(prior / name) == hashes[name]
    base = read(prior / 'received/gb/endpoint.json')
    report = read(prior / 'received/gb/comparison.json')
    assert base['evaluator']['platform'] == 'Reference'
    assert base['evaluator']['version'] == '0.24.0+369.g942c8483c / 8.6.1'
    assert (
        report['structure_indices'] == [3, 0, 2, 1]
        and report['chemical_state_index'] == 0
    )
    assert report['max_abs_reference_role_error_kJ_per_mol'] <= 1e-6
    assert report['max_abs_cuda_signed_error_kJ_per_mol'] <= 0.01
    assert set(report['negative_inheritance_reports']) == {'receptor', 'ligand'}
    assert (
        report['negative_contexts_created'] == 0
        and report['rehashed_failed_inheritance_rejected']
    )
    ids = {base['record_id']}
    for path in (evidence / 'source-gb', evidence / 'received/gb'):
        endpoint = path / 'endpoint.json'
        saved = read(endpoint)
        ids.add(saved['record_id'])
        assert saved == dict(
            base,
            record_id=saved['record_id'],
            content_sha256=saved['content_sha256'],
            producer=dict(base['producer'], version=version),
        )
        assert read(path / 'comparison.json') == dict(
            report,
            endpoint_record_id=saved['record_id'],
            endpoint_sha256=digest(endpoint),
        )
    assert len(ids) == 3
    audit = (evidence / 'audit.log').read_text()
    assert 'MM/GBSA readback passed with OpenMM, ParmEd and Vina blocked.' in audit
    assert '310 comparisons, 210 assignments' in audit
    print(
        'Both Reference results and adverse controls agree. Saved Foldseek counts matched.'
    )


def verify(root):
    candidate = root / INTEGRATED['FIX']
    LAB['verify_inventory'](candidate, INTEGRATED['FIX_SUM'])
    provider = root.parents[1] / INTEGRATED['PROVIDER']
    with INTEGRATED['reopen'](root, provider, root / REVIEW, CHECKSUM) as folder:
        run = read(folder / 'run.json')
        evidence = folder / 'evidence'
        pins = read(evidence / 'pins.json')
        assert pins['bindingmt']['head'] == run['source'] == INTEGRATED['COMMIT']
        assert (
            run['pair']
            == read(candidate / 'run.json')['pair']
            == read(evidence / 'wheel.json')
        )
        for name in ('preflight.json', 'solvent-profile.json'):
            current, prior = (
                read(path / name) for path in (evidence, candidate / 'evidence')
            )
            for profile in (current, prior):
                assert not profile['blockers']
                for package in profile['sources'].values():
                    for key in ('path', 'native_path'):
                        if key in package:
                            package[key] = package[key].split('/receiver/', 1)[1]
            assert current == prior
        resources = read(folder / 'resources.json')
        assert set(resources) == set(run['accepted']) | set(run['excluded'])
        for name, step in resources.items():
            assert (
                step['status'] == int(name in ('check', 'control'))
                and not step['interrupted']
            )
            assert (
                step['min_available_kib'] >= run['resources']['stop_below_gib'] * 2**20
            )
            assert (
                step['unit_peak_sample_bytes'] <= run['resources']['high_gib'] * 2**30
            )
        assert 'AssertionError:' in (folder / 'attempt/check.log').read_text()
        assert 'AssertionError' in (evidence / 'control.log').read_text()
        check_tests(candidate / 'evidence', evidence, run['sdk'])
        check_studies(evidence, pins)
        prior = root / LAB['SOURCE']
        check_reference(
            evidence, prior, run['parents'][prior.name], pins['bindingmt']['version']
        )


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Verification requires assertions.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('local_data', type=Path)
    verify(parser.parse_args().local_data.resolve())
