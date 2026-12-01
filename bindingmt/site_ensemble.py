"""Portable ensembles of explicitly mapped, prepared BindingSite occurrences."""

import json
from collections.abc import Mapping
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory

import numpy as np
from argdigest import arg_digest

from bindingmt import pyunitwizard as puw
from bindingmt._private.interface_records import _require
from bindingmt._private.serialization import json_copy
from bindingmt._private.site_carrier import file_sha256, inspect_site_carrier
from bindingmt._private.site_records import keys, text
from bindingmt._private.smonitor import ArgumentError, signal
from bindingmt.core.site import BindingSite

_FORMAT = 'bindingmt.site_ensemble'
_VERSION = '0.1'
_MANIFEST = 'ensemble.json'
_SITE = 'site.json'
_OCCURRENCE = 'occurrence.json'
_RECEPTOR = 'receptor.h5msm'
_REGION = 'region.json'
_PROVIDER_REGION = 'provider-region.json'


def _read_json(path):
    try:
        return json_copy(json.loads(path.read_text(encoding='utf-8')), 'record')
    except (ValueError, UnicodeError) as error:
        raise ArgumentError(
            arg_name='path', reason=f'Invalid JSON record in {path.name}.'
        ) from error


def _write_json(path, record):
    with path.open('x', encoding='utf-8') as stream:
        json.dump(record, stream, indent=2, allow_nan=False)
        stream.write('\n')


def _asset(path, digest):
    _require(
        path.is_file() and not path.is_symlink(),
        'path',
        f'Missing ensemble asset {path.name}.',
    )
    _require(
        file_sha256(path) == digest, 'sha256', f'SHA-256 mismatch for {path.name}.'
    )
    return path


def _index(index):
    return type(index) is int and index >= 0


def _input_path(path, argument):
    _require(
        isinstance(path, (str, Path)) and bool(str(path)),
        argument,
        'Supply a nonempty filesystem path.',
    )
    return Path(path)


def _region_axes(region, site):
    projection = region['projection']
    indices = projection['exported_target_atom_indices']
    _require(
        region['definition_ref']['content_sha256'] == site['content_sha256']
        and projection['coverage'] == 'complete'
        and bool(indices),
        'region',
        'Supply a complete nonempty projection of the ensemble BindingSite.',
    )
    mapping = {
        target: origin
        for entry in projection['entries']
        for target, origin in zip(
            entry['target_atom_indices'],
            entry['output_source_atom_indices'],
            strict=True,
        )
    }
    axes = projection['axes']
    return (
        axes['target_structure_index'],
        axes['chemical_state_index'],
        indices,
        [mapping[index] for index in indices],
    )


def _verify_provider_region(path, site, current):
    provider = BindingSite.region_from_dict(_read_json(path), experimental=True)
    archived_structure, _, _, origins = _region_axes(provider, site)
    _require(
        provider['definition_ref'] == current['definition_ref']
        and origins == _region_axes(current, site)[3],
        'provider_region',
        'Match the site and its ordered source atom correspondence.',
    )
    return archived_structure


def _carrier_points(path, region, structure, state, indices):
    import molsysmt as msm

    system, actual_state = inspect_site_carrier(path, structure, region)
    _require(
        actual_state == state,
        'chemical_state_index',
        'The carrier has a different local chemical state.',
    )
    # Select on the full atom axis to preserve the declared order even when the
    # provider normalizes an index selection to its native order.
    coordinates = msm.get(system, coordinates=True, structure_indices=[structure])
    _require(
        coordinates is not None,
        'receptor_h5msm',
        'The receptor needs coordinates in the selected structure.',
    )
    values = np.asarray(puw.get_value(coordinates, to_unit='nm'))
    selected = values[0, indices]
    _require(
        np.isfinite(selected).all(),
        'receptor_h5msm',
        'The mapped site needs finite coordinates.',
    )
    return {'value': selected.tolist(), 'unit': 'nm'}


