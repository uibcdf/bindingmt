"""Bind a fixed-state coordinate carrier and three prepared models to their roles."""

from numbers import Integral
from pathlib import Path

import numpy as np
from argdigest import arg_digest

from bindingmt._private.h5bdm_io import _digest as is_sha256
from bindingmt._private.h5bdm_io import check_h5msm
from bindingmt._private.interface_records import _digest, _require
from bindingmt._private.serialization import json_copy
from bindingmt._private.site_carrier import file_sha256
from bindingmt._private.site_records import keys, text
from bindingmt._private.smonitor import (
    CapabilityMismatchError,
    MMGBSAInheritanceError,
    signal,
)
from bindingmt._pyunitwizard import pyunitwizard as puw

_MAP_DIRECTIONS = ('source_to_output_atom_indices', 'output_to_source_atom_indices')
ROLES = ('complex', 'receptor', 'ligand')


def require_opt_in(experimental):
    _require(experimental is True, 'experimental', 'Opt in with experimental=True.')


def structure_axis(indices):
    _require(
        isinstance(indices, (list, tuple, range, np.ndarray))
        and (not isinstance(indices, np.ndarray) or indices.ndim == 1),
        'structure_indices',
        'Supply an ordered one-dimensional structure selection.',
    )
    _require(
        len(indices) > 0
        and all(
            isinstance(i, Integral) and not isinstance(i, bool) and i >= 0
            for i in indices
        )
        and len(set(indices)) == len(indices),
        'structure_indices',
        'Supply distinct nonnegative structure indices in the requested order.',
    )
    return [int(i) for i in indices]


def evidence_reference(ref, field):
    keys(ref, {'id', 'sha256'}, field)
    _require(
        text(ref['id']) and is_sha256(ref['sha256']),
        field,
        'Identify the evidence and supply its SHA-256.',
    )


def role_maps(preparation):
    """Check the binding partition using MolSysMT's composition of the saved maps."""
    import molsysmt as msm

    keys(
        preparation,
        {
            'format',
            'format_version',
            'endpoint_profile',
            'model_format',
            'input_sha256',
            'chemical_state_index',
            'atom_maps',
            'evidence_refs',
        },
        'preparation',
    )
    _require(
        preparation['format'] == 'bindingmt.mm_gbsa_preparation'
        and preparation['format_version'] == '0.1'
        and preparation['endpoint_profile'] == 'bindingmt.mm_gbsa.obc2_ace@1'
        and preparation['model_format'] in ('amber_prmtop', 'openmm_system_xml'),
        'preparation',
        'Declare the OBC2/ACE endpoint profile and model file format in preparation 0.1.',
    )
    state = preparation['chemical_state_index']
    _require(
        type(state) is int and state >= 0,
        'chemical_state_index',
        'Declare one known chemical state on the carrier.',
    )
    digests = preparation['input_sha256']
    keys(digests, {'carrier', *ROLES}, 'input_sha256')
    _require(
        all(is_sha256(value) for value in digests.values()),
        'input_sha256',
        'Supply the SHA-256 of each of the four input files.',
    )
    refs = preparation['evidence_refs']
    keys(refs, {'chemical_state', 'parameterization', 'model'}, 'evidence_refs')
    for name, ref in refs.items():
        evidence_reference(ref, name)

    maps = preparation['atom_maps']
    keys(maps, ROLES, 'atom_maps')
    _require(
        all(
            isinstance(report, dict) and report.get('schema') == 'molsysmt.atom_map@1'
            for report in maps.values()
        ),
        'atom_maps',
        'Keep the three original JSON MolSysMT atom-map reports.',
    )
    composed_maps = {}
    for role in ROLES:
        chain = (
            [maps['complex']] if role == 'complex' else [maps['complex'], maps[role]]
        )
        composed = msm.element.atom.compose_atom_maps(chain)
        indices = composed['output_to_source_atom_indices']
        _require(
            len(indices) > 0 and min(indices) >= 0,
            'atom_maps',
            f'Every {role} particle needs a corresponding prepared carrier atom.',
        )
        composed_maps[role] = composed
    complex_axis, receptor, ligand = (
        set(composed_maps[role]['output_to_source_atom_indices']) for role in ROLES
    )
    _require(
        receptor.isdisjoint(ligand) and receptor | ligand == complex_axis,
        'atom_maps',
        'Receptor and ligand must partition the complete complex.',
    )
    return composed_maps


