"""Separate a registered Vina pose handoff from private positional references.

Only send the search ledger. Keep the source captures, native reference
coordinates and outcomes outside the choice step. A digest checks consistency.
It cannot establish which information a chooser had already seen.
"""

import json
from base64 import b64decode
from collections import Counter
from hashlib import sha256

import numpy as np
import pyunitwizard as puw

import bindingmt as bmt


def _require(ok, reason):
    if not ok:
        raise ValueError(reason)


def _encode(value):
    return json.dumps(
        value, sort_keys=True, allow_nan=False, separators=(',', ':')
    ).encode()


def _digest(value):
    return sha256(_encode(value)).hexdigest()


def _copy(value):
    return json.loads(_encode(value))


def _indices(axis, n=None):
    _require(
        isinstance(axis, list)
        and axis
        and all(type(i) is int and i >= 0 and (n is None or i < n) for i in axis)
        and len(set(axis)) == len(axis),
        'Expected a nonempty ordered axis of distinct valid atom indices.',
    )
    return list(axis)


def _xyz(record, count):
    _require(
        set(record) == {'value', 'unit'},
        'Supply just coordinate values and their original unit.',
    )
    xyz = puw.quantity(record['value'], record['unit'])
    values = puw.get_value(xyz, to_unit='angstrom')
    _require(
        np.shape(values) == (count, 3) and np.isfinite(values).all(),
        'Invalid coordinate array.',
    )
    return xyz


def _search(slot, source, registered):
    entry = dict(search_id=slot['search_id'], seed=slot['seed'])
    _require(type(entry['seed']) is int, 'Require an integer seed.')
    if isinstance(source, str):
        _require(source in ('not_admitted', 'failed'), 'Unknown search disposition.')
        return dict(entry, status=source, poses=[])
    provenance = source['provenance']
    history = provenance['ranking_history']
    protocol = source['protocol_info']['parameters']
    raw = source['poses']
    if registered is not None:
        energy = protocol['energy_range']
        window = puw.get_value(
            puw.quantity(energy['value'], energy['unit']), to_unit='kilocalorie / mole'
        )
        _require(
            registered['engine'] == provenance['backend']
            and all(
                protocol[k] == registered[k]
                for k in ('cpu', 'exhaustiveness', 'n_poses', 'scoring')
            )
            and window == registered['energy_range_kcal_per_mol'],
            'Search settings differ from registration.',
        )
    _require(
        provenance['backend'] == 'vina'
        and protocol['scoring'] == 'vina'
        and provenance['seed'] == protocol['seed'] == slot['seed']
        and len(raw) <= protocol['n_poses']
        and (
            not raw
            or (
                len(history) == 1
                and history[0]['origin'] == 'backend'
                and history[0]['output_order'] == list(range(len(raw)))
            )
        ),
        'Require a native, unreranked search with the registered seed and pose cap.',
    )
    axes = {
        role: _indices(
            provenance['preparation'][role]['metadata']['preparation_workflow'][
                'pdbqt_to_input_atom_indices'
            ]
        )
        for role in ('receptor', 'partner')
    }
    count = len(axes['partner'])
    hashes = {}
    for role in axes:
        artifact = provenance['backend_artifacts'][role]
        hashes[role] = sha256(
            b64decode(artifact['content_base64'], validate=True)
        ).hexdigest()
        _require(hashes[role] == artifact['sha256'], 'Captured input digest mismatch.')
    if registered is not None:
        _require(
            slot.get('input_sha256') == hashes,
            'Freeze both prepared inputs before search.',
        )
    seen = set()
    poses = []
    for rank, p in enumerate(raw, 1):
        key = p['pose_id']
        _require(
            isinstance(key, str)
            and key.strip()
            and key not in seen
            and type(p['rank']) is int
            and p['rank'] == rank
            and p['metadata']['pose_atom_order'] == 'verified_pdbqt_order',
            'Require distinct named poses in native PDBQT order.',
        )
        seen.add(key)
        _xyz(p['coordinates'], count)
        poses.append(dict(pose_id=key, rank=rank, coordinates=_copy(p['coordinates'])))
    return dict(
        entry,
        status='returned' if poses else 'empty',
        protocol={
            k: _copy(protocol[k])
            for k in ('cpu', 'exhaustiveness', 'n_poses', 'energy_range', 'scoring')
        },
        input_indices=axes,
        input_sha256=hashes,
        poses=poses,
    )


