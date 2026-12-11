"""Place explicitly assigned molecular partners in a common template frame."""

import json
from collections import defaultdict
from inspect import signature

import numpy as np
import pyunitwizard as puw
from argdigest import arg_digest

from bindingmt._private.interface_records import _require
from bindingmt._private.smonitor import TemplatePlacementError, signal

_BACKBONE_NAMES = ('N', 'CA', 'C', 'O')
_BACKBONE = f'atom_name in {json.dumps(_BACKBONE_NAMES)}'
_MAP_AXES = ('atom', 'group', 'chain', 'molecule', 'structure')
_INDETERMINATE = {
    'alignment_conflicting',
    'alignment_unevaluated',
    'ambiguous_template_chain',
    'invariant_proof_unavailable',
    'invariant_proof_unsupported',
    'invariant_proof_unevaluated',
    'insufficient_invariant_anchors',
    'degenerate_invariant_anchors',
}


def _reject(report, code, stage, return_report, partner_index=None):
    status = 'indeterminate' if code in _INDETERMINATE else 'failed'
    report.update(
        status=status,
        reason={'code': code, 'stage': stage, 'partner_index': partner_index},
    )
    if return_report:
        return None, report
    raise TemplatePlacementError(report)


def _finite_positions(msm, system, selection='all'):
    coords = msm.get(
        system,
        element='atom',
        selection=selection,
        structure_indices=[0],
        coordinates=True,
    )
    if coords is None:
        return False
    values = np.asarray(puw.get_value(coords, to_unit='nm'))
    size = (
        msm.get(system, n_atoms=True) if isinstance(selection, str) else len(selection)
    )
    return values.shape == (1, size, 3) and np.isfinite(values).all()


def _anchor_indices(msm, partner, template, chain_index, selections):
    source_selection, template_selection = selections
    source = msm.select(partner, selection=source_selection, mask=_BACKBONE)
    chain_backbone = msm.select(
        template, selection=_BACKBONE, mask=f'chain_index == {chain_index}'
    )
    target = msm.select(template, selection=template_selection, mask=chain_backbone)
    return source, target


def _strict_fit(msm, partner, template, chain_index, restrictions, row):
    source, target = _anchor_indices(
        msm,
        partner,
        template,
        chain_index,
        ('all', 'all') if restrictions is None else restrictions,
    )
    if min(len(source), len(target)) < 3:
        return None, 'insufficient_anchors'
    if not _finite_positions(msm, template, target):
        return None, 'invalid_template_coordinates'
    fitted = msm.structure.least_rmsd_align(
        partner,
        selection=source,
        structure_indices=[0],
        reference_molecular_system=template,
        reference_selection=target,
        reference_structure_index=0,
        selection_move='all',
        return_report=True,
        use_gpu=False,
        precision='double',
    )
    row['fit'] = fit = _json_copy(fitted['report'])
    if fit['status'] == 'rejected':
        return None, fit['reason']
    if restrictions is None and (
        len(fit['atom_correspondence'])
        != len(_BACKBONE_NAMES) * len(fit['group_correspondence'])
    ):
        return None, 'incomplete_backbone'
    return fitted['molecular_system'], None


def _json_copy(report):
    return json.loads(json.dumps(report, allow_nan=False))


def _backbone_inventory(msm, molecular_system, selection):
    data = msm.get(
        molecular_system,
        element='atom',
        selection=selection,
        atom_index=True,
        group_index=True,
        atom_name=True,
        output_type='dictionary',
    )
    atoms = defaultdict(list)
    for atom, group, name in zip(
        data['atom_index'], data['group_index'], data['atom_name'], strict=True
    ):
        atoms[group, name].append(int(atom))
    return atoms


def _project_backbone_pairs(group_pairs, partner_atoms, template_atoms, evidence):
    for source, target in group_pairs:
        pairs = [
            (partner_atoms[source, name], template_atoms[target, name])
            for name in _BACKBONE_NAMES
        ]
        problems = {
            side: {
                name: len(indices[axis])
                for name, indices in zip(_BACKBONE_NAMES, pairs, strict=True)
                if len(indices[axis]) != 1
            }
            for axis, side in enumerate(('partner', 'template'))
        }
        if any(problems.values()):
            evidence['excluded_group_pairs'].append(
                {'group_pair': [source, target], 'atom_name_counts': problems}
            )
        else:
            evidence['used_group_pairs'].append([source, target])
            evidence['requested_atom_pairs'].extend(
                [[left[0], right[0]] for left, right in pairs]
            )


