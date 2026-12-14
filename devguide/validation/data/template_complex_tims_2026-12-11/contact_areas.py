"""Development receiver for the 1TCD contact-area study. No geometry engine."""

import json
from collections import defaultdict
from hashlib import sha256
from math import fsum, isfinite

_MEASUREMENT = 'bindingmt.study.contact_areas@1'
_COMPARISON = 'bindingmt.study.area_overlap@1'


def digest(record):
    return sha256(
        json.dumps(
            record, sort_keys=True, allow_nan=False, separators=(',', ':')
        ).encode()
    ).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def measure(context, roles, evidence):
    """Reduce a complete heavy-context table to the two requested occurrences.

    rows are original atom pairs and areas in square angstroms. A role is
    a named occurrence, independent of residue numbering. Spectators remain
    in the geometry. Self rows are solvent exposure in this convention.
    """
    require(len(roles) == len(set(roles)) == 2, 'Require two distinct occurrences.')
    provider = {k: v for k, v in evidence.items() if k != 'rows'}
    record = dict(
        method=_MEASUREMENT,
        roles=roles,
        context=context,
        provider=provider,
        unit='angstrom**2',
        status='unavailable',
        pairs=None,
        total=None,
    )
    if evidence['status'] != 'evaluated' or not evidence['complete']:
        return dict(record, reason='incomplete_table')
    mode = evidence['direction']
    if mode not in ('once', 'mirrored'):
        return dict(record, reason='unsupported_direction')
    atoms = context['atom_indices']
    axes = dict(
        zip(
            atoms,
            zip(context['occurrences'], context['group_indices'], strict=True),
            strict=True,
        )
    )
    require(
        len(axes) == len(atoms) == len(context['radii_angstrom']),
        'Invalid atom inventory.',
    )
    require(evidence['context_sha256'] == digest(context), 'Changed occlusion context.')
    require(evidence['table_sha256'] == digest(evidence['rows']), 'Changed atom table.')
    groups = {
        role: sorted({g for side, g in axes.values() if role == side}) for role in roles
    }
    require(all(groups.values()), 'Missing partner.')
    seen = {}
    covered = set()
    cells = defaultdict(list)
    for i, j, value in evidence['rows']:
        require(
            type(i) is int and type(j) is int and i in axes and j in axes,
            'Unknown atom index.',
        )
        require(
            type(value) in (float, int) and isfinite(value) and value >= 0,
            'Invalid area.',
        )
        require((i, j) not in seen, 'Repeated atom pair.')
        seen[i, j] = value
        covered.update([i, j])
        if i == j:
            continue
        if (j, i) in seen:
            require(
                mode == 'mirrored' and seen[j, i] == value,
                'Unexpected or unequal reciprocal area.',
            )
            continue
        a, g = axes[i]
        b, h = axes[j]
        if [b, a] == roles:
            i, j, g, h = j, i, h, g
        elif [a, b] != roles:
            continue
        if value > 0:
            cells[g, h].append([i, j, value])
    require(covered == set(atoms), 'Incomplete atom inventory in this control.')
    if mode == 'mirrored':
        require(all((j, i) in seen for i, j in seen), 'Missing mirror.')
    pairs = [
        dict(groups=list(key), area=fsum(w[2] for w in rows), witnesses=sorted(rows))
        for key, rows in sorted(cells.items())
    ]
    total = fsum(p['area'] for p in pairs)
    sides = {}
    for k, role in enumerate(roles):
        sides[role] = [
            dict(
                group_index=g,
                area=fsum(p['area'] for p in pairs if p['groups'][k] == g),
                n_contact_pairs=sum(p['groups'][k] == g for p in pairs),
            )
            for g in groups[role]
        ]
    return dict(
        record,
        status='evaluated',
        pairs=pairs,
        sides=sides,
        total=total,
        n_group_pairs=len(groups[roles[0]]) * len(groups[roles[1]]),
        n_contact_pairs=len(pairs),
        n_atom_contacts=sum(len(p['witnesses']) for p in pairs),
    )


def _align(left, right, assignment):
    require(
        len(assignment) == 2
        and [r['left'] for r in assignment] == left['roles']
        and {r['right'] for r in assignment} == set(right['roles']),
        'Map both occurrences explicitly.',
    )
    maps = []
    for row in assignment:
        pairs = row['groups']
        require(
            pairs
            and all(
                len(pair) == 2 and all(type(x) is int for x in pair) for pair in pairs
            ),
            'Map at least one group on each side.',
        )
        for k, (report, role) in enumerate(
            [(left, row['left']), (right, row['right'])]
        ):
            axis = {g['group_index'] for g in report['sides'][role]}
            selected = {pair[k] for pair in pairs}
            require(
                len(selected) == len(pairs) and selected <= axis,
                'Invalid or repeated group in map.',
            )
        maps.append(dict(pairs))
    return maps


def compare(left, right, assignment):
    """Compute sum(min) / sum(max) on the explicit mapped product, once per pair."""
    record = dict(
        method=_COMPARISON,
        left_sha256=digest(left),
        right_sha256=digest(right),
        assignment=assignment,
        unit='angstrom**2',
        overlap=None,
        mapped_overlap=None,
    )
    if any(row['status'] != 'evaluated' for row in (left, right)):
        return dict(record, status='unavailable')
    if left['provider']['convention'] != right['provider']['convention'] or any(
        row['unit'] != record['unit'] or row['method'] != _MEASUREMENT
        for row in (left, right)
    ):
        return dict(record, status='incompatible')
    a, b = _align(left, right, assignment)
    inverse_a, inverse_b = ({v: k for k, v in m.items()} for m in (a, b))
    flip = assignment[0]['right'] != right['roles'][0]
    left_values, right_values = {}, {}
    unmapped = {'left': [], 'right': []}
    for pair in left['pairs']:
        i, j = pair['groups']
        if i in a and j in b:
            left_values[i, j] = pair['area']
        else:
            unmapped['left'].append([i, j])
    for pair in right['pairs']:
        i, j = pair['groups'][::-1] if flip else pair['groups']
        if i in inverse_a and j in inverse_b:
            right_values[inverse_a[i], inverse_b[j]] = pair['area']
        else:
            unmapped['right'].append(pair['groups'])
    cells = []
    for i, j in sorted(left_values.keys() | right_values.keys()):
        target = [a[i], b[j]]
        cells.append(
            dict(
                left=[i, j],
                right=target[::-1] if flip else target,
                left_area=left_values.get((i, j), 0.0),
                right_area=right_values.get((i, j), 0.0),
            )
        )
    values = [(r['left_area'], r['right_area']) for r in cells]
    numerator = fsum(min(x, y) for x, y in values)
    denominator = fsum(max(x, y) for x, y in values)
    n = len(a) * len(b)
    complete = n == left['n_group_pairs'] == right['n_group_pairs']
    ratio = numerator / denominator if denominator else None
    record.update(
        status='complete' if complete else 'partial',
        cells=cells,
        n_mapped=n,
        n_zero_on_both=n - len(cells),
        unmapped_contacts=unmapped,
        sum_min=numerator,
        sum_max=denominator,
        l1=fsum(abs(x - y) for x, y in values),
        mapped_overlap=ratio,
        overlap=ratio if complete else None,
    )
    for name, row, areas in [
        ('left', left, left_values),
        ('right', right, right_values),
    ]:
        record[name] = dict(
            total=row['total'],
            mapped_area=fsum(areas.values()),
            n_known_zero=n - len(areas),
            n_unmapped=row['n_group_pairs'] - n,
        )
    return record
