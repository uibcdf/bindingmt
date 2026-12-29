"""Offline summaries of explicitly selected, compatible redocking reports."""

from collections.abc import Mapping
from math import isfinite

import smonitor
from argdigest import arg_digest

from bindingmt._private.smonitor import ArgumentError
from bindingmt.evaluation import _digest, _json_copy


def _invalid(case_id, reason, argument='evaluations'):
    raise ArgumentError(arg_name=argument, reason=f'Case {case_id!r}: {reason}')


def _finite_number(value):
    if type(value) not in (int, float):
        return False
    try:
        return isfinite(value)
    except OverflowError:
        return False


def _number(value):
    return _finite_number(value) and value >= 0


def _positive_integer(value):
    return type(value) is int and value > 0


def _case_ids(mapping, argument):
    if any(not isinstance(key, str) or not key.strip() for key in mapping):
        raise ArgumentError(arg_name=argument, reason='Use nonempty string case IDs.')


def _validate_evaluation(report, case_id):
    """Check the saved numerical protocol and summaries, without molecular IO."""
    if not isinstance(report, Mapping):
        _invalid(case_id, 'Supply an evaluate_redocking report mapping.')
    report = _json_copy(report, 'evaluations')
    if (
        report.get('schema_version') != '1.0'
        or report.get('evaluation_type') != 'redocking'
    ):
        _invalid(case_id, 'Use an explicit redocking evaluation schema 1.0.')
    criterion = report.get('criterion')
    expected = {
        'metric': 'positional_rmsd',
        'unit': 'angstrom',
        'comparison': '<=',
        'alignment': 'none',
        'symmetry_correction': 'none',
        'coordinate_frame': 'caller_declared_shared_receptor_frame',
        'atom_scope': 'retained_pose_atoms',
        'top_n_basis': 'result_order',
    }
    if (
        not isinstance(criterion, dict)
        or set(criterion) != set(expected) | {'cutoff', 'atom_correspondence'}
        or any(criterion[key] != value for key, value in expected.items())
        or criterion['atom_correspondence']
        not in ('caller_declared_positional', 'verified_source_atom_keys')
        or not _number(criterion['cutoff'])
    ):
        _invalid(case_id, 'Unsupported comparison criterion or fixed angstrom unit.')

    reference = report.get('reference')
    if not isinstance(reference, dict) or reference.get('kind') not in (
        'coordinates',
        'pose',
        'molecular_system',
    ):
        _invalid(case_id, 'Supply the saved reference evidence.')
    coordinates = reference.get('coordinates')
    if (
        not isinstance(coordinates, dict)
        or coordinates.get('unit') != 'angstrom'
        or not isinstance(coordinates.get('value'), list)
        or not coordinates['value']
        or any(
            not isinstance(xyz, list)
            or len(xyz) != 3
            or any(not _finite_number(value) for value in xyz)
            for xyz in coordinates['value']
        )
    ):
        _invalid(case_id, 'Reference coordinates must declare finite angstrom values.')
    if reference.get('snapshot_sha256') != _digest(
        {key: value for key, value in reference.items() if key != 'snapshot_sha256'}
    ):
        _invalid(case_id, 'Reference snapshot digest disagrees with its record.')
    if not isinstance(reference.get('declared_info'), dict) or (
        reference['kind'] == 'coordinates'
    ) != (criterion['atom_correspondence'] == 'caller_declared_positional'):
        _invalid(case_id, 'Reference declarations disagree with correspondence policy.')

    rows = report.get('poses')
    if (
        not isinstance(rows, list)
        or type(report.get('n_poses')) is not int
        or report['n_poses'] != len(rows)
    ):
        _invalid(case_id, 'Pose count disagrees with the saved population.')
    for position, row in enumerate(rows, 1):
        if (
            not isinstance(row, dict)
            or type(row.get('position')) is not int
            or row['position'] != position
            or not _positive_integer(row.get('n_atoms'))
            or not _number(row.get('rmsd'))
            or type(row.get('recovered')) is not bool
            or row['recovered'] != (row['rmsd'] <= criterion['cutoff'])
        ):
            _invalid(
                case_id, 'Pose position, count or recovery disagrees with its RMSD.'
            )
        if (
            'rank' not in row
            or row['rank'] is not None
            and not _positive_integer(row['rank'])
        ):
            _invalid(case_id, 'Declared ranks must be positive integers or None.')
        for field in ('pose_id', 'partner_state_id', 'receptor_state_id'):
            if field not in row or (
                row[field] is not None
                and (not isinstance(row[field], str) or not row[field].strip())
            ):
                _invalid(
                    case_id, 'Preserve explicit pose/state identities, including None.'
                )
        if row['n_atoms'] != rows[0]['n_atoms'] or (
            criterion['atom_correspondence'] == 'caller_declared_positional'
            and row['n_atoms'] != len(coordinates['value'])
        ):
            _invalid(
                case_id, 'Pose atom counts disagree with the comparison population.'
            )
    first = rows[0] if rows else None
    closest = min(rows, key=lambda row: row['rmsd']) if rows else None
    if (
        'first_pose' not in report
        or 'closest_pose' not in report
        or _digest(report['first_pose']) != _digest(first)
        or _digest(report['closest_pose']) != _digest(closest)
    ):
        _invalid(
            case_id, 'First/closest pose summaries disagree with current positions.'
        )
    top_n = report.get('top_n')
    if not isinstance(top_n, list) or not top_n:
        _invalid(case_id, 'Supply nonempty saved top-N requests.')
    requested = []
    for entry in top_n:
        if (
            not isinstance(entry, dict)
            or set(entry) != {'requested', 'considered', 'recovered'}
            or not _positive_integer(entry['requested'])
            or entry['requested'] in requested
            or type(entry['considered']) is not int
            or entry['considered'] != min(entry['requested'], len(rows))
            or type(entry['recovered']) is not bool
            or entry['recovered']
            != any(row['recovered'] for row in rows[: entry['requested']])
        ):
            _invalid(
                case_id,
                'Top-N requests/counts/recovery disagree with pose observations.',
            )
        requested.append(entry['requested'])
    context, evaluator = report.get('context'), report.get('evaluator')
    # Original schema-1.0 reports retain their actual pre-rename producer key.
    # Do not translate it or equate it with the current evaluator identity.
    producer_fields = (
        {'bindingmt_version', 'dockingmt_version'} & evaluator.keys()
        if isinstance(evaluator, dict)
        else set()
    )
    if (
        not isinstance(context, dict)
        or not isinstance(evaluator, dict)
        or not {'backend', 'backend_version', 'protocol_info', 'preparation'}
        <= context.keys()
        or len(producer_fields) != 1
        or not {'molsysmt_version', 'rmsd_function'} <= evaluator.keys()
        or not isinstance(context['protocol_info'], dict)
        or context['preparation'] is not None
        and not isinstance(context['preparation'], dict)
        or any(
            context[field] is not None
            and (not isinstance(context[field], str) or not context[field].strip())
            for field in ('backend', 'backend_version')
        )
        or any(
            not isinstance(evaluator[field], str) or not evaluator[field].strip()
            for field in (*producer_fields, 'molsysmt_version', 'rmsd_function')
        )
        or evaluator['rmsd_function'] != 'molsysmt.structure.get_rmsd'
    ):
        _invalid(
            case_id, 'Preserve method/protocol/preparation/evaluator declarations.'
        )
    policy = {
        'criterion': criterion,
        'top_n': requested,
        'evaluator': evaluator,
        'backend': context['backend'],
        'backend_version': context['backend_version'],
        'protocol_info': context['protocol_info'],
        'preparation': context['preparation'],
    }
    return report, policy


