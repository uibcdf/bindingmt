"""Compare the saved Studio transitions and the installed Python, notebook and Qt results."""

import argparse
import json
import runpy
import subprocess
from contextlib import contextmanager
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent
LAB = runpy.run_path(str(HERE / 'verify_lab.py'))
read, digest = LAB['read'], LAB['digest']
PROVIDER = 'molsysviewer/local_data/qualification/pre-1.0/2026-12-26-bindingmt-413'
PROVIDER_SUM = '7d4a6b43ca36b566af8bec5f25bfd29938d1f7bdeaa7edf4a3c4cc58f6d04c66'
VIEWER = '8e7f336a7bb4768bcbdaa6d757ba9ba91a8ee020'
REVIEW = 'viewer-integrated-8e7f336a-20261226'
REVIEW_SUM = '16e367b76d37340f3083e801e8767c76e1cbb0f9689baa025cb74ed964b6efbf'
FIX = 'source-candidate-b12b1c07-20261226'
FIX_SUM = 'bb100195179ef298338a9315fe28755d2e9d6ef84c77f761d0bac6377313950a'
COMMIT = 'b12b1c0721522bb9745be00e590eb2860dc2cd47'
REGRESSION = (
    'tests.test_h5bdm',
    'test_view_saved_docking_requests_one_explorer_from_studio',
)
ERROR = '[anywidget] Failed to initialize model.'


@contextmanager
def reopen(root, provider, folder, checksum):
    """Check the immutable inventory before resolving content shared with earlier runs."""
    count = LAB['verify_inventory'](folder, checksum)
    run = read(folder / 'run.json')
    for name, expected in run['parents'].items():
        assert digest(root / name / 'SHA256SUMS') == expected
    bases = {'bindingmt': root, 'molsysviewer': provider}
    with TemporaryDirectory() as temp:
        review = Path(temp)
        paths = {p.relative_to(folder): p for p in folder.rglob('*') if p.is_file()}
        for name, item in run['reused'].items():
            source = bases[item['owner']] / item['file']
            assert digest(source) == item['sha256'], name
            assert Path(name) not in paths
            paths[Path(name)] = source
        for name, path in paths.items():
            target = review / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.symlink_to(path)
        print(f'{folder.name} · {count} retained, {len(run["reused"])} reused')
        yield review


def cases(path, count, skipped=0):
    suite = ElementTree.parse(path).find('testsuite')
    assert all(int(suite.get(key)) == 0 for key in ('errors', 'failures'))
    assert int(suite.get('skipped')) == skipped
    tests = {
        (row.get('classname'), row.get('name')) for row in suite.findall('testcase')
    }
    assert len(tests) == int(suite.get('tests')) == count
    return tests


def check_transition(receipt, events, *, corrected):
    """Check the messages in each cell even when only one table is visible."""
    LAB['check_first_display'](receipt, 1)
    assert receipt['phase'] == ('complete' if corrected else 'close')
    assert receipt['errors'] == (
        [] if corrected else [dict(phase='saved', message=ERROR)]
    )
    counts = {'saved': 1, 'one': 1} if corrected else {'saved': 2, 'three': 2, 'one': 1}
    assert receipt['transitions'] == [
        dict(name=name, tables=1, active='pose_1', frame=0) for name in counts
    ]
    expected = {'3ptb-reordered': 1}
    for name, count in counts.items():
        expected[f'studio-{name}'] = 0
        expected[name] = count
    expected['close'] = 0
    traces = {}
    errors = []
    for event in events:
        kind = event['event']
        if kind == 'cell':
            step = event['step']
            assert step not in traces
            traces[step] = []
        elif kind == 'initialization_error':
            errors.append(step)
        elif kind in ('panel_navigate', 'mount_addon_panel'):
            assert (event['addon'], event['panel']) == ('bindingmt', 'explorer')
            traces[step].append((event['direction'], kind))
    assert list(traces) == list(expected)
    assert errors == ([] if corrected else ['saved'])
    for step, count in expected.items():
        assert (
            traces[step]
            == [('send', 'panel_navigate')] * count
            + [('recv', 'mount_addon_panel')] * count
        ), step


