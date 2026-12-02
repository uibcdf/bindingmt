"""Evaluate the experimental three-model AMBER OBC2/ACE endpoint."""

from math import fsum, isclose, isfinite

import numpy as np
from argdigest import arg_digest

from bindingmt._private.interface_records import _require
from bindingmt._private.serialization import json_copy
from bindingmt._private.site_records import text
from bindingmt._private.smonitor import (
    CapabilityMismatchError,
    MMGBSAEvaluationError,
    MMGBSAInheritanceError,
    signal,
)
from bindingmt._pyunitwizard import pyunitwizard as puw

from ._preparation import ROLES, admit_preparation, require_opt_in
from ._result import _REFERENCE_PLATFORM, _UNIT, MMGBSAResult, check_amber_evidence

_MAP_DIRECTIONS = ('source_to_output_atom_indices', 'output_to_source_atom_indices')


def _role_energies(msm, carrier, imported, order, role):
    report = imported['report']
    force_names = {force['index']: force['name'] for force in report['forces']}
    gbsa_group = report['gbsa_group']
    mm_groups = report['mm_groups']
    _require(
        len(force_names) == len(report['forces'])
        and len(set(force_names.values())) == len(force_names)
        and len(force_names) == len(mm_groups) + 1
        and gbsa_group not in mm_groups
        and set(force_names) == {gbsa_group, *mm_groups},
        role,
        'The admitted AMBER model must expose distinct MM and GBSA force terms.',
    )
    context = msm.convert(
        imported['system'], to_form='openmm.Context', platform=_REFERENCE_PLATFORM
    )
    query = msm.molecular_mechanics.get_potential_energy
    axis = imported['atom_map']['output_to_source_atom_indices']
    for index in order:
        try:
            xyz = msm.get(
                carrier,
                element='atom',
                selection=axis,
                structure_indices=[index],
                coordinates=True,
            )
            msm.set(context, element='atom', coordinates=xyz)
            contributions = {
                name: puw.get_value(value, to_unit=_UNIT, value_type=float)
                for name, value in query(context, decomposition=True).items()
            }
            mm = fsum(contributions[force_names[group]] for group in mm_groups)
            gbsa = contributions[force_names[gbsa_group]]
            total = puw.get_value(query(context), to_unit=_UNIT, value_type=float)
            _require(
                set(contributions) == set(force_names.values())
                and all(isfinite(value) for value in (mm, gbsa, total))
                and isclose(fsum((mm, gbsa)), total, rel_tol=1e-12, abs_tol=1e-8),
                role,
                'The finite MM and GBSA terms must reproduce the reported system total.',
            )
        except (ImportError, MemoryError, OSError):
            raise
        except Exception as exc:
            raise MMGBSAEvaluationError(role=role, structure_index=index) from exc
        yield {'unit': _UNIT, 'mm': mm, 'gbsa': gbsa, 'total': total}


@signal(tags=['api', 'free_energy', 'mm_gbsa'])
@arg_digest(config='bindingmt._argdigest')
def estimate_mm_gbsa(
    complex_h5msm,
    *,
    topologies,
    preparation,
    structure_indices,
    population='Supplied bound structures',
    experimental=False,
    skip_digestion=False,
):
    """Evaluate ordered bound structures with the experimental AMBER endpoint.

    Supply one H5MSM with a known fixed chemical state, three dry AMBER
    topology paths keyed by complex, receptor and ligand, and a
    bindingmt.mm_gbsa_preparation manifest. Describe the bound structures
    in population and opt in with experimental=True.

    MolSysMT checks model inheritance before any energy evaluation. A
    failed comparison raises MMGBSAInheritanceError with the provider
    report. Energies use the OpenMM Reference platform and the OBC2/ACE
    profile. The detached MMGBSAResult preserves the reported model and
    inheritance evidence and per-structure energies in kJ/mol.
    """
    import molsysmt as msm

    require_opt_in(experimental)
    _require(text(population), 'population', 'Describe the supplied bound structures.')
    manifest = json_copy(preparation, 'preparation')
    _require(
        manifest.get('model_format') == 'amber_prmtop',
        'preparation',
        'This operation requires three prepared AMBER .prmtop files.',
    )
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
    state = admission['chemical_state_index']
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
        if reports[role]['inherited'] is False:
            raise MMGBSAInheritanceError(role=role, report=reports[role])
    amber_evidence = {
        'models': {role: imported['report'] for role, imported in models.items()},
        'parameter_inheritance': reports,
    }
    check_amber_evidence(
        amber_evidence, manifest, order, admission['carrier_atom_indices']
    )
    versions = {
        report['software']['openmm'] for report in amber_evidence['models'].values()
    }
    _require(
        len(versions) == 1, 'amber_evidence', 'Use one OpenMM version for all roles.'
    )
    (openmm_version,) = versions
    frames = [
        {'structure_index': index, 'chemical_state_index': state, 'systems': {}}
        for index in order
    ]
    for role in ROLES:
        energies = _role_energies(msm, carrier, models[role], order, role)
        for frame, energy in zip(frames, energies, strict=True):
            frame['systems'][role] = energy
    return MMGBSAResult._from_frames(
        manifest,
        order,
        frames,
        {
            'name': 'MolSysMT / OpenMM',
            'version': f'{msm.__version__} / {openmm_version}',
            'platform': _REFERENCE_PLATFORM,
        },
        population,
        amber_evidence=amber_evidence,
    )