def _invariant_fit(msm, partner, template, chain_index, row):
    chain_selection = f'chain_index == {chain_index}'
    reference_groups = msm.select(template, chain_selection, element='group')
    proof = _json_copy(
        msm.topology.get_invariant_sequence_pairs(
            partner, template, reference_selection=reference_groups
        )
    )
    coverage = {
        'partner_groups': len(proof['query_indices']),
        'template_groups': len(proof['selected_reference_indices']),
        'certified_identical_pairs': None,
        'used_group_pairs': None,
        'fitted_atom_pairs': None,
    }
    row['anchor_evidence'] = evidence = {
        'proof': proof,
        'used_group_pairs': [],
        'excluded_group_pairs': [],
        'requested_atom_pairs': [],
        'coverage': coverage,
    }
    if proof['status'] != 'evaluated':
        return None, f'invariant_proof_{proof["status"]}'

    group_pairs = proof['identical_group_pairs']
    coverage['certified_identical_pairs'] = len(group_pairs)
    if group_pairs:
        _project_backbone_pairs(
            group_pairs,
            _backbone_inventory(msm, partner, _BACKBONE),
            _backbone_inventory(msm, template, f'{chain_selection} and {_BACKBONE}'),
            evidence,
        )
    coverage['used_group_pairs'] = len(evidence['used_group_pairs'])
    requested = evidence['requested_atom_pairs']
    if not requested:
        return None, 'insufficient_invariant_anchors'
    source, target = zip(*requested, strict=True)
    if not _finite_positions(msm, template, list(target)):
        return None, 'invalid_template_coordinates'
    fitted = msm.structure.least_rmsd_fit(
        partner,
        selection='all',
        selection_fit=list(source),
        structure_indices=[0],
        reference_molecular_system=template,
        reference_selection_fit=list(target),
        reference_structure_index=0,
        return_report=True,
        use_gpu=False,
        precision='double',
    )
    row['fit'] = fit = _json_copy(fitted['report'])
    if fit['status'] == 'rejected':
        return None, {
            'insufficient_anchors': 'insufficient_invariant_anchors',
            'degenerate_anchors': 'degenerate_invariant_anchors',
            'anchor_mismatch': 'fitted_anchor_mismatch',
        }[fit['reason']]
    coverage['fitted_atom_pairs'] = len(fit['atom_correspondence'])
    if (
        fit['atom_correspondence'] != requested
        or fit['group_correspondence'] != evidence['used_group_pairs']
    ):
        return None, 'fitted_anchor_mismatch'
    return fitted['molecular_system'], None


