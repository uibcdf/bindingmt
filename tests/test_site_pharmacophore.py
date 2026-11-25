"""Receive the owner-supplied synthetic water association through public APIs."""

import builtins
import hashlib
import json
import os
from pathlib import Path

import pytest

import bindingmt as bmt
from bindingmt._private.interface_records import _digest
from bindingmt._private.site_records import PHARMACOPHORE_ASSOCIATION

PROVIDER = Path(__file__).resolve().parents[2] / 'pharmacophoremt'
CASE = PROVIDER / 'devguide/evidence/binding_site_regional_case_20261124'
POLICY = 'expand_to_complete_participants'


@pytest.fixture
def owner_case():
    phmt = pytest.importorskip('pharmacophoremt')
    pytest.importorskip('pharmacophoremt_features')
    path = Path(os.environ.get('BINDINGMT_PHARMACOPHOREMT_CASE_H', CASE))
    if not (path / 'observation.json').is_file():
        pytest.skip('The exact PharmacophoreMT #86 packet was not provided.')
    observation_bytes = (path / 'observation.json').read_bytes()
    assert hashlib.sha256(observation_bytes).hexdigest() == (
        'ceca608b28656b7a42e99173fcbc9bf421d767fb845cd52254a2a13f8edb7fb8'
    )
    observation = json.loads(observation_bytes)
    for name, expected in observation['artifacts'].items():
        data = (path / name).read_bytes()
        assert len(data) == expected['bytes']
        assert hashlib.sha256(data).hexdigest() == expected['sha256']
    return phmt, {
        'site_file': path / 'site-S0.json',
        'region_file': path / 'region-source.json',
        'inventory_file': path / 'inventory.json',
        'hypothesis_file': path / 'hypothesis-H.json',
        'recognition_policy': POLICY,
        'attribution': observation['attribution'],
        'reason': 'Retain the owner-checked synthetic regional projection',
    }


def test_owner_case_association_replays_offline(owner_case, tmp_path, monkeypatch):
    phmt, inputs = owner_case

    def forbidden(*args, **kwargs):
        raise AssertionError('The saved association requested recognition')

    monkeypatch.setattr(phmt.modeler, 'capture_features', forbidden)
    monkeypatch.setattr(phmt.modeler.features, 'get_features', forbidden)
    original = bmt.BindingSite.read(inputs['site_file'], experimental=True)
    associated = original.with_pharmacophore(**inputs)
    assert original.pharmacophore_association is None
    assert (
        associated.to_dict()['derivation']['parents'][0]['record_id']
        == original.record_id
    )
    assert associated.definition == original.definition
    association = associated.pharmacophore_association
    assert association['region']['definition_ref'] == original.definition_ref
    assert association['region']['projection']['exported_target_atom_indices'] == [1]
    assert association['recognition']['evaluation']['selected_atom_indices'] == [
        0,
        1,
        2,
    ]
    assert association['recognition']['retained'] == [
        {
            'feature_index': 0,
            'target_atom_indices': [1, 0],
            'source_atom_indices': [1, 0],
        },
    ]
    assert association['attribution'] == inputs['attribution']
    assert associated.inspect()['binding_support'] == 'unknown'
    assert associated.inspect()['evidence_count'] == 1
    (recovered,) = associated.load_pharmacophore(
        inputs['hypothesis_file']
    ).interaction_sites
    assert recovered.essential and recovered.weight == 1
    path = tmp_path / 'site.json'
    associated.save(path)

    ordinary_import = builtins.__import__

    def offline_import(name, *args, **kwargs):
        if name.split('.')[0] in {'pharmacophoremt', 'pharmacophoremt_features'}:
            raise AssertionError('Historical BindingSite reading imported its owner')
        return ordinary_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, '__import__', offline_import)
    restored = bmt.BindingSite.read(path, experimental=True)
    assert restored.pharmacophore_association == association
    assert restored.load_pharmacophore(tmp_path / 'missing.json') is None
    assert (
        restored.inspect()['pharmacophore_association']['current_assessment']
        == 'not_performed'
    )
    revision = restored.with_definition(
        claim='An unrelated interpretation',
        criterion={'kind': 'authored'},
        reason='Record a new interpretation',
    )
    assert revision.pharmacophore_association == association
    assert revision.definition_ref != original.definition_ref


