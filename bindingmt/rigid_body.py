"""Local, deterministic rigid-body proposals for an existing protein interface."""

from numbers import Real

import numpy as np
import pyunitwizard as puw
from argdigest import arg_digest

from bindingmt._private.interface_context import _geometry_digest
from bindingmt._private.interface_records import _require
from bindingmt._private.serialization import json_copy
from bindingmt._private.smonitor import ArgumentError, signal
from bindingmt.core.search_domain import (
    _ensure_length_quantity_1d,
    _ensure_scalar_length_quantity,
)
from bindingmt.template_complex import _finite_positions

_CENTER = 'mobile_heavy_centroid'
_PEAK_TOLERANCE_NM = 1e-12


def _length(value, field):
    quantity = _ensure_scalar_length_quantity(value, field)
    size = float(puw.get_value(quantity, to_unit='nm'))
    _require(size >= 0, field, 'Use a nonnegative length.')
    return size


def _angle(value):
    try:
        angle = puw.ensure_quantity(value, dimensionality={}, standardized=False)
        if not (puw.has_unit(angle, 'degrees') or puw.has_unit(angle, 'radians')):
            raise ValueError
        magnitude = np.asarray(puw.get_value(angle))
        if magnitude.shape != () or magnitude.dtype.kind not in 'iuf':
            raise ValueError
        radians = float(puw.get_value(angle, to_unit='radians'))
    except (MemoryError, OSError):
        raise
    except Exception as exc:
        raise ArgumentError(
            arg_name='max_rotation',
            reason='Supply a scalar with explicit degree or radian units.',
        ) from exc
    _require(
        0 <= radians <= np.pi, 'max_rotation', 'Use an angle from zero to half a turn.'
    )
    return radians


def _center(value):
    if isinstance(value, str) and value == _CENTER:
        return None
    quantity = _ensure_length_quantity_1d(value, 'rotation_center')
    return puw.get_value(quantity, to_unit='nm').tolist()


def _prepare(msm, system, report):
    """Resolve original molecular axes once. Return a stop state for unsuitable inputs."""
    if (
        system.topology is None
        or system.structures is None
        or system.structures.coordinates is None
    ):
        return 'unevaluated', 'missing_geometry'
    if system.chemical_states is None:
        return 'unevaluated', 'missing_chemical_state'
    counts = msm.get(
        system,
        n_atoms=True,
        n_groups=True,
        n_chains=True,
        n_structures=True,
        n_chemical_states=True,
        output_type='dictionary',
    )
    if counts['n_structures'] != 1 or counts['n_chemical_states'] != 1:
        return 'unsupported', 'requires_single_structure_and_state'
    if counts['n_chains'] != 2:
        return 'unsupported', 'requires_two_chains'
    state = msm.get(system, structure_indices=[0], structure_chemical_state_index=True)
    if state is None or list(state) != [0]:
        return 'unevaluated', 'missing_chemical_state'
    report['chemical_state_index'] = 0
    if not _finite_positions(msm, system):
        return 'unevaluated', 'nonfinite_coordinates'
    if set(msm.get(system, element='group', group_type=True)) != {'amino acid'}:
        return 'unsupported', 'requires_protein_chains'
    for key in ('atom', 'group', 'chain'):
        report[key + '_map'] = list(range(counts['n_' + key + 's']))
    labels = msm.get(system, element='chain', chain_id=True)
    for role in ('fixed', 'mobile'):
        index = report[role + '_chain_index']
        selection = f'chain_index == {index}'
        atoms = list(map(int, msm.select(system, selection=selection)))
        heavy = list(
            map(
                int,
                msm.select(
                    system, selection=selection + ' and not atom_type in ["H","D","T"]'
                ),
            )
        )
        groups = list(
            map(int, msm.select(system, element='group', selection=selection))
        )
        if not heavy or not groups:
            return 'unsupported', 'empty_protein_partner'
        report['occurrences'].append(
            dict(
                role=role,
                copy_id=f'copy-{index}',
                chain_index=index,
                chain_id=str(labels[index]),
                atom_indices=atoms,
                group_indices=groups,
                heavy_atom_indices=heavy,
            )
        )
    fixed, mobile = report['occurrences']
    if sorted(fixed['atom_indices'] + mobile['atom_indices']) != report['atom_map']:
        return 'unsupported', 'incomplete_chain_assignment'
    bonds = msm.get(
        system,
        element='atom',
        bonded_atom_pairs=True,
        chemical_state='structure',
        structure_indices=[0],
    )
    if bonds is None:
        return 'unevaluated', 'missing_connectivity'
    fixed_atoms = set(fixed['atom_indices'])
    if any((i in fixed_atoms) != (j in fixed_atoms) for i, j in bonds):
        return 'unsupported', 'interchain_bond'
    report['dense_pairs'] = len(fixed['heavy_atom_indices']) * len(
        mobile['heavy_atom_indices']
    )
    if report['dense_pairs'] > report['max_dense_pairs']:
        return 'unevaluated', 'max_dense_pairs_exceeded'
    if report['rotation_center_nm'] is None:
        center = msm.structure.get_center(
            system,
            selection=mobile['heavy_atom_indices'],
            structure_indices=[0],
            parallel=False,
            num_threads=1,
        )
        report['rotation_center_nm'] = puw.get_value(center, to_unit='nm')[
            0, 0
        ].tolist()
    return None


