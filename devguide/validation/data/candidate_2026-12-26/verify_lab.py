"""Check the installed notebook, Qt and Python observations without starting a host."""

import argparse
import json
from hashlib import file_digest
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile

LAB = 'candidate-jupyter-3611a93c-20261226'
LAB_SUM = 'b2d69de653890a3c98cce22857557d86a0aac5a4c30cdbb6d65f931eec635b95'
SOURCE = 'source-candidate-3611a93c-20261226'
DESKTOP = 'candidate-results-3611a93c-20261226'
VIEWER = 'viewer-panels-7f5339cf-20261226'
VIEWER_SUM = '74b9809396cefe9a4bf915235f5279c2e1381fc79c672b2f551aa076a6a72d78'
VIEWER_HEAD = '7f5339cfd2dbedd4322cf3675940f705fd567748'
PAIR = 'viewer-wheel-3cd17c6d-20261226'
PAIR_SUM = '6867c30b762e0fd3649c9d9af7a61d13a8ce661a7f96aa83c4378453714d090c'
PAIR_HEAD = '3cd17c6d299286583e0dc4de85623a120ef977ba'


def digest(file):
    with file.open('rb') as stream:
        return file_digest(stream, 'sha256').hexdigest()


def inventory(directory, expected):
    sums = directory / 'SHA256SUMS'
    assert digest(sums) == expected, sums
    files = {}
    for line in sums.read_text().splitlines():
        checksum, name = line.split('  ', 1)
        assert name not in files
        files[name] = checksum
    return files


def read(path):
    return json.loads(path.read_bytes())


def check_selection(records, name, python, qt, entries):
    source = read(records / f'{name}-source.json')
    kernel = read(records / f'{name}.json')
    assert kernel['blocked_calls'] == 0
    assert kernel['pose'] == python['pose_id']
    assert kernel['stored'] == kernel['drawn'] == python['counts']
    assert kernel['layers'] == len(python['counts'])
    assert source['mapped'] == qt['mapped'] == python['mapped']
    assert len(source['ranks']) == qt['poses'] == python['original']
    if name in entries:
        assert source['job'] == entries[name]['job_id']
        assert source['mapped'] == entries[name]['mapped_poses']
        assert python['original'] == entries[name]['original_poses']
    tables = ['narrow', 'normal'] if name == '3ptb-reordered' else [name]
    for key in tables:
        table = read(records / f'{key}-table.json')
        for field in ('position', 'frame'):
            assert table[field] == kernel[field] == python[field] == qt[field], (
                name,
                field,
            )
        assert table['pose'] == kernel['pose']
        for family, count in kernel['stored'].items():
            assert f'{family}: evaluated, {count} observations' in table['labels']
        if not kernel['stored']:
            assert all(k not in table['labels'] for k in ('hbonds', 'hydrophobic'))
        assert table['scroll'] == table['panel'] == (363 if key == 'narrow' else 661)
        assert table['rankLines'] == qt['rank'] == 1
        assert [row['lines'] for row in table['rows']] == qt['ids'] == [1] * qt['poses']
        for i, (row, rank, score) in enumerate(
            zip(table['rows'], source['ranks'], source['scores'], strict=True)
        ):
            assert row['id'] == f'pose_{rank}' and row['rank'] == str(rank)
            assert row['active'] == (i + 1 == kernel['position'])
            assert row['mapped'] == (str(i) in source['frame_map'])
            assert f'vina = {score:.2f} (kcal/mol)' in row['score']
        assert source['frame_map'][str(kernel['position'] - 1)] == kernel['frame']


def check_interactions(records, receipt):
    info = {item['name']: item for item in receipt['details']}
    filtered = read(records / 'filter.json')
    assert filtered['position'] == 4 and filtered['frame'] == 0
    assert filtered['stored'] == {'hbonds': 3, 'hydrophobic': 2}
    assert filtered['drawn'] == {'hbonds': 3, 'hydrophobic': 0}
    assert filtered['blocked_calls'] == 0
    for label, visible in [('hidden', False), ('shown', True)]:
        box = read(records / f'box-{label}.json')
        assert (
            box['domain_visible'] is visible
            and box['position'] == 4
            and box['frame'] == 0
        )
        assert box['drawn'] == box['stored'] == filtered['stored']
    for name, method, distance in [
        ('hbonds', 'baker_hubbard', 0.25),
        ('hydrophobic', 'atom_pair_distance', 0.45),
    ]:
        metadata = info[name]['stored'].split('Scientific metadata\n', 1)[1]
        params, _ = json.JSONDecoder().raw_decode(metadata)
        assert params['method'] == method
        assert params['distance_threshold'] == {'value': distance, 'unit': 'nm'}
        assert len(info[name]['observations']) == filtered['stored'][name]
    assert read(records / 'camera-all-families.json') == read(
        records / 'camera-hydrophobic-filtered.json'
    )
    assert read(records / 'coverage.json') == {
        'hbonds': {'evaluated': False, 'occurrences': 0},
        'hydrophobic': {'evaluated': True, 'occurrences': 0},
    }
    for key, position in [('last', 4), ('back', 1)]:
        moved = read(records / f'xylene-{key}.json')
        assert moved['position'] == position and moved['frame'] == position - 1
        assert moved['stored'] == moved['drawn'] == {} and moved['layers'] == 0
    for key in ('wrong-association', 'wrong-carrier'):
        assert read(records / f'{key}.json')['error'] == 'ArgumentError'


