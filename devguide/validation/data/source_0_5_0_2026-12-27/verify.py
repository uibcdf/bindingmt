"""Reopen the private 0.5.0 qualification without building or launching the engines."""

import argparse
import runpy
from collections import Counter
from pathlib import Path
from zipfile import ZipFile

from pytest_receptor import read_artifact

DATA = Path(__file__).resolve().parents[1]
CHECKS = runpy.run_path(str(DATA / 'candidate_2026-12-27/verify.py'))
INTEGRATED = CHECKS['INTEGRATED']
LAB = INTEGRATED['LAB']
read, digest = LAB['read'], LAB['digest']
COMMIT = 'e4bba9a4a71d88288713f996245407b21928667d'
TREE = 'c229d86d707cdfdbd3f891b79c60fe6ad693765a'
NAME = 'source-0.5.0-e4bba9a4'
SUMS = 'dc7506ecefa80fa77ce9486810a6b8568540e08c7c376b5904b41f2397c3be33'
SDK = 'c4ce9c80bb595d95607e7716bab35c0b53cdfd41'
SOURCE = 'source-candidate-3611a93c-20261226'
BASE_SUM = '6a43a1708980825306caa9bf2e44f62f3a1b39b2a0ea94bd9bef09e576ae7011'


def checked_cases(xml, events):
    stream = read_artifact(events)
    assert stream.complete and stream.integrity_valid
    final = stream.final.data
    assert final['exitstatus'] == 0 and not final['artifact_policy']['truncated']
    counts = final['counts']
    assert counts['passed'] == counts['executed'] == counts['collected'] > 0
    assert not any(
        counts[k] for k in ('skipped', 'errors', 'failed', 'xfailed', 'xpassed')
    )
    cases = INTEGRATED['cases'](xml, counts['passed'])
    calls = (
        event.data['nodeid']
        for event in stream.events
        if event.type == 'phase'
        and event.data['phase'] == 'call'
        and event.data['outcome'] == 'passed'
    )

    # JUnit uses dotted paths and a separate name for the final test.
    def junit_id(node):
        path, *classes, test = node.split('::')
        return '.'.join([path.removesuffix('.py').replace('/', '.'), *classes]), test

    assert Counter(junit_id(node) for node in calls) == Counter(cases)
    print(xml.name, len(cases), 'passed')
    return cases, final


def check_suite(e, prior):
    pins = read(e / 'pins.json')
    assert pins == dict(
        read(prior / 'pins.json'), bindingmt=dict(head=COMMIT, version='0.5.0')
    )
    profile = read(e / 'preflight.json')
    assert profile == read(e / 'before.json') == read(e / 'after.json')
    assert not profile['blockers'] and not read(e / 'solvent-profile.json')['blockers']
    for name, entry in profile['sources'].items():
        assert not entry['dirty'] and entry['head'] == pins[name]['head']
        assert (
            entry['build']
            == entry['source']
            == entry['distribution']
            == pins[name]['version']
        )
    cases, final = checked_cases(e / 'junit.xml', e / 'pytest-events.jsonl')
    results = read(e / 'results.json')
    assert results['source'] == pins['bindingmt'] and not results['skipped']
    assert (
        final['counts'] == results['counts']
        and final['integrity'] == results['event_integrity']
    )
    earlier = INTEGRATED['cases'](prior / 'junit.xml', 4493, 26)
    assert earlier <= cases and INTEGRATED['REGRESSION'] in cases
    assert len(cases) == 4559
    # All former skips ran in the suite. check_tests also compares their
    # identities against each isolated run with the nine provider inputs.
    assert len((e / 'site-inputs.sha256').read_text().splitlines()) == 9
    source = read(e / 'source-distributions.json')
    assert source['phase'] == 'source'
    assert read(e / 'wheel-distributions.json') == dict(source, phase='wheel')
    assert source['python'] == '3.14.10' and source['machine'] == 'x86_64'
    assert len(source['versions']) == 257
    assert source['versions']['bindingmt']['version'] == '0.5.0'
    changed, _ = checked_cases(e / 'changed.xml', e / 'changed.jsonl')
    # The default testpaths includes tests/ only. We also requested
    # devtools/tests explicitly in both focused runs.
    assert len(changed) == 190
    assert Counter(module for module, _ in changed - cases) == {
        'devtools.tests.test_ci_source_composition': 14,
    }
    return pins, cases


