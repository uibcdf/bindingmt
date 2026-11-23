"""Explicit interpretation of owned contact evidence; no molecular operations."""

import json

from bindingmt._private.interface_records import _digest, _require
from bindingmt._private.site_records import keys, scope_record, source_record, text

MAX_ORIGIN_BYTES = 2 * 1024**2


def reference(footprint):
    return {key: footprint[key] for key in ('record_id', 'content_sha256')}


def context(footprint):
    if footprint['format_version'] == '0.1':
        original = footprint['calculation']['context']
        return original['source_id'], original['source_structure_index']
    projection = footprint['reported_projection']
    return projection['source_id'], projection['source_context'][
        'source_structure_index'
    ]


def criterion(footprint):
    return {
        'kind': 'contact_footprint_membership',
        'rule': 'exact_observed_source_atom_indices',
        'footprint_ref': reference(footprint),
    }


def validate_origin(record):
    """Validate required origin semantics with the existing owned footprint reader."""
    from bindingmt.core.contact_footprint import ContactFootprint

    origin = record['footprint_origin']
    keys(origin, {'record', 'interpretation'}, 'footprint_origin')
    interpretation = origin['interpretation']
    keys(interpretation, {'claim', 'reason'}, 'footprint_origin')
    _require(
        text(interpretation['claim']) and text(interpretation['reason']),
        'footprint_origin',
        'Preserve the original explicit interpretation claim and reason.',
    )
    _require(
        len(json.dumps(origin['record'], allow_nan=False)) <= MAX_ORIGIN_BYTES,
        'footprint_origin',
        'This first footprint interpretation profile supports origins up to 2 MiB.',
    )
    footprint = ContactFootprint.from_dict(
        origin['record'], experimental=True
    ).to_dict()
    origin_record_ids = {footprint['record_id'], footprint['parent_record_id']}
    _require(
        record['record_id'] not in origin_record_ids,
        'record_id',
        'The Site must retain a distinct identity from its original footprint and interface.',
    )
    payload = footprint['footprint']
    _require(
        payload['value_state'] == 'evaluated_nonempty',
        'footprint',
        'An evaluated-empty footprint supplies no observed members for this hypothesis.',
    )
    source_id, structure = context(footprint)
    _require(
        record['context']['source']['id'] == source_id,
        'source',
        'Declare the same original source identity as the observed footprint.',
    )
    scope = scope_record(source_id, [structure], [None])
    view = record['views'][0]
    _require(
        view['kind'] == 'molecular_membership'
        and view['role'] == 'declared_members'
        and view['payload']['element'] == 'atom'
        and view['payload']['source_indices'] == payload['source_atom_indices']
        and view['scope'] == scope
        and record['definition']['scope'] == scope,
        'footprint_origin',
        'Preserve exact observed source atoms and source structure; local state indices are not source-state proof.',
    )
    derivation = record['derivation']
    _require(
        derivation['kind']
        in ('footprint_interpretation', 'definition_revision', 'evidence_addition')
        and len(derivation['parents']) == 1,
        'derivation',
        'Preserve the direct footprint interpretation or its explicit Site revision.',
    )
    if derivation['kind'] == 'footprint_interpretation':
        _require(
            derivation['parents'] == [reference(footprint)]
            and derivation['reason'] == interpretation['reason']
            and record['definition']['claim'] == interpretation['claim']
            and record['definition']['criterion'] == criterion(footprint),
            'footprint_origin',
            'The first declaration must retain its exact footprint parent and explicit original interpretation.',
        )
    else:
        _require(
            derivation['parents'][0]['record_id'] not in origin_record_ids,
            'derivation',
            'A Site revision must retain a Site parent distinct from its footprint and interface.',
        )
    _require(
        all(
            annotation['original_claim_ref']['record_id'] not in origin_record_ids
            for annotation in record['evidence']
        ),
        'evidence',
        'An annotation must reference a Site definition distinct from its footprint and interface.',
    )


def interpret(footprint, *, source, claim, reason, name):
    from bindingmt.core.site import BindingSite, _producer

    _require(text(claim), 'claim', 'Explicitly state the new binding hypothesis.')
    _require(
        text(reason), 'reason', 'Explain this interpretation of observed contacts.'
    )
    _require(
        len(footprint._json) <= MAX_ORIGIN_BYTES,
        'footprint',
        'This first footprint interpretation profile supports origins up to 2 MiB.',
    )
    original = footprint.to_dict()
    source = source_record(source)
    source_id, structure = context(original)
    _require(
        source['id'] == source_id,
        'source',
        'Declare the same original source identity as the observed footprint.',
    )
    _require(
        original['footprint']['value_state'] == 'evaluated_nonempty',
        'footprint',
        'An evaluated-empty footprint supplies no observed members for this hypothesis.',
    )
    declared = BindingSite.from_atoms(
        source=source,
        atom_indices=original['footprint']['source_atom_indices'],
        structure_indices=[structure],
        chemical_state_indices=[None],
        name=name,
    ).to_dict()
    declared['format_version'] = '0.5'
    declared['definition'].update(claim=claim, criterion=criterion(original))
    declared['footprint_origin'] = {
        'record': original,
        'interpretation': {'claim': claim, 'reason': reason},
    }
    declared['derivation'] = {
        'parents': [reference(original)],
        'kind': 'footprint_interpretation',
        'reason': reason,
    }
    declared['producer'] = _producer('ContactFootprint.to_binding_site')
    declared['content_sha256'] = _digest(declared)
    return BindingSite(declared, experimental=True)


def origin_summary(origin):
    footprint = origin['record']
    native = footprint['format_version'] == '0.1'
    operation = footprint['calculation'] if native else footprint['reported_projection']
    return {
        'kind': 'contact_footprint_interpretation',
        'footprint_ref': reference(footprint),
        'parent_interface_record_id': footprint['parent_record_id'],
        'participant': footprint['footprint']['participant'],
        'original_value_state': footprint['footprint']['value_state'],
        'interpretation': origin['interpretation'],
        'criterion': {
            'definition': operation['definition'],
            **(
                {'cutoff': operation['cutoff']}
                if native
                else {'contact_groups': operation['contact_groups']}
            ),
        },
        'historical_context': operation['context']
        if native
        else operation['source_context'],
        'source_state_transport': 'not_assessed',
        'current_assessment': 'not_performed',
    }
