"""Portable evidence for the first source-bound TopoMT pocket profile."""

import hashlib
import json
import math
import re

import numpy as np
import pyunitwizard as puw
from depdigest import dep_digest

from bindingmt._private.interface_records import _digest, _require
from bindingmt._private.serialization import json_copy
from bindingmt._private.site_records import keys, membership_payload, scope_record, text

_GEOMETRIES = ('member_atoms', 'lining_atoms', 'alpha_spheres')
_MEASUREMENTS = {'volume': 'angstroms**3', 'score': '1'}
_SPHERE_MEASUREMENTS = {'radius': 'angstroms', 'mean_sasa': 'angstroms**2'}
_RTOL = 32 * np.finfo(float).eps


def _sha(value):
    return type(value) is str and re.fullmatch('[0-9a-f]{64}', value) is not None


def _number(value):
    return type(value) in (float, int) and math.isfinite(value)


def _indices(values, limit):
    return isinstance(values, list) and all(
        type(index) is int and 0 <= index < limit for index in values
    )


def _measurements(values):
    result = {}
    for name, measurement in values.items():
        value = measurement.value
        if puw.is_quantity(value):
            value = float(puw.get_value(value, to_unit=measurement.original_unit))
        _require(
            math.isclose(value, measurement.original_value, rel_tol=_RTOL),
            'topomt_origin',
            'The provider measurement and its original value disagree.',
        )
        result[name] = {
            field: getattr(measurement, field)
            for field in (
                'original_value',
                'original_unit',
                'source_field',
                'source_artifact',
                'run_id',
                'definition',
                'issue_url',
                'status',
            )
        }
    return result


def _snapshot(output, finding_id):
    from topomt.third_party.pocketeer.output import PocketeerOutput

    _require(
        isinstance(output, PocketeerOutput) and output.run.backend == 'library',
        'provider_result',
        'Supply a source-bound public Pocketeer library output from TopoMT.',
    )
    _require(
        text(finding_id), 'finding_id', 'Select a reported pocket by its exact ID.'
    )
    pocket = next(
        (item for item in output.pockets if item.source_id == finding_id), None
    )
    _require(
        pocket is not None, 'finding_id', 'The selected reported pocket is unavailable.'
    )
    _require(
        pocket.atom_indices is not None,
        'provider_result',
        'Source membership is unavailable for the selected pocket.',
    )
    _require(
        bool(pocket.atom_indices),
        'provider_result',
        'The selected pocket has an evaluated-empty membership.',
    )
    _require(
        output.input_points_nm is not None,
        'provider_result',
        'The selected profile needs the original source atom axis.',
    )
    run = output.run
    fields = pocket.fields
    _require(
        {
            'provider_mask',
            'provider_residues',
            'alpha_sphere_ids',
            'alpha_sphere_provider_atom_indices',
            'alpha_sphere_defining_atom_indices',
            'alpha_sphere_measurements',
        }
        <= fields.keys(),
        'provider_result',
        'Require the complete residue and sphere correspondence of this profile.',
    )
    return json_copy(
        {
            'provider': run.provider,
            'backend': run.backend,
            'run_id': run.run_id,
            'metadata': run.metadata,
            'artifact_checksums': {
                name: hashlib.sha256(data).hexdigest() for name, data in run.artifacts
            },
            'attribution': output.attribution,
            'source_atom_count': len(output.input_points_nm),
            'finding_id': pocket.source_id,
            'atom_role': pocket.atom_role,
            'members': list(pocket.atom_indices),
            'selected_mask': fields['provider_mask'].tolist(),
            'residues': [list(residue) for residue in fields['provider_residues']],
            'sphere_ids': fields['alpha_sphere_ids'],
            'sphere_detector_atoms': [
                list(indices)
                for indices in fields['alpha_sphere_provider_atom_indices']
            ],
            'sphere_source_atoms': fields['alpha_sphere_defining_atom_indices'],
            'measurements': _measurements(pocket.measurements),
            'sphere_measurements': [
                _measurements(fields['alpha_sphere_measurements'][sphere_id])
                for sphere_id in fields['alpha_sphere_ids']
            ],
            'geometries': {
                kind: {
                    'unit': 'nm',
                    'definition': geometry.definition,
                    'points': [
                        [float(coord) for coord in xyz] for xyz in geometry.points_nm
                    ],
                    'radii': None
                    if geometry.radii_nm is None
                    else [float(r) for r in geometry.radii_nm],
                }
                for kind, geometry in pocket.geometries.items()
            },
        },
        'topomt_origin',
    )