def _quantity(record, argument):
    keys(record, {'value', 'unit'}, argument)
    try:
        values = np.asarray(record['value'])
        _require(
            values.dtype.kind in 'iuf' and np.isfinite(values).all(),
            argument,
            'Use finite numerical length values.',
        )
        return puw.get_value(puw.quantity(values, record['unit']), to_unit='nm')
    except (MemoryError, ArgumentError):
        raise
    except Exception as error:
        raise ArgumentError(
            arg_name=argument, reason='Use an explicit length quantity.'
        ) from error


def _check_transform(transform, points):
    import molsysmt as msm

    keys(
        transform,
        {'rotation', 'translation', 'relative_landmarks', 'tolerance'},
        'site_to_receptor',
    )
    relative = _quantity(transform['relative_landmarks'], 'relative_landmarks')
    translation = _quantity(transform['translation'], 'translation')
    tolerance = _quantity(transform['tolerance'], 'tolerance')
    target = _quantity(points, 'site_coordinates')
    _require(
        relative.shape == target.shape
        and translation.shape == (3,)
        and np.ndim(tolerance) == 0
        and tolerance >= 0,
        'site_to_receptor',
        'Supply one translation, one nonnegative scalar tolerance and the ordered reference landmarks.',
    )
    # The provider checks the proper rotation and applies the declared
    # transform. BindingMT compares the resulting reference landmarks.
    try:
        rotation = np.asarray(transform['rotation'])
        _require(
            rotation.shape == (3, 3)
            and rotation.dtype.kind in 'iuf'
            and np.isfinite(rotation).all(),
            'site_to_receptor',
            'Supply one finite 3 by 3 proper rotation.',
        )
        placed = msm.structure.rotate(puw.quantity(relative, 'nm'), rotation=rotation)
        placed = msm.structure.translate(
            placed, translation=puw.quantity(translation, 'nm')
        )
    except msm.ArgumentError as error:
        raise ArgumentError(arg_name='site_to_receptor', reason=str(error)) from error
    error = np.linalg.norm(puw.get_value(placed, to_unit='nm') - target, axis=1)
    _require(
        np.all(error <= tolerance),
        'site_to_receptor',
        'The transform does not reproduce the ordered reference landmarks.',
    )


def _verify_occurrence(folder, record, site):
    expected = {
        'occurrence_id',
        'structure_index',
        'chemical_state_index',
        'ordered_site_atom_indices',
        'ordered_observed_source_atom_indices',
        'site_coordinates',
        'mapping_status',
        'preparation_status',
        'metadata',
        'files',
    }
    stored_files = record.get('files')
    if isinstance(stored_files, Mapping) and _PROVIDER_REGION in stored_files:
        expected.add('archive_structure_index')
    keys(record, expected, 'occurrence')
    _require(
        _index(record['structure_index'])
        and _index(record['chemical_state_index'])
        and record['mapping_status'] == 'complete'
        and record['preparation_status'] == 'accepted'
        and isinstance(record['metadata'], Mapping),
        'occurrence',
        'Use an accepted, completely mapped occurrence with local structure and chemical-state indices.',
    )
    files = record['files']
    keys(
        files,
        {_RECEPTOR, _REGION, _PROVIDER_REGION}
        if 'archive_structure_index' in record
        else {_RECEPTOR, _REGION},
        'files',
    )
    region_path = _asset(folder / _REGION, files[_REGION])
    region = BindingSite.region_from_dict(_read_json(region_path), experimental=True)
    structure, state, indices, origins = _region_axes(region, site)
    _require(
        _index(structure)
        and _index(state)
        and (structure, state)
        == (record['structure_index'], record['chemical_state_index'])
        and indices == record['ordered_site_atom_indices']
        and origins == record['ordered_observed_source_atom_indices'],
        'occurrence',
        'The ordered site map or local axes differ from the resolved region.',
    )
    path = _asset(folder / _RECEPTOR, files[_RECEPTOR])
    points = _carrier_points(path, region, structure, state, indices)
    _require(
        points == record['site_coordinates'],
        'site_coordinates',
        'The mapped coordinates differ from the saved occurrence.',
    )
    if 'archive_structure_index' in record:
        archived = _verify_provider_region(
            _asset(folder / _PROVIDER_REGION, files[_PROVIDER_REGION]), site, region
        )
        _require(
            _index(record['archive_structure_index'])
            and archived == record['archive_structure_index'],
            'provider_region',
            'The archived structure differs from the occurrence.',
        )
    _asset(path, files[_RECEPTOR])


