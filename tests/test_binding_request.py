"""Sequence-first request packages preserve only their declared inputs."""

import json
from copy import deepcopy
from hashlib import file_digest
from pathlib import Path

import molsysmt as msm
import pytest
import pyunitwizard as puw

import bindingmt as bmt

RECEPTOR = Path(__file__).parent / 'data/interface_native_handoff/cb6af716/source.h5msm'
CHEMISTRY = {
    'n_terminal': 'acetyl',
    'c_terminal': 'primary_amide',
    'nominal_ph': 8.0,
    'stereochemistry': 'canonical_l',
    'formal_charge': {
        'unit': 'e',
        'side_chain_overrides': [
            {'position': 1, 'value': -1},
            {'position': 3, 'value': 1},
        ],
        'expected_total': 0,
    },
}


def sha256(path):
    with path.open('rb') as stream:
        return file_digest(stream, 'sha256').hexdigest()


def export(destination, **options):
    return bmt.export_binding_request(
        destination,
        **(
            {
                'receptor_h5msm': RECEPTOR,
                'receptor_structure_index': 0,
                'peptide_sequence': 'ENK',
                'peptide_chemistry': CHEMISTRY,
            }
            | options
        ),
    )


@pytest.fixture(params=[['nm', 'ps'], ['pm', 'fs']], ids=['nm-ps', 'pm-fs'])
def policy(request):
    with puw.context(
        default_form='pint', default_parser='pint', standard_units=request.param
    ):
        before = puw.configure.report()
        yield
        after = puw.configure.report()
        for key in ('default_form', 'default_parser', 'standard_units', 'provenance'):
            assert before[key] == after[key]


@pytest.fixture
def site_input():
    source = msm.h5msm.read(str(RECEPTOR))
    site = bmt.BindingSite.from_atoms(
        source={'owner': 'test', 'id': 'receptor'},
        atom_indices=[2, 0],
        structure_indices=[0],
        chemical_state_indices=[0],
    )
    return {'target_sha256': sha256(RECEPTOR), 'record': site.resolve_region(source)}


def test_supplied_site_survives_relocation(policy, tmp_path, site_input):
    manifest = export(tmp_path / 'K', site_region=site_input)
    relocated = manifest.parent.rename(tmp_path / 'moved') / manifest.name
    request = bmt.BindingRequest.read(relocated)
    assert request.receptor == {
        'path': 'receptor.h5msm',
        'sha256': sha256(RECEPTOR),
        'structure_index': 0,
        'chemical_state_index': 0,
    }
    assert request.peptide_sequence == 'ENK'
    assert request.peptide_chemistry == CHEMISTRY
    assert request.site_region == site_input['record']
    assert request.site_region['projection']['exported_target_atom_indices'] == [2, 0]
    assert request.validate_carrier() == relocated.parent / 'receptor.h5msm'
    request.peptide_chemistry['formal_charge']['side_chain_overrides'].clear()
    assert request.peptide_chemistry == CHEMISTRY


def test_absent_site_read_is_independent_of_native_and_site_files(
    policy, tmp_path, monkeypatch
):
    manifest = export(tmp_path / 'N', site_region=None)
    moved = manifest.parent.rename(tmp_path / 'independent') / manifest.name
    assert {path.name for path in moved.parent.iterdir()} == {
        'request.json',
        'receptor.h5msm',
    }

    def forbidden(*args, **kwargs):
        pytest.fail('The detached no-site read attempted native or site work')

    with monkeypatch.context() as patches:
        patches.setattr(msm.h5msm, 'read', forbidden)
        patches.setattr(bmt.BindingSite, 'region_from_dict', forbidden)
        request = bmt.BindingRequest.read(moved)
        assert request.site_region is None
        assert request.to_dict()['site'] is None
        assert request.peptide_chemistry == CHEMISTRY
    assert request.validate_carrier() == moved.parent / 'receptor.h5msm'


@pytest.mark.parametrize('rebind', [False, True], ids=['digest', 'axes'])
def test_crossed_receptor_with_supplied_site_refuses(tmp_path, site_input, rebind):
    system = msm.h5msm.read(str(RECEPTOR))
    different = tmp_path / 'different.h5msm'
    subset = msm.extract(system, selection=[0, 1], structure_indices=[0])
    msm.h5msm.write(subset, str(different))
    if rebind:
        site_input = site_input | {'target_sha256': sha256(different)}
    destination = tmp_path / 'request'
    with pytest.raises(
        bmt.exceptions.ArgumentError, match='target axes' if rebind else 'target digest'
    ):
        export(destination, receptor_h5msm=different, site_region=site_input)
    assert not destination.exists()


def test_carrier_replaced_after_export_refuses_before_native_read(
    tmp_path, monkeypatch
):
    manifest = export(tmp_path / 'N')
    request = bmt.BindingRequest.read(manifest)
    carrier = manifest.parent / 'receptor.h5msm'
    with carrier.open('ab') as stream:
        stream.write(b'extra')

    def forbidden(*args, **kwargs):
        pytest.fail('The mismatched bytes reached MolSysMT')

    monkeypatch.setattr(msm.h5msm, 'read', forbidden)
    with pytest.raises(bmt.exceptions.ArgumentError, match='SHA-256 differs'):
        request.validate_carrier()


@pytest.mark.parametrize(
    'change', ['zero-position', 'duplicate-position', 'wrong-total', 'nme', 'extra']
)
def test_invalid_chemistry_refuses_without_creating_destination(tmp_path, change):
    chemistry = deepcopy(CHEMISTRY)
    overrides = chemistry['formal_charge']['side_chain_overrides']
    if change == 'zero-position':
        overrides[0]['position'] = 0
    elif change == 'duplicate-position':
        overrides[1]['position'] = 1
    elif change == 'wrong-total':
        chemistry['formal_charge']['expected_total'] = -1
    elif change == 'nme':
        chemistry['c_terminal'] = 'NME'
    else:
        chemistry['reference'] = 'unrelated-file'
    destination = tmp_path / 'invalid'
    with pytest.raises(bmt.exceptions.ArgumentError):
        export(destination, peptide_chemistry=chemistry)
    assert not destination.exists()


def test_reader_refuses_store_with_external_receptor_path(tmp_path):
    manifest = export(tmp_path / 'request')
    data = json.loads(manifest.read_text())
    data['receptor']['path'] = '../receptor.h5msm'
    manifest.write_text(json.dumps(data))
    with pytest.raises(bmt.exceptions.ArgumentError, match='relative receptor.h5msm'):
        bmt.BindingRequest.read(manifest)


def test_publication_failure_cleans_owned_destination_and_allows_retry(
    tmp_path, monkeypatch
):
    destination = tmp_path / 'request'
    rename = Path.rename

    def fail_manifest(path, target):
        if path.name == 'request.json':
            raise OSError('test manifest publication failure')
        return rename(path, target)

    with monkeypatch.context() as patches:
        patches.setattr(Path, 'rename', fail_manifest)
        with pytest.raises(OSError, match='test manifest publication failure'):
            export(destination)
    assert not destination.exists()
    manifest = export(destination)
    before = manifest.read_bytes()
    with pytest.raises(FileExistsError):
        export(destination)
    assert manifest.read_bytes() == before
