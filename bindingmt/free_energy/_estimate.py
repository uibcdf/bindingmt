"""Evaluate the experimental three-model AMBER OBC2/ACE endpoint."""

from math import fsum, isclose, isfinite
from numbers import Integral

from argdigest import arg_digest

from bindingmt._private.interface_records import _require
from bindingmt._private.serialization import json_copy
from bindingmt._private.site_records import text
from bindingmt._private.smonitor import (
    MMGBSAEvaluationError,
    signal,
)
from bindingmt._pyunitwizard import pyunitwizard as puw

from ._preparation import ROLES, admit_amber_models, require_opt_in
from ._result import (
    _ENERGY_QUERIES,
    _REFERENCE_PLATFORM,
    _UNIT,
    MMGBSAResult,
    check_amber_evidence,
    check_platform_properties,
)


def _execution_options(platform, device_index, energy_query):
    _require(
        energy_query in _ENERGY_QUERIES,
        'energy_query',
        'Use grouped or decomposed energy queries.',
    )
    _require(
        platform in (_REFERENCE_PLATFORM, 'CUDA'), 'platform', 'Use Reference or CUDA.'
    )
    if platform == _REFERENCE_PLATFORM:
        _require(
            device_index is None, 'device_index', 'Reference takes no device index.'
        )
        return {}
    _require(
        isinstance(device_index, Integral)
        and not isinstance(device_index, bool)
        and device_index >= 0,
        'device_index',
        'Select one visible CUDA device by its nonnegative logical index.',
    )
    return {'Precision': 'double', 'DeviceIndex': str(int(device_index))}


def _context(msm, model, evaluator):
    platform = evaluator['platform']
    requested = evaluator['requested']
    options = {'platform_properties': requested.copy()} if requested else {}
    context = msm.convert(model, to_form='openmm.Context', platform=platform, **options)
    actual = context.getPlatform()
    _require(
        actual.getName() == platform,
        'platform',
        'OpenMM must use the requested platform.',
    )
    effective = {}
    if platform == 'CUDA':
        effective = {
            name: actual.getPropertyValue(context, name)
            for name in ('Precision', 'DeviceIndex', 'DeviceName')
        }
    check_platform_properties(platform, requested, effective)
    _require(
        evaluator.setdefault('effective', effective) == effective,
        'platform',
        'Use the same execution properties for all three roles.',
    )
    return context


def _energy(quantity):
    return puw.get_value(quantity, to_unit=_UNIT, value_type=float)


def _role_energies(msm, carrier, imported, order, role, evaluator):
    report = imported['report']
    force_names = {force['index']: force['name'] for force in report['forces']}
    gbsa_group = report['gbsa_group']
    mm_groups = report['mm_groups']
    context = _context(msm, imported['system'], evaluator)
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
            if evaluator['energy_query'] == 'grouped':
                mm = _energy(query(context, force_groups=mm_groups))
                gbsa = _energy(query(context, force_groups=[gbsa_group]))
            else:
                contributions = {
                    name: _energy(value)
                    for name, value in query(context, decomposition=True).items()
                }
                _require(
                    set(contributions) == set(force_names.values()),
                    role,
                    'The decomposed terms must match the imported force inventory.',
                )
                mm = fsum(contributions[force_names[group]] for group in mm_groups)
                gbsa = contributions[force_names[gbsa_group]]
            total = _energy(query(context))
            _require(
                all(isfinite(value) for value in (mm, gbsa, total))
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
    platform='Reference',
    device_index=None,
    energy_query='grouped',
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
    report. Use platform='Reference' (default) or platform='CUDA' with
    a visible logical device_index for double precision. The grouped
    query reads MM and OBC2/ACE separately. Use energy_query='decomposed'
    to repeat the original per-force reduction. Both check an independent
    total. The detached result preserves the execution settings, model
    and inheritance evidence and per-structure energies in kJ/mol.
    """
    import molsysmt as msm

    require_opt_in(experimental)
    requested = _execution_options(platform, device_index, energy_query)
    _require(text(population), 'population', 'Describe the supplied bound structures.')
    manifest = json_copy(preparation, 'preparation')
    _require(
        manifest.get('model_format') == 'amber_prmtop',
        'preparation',
        'This operation requires three prepared AMBER .prmtop files.',
    )
    admission, carrier, models, amber_evidence = admit_amber_models(
        complex_h5msm, topologies, manifest, structure_indices
    )
    order = admission['structure_indices']
    state = admission['chemical_state_index']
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
    evaluator = {
        'name': 'MolSysMT / OpenMM',
        'version': f'{msm.__version__} / {openmm_version}',
        'platform': platform,
        'energy_query': energy_query,
        'requested': requested,
    }
    frames = [
        {'structure_index': index, 'chemical_state_index': state, 'systems': {}}
        for index in order
    ]
    for role in ROLES:
        energies = _role_energies(msm, carrier, models[role], order, role, evaluator)
        for frame, energy in zip(frames, energies, strict=True):
            frame['systems'][role] = energy
    return MMGBSAResult._from_frames(
        manifest,
        order,
        frames,
        evaluator,
        population,
        amber_evidence=amber_evidence,
    )