def search_ledger(slots, sources, *, protocol=None):
    """Export only native order, positions, maps and search settings for every slot.

    Supply result.to_dict() records with writer maps or explicit 'not_admitted'
    and 'failed' statuses keyed by search ID. Send prepared receptor and graph
    files separately by digest after reviewing them for native reference data.
    For a registered panel supply its protocol and extend the slots with
    input_sha256 for both prepared files after chemistry review. Confirm
    water treatment during that review. Settings alone cannot establish it.
    """
    keys = [s['search_id'] for s in slots]
    _require(
        keys
        and all(isinstance(k, str) and k.strip() for k in keys)
        and len(keys) == len(set(keys))
        and set(keys) == set(sources),
        'Require one disposition per unique registered search.',
    )
    rows = [_search(s, sources[s['search_id']], protocol) for s in slots]
    return dict(schema='bindingmt.pose_choices.1', searches=rows)


def freeze_choices(panel, choices, policy_id):
    """Record one pose ID or explicit abstention per search under a named policy."""
    _require(
        isinstance(policy_id, str) and policy_id.strip(), 'Identify the frozen policy.'
    )
    rows = panel['searches']
    _require(
        len(rows) == len(choices) and set(choices) == {r['search_id'] for r in rows},
        'Keep all searches, including failures and abstentions.',
    )
    for r in rows:
        choice = choices[r['search_id']]
        _require(
            choice is None or choice in {p['pose_id'] for p in r['poses']},
            'Unknown pose choice.',
        )
    return dict(
        policy_id=policy_id, panel_sha256=_digest(panel), choices=_copy(choices)
    )


def evaluate_choices(panel, frozen, references):
    """Use private ordered heavy-atom maps and native positions at an inclusive 2 Å.

    References map each returned search to pose_indices, reference_indices
    and coordinates in reference_indices order. No fit or permutation. Only
    score searches with poses. Retain abstentions and unavailable searches.
    """
    _require(
        frozen == freeze_choices(panel, frozen['choices'], frozen['policy_id']),
        'The panel changed after choices were frozen.',
    )
    required = {r['search_id'] for r in panel['searches'] if r['poses']}
    _require(
        set(references) == required,
        'Require a private reference for every returned search.',
    )
    rows = []
    for row in panel['searches']:
        key = row['search_id']
        chosen = frozen['choices'][key]
        result = dict(
            search_id=key,
            status=row['status'],
            chosen=chosen,
            opportunity=None,
            change=None,
            poses=[],
        )
        rows.append(result)
        if not row['poses']:
            if row['status'] == 'empty':
                result['opportunity'] = 'no_recovery'
            continue
        ref = references[key]
        count = len(row['input_indices']['partner'])
        axis = _indices(ref['pose_indices'], count)
        target = _indices(ref['reference_indices'])
        _require(
            len(target) == len(axis), 'The ordered pose and reference maps disagree.'
        )
        observed = _xyz(ref['coordinates'], len(target))
        result['reference_sha256'] = _digest(ref)
        for p in row['poses']:
            xyz = _xyz(p['coordinates'], count)
            rms = bmt.DockingPose(xyz[axis, :]).get_rmsd(observed)
            value = float(puw.get_value(rms, to_unit='angstrom'))
            _require(np.isfinite(value), 'Nonfinite RMSD.')
            result['poses'].append(
                dict(
                    pose_id=p['pose_id'],
                    rank=p['rank'],
                    rmsd=value,
                    recovered=value <= 2,
                )
            )
        flags = {p['pose_id']: p['recovered'] for p in result['poses']}
        first = next(iter(flags.values()))
        if first:
            result['opportunity'] = (
                'first_at_risk' if not all(flags.values()) else 'first_safe'
            )
        else:
            result['opportunity'] = (
                'later_only' if any(flags.values()) else 'no_recovery'
            )
        if chosen is None:
            result['change'] = 'abstained'
        elif flags[chosen] == first:
            result['change'] = 'kept_success' if first else 'kept_miss'
        else:
            result['change'] = 'loss' if first else 'gain'

    def totals(axis, names):
        counts = Counter(r[axis] for r in rows)
        return {key: counts[key] for key in names} | {'unavailable': counts[None]}

    return dict(
        panel_sha256=frozen['panel_sha256'],
        choices_sha256=_digest(frozen),
        policy_id=frozen['policy_id'],
        submitted=len(rows),
        criterion=dict(
            unit='angstrom',
            cutoff=2,
            comparison='<=',
            alignment='none',
            symmetry='none',
        ),
        opportunity=totals(
            'opportunity', ('first_safe', 'first_at_risk', 'later_only', 'no_recovery')
        ),
        change=totals(
            'change', ('gain', 'loss', 'kept_success', 'kept_miss', 'abstained')
        ),
        rows=rows,
    )
