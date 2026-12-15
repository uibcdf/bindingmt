"""Single-trajectory MM/GBSA arithmetic on attributed component energies."""

import json
from collections.abc import Mapping
from dataclasses import dataclass
from hashlib import sha256
from math import fsum, isclose, isfinite
from statistics import mean, stdev
from sys import float_info
from uuid import uuid4

from argdigest import arg_digest

from bindingmt._private.h5bdm_io import _digest as is_sha256
from bindingmt._private.interface_records import _digest, _InterfaceRecordIO, _require
from bindingmt._private.serialization import json_copy
from bindingmt._private.site_records import keys, text
from bindingmt._private.smonitor import ArgumentError, signal
from bindingmt._pyunitwizard import pyunitwizard as puw
from bindingmt._version import __version__

from ._preparation import (
    ROLES,
    admit_amber_models,
    evidence_reference,
    require_opt_in,
    role_maps,
    structure_axis,
    validate_mm_gbsa_preparation,
)

_UNIT = 'kJ/mol'
_TERMS = ('mm', 'gbsa', 'total')
_REFERENCE_PLATFORM = 'Reference'
_ENERGY_QUERIES = ('grouped', 'decomposed')
_ENDPOINT = {
    'method': 'single_trajectory_mm_gbsa',
    'difference': 'complex - receptor - ligand',
    'gb_model': 'OBC2',
    'surface_model': 'ACE',
    'surface_energy': {'value': 2.25936, 'unit': 'kJ/(mol*nm**2)'},
    'solute_dielectric': 1.0,
    'solvent_dielectric': 78.5,
    'inverse_screening_length': {'value': 0.0, 'unit': '1/nm'},
    'nonbonded_method': 'NoCutoff',
    'constraints': None,
    'rigid_water': False,
    'remove_center_of_mass_motion': False,
    'solute_entropy': 'omitted',
    'standard_state_correction': 'omitted',
}

_AMBER_SETTINGS = {
    'implicit_solvent': _ENDPOINT['gb_model'],
    'surface_model': _ENDPOINT['surface_model'],
    'nonbonded_method': _ENDPOINT['nonbonded_method'],
    'n_constraints': 0,
    'rigid_water': _ENDPOINT['rigid_water'],
    'remove_center_of_mass_motion': _ENDPOINT['remove_center_of_mass_motion'],
    'solute_dielectric': _ENDPOINT['solute_dielectric'],
    'solvent_dielectric': _ENDPOINT['solvent_dielectric'],
    'inverse_screening_length_per_nm': _ENDPOINT['inverse_screening_length']['value'],
}


def _check_force_groups(model, role):
    """Require the complete force partition assigned by the mapped AMBER importer."""
    forces = model.get('forces')
    mm = model.get('mm_groups')
    gb = model.get('gbsa_group')
    _require(
        isinstance(forces, list)
        and 2 <= len(forces) <= 32
        and all(
            isinstance(force, Mapping)
            and type(force.get('index')) is int
            and text(force.get('name'))
            and text(force.get('type'))
            for force in forces
        )
        and len({force['name'] for force in forces}) == len(forces)
        and {force['index'] for force in forces} == set(range(len(forces)))
        and type(gb) is int
        and [f['index'] for f in forces if f['type'] == 'GBSAOBCForce'] == [gb]
        and isinstance(mm, list)
        and len(mm) == len(forces) - 1
        and all(type(index) is int for index in mm)
        and set(mm) == set(range(len(forces))) - {gb},
        role,
        'Require distinct MM groups and one separate OBC2/ACE group covering all forces.',
    )


def check_platform_properties(platform, requested, effective):
    """Match the recorded properties to the two supported execution profiles."""
    if platform == _REFERENCE_PLATFORM:
        keys(requested, set(), 'requested')
        keys(effective, set(), 'effective')
        return
    _require(platform == 'CUDA', 'platform', 'Use Reference or CUDA.')
    keys(requested, {'Precision', 'DeviceIndex'}, 'requested')
    keys(effective, {*requested, 'DeviceName'}, 'effective')
    device = requested['DeviceIndex']
    _require(
        requested['Precision'] == 'double'
        and text(device)
        and device.isascii()
        and device.isdecimal()
        and (device == '0' or not device.startswith('0'))
        and all(effective[k] == v for k, v in requested.items())
        and text(effective['DeviceName']),
        'evaluator',
        'Require CUDA double precision on the single requested logical device.',
    )