def _pose_summary(row):
    if row is None:
        return None
    return {
        field: row[field]
        for field in (
            'position',
            'pose_id',
            'rank',
            'partner_state_id',
            'receptor_state_id',
            'n_atoms',
            'rmsd',
            'recovered',
        )
    }


def _recovery_counts(n_recovered, n_evaluated, n_failed):
    """Keep observed nonrecovery and unknown failures in distinct counts."""
    return {
        'n_recovered': n_recovered,
        'n_not_recovered': n_evaluated - n_recovered,
        'n_unknown': n_failed,
        'fraction_of_evaluated': n_recovered / n_evaluated,
        'fraction_of_submitted': n_recovered / (n_evaluated + n_failed),
    }


@smonitor.signal(tags=['api', 'analysis', 'redocking', 'aggregation'])
@arg_digest(config='bindingmt._argdigest')
def summarize_redocking(
    evaluations: Mapping, *, failures: Mapping | None = None
) -> dict:
    """Summarize one compatible cohort of saved redocking evaluation reports.

    ``evaluations`` maps caller case IDs to evaluate_redocking schema 1.0 reports.
    ``failures`` uses disjoint case IDs and records ``stage``, ``error`` (the
    type/message/code summary used by DockingOutcome), and optional ``context``.
    Invalid reports raise; this function never captures execution exceptions.

    Require exactly equal criteria, ordered top-N requests, evaluator identity,
    backend/version, protocol and preparation declarations. This conservative
    admission does not certify scientific comparability; unknowns stay unknown.
    Different inputs, references and search domains remain case-specific.

    Original schema-1.0 evaluator metadata may use the historical producer key
    ``dockingmt_version`` instead of ``bindingmt_version``. Require exactly one;
    preserve its identity/value and compare the complete mapping without aliases.

    Count empty results as evaluated/nonrecovered. Failed cases have unknown
    recovery, separate from observed nonrecovery. Fractions explicitly name
    evaluated or submitted denominators, and are None for zero denominators.
    ``any_returned`` reports recovery anywhere in each complete returned set,
    independently of requested top-N. Empty/all-failure collections have no
    inferred policy or top-N statistics, and ``any_returned=None``.

    Return detached finite JSON with compact cases and original-report hashes.
    Retain original reports separately. No molecular operations, reranking,
    engine execution or viewer access occurs, and no dataset certification is
    inferred from these observations. Mapping order is kept within each input.
    """
    failures = failures if failures is not None else {}
    _case_ids(evaluations, 'evaluations')
    _case_ids(failures, 'failures')
    if evaluations.keys() & failures.keys():
        raise ArgumentError(
            arg_name='failures',
            reason='Evaluated and failed case IDs must be disjoint.',
        )
    policy = None
    cases = []
    counts = []
    empty = 0
    n_any_recovered = 0
    for case_id, original in evaluations.items():
        report, current = _validate_evaluation(original, case_id)
        if policy is None:
            policy = current
            counts = [0] * len(report['top_n'])
        elif _digest(current) != _digest(policy):
            _invalid(
                case_id,
                'Incompatible comparison/method/protocol/preparation declarations; summarize separately.',
            )
        for index, entry in enumerate(report['top_n']):
            counts[index] += entry['recovered']
        empty += report['n_poses'] == 0
        n_any_recovered += bool(
            report['closest_pose'] and report['closest_pose']['recovered']
        )
        cases.append(
            {
                'case_id': case_id,
                'status': 'evaluated',
                'evaluation_sha256': _digest(report),
                'n_poses': report['n_poses'],
                'first_pose': _pose_summary(report['first_pose']),
                'closest_pose': _pose_summary(report['closest_pose']),
                'top_n': report['top_n'],
                'reference': {
                    'kind': report['reference']['kind'],
                    'snapshot_sha256': report['reference']['snapshot_sha256'],
                    'n_atoms': len(report['reference']['coordinates']['value']),
                    'declared_info': report['reference']['declared_info'],
                },
                # Common declarations are retained once in the summary policy.
                'context': {
                    key: value
                    for key, value in report['context'].items()
                    if key
                    not in (
                        'backend',
                        'backend_version',
                        'protocol_info',
                        'preparation',
                    )
                },
            }
        )
    for case_id, original in failures.items():
        failure = _json_copy(original, 'failures')
        if (
            not isinstance(failure, dict)
            or not {'stage', 'error'} <= failure.keys()
            or not failure.keys() <= {'stage', 'error', 'context'}
            or not isinstance(failure['stage'], str)
            or not failure['stage'].strip()
            or not isinstance(failure.get('context', {}), dict)
        ):
            _invalid(
                case_id,
                'Declare a nonempty stage, typed error and optional context.',
                'failures',
            )
        error = failure['error']
        # Reuse the public outcome's typed-summary admission; no result is created.
        from bindingmt.core.outcome import DockingOutcome

        error = DockingOutcome(0, error=error).error
        cases.append(
            {
                'case_id': case_id,
                'status': 'failed',
                'recovery': 'unknown',
                'stage': failure['stage'],
                'error': error,
                'context': failure.get('context', {}),
            }
        )
    n_evaluated, n_failed = len(evaluations), len(failures)
    n_submitted = n_evaluated + n_failed
    from bindingmt._version import __version__

    return _json_copy(
        {
            'schema_version': '1.0',
            'summary_type': 'redocking_collection',
            'interpretation': 'observations_in_caller_selected_cases',
            'compatibility': 'exact_recorded_declarations',
            'policy': policy,
            'n_submitted': n_submitted,
            'n_evaluated': n_evaluated,
            'n_failed': n_failed,
            'n_empty_results': empty,
            'evaluation_coverage': n_evaluated / n_submitted if n_submitted else None,
            'any_returned': _recovery_counts(n_any_recovered, n_evaluated, n_failed)
            if policy is not None
            else None,
            'top_n': [
                {
                    'requested': n,
                    **_recovery_counts(count, n_evaluated, n_failed),
                }
                for n, count in zip(
                    policy['top_n'] if policy is not None else [], counts
                )
            ],
            'cases': cases,
            'summarizer': {
                'bindingmt_version': __version__,
            },
        },
        'evaluations',
    )