def _measure(msm, system, report):
    a, b = [row['heavy_atom_indices'] for row in report['occurrences']]
    steric = msm.structure.get_steric_overlaps(
        system,
        a,
        b,
        structure_index=0,
        overlap_threshold=puw.quantity(report['overlap_threshold_nm'], 'nm'),
        include_hydrogens=False,
        exclude_bonded_within=3,
        pbc=False,
        max_witnesses=0,
    )
    _require(
        steric['selection'] == a and steric['selection_2'] == b,
        'molecular_system',
        'Steric assessment changed the submitted axes.',
    )
    measurement = {
        key: steric[key]
        for key in (
            'schema',
            'method',
            'structure_index',
            'chemical_state_index',
            'radius_definition',
            'radii_nm_by_element',
            'comparison',
            'comparison_tolerance_nm',
            'overlap_threshold_nm',
            'status',
            'n_overlaps',
            'n_overlapping_group_pairs',
            'max_overlap_nm',
            'n_pairs_evaluated',
            'n_pairs_unassessed',
            'n_pairs_unassessed_by_reason',
            'n_pairs_excluded',
            'n_pairs_excluded_by_reason',
            'unassessed_atom_indices',
            'unassessed_reasons',
            'overlapping_group_indices',
        )
    }
    if (
        steric['status'] != 'evaluated'
        or steric['n_pairs_evaluated'] != report['dense_pairs']
    ):
        measurement['status'] = 'partial'
        return measurement
    (pairs,) = msm.structure.get_contacts(
        system,
        selection=a,
        selection_2=b,
        structure_indices=[0],
        threshold=puw.quantity(report['cutoff_nm'], 'nm'),
        output_type='pairs',
        output_indices='group',
        pbc=False,
        cell_list=False,
        use_gpu=False,
        parallel=False,
        num_threads=1,
    )
    measurement['group_pairs'] = [
        list(pair) for pair in sorted({(int(i), int(j)) for i, j in pairs})
    ]
    return measurement


def _incomplete(measurement):
    if measurement['n_pairs_unassessed_by_reason']['unsupported_radius']:
        return dict(status='unsupported', stop_reason='unsupported_radius')
    return dict(status='unevaluated', stop_reason='incomplete_steric_assessment')


def _grid(distance, angle):
    # Every trial starts from the input. A prefix tries both signs per operation.
    for scale in (1.0, 0.5):
        for axis in np.eye(3):
            for sign in (1, -1):
                if distance:
                    yield axis, sign * scale * distance, 0.0
            for sign in (1, -1):
                if angle and not (sign == -1 and scale * angle == np.pi):
                    yield axis, 0.0, sign * scale * angle


def _pose(msm, source, report, step):
    axis, distance, angle = step
    atoms = report['occurrences'][1]['atom_indices']
    center = report['rotation_center_nm']
    translation = axis * distance
    matrix = np.eye(3)
    pose = msm.copy(source)
    if angle:
        matrix = msm.structure.get_rotation_matrix_from_axis_angle(
            axis, puw.quantity(angle, 'radian')
        )
        msm.structure.rotate(
            pose,
            selection=atoms,
            rotation=matrix,
            rotation_center=puw.quantity(np.array([[center]]), 'nm'),
            in_place=True,
        )
    else:
        msm.structure.translate(
            pose,
            selection=atoms,
            translation=puw.quantity(translation[None, None, :], 'nm'),
            in_place=True,
        )
    transform = dict(
        rotation=matrix.tolist(),
        rotation_center=center,
        translation=translation.tolist(),
        length_unit='nm',
        axis=axis.tolist(),
        angle_rad=angle,
    )
    return pose, transform