def _read_ensemble(path, expected_digest):
    _require(
        path.name == _MANIFEST and path.is_file() and not path.is_symlink(),
        'path',
        f'Open an existing ensemble through {_MANIFEST}.',
    )
    if expected_digest is not None:
        _asset(path, expected_digest)
    manifest = _read_json(path)
    keys(
        manifest,
        {
            'format',
            'format_version',
            'experimental',
            'site_sha256',
            'reference_occurrence_id',
            'members',
            'site_to_receptor',
            'metadata',
        },
        'manifest',
    )
    _require(
        manifest['format'] == _FORMAT
        and manifest['format_version'] == _VERSION
        and manifest['experimental'] is True
        and isinstance(manifest['metadata'], Mapping),
        'manifest',
        'Use a BindingMT experimental site ensemble 0.1 manifest.',
    )
    site_path = _asset(path.parent / _SITE, manifest['site_sha256'])
    site = BindingSite.from_dict(_read_json(site_path), experimental=True).to_dict()
    records = {}
    _require(
        isinstance(manifest['members'], list) and bool(manifest['members']),
        'members',
        'Supply ordered occurrences.',
    )
    for index, entry in enumerate(manifest['members']):
        keys(entry, {'id', 'directory', 'sha256'}, 'members')
        identity = entry['id']
        _require(
            text(identity) and identity not in records,
            'occurrence_id',
            'Use distinct occurrence IDs.',
        )
        name = f'receptor-{index:03d}'
        folder = path.parent / name
        _require(
            entry['directory'] == name and not folder.is_symlink(),
            'members',
            'Invalid occurrence directory.',
        )
        record = _read_json(_asset(folder / _OCCURRENCE, entry['sha256']))
        _require(
            isinstance(record, Mapping) and record.get('occurrence_id') == identity,
            'occurrence_id',
            'The occurrence ID differs from the manifest.',
        )
        _verify_occurrence(folder, record, site)
        records[identity] = record
    reference = manifest['reference_occurrence_id']
    _require(
        text(reference) and reference in records,
        'reference_occurrence_id',
        'Choose an exported occurrence ID.',
    )
    _check_transform(
        manifest['site_to_receptor'], records[reference]['site_coordinates']
    )
    return manifest | {'site': site, 'occurrences': records}


@signal(tags=['api', 'site', 'ensemble'])
@arg_digest(config='bindingmt._argdigest')
def read_site_ensemble(path, *, manifest_sha256=None, experimental=False):
    """Open a portable site ensemble manifest and verify every native occurrence.

    Returns the manifest, detached site and occurrence records keyed by ID.
    Local structure/state positions refer only to the member's own H5MSM.
    """
    _require(
        experimental is True,
        'experimental',
        'Opt in to experimental site ensemble 0.1.',
    )
    return _read_ensemble(_input_path(path, 'path'), manifest_sha256)