@signal(tags=['api', 'free_energy', 'preparation'])
@arg_digest(config='bindingmt._argdigest')
def validate_mm_gbsa_preparation(
    complex_h5msm, *, topologies, preparation, structure_indices, experimental=False
):
    """Verify relocated file identities, the binding partition and fixed-state coordinates.

    Supply paths keyed by complex, receptor and ligand, and a JSON preparation
    manifest. The returned atom indices refer to the H5MSM axis in each model's
    particle order. Parameter and chemistry reports retain their producer's authority.
    """
    require_opt_in(experimental)
    manifest = json_copy(preparation, 'preparation')
    admission, _, _ = admit_preparation(
        complex_h5msm, topologies, manifest, structure_indices
    )
    return admission


def admit_preparation(complex_h5msm, topologies, manifest, structure_indices):
    import molsysmt as msm

    maps = role_maps(manifest)
    axes = {
        role: mapping['output_to_source_atom_indices'].tolist()
        for role, mapping in maps.items()
    }
    structures = structure_axis(structure_indices)
    keys(topologies, ROLES, 'topologies')
    paths = {'carrier': complex_h5msm, **topologies}
    for role, path in paths.items():
        _require(isinstance(path, (str, Path)), role, 'Supply a local file path.')
        _require(
            file_sha256(Path(path)) == manifest['input_sha256'][role],
            role,
            f'The {role} file differs from the preparation SHA-256.',
        )

    check_h5msm(complex_h5msm)
    system = msm.h5msm.read(str(complex_h5msm))
    n_atoms, n_structures, n_states = msm.get(
        system, n_atoms=True, n_structures=True, n_chemical_states=True
    )
    state = manifest['chemical_state_index']
    _require(
        n_atoms == manifest['atom_maps']['complex']['n_source_atoms']
        and max(structures) < n_structures
        and state < n_states,
        'preparation',
        'Binding axes must belong to the supplied carrier.',
    )
    states = msm.get(
        system, structure_indices=structures, structure_chemical_state_index=True
    )
    _require(
        list(states) == [state] * len(structures),
        'chemical_state_index',
        'All selected structures must carry the declared chemical state.',
    )
    for index in structures:
        coordinates = msm.get(
            system,
            element='atom',
            selection=axes['complex'],
            structure_indices=[index],
            coordinates=True,
        )
        _require(
            coordinates is not None,
            'coordinates',
            f'Missing coordinates for structure {index}.',
        )
        values = np.asarray(puw.get_value(coordinates, to_unit='nm'))
        _require(
            values.shape == (1, len(axes['complex']), 3) and np.isfinite(values).all(),
            'coordinates',
            f'Structure {index} needs finite positions for every complex particle.',
        )
    _require(
        file_sha256(complex_h5msm) == manifest['input_sha256']['carrier'],
        'carrier',
        'The carrier changed during validation.',
    )
    admission = {
        'preparation_sha256': _digest(manifest),
        'structure_indices': structures,
        'chemical_state_index': state,
        'carrier_atom_indices': axes,
    }
    return admission, system, maps


def admit_amber_models(complex_h5msm, topologies, manifest, structure_indices):
    """Bind the original three mapped AMBER models before evaluation or verification."""
    import molsysmt as msm

    mechanics = msm.molecular_mechanics
    importer = getattr(mechanics, 'import_amber_model', None)
    compare = getattr(mechanics, 'compare_amber_parameter_inheritance', None)
    if not callable(importer) or not callable(compare):
        raise CapabilityMismatchError(
            engine='MolSysMT',
            capability='mapped AMBER import and parameter inheritance',
        )
    admission, carrier, maps = admit_preparation(
        complex_h5msm, topologies, manifest, structure_indices
    )
    order = admission['structure_indices']
    models = {
        role: importer(carrier, topologies[role], maps[role], structure_indices=order)
        for role in ROLES
    }
    for role, imported in models.items():
        _require(
            all(
                np.array_equal(imported['atom_map'][key], maps[role][key])
                for key in _MAP_DIRECTIONS
            ),
            role,
            'MolSysMT must return the requested carrier-to-model map.',
        )
    reports = {}
    for role in ('receptor', 'ligand'):
        reports[role] = compare(models['complex'], models[role])
        if reports[role]['inherited'] is not True:
            raise MMGBSAInheritanceError(role=role, report=reports[role])
    amber_evidence = {
        'models': {role: imported['report'] for role, imported in models.items()},
        'parameter_inheritance': reports,
    }
    return admission, carrier, models, amber_evidence
