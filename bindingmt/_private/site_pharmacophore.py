"""Historical BindingSite associations to native PharmacophoreMT artifacts."""

import hashlib
import json
import re
import tempfile
from collections.abc import Mapping
from pathlib import Path

from depdigest import dep_digest

from bindingmt._private.interface_records import _require, _unique_object
from bindingmt._private.site_records import PHARMACOPHORE_ASSOCIATION as KEY
from bindingmt._private.site_records import keys, text

DEFINITION = 'bindingmt.regional_pharmacophore@1'
POLICY = 'expand_to_complete_participants'
MAX_BYTES = 2 * 1024 * 1024


def _sha(value):
    return isinstance(value, str) and re.fullmatch('[0-9a-f]{64}', value) is not None


def _read_file(path):
    path = Path(path)
    with path.open('rb') as stream:
        data = stream.read(MAX_BYTES + 1)
    _require(
        0 < len(data) <= MAX_BYTES, 'artifact', 'Supply at most 2 MiB per artifact.'
    )
    return data, {
        'uri': path.name,
        'bytes': len(data),
        'sha256': hashlib.sha256(data).hexdigest(),
    }


def _indices(values, limit):
    return (
        isinstance(values, list)
        and bool(values)
        and all(type(i) is int and 0 <= i < limit for i in values)
        and len(set(values)) == len(values)
    )


def validate_association(record):
    """Validate the detached association without opening or resolving artifacts."""
    from bindingmt._private.site_region import read

    association = record['extensions'][KEY]['payload']
    keys(
        association,
        {'definition', 'artifacts', 'region', 'recognition', 'attribution'},
        KEY,
    )
    _require(
        association['definition'] == DEFINITION,
        KEY,
        'Use the admitted association profile.',
    )
    artifacts = association['artifacts']
    keys(artifacts, {'site', 'region', 'inventory', 'hypothesis'}, 'artifacts')
    for artifact in artifacts.values():
        keys(artifact, {'uri', 'bytes', 'sha256'}, 'artifact')
        _require(
            text(artifact['uri'])
            and _sha(artifact['sha256'])
            and type(artifact['bytes']) is int
            and 0 < artifact['bytes'] <= MAX_BYTES,
            'artifact',
            'Keep the exact saved artifact identity.',
        )
    region = association['region']
    original = region.get('site') if isinstance(region, Mapping) else None
    _require(
        isinstance(original, Mapping)
        and isinstance(original.get('extensions'), Mapping)
        and KEY not in original['extensions']
        and original.get('record_id') != record['record_id'],
        'region',
        'Use a region of an earlier Site without a pharmacophore association.',
    )
    region = read(region, True)
    projection = region['projection']
    target = region['observations']['target']
    _require(
        record['context'] == original['context']
        and record['views'] == original['views']
        and projection['element'] == 'atom'
        and projection['coverage'] == 'complete'
        and bool(projection['exported_target_atom_indices'])
        and 0 < target['n_atoms'] <= 256
        and 0 < region['observations']['source']['n_atoms'] <= 256,
        'region',
        'Use the original complete, nonempty atom region on the admitted source.',
    )
    recognition = association['recognition']
    keys(
        recognition,
        {
            'policy',
            'source_sha256',
            'capture_sha256',
            'evaluation',
            'producer',
            'retained',
        },
        KEY,
    )
    evaluation = recognition['evaluation']
    _require(
        isinstance(evaluation, Mapping), KEY, 'Keep the original capture evaluation.'
    )
    members = set(projection['exported_target_atom_indices'])
    selected = evaluation.get('selected_atom_indices')
    axes = projection['axes']
    capture_axes = {
        'n_atoms': target['n_atoms'],
        'structure_index': axes['target_structure_index'],
        'chemical_state': axes['chemical_state_index'],
    }
    _require(
        recognition['policy'] == POLICY
        and _sha(recognition['source_sha256'])
        and _sha(recognition['capture_sha256'])
        and (
            region['request']['derived']
            or recognition['source_sha256'] == original['context']['source']['revision']
        )
        and isinstance(recognition['producer'], Mapping)
        and bool(recognition['producer'])
        and evaluation.get('schema') == 'pharmacophoremt.feature-evaluation@1'
        and evaluation.get('definition') == 'classical_atomic_formal@1'
        and evaluation.get('status') == 'completed'
        and evaluation.get('coordinate_policy') == 'cartesian-no-imaging'
        and all(
            type(evaluation.get(field)) is int and evaluation[field] == expected
            for field, expected in capture_axes.items()
        )
        and _indices(selected, target['n_atoms'])
        and members < set(selected)
        and isinstance(association['attribution'], Mapping)
        and bool(association['attribution']),
        KEY,
        'Preserve the original capture facts, explicit expanded context and attribution.',
    )
    coverage = evaluation.get('coverage')
    families = evaluation.get('families')
    _require(
        isinstance(families, list)
        and all(text(family) for family in families)
        and len(set(families)) == len(families)
        and isinstance(coverage, Mapping)
        and set(coverage) == set(families)
        and all(
            isinstance(item, Mapping)
            and type(item.get('count')) is int
            and 0 <= item['count'] <= 64
            and item.get('status')
            == ('completed' if item['count'] else 'evaluated_empty')
            for item in coverage.values()
        ),
        KEY,
        'Keep completed and evaluated-empty feature families distinct.',
    )
    count = sum(item['count'] for item in coverage.values())
    retained = recognition['retained']
    _require(
        isinstance(retained, list) and 0 < len(retained) <= count <= 64,
        KEY,
        'Keep a bounded retained feature list.',
    )
    output_to_source = region['correspondence']['canonical_atom_map'][
        'output_to_source_atom_indices'
    ]
    for row in retained:
        keys(row, {'feature_index', 'target_atom_indices', 'source_atom_indices'}, KEY)
        atoms = row['target_atom_indices']
        _require(
            _indices(atoms, target['n_atoms'])
            and set(atoms) <= set(selected)
            and bool(members.intersection(atoms))
            and row['source_atom_indices'] == [output_to_source[i] for i in atoms]
            and _indices(
                row['source_atom_indices'], region['observations']['source']['n_atoms']
            ),
            KEY,
            'Each retained feature must touch the Site and preserve its original atom correspondence.',
        )
    _require(
        _indices([row['feature_index'] for row in retained], count),
        KEY,
        'Use distinct admitted feature indices.',
    )