def _check_motion(msm, source, pose, occurrences, transform):
    """Check the provider's result on original indices before using a score."""
    before, after = (
        puw.get_value(msm.get(system, coordinates=True), to_unit='nm')[0]
        for system in (source, pose)
    )
    _check_coordinates(before, after, occurrences, transform)


def _check_coordinates(before, after, occurrences, transform):
    fixed, mobile = (row['atom_indices'] for row in occurrences)
    center = transform['rotation_center']
    rotation = np.asarray(transform['rotation'])
    expected = (
        (before[mobile] - center) @ rotation.T + center + transform['translation']
    )
    _require(
        np.array_equal(before[fixed], after[fixed])
        and np.allclose(rotation.T @ rotation, np.eye(3), rtol=0, atol=1e-12)
        and abs(np.linalg.det(rotation) - 1) <= 1e-12
        and np.allclose(expected, after[mobile], rtol=0, atol=1e-10),
        'molecular_system',
        'The provider did not preserve the fixed chain or replay the rigid motion.',
    )


def _evaluate(contacts, report, original_pairs):
    baseline = report['baseline']
    retained = len(original_pairs.intersection(map(tuple, contacts['group_pairs'])))
    retention = dict(
        numerator=retained,
        denominator=len(original_pairs),
        value=retained / len(original_pairs),
    )
    delta = contacts['max_overlap_nm'] - baseline['max_overlap_nm']
    if retention['value'] < report['min_contact_retention']:
        reason = 'insufficient_retention'
    elif delta > _PEAK_TOLERANCE_NM:
        reason = 'peak_increased'
    elif contacts['n_overlaps'] > baseline['n_overlaps'] or (
        contacts['n_overlaps'] == baseline['n_overlaps']
        and delta >= -_PEAK_TOLERANCE_NM
    ):
        reason = 'no_improvement'
    else:
        reason = None
    return retention, reason


def _search(msm, source, report, steps):
    baseline = report['baseline']
    original_pairs = set(map(tuple, baseline['group_pairs']))
    best = []
    for attempt, step in enumerate(steps[: report['max_attempts']], start=1):
        pose, transform = _pose(msm, source, report, step)
        _check_motion(msm, source, pose, report['occurrences'], transform)
        contacts = _measure(msm, pose, report)
        report['attempts'] = attempt
        trial = dict(
            attempt=attempt,
            transform=transform,
            n_overlaps=contacts['n_overlaps'],
            max_overlap_nm=contacts['max_overlap_nm'],
        )
        report['trials'].append(trial)
        if contacts['status'] != 'evaluated':
            report.update(_incomplete(contacts))
            trial.update(reason=report['stop_reason'], contacts=contacts)
            return []
        retention, reason = _evaluate(contacts, report, original_pairs)
        trial.update(retention=retention, reason=reason, improved=reason is None)
        if reason is not None:
            continue
        rank = (
            contacts['n_overlaps'],
            contacts['max_overlap_nm'],
            -retention['numerator'],
            attempt,
        )
        row = dict(
            attempt=attempt,
            transform=transform,
            contacts=contacts,
            retention=retention,
            improved=True,
        )
        best.append((rank, row, pose))
        best.sort(key=lambda item: item[0])
        del best[report['max_candidates'] :]
    complete = report['attempts'] == report['search_size']
    report.update(
        search_complete=complete,
        budget_exhausted=not complete,
        stop_reason='grid_complete' if complete else 'max_attempts',
        improvement_found=True if best else False if complete else None,
    )
    report['candidates'] = [row for _, row, _ in best]
    for _, row, pose in best:
        row['geometry_sha256_nm_float64'] = _geometry_digest(
            msm, pose, report['atom_map'], 0
        )
    return [pose for _, _, pose in best]