def check_amber_evidence(evidence, manifest, structures, axes):
    """Verify the provider reports belong to this admitted result."""
    field = 'amber_evidence'
    keys(evidence, {'models', 'parameter_inheritance'}, field)
    models = evidence['models']
    inherited = evidence['parameter_inheritance']
    keys(models, ROLES, field)
    keys(inherited, {'receptor', 'ligand'}, field)
    topology_hashes = manifest['input_sha256']
    state = manifest['chemical_state_index']
    carrier = None
    for role, model in models.items():
        _require(isinstance(model, Mapping), field, 'Supply the MolSysMT model report.')
        _check_force_groups(model, role)
        # The provider's amber_obc2_ace_model@1 wire digest uses default
        # JSON separators and the composed carrier axis in particle order.
        payload = [
            manifest['atom_maps']['complex']['n_source_atoms'],
            [int(i) for i in axes[role]],
        ]
        expected_map = sha256(json.dumps(payload).encode('utf-8')).hexdigest()
        _require(
            model.get('atom_map_sha256') == expected_map,
            field,
            f'The ordered {role} map must match the imported AMBER report.',
        )
        effective = model.get('effective')
        surface = (
            effective.get('surface_area_energy_kj_per_mol_nm2')
            if isinstance(effective, Mapping)
            else None
        )
        _require(
            model.get('schema') == 'molsysmt.amber_obc2_ace_model@1'
            and model.get('topology_sha256') == topology_hashes[role]
            and model.get('structure_indices') == structures
            and model.get('chemical_state_index') == state
            and is_sha256(model.get('carrier_sha256'))
            and is_sha256(model.get('system_sha256'))
            and isinstance(effective, Mapping)
            and effective.get('n_particles') == len(axes[role])
            and all(
                effective.get(key) == value for key, value in _AMBER_SETTINGS.items()
            )
            and type(surface) in (float, int)
            and isclose(
                surface, _ENDPOINT['surface_energy']['value'], rel_tol=0, abs_tol=1e-10
            ),
            field,
            f'Keep the effective OBC2/ACE settings and mapped source for {role}.',
        )
        if carrier is None:
            carrier = model['carrier_sha256']
        _require(
            model['carrier_sha256'] == carrier,
            field,
            'Use one mapped carrier inventory.',
        )
    for role, report in inherited.items():
        _require(
            isinstance(report, Mapping)
            and report.get('schema') == 'molsysmt.amber_parameter_inheritance@1'
            and report.get('inherited') is True
            and report.get('differences') == []
            and report.get('reference_topology_sha256') == topology_hashes['complex']
            and report.get('partner_topology_sha256') == topology_hashes[role]
            and report.get('carrier_sha256') == carrier
            and report.get('chemical_state_index') == state
            and isinstance(report.get('checked'), Mapping)
            and report['checked'].get('n_particles') == len(axes[role]),
            field,
            f'Retain the successful mapped parameter comparison for {role}.',
        )


def _system_terms(block, field):
    keys(block, {'unit', *_TERMS}, field)
    _require(
        text(block['unit']) and all(type(block[key]) in (int, float) for key in _TERMS),
        field,
        'Declare one molar energy unit and three finite numeric terms.',
    )
    try:
        quantity = puw.quantity([block[key] for key in _TERMS], block['unit'])
        mm, gbsa, total = (
            float(value) for value in puw.get_value(quantity, to_unit=_UNIT)
        )
    except MemoryError:
        raise
    except Exception as exc:
        raise ArgumentError(
            arg_name=field, reason='Supply energies convertible to kJ/mol.'
        ) from exc
    _require(
        all(isfinite(value) for value in (mm, gbsa, total))
        and isclose(mm + gbsa, total, rel_tol=1e-12, abs_tol=1e-8),
        field,
        'The finite MM and GBSA terms must reproduce the reported system total.',
    )
    return {'unit': _UNIT, 'mm': mm, 'gbsa': gbsa, 'total': total}