def _stage_occurrence(folder, item, site):
    _require(
        isinstance(item, Mapping), 'occurrences', 'Supply occurrence declarations.'
    )
    required = {'occurrence_id', 'receptor_h5msm', 'receptor_sha256', 'region'}
    optional = {'provider_region', 'metadata'}
    _require(
        required <= item.keys() <= required | optional,
        'occurrences',
        'Supply the declared occurrence fields.',
    )
    identity = item['occurrence_id']
    _require(text(identity), 'occurrence_id', 'Supply a nonempty stable occurrence ID.')
    region = BindingSite.region_from_dict(item['region'], experimental=True)
    structure, state, indices, origins = _region_axes(region, site)
    _require(
        _index(structure) and _index(state),
        'region',
        'Supply known local structure and chemical-state indices.',
    )
    source = _asset(
        _input_path(item['receptor_h5msm'], 'receptor_h5msm'),
        item['receptor_sha256'],
    )
    folder.mkdir()
    copied = folder / _RECEPTOR
    copyfile(source, copied)
    _asset(copied, item['receptor_sha256'])
    _write_json(folder / _REGION, dict(region))
    record = {
        'occurrence_id': identity,
        'structure_index': structure,
        'chemical_state_index': state,
        'ordered_site_atom_indices': indices,
        'ordered_observed_source_atom_indices': origins,
        'site_coordinates': _carrier_points(copied, region, structure, state, indices),
        'mapping_status': 'complete',
        'preparation_status': 'accepted',
        'metadata': json_copy(item.get('metadata', {}), 'metadata'),
        'files': {
            _RECEPTOR: item['receptor_sha256'],
            _REGION: file_sha256(folder / _REGION),
        },
    }
    if 'provider_region' in item:
        provider = item['provider_region']
        keys(provider, {'path', 'sha256'}, 'provider_region')
        target = folder / _PROVIDER_REGION
        copyfile(
            _asset(
                _input_path(provider['path'], 'provider_region'), provider['sha256']
            ),
            target,
        )
        _asset(target, provider['sha256'])
        record['archive_structure_index'] = _verify_provider_region(
            target, site, region
        )
        record['files'][_PROVIDER_REGION] = provider['sha256']
    _write_json(folder / _OCCURRENCE, record)
    return {
        'id': identity,
        'directory': folder.name,
        'sha256': file_sha256(folder / _OCCURRENCE),
    }, record


@signal(tags=['api', 'site', 'ensemble'])
@arg_digest(config='bindingmt._argdigest')
def export_site_ensemble(
    destination,
    *,
    site,
    occurrences,
    reference_occurrence_id,
    site_to_receptor,
    metadata=None,
    experimental=False,
):
    """Export a new directory and return its ensemble.json path.

    Each occurrence declares its stable ID, prepared H5MSM path and SHA-256,
    and resolved BindingSite region. An optional archived provider region
    contributes its independent axes and exact original JSON bytes.
    The reference is chosen explicitly by ID.
    """
    _require(
        experimental is True,
        'experimental',
        'Opt in to experimental site ensemble 0.1.',
    )
    _require(isinstance(site, BindingSite), 'site', 'Supply a BindingSite declaration.')
    definition = site.to_dict()
    transform = json_copy(site_to_receptor, 'site_to_receptor')
    _require(
        bool(occurrences), 'occurrences', 'Supply at least one accepted occurrence.'
    )
    manifest = {
        'format': _FORMAT,
        'format_version': _VERSION,
        'experimental': True,
        'reference_occurrence_id': reference_occurrence_id,
        'members': [],
        'site_to_receptor': transform,
        'metadata': json_copy({} if metadata is None else metadata, 'metadata'),
    }
    with TemporaryDirectory(
        prefix='.binding-site-ensemble-', dir=destination.parent
    ) as scratch:
        stage = Path(scratch) / 'ensemble'
        stage.mkdir()
        site_path = stage / _SITE
        _write_json(site_path, definition)
        manifest['site_sha256'] = file_sha256(site_path)
        records = {}
        for index, item in enumerate(occurrences):
            member, record = _stage_occurrence(
                stage / f'receptor-{index:03d}', item, definition
            )
            _require(
                record['occurrence_id'] not in records,
                'occurrence_id',
                'Use distinct occurrence IDs.',
            )
            _require(
                isinstance(record['metadata'], Mapping),
                'metadata',
                'Use occurrence metadata as a mapping.',
            )
            records[record['occurrence_id']] = record
            manifest['members'].append(member)
        _require(
            text(reference_occurrence_id) and reference_occurrence_id in records,
            'reference_occurrence_id',
            'Choose an exported occurrence ID.',
        )
        _check_transform(
            transform, records[reference_occurrence_id]['site_coordinates']
        )
        _write_json(stage / _MANIFEST, manifest)
        destination.mkdir()
        try:
            stage.rename(destination)
        except OSError:
            if destination.is_dir() and not any(destination.iterdir()):
                destination.rmdir()
            raise
    return destination / _MANIFEST