def check_first_attempt(folder):
    earlier = folder / 'initial'
    failed = read(earlier / 'receipt.json')
    LAB['check_first_display'](failed, 1)
    assert failed['phase'] == 'close' and 'editing' not in failed
    assert [step['name'] for step in failed['failures']] == ['interactions']
    assert failed['errors'] == [dict(phase='retained', message=ERROR)]
    for key, projection in [
        ('all-families', 'perspective'),
        ('hydrophobic-filtered', 'orthographic'),
    ]:
        assert read(earlier / f'camera-{key}.json')['mode'] == projection
        assert digest(earlier / f'{key}.png') == digest(
            folder / 'records' / f'{key}.png'
        )
    red = ElementTree.parse(folder / 'evidence/red.xml').find('testsuite')
    assert red.get('tests') == red.get('failures') == '1'
    assert red.find('testcase').get('name') == REGRESSION[1]
    assert 'set_workspace' in red.find('.//failure').get('message')
    assert REGRESSION in cases(folder / 'evidence/green.xml', 253)


def check_source(folder, source, binding):
    from pytest_receptor import read_artifact

    evidence = folder / 'evidence'
    pins = read(evidence / 'pins.json')
    assert pins['bindingmt']['head'] == binding['head'] == COMMIT
    assert pins['bindingmt']['version'] == binding['version']
    assert pins['molsysviewer']['head'] == VIEWER
    assert digest(folder / 'wheels' / binding['wheel']) == binding['sha256']
    preflight = read(evidence / 'preflight.json')
    assert preflight == read(evidence / 'before.json') == read(evidence / 'after.json')
    assert (
        not preflight['blockers']
        and not read(evidence / 'solvent-profile.json')['blockers']
    )
    artifact = read_artifact(evidence / 'pytest-events.jsonl')
    assert artifact.complete and artifact.integrity_valid
    summary = read(evidence / 'results.json')
    assert summary['source'] == pins['bindingmt'] and summary['exitstatus'] == 0
    assert artifact.final.data['counts'] == summary['counts']
    assert artifact.final.data['integrity'] == summary['event_integrity']
    assert not artifact.final.data['artifact_policy']['truncated']
    assert summary['counts']['passed'] == 4467 and summary['counts']['skipped'] == 26
    assert summary['skipped'] == read(source / 'results.json')[-1]['skipped']
    assert cases(evidence / 'junit.xml', 4493, 26) == cases(
        source / 'junit.xml', 4492, 26
    ) | {REGRESSION}


def check_readbacks(folder, source, version):
    evidence = folder / 'evidence'
    original = source / 'received'
    files = ['panel.json', '181l-readback.json', '1iep-audit.json']
    received = evidence / 'received' if version else original
    assert (evidence / 'readbacks.sha256').read_text().splitlines() == [
        f'{digest(received / name)}  {name}' for name in files
    ]
    comparison = read(original / files[1])
    if version:
        assert read(received / files[1]) == dict(comparison, bindingmt=version)
        panel = read(received / files[0])
        prior = read(original / files[0])
        assert panel['verified_files'] == 285 and set(panel['rows']) == {'0', '12'}
        for key, row in panel['rows'].items():
            old = prior['rows'][key]
            path = source.parent / 'redocking-panel-0.4.0-20261201/rows' / key.zfill(3)
            raw = (path / 'redocking.json').read_bytes()
            assert sha256(raw).hexdigest() == old['original']
            # Preserve every byte before the final evaluator block, including producer versions.
            prefix, marker, _ = raw.rpartition(b'\n  "evaluator": ')
            assert marker
            block = json.dumps(row['evaluator'], indent=2).replace('\n', '\n  ')
            updated = prefix + marker + block.encode() + b'\n}\n'
            assert row == dict(
                old,
                evaluation=sha256(updated).hexdigest(),
                evaluator=dict(old['evaluator'], bindingmt_version=version),
            )
        audit = read(received / files[2])
        previous = read(original / files[2])
        assert (
            audit['reader'] != previous['reader']
            and audit['reader'] != audit['producer']
        )
        assert audit == dict(
            previous,
            reader=dict(previous['reader'], code_sha256=audit['reader']['code_sha256']),
        )
    return comparison