def _frame(row, index, state, *, saved):
    required = {'structure_index', 'chemical_state_index', 'systems'}
    if saved:
        required.update(('pose_ref', 'difference'))
    elif isinstance(row, dict) and 'pose_ref' in row:
        required.add('pose_ref')
    keys(row, required, 'frames')
    _require(
        type(row['structure_index']) is int
        and row['structure_index'] == index
        and type(row['chemical_state_index']) is int
        and row['chemical_state_index'] == state,
        'frames',
        f'Expected structure {index} in chemical state {state}.',
    )
    pose = row.get('pose_ref')
    if pose is not None:
        evidence_reference(pose, 'pose_ref')
    keys(row['systems'], ROLES, 'systems')
    systems = {
        role: _system_terms(row['systems'][role], f'frames[{index}].{role}')
        for role in ROLES
    }
    complex_terms, receptor, ligand = (systems[role] for role in ROLES)
    difference = {
        key: fsum((complex_terms[key], -receptor[key], -ligand[key])) for key in _TERMS
    }
    _require(
        isclose(
            difference['total'],
            fsum((difference['mm'], difference['gbsa'])),
            rel_tol=1e-12,
            abs_tol=3e-8,
        ),
        f'frames[{index}]',
        'The independently subtracted total must agree with the MM and GBSA differences.',
    )
    return {
        'structure_index': index,
        'chemical_state_index': state,
        'pose_ref': pose,
        'systems': systems,
        'difference': {'unit': _UNIT, **difference},
    }


def _checked_derived(block, expected, field):
    """Preserve stored values when replay differs only by floating-point roundoff."""
    if expected is None:
        _require(block is None, field, 'A single frame has no sample deviation.')
        return None
    keys(block, {'unit', *_TERMS}, field)
    _require(
        block['unit'] == _UNIT
        and all(
            type(block[k]) in (int, float)
            and abs(block[k]) <= float_info.max
            and isclose(block[k], expected[k], rel_tol=1e-15, abs_tol=1e-14)
            for k in _TERMS
        ),
        field,
        'Stored differences and statistics must agree with the per-system energies in kJ/mol.',
    )
    return block