def check_wheel(folder, prior, tests):
    e = folder / 'evidence'
    binding = read(e / 'wheel.json')['bindingmt']
    assert binding['head'] == COMMIT and binding['version'] == '0.5.0'
    assert binding['wheel'] == 'bindingmt-0.5.0-py3-none-any.whl'
    path = folder / 'wheels' / binding['wheel']
    assert digest(path) == binding['sha256'] and path.stat().st_size == binding['size']
    with ZipFile(path) as archive:
        assert archive.testzip() is None
        assert len(archive.namelist()) == len(set(archive.namelist()))
        runtime = [p for p in archive.namelist() if '.dist-info/' not in p]
        assert len(runtime) == binding['files'] == 117
        metadata = archive.read('bindingmt-0.5.0.dist-info/METADATA').decode()
        assert '\nVersion: 0.5.0\n' in metadata
        assert 'bindingmt/interface_search_local.py' in archive.namelist()
        assert not any(
            n.startswith(('bmt_test_support/', 'tests/')) for n in archive.namelist()
        )
    receipt = read(e / 'installed-search.json')
    assert (
        receipt['bindingmt'] == '0.5.0'
        and receipt['origin'] == 'installed/bindingmt/__init__.py'
    )
    installed, final = checked_cases(
        e / 'installed-search.xml', e / 'installed-search.jsonl'
    )
    assert final['counts'] == receipt['counts'] and len(installed) == 136
    modules = {p.split('/')[-1].removesuffix('.py') for p in receipt['cases']}
    assert installed == {(c, n) for c, n in tests if c.split('.')[-1] in modules}
    assert {'test_interface_search', 'test_interface_search_local'} <= modules
    for log in ('control', 'native050'):
        output = (e / (log + '.log')).read_text()
        assert (
            '30 comparisons, 10 hits, 10 absent interfaces, 10 unreported matches'
            in output
        )
        assert (
            '310 original comparisons, 420 alignments within both measured axes'
            in output
        )
        assert 'All 23 native files reproduced byte for byte.' in output
    CHECKS['check_tests'](prior, e, SDK)
    focused, _ = checked_cases(e / 'check.xml', e / 'check.jsonl')
    assert focused == INTEGRATED['cases'](prior / 'check.xml', 207)
    assert Counter(module for module, _ in focused - tests) == {
        'devtools.tests.test_check_pilot_sources': 5,
        'devtools.tests.test_panel_diagnostics': 4,
    }
    origins = read(e / 'consumer-origins.json')
    for package in ('bindingmt', 'molsysviewer_bindingmt', 'molsysviewer'):
        assert origins[package].endswith(f'/installed/{package}/__init__.py')
    return binding


def verify(root):
    provider = root.parents[1] / INTEGRATED['PROVIDER']
    LAB['verify_inventory'](provider, INTEGRATED['PROVIDER_SUM'])
    base = root / SOURCE
    entries = LAB['inventory'](base, BASE_SUM)
    for path in (
        'received/181l-readback.json',
        'received/panel.json',
        'received/1iep-audit.json',
    ):
        assert digest(base / path) == entries[path]
    prior = root / INTEGRATED['FIX']
    LAB['verify_inventory'](prior, INTEGRATED['FIX_SUM'])
    with INTEGRATED['reopen'](root, provider, root / NAME, SUMS) as folder:
        run = read(folder / 'run.json')
        assert (
            run['source'] == COMMIT
            and run['tree'] == TREE
            and run['version'] == '0.5.0'
        )
        e = folder / 'evidence'
        # Give the earlier readers their historical names in the temporary view.
        for alias, original in [
            ('negative.xml', 'h5.xml'),
            ('views.json', 'received/views.json'),
            ('audit.log', 'apps050.log'),
        ]:
            (e / alias).symlink_to(e / original)
        pins, tests = check_suite(e, prior / 'evidence')
        binding = check_wheel(folder, prior / 'evidence', tests)
        CHECKS['check_studies'](e, pins)
        CHECKS['check_reference'](e, base, BASE_SUM, binding['version'])
        comparison = INTEGRATED['check_readbacks'](folder, base, binding['version'])
        expected = dict(
            read(prior / 'evidence/views.json'), bindingmt=binding['version']
        )
        views = LAB['check_installed'](
            folder,
            INTEGRATED['VIEWER'],
            binding,
            read(provider / 'kernel.json')['inputs'],
            LAB['passed_tests'](prior / 'evidence/negative.xml'),
            expected,
        )
        INTEGRATED['check_transition'](
            read(folder / 'switch/receipt.json'),
            read(folder / 'switch/events.json'),
            corrected=True,
        )
        INTEGRATED['compare_hosts'](folder, provider, views, comparison)
        assert run['pair'] == read(e / 'wheel.json')
        assert run['molsysmt'] == pins['molsysmt']['head']
        assert run['provider_manifest'] == INTEGRATED['PROVIDER_SUM']
        resources = read(folder / 'resources.json')
        assert set(resources) == set(run['accepted']) | set(run['excluded'])
        for name, receipt in resources.items():
            if name in run['accepted']:
                assert receipt['status'] == 0 and not receipt['interrupted']
                assert receipt['min_available_kib'] >= 17 * 2**20
                assert (
                    receipt['max_tasks'] <= 128
                    and receipt['max_cgroup_bytes'] <= 10 * 2**30
                )
        print('Verified 0.5.0 private source and local wheel', binding['sha256'])


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('local_data', type=Path)
    verify(parser.parse_args().local_data.resolve())