@dep_digest('pharmacophoremt')
def _decode_model(data):
    from pharmacophoremt import io

    # The public reader takes a filename. Read exactly the checked bytes.
    with tempfile.TemporaryDirectory(prefix='bindingmt-hypothesis-') as directory:
        path = Path(directory) / 'hypothesis.json'
        path.write_bytes(data)
        return io.load_json(str(path))


def load_hypothesis(association, hypothesis_file):
    if association is None or hypothesis_file is None:
        return None
    try:
        data, reference = _read_file(hypothesis_file)
    except FileNotFoundError:
        return None
    expected = association['artifacts']['hypothesis']
    _require(
        reference['sha256'] == expected['sha256']
        and reference['bytes'] == expected['bytes'],
        'hypothesis_file',
        'Supply the exact saved hypothesis bytes.',
    )
    return _decode_model(data)


def _feature_identity(feature):
    return tuple(
        feature.get(key) for key in ('kind', 'atom_indices', 'geometry_atom_indices')
    )


def _same_feature_geometry(embedded, feature):
    import numpy as np
    import pyunitwizard as puw
    from pyunitwizard.record import QuantityRecord

    for key, unit in (
        ('center', 'nm'),
        ('direction', 'dimensionless'),
        ('normal', 'dimensionless'),
        ('charge', 'e'),
    ):
        saved, original = embedded.get(key), feature.get(key)
        if saved is None or original is None:
            if saved is not original:
                return False
            continue
        decoded = QuantityRecord.from_dict(saved).to_quantity(field=None, unit=unit)
        if puw.is_quantity(original):
            original = puw.get_value(original, to_unit=unit)
        if not np.array_equal(puw.get_value(decoded, to_unit=unit), original):
            return False
    return True


