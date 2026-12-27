"""Refuse mixed and stale inputs even if the provider can still import."""

import json
import sys
from hashlib import sha256
from importlib.metadata import Distribution
from types import SimpleNamespace

import pytest

from devtools import check_candidate_providers as checks


@pytest.fixture
def staged(tmp_path, monkeypatch):
    modules = {}
    distributions = {}
    pins = {}
    for name in checks.PROVIDERS:
        root = tmp_path / name
        package = root / name
        package.mkdir(parents=True)
        init = package / '__init__.py'
        init.touch()
        path = init if name == 'recorda' else package / '_version.py'
        path.write_text('__version__ = "1.0"\n')
        info = root / f'{name}-1.0.dist-info'
        info.mkdir()
        metadata = info / 'METADATA'
        metadata.write_text(f'Name: {name}\nVersion: 1.0\n')
        modules[name] = SimpleNamespace(__version__='1.0', __file__=str(init))
        distributions[name] = Distribution.at(info)
        pins[name] = {
            'version': '1.0',
            'version_file_sha256': sha256(path.read_bytes()).hexdigest(),
            'metadata_sha256': sha256(metadata.read_bytes()).hexdigest(),
        }
    monkeypatch.setattr(checks, 'import_module', modules.__getitem__)
    monkeypatch.setattr(checks.metadata, 'distribution', distributions.__getitem__)
    document = tmp_path / 'pins.json'
    document.write_text(json.dumps(pins))
    monkeypatch.setattr(sys, 'argv', ['check_candidate_providers.py', str(document)])
    return pins, modules


def test_staged_providers_and_static_recorda(staged, capsys):
    assert checks.main() == 0
    results = json.loads(capsys.readouterr().out)
    assert set(results) == set(checks.PROVIDERS)
    assert all(not r['errors'] for r in results.values())


def test_stale_pair_and_same_version_in_another_root(staged, tmp_path):
    pins, modules = staged
    pins['argdigest']['version'] = '1.1'
    elsewhere = tmp_path / 'base/recorda'
    elsewhere.mkdir(parents=True)
    other = elsewhere / '__init__.py'
    other.write_text('__version__ = "1.0"\n')
    modules['recorda'].__file__ = str(other)
    results = checks.check_providers(pins)
    assert results['argdigest']['errors'] == ['module_version', 'distribution_version']
    assert results['recorda']['errors'] == ['different_distribution_root']


def test_independent_failures_remain_visible(staged, tmp_path, capsys):
    _, modules = staged
    del modules['ackredit']
    modules['topomt'].__version__ = '1.0+stale'
    (tmp_path / 'smonitor/smonitor/_version.py').write_text('__version__="1.0"')
    (tmp_path / 'depdigest/depdigest-1.0.dist-info/METADATA').write_text(
        'Name: depdigest\nVersion: 1.0\nRequires-Dist: another\n'
    )
    assert checks.main() == 1
    results = json.loads(capsys.readouterr().out)
    assert results['ackredit']['errors']
    assert results['topomt']['errors'] == ['module_version']
    assert results['smonitor']['errors'] == ['version_file_sha256']
    assert results['depdigest']['errors'] == ['metadata_sha256']


def test_incomplete_manifest_refused_before_import(staged):
    pins, _ = staged
    del pins['topomt']
    with pytest.raises(ValueError, match='eight'):
        checks.check_providers(pins)
