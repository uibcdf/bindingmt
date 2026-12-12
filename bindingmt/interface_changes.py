"""Compare the same residue pairs and solvent-exposed regions across mapped copies."""

import numpy as np
import pyunitwizard as puw
from argdigest import arg_digest

from bindingmt._private.interface_burial import area_record, area_values
from bindingmt._private.interface_contacts import length_record
from bindingmt._private.interface_context import _geometry_digest
from bindingmt._private.interface_records import _require
from bindingmt._private.serialization import json_copy
from bindingmt._private.smonitor import signal
from bindingmt.burial import calculate_interface_burial
from bindingmt.interface_models import compare_interface_models

_ROLES = ('A', 'B')


def _reference_region(msm, system, contacts):
    pairs = contacts['pairs']
    region = {}
    for side, role in enumerate(_ROLES):
        axis = contacts['heavy_atom_indices'][side]
        groups = msm.get(system, element='atom', selection=axis, group_index=True)
        members = {g: [] for g in sorted({p[side] for p in pairs})}
        for atom, group in zip(axis, groups, strict=True):
            if group in members:
                members[group].append(atom)
        _require(
            all(members.values()), 'models', 'A reference contact lacks heavy atoms.'
        )
        region[role] = dict(
            group_indices=list(members), atom_indices_by_group=list(members.values())
        )
    return region


def _minimum_distances(msm, system, region, pairs):
    # Each axis is a subset of an already admitted dense contact axis.
    axes, positions = [], []
    for role in _ROLES:
        side = region[role]
        axis = sorted(i for group in side['atom_indices_by_group'] for i in group)
        index = {i: k for k, i in enumerate(axis)}
        axes.append(axis)
        positions.append(
            {
                group: [index[i] for i in atoms]
                for group, atoms in zip(
                    side['group_indices'], side['atom_indices_by_group'], strict=True
                )
            }
        )
    distances = msm.structure.get_distances(
        system,
        selection=axes[0],
        selection_2=axes[1],
        structure_indices=[0],
        pairs=False,
        pbc=False,
        use_gpu=False,
        parallel=False,
        num_threads=1,
    )
    matrix = np.asarray(puw.get_value(distances, to_unit='nm'))
    _require(
        matrix.shape == (1, len(axes[0]), len(axes[1]))
        and np.isfinite(matrix).all()
        and (matrix >= 0).all(),
        'models',
        'Require finite distances on the complete reference region.',
    )
    minima, witnesses = [], []
    for a, b in pairs:
        rows, cols = positions[0][a], positions[1][b]
        block = matrix[0][np.ix_(rows, cols)]
        i, j = np.unravel_index(block.argmin(), block.shape)
        minima.append(block[i, j])
        witnesses.append([axes[0][rows[i]], axes[1][cols[j]]])
    return np.asarray(minima), witnesses


def _joint_frame(msm, system, transform):
    """Replay the recorded A fit on a copy of both chains for finite SASA sampling."""
    unit = transform['length_unit']
    aligned = msm.structure.rotate(
        system,
        selection='all',
        rotation=np.asarray(transform['rotation']),
        rotation_center=puw.quantity(np.array([[transform['rotation_center']]]), unit),
        in_place=False,
    )
    msm.structure.translate(
        aligned,
        selection='all',
        translation=puw.quantity(np.array([[transform['translation']]]), unit),
        in_place=True,
    )
    return aligned


def _areas(calc, region):
    areas = {name: area_values(q) for name, q in calc['totals'].items()}
    for role, side in region.items():
        member = calc['participants'][role]
        areas[f'side_loss_{role}'] = area_values(member['side_loss'])
        if not side['group_indices']:
            continue
        offsets = {atom: k for k, atom in enumerate(member['local_atom_indices'])}
        positions = [
            [offsets[i] for i in group] for group in side['atom_indices_by_group']
        ]
        for field in ('isolated_area', 'combined_area', 'atomic_loss'):
            values = area_values(member[field])
            name = 'loss' if field == 'atomic_loss' else field
            areas[f'region_{name}_{role}'] = np.array(
                [values[p].sum() for p in positions]
            )
    return areas


def _surface(calc, region, baseline, *, is_reference):
    usable = calc['numerical']['burial_usable']
    row = dict(
        status='evaluated' if usable else 'undefined',
        reason=None if usable else 'inconsistent_negative_loss',
        geometry_sha256_nm_float64=calc['context']['geometry_sha256_nm_float64'],
        resources=calc['resources'],
        numerical=calc['numerical'],
        values=None,
        delta=None,
    )
    if not usable:
        return row, baseline
    areas = _areas(calc, region)
    row['values'] = {key: area_record(value) for key, value in areas.items()}
    if is_reference:
        baseline = areas
    if baseline is not None:
        row['delta'] = {
            key: area_record(value - baseline[key]) for key, value in areas.items()
        }
    return row, baseline


