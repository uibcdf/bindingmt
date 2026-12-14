"""Compare signed contributions on explicitly corresponding residue axes."""

from collections.abc import Mapping
from numbers import Integral

from argdigest import arg_digest

from bindingmt._private.interface_records import _digest, _require
from bindingmt._private.serialization import json_copy
from bindingmt._private.smonitor import signal
from bindingmt.interface_energies import (
    _METHOD,
    _PROVIDER,
    _TERMS,
    _UNIT,
    _same_model,
    _verified,
)


def _mapping(rows, groups):
    _require(
        isinstance(rows, (list, tuple))
        and len(rows) == len(groups)
        and all(
            isinstance(row, (list, tuple))
            and len(row) == 2
            and all(
                isinstance(i, Integral) and not isinstance(i, bool) and i >= 0
                for i in row
            )
            for row in rows
        ),
        'group_maps',
        'Supply [local, common] group indices for every group.',
    )
    mapping = {int(i): int(j) for i, j in rows}
    _require(
        len(set(mapping.values())) == len(groups)
        and set(mapping) == {g['group_index'] for g in groups},
        'group_maps',
        'Cover each original group exactly once with a one-to-one map per partner.',
    )
    return mapping


def _align(report, declared, roles):
    sides = {s['name']: s['groups'] for s in report['sides']}
    _require(
        isinstance(declared, Mapping)
        and len(sides) == 2
        and set(sides) == set(declared) == set(roles),
        'group_maps',
        'Name both partners consistently across runs.',
    )
    maps = {name: _mapping(declared[name], sides[name]) for name in roles}
    projected = {}
    composition = []
    for name in roles:
        projected[name] = {
            maps[name][group['group_index']]: group['totals'] for group in sides[name]
        }
        composition.append(
            sorted(
                (maps[name][g['group_index']], g['group_name'], g['composition_sha256'])
                for g in sides[name]
            )
        )
    provider = report['provider']
    identity = report['model_identity']['observed']
    # A shared model digest alone does not certify partner assignment or residue identity.
    key = _digest(
        dict(
            system=provider['system_sha256'],
            chemistry=identity['chemistry_sha256'],
            recipe_sha256=identity['recipe_sha256'],
            recipe=provider['recipe'],
            state=report['chemical_state_index'],
            composition=composition,
            tolerance=provider['reference_tolerance'],
        )
    )
    forward = list(sides) == roles
    a, b = maps.values()
    index = {}
    for pos, (i, j) in enumerate(report['group_pairs']):
        if not forward:
            i, j = j, i
        index[(a[i], b[j])] = pos
    normalized = {
        name: [[i, j] for i, j in mapping.items()] for name, mapping in maps.items()
    }
    return key, normalized, dict(index=index, groups=projected)


def _table(columns, runs, sources, tolerance):
    """All columns are parallel to the supplied common pair or residue axis."""
    length = len(columns[runs[0]][_TERMS[0]])
    counts = []
    source_counts = []
    disagreement = {name: [] for name in _TERMS}
    for i in range(length):
        assessed = [run for run in runs if columns[run]['total_kj_mol'][i] is not None]
        counts.append(len(assessed))
        source_counts.append(len({sources[run] for run in assessed}))
        for name in _TERMS:
            values = [columns[run][name][i] for run in assessed]
            disagreement[name].append(
                None
                if len(values) < 2
                else min(values) < -tolerance and max(values) > tolerance
            )
    return dict(
        energies=columns,
        n_assessed=counts,
        n_assessed_sources=source_counts,
        sign_disagreement=disagreement,
    )