def _validate_measurements(values, units, observation):
    keys(values, set(units), 'measurements')
    for name, original in values.items():
        keys(
            original,
            {
                'original_value',
                'original_unit',
                'source_field',
                'source_artifact',
                'run_id',
                'definition',
                'issue_url',
                'status',
            },
            'measurements',
        )
        _require(
            _number(original['original_value'])
            and (name == 'score' or original['original_value'] >= 0)
            and original['original_unit'] == units[name]
            and original['run_id'] == observation['run_id']
            and text(original['source_artifact'])
            and original['source_artifact'] in observation['artifact_checksums']
            and text(original['source_field'])
            and text(original['definition'])
            and (original['issue_url'] is None or text(original['issue_url']))
            and original['status'] in ('external_only', 'topomt_available'),
            'measurements',
            'Preserve original values with explicit units, definitions and attribution.',
        )


def _validate_geometry(geometry, count, *, spheres):
    keys(geometry, {'unit', 'definition', 'points', 'radii'}, 'geometries')
    points, radii = geometry['points'], geometry['radii']
    _require(
        geometry['unit'] == 'nm'
        and text(geometry['definition'])
        and isinstance(points, list)
        and len(points) == count
        and all(
            isinstance(point, list) and len(point) == 3 and all(map(_number, point))
            for point in points
        )
        and (
            isinstance(radii, list)
            and len(radii) == count
            and all(_number(r) and r >= 0 for r in radii)
            if spheres
            else radii is None
        ),
        'geometries',
        'Preserve the finite original point or sphere geometry in nanometers.',
    )


def _axes(observation):
    metadata = observation['metadata']
    _require(
        isinstance(metadata, dict), 'topomt_origin', 'Preserve original run metadata.'
    )
    frame = metadata.get('structure_indices')
    state = metadata.get('chemical_state_context')
    _require(
        type(frame) is int
        and frame >= 0
        and isinstance(state, dict)
        and type(state.get('index')) is int
        and type(state.get('state_count')) is int
        and type(state.get('reference_index')) is int
        and 0 <= state['index'] == state['reference_index'] < state['state_count'],
        'topomt_origin',
        'Preserve the original frame and saved reference chemical state.',
    )
    return frame, state['index']


