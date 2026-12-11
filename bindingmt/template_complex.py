"""Place explicitly assigned molecular partners in a common template frame."""

import json
from inspect import signature

from argdigest import arg_digest

from bindingmt._private.interface_records import _require
from bindingmt._private.smonitor import TemplatePlacementError, signal

_BACKBONE = 'atom_name in ["N", "CA", "C", "O"]'
_MAP_AXES = ('atom', 'group', 'chain', 'molecule', 'structure')
_INDETERMINATE = {
    'alignment_conflicting',
    'alignment_unevaluated',
    'ambiguous_template_chain',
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


def _anchor_indices(msm, partner, template, chain_index, selections):
    source_selection, template_selection = selections
    source = msm.select(partner, selection=source_selection, mask=_BACKBONE)
    chain_backbone = msm.select(
        template, selection=_BACKBONE, mask=f'chain_index == {chain_index}'
    )
    target = msm.select(template, selection=template_selection, mask=chain_backbone)
    return source, target


@signal(tags=['api', 'complex', 'template'])
@arg_digest(config='bindingmt._argdigest')
def model_complex_from_template(
    partners,
    template,
    template_chain_ids,
    *,
    anchor_selections=None,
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
    align = msm.structure.least_rmsd_align
    if not all(
        set(names) <= signature(operation).parameters.keys()
        for operation, names in (
            (align, ('selection_move', 'return_report')),
            (msm.merge, ('return_report',)),
        )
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
        restrictions = anchor_selections[index]
        source, target = _anchor_indices(
            msm,
            partner,
            template,
            chain_index,
            ('all', 'all') if restrictions is None else restrictions,
        )
        if min(len(source), len(target)) < 3:
            return _reject(
                report, 'insufficient_anchors', 'alignment', return_report, index
            )
        fitted = align(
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
        row['fit'] = fit = json.loads(json.dumps(fitted['report'], allow_nan=False))
        if fit['status'] == 'rejected':
            return _reject(report, fit['reason'], 'alignment', return_report, index)
        if restrictions is None and (
            len(fit['atom_correspondence']) != 4 * len(fit['group_correspondence'])
        ):
            return _reject(
                report, 'incomplete_backbone', 'alignment', return_report, index
            )
        placed.append(fitted['molecular_system'])

    merged = msm.merge(placed, keep_ids=True, return_report=True)
    candidate = merged['molecular_system']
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
