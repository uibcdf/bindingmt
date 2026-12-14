"""Measure supplied rigid transforms independently on a fixed protein pair."""

from collections.abc import Mapping
from numbers import Real

import numpy as np
import pyunitwizard as puw
from argdigest import arg_digest

from bindingmt._private.interface_context import _geometry_digest
from bindingmt._private.interface_records import _digest, _require
from bindingmt._private.serialization import json_copy
from bindingmt._private.smonitor import signal
from bindingmt.core.search_domain import _ensure_length_quantity_1d
from bindingmt.interface_models import _BOND_FIELDS, _IDENTITY_FIELDS
from bindingmt.rigid_body import _CENTER, _center, _check_coordinates, _length, _prepare

_METHOD = 'bindingmt.rigid_body_trials@1'
_CONVENTION = "X' = (X - c) @ R.T + c + t"
_FIELDS = {'trial_id', 'rotation', 'rotation_center', 'translation'}


def _rotation(value):
    try:
        data = np.asarray(value, dtype=object)
    except (TypeError, ValueError):
        data = np.empty(0)
    _require(
        data.shape == (3, 3)
        and all(isinstance(v, Real) and not isinstance(v, bool) for v in data.flat),
        'trials',
        'Supply a real 3 by 3 rotation matrix.',
    )
    matrix = data.astype(float)
    _require(
        np.isfinite(matrix).all()
        and np.max(np.abs(matrix)) <= 1 + 1e-12
        and np.allclose(matrix.T @ matrix, np.eye(3), rtol=0, atol=1e-12)
        and abs(np.linalg.det(matrix) - 1) <= 1e-12,
        'trials',
        'Supply an orthonormal rotation with determinant +1.',
    )
    return matrix.tolist()


def _plan(trials, max_trials):
    _require(
        isinstance(trials, (list, tuple)) and len(trials) > 0,
        'trials',
        'Supply a nonempty list of rigid transforms.',
    )
    _require(
        len(trials) <= max_trials,
        'max_trials',
        'The trial count exceeds the declared budget.',
    )
    rows = []
    ids = set()
    for trial in trials:
        _require(
            isinstance(trial, Mapping) and set(trial) == _FIELDS,
            'trials',
            'Supply trial_id, rotation, rotation_center and translation for each trial.',
        )
        key = trial['trial_id']
        _require(
            isinstance(key, str) and key.strip() and key not in ids,
            'trials',
            'Supply distinct nonempty string trial IDs.',
        )
        ids.add(key)
        center = _center(trial['rotation_center'])
        shift = _ensure_length_quantity_1d(trial['translation'], 'translation')
        transform = dict(
            rotation=_rotation(trial['rotation']),
            rotation_center=center,
            rotation_center_convention=_CENTER if center is None else 'explicit',
            translation=puw.get_value(shift, to_unit='nm').tolist(),
            length_unit='nm',
        )
        rows.append(
            dict(
                trial_id=key,
                transform=transform,
                status='unevaluated',
                reason=None,
                group_pairs=None,
                n_group_pairs=None,
                n_short_atom_pairs=None,
                geometry_sha256_nm_float64=None,
            )
        )
    return rows


def _identity_digest(msm, system):
    data = msm.get(
        system,
        element='atom',
        structure_indices=[0],
        chemical_state='structure',
        output_type='dictionary',
        **dict.fromkeys(_IDENTITY_FIELDS + _BOND_FIELDS, True),
    )
    data['chain_ids'] = list(msm.get(system, element='chain', chain_id=True))
    return _digest(data)


def _source(msm, system, fixed, mobile, budget):
    _require(
        msm.get_form(system) == 'molsysmt.MolSys',
        'molecular_system',
        'Supply a native MolSys.',
    )
    _require(
        {fixed, mobile} == {0, 1},
        'mobile_chain_index',
        'Assign distinct chain indices 0 and 1.',
    )
    source = dict(
        fixed_chain_index=fixed,
        mobile_chain_index=mobile,
        structure_index=0,
        occurrences=[],
        max_dense_pairs=budget,
        rotation_center_nm=None,
    )
    # MolSysMT computes centers in the active length unit. Keep the pivot
    # and coordinate edits reproducible even if the caller changes units.
    with puw.context(standard_units=['nm']):
        stop = _prepare(msm, system, source)
    source['mobile_heavy_centroid_nm'] = source.pop('rotation_center_nm')
    if not stop:
        source['geometry_sha256_nm_float64'] = _geometry_digest(
            msm, system, source['atom_map'], 0
        )
        source['identity_sha256'] = _identity_digest(msm, system)
    return source, stop


