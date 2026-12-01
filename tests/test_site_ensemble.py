"""Portable site occurrence IDs survive independent carrier numbering."""

import json
from pathlib import Path

import molsysmt as msm
import numpy as np
import pytest

import bindingmt as bmt
from bindingmt._private.site_carrier import file_sha256

puw = msm.pyunitwizard
CARRIER = Path(__file__).parent / 'data/interface_native_handoff/cb6af716/source.h5msm'
INDICES = [2, 0, 1]


@pytest.fixture
def declarations(tmp_path):
    source = msm.h5msm.read(CARRIER)
    sample = msm.structure.translate(
        source, translation=puw.quantity([0.2, 0, 0], 'nm')
    )
    sample.chemical_states.append_state()
    sample_state = msm.get(sample, n_chemical_states=True) - 1
    msm.set(sample, structure_indices=0, structure_chemical_state_index=sample_state)
    path = tmp_path / 'sample.h5msm'
    msm.h5msm.write(sample, path, format_version='1.0')
    site = bmt.BindingSite.from_atoms(
        source={'owner': 'test', 'id': 'mapped ensemble control'},
        atom_indices=INDICES,
    )
    occurrences = [
        {
            'occurrence_id': identity,
            'receptor_h5msm': carrier,
            'receptor_sha256': file_sha256(carrier),
            'region': site.resolve_region(
                system, structure_index=0, chemical_state='structure'
            ),
        }
        for identity, carrier, system in (
            ('sample', path, sample),
            ('reference', CARRIER, source),
        )
    ]
    points = puw.get_value(msm.get(source, coordinates=True), to_unit='nm')[0, INDICES]
    transform = {
        'rotation': np.eye(3).tolist(),
        'translation': {'value': [0, 0, 0], 'unit': 'nm'},
        'relative_landmarks': {'value': points.tolist(), 'unit': 'nm'},
        'tolerance': {'value': 1e-12, 'unit': 'nm'},
    }
    return {
        'site': site,
        'occurrences': occurrences,
        'reference_occurrence_id': 'reference',
        'site_to_receptor': transform,
        'experimental': True,
    }


def test_relocation_keeps_occurrence_ids_and_ordered_local_axes(declarations, tmp_path):
    package = tmp_path / 'exported'
    manifest = bmt.export_site_ensemble(package, **declarations)
    digest = file_sha256(manifest)
    relocated = package.rename(tmp_path / 'relocated') / manifest.name
    saved = bmt.read_site_ensemble(relocated, manifest_sha256=digest, experimental=True)
    assert [member['id'] for member in saved['members']] == ['sample', 'reference']
    assert saved['reference_occurrence_id'] == 'reference'
    for item in declarations['occurrences']:
        occurrence = saved['occurrences'][item['occurrence_id']]
        axes = item['region']['projection']['axes']
        assert occurrence['structure_index'] == axes['target_structure_index'] == 0
        assert occurrence['chemical_state_index'] == axes['chemical_state_index']
        assert occurrence['ordered_site_atom_indices'] == INDICES
        assert occurrence['ordered_observed_source_atom_indices'] == INDICES
        assert occurrence['files']['receptor.h5msm'] == item['receptor_sha256']
    assert (
        saved['occurrences']['sample']['chemical_state_index']
        != saved['occurrences']['reference']['chemical_state_index']
    )


def test_length_boundary_uses_declared_units(declarations, tmp_path):
    transform = declarations['site_to_receptor']
    transform['relative_landmarks'] = {
        'value': (np.asarray(transform['relative_landmarks']['value']) * 10).tolist(),
        'unit': 'angstrom',
    }
    with puw.context(
        default_form='pint', default_parser='pint', standard_units=['angstrom', 'ps']
    ):
        before = puw.configure.report()
        manifest = bmt.export_site_ensemble(tmp_path / 'angstrom', **declarations)
        saved = bmt.read_site_ensemble(manifest, experimental=True)
        assert saved['site_to_receptor'] == transform
        assert puw.configure.report() == before


@pytest.mark.parametrize(
    'case', ['duplicate', 'unlisted', 'wrong_reference', 'improper_rotation']
)
def test_identity_or_landmark_failure_prevents_publication(
    declarations, tmp_path, case
):
    destination = tmp_path / 'refused'
    if case == 'duplicate':
        declarations['occurrences'][0]['occurrence_id'] = 'reference'
        expected = 'distinct occurrence IDs'
    elif case == 'unlisted':
        declarations['reference_occurrence_id'] = 'unknown'
        expected = 'exported occurrence ID'
    elif case == 'wrong_reference':
        declarations['reference_occurrence_id'] = 'sample'
        expected = 'does not reproduce the ordered reference landmarks'
    else:
        declarations['site_to_receptor']['rotation'][0][0] = -1
        expected = 'rotation'
    with pytest.raises(bmt.exceptions.ArgumentError, match=expected):
        bmt.export_site_ensemble(destination, **declarations)
    assert not destination.exists()


def test_reader_checks_local_state_after_checksums(declarations, tmp_path):
    manifest = bmt.export_site_ensemble(tmp_path / 'exported', **declarations)
    inventory = json.loads(manifest.read_text())
    sample = inventory['members'][0]
    occurrence = manifest.parent / sample['directory'] / 'occurrence.json'
    updated = json.loads(occurrence.read_text())
    updated['chemical_state_index'] = -1
    occurrence.write_text(json.dumps(updated))
    sample['sha256'] = file_sha256(occurrence)
    manifest.write_text(json.dumps(inventory))
    with pytest.raises(
        bmt.exceptions.ArgumentError, match='local structure and chemical-state'
    ):
        bmt.read_site_ensemble(manifest, experimental=True)


def test_original_destination_and_tampered_native_bytes(declarations, tmp_path):
    package = tmp_path / 'exported'
    manifest = bmt.export_site_ensemble(package, **declarations)
    original = manifest.read_bytes()
    with pytest.raises(FileExistsError):
        bmt.export_site_ensemble(package, **declarations)
    assert manifest.read_bytes() == original
    with (package / 'receptor-000' / 'receptor.h5msm').open('ab') as stream:
        stream.write(b'changed')
    with pytest.raises(bmt.exceptions.ArgumentError, match='SHA-256 mismatch'):
        bmt.read_site_ensemble(manifest, experimental=True)