@signal(tags=['api', 'complex', 'template'])
@arg_digest(config='bindingmt._argdigest')
def model_complex_from_template(
    partners,
    template,
    template_chain_ids,
    *,
    anchor_selections=None,
    anchor_policy='strict',
    hypothesis_id=None,
    return_report=False,
):
    """Build a rigid candidate from independent, explicitly assigned partners.

    Supply native MolSys objects with one structure and one chain per partner
    and a one-structure template with distinct assigned chain IDs. The result
    contains copies of the supplied partners, with output chains labeled by
    their template assignments. MolSysMT owns alignment, fitting and merging.

    Each optional anchor restriction is a pair of MolSysMT atom selections on
    the original partner and template axes. Both selections are intersected
    with the backbone names N, CA, C and O, and the template side is further
    confined to the assigned chain. The unrestricted fit requires all four
    names for each participating matched residue.

    The optional ``anchor_policy='invariant'`` uses only identical residues
    paired across every optimal full-sequence alignment. It requires
    ``anchor_selections=None`` and records the proof, anchor coverage and
    explicit fit in report 0.2. The strict policy uses report 0.1.

    With `return_report=True`, return `(candidate, report)` with a detached
    JSON report in input occurrence order. The candidate is `None` for an
    unsupported or indeterminate placement. With the default return mode,
    return the candidate or raise `TemplatePlacementError` with its report.
    Invalid declaration syntax and unexpected provider failures raise their
    ordinary exceptions. The caller owns candidate admission and review.
    """
    import molsysmt as msm

    from bindingmt import __version__

    _require(len(partners) >= 2, 'partners', 'Supply at least two partner occurrences.')
    _require(
        len(template_chain_ids) == len(partners)
        and all(
            isinstance(chain_id, str) and chain_id.strip()
            for chain_id in template_chain_ids
        )
        and len(set(template_chain_ids)) == len(template_chain_ids),
        'template_chain_ids',
        'Supply one distinct nonempty template chain ID per partner.',
    )
    _require(
        anchor_policy in ('strict', 'invariant'),
        'anchor_policy',
        'Use strict or invariant.',
    )
    invariant = anchor_policy == 'invariant'
    _require(
        not invariant or anchor_selections is None,
        'anchor_selections',
        'Explicit anchor selections require the strict policy.',
    )
    if anchor_selections is None:
        anchor_selections = [None] * len(partners)
    _require(
        isinstance(anchor_selections, (tuple, list))
        and len(anchor_selections) == len(partners)
        and all(
            pair is None or isinstance(pair, (tuple, list)) and len(pair) == 2
            for pair in anchor_selections
        ),
        'anchor_selections',
        'Supply a pair of atom selections or None per partner.',
    )
    report = {
        'schema_version': '0.1',
        'status': 'placed',
        'hypothesis_id': hypothesis_id,
        'reason': None,
        'method': {
            'name': 'rigid_template_placement',
            'alignment': 'molsysmt.structure.least_rmsd_align',
            'assembly': 'molsysmt.merge',
            'bindingmt_version': __version__,
            'molsysmt_version': msm.__version__,
        },
        'placements': [
            {
                'partner_index': index,
                'copy_id': f'copy-{index}',
                'template_chain_id': chain_id,
                'template_chain_index': None,
                'output_chain_id': None,
                'output_chain_index': None,
                'maps': None,
                'fit': None,
            }
            for index, chain_id in enumerate(template_chain_ids)
        ],
    }
    if invariant:
        report['schema_version'] = '0.2'
        report['method'].update(
            anchor_policy=anchor_policy,
            alignment='molsysmt.topology.get_invariant_sequence_pairs',
            fit='molsysmt.structure.least_rmsd_fit',
        )
        for row in report['placements']:
            row['anchor_evidence'] = None
        if not hasattr(msm.topology, 'get_invariant_sequence_pairs'):
            return _reject(
                report, 'invariant_proof_unavailable', 'provider', return_report
            )
        fit_api = (msm.structure.least_rmsd_fit, ('return_report',))
    else:
        fit_api = (msm.structure.least_rmsd_align, ('selection_move', 'return_report'))
    if not all(
        set(names) <= signature(operation).parameters.keys()
        for operation, names in (fit_api, (msm.merge, ('return_report',)))
    ):
        return _reject(
            report, 'provider_capability_unavailable', 'provider', return_report
        )

    if (
        msm.get_form(template) != 'molsysmt.MolSys'
        or msm.get(template, n_structures=True) != 1
    ):
        return _reject(report, 'unsupported_template_scope', 'input', return_report)
    chain_ids = list(msm.get(template, element='chain', chain_id=True))
    placed = []
    for index, partner in enumerate(partners):
        row = report['placements'][index]
        chain_id = row['template_chain_id']
        matches = [i for i, label in enumerate(chain_ids) if label == chain_id]
        if not matches:
            return _reject(
                report, 'unresolved_template_chain', 'input', return_report, index
            )
        if len(matches) != 1:
            return _reject(
                report, 'ambiguous_template_chain', 'input', return_report, index
            )
        row['template_chain_index'] = chain_index = matches[0]
        if msm.get_form(partner) != 'molsysmt.MolSys' or tuple(
            msm.get(partner, n_structures=True, n_chains=True)
        ) != (1, 1):
            return _reject(
                report, 'unsupported_partner_scope', 'input', return_report, index
            )
        if not _finite_positions(msm, partner):
            return _reject(
                report, 'invalid_partner_coordinates', 'input', return_report, index
            )
        if invariant:
            fitted, reason = _invariant_fit(msm, partner, template, chain_index, row)
        else:
            fitted, reason = _strict_fit(
                msm, partner, template, chain_index, anchor_selections[index], row
            )
        if reason is not None:
            return _reject(report, reason, 'alignment', return_report, index)
        if not _finite_positions(msm, fitted):
            return _reject(
                report, 'invalid_fitted_coordinates', 'alignment', return_report, index
            )
        placed.append(fitted)

    merged = msm.merge(placed, keep_ids=True, return_report=True)
    candidate = merged['molecular_system']
    if not _finite_positions(msm, candidate):
        return _reject(report, 'invalid_merged_coordinates', 'assembly', return_report)
    for row, occurrence in zip(
        report['placements'], merged['report']['occurrences'], strict=True
    ):
        if row['partner_index'] != occurrence['input_index']:
            raise RuntimeError('MolSysMT returned inconsistent placement occurrences.')
        ((_, chain_index),) = occurrence['chain_correspondence']
        chain_id = row['template_chain_id']
        msm.set(
            candidate, element='chain', selection=[chain_index], chain_id=[chain_id]
        )
        row.update(
            output_chain_id=chain_id,
            output_chain_index=chain_index,
            maps={axis: occurrence[f'{axis}_correspondence'] for axis in _MAP_AXES},
        )
    return (candidate, report) if return_report else candidate
