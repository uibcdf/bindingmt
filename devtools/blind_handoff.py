"""Provider side of the registered BindingMT #130 / PharmacophoreMT #214 exchange.

Use only for the registered six-target control. Review the states, writer
maps, donor eligibility and source frame before freezing each input. Keep
all source captures, inventories, references and digests on the producer side.
"""

import json
from collections import Counter
from hashlib import sha256

import molsysmt as msm
import numpy as np
import pyunitwizard as puw

import bindingmt as bmt
from devtools.pose_choices import (
    _require,
    _xyz,
    evaluate_choices,
    freeze_choices,
    search_ledger,
)

_REGISTRATION = 'cd41d3c42c9f4b3c699dc09f8a96a78dd5ed2fdde63d48785aa5dba0f25c07cf'
_DISPOSITION = {
    'not_admitted': 'unavailable',
    'failed': 'engine_failed',
    'preparation_failed': 'preparation_failed',
}
_HEAVY = {'C', 'O', 'N', 'P', 'S', 'F', 'Cl', 'Br', 'I', 'B'}


def _bytes(data):
    return (json.dumps(data, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()


def _write(file, data):
    raw = _bytes(data)
    with file.open('xb') as stream:
        stream.write(raw)
    return sha256(raw).hexdigest()


def _unique(pairs):
    _require(len(dict(pairs)) == len(pairs), 'Repeated JSON field.')
    return dict(pairs)


def _load(raw):
    return json.loads(raw, object_pairs_hook=_unique)


def _donors(inventory, receptor, unit):
    if inventory is None:
        return None
    _require(isinstance(inventory, list), 'Supply donor pairs, an empty list or None.')
    rows = []
    seen = set()
    parents = {}
    written = set(receptor)
    for pair in inventory:
        d, h = pair['heavy_index'], pair['hydrogen_index']
        _require(
            all(type(i) is int and i in written for i in (d, h))
            and d != h
            and h not in seen
            and h not in parents
            and d not in seen
            and pair['element'] in ('O', 'N'),
            'Check donor identities against the written receptor.',
        )
        seen.add(h)
        xyz = _xyz(pair['coordinates'], 2)
        values = puw.get_value(xyz, to_unit=unit).tolist()
        identity = (pair['element'], values[0])
        _require(
            parents.setdefault(d, identity) == identity, 'Inconsistent donor parent.'
        )
        rows.append(
            dict(
                heavy_id=f'R{d}',
                hydrogen_id=f'R{h}',
                element=pair['element'],
                xyz=values,
            )
        )
    if rows:
        pairs = puw.quantity([[r['xyz'] for r in rows]], unit)
        lengths = msm.structure.get_distances(
            pairs[:, :, 0, :],
            molecular_system_2=pairs[:, :, 1, :],
            pairs=True,
            pbc=False,
        )
        nm = puw.get_value(lengths, to_unit='nm')
        _require(np.all((nm > 0.07) & (nm < 0.14)), 'Invalid donor bond length.')
    return rows


def _projection(row, box, inventory, unit):
    axes = row['input_indices']
    elements = inventory['partner_elements']
    _require(
        set(elements) == {str(i) for i in axes['partner']}
        and all(e in _HEAVY or e == 'H' for e in elements.values()),
        'Map every written ligand atom to a reviewed element.',
    )
    ordered = [elements[str(i)] for i in axes['partner']]
    ix = [i for i, e in enumerate(ordered) if e != 'H']
    _require(ix, 'No mapped ligand heavy atoms.')
    expected = inventory['backend_box']
    _require(
        all(box[k] == expected[k] for k in ('center', 'size', 'unit')),
        'Captured box differs from the frozen backend box.',
    )
    center, size = puw.get_value(
        puw.quantity([box['center'], box['size']], box['unit']), to_unit=unit
    )
    _require(
        np.shape(center) == (3,)
        and np.isfinite([center, size]).all()
        and np.all(size > 0),
        'Invalid search box.',
    )
    poses = []
    for pose in row['poses']:
        xyz = _xyz(pose['coordinates'], len(ordered))
        poses.append(
            dict(
                pose_id=pose['pose_id'],
                rank=pose['rank'],
                xyz=puw.get_value(xyz, to_unit=unit)[ix, :].tolist(),
            )
        )
    return dict(
        unit=unit,
        box_center=center.tolist(),
        heavy_ids=[f'L{axes["partner"][i]}' for i in ix],
        elements=[ordered[i] for i in ix],
        poses=poses,
        donors=_donors(inventory['donors'], axes['receptor'], unit),
    ), ix


def _project(registration, sources, reviewed, unit):
    raw = registration.read_bytes()
    _require(sha256(raw).hexdigest() == _REGISTRATION, 'Wrong panel registration.')
    _require(unit in ('nm', 'angstrom'), 'Use nm or angstrom for this receiver.')
    plan = _load(raw)
    slots = plan['slots']
    _require(
        set(sources) == {s['search_id'] for s in slots}, 'Require all registered slots.'
    )
    inputs = {}
    for slot in slots:
        key = slot['search_id']
        source = sources[key]
        if isinstance(source, str):
            _require(source in _DISPOSITION, 'Unknown admission or engine status.')
            inputs[key] = 'failed' if source == 'failed' else 'not_admitted'
        else:
            slot['input_sha256'] = reviewed[slot['key']]['input_sha256']
            inputs[key] = source
    panel = search_ledger(slots, inputs, protocol=plan['protocol'])
    searches = []
    axes = {}
    observed = {}
    for slot, row in zip(slots, panel['searches'], strict=True):
        key = row['search_id']
        source = sources[key]
        status = _DISPOSITION[source] if isinstance(source, str) else row['status']
        item = dict(search_id=key, status=status)
        if not isinstance(source, str):
            target = slot['key']
            actual = row['input_indices']
            pinned = reviewed[target].get('input_indices', actual)
            _require(
                actual == pinned == observed.setdefault(target, actual),
                'Changed writer map for a registered target.',
            )
            record, axis = _projection(
                row, source['provenance']['backend_box'], reviewed[slot['key']], unit
            )
            if row['poses']:
                item.update(record)
                axes[key] = (slot['key'], axis)
        searches.append(item)
    return dict(slots=searches), panel, axes


def write_searches(registration, sources, reviewed, destination, *, unit='angstrom'):
    """Write the blind table only. Return its exact file digest.

    Pass the path to the original registration, a source per search and
    one reviewed inventory per admitted target (shared across seeds).
    Inventory keys are input_sha256, backend_box, partner_elements keyed
    by stringified input index, and donors (None, [] or reviewed pairs).
    Donor pairs supply heavy_index, hydrogen_index, element and coordinates.
    Include input_indices with the complete ordered receptor and partner
    axes to check every capture against the pre-search writer maps.
    Older inventories can only check consistency across seeds.
    Use input indices for all identities and the native receptor frame.
    """
    searches, _, _ = _project(registration, sources, reviewed, unit)
    return _write(destination, searches)


def _check_choices(table, searches, choices, digest):
    raw = choices.read_bytes()
    _require(
        sha256(raw).hexdigest() == digest, 'Choices differ from the recorded digest.'
    )
    frozen = _load(raw)
    data = searches.read_bytes()
    _require(
        frozen['registration'] == _REGISTRATION
        and data == _bytes(table)
        and frozen['search_sha256'] == sha256(data).hexdigest(),
        'Changed registration or search table.',
    )
    for query, answer in zip(table['slots'], frozen['slots'], strict=True):
        selected = answer.get('choices')
        if query['status'] == 'returned':
            _require(
                type(selected) is dict
                and set(selected) == {'first', 'center', 'directional'}
                and selected['first'] == 1
                and all(
                    (
                        rank is None
                        if rule == 'directional' and query['donors'] is None
                        else type(rank) is int and 0 <= rank <= len(query['poses'])
                    )
                    for rule, rank in selected.items()
                ),
                'Missing or invalid committed choices.',
            )
        else:
            _require(selected is None, 'Unexpected choice without returned poses.')
        _require(
            all(
                query.get(k) == answer.get(k)
                for k in ('search_id', 'status', 'heavy_ids')
            )
            and all(type(p['rank']) is int for p in answer['poses'])
            and [(p['pose_id'], p['rank']) for p in query.get('poses', [])]
            == [(p['pose_id'], p['rank']) for p in answer['poses']],
            'Mismatch between choices and returned poses.',
        )
    return frozen


def _mask_changes(answer):
    """Count eligibility changes even when the earliest eligible rank agrees."""
    poses = answer['poses']
    if not any('center' in p or 'directional' in p for p in poses):
        return None
    selected = answer['choices']
    for rule in ('center', 'directional'):
        _require(all(rule in pose for pose in poses), 'Incomplete eligibility mask.')
        flags = [p[rule] for p in poses]
        if selected[rule] is None:
            _require(all(f is None for f in flags), 'Unexpected eligibility mask.')
            return None
        _require(
            all(type(f) is bool for f in flags)
            and next((i for i, ok in enumerate(flags, 1) if ok), 0) == selected[rule],
            'Eligibility and the chosen rank disagree.',
        )
    return sum(p['center'] != p['directional'] for p in poses)


def _choice_counts(rows):
    comparable = [r for r in rows if r['agreement'] is not None]
    masks = [r for r in rows if r['changed_poses'] is not None]
    return dict(
        status=dict(Counter(r['status'] for r in rows)),
        returned=sum(r['returned'] > 0 for r in rows),
        singletons=sum(r['returned'] == 1 for r in rows),
        two_poses=sum(r['returned'] == 2 for r in rows),
        comparable=len(comparable),
        agree=sum(r['agreement'] for r in comparable),
        rank_disagreements=sum(not r['agreement'] for r in comparable),
        comparable_masks=len(masks),
        comparable_poses=sum(r['returned'] for r in masks),
        mask_disagreements=sum(r['changed_poses'] > 0 for r in masks),
        changed_poses=sum(r['changed_poses'] for r in masks),
        switches={
            name: sum((r['choices'][name] or 0) > 1 for r in rows if r['choices'])
            for name in ('center', 'directional')
        },
        abstentions={
            name: sum(r['choices'][name] == 0 for r in rows if r['choices'])
            for name in ('center', 'directional')
        },
    )


def inspect_choices(registration, searches, choices, digest):
    """Describe opportunities to switch pose without access to a reference.

    Use only the registered two-pose exchange, the search export and the
    committed choices. Retain every slot. A zero is an abstention, whereas
    a missing directional decision cannot count as agreement. Distances
    compare the two returned heavy-atom rows in their original frame.
    Full eligibility masks and selected ranks have separate denominators.
    A missing mask has no observable eligibility changes.
    """
    raw = registration.read_bytes()
    _require(sha256(raw).hexdigest() == _REGISTRATION, 'Wrong panel registration.')
    slots = _load(raw)['slots']
    table = _load(searches.read_bytes())
    frozen = _check_choices(table, searches, choices, digest)
    rows = []
    for slot, query, answer in zip(slots, table['slots'], frozen['slots'], strict=True):
        key = slot['search_id']
        status = query['status']
        _require(key == query['search_id'], 'Changed slot order.')
        poses = query.get('poses', [])
        row = dict(
            search_id=key,
            target=slot['key'],
            status=status,
            returned=len(poses),
            separation_angstrom=None,
            choices=None,
            agreement=None,
            changed_poses=None,
        )
        rows.append(row)
        if status != 'returned':
            _require(
                status in {*_DISPOSITION.values(), 'empty'} and not poses,
                'Invalid slot without returns.',
            )
            continue
        axis = query['heavy_ids']
        unit = query['unit']
        _require(
            unit in ('nm', 'angstrom')
            and 1 <= len(poses) <= 2
            and len(set(axis)) == len(axis) == len(query['elements']) > 0
            and all(e in _HEAVY for e in query['elements'])
            and len({p['pose_id'] for p in poses}) == len(poses)
            and all(
                type(p['rank']) is int
                and p['rank'] == i
                and isinstance(p['pose_id'], str)
                and p['pose_id']
                for i, p in enumerate(poses, 1)
            ),
            'Invalid heavy axis or pose order.',
        )
        xyz = [_xyz(dict(value=p['xyz'], unit=unit), len(axis)) for p in poses]
        if len(poses) == 2:
            distance = bmt.DockingPose(xyz[0]).get_rmsd(xyz[1])
            row['separation_angstrom'] = float(
                puw.get_value(distance, to_unit='angstrom')
            )
        selected = answer['choices']
        row['choices'] = selected
        row['changed_poses'] = _mask_changes(answer)
        if selected['directional'] is not None:
            row['agreement'] = selected['center'] == selected['directional']
    return dict(
        registration=_REGISTRATION,
        search_sha256=frozen['search_sha256'],
        choices_sha256=digest,
        slots=rows,
        targets={
            target: _choice_counts([r for r in rows if r['target'] == target])
            for target in sorted({r['target'] for r in rows})
        },
        **_choice_counts(rows),
    )


def write_outcomes(
    registration,
    sources,
    reviewed,
    searches,
    choices,
    digest,
    references,
    destination,
    *,
    unit='angstrom',
):
    """After the choice commitment, read private maps and write RMSDs only.

    The receiver owns rule execution and verifies its choices again. Use
    the independently recorded choice digest. Supply the references path
    separately. Each returned search needs its private pose and reference
    axes with ordered coordinates, or explicit null for unavailable data.
    Alternatively supply a dictionary of registration target keys to paths
    for targets with returns. Read each target reference once after checking
    the commitment and use that same reference across its seeds.
    """
    table, panel, axes = _project(registration, sources, reviewed, unit)
    _check_choices(table, searches, choices, digest)
    if isinstance(references, dict):
        targets = {target for target, _ in axes.values()}
        _require(set(references) == targets, 'Expected one file per returned target.')
        by_target = {key: _load(path.read_bytes()) for key, path in references.items()}
        refs = {name: by_target[target] for name, (target, _) in axes.items()}
    else:
        refs = _load(references.read_bytes())
    _require(set(refs) == set(axes), 'Account for each returned search privately.')
    per_target = {}
    for key, (target, axis) in axes.items():
        ref = refs[key]
        if ref is not None:
            _require(
                ref['pose_indices'] == axis
                and ref == per_target.setdefault(target, ref),
                'Use the same registered heavy correspondence and reference across seeds.',
            )
    available = {k: r for k, r in refs.items() if r is not None}
    measured = {}
    if available:
        subset = dict(
            panel,
            searches=[r for r in panel['searches'] if r['search_id'] in available],
        )
        control = freeze_choices(subset, dict.fromkeys(available), 'measurement-only')
        result = evaluate_choices(subset, control, available)
        measured = {
            (r['search_id'], p['pose_id']): p['rmsd']
            for r in result['rows']
            for p in r['poses']
        }
    rows = []
    for query in table['slots']:
        key = query['search_id']
        poses = [
            dict(
                pose_id=p['pose_id'],
                rank=p['rank'],
                rmsd_angstrom=measured.get((key, p['pose_id'])),
            )
            for p in query.get('poses', [])
        ]
        rows.append(
            dict(
                search_id=key,
                status=query['status'],
                heavy_ids=query.get('heavy_ids'),
                poses=poses,
            )
        )
    return _write(destination, dict(slots=rows))