def passed_tests(path):
    suite = ElementTree.parse(path).find('testsuite')
    assert int(suite.get('tests')) == 18
    assert all(int(suite.get(k)) == 0 for k in ('errors', 'failures', 'skipped'))
    return [row.get('name') for row in suite.findall('testcase')]


def verify_inventory(lab, expected):
    hashes = inventory(lab, expected)
    assert {
        p.relative_to(lab).as_posix() for p in lab.rglob('*') if p.is_file()
    } == set(hashes) | {'SHA256SUMS'}
    for path, checksum in hashes.items():
        assert digest(lab / path) == checksum, path
    return len(hashes)


def check_editor(receipt):
    assert receipt['automatic'] is True
    tag = 'bindingmt:interactions:1'
    assert receipt['editing'] == {
        'title': f'Edit {tag}',
        'open': True,
        'tag': tag,
        'layer': tag,
        'types': 'hydrogen_bond',
        'structures': '0',
        'apply': True,
    }
    assert receipt['afterReplacement'] == {
        'title': 'New interaction set',
        'open': False,
        'tag': '',
        'layer': '',
        'types': '',
        'structures': 'all',
        'apply': False,
    }


def check_first_display(receipt, mounts):
    assert receipt['automatic'] is True
    assert receipt['initial'] == {
        'panels': 1,
        'rows': ['pose_2', 'pose_3', 'pose_4', 'pose_1', 'pose_5'],
        'position': 4,
        'frame': 0,
        'active': 'pose_1',
        'rank': '1',
    }
    panel = {'addon': 'bindingmt', 'panel': 'explorer'}
    request = {**panel, 'direction': 'send', 'action': 'panel_navigate'}
    reply = {**panel, 'direction': 'recv', 'action': 'mount_addon_panel'}
    assert receipt['trace'] == [request] * mounts + [reply] * mounts


def check_installed(folder, head, binding, inputs, tests, views):
    evidence = folder / 'evidence'
    wheels = read(evidence / 'wheel.json')
    assert wheels['bindingmt'] == binding
    viewer = wheels['molsysviewer']
    provider = read(evidence / 'provider.json')
    assert viewer['head'] == provider['head'] == head
    assert viewer['version'] == provider['version']
    archive = folder / 'wheels' / viewer['wheel']
    assert digest(archive) == viewer['sha256']
    with ZipFile(archive) as wheel, wheel.open('molsysviewer/viewer.js') as bundle:
        assert file_digest(bundle, 'sha256').hexdigest() == provider['sha256']
    kernel = read(folder / 'records/kernel.json')
    assert kernel['wheels'] == wheels and kernel['provider'] == provider
    assert kernel['inputs'] == inputs
    assert passed_tests(evidence / 'negative.xml') == tests
    updated = read(evidence / 'views.json')
    assert updated == {**views, 'molsysviewer': viewer['version']}
    return updated


def check_pair(root, views, comparison, binding, tests):
    folder = root / PAIR
    count = verify_inventory(folder, PAIR_SUM)
    inputs = read(root / LAB / 'records/kernel.json')['inputs']
    initial = folder / 'initial'
    check_installed(initial, VIEWER_HEAD, binding, inputs, tests, views)
    failed = read(initial / 'records/receipt.json')
    assert failed['phase'] != 'complete' and failed['failure']
    assert failed['errors'] == [
        {
            'phase': '3ptb-reordered',
            'message': '[anywidget] Failed to initialize model.',
        }
    ]
    assert read(initial / 'trace/kernel.json') == read(initial / 'records/kernel.json')
    repeat = read(initial / 'trace/receipt.json')
    assert repeat['initial'] == failed['initial'] and not repeat['errors']
    check_first_display(repeat, 2)

    updated = check_installed(folder, PAIR_HEAD, binding, inputs, tests, views)
    host = read(folder / 'evidence/host-verified.json')
    assert host['host_commit'] == 'c75be3c192bcb3e2682813fc16fe95f311549909'
    for name in ('bindingmt', 'molsysviewer', 'molsysmt'):
        assert host['origins'][name]['display_version'] == updated[name]
    bundles = [
        v for k, v in host['sha256'].items() if k.endswith('/molsysviewer/viewer.js')
    ]
    assert bundles == [read(folder / 'evidence/provider.json')['sha256']]
    qt = {row['case']: row for row in read(folder / 'evidence/desktop.json')}
    receipt = read(folder / 'records/receipt.json')
    assert not (folder / 'records/activation.json').exists()
    check_first_display(receipt, 1)
    check_editor(receipt)
    check_notebook(folder, updated, qt, comparison)
    print(
        f'{count} private pair files, one initial mount, 6 Python, Qt and notebook matches'
    )