def _record(
    record_id,
    preparation,
    structure_indices,
    frames,
    evaluator,
    population,
    *,
    producer_version,
    format_version,
    saved,
    amber_evidence=None,
):
    _require(
        text(record_id) and text(population),
        'record',
        'Identify the record and describe the source population of bound structures.',
    )
    _require(
        text(producer_version),
        'producer',
        'Retain the version of BindingMT that combined the energies.',
    )
    manifest = json_copy(preparation, 'preparation')
    maps = role_maps(manifest)
    structures = structure_axis(structure_indices)
    evaluator = json_copy(evaluator, 'evaluator')
    evaluator_fields = {'name', 'version', 'platform'}
    _require(
        (format_version == '0.1') == (amber_evidence is None),
        'amber_evidence',
        'Retain AMBER evidence for each evaluated result.',
    )
    if format_version == '0.3':
        evaluator_fields.update({'energy_query', 'requested', 'effective'})
    if saved or amber_evidence is None:
        evaluator_fields.add('energy_ref')
    keys(evaluator, evaluator_fields, 'evaluator')
    if 'energy_ref' in evaluator:
        evidence_reference(evaluator['energy_ref'], 'energy_ref')
    _require(
        all(text(evaluator[key]) for key in ('name', 'version', 'platform')),
        'evaluator',
        'Attribute the supplied energies to an evaluator, version and platform.',
    )
    frames = json_copy(frames, 'frames')
    _require(
        isinstance(frames, list) and len(frames) == len(structures),
        'frames',
        'Supply one completed energy row per requested structure.',
    )
    try:
        rows = [
            _frame(row, index, manifest['chemical_state_index'], saved=saved)
            for index, row in zip(structures, frames)
        ]
        differences = {key: [row['difference'][key] for row in rows] for key in _TERMS}
        average = {
            'unit': _UNIT,
            **{k: mean(values) for k, values in differences.items()},
        }
        deviation = None
        if len(rows) > 1:
            deviation = {
                'unit': _UNIT,
                **{k: stdev(values) for k, values in differences.items()},
            }
    except OverflowError as exc:
        raise ArgumentError(
            arg_name='frames', reason='The endpoint must have finite energy statistics.'
        ) from exc

    if amber_evidence is not None:
        amber_evidence = json_copy(amber_evidence, 'amber_evidence')
        _require(
            manifest['model_format'] == 'amber_prmtop',
            'amber_evidence',
            'Evaluated AMBER results require the three AMBER topologies.',
        )
        if format_version == '0.2':
            _require(
                evaluator['platform'] == _REFERENCE_PLATFORM,
                'platform',
                'The 0.2 evaluated AMBER profile uses Reference.',
            )
        else:
            _require(
                evaluator['name'] == 'MolSysMT / OpenMM'
                and evaluator['energy_query'] in _ENERGY_QUERIES,
                'evaluator',
                'Declare the MolSysMT / OpenMM energy query.',
            )
            check_platform_properties(
                evaluator['platform'], evaluator['requested'], evaluator['effective']
            )
        check_amber_evidence(
            amber_evidence,
            manifest,
            structures,
            {
                role: report['output_to_source_atom_indices']
                for role, report in maps.items()
            },
        )
        if format_version == '0.3':
            provider, separator, engine = evaluator['version'].partition(' / ')
            _require(
                text(provider)
                and separator
                and text(engine)
                and all(
                    isinstance(model.get('software'), Mapping)
                    and model['software'].get('openmm') == engine
                    for model in amber_evidence['models'].values()
                ),
                'evaluator',
                'The OpenMM version must match the three imported models.',
            )
        submitted = [
            {
                key: row[key]
                for key in ('structure_index', 'chemical_state_index', 'systems')
            }
            for row in rows
        ]
        evaluator['energy_ref'] = {
            'id': 'embedded_system_energies',
            'sha256': _digest({'frames': submitted}),
        }

    record = {
        'format': 'bindingmt.mm_gbsa_result',
        'format_version': format_version,
        'experimental': True,
        'record_id': record_id,
        'origin': 'reported_components'
        if amber_evidence is None
        else 'evaluated_amber',
        'producer': {'name': 'BindingMT', 'version': producer_version},
        'endpoint': _ENDPOINT,
        'preparation': manifest,
        'preparation_sha256': _digest(manifest),
        'population': population,
        'structure_indices': structures,
        'evaluator': evaluator,
        'frames': rows,
        'summary': {
            'n_structures': len(rows),
            'mean': average,
            'sample_standard_deviation': deviation,
            'weighting': 'uniform',
            'uncertainty_of_mean': 'unassessed',
        },
    }
    if amber_evidence is not None:
        record['amber_evidence'] = amber_evidence
    record['content_sha256'] = _digest(record)
    return record