def _paired_population(first, second, case_id):
    """The same molecular reference can cover different retained H subsets."""
    from bindingmt.core.results import _atom_key, _valid_atom_keys

    reference = first['reference']
    positional = reference['kind'] == 'coordinates'
    allowed = None
    if not positional:
        keys = reference.get('atom_keys')
        size = len(reference['coordinates']['value'])
        if not _valid_atom_keys(keys, size):
            _invalid(case_id, 'Supply the reference atom identities.')
        indices = reference.get('selected_atom_indices')
        if reference['kind'] == 'pose':
            indices = list(range(size))
        if (
            not isinstance(indices, list)
            or not indices
            or any(type(i) is not int or not 0 <= i < size for i in indices)
            or len(set(indices)) != len(indices)
        ):
            _invalid(case_id, 'Supply the selected reference atom indices.')
        allowed = {_atom_key(keys[i]) for i in indices}

    populations = set()
    for report in (first, second):
        for row in report['poses']:
            keys = row.get('atom_keys')
            if positional and keys is None:
                populations.add(None)
                continue
            if not _valid_atom_keys(keys, row['n_atoms']):
                _invalid(case_id, 'Supply the measured atom identities.')
            axis = tuple(map(_atom_key, keys))
            if positional:
                populations.add(axis)
            else:
                measured = frozenset(axis)
                if not measured <= allowed or any(
                    key[2] != 'H' or reference['kind'] == 'pose'
                    for key in allowed - measured
                ):
                    _invalid(
                        case_id, 'Pose atom identities disagree with the reference.'
                    )
                populations.add(measured)
    if len(populations) > 1:
        _invalid(case_id, 'Use the same measured atoms within a pair.')