def test_changed_hypothesis_and_mapped_mismatch_are_refused(owner_case, tmp_path):
    _, inputs = owner_case
    original = bmt.BindingSite.read(inputs['site_file'], experimental=True)
    associated = original.with_pharmacophore(**inputs)
    changed = tmp_path / 'hypothesis.json'
    changed.write_bytes(inputs['hypothesis_file'].read_bytes() + b'\n')
    with pytest.raises(
        bmt.exceptions.ArgumentError, match='exact saved hypothesis bytes'
    ):
        associated.load_pharmacophore(changed)

    mapped = inputs['region_file'].with_name('region-mapped.json')
    with pytest.raises(
        bmt.exceptions.ArgumentError, match='preserve its original atom correspondence'
    ):
        original.with_pharmacophore(
            **(
                inputs
                | {
                    'region_file': mapped,
                    'recognition_source_sha256': original.context['source']['revision'],
                }
            )
        )

    record = associated.to_dict()
    retained = record['extensions'][PHARMACOPHORE_ASSOCIATION]['payload'][
        'recognition'
    ]['retained']
    retained[0]['source_atom_indices'] = [0, 1]
    record['content_sha256'] = _digest(record)
    with pytest.raises(
        bmt.exceptions.ArgumentError, match='preserve its original atom correspondence'
    ):
        bmt.BindingSite.from_dict(record, experimental=True)


def test_unrelated_inventory_geometry_is_refused(owner_case, tmp_path):
    import pyunitwizard as puw
    from pyunitwizard.record import QuantityRecord

    _, inputs = owner_case
    original = bmt.BindingSite.read(inputs['site_file'], experimental=True)
    hypothesis = json.loads(inputs['hypothesis_file'].read_text())
    feature = hypothesis['metadata']['source_inventory']['features'][0]
    feature['center'] = QuantityRecord.from_quantity(
        puw.quantity([0.1, 0.0, 0.0], 'nm')
    ).to_dict()
    changed = tmp_path / 'unrelated.json'
    changed.write_text(json.dumps(hypothesis))
    with pytest.raises(bmt.exceptions.ArgumentError, match='exact geometry'):
        original.with_pharmacophore(**(inputs | {'hypothesis_file': changed}))


@pytest.mark.parametrize(
    'capture_units,replay_units',
    [(['nm', 'ps'], ['pm', 'fs']), (['pm', 'fs'], ['nm', 'ps'])],
)
def test_saved_association_replays_across_unit_policies(
    owner_case, tmp_path, monkeypatch, capture_units, replay_units
):
    import pyunitwizard as puw

    phmt, inputs = owner_case
    shared = ['K', 'mole', 'dalton', 'e', 'kJ/mol', 'radians']
    destination = tmp_path / 'site-S1.json'
    with puw.context(default_form='pint', standard_units=[*capture_units, *shared]):
        original = bmt.BindingSite.read(inputs['site_file'], experimental=True)
        associated = original.with_pharmacophore(**inputs)
        associated.save(destination)

    def forbidden(*args, **kwargs):
        raise AssertionError('Historical replay attempted feature recognition')

    monkeypatch.setattr(phmt.modeler, 'capture_features', forbidden)
    monkeypatch.setattr(phmt.modeler.features, 'get_features', forbidden)
    with puw.context(default_form='pint', standard_units=[*replay_units, *shared]):
        before = puw.configure.report()
        replayed = bmt.BindingSite.read(destination, experimental=True)
        assert replayed.to_dict() == associated.to_dict()
        (site,) = replayed.load_pharmacophore(
            inputs['hypothesis_file']
        ).interaction_sites
        assert puw.get_value(site.center, to_unit='nm') == pytest.approx([0.28, 0, 0])
        assert puw.get_value(site.radius, to_unit='nm') == pytest.approx(0.02)
        after = puw.configure.report()
        for field in ('default_form', 'default_parser', 'standard_units', 'provenance'):
            assert after[field] == before[field]