def _stratum(key, aligned, reports, roles, budget):
    runs = list(aligned)
    sources = {run: reports[run]['source_id'] for run in runs}
    provider = reports[runs[0]]['provider']
    identity = reports[runs[0]]['model_identity']['observed']
    tolerance = provider['reference_tolerance']['atol_kj_mol']
    union = set()
    for row in aligned.values():
        union.update(row['index'])
        _require(
            len(union) <= budget,
            'max_group_pairs',
            'The union exceeds the per-stratum pair budget.',
        )
    pairs = sorted(union)
    columns = {}
    for run, row in aligned.items():
        positions = [row['index'].get(pair) for pair in pairs]
        columns[run] = {
            name: [None if i is None else values[i] for i in positions]
            for name, values in reports[run]['energies'].items()
        }
    sides = []
    for name in roles:
        groups = sorted(aligned[runs[0]]['groups'][name])
        sums = {
            run: {
                term: [row['groups'][name][i][term] for i in groups] for term in _TERMS
            }
            for run, row in aligned.items()
        }
        sides.append(
            dict(
                name=name,
                group_indices=groups,
                **_table(sums, runs, sources, tolerance),
            )
        )
    return dict(
        stratum_sha256=key,
        recipe=provider['recipe'],
        recipe_sha256=identity['recipe_sha256'],
        chemistry_sha256=identity['chemistry_sha256'],
        chemical_state_index=reports[runs[0]]['chemical_state_index'],
        system_sha256=provider['system_sha256'],
        run_ids=runs,
        source_ids=list(dict.fromkeys(sources.values())),
        sign_tolerance_kj_mol=tolerance,
        group_pairs=[list(p) for p in pairs],
        **_table(columns, runs, sources, tolerance),
        sides=sides,
    )


@signal(tags=['api', 'interface', 'energy', 'comparison'])
@arg_digest(config='bindingmt._argdigest')
def compare_interface_energies(reports, *, group_maps, max_group_pairs=65536):
    """Align signed interaction evidence on explicitly mapped residue axes.

    Supply reports indexed by unique run ID. For each run, group_maps gives
    both named participants and complete [original, common] group index pairs.
    The first report determines partner order. Each stratum requires a shared
    System digest, effective recipe, chemical state, mapped composition and
    tolerance. Different geometries can share a stratum. Unavailable reports
    remain outside assessed denominators. max_group_pairs bounds each union.

    Each term has one signed value per run and common group pair, or null for
    unreported pairs. Residue sums always use the whole partner. Opposite signs
    must exceed the numerical tolerance. Distinct source labels count separately
    from runs and do not establish statistical independence.
    """
    _require(
        len(reports) >= 2 and all(isinstance(k, str) and k.strip() for k in reports),
        'reports',
        'Supply at least two named runs.',
    )
    _require(
        set(reports) == set(group_maps), 'group_maps', 'Supply maps for every run.'
    )
    runs = {}
    strata = {}
    unavailable = []
    roles = None
    for run, report in reports.items():
        _require(
            isinstance(report, Mapping)
            and report.get('method') == _METHOD
            and report.get('schema_version') == '0.1'
            and report.get('unit') == _UNIT
            and isinstance(report.get('provider'), dict)
            and report['provider'].get('energy_unit') == _UNIT
            and report['provider'].get('schema') == _PROVIDER
            and report.get('status') in ('evaluated', 'unevaluated')
            and report['status'] == report['provider'].get('status')
            and report.get('totals') == report['provider'].get('totals')
            and _verified(
                report.get('model_identity'),
                report.get('structure_index'),
                report.get('chemical_state_index'),
            )
            and _same_model(report['provider'], report['model_identity'])
            and report.get('content_sha256') == _digest(json_copy(report, 'reports')),
            'reports',
            'Use intact signed interface energy reports in kJ/mol.',
        )
        _require(
            len(report['group_pairs']) <= max_group_pairs,
            'max_group_pairs',
            'A report exceeds the pair budget.',
        )
        if roles is None:
            roles = [s['name'] for s in report['sides']]
        key, maps, aligned = _align(report, group_maps[run], roles)
        runs[run] = dict(
            source_id=report['source_id'],
            status=report['status'],
            reason=report['reason'],
            content_sha256=report['content_sha256'],
            totals=report['totals'],
            group_maps=maps,
            coordinates_nm_sha256=report['provider']['coordinates_nm_sha256'],
        )
        if report['status'] == 'evaluated':
            strata.setdefault(key, {})[run] = aligned
        else:
            unavailable.append(run)
    result = dict(
        schema_version='0.1',
        method='bindingmt.interface_energy_comparison@1',
        unit=_UNIT,
        participants=roles,
        runs=runs,
        unavailable_ids=unavailable,
        max_group_pairs=max_group_pairs,
        strata=[
            _stratum(key, rows, reports, roles, max_group_pairs)
            for key, rows in strata.items()
        ],
    )
    result['content_sha256'] = _digest(result)
    return json_copy(result, 'report')