def _move(msm, system, source, rows):
    """Materialize only this batch. Verify motion in the original coordinate frame."""
    with puw.context(standard_units=['nm']):
        return _move_nm(msm, system, source, rows)


def _move_nm(msm, system, source, rows):
    mobile = source['occurrences'][1]['atom_indices']
    batch = (
        msm.copy(system)
        if len(rows) == 1
        else msm.extract(system, structure_indices=[0] * len(rows))
    )
    moves = [row['transform'] for row in rows]
    rotations = np.array([x['rotation'] for x in moves])
    centers = np.array([x['rotation_center'] for x in moves])[:, None, :]
    shifts = np.array([x['translation'] for x in moves])[:, None, :]
    identity = np.all(rotations == np.eye(3), axis=(1, 2))
    if not identity.all():
        # Avoid subtracting and adding a remote pivot to unchanged coordinates.
        centers[identity] = 0
        msm.structure.rotate(
            batch,
            selection=mobile,
            rotation=rotations,
            rotation_center=puw.quantity(centers, 'nm'),
            in_place=True,
        )
    if shifts.any():
        msm.structure.translate(
            batch,
            selection=mobile,
            translation=puw.quantity(shifts, 'nm'),
            in_place=True,
        )
    _require(
        _identity_digest(msm, batch) == source['identity_sha256'],
        'molecular_system',
        'The trial changed the original atom or bond identities.',
    )
    before, after = (
        puw.get_value(msm.get(s, coordinates=True), to_unit='nm')
        for s in (system, batch)
    )
    for frame, transform in zip(after, moves, strict=True):
        _check_coordinates(before[0], frame, source['occurrences'], transform)
    return batch


def _measure_batch(msm, system, report, rows):
    batch = _move(msm, system, report, rows)
    a, b = (side['heavy_atom_indices'] for side in report['occurrences'])
    options = dict(
        selection=a,
        selection_2=b,
        pbc=False,
        use_gpu=False,
        cell_list=True,
        parallel=False,
        num_threads=1,
    )
    groups = msm.structure.get_contacts(
        batch,
        threshold=puw.quantity(report['cutoff_nm'], 'nm'),
        output_type='pairs',
        output_indices='group',
        **options,
    )
    short = msm.structure.get_contacts(
        batch,
        threshold=puw.quantity(report['short_cutoff_nm'], 'nm'),
        output_type='numpy.ndarray',
        **options,
    )
    _require(
        short.shape == (len(rows), len(a), len(b)) and short.dtype == np.bool_,
        'molecular_system',
        'Expected a Boolean contact map on the supplied axes.',
    )
    counts = np.count_nonzero(short, axis=(1, 2))
    for i, (row, pairs, count) in enumerate(zip(rows, groups, counts, strict=True)):
        contacts = [list(p) for p in sorted({(int(x), int(y)) for x, y in pairs})]
        row.update(
            status='evaluated',
            group_pairs=contacts,
            n_group_pairs=len(contacts),
            n_short_atom_pairs=int(count),
            geometry_sha256_nm_float64=_geometry_digest(
                msm, batch, report['atom_map'], i
            ),
        )