def validate_origin(record):
    origin = record['topomt_origin']
    keys(origin, {'observation', 'interpretation'}, 'topomt_origin')
    original = origin['observation']
    keys(
        original,
        {
            'provider',
            'backend',
            'run_id',
            'metadata',
            'artifact_checksums',
            'attribution',
            'source_atom_count',
            'finding_id',
            'atom_role',
            'members',
            'selected_mask',
            'residues',
            'sphere_ids',
            'sphere_detector_atoms',
            'sphere_source_atoms',
            'measurements',
            'sphere_measurements',
            'geometries',
        },
        'topomt_origin',
    )
    count = original['source_atom_count']
    checksums = original['artifact_checksums']
    _require(
        original['provider'] == 'pocketeer'
        and original['backend'] == 'library'
        and _sha(original['run_id'])
        and text(original['finding_id'])
        and original['atom_role'] == 'pocket_residue_atoms'
        and type(count) is int
        and count > 0
        and isinstance(checksums, dict)
        and bool(checksums)
        and all(text(name) and _sha(value) for name, value in checksums.items())
        and (
            original['attribution'] is None or isinstance(original['attribution'], dict)
        ),
        'topomt_origin',
        'Preserve the original Pocketeer pocket, run, artifacts and attribution.',
    )
    frame, state = _axes(original)
    selected = original['metadata'].get('selected_atom_indices')
    filtered = original['metadata'].get('filtered_input_atom_indices')
    mask = original['selected_mask']
    _require(
        _indices(selected, count)
        and len(set(selected)) == len(selected)
        and _indices(filtered, len(selected))
        and len(set(filtered)) == len(filtered)
        and isinstance(mask, list)
        and len(mask) == len(selected)
        and all(type(item) is bool for item in mask)
        and isinstance(original['residues'], list),
        'topomt_origin',
        'Retain the distinct original, submitted and detector axes and membership mask.',
    )
    members = original['members']
    _require(
        _indices(members, count)
        and bool(members)
        and members == [index for index, included in zip(selected, mask) if included],
        'topomt_origin',
        'The reported pocket members must match the original source mask.',
    )
    sphere_ids = original['sphere_ids']
    detector, source = (
        original['sphere_detector_atoms'],
        original['sphere_source_atoms'],
    )
    sphere_measures = original['sphere_measurements']
    _require(
        isinstance(sphere_ids, list)
        and all(type(item) is int and item >= 0 for item in sphere_ids)
        and len(set(sphere_ids)) == len(sphere_ids)
        and isinstance(detector, list)
        and isinstance(source, list)
        and isinstance(sphere_measures, list)
        and len(sphere_ids) == len(detector) == len(source) == len(sphere_measures)
        and all(_indices(row, len(filtered)) and len(row) == 4 for row in detector)
        and all(_indices(row, count) and len(row) == 4 for row in source)
        and source
        == [[selected[filtered[index]] for index in row] for row in detector],
        'topomt_origin',
        'Preserve the four defining atoms per sphere and their original correspondence.',
    )
    geometry = original['geometries']
    keys(geometry, set(_GEOMETRIES), 'geometries')
    _validate_geometry(geometry['member_atoms'], len(members), spheres=False)
    _validate_geometry(
        geometry['lining_atoms'],
        len({index for row in source for index in row}),
        spheres=False,
    )
    _validate_geometry(geometry['alpha_spheres'], len(sphere_ids), spheres=True)
    _validate_measurements(original['measurements'], _MEASUREMENTS, original)
    for measurements in sphere_measures:
        _validate_measurements(measurements, _SPHERE_MEASUREMENTS, original)
    radii = puw.quantity(
        [entry['radius']['original_value'] for entry in sphere_measures],
        _SPHERE_MEASUREMENTS['radius'],
        form='pint',
    )
    _require(
        _same_geometry(
            puw.get_value(radii, to_unit='nm'), geometry['alpha_spheres']['radii']
        ),
        'geometries',
        'The alpha-sphere radii must match the original measured radii.',
    )

    interpretation = origin['interpretation']
    keys(interpretation, {'claim', 'reason'}, 'topomt_origin')
    _require(
        text(interpretation['claim']) and text(interpretation['reason']),
        'topomt_origin',
        'Keep the original caller interpretation and reason.',
    )
    scope = scope_record(record['context']['source']['id'], [frame], [state])
    _require(
        record['views'][0]['payload'] == membership_payload(members, 'atom')
        and record['definition']['scope'] == scope
        and record['views'][0]['scope'] == scope,
        'topomt_origin',
        'Keep the original residue membership, frame and reference state.',
    )
    if record['derivation']['kind'] is None:
        _require(
            record['definition']['claim'] == interpretation['claim']
            and record['definition']['criterion'] == _criterion(original),
            'topomt_origin',
            'Keep the first declaration tied to the selected original observation.',
        )


def _criterion(observation):
    return {
        'kind': 'topomt_reported_pocket',
        'run_id': observation['run_id'],
        'finding_id': observation['finding_id'],
        'role': observation['atom_role'],
    }


@dep_digest('topomt')
def interpret(cls, output, *, finding_id, source, claim, reason, name):
    from bindingmt.core.site import _producer

    observation = _snapshot(output, finding_id)
    frame, state = _axes(observation)
    record = cls.from_atoms(
        source=source,
        atom_indices=observation['members'],
        name=name,
        structure_indices=[frame],
        chemical_state_indices=[state],
    ).to_dict()
    record['format_version'] = '0.6'
    record['definition'].update(claim=claim, criterion=_criterion(observation))
    record['topomt_origin'] = {
        'observation': observation,
        'interpretation': {'claim': claim, 'reason': reason},
    }
    record['producer'] = _producer('from_topomt')
    record['content_sha256'] = _digest(record)
    return cls(record, experimental=True)


@dep_digest('topomt')
def recheck(origin, molecular_system, bundle_file):
    import topomt as tmt

    saved = origin['observation'].copy()
    output = tmt.load_provider_output(bundle_file, molecular_system=molecular_system)
    recovered = _snapshot(output, saved['finding_id'])
    saved_geometry = saved.pop('geometries')
    recovered_geometry = recovered.pop('geometries')
    _require(
        json.dumps(recovered, sort_keys=True) == json.dumps(saved, sort_keys=True)
        and recovered_geometry.keys() == saved_geometry.keys(),
        'bundle_file',
        'The recovered pocket must match the original saved observation.',
    )
    for kind, original in saved_geometry.items():
        actual = recovered_geometry[kind]
        _require(
            actual['definition'] == original['definition']
            and _same_geometry(actual['points'], original['points'])
            and _same_geometry(actual['radii'], original['radii']),
            'bundle_file',
            'The recovered pocket geometry differs from the saved observation.',
        )


def _same_geometry(left, right):
    if left is None or right is None:
        return left is right
    return np.shape(left) == np.shape(right) and np.allclose(
        left, right, rtol=_RTOL, atol=0.0
    )