def _paired_policy(policy, case_id):
    common = {key: policy[key] for key in ('criterion', 'top_n', 'evaluator')}
    method = {key: value for key, value in policy.items() if key not in common}
    protocol = method['protocol_info'].copy()
    method['protocol_info'] = protocol
    seed = protocol.get('seed')
    if seed is not None:
        if not _positive_integer(seed):
            _invalid(case_id, 'Use a positive seed when declared.')
        del protocol['seed']
    common['paired_seeds'] = seed is not None
    return common, method, seed


def _paired_observation(report):
    return {
        'evaluation_sha256': _digest(report),
        'n_poses': report['n_poses'],
        'closest_position': report['closest_pose']['position']
        if report['closest_pose']
        else None,
        'first_recovered_position': next(
            (row['position'] for row in report['poses'] if row['recovered']), None
        ),
    }


def _paired_recovery(pairs, n=None):
    groups = {'both': [], 'baseline_only': [], 'candidate_only': [], 'neither': []}
    for pair in pairs:
        a, b = (
            pair[arm]['first_recovered_position'] for arm in ('baseline', 'candidate')
        )
        baseline = a is not None and (n is None or a <= n)
        candidate = b is not None and (n is None or b <= n)
        if baseline:
            key = 'both' if candidate else 'baseline_only'
        else:
            key = 'candidate_only' if candidate else 'neither'
        groups[key].append(pair['case_id'])
    return groups