def compare_hosts(folder, provider, views, comparison):
    evidence = folder / 'evidence'
    records = folder / 'records'
    host = read(evidence / 'host-verified.json')
    assert host['host_commit'] == 'c75be3c192bcb3e2682813fc16fe95f311549909'
    assert host['qt_webengine'] == '6.11.2'
    for name in ('bindingmt', 'molsysviewer', 'molsysmt'):
        assert host['origins'][name]['display_version'] == views[name]
    hashes = {Path(path).name: value for path, value in host['sha256'].items()}
    kernel = read(records / 'kernel.json')
    assert hashes['viewer.js'] == kernel['provider']['sha256']
    assert hashes['_rust.abi3.so'] == read(folder / 'run.json')['native_sha256']
    # The provider used a source archive. Keep its unknown display version explicit.
    other = read(provider / 'kernel.json')
    assert other['molsysmt'] == '0+unknown'
    other['molsysmt'] = views['molsysmt']
    other['bindingmt'] = views['bindingmt']
    other['wheels']['bindingmt'] = kernel['wheels']['bindingmt']
    assert kernel == other == read(folder / 'switch/kernel.json')
    assert views['molsysmt'] == '0.24.0+369.g942c8483c'
    assert (
        read(provider / 'provenance.json')['molsysmt_archive']
        == read(folder / 'run.json')['molsysmt']
    )
    assert not (records / 'activation.json').exists()
    for location in [records, provider]:
        receipt = read(location / 'receipt.json')
        assert (
            receipt['phase'] == 'complete'
            and not receipt['errors']
            and not receipt['failures']
        )
        LAB['check_first_display'](receipt, 1)
        LAB['check_editor'](receipt)
    assert read(records / 'wrong-association.json')['error'] == 'ArgumentError'
    qt = {row['case']: row for row in read(evidence / 'desktop.json')}
    LAB['check_notebook'](folder, views, qt, comparison)
    subprocess.run(
        ['node', HERE / 'compare.mjs', folder, evidence / 'views.json'], check=True
    )


def verify(root, provider, folder, *, corrected=False):
    LAB['verify_inventory'](provider, PROVIDER_SUM)
    prior = root / LAB['PAIR']
    LAB['verify_inventory'](prior, LAB['PAIR_SUM'])
    source = root / LAB['SOURCE']
    source_sum = read(prior / 'run.json')['parents'][source.name]
    hashes = LAB['inventory'](source, source_sum)
    for name in (
        'junit.xml',
        'results.json',
        'received/181l-readback.json',
        'received/panel.json',
        'received/1iep-audit.json',
    ):
        assert digest(source / name) == hashes[name], name
    binding = read(prior / 'evidence/wheel.json')['bindingmt']
    assert digest(source / 'wheels' / binding['wheel']) == binding['sha256']
    assert read(provider / 'kernel.json')['wheels']['bindingmt'] == binding
    inputs = read(prior / 'records/kernel.json')['inputs']
    tests = LAB['passed_tests'](prior / 'evidence/negative.xml')
    views = read(prior / 'evidence/views.json')
    expected = cases(prior / 'evidence/check.xml', 206)
    with reopen(root, provider, folder, FIX_SUM if corrected else REVIEW_SUM) as review:
        evidence = review / 'evidence'
        if corrected:
            binding = read(evidence / 'wheel.json')['bindingmt']
            check_source(review, source, binding)
            views['bindingmt'] = binding['version']
            expected.add(REGRESSION)
        else:
            check_first_attempt(review)
        updated = LAB['check_installed'](review, VIEWER, binding, inputs, tests, views)
        assert cases(evidence / 'check.xml', len(expected)) == expected
        comparison = check_readbacks(
            review, source, binding['version'] if corrected else None
        )
        check_transition(
            read(review / 'switch/receipt.json'),
            read(review / 'switch/events.json'),
            corrected=corrected,
        )
        compare_hosts(review, provider, updated, comparison)
        print(
            f'Checked {len(expected)} focused tests, 18 H5BDM cases, Studio and six selections'
        )


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Verification requires assertions.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('local_data', type=Path)
    args = parser.parse_args()
    root = args.local_data.resolve()
    provider = root.parents[1] / PROVIDER
    verify(root, provider, root / REVIEW)
    verify(root, provider, root / FIX, corrected=True)