@signal(tags=['api', 'interface', 'refinement'])
@arg_digest(config='bindingmt._argdigest')
def sample_rigid_body_poses(
    molecular_system,
    *,
    source_id,
    fixed_chain_index,
    mobile_chain_index,
    max_translation,
    max_rotation,
    rotation_center,
    min_contact_retention,
    move_existing=False,
    cutoff='0.5 nm',
    overlap_threshold='0.04 nm',
    max_attempts=12,
    max_candidates=3,
    max_dense_pairs=65536,
    return_report=True,
):
    """Sample bounded local alternatives on two whole, unwrapped protein chains.

    Name distinct original chain indices, explicit lengths and degrees or radians,
    a length vector or 'mobile_heavy_centroid', and a retention fraction in (0,1].
    Supply a single native Cartesian MolSys with one state and no covalent link
    between chains. The caller owns chemical preparation and chain assignments.

    Only move_existing=True authorizes motion. A finite grid tries signed
    translations and rotations about the Cartesian axes at full and half limits.
    Score heavy atoms, moving the complete mobile chain including H. Return only
    copies retaining enough original residue contacts, reducing overlap count or
    breaking a tie with a smaller peak, with no peak increase beyond 1e-12 nm.

    The default result holds molecular_systems and a detached JSON report.
    return_report=False returns only the list of proposals. The unchanged input
    has its own baseline measurement. No candidate is admitted automatically.
    """
    import molsysmt as msm

    from bindingmt import __version__

    _require(
        msm.get_form(molecular_system) == 'molsysmt.MolSys',
        'molecular_system',
        'Supply a native MolSys.',
    )
    _require(
        isinstance(source_id, str) and source_id.strip(),
        'source_id',
        'Identify the original pose.',
    )
    _require(
        {fixed_chain_index, mobile_chain_index} == {0, 1},
        'mobile_chain_index',
        'Assign distinct chain indices 0 and 1.',
    )
    _require(
        isinstance(min_contact_retention, Real)
        and not isinstance(min_contact_retention, bool)
        and 0 < min_contact_retention <= 1,
        'min_contact_retention',
        'Use a fraction in (0, 1].',
    )
    distance = _length(max_translation, 'max_translation')
    angle = _angle(max_rotation)
    center = _center(rotation_center)
    steps = list(_grid(distance, angle))
    report = dict(
        schema_version='0.1',
        method='bindingmt.local_rigid_axes@1',
        software=dict(bindingmt=__version__, molsysmt=msm.__version__),
        source_id=source_id,
        fixed_chain_index=fixed_chain_index,
        mobile_chain_index=mobile_chain_index,
        move_existing=move_existing,
        max_translation_nm=distance,
        max_rotation_rad=angle,
        rotation_center_convention=_CENTER if center is None else 'explicit',
        rotation_center_nm=center,
        cutoff_nm=_length(cutoff, 'cutoff'),
        overlap_threshold_nm=_length(overlap_threshold, 'overlap_threshold'),
        min_contact_retention=float(min_contact_retention),
        max_dense_pairs=max_dense_pairs,
        max_attempts=max_attempts,
        max_candidates=max_candidates,
        search_size=len(steps),
        grid='xyz_each_positive_negative_translation_then_rotation_full_then_half',
        transform_convention="X' = (X - c) @ R.T + c + t",
        score_definition=dict(
            retention='original fixed-to-mobile group pairs still present / original pairs',
            required='retention >= minimum and peak increase <= tolerance',
            improvement='fewer overlaps or equal count and peak decrease > tolerance',
        ),
        limitations=[
            'Finite frame-dependent Cartesian grid without combined moves.',
            'Translation bounds apply at the rotation center.',
            'Heavy-atom geometry only. Recompute downstream evidence per copy.',
            'No energy, minimization or admission decision.',
        ],
        ranking=['n_overlaps', 'max_overlap_nm', '-retained_contacts', 'attempt'],
        peak_tolerance_nm=_PEAK_TOLERANCE_NM,
        structure_index=0,
        pbc=False,
        sterics='molsysmt.structure.get_steric_overlaps',
        radius_definition='vdw',
        exclude_bonded_within=3,
        contact_definition='unique fixed-to-mobile group pairs with heavy atom distance <= cutoff',
        include_hydrogens=False,
        status='evaluated',
        stop_reason=None,
        search_complete=False,
        improvement_found=None,
        budget_exhausted=False,
        attempts=0,
        baseline=None,
        occurrences=[],
        trials=[],
        candidates=[],
    )
    systems = []
    stop = _prepare(msm, molecular_system, report)
    if stop:
        report['status'], report['stop_reason'] = stop
    else:
        digest = _geometry_digest(msm, molecular_system, report['atom_map'], 0)
        report['geometry_sha256_nm_float64'] = digest
        baseline = report['baseline'] = _measure(msm, molecular_system, report)
        if baseline['status'] != 'evaluated':
            report.update(_incomplete(baseline))
        elif not move_existing:
            report['stop_reason'] = 'baseline_only'
        elif not baseline['group_pairs']:
            report['stop_reason'] = 'no_interface_contacts'
        elif not baseline['n_overlaps']:
            report.update(stop_reason='no_overlaps', improvement_found=False)
        else:
            systems = _search(msm, molecular_system, report, steps)
        _require(
            digest == _geometry_digest(msm, molecular_system, report['atom_map'], 0),
            'molecular_system',
            'The input geometry changed while sampling.',
        )
    if return_report:
        return dict(molecular_systems=systems, report=json_copy(report, 'report'))
    return systems