@smonitor.signal(tags=['api', 'analysis', 'redocking', 'comparison'])
@arg_digest(config='bindingmt._argdigest')
def compare_redocking(
    baseline_evaluations: Mapping, candidate_evaluations: Mapping
) -> dict:
    """Compare matched saved redocking evaluations in baseline case order.

    Supply two nonempty mappings of identical case IDs to schema 1.0
    ``evaluate_redocking`` reports. All reports must share the positional
    criterion, evaluator and ordered top-N requests. The reference snapshot
    and measured atom population must agree within each pair. Known atom
    keys in positional reports must also agree in order.

    Protocol, backend and preparation may differ between arms. Within an
    arm their declarations must be constant except for a positive top-level
    protocol seed, which must match its partner and is recorded per case.
    Use paired seeds throughout or leave randomization unknown throughout.

    Return detached JSON listing case IDs recovered in both, one or neither
    arm for each requested N and across all returned poses. Positions are
    one-based in result order. Empty results count as misses. Missing and
    failed evaluations are rejected. Preserve the original reports by hash.
    No engine, reranking, symmetry metric or statistical inference is used.
    Pairing, chemistry and a shared receptor frame remain caller declarations.
    """
    _case_ids(baseline_evaluations, 'baseline_evaluations')
    _case_ids(candidate_evaluations, 'candidate_evaluations')
    if (
        not baseline_evaluations
        or baseline_evaluations.keys() != candidate_evaluations.keys()
    ):
        raise ArgumentError(
            arg_name='candidate_evaluations',
            reason='Supply the same nonempty set of evaluated case IDs on both sides.',
        )
    common = None
    methods = {}
    pairs = []
    for case_id, original in baseline_evaluations.items():
        first, left = _validate_evaluation(original, case_id)
        second, right = _validate_evaluation(candidate_evaluations[case_id], case_id)
        reference = first['reference']['snapshot_sha256']
        if reference != second['reference']['snapshot_sha256']:
            _invalid(case_id, 'Use the same reference snapshot within a pair.')
        _paired_population(first, second, case_id)
        pair = {'case_id': case_id, 'reference_sha256': reference}
        for arm, report, policy in (
            ('baseline', first, left),
            ('candidate', second, right),
        ):
            current, method, seed = _paired_policy(policy, case_id)
            if common is None:
                common = current
            elif _digest(common) != _digest(current):
                _invalid(
                    case_id,
                    'Match the criterion, evaluator, seed policy and ordered top-N requests.',
                )
            pair[arm] = _paired_observation(report)
            if arm == 'baseline':
                pair['seed'] = seed
            elif seed != pair['seed']:
                _invalid(case_id, 'Match the seed within each pair.')
            if arm not in methods:
                methods[arm] = method
            elif _digest(methods[arm]) != _digest(method):
                _invalid(
                    case_id,
                    f'Keep the {arm} method fixed across cases except for seed.',
                )
        pairs.append(pair)
    from bindingmt._version import __version__

    return {
        'schema_version': '1.0',
        'comparison_type': 'paired_redocking',
        'policy': common,
        'methods': methods,
        'n_pairs': len(pairs),
        'pairs': pairs,
        'top_n': [
            {'requested': n, **_paired_recovery(pairs, n)} for n in common['top_n']
        ],
        'any_returned': _paired_recovery(pairs),
        'comparator': {'bindingmt_version': __version__},
    }
