"""Verify the private installation comparison from retained files only."""

import argparse
import runpy
import shutil
from pathlib import Path
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
TAG = runpy.run_path(str(HERE.parent / 'source_0_5_0_2026-12-27/verify.py'))
read, digest = TAG['read'], TAG['digest']
NAME = 'installation-0.5.0-20261227'
SUMS = 'f9e49ae6055c65140660c83a1df2a5e68fc3d4921e564f633553bd1c0e5d3e13'


def check_metadata(folder):
    e = folder / 'evidence'
    old = read(e / 'baseline/source-distributions.json')
    fresh = read(e / 'source-distributions.json')
    for base, source in [(e / 'baseline', old), (e, fresh)]:
        assert read(base / 'wheel-distributions.json') == dict(source, phase='wheel')
        assert source['python'] == '3.14.10' and source['machine'] == 'x86_64'
    before, after = old['versions'], fresh['versions']
    assert len(before) == 257 and len(after) == 174 and after.keys() < before.keys()
    audit = read(e / 'alignment.json')
    assert len(audit['ci']) == 4 and len(audit['bootstrap']) == 28
    assert len(audit['direct']) == 11 and sum(map(len, audit['direct'].values())) == 64
    for mode, versions in [('original', before), ('isolated', after)]:
        for name, deps in audit[mode]['dependencies'].items():
            assert audit[mode]['providers'][name] == versions[name]['version']
            for dep, version in deps.items():
                assert version == (
                    '3.14.10' if dep == 'python' else versions[dep]['version']
                )
    lock = read(e / 'conda-lock.json')
    assert len(lock['roots']) == 29 and len(lock['packages']) == 280
    assert set(lock['roots']) <= lock['packages'].keys()
    assert 'openff-toolkit-base' not in lock['packages']
    assert (e / 'review.log').read_text().count('No broken requirements found.') == 2
    assert (e / 'control.log').read_text().count('openff-toolkit 0.19.1 requires') == 9
    print('257 to 174 distributions. Both isolated inventories agree.')


def check_providers(folder):
    e = folder / 'evidence'
    pins = read(e / 'pins.json')
    manifest = HERE / 'providers.json'
    inputs = read(folder / 'run.json')['inputs']
    assert digest(manifest) == inputs[manifest.relative_to(HERE.parents[3]).as_posix()]
    expected = read(manifest)
    results = read(e / 'env-provider.json')
    rejected = read(e / 'original-provider.json')
    assert results == read(e / 'wheel-env-provider.json')
    assert results.keys() == expected.keys() == rejected.keys() and len(results) == 8
    changes = set(expected) - {'recorda'}
    assert changes == set(read(e / 'alignment.json')['metadata_changes'])
    for name, pin in expected.items():
        prepared = read(folder / 'metadata' / name / 'result.json')
        assert prepared['tree'] == pins[name]['tree']
        assert pin['head'] == pins[name]['head']
        for k in ('head', 'tag', 'tag_commit', 'version', 'metadata_sha256'):
            assert prepared[k] == pin[k]
        assert results[name] == dict(
            module=pin['version'],
            distribution=pin['version'],
            version_file_sha256=pin['version_file_sha256'],
            metadata_sha256=pin['metadata_sha256'],
            errors=[],
        )
        errors = rejected[name]['errors']
        assert 'different_distribution_root' in errors
        if name == 'recorda':
            assert errors == ['different_distribution_root']
        else:
            assert prepared['generated_sha256'] == pin['version_file_sha256']
            assert 'module_version' in errors and 'distribution_version' in errors
    print('Eight staged providers matched. The original mixed roots were rejected.')


def copy_recipe(folder, target):
    """Copy verified inputs into a new scratch directory without running them."""
    target.mkdir(mode=0o700)
    for name in ('evidence', 'preflight/evidence', 'tmp', 'cache'):
        (target / name).mkdir(parents=True)
    for script in folder.iterdir():
        if script.suffix in {'.py', '.sh'} or script.name == 'commit':
            shutil.copyfile(script, target / script.name)
    e = folder / 'evidence'
    shutil.copyfile(e / 'pins.json', target / 'preflight/evidence/pins.json')
    shutil.copyfile(e / 'pair.sha256', target / 'evidence/pair.sha256')
    shutil.copyfile(e / 'conda-lock.json', target / 'conda-lock.json')
    shutil.copyfile(
        folder / 'original' / TAG['NAME'] / 'junit.xml', target / 'evidence/junit.xml'
    )


def verify(root, target=None):
    integrated = TAG['INTEGRATED']
    with integrated['reopen'](root, None, root / NAME, SUMS) as folder:
        e = folder / 'evidence'
        original = folder / 'original' / TAG['NAME']
        assert read(folder / 'run.json')['bindingmt'] == TAG['COMMIT']
        check_metadata(folder)
        check_providers(folder)
        for fresh, previous in [
            ('fresh', 'preflight'),
            ('fresh-solvent', 'solvent-profile'),
        ]:
            assert read(e / f'{fresh}.json') == read(e / f'{previous}.json')
            assert not read(e / f'{fresh}.json')['blockers']
        wheel = read(e / 'wheel.json')['bindingmt']
        path = root / TAG['NAME'] / 'wheels' / wheel['wheel']
        assert digest(path) == wheel['sha256']
        inventory = read(e / 'alignment.json')['inventory']
        with ZipFile(path) as archive:
            files = {n for n in archive.namelist() if '.dist-info/' not in n}
        assert len(files) == inventory['actual'] == 117
        assert set(inventory['added']) <= files
        assert len(inventory['added']) == len(files) - inventory['previous'] == 20
        prior = folder / 'original/source-candidate-b12b1c07-20261226'
        TAG['CHECKS']['check_tests'](prior, e, TAG['SDK'])
        cases, final = TAG['checked_cases'](
            e / 'installed-search.xml', e / 'installed-search.jsonl'
        )
        assert cases == integrated['cases'](original / 'installed-search.xml', 136)
        assert final['counts'] == read(e / 'installed-search.json')['counts']
        assert (
            '310 original comparisons, 420 alignments'
            in (e / 'sourcecheck.log').read_text()
        )
        print('117 runtime files. Passed 26 source and 180 installed cases.')
        if target is not None:
            copy_recipe(folder, target)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('local_data', type=Path)
    parser.add_argument('--copy-recipe', type=Path, metavar='NEW_DIRECTORY')
    args = parser.parse_args()
    verify(args.local_data.resolve(), args.copy_recipe)