@signal(tags=['api', 'interface', 'comparison'])
@arg_digest(config='bindingmt._argdigest')
def measure_interface_changes(
    models,
    *,
    reference_id,
    same_axis_chain_ids,
    cutoff,
    probe_radius,
    n_sphere_points,
    max_dense_pairs=65536,
    max_surface_evaluations=20_000_000,
    max_grid_cells=8_000_000,
    track_attribution=False,
):
    """Follow the original heavy-atom contact region across coordinate-only copies.

    Supply the same two ordered protein chains in single-frame, single-state
    native MolSys entries as for compare_interface_models (same-axis mode).
    Each molecule must be whole and stable with no covalent links between sides.
    All budgets apply per model. All distances use Cartesian coordinates.

    Distances are minima for every reference residue pair, including lost
    contacts. Surface vectors follow the original contacting groups on each
    side, with the entire heavy-atom partner or complex as their environment.
    For finite sphere sampling both partners move together into the original
    A frame. Deltas are model minus reference. The reference is an internal
    baseline. No population, mechanism, affinity or admission is inferred.
    Set track_attribution=True to request a detached Ackredit attribution
    in the current session after the measurements have completed.
    """
    import molsysmt as msm

    _require(
        same_axis_chain_ids is not None,
        'same_axis_chain_ids',
        'Declare both ordered chains.',
    )
    comparison = compare_interface_models(
        models,
        reference_id=reference_id,
        same_axis_chain_ids=same_axis_chain_ids,
        cutoff=cutoff,
        max_dense_pairs=max_dense_pairs,
    )
    records = comparison['models']
    base = records[reference_id]['contacts']
    pairs = base['pairs']
    region = _reference_region(msm, models[reference_id]['molecular_system'], base)
    method = dict(
        name='same_axis_interface_changes',
        delta='model_minus_reference',
        distances='molsysmt.structure.get_distances',
        reduction='minimum_heavy_atom_distance',
        tie_break='first_in_original_atom_order',
        distance_unit='nm',
        area_unit='nm**2',
        region='reference_contact_groups',
        hydrogens='excluded',
        pbc=False,
        surface='bindingmt.calculate_interface_burial',
        surface_frame='reference_A',
        surface_transform='B_after_fit_A',
        max_grid_cells=max_grid_cells,
        max_surface_evaluations=max_surface_evaluations,
    )
    measurements = {}
    baseline_distances = baseline_areas = None
    for key in [reference_id, *(k for k in records if k != reference_id)]:
        record = records[key]
        row = measurements[key] = dict(
            status=record['status'],
            reason=record['reason'],
            distances=None,
            surface=None,
        )
        if record['status'] != 'evaluated':
            continue
        system = models[key]['molecular_system']
        contacts = record['contacts']
        axes = contacts['heavy_atom_indices']
        if pairs:
            minima, witnesses = _minimum_distances(msm, system, region, pairs)
            if key == reference_id:
                baseline_distances = minima
            row['distances'] = dict(
                closest_atom_pairs=witnesses,
                minimum=length_record(
                    puw.quantity(minima, 'nm'), 'bindingmt.changes.minimum'
                ),
                delta=length_record(
                    puw.quantity(minima - baseline_distances, 'nm'),
                    'bindingmt.changes.delta',
                ),
            )
        fit = record['orientation']['B_after_fit_A']
        if key != reference_id and fit['status'] != 'evaluated':
            row['surface'] = dict(
                status='undefined', reason=fit['reason'], values=None, delta=None
            )
        else:
            frame = (
                system
                if key == reference_id
                else _joint_frame(msm, system, fit['transform'])
            )
            calc = calculate_interface_burial(
                frame,
                participants=dict(zip(_ROLES, axes)),
                structure_index=0,
                source_id=key,
                probe_radius=probe_radius,
                n_sphere_points=n_sphere_points,
                hydrogen_policy='as_supplied',
                use_cell_list=True,
                max_surface_evaluations=max_surface_evaluations,
                max_grid_cells=max_grid_cells,
            ).surface_calculation
            row['surface'], baseline_areas = _surface(
                calc, region, baseline_areas, is_reference=key == reference_id
            )
            if key == reference_id:
                method.update(
                    {
                        field: calc[field]
                        for field in (
                            'definition',
                            'probe_radius',
                            'n_sphere_points',
                            'model_resources',
                            'producer',
                            'attribution',
                        )
                    }
                )
        if row['surface']['status'] != 'evaluated':
            row.update(status='partial', reason=dict(code=row['surface']['reason']))
        elif baseline_areas is None:
            row.update(
                status='partial', reason=dict(code='undefined_reference_surface')
            )
        _require(
            _geometry_digest(msm, system, axes[0] + axes[1], 0)
            == contacts['context']['geometry_sha256_nm_float64'],
            'models',
            'Geometry changed between contact and change measurements.',
        )
    coverage = dict(
        model_ids=list(records),
        distance_ids=[k for k in records if measurements[k]['distances'] is not None],
        surface_delta_ids=[
            k for k in records if measurements[k]['status'] == 'evaluated'
        ],
    )
    report = json_copy(
        dict(
            schema_version='0.1',
            method=method,
            reference_id=reference_id,
            comparison=comparison,
            reference_group_pairs=pairs,
            region=region,
            region_status='defined' if pairs else 'empty',
            coverage=coverage,
            measurements=measurements,
        ),
        'report',
    )
    if track_attribution:
        from bindingmt._private.interface_attribution import track_changes

        report['ackredit'] = track_changes(report)
    return report