@dataclass(frozen=True, init=False, repr=False)
class MMGBSAResult(_InterfaceRecordIO):
    """Detached experimental OBC2/ACE endpoint in kJ/mol, with equal frame weights."""

    _json: str

    @arg_digest(config='bindingmt._argdigest')
    def __init__(self, record, *, experimental=False):
        require_opt_in(experimental)
        record = json_copy(record, 'record')
        fields = {
            'format',
            'format_version',
            'experimental',
            'record_id',
            'origin',
            'producer',
            'endpoint',
            'preparation',
            'preparation_sha256',
            'population',
            'structure_indices',
            'evaluator',
            'frames',
            'summary',
            'content_sha256',
        }
        if record.get('format_version') in ('0.2', '0.3'):
            fields.add('amber_evidence')
        keys(record, fields, 'record')
        _require(
            record['format'] == 'bindingmt.mm_gbsa_result'
            and record['format_version'] in ('0.1', '0.2', '0.3')
            and record['content_sha256'] == _digest(record),
            'record',
            'Supply an intact MM/GBSA result with a supported version and content digest.',
        )
        keys(record['producer'], {'name', 'version'}, 'producer')
        expected = _record(
            record['record_id'],
            record['preparation'],
            record['structure_indices'],
            record['frames'],
            record['evaluator'],
            record['population'],
            producer_version=record['producer']['version'],
            format_version=record['format_version'],
            saved=True,
            amber_evidence=record.get('amber_evidence'),
        )
        for stored, rebuilt in zip(record['frames'], expected['frames']):
            rebuilt['difference'] = _checked_derived(
                stored['difference'], rebuilt['difference'], 'difference'
            )
        keys(record['summary'], expected['summary'], 'summary')
        for key in ('mean', 'sample_standard_deviation'):
            expected['summary'][key] = _checked_derived(
                record['summary'][key], expected['summary'][key], key
            )
        _require(
            _digest(expected) == record['content_sha256'],
            'record',
            'The stored profile, preparation digest, canonical units, differences and statistics '
            'must agree with the original per-system components.',
        )
        object.__setattr__(self, '_json', json.dumps(record, allow_nan=False))

    @classmethod
    @signal(tags=['api', 'free_energy', 'mm_gbsa'])
    @arg_digest(config='bindingmt._argdigest')
    def from_components(
        cls,
        preparation,
        *,
        structure_indices,
        frames,
        evaluator,
        population,
        experimental=False,
    ):
        """Combine reported energies of the complex, receptor and ligand for each bound structure.

        Each row identifies the structure, chemical state and optionally its source pose.
        Each system's block supplies its own unit, MM, combined GBSA and total energy.
        The preparation and evaluator identify who supplied the model and energy data.
        """
        require_opt_in(experimental)
        return cls._from_frames(
            preparation, structure_indices, frames, evaluator, population
        )

    @classmethod
    def _from_frames(
        cls,
        preparation,
        structure_indices,
        frames,
        evaluator,
        population,
        *,
        amber_evidence=None,
    ):
        """Build a result through the common arithmetic and record contract."""
        record = _record(
            str(uuid4()),
            preparation,
            structure_indices,
            frames,
            evaluator,
            population,
            producer_version=__version__,
            format_version='0.1' if amber_evidence is None else '0.3',
            saved=False,
            amber_evidence=amber_evidence,
        )
        result = cls.__new__(cls)
        object.__setattr__(result, '_json', json.dumps(record, allow_nan=False))
        return result

    @arg_digest(config='bindingmt._argdigest')
    def verify_inputs(self, complex_h5msm, *, topologies):
        """Verify relocated inputs, reimporting evaluated AMBER models without scoring.

        Evaluated results require the MolSysMT AMBER importer and its OpenMM
        dependencies for this check, including results recorded on CUDA.
        This check never creates a Context. Detached reading remains independent
        of the engine. Reported components retain their 0.1 input checks.
        """
        record = self.to_dict()
        if record['origin'] == 'evaluated_amber':
            admission, _, _, observed = admit_amber_models(
                complex_h5msm,
                topologies,
                record['preparation'],
                record['structure_indices'],
            )
            check_amber_evidence(
                observed,
                record['preparation'],
                record['structure_indices'],
                admission['carrier_atom_indices'],
            )
            for role in ROLES:
                stored = record['amber_evidence']['models'][role]
                actual = observed['models'][role]
                _require(
                    all(
                        stored[k] == actual[k]
                        for k in (
                            'atom_map_sha256',
                            'carrier_sha256',
                            'system_sha256',
                            'topology_sha256',
                            'forces',
                            'mm_groups',
                            'gbsa_group',
                        )
                    ),
                    'amber_evidence',
                    f'The reimported {role} model differs from the saved evidence.',
                )
            return admission
        return validate_mm_gbsa_preparation(
            complex_h5msm,
            topologies=topologies,
            preparation=record['preparation'],
            structure_indices=record['structure_indices'],
            experimental=True,
        )
