"""Descriptive sensitivity of paired burial changes to sphere sampling."""

import numpy as np
from argdigest import arg_digest

from bindingmt._private.interface_burial import area_record, area_values
from bindingmt._private.interface_records import _digest, _require
from bindingmt._private.serialization import json_copy
from bindingmt._private.smonitor import signal
from bindingmt.interface_ensemble import InterfaceEnsembleAnalysis

# Guard sign changes against cancellation when subtracting paired areas.
_ZERO_NM2 = 1.0e-12


def _check(condition, reason):
    _require(condition, 'analyses', reason)


def _basis(data):
    changes = data['changes']
    # The per-frame work ceiling may have been raised to admit denser grids.
    method = {
        k: v
        for k, v in changes['method'].items()
        if k not in {'n_sphere_points', 'max_grid_cells', 'max_surface_evaluations'}
    }
    return dict(
        source_id=data['source_id'],
        occurrences=data['occurrences'],
        provenance=data['provenance'],
        reference_id=data['reference_id'],
        region=changes['region'],
        pairs=changes['reference_group_pairs'],
        comparison=changes['comparison'],
        method=method,
        frames={
            key: row['surface'].get('geometry_sha256_nm_float64')
            if row['surface']
            else None
            for key, row in changes['measurements'].items()
        },
    )


def _range(values):
    low, high = values.min(axis=0), values.max(axis=0)
    return dict(
        deltas=area_record(values),
        minimum=area_record(low),
        maximum=area_record(high),
        span=area_record(high - low),
        sign_reversal=((low < -_ZERO_NM2) & (high > _ZERO_NM2)).tolist(),
    )


def _observation(key, reports, region):
    rows = [r['changes']['measurements'][key] for r in reports]
    missing = [
        dict(
            n_sphere_points=report['changes']['method']['n_sphere_points'],
            reason=row['reason'],
        )
        for report, row in zip(reports, rows, strict=True)
        if row['surface'] is None or row['surface']['delta'] is None
    ]
    if missing:
        return dict(
            status='unavailable', missing=missing, mean_side=None, region_loss=None
        )

    def collect(field):
        return np.stack([area_values(row['surface']['delta'][field]) for row in rows])

    by_role = {}
    for role, side in region.items():
        groups = side['group_indices']
        if not groups:
            continue
        deltas = collect(f'region_loss_{role}')
        _check(
            deltas.shape == (len(reports), len(groups)),
            'Require the original group axis.',
        )
        by_role[role] = dict(group_indices=groups, **_range(deltas))
    return dict(
        status='evaluated',
        missing=[],
        mean_side=_range(collect('mean_side')),
        region_loss=by_role or None,
    )


@signal(tags=['api', 'interface', 'burial'])
@arg_digest(config='bindingmt._argdigest')
def compare_burial_sampling(analyses):
    """Compare at least two named InterfaceEnsembleAnalysis results at distinct densities.

    Use the exact same inputs, reference, method, producer and aligned
    geometries. Only the sphere point count and surface budgets may vary.
    All deltas are proposal minus reference at the same density. The first
    axis follows increasing point count. Regional columns follow group_indices.
    A sign reversal requires values below -1e-12 and above +1e-12 nm².
    This roundoff guard applies only to the flag. All areas are unrounded.

    Returned ranges describe these runs only. They neither bound the error
    nor establish convergence. Missing surface deltas suppress that proposal's
    range. This function does not recalculate surfaces or issue new credit.
    """
    _check(
        analyses is not None and len(analyses) >= 2,
        'Supply at least two named ensemble analyses.',
    )
    ordered = []
    for label, analysis in analyses.items():
        _check(
            isinstance(label, str)
            and label.strip()
            and isinstance(analysis, InterfaceEnsembleAnalysis),
            'Map nonempty labels to live InterfaceEnsembleAnalysis results.',
        )
        data = analysis.to_dict()
        ordered.append((data['changes']['method']['n_sphere_points'], label, data))
    _check(
        len({n for n, _, _ in ordered}) == len(ordered),
        'Use distinct sphere point counts.',
    )
    ordered.sort(key=lambda entry: entry[0])
    reports = [data for _, _, data in ordered]
    basis = _basis(reports[0])
    identity = _digest(basis)
    _check(
        all(_digest(_basis(r)) == identity for r in reports[1:]),
        'Match occurrence identity, sampling provenance, contacts, geometry, probe and producer.',
    )
    reference = basis['reference_id']
    return json_copy(
        dict(
            schema_version='0.1',
            source_id=basis['source_id'],
            reference_id=reference,
            probe_radius=basis['method']['probe_radius'],
            sign_zero_tolerance=area_record(_ZERO_NM2),
            method='observed_burial_delta_range',
            sampling=[
                dict(label=k, n_sphere_points=n, analysis_sha256=_digest(data))
                for n, k, data in ordered
            ],
            observations={
                item['occurrence_id']: _observation(
                    item['occurrence_id'], reports, basis['region']
                )
                for item in basis['occurrences']
                if item['occurrence_id'] != reference
            },
        ),
        'report',
    )