def verify(root, *, viewer=False, pair=False):
    lab = root / LAB
    count = verify_inventory(lab, LAB_SUM)
    parents = read(lab / 'run.json')['parents']
    manifests = {key: inventory(root / key, value) for key, value in parents.items()}

    def parent(key, file):
        target = root / key / file
        assert digest(target) == manifests[key][file], target
        return read(target)

    replay = read(lab / 'evidence/replay.json')
    assert len(set(replay['installed_passed'])) == 18
    assert replay['installed_passed'] == passed_tests(lab / 'evidence/negative.xml')
    original_xml = root / SOURCE / 'received/negative.xml'
    assert digest(original_xml) == manifests[SOURCE]['received/negative.xml']
    assert replay['installed_passed'] == passed_tests(original_xml)
    assert set(replay['matched']) == {
        'views.json',
        '1iep-audit.json',
        '181l-readback.json',
        'panel.json',
    }
    for name, checksum in replay['matched'].items():
        assert checksum == manifests[SOURCE]['received/' + name]
        assert digest(root / SOURCE / 'received' / name) == checksum
    views = parent(SOURCE, 'received/views.json')
    comparison = parent(SOURCE, 'received/181l-readback.json')
    qt = {row['case']: row for row in parent(DESKTOP, 'evidence/desktop.json')}
    check_notebook(lab, views, qt, comparison)
    print(f'{count} verified files, 6 matching selections, 18 installed H5BDM checks')
    if viewer or pair:
        follow = root / VIEWER
        count = verify_inventory(follow, VIEWER_SUM)
        provider = read(follow / 'evidence/provider.json')
        assert provider['head'] == VIEWER_HEAD
        kernel = read(follow / 'records/kernel.json')
        assert kernel['provider'] == provider
        assert kernel['inputs'] == read(lab / 'records/kernel.json')['inputs']
        assert read(follow / 'evidence/profile.json')['blockers'] == []
        assert (
            passed_tests(follow / 'evidence/negative.xml') == replay['installed_passed']
        )
        updated = read(follow / 'evidence/views.json')
        assert updated == {**views, 'molsysviewer': provider['version']}
        assert not (follow / 'records/activation.json').exists()
        check_editor(read(follow / 'records/receipt.json'))
        check_notebook(follow, updated, qt, comparison)
        print(
            f'{count} viewer files, automatic first display and a clean replacement form'
        )
    if pair:
        binding = parent(SOURCE, 'wheel.json')['bindingmt']
        archive = root / SOURCE / 'wheels' / binding['wheel']
        assert digest(archive) == binding['sha256']
        binding = {
            **binding,
            'head': '3611a93c32a621d0b0f1f2c7cb34d516d4687be7',
            'version': views['bindingmt'],
        }
        check_pair(root, views, comparison, binding, replay['installed_passed'])
    print(
        'Keyboard, saved interactions, display filter, pose changes and refusal controls agree.'
    )


def check_notebook(lab, views, qt, comparison):
    records = lab / 'records'
    notebook = read(records / 'kernel.json')
    for package in ('bindingmt', 'molsysviewer', 'molsysmt'):
        assert notebook[package] == views[package]
    assert notebook['inputs']['181l-comparison.h5bdm'] == comparison['study_sha256']
    assert len(qt) == len(views['checks']) == 6
    for name, observation in views['checks'].items():
        check_selection(
            records, name, observation, qt[name], comparison['verified_named_entries']
        )
    receipt = read(records / 'receipt.json')
    assert receipt['phase'] == 'complete' and receipt['pids'] == 'max 0'
    assert not receipt['errors'] and not receipt['failures']
    assert 'llvmpipe' in receipt['renderer']
    assert receipt['threadChecks']
    for stamp in receipt['threadChecks']:
        assert not stamp['other'] and 0 < stamp['count'] <= 128
        assert stamp['visible'].count('llvmpipe-0') == 1
    if not receipt['automatic']:
        assert read(records / 'activation.json')['enabled']
    assert receipt['keyboard']['back'] and receipt['keyboard']['modal']['focused']
    assert receipt['zero'][1:] == receipt['empty'][1:] == [0, True]
    assert receipt['zero'][0] != receipt['empty'][0]
    check_interactions(records, receipt)
    assert read(lab / 'evidence/pixels.json')['count'] > 0


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Verification requires assertions.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('local_data', type=Path)
    parser.add_argument(
        '--viewer', action='store_true', help='Also verify the source viewer retest.'
    )
    parser.add_argument(
        '--pair',
        action='store_true',
        help='Include the source retest and both private viewer wheels.',
    )
    args = parser.parse_args()
    verify(args.local_data, viewer=args.viewer, pair=args.pair)