def _retained_features(model, inventory, output_to_source):
    metadata = model.metadata
    _require(
        isinstance(metadata, Mapping),
        'hypothesis_file',
        'Keep the original native projection metadata.',
    )
    embedded = metadata.get('source_inventory', {})
    features = inventory['features']
    embedded_features = (
        embedded.get('features') if isinstance(embedded, Mapping) else None
    )
    _require(
        metadata.get('method') == 'explicit_receptor_projection@1'
        and model.ref_struct == inventory['structure_index']
        and isinstance(embedded_features, list)
        and all(isinstance(feature, Mapping) for feature in embedded_features)
        and all(
            embedded.get(key) == inventory[key]
            for key in (
                'definition',
                'selected_atom_indices',
                'structure_index',
                'chemical_state',
            )
        )
        and list(map(_feature_identity, embedded_features))
        == list(map(_feature_identity, features)),
        'hypothesis_file',
        'Use the owner-native projection of the supplied inventory context and feature axes.',
    )
    _require(
        all(
            _same_feature_geometry(saved, feature)
            for saved, feature in zip(embedded_features, features)
        ),
        'hypothesis_file',
        'Use the exact geometry of the supplied captured feature inventory.',
    )
    retained = []
    for site in model.interaction_sites:
        index = (
            site.metadata.get('source_feature_index')
            if isinstance(site.metadata, Mapping)
            else None
        )
        _require(
            type(index) is int and 0 <= index < len(features),
            'hypothesis_file',
            'Retain an evaluated native feature index.',
        )
        atoms = features[index]['atom_indices']
        _require(
            site.metadata.get('atom_indices') == atoms
            and site.metadata.get('geometry_atom_indices')
            == features[index]['geometry_atom_indices']
            and site.metadata.get('structure_index') == inventory['structure_index']
            and site.metadata.get('chemical_state') == inventory['chemical_state'],
            'hypothesis_file',
            'Keep the retained feature correspondence and state.',
        )
        retained.append(
            {
                'feature_index': index,
                'target_atom_indices': atoms,
                'source_atom_indices': [output_to_source[i] for i in atoms],
            }
        )
    retained_indices = {row['feature_index'] for row in retained}
    _require(
        metadata.get('omitted_feature_indices')
        == [i for i in range(len(features)) if i not in retained_indices],
        'hypothesis_file',
        'Keep the native distinction between retained and omitted features.',
    )
    return retained


@dep_digest('pharmacophoremt')
def associate(
    site,
    site_file,
    region_file,
    inventory_file,
    hypothesis_file,
    recognition_policy,
    attribution,
    reason,
    recognition_source_sha256,
):
    from pharmacophoremt_features import FeatureInventoryPayload

    record = site.to_dict()
    _require(KEY not in record['extensions'], KEY, 'Start with an unassociated Site.')
    _require(
        recognition_policy == POLICY,
        'recognition_policy',
        'Declare the admitted expansion policy.',
    )
    files = {
        'site': site_file,
        'region': region_file,
        'inventory': inventory_file,
        'hypothesis': hypothesis_file,
    }
    artifacts, raw = {}, {}
    for name, path in files.items():
        raw[name], artifacts[name] = _read_file(path)
    original = type(site).from_dict(
        json.loads(raw['site'], object_pairs_hook=_unique_object), experimental=True
    )
    region = site.region_from_dict(
        json.loads(raw['region'], object_pairs_hook=_unique_object), experimental=True
    )
    _require(
        original.to_dict() == record == region['site'],
        'region',
        'Use the exact saved declaration and a region derived from it.',
    )
    source_sha256 = recognition_source_sha256
    if source_sha256 is None and not region['request']['derived']:
        source_sha256 = record['context']['source']['revision']
    payload = FeatureInventoryPayload.from_bytes(
        raw['inventory'], payload_profile='native-classical-v1'
    )
    description = payload.describe()
    producer = description['extraction_producer']
    _require(
        _sha(source_sha256)
        and description['parent']['artifact_sha256'] == source_sha256
        and description['parent']['n_atoms']
        == region['observations']['target']['n_atoms']
        and isinstance(producer, Mapping)
        and _sha(producer.get('capture_sha256')),
        'inventory_file',
        'Use a captured inventory on the declared exact recognition source.',
    )
    inventory = payload.to_inventory(
        required_families=description['evaluated_families']
    )
    model = _decode_model(raw['hypothesis'])
    retained = _retained_features(
        model,
        inventory,
        region['correspondence']['canonical_atom_map']['output_to_source_atom_indices'],
    )
    record['extensions'][KEY] = {
        'required': False,
        'payload': {
            'definition': DEFINITION,
            'artifacts': artifacts,
            'region': region,
            'recognition': {
                'policy': recognition_policy,
                'source_sha256': source_sha256,
                'capture_sha256': producer['capture_sha256'],
                'producer': producer['producer'],
                'evaluation': producer['evaluation'],
                'retained': retained,
            },
            'attribution': attribution,
        },
    }
    return site._derive(record, 'evidence_addition', reason)
