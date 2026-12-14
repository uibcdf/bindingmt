"""Budgeted comparisons of assigned interfaces on shared molecular axes."""

from collections.abc import Mapping
from itertools import combinations

from argdigest import arg_digest

from bindingmt._private.interface_records import _require
from bindingmt._private.serialization import json_copy
from bindingmt._private.smonitor import signal
from bindingmt.interface_models import _ROLES, _compare_pair, _series, _validate_axes


def _plan(models, comparisons, budget):
    _require(len(models) >= 2, 'models', 'Supply at least two models.')
    complete = isinstance(comparisons, str) and comparisons == 'all'
    _require(
        complete or (isinstance(comparisons, (list, tuple)) and len(comparisons) > 0),
        'comparisons',
        'Request "all" or a nonempty sequence of ordered ID pairs.',
    )
    count = len(models) * (len(models) - 1) // 2 if complete else len(comparisons)
    _require(
        count <= budget, 'max_comparisons', f'The request needs {count} comparisons.'
    )
    if complete:
        return combinations(models, 2)
    requested = {}
    for pair in comparisons:
        _require(
            isinstance(pair, (tuple, list))
            and len(pair) == 2
            and all(isinstance(key, str) and key in models for key in pair)
            and pair[0] != pair[1]
            and tuple(pair) not in requested,
            'comparisons',
            'Use distinct known endpoints and request each ordered pair once.',
        )
        requested[tuple(pair)] = None
    return requested


def _validate_series_axes(axes):
    # Even an explicit short list reports support across the full series.
    # Check identities outside the requested rows and beyond a sparse baseline.
    known = [dict(labels={}, backbone={}) for _ in _ROLES]
    for current in axes.values():
        _validate_axes(current, known)
        for side, seen in zip(current, known, strict=True):
            seen['labels'].update(side['labels'])
            seen['backbone'].update(side['backbone'])


def _coverage(base, candidate, paired_atoms):
    return dict(
        base_groups=len(base['labels']) + len(base['unmapped']),
        candidate_groups=len(candidate['labels']) + len(candidate['unmapped']),
        paired_groups=len(base['labels'].keys() & candidate['labels'].keys()),
        base_backbone_atoms=base['backbone_count'],
        candidate_backbone_atoms=candidate['backbone_count'],
        paired_backbone_atoms=paired_atoms,
    )


def _row(msm, models, records, axes, base_id, candidate_id, same_axis):
    row = dict(base_id=base_id, candidate_id=candidate_id)
    unavailable = {
        k: dict(status=records[k]['status'], reason=records[k]['reason'])
        for k in (base_id, candidate_id)
        if k not in axes
    }
    if unavailable:
        return dict(
            **row,
            status='unavailable',
            reason=dict(code='unavailable_model', models=unavailable),
            contacts=None,
            orientation=None,
            coverage=None,
        )
    contacts, orientation = _compare_pair(
        msm, models, records, axes, base_id, candidate_id, same_axis
    )
    coverage = {}
    causes = []
    for result in orientation.values():
        role = result['fitted_role']
        side = _ROLES.index(role)
        counts = _coverage(
            axes[base_id][side], axes[candidate_id][side], len(result['fit_atom_pairs'])
        )
        coverage[role] = counts
        for field in ('groups', 'backbone_atoms'):
            paired = counts[f'paired_{field}']
            if (
                paired != counts[f'base_{field}']
                or paired != counts[f'candidate_{field}']
            ):
                causes.append(f'incomplete_{field}_{role}')
    causes.extend(
        key for key, result in orientation.items() if result['status'] != 'evaluated'
    )
    return dict(
        **row,
        status='partial' if causes else 'evaluated',
        reason=dict(code='incomplete_coverage', causes=causes) if causes else None,
        contacts=contacts,
        orientation=orientation,
        coverage=coverage,
    )


@signal(tags=['api', 'interface', 'comparison'])
@arg_digest(config='bindingmt._argdigest')
def compare_interface_model_pairs(
    models,
    *,
    reference_id,
    cutoff,
    max_comparisons,
    comparisons='all',
    subset_ids=None,
    swap_ids=(),
    same_axis_chain_ids=None,
    max_dense_pairs=65536,
    source_ids=None,
):
    """Compare assigned models in input order or by explicit (base, candidate) IDs.

    Use the models, reference axis, role assignments, length cutoff and optional
    subset of compare_interface_models. The subset only changes its own summary.
    All unordered pairs or a nonempty sequence of distinct ordered comparisons
    must fit max_comparisons before measuring any model. Reverse rows are legal.
    Each supplied model with valid geometry contributes one contact calculation.
    Optional templates are projected separately, once per supplied occurrence.

    Each row reports heavy-atom group contact changes from base to candidate,
    per-role coverage and two partner RMSDs in nm with candidate-to-base atom
    pairs. Partial rows retain available measurements. Unavailable rows carry
    reasons and null measurements. Optional source_ids maps every model ID to
    a string label for distinct present and assessable sources per contact.
    Same-axis ACE and NME caps with verified terminal attachments count as
    groups for coverage and contacts. Their atoms never enter the backbone
    fit or RMSD. The corresponding roles record the terminal bonds.
    Return detached JSON without choosing an assignment or admitting a pose.
    """
    import molsysmt as msm

    plan = _plan(models, comparisons, max_comparisons)
    if source_ids is not None:
        _require(
            isinstance(source_ids, Mapping)
            and set(source_ids) == set(models)
            and all(
                isinstance(label, str) and label.strip()
                for label in source_ids.values()
            ),
            'source_ids',
            'Label every model exactly once with a nonempty string.',
        )
        source_ids = {key: source_ids[key] for key in models}
    report, axes = _series(
        msm,
        models,
        reference_id,
        cutoff,
        subset_ids,
        swap_ids,
        max_dense_pairs,
        same_axis_chain_ids,
        source_ids,
    )
    same_axis = same_axis_chain_ids is not None
    if not same_axis:
        _validate_series_axes(axes)
    records = report['models']
    for record in records.values():
        record.pop('orientation', None)
        record.pop('vs_reference', None)
    report['method'].update(
        name='mapped_interface_model_pairs',
        mapping_basis='same_axis' if same_axis else 'copy_maps',
        comparison_mode='all' if isinstance(comparisons, str) else 'explicit',
        max_comparisons=max_comparisons,
    )
    report.update(
        schema_version='0.1',
        source_ids=source_ids,
        comparisons=[
            _row(msm, models, records, axes, base, candidate, same_axis)
            for base, candidate in plan
        ],
    )
    return json_copy(report, 'report')