@pytest.mark.parametrize(
    'field,value',
    [
        ('n_atoms', 3.0),
        ('structure_index', False),
        ('chemical_state', 0.0),
        ('families', ['hb donor', 'hb acceptor', 'hb donor']),
        ('coordinate_policy', 'periodic'),
    ],
)
def test_resealed_association_cannot_change_the_owner_capture_profile(
    owner_case, field, value
):
    _, inputs = owner_case
    original = bmt.BindingSite.read(inputs['site_file'], experimental=True)
    record = original.with_pharmacophore(**inputs).to_dict()
    association = record['extensions'][PHARMACOPHORE_ASSOCIATION]['payload']
    association['recognition']['evaluation'][field] = value
    record['content_sha256'] = _digest(record)
    with pytest.raises(bmt.exceptions.ArgumentError):
        bmt.BindingSite.from_dict(record, experimental=True)


def test_owner_native_mapped_association(owner_case, tmp_path):
    import molsysmt as msm
    import pyunitwizard as puw
    from pharmacophoremt_features import FeatureInventoryPayload

    phmt, inputs = owner_case
    original = bmt.BindingSite.read(inputs['site_file'], experimental=True)
    path = Path(
        os.environ.get(
            'BINDINGMT_PHARMACOPHOREMT_CASE_H_SOURCE',
            PROVIDER / 'tests/data/feature_snapshot/water.h5msm',
        )
    )
    if not path.is_file():
        pytest.skip('The exact PharmacophoreMT #86 source was not provided.')
    assert (
        hashlib.sha256(path.read_bytes()).hexdigest()
        == original.context['source']['revision']
    )
    source = msm.h5msm.read(str(path))
    target = msm.permute_atoms(source, [2, 0, 1], return_report=True)[
        'molecular_system'
    ]
    target_file = tmp_path / 'target.h5msm'
    msm.h5msm.write(target, str(target_file))
    target_sha = hashlib.sha256(target_file.read_bytes()).hexdigest()

    families = ['hb donor', 'hb acceptor']
    capture = phmt.modeler.capture_features(
        target,
        selection=[0, 1, 2],
        structure_index=0,
        chemical_state=0,
        features=families,
    )
    inventory = capture['inventory']
    index = next(
        i
        for i, feature in enumerate(inventory['features'])
        if feature['atom_indices'] == [2, 1]
    )
    assert index == 1
    model = phmt.modeler.from_receptor_projections(
        inventory,
        projection_specs=[
            {
                'feature_index': index,
                'label': 'Owner Case H mapped projection',
                'projection_direction': inventory['features'][index]['direction'],
                'distance': puw.quantity(0.28, 'nm'),
            }
        ],
        radius=puw.quantity(0.02, 'nm'),
    )
    inventory_file = tmp_path / 'inventory.json'
    payload = FeatureInventoryPayload.from_capture(
        capture,
        payload_profile='native-classical-v1',
        parent={
            'source_key': 'water-mapped',
            'occurrence_key': 'water-mapped:0',
            'artifact_sha256': target_sha,
            'artifact_bytes': target_file.stat().st_size,
            'n_atoms': 3,
            'preparation': 'owner Case H atom permutation',
            'mapping_policy': 'caller-declared-local-atom-axis@1',
        },
    )
    inventory_file.write_bytes(payload.to_bytes())
    hypothesis_file = tmp_path / 'hypothesis.json'
    phmt.io.to_json(model, str(hypothesis_file))

    associated = original.with_pharmacophore(
        **(
            inputs
            | {
                'region_file': inputs['region_file'].with_name('region-mapped.json'),
                'inventory_file': inventory_file,
                'hypothesis_file': hypothesis_file,
                'recognition_source_sha256': target_sha,
            }
        )
    )
    recognition = associated.pharmacophore_association['recognition']
    assert recognition['source_sha256'] == target_sha
    assert recognition['retained'] == [
        {
            'feature_index': 1,
            'target_atom_indices': [2, 1],
            'source_atom_indices': [1, 0],
        },
    ]
    saved = tmp_path / 'mapped-site.json'
    associated.save(saved)
    restored = bmt.BindingSite.read(saved, experimental=True)
    assert restored.pharmacophore_association == associated.pharmacophore_association
