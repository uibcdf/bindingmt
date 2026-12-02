"""Single-trajectory MM/GBSA arithmetic on attributed component energies."""

import json
from dataclasses import dataclass
from math import fsum, isclose, isfinite
from statistics import mean, stdev
from sys import float_info
from uuid import uuid4

from argdigest import arg_digest

from bindingmt._private.interface_records import _digest, _InterfaceRecordIO, _require
from bindingmt._private.serialization import json_copy
from bindingmt._private.site_records import keys, text
from bindingmt._private.smonitor import ArgumentError, signal
from bindingmt._pyunitwizard import pyunitwizard as puw
from bindingmt._version import __version__

from ._preparation import (
    ROLES,
    evidence_reference,
    require_opt_in,
    role_axes,
    structure_axis,
    validate_mm_gbsa_preparation,
)

_UNIT = 'kJ/mol'
_TERMS = ('mm', 'gbsa', 'total')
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
    saved,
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
    role_axes(manifest)
    structures = structure_axis(structure_indices)
    evaluator = json_copy(evaluator, 'evaluator')
    keys(evaluator, {'name', 'version', 'platform', 'energy_ref'}, 'evaluator')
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

    record = {
        'format': 'bindingmt.mm_gbsa_result',
        'format_version': '0.1',
        'experimental': True,
        'record_id': record_id,
        'origin': 'reported_components',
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
        keys(
            record,
            {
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
            },
            'record',
        )
        _require(
            record['format'] == 'bindingmt.mm_gbsa_result'
            and record['format_version'] == '0.1'
            and record['content_sha256'] == _digest(record),
            'record',
            'Supply an intact MM/GBSA result 0.1 with its content digest.',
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
            saved=True,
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
        record = _record(
            str(uuid4()),
            preparation,
            structure_indices,
            frames,
            evaluator,
            population,
            producer_version=__version__,
            saved=False,
        )
        result = cls.__new__(cls)
        object.__setattr__(result, '_json', json.dumps(record, allow_nan=False))
        return result

    @arg_digest(config='bindingmt._argdigest')
    def verify_inputs(self, complex_h5msm, *, topologies):
        """Verify the four relocated inputs and selected carrier frames against this record."""
        record = self.to_dict()
        return validate_mm_gbsa_preparation(
            complex_h5msm,
            topologies=topologies,
            preparation=record['preparation'],
            structure_indices=record['structure_indices'],
            experimental=True,
        )