@signal(tags=['api', 'interface', 'screening'])
@arg_digest(config='bindingmt._argdigest')
def screen_rigid_body_trials(
    molecular_system,
    *,
    source_id,
    fixed_chain_index,
    mobile_chain_index,
    trials,
    cutoff,
    short_cutoff,
    max_trials,
    max_dense_pairs=65536,
    batch_size=1,
):
    """Measure every supplied rotation and translation of a mobile protein chain.

    Supply one native Cartesian structure and chemical state, two unlinked
    protein chains and an ordered list of trial_id, rotation, rotation_center
    and translation records. IDs are distinct strings. Use proper rotation
    matrices and explicit length vectors. A center can also be
    'mobile_heavy_centroid'. Starting from the original for every row, move
    all mobile atoms using X' = (X - c) @ R.T + c + t.

    The positive max_trials bound applies before molecular work. batch_size
    caps simultaneous poses and max_dense_pairs bounds heavy atom pairs
    across a batch. Return a JSON report in input order with distinct group
    pairs at cutoff and heavy atom pair counts at short_cutoff, both inclusive.
    Use replay_rigid_body_trial to materialize selected copies by ID.
    """
    import molsysmt as msm

    from bindingmt import __version__

    rows = _plan(trials, max_trials)
    _require(
        isinstance(source_id, str) and source_id.strip(),
        'source_id',
        'Identify the original pose.',
    )
    cutoff_nm = _length(cutoff, 'cutoff')
    short_nm = _length(short_cutoff, 'short_cutoff')
    source, stop = _source(
        msm, molecular_system, fixed_chain_index, mobile_chain_index, max_dense_pairs
    )
    report = dict(
        **source,
        method=_METHOD,
        schema_version='0.1',
        source_id=source_id,
        software=dict(bindingmt=__version__, molsysmt=msm.__version__),
        transform_convention=_CONVENTION,
        length_unit='nm',
        cutoff_nm=cutoff_nm,
        short_cutoff_nm=short_nm,
        contacts='molsysmt.structure.get_contacts',
        comparison='<=',
        pbc=False,
        include_hydrogens=False,
        cell_list=True,
        max_trials=max_trials,
        batch_size=batch_size,
        effective_batch_size=0,
        trials=rows,
        status='evaluated',
        reason=None,
    )
    if stop:
        report['status'], report['reason'] = stop
        for row in rows:
            row.update(status=stop[0], reason=stop[1])
    else:
        size = min(len(rows), batch_size, max_dense_pairs // source['dense_pairs'])
        report['effective_batch_size'] = size
        for row in rows:
            if row['transform']['rotation_center'] is None:
                row['transform']['rotation_center'] = source['mobile_heavy_centroid_nm']
        for start in range(0, len(rows), size):
            chunk = rows[start : start + size]
            try:
                _measure_batch(msm, molecular_system, report, chunk)
            except msm.MemoryBudgetExceededError:
                for row in chunk:
                    row['reason'] = 'provider_memory_budget_exceeded'
        _require(
            _geometry_digest(msm, molecular_system, source['atom_map'], 0)
            == source['geometry_sha256_nm_float64']
            and _identity_digest(msm, molecular_system) == source['identity_sha256'],
            'molecular_system',
            'The original system changed during screening.',
        )
    report['n_evaluated'] = sum(r['status'] == 'evaluated' for r in rows)
    if not stop and report['n_evaluated'] != len(rows):
        report.update(
            status='partial' if report['n_evaluated'] else 'unevaluated',
            reason='provider_memory_budget_exceeded',
        )
    report['content_sha256'] = _digest(report)
    return json_copy(report, 'report')


@signal(tags=['api', 'interface', 'screening'])
@arg_digest(config='bindingmt._argdigest')
def replay_rigid_body_trial(molecular_system, *, report, trial_id):
    """Reconstruct an evaluated trial on a copy of its verified original MolSys."""
    import molsysmt as msm

    report = json_copy(report, 'report')
    _require(
        report.get('method') == _METHOD
        and report.get('schema_version') == '0.1'
        and report.get('length_unit') == 'nm'
        and report.get('transform_convention') == _CONVENTION
        and report.get('content_sha256') == _digest(report),
        'report',
        'Supply an intact rigid trial report.',
    )
    matches = [r for r in report['trials'] if r['trial_id'] == trial_id]
    _require(
        len(matches) == 1 and matches[0]['status'] == 'evaluated',
        'trial_id',
        'Name one evaluated trial in the supplied report.',
    )
    transform = matches[0]['transform']
    _require(
        transform.get('length_unit') == 'nm',
        'report',
        'Require the stored center and translation in nm.',
    )
    _rotation(transform['rotation'])
    source, stop = _source(
        msm,
        molecular_system,
        report['fixed_chain_index'],
        report['mobile_chain_index'],
        report['max_dense_pairs'],
    )
    _require(
        not stop and all(report.get(k) == v for k, v in source.items()),
        'molecular_system',
        'Supply the original atom identities, roles and geometry.',
    )
    pose = _move(msm, molecular_system, source, matches)
    _require(
        _geometry_digest(msm, pose, source['atom_map'], 0)
        == matches[0]['geometry_sha256_nm_float64'],
        'report',
        'The replay did not reproduce the measured geometry.',
    )
    return pose
