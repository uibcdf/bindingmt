"""Independent cohort, denominator and offline admission controls."""

import hashlib
import json
import subprocess
import sys
from copy import deepcopy
from pathlib import Path

import molsysmt as msm
import numpy as np
import pytest
import pyunitwizard as puw

import bindingmt as bmt
from bindingmt._private.smonitor import ArgumentError


def make_report(distances=(4, 1), *, top_n=(1, 2, 5), n_atoms=2):
    reference = puw.quantity([[index, 0, 0] for index in range(n_atoms)], 'angstrom')
    poses = [
        bmt.DockingPose(
            puw.quantity(
                [[distance + atom, 0, 0] for atom in range(n_atoms)], 'angstrom'
            ),
            pose_id=f'pose_{index}',
            rank=10 - index,
        )
        for index, distance in enumerate(distances, 1)
    ]
    result = bmt.DockingResult(
        poses,
        protocol_info={'seed': 42, 'cpu': 1},
        problem_info={'metadata': {'fixture': ['analytical translations']}},
        provenance={
            'backend': 'declared_control',
            'backend_version': '1',
            'preparation': {'partner': {'assessment': 'unassessed'}},
        },
    )
    return bmt.evaluate_redocking(
        result,
        reference,
        rmsd_cutoff=puw.quantity(2, 'angstrom'),
        top_n=top_n,
        reference_info={'fixture': ['declared coordinate reference']},
    )


def failure():
    outcome = bmt.DockingOutcome(
        0,
        error={
            'type': 'builtins.RuntimeError',
            'message': 'fixture failure',
            'code': None,
        },
    )
    return {
        'stage': 'evaluation',
        'error': outcome.error,
        'context': {'origin': ['explicit fixture']},
    }


def digest(record):
    return hashlib.sha256(
        json.dumps(
            record, sort_keys=True, separators=(',', ':'), allow_nan=False
        ).encode()
    ).hexdigest()


def test_independent_denominators_empty_cases_and_pose_identity():
    inputs = {
        'later': make_report(),
        'empty': make_report(()),
        'first': make_report((0,)),
    }
    failures = {'missing': failure()}
    summary = bmt.summarize_redocking(inputs, failures=failures)
    assert (summary['n_submitted'], summary['n_evaluated'], summary['n_failed']) == (
        4,
        3,
        1,
    )
    assert summary['n_empty_results'] == 1
    assert summary['evaluation_coverage'] == 0.75
    assert summary['top_n'] == [
        {
            'requested': 1,
            'n_recovered': 1,
            'n_not_recovered': 2,
            'n_unknown': 1,
            'fraction_of_evaluated': 1 / 3,
            'fraction_of_submitted': 1 / 4,
        },
        {
            'requested': 2,
            'n_recovered': 2,
            'n_not_recovered': 1,
            'n_unknown': 1,
            'fraction_of_evaluated': 2 / 3,
            'fraction_of_submitted': 2 / 4,
        },
        {
            'requested': 5,
            'n_recovered': 2,
            'n_not_recovered': 1,
            'n_unknown': 1,
            'fraction_of_evaluated': 2 / 3,
            'fraction_of_submitted': 2 / 4,
        },
    ]
    assert [case['case_id'] for case in summary['cases']] == [
        'later',
        'empty',
        'first',
        'missing',
    ]
    case = summary['cases'][0]
    assert case['first_pose']['rmsd'] == pytest.approx(4)
    assert case['first_pose']['rank'] == 9
    assert case['closest_pose']['pose_id'] == 'pose_2'
    assert case['closest_pose']['rmsd'] == pytest.approx(1)
    assert case['evaluation_sha256'] == digest(inputs['later'])
    assert (
        case['reference']['snapshot_sha256']
        == inputs['later']['reference']['snapshot_sha256']
    )
    assert 'coordinates' not in case['reference'] and 'poses' not in case
    assert summary['cases'][1]['first_pose'] is None
    assert summary['cases'][-1]['recovery'] == 'unknown'
    assert summary['cases'][-1]['error'] == failures['missing']['error']


@pytest.mark.parametrize('failures', [None, {}, {'failed': failure()}])
def test_zero_evaluated_cases_infer_no_policy_or_recovery(failures):
    summary = bmt.summarize_redocking({}, failures=failures)
    assert summary['policy'] is None and summary['top_n'] == []
    assert summary['any_returned'] is None
    assert summary['n_evaluated'] == summary['n_empty_results'] == 0
    assert summary['evaluation_coverage'] == (0 if failures else None)
    assert summary['n_submitted'] == summary['n_failed'] == (1 if failures else 0)
    assert json.loads(json.dumps(summary, allow_nan=False)) == summary


def test_empty_result_is_evaluated_nonrecovery():
    summary = bmt.summarize_redocking({'empty': make_report(())})
    assert summary['evaluation_coverage'] == 1
    assert summary['policy'] is not None
    assert summary['any_returned'] == {
        'n_recovered': 0,
        'n_not_recovered': 1,
        'n_unknown': 0,
        'fraction_of_evaluated': 0,
        'fraction_of_submitted': 0,
    }
    assert all(
        entry['fraction_of_evaluated'] == entry['fraction_of_submitted'] == 0
        and entry['n_not_recovered'] == 1
        and entry['n_unknown'] == 0
        for entry in summary['top_n']
    )


def test_any_returned_recovery_can_occur_beyond_every_requested_top_n():
    report = make_report((9, 8, 7, 6, 5, 1), top_n=(1, 5))
    before = deepcopy(report)
    summary = bmt.summarize_redocking({'late': report})
    assert [entry['n_recovered'] for entry in summary['top_n']] == [0, 0]
    assert summary['any_returned'] == {
        'n_recovered': 1,
        'n_not_recovered': 0,
        'n_unknown': 0,
        'fraction_of_evaluated': 1,
        'fraction_of_submitted': 1,
    }
    assert summary['cases'][0]['closest_pose']['position'] == 6
    assert summary['cases'][0]['first_pose']['rmsd'] == pytest.approx(
        9, rel=16 * np.finfo(np.float64).eps, abs=0
    )
    assert summary['cases'][0]['evaluation_sha256'] == digest(report)
    assert report == before
    summary['any_returned']['n_recovered'] = 99
    assert [entry['n_recovered'] for entry in summary['top_n']] == [0, 0]
    assert report == before


def test_any_returned_denominators_separate_nonrecovery_empty_and_failed():
    reports = {
        'first': make_report((0,), top_n=(1, 5)),
        'late': make_report((9, 8, 7, 6, 5, 1), top_n=(1, 5)),
        'far': make_report((5, 6), top_n=(1, 5)),
        'empty': make_report((), top_n=(1, 5)),
    }
    summary = bmt.summarize_redocking(reports, failures={'failed': failure()})
    assert (
        summary['n_evaluated'],
        summary['n_failed'],
        summary['n_empty_results'],
    ) == (4, 1, 1)
    assert summary['any_returned'] == {
        'n_recovered': 2,
        'n_not_recovered': 2,
        'n_unknown': 1,
        'fraction_of_evaluated': 0.5,
        'fraction_of_submitted': 0.4,
    }
    assert [entry['n_recovered'] for entry in summary['top_n']] == [1, 1]
    assert summary['cases'][-1]['recovery'] == 'unknown'
    assert json.loads(json.dumps(summary, allow_nan=False)) == summary


def test_json_detachment_in_both_directions_and_between_output_sections():
    inputs, failures = {'case': make_report()}, {'failed': failure()}
    before = deepcopy((inputs, failures))
    summary = bmt.summarize_redocking(inputs, failures=failures)
    assert (inputs, failures) == before
    assert json.loads(json.dumps(summary, allow_nan=False)) == summary
    summary['policy']['protocol_info']['seed'] = 100
    assert 'protocol_info' not in summary['cases'][0]['context']
    summary['cases'][0]['context']['problem_info']['metadata']['fixture'].append('edit')
    summary['cases'][0]['reference']['declared_info']['fixture'].append('edit')
    summary['cases'][1]['context']['origin'].append('edit')
    assert (inputs, failures) == before
    inputs['case']['closest_pose']['rmsd'] = 90
    failures['failed']['error']['message'] = 'new'
    assert summary['cases'][0]['closest_pose']['rmsd'] == pytest.approx(1)
    assert summary['cases'][1]['error']['message'] == 'fixture failure'


@pytest.mark.parametrize(
    'path,value',
    [
        (('criterion', 'cutoff'), 3),
        (('context', 'backend'), 'other'),
        (('context', 'backend_version'), None),
        (('context', 'protocol_info', 'seed'), None),
        (('context', 'protocol_info', 'cpu'), True),
        (('context', 'preparation'), None),
        (('context', 'preparation', 'partner', 'assessment'), 'provisional'),
        (('evaluator', 'molsysmt_version'), 'other'),
        (('evaluator', 'bindingmt_version'), 'other'),
    ],
)
def test_incompatible_known_unknown_or_changed_declarations_raise(path, value):
    a = make_report((4, 1))
    b = deepcopy(a)
    target = b
    for key in path[:-1]:
        target = target[key]
    target[path[-1]] = value
    with pytest.raises(ArgumentError, match='Incompatible'):
        bmt.summarize_redocking({'a': a, 'b': b})


def test_top_n_order_and_population_are_conservative_cohort_choices():
    a = make_report(top_n=(1, 2))
    for counts in ((2, 1), (1, 5)):
        with pytest.raises(ArgumentError, match='Incompatible'):
            bmt.summarize_redocking({'a': a, 'b': make_report(top_n=counts)})


def test_different_inputs_atom_counts_domains_and_reference_declarations_remain_case_specific():
    a, b = make_report(), make_report((0,), n_atoms=3)
    b['context']['problem_info']['metadata']['fixture'] = ['different domain/input']
    b['reference']['declared_info'] = {'different': 'case'}
    b['reference']['snapshot_sha256'] = digest(
        {k: v for k, v in b['reference'].items() if k != 'snapshot_sha256'}
    )
    summary = bmt.summarize_redocking({'a': a, 'b': b})
    assert summary['n_evaluated'] == 2
    assert summary['cases'][0]['reference'] != summary['cases'][1]['reference']
    assert summary['cases'][1]['context'] == {
        key: value
        for key, value in b['context'].items()
        if key not in ('backend', 'backend_version', 'protocol_info', 'preparation')
    }


@pytest.mark.parametrize(
    'field,value',
    [
        ('schema_version', None),
        ('schema_version', 1),
        ('schema_version', '2.0'),
        ('evaluation_type', 'other'),
        ('n_poses', True),
        ('n_poses', 99),
        ('poses', {}),
        ('top_n', []),
        ('context', None),
        ('evaluator', []),
        ('first_pose', None),
        ('closest_pose', None),
    ],
)
def test_malformed_or_inconsistent_saved_reports_raise(field, value):
    report = make_report()
    report[field] = value
    with pytest.raises(ArgumentError):
        bmt.summarize_redocking({'bad': report})


@pytest.mark.parametrize(
    'field,value',
    [
        ('unit', 'nanometer'),
        ('metric', 'least_rmsd'),
        ('cutoff', True),
        ('cutoff', -1),
        ('alignment', 'superposed'),
        ('symmetry_correction', 'corrected'),
        ('atom_scope', 'heavy_atoms'),
        ('atom_correspondence', 'inferred'),
        ('top_n_basis', 'stored_rank'),
        ('unknown_policy', 'value'),
    ],
)
def test_unsupported_criterion_or_units_are_not_silently_normalized(field, value):
    report = make_report()
    report['criterion'][field] = value
    with pytest.raises(ArgumentError, match='criterion'):
        bmt.summarize_redocking({'bad': report})


@pytest.mark.parametrize(
    'field,value',
    [
        ('position', True),
        ('position', 9),
        ('n_atoms', 0),
        ('n_atoms', 3),
        ('rmsd', True),
        ('rmsd', -1),
        ('rmsd', 0),
        ('recovered', 1),
        ('rank', True),
        ('pose_id', ''),
        ('partner_state_id', 1),
    ],
)
def test_inconsistent_pose_evidence_is_rejected(field, value):
    report = make_report()
    report['poses'][0][field] = value
    with pytest.raises(ArgumentError):
        bmt.summarize_redocking({'bad': report})


@pytest.mark.parametrize(
    'field,value',
    [
        ('requested', True),
        ('requested', 0),
        ('considered', True),
        ('considered', 99),
        ('recovered', True),
        ('recovered', 0),
    ],
)
def test_top_n_numerical_evidence_must_agree_with_observations(field, value):
    report = make_report()
    report['top_n'][0][field] = value
    with pytest.raises(ArgumentError, match='Top-N'):
        bmt.summarize_redocking({'bad': report})


def test_missing_fields_duplicate_top_n_and_reference_digest_reject():
    for mutate in (
        lambda r: r.pop('schema_version'),
        lambda r: r['context'].pop('preparation'),
        lambda r: r['poses'][0].pop('pose_id'),
        lambda r: r['poses'][0].pop('rank'),
        lambda r: r['top_n'].append(deepcopy(r['top_n'][0])),
        lambda r: r['reference']['coordinates']['value'][0].__setitem__(0, 99),
        lambda r: r['reference']['coordinates'].__setitem__('unit', 'nm'),
    ):
        report = make_report()
        mutate(report)
        with pytest.raises(ArgumentError):
            bmt.summarize_redocking({'bad': report})


def test_closest_tie_and_typed_summary_identity_cannot_change():
    tied = make_report((1, 1))
    tied['closest_pose'] = deepcopy(tied['poses'][1])
    with pytest.raises(ArgumentError, match='First/closest'):
        bmt.summarize_redocking({'tied': tied})
    report = make_report()
    report['poses'][0]['rank'] = 1
    report['first_pose'] = deepcopy(report['poses'][0])
    report['first_pose']['rank'] = True
    with pytest.raises(ArgumentError, match='First/closest'):
        bmt.summarize_redocking({'boolean_rank': report})


def test_saved_report_units_are_admitted_without_implicit_conversion():
    report = make_report()
    # An internally agreeing alternate length protocol still needs its own schema.
    report['criterion']['unit'] = 'nanometer'
    report['criterion']['cutoff'] /= 10
    for row in report['poses']:
        row['rmsd'] /= 10
    report['first_pose'] = deepcopy(report['poses'][0])
    report['closest_pose'] = deepcopy(report['poses'][1])
    with pytest.raises(ArgumentError, match='angstrom'):
        bmt.summarize_redocking({'alternate_protocol': report})


@pytest.mark.parametrize('bad', [None, [], 'report', float('nan'), np.asarray([1])])
def test_invalid_evaluation_payload_is_rejected(bad):
    with pytest.raises(ArgumentError):
        bmt.summarize_redocking({'bad': bad})


@pytest.mark.parametrize('bad', [float('inf'), (1, 2), np.float64(1), {1: 'value'}])
def test_finite_json_contract_is_preserved_even_in_unused_context(bad):
    report = make_report()
    report['context']['caller_extension'] = bad
    with pytest.raises(ArgumentError):
        bmt.summarize_redocking({'bad': report})


@pytest.mark.parametrize(
    'evaluations,failures',
    [
        ([], None),
        ({}, []),
        ({'': {}}, None),
        ({1: {}}, None),
        ({'a': make_report()}, {'a': failure()}),
        ({}, {' ': failure()}),
    ],
)
def test_mapping_contract_and_disjoint_case_ids(evaluations, failures):
    with pytest.raises(ArgumentError):
        bmt.summarize_redocking(evaluations, failures=failures)


@pytest.mark.parametrize(
    'bad',
    [
        None,
        {},
        {'stage': '', 'error': failure()['error']},
        {'stage': 'dock', 'error': {'type': 'Exception', 'message': 'oops'}},
        {'stage': 'dock', 'error': {'type': '', 'message': 'oops', 'code': None}},
        {'stage': 'dock', 'error': {'type': 'Exception', 'message': 1, 'code': None}},
        {'stage': 'dock', 'error': {'type': 'Exception', 'message': 'oops', 'code': 1}},
        dict(failure(), context=[]),
        dict(failure(), hidden_policy=True),
    ],
)
def test_declared_failures_use_typed_outcome_error_contract(bad):
    with pytest.raises(ArgumentError):
        bmt.summarize_redocking({}, failures={'bad': bad})


def test_unknown_preparation_is_preserved_without_qualification():
    a = make_report()
    a['context']['preparation'] = None
    summary = bmt.summarize_redocking({'unknown': a})
    assert summary['policy']['preparation'] is None
    assert summary['interpretation'] == 'observations_in_caller_selected_cases'


def test_nondefault_units_and_no_molecular_or_engine_calls(monkeypatch):
    report = make_report()

    def forbidden(*args, **kwargs):
        raise AssertionError('Summary must use saved observations only.')

    monkeypatch.setattr(msm.structure, 'get_rmsd', forbidden)
    monkeypatch.setattr(msm, 'convert', forbidden)
    monkeypatch.setattr(bmt, 'dock', forbidden)
    with puw.context(standard_units=['pm', 'fs']):
        summary = bmt.summarize_redocking({'saved': report})
    assert summary['policy']['criterion']['unit'] == 'angstrom'
    assert summary['cases'][0]['first_pose']['rmsd'] == pytest.approx(4)


def test_fresh_offline_reader_has_no_engine_or_viewer_imports(tmp_path):
    saved = tmp_path / 'reports.json'
    saved.write_text(json.dumps({'saved': make_report()}, allow_nan=False))
    program = """
import importlib.abc, json, sys
class Block(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        if fullname.split('.')[0] in ('vina', 'molsysviewer', 'meeko'):
            raise AssertionError(fullname)
sys.meta_path.insert(0, Block())
import bindingmt as bmt
from pathlib import Path
summary = bmt.summarize_redocking(json.loads(Path(sys.argv[1]).read_text()))
assert summary['n_evaluated'] == 1
assert summary['top_n'][0]['n_recovered'] == 0
assert summary['any_returned']['n_recovered'] == 1
assert json.loads(json.dumps(summary, allow_nan=False)) == summary
assert 'vina' not in sys.modules and 'molsysviewer' not in sys.modules and 'meeko' not in sys.modules
"""
    subprocess.run(
        [sys.executable, '-c', program, str(saved)],
        check=True,
        capture_output=True,
        text=True,
        cwd=tmp_path,
    )


def test_retained_native_reports_show_positive_and_displaced_controls():
    source = (
        Path(__file__).parents[1]
        / 'devguide/validation/data/redocking_evaluation/cases.json'
    )
    original = source.read_bytes()
    reports = json.loads(original)
    before = deepcopy(reports)
    with pytest.raises(ArgumentError, match='Incompatible'):
        bmt.summarize_redocking(reports)
    selected = {key: reports[key] for key in ('1iep_external', '1iep_displaced_domain')}
    summary = bmt.summarize_redocking(selected, failures={'fixture': failure()})
    assert summary['n_evaluated'] == 2 and summary['n_failed'] == 1
    assert all(
        entry['n_recovered'] == 1
        and entry['n_not_recovered'] == 1
        and entry['n_unknown'] == 1
        and entry['fraction_of_evaluated'] == 0.5
        and entry['fraction_of_submitted'] == 1 / 3
        for entry in summary['top_n']
    )
    assert summary['policy']['preparation']['partner']['assessment'] == 'unassessed'
    historical = reports['1iep_external']['evaluator']
    assert historical['dockingmt_version'] == '0.0.0+101.gbe39d74.dirty'
    assert 'bindingmt_version' not in historical
    assert summary['policy']['evaluator'] == historical
    assert summary['summarizer']['bindingmt_version'] == bmt.__version__
    for case in summary['cases'][:2]:
        assert case['evaluation_sha256'] == digest(selected[case['case_id']])
    assert reports == before and source.read_bytes() == original


def test_historical_and_current_evaluator_declarations_are_not_aliased():
    current = make_report()
    historical_control = deepcopy(current)
    # Authored identity adversary, not a newly emitted historical observation.
    historical_control['evaluator']['dockingmt_version'] = historical_control[
        'evaluator'
    ].pop('bindingmt_version')
    alone = bmt.summarize_redocking({'historical_control': historical_control})
    assert alone['policy']['evaluator'] == historical_control['evaluator']
    with pytest.raises(ArgumentError, match='Incompatible'):
        bmt.summarize_redocking(
            {'current': current, 'historical_control': historical_control}
        )


@pytest.mark.parametrize(
    'evaluator',
    [
        {'bindingmt_version': 'same', 'dockingmt_version': 'same'},
        {},
        {'bindingmt_version': ''},
        {'bindingmt_version': None},
        {'dockingmt_version': ' '},
        {'dockingmt_version': 1},
        {'unrecognized_version': 'same'},
    ],
)
def test_evaluator_identity_is_unambiguous_and_nonempty(evaluator):
    report = make_report()
    report['evaluator'] = {
        'molsysmt_version': report['evaluator']['molsysmt_version'],
        'rmsd_function': 'molsysmt.structure.get_rmsd',
        **evaluator,
    }
    with pytest.raises(ArgumentError, match='evaluator declarations'):
        bmt.summarize_redocking({'identity_adversary': report})


def test_compare_redocking_pairs_by_id_and_separates_ranking_from_recovery(monkeypatch):
    left = {
        'lost': make_report((1,)),
        'gained': make_report((6,)),
        'late': make_report((4, 4, 1)),
        'empty': make_report(()),
    }
    right = {
        'empty': make_report((4,)),
        'late': make_report((1,)),
        'gained': make_report((5, 1)),
        'lost': make_report(()),
    }
    for seed, key in enumerate(left, 1):
        for arm in (left, right):
            arm[key]['context']['protocol_info']['seed'] = seed
        right[key]['context']['preparation']['mode'] = 'hydrated'
    original = deepcopy((left, right))

    def forbidden(*args, **kwargs):
        pytest.fail('The comparison must not repeat the molecular calculation.')

    monkeypatch.setattr(msm.structure, 'get_rmsd', forbidden)
    with puw.context(standard_units=['pm', 'fs']):
        comparison = bmt.compare_redocking(left, right)
    assert original == (left, right)
    assert comparison == json.loads(json.dumps(comparison, allow_nan=False))
    assert comparison['n_pairs'] == 4
    assert comparison['policy']['criterion'] == left['lost']['criterion']
    assert comparison['policy']['paired_seeds']
    assert comparison['methods']['candidate']['protocol_info'] == {'cpu': 1}
    assert [row['case_id'] for row in comparison['pairs']] == list(left)
    for seed, pair in enumerate(comparison['pairs'], 1):
        assert pair['seed'] == seed
        assert pair['baseline']['evaluation_sha256'] == digest(left[pair['case_id']])
        assert pair['candidate']['evaluation_sha256'] == digest(right[pair['case_id']])
    first, two, five = comparison['top_n']
    assert first == dict(
        requested=1,
        both=[],
        baseline_only=['lost'],
        candidate_only=['late'],
        neither=['gained', 'empty'],
    )
    assert two['candidate_only'] == ['gained', 'late']
    assert comparison['any_returned'] == dict(
        both=['late'],
        baseline_only=['lost'],
        candidate_only=['gained'],
        neither=['empty'],
    )
    assert five == dict(requested=5, **comparison['any_returned'])
    assert comparison['pairs'][2]['baseline']['first_recovered_position'] == 3
    assert comparison['pairs'][3]['baseline']['closest_position'] is None
    right['lost']['context']['preparation']['mode'] = 'changed'
    assert comparison['methods']['candidate']['preparation']['mode'] == 'hydrated'
    with pytest.raises(ArgumentError, match='method fixed'):
        bmt.compare_redocking(left, right)
    with pytest.raises(ArgumentError):
        bmt.summarize_redocking(left)


@pytest.mark.parametrize(
    'bad',
    [None, [], {}, {'a': None}, {'a': failure()}, {'b': None}, {'a': None, 'b': None}],
)
def test_pairs_require_all_evaluations(bad):
    with pytest.raises(ArgumentError):
        bmt.compare_redocking({'a': make_report()}, bad)


@pytest.mark.parametrize('seed', [0, False, 42.0, 43, -1, None])
def test_pairs_refuse_invalid_or_mismatched_seed(seed):
    case = make_report()
    other = deepcopy(case)
    other['context']['protocol_info']['seed'] = seed
    with pytest.raises(ArgumentError, match='seed'):
        bmt.compare_redocking({'a': case}, {'a': other})


def test_pairs_require_comparable_evidence_and_keep_unknown_seed():
    case = make_report()
    del case['context']['protocol_info']['seed']
    pair = bmt.compare_redocking({'a': case}, {'a': case})
    assert pair['pairs'][0]['seed'] is None
    assert not pair['policy']['paired_seeds']
    other = deepcopy(case)
    other['reference']['declared_info'] = {'map': 'other atoms'}
    other['reference']['snapshot_sha256'] = digest(
        {
            key: value
            for key, value in other['reference'].items()
            if key != 'snapshot_sha256'
        }
    )
    with pytest.raises(ArgumentError, match='reference snapshot'):
        bmt.compare_redocking({'a': case}, {'a': other})
    for field, value in [
        ('evaluator', {'molsysmt_version': 'changed'}),
        ('criterion', {'cutoff': 2.5}),
    ]:
        other = deepcopy(case)
        other[field].update(value)
        with pytest.raises(ArgumentError, match='criterion'):
            bmt.compare_redocking({'a': case}, {'a': other})
    other = deepcopy(case)
    other['top_n'].reverse()
    with pytest.raises(ArgumentError, match='top-N'):
        bmt.compare_redocking({'a': case}, {'a': other})
    other = deepcopy(case)
    other['top_n'][0]['recovered'] = True
    with pytest.raises(ArgumentError, match='pose observations'):
        bmt.compare_redocking({'a': case}, {'a': other})
    mixed = {'a': case, 'b': make_report()}
    with pytest.raises(ArgumentError, match='seed policy'):
        bmt.compare_redocking(mixed, mixed)
    with pytest.raises(ArgumentError):
        bmt.compare_redocking({}, {})


def reversed_order(report):
    return [
        {key: row[key] for key in ('pose_id', 'coordinates_sha256')}
        for row in reversed(report['poses'])
    ]


def test_reranking_keeps_all_poses_and_reports_both_directions(monkeypatch):
    cases = {
        'gain': make_report((3, 2)),
        'loss': make_report((1, 4, 3)),
        'worse': make_report((4, 5)),
        'equal': make_report((2, 2)),
        'short': make_report((1,)),
        'empty': make_report(()),
    }
    for seed, case in enumerate(cases.values(), 1):
        case['context']['protocol_info']['seed'] = seed
    orders = {key: reversed_order(cases[key]) for key in reversed(cases)}
    original = deepcopy((cases, orders))
    monkeypatch.setattr(msm.structure, 'get_rmsd', lambda *a, **kw: pytest.fail())
    monkeypatch.setitem(sys.modules, 'vina', None)
    with puw.context(standard_units=['pm', 'fs']):
        result = bmt.evaluate_reranking(cases, orders, ranking_method='reverse')
    assert (cases, orders) == original
    assert result == json.loads(json.dumps(result, allow_nan=False))
    assert result['ranking_method'] == 'reverse'
    assert result['policy']['criterion']['unit'] == 'angstrom'
    assert result['n_pairs'] == 6
    assert result['first_rmsd_change'] == {
        'lower': ['gain'],
        'higher': ['loss', 'worse'],
        'equal': ['equal', 'short'],
        'empty': ['empty'],
    }
    first, two, five = result['top_n']
    assert first == {
        'requested': 1,
        'both': ['equal', 'short'],
        'candidate_only': ['gain'],
        'baseline_only': ['loss'],
        'neither': ['worse', 'empty'],
    }
    assert two == {
        'requested': 2,
        'both': ['gain', 'equal', 'short'],
        'candidate_only': [],
        'baseline_only': ['loss'],
        'neither': ['worse', 'empty'],
    }
    assert result['any_returned'] == dict(
        both=['gain', 'loss', 'equal', 'short'],
        baseline_only=[],
        candidate_only=[],
        neither=['worse', 'empty'],
    )
    assert five == dict(requested=5, **result['any_returned'])
    for seed, (key, pair) in enumerate(zip(cases, result['pairs'], strict=True), 1):
        assert pair['case_id'] == key and pair['seed'] == seed
        assert pair['evaluation_sha256'] == digest(cases[key])
        assert pair['candidate']['pose_ids'] == pair['baseline']['pose_ids'][::-1]
    assert result['pairs'][1]['candidate'] == {
        'pose_ids': ['pose_3', 'pose_2', 'pose_1'],
        'n_poses': 3,
        'closest_position': 3,
        'first_recovered_position': 3,
        'first_rmsd': pytest.approx(3),
    }
    assert result['pairs'][3]['candidate']['closest_position'] == 1
    assert result['pairs'][-1]['candidate']['first_rmsd'] is None
    orders['gain'][0]['pose_id'] = 'changed'
    cases['gain']['criterion']['cutoff'] = 0
    assert result['pairs'][0]['candidate']['pose_ids'][0] == 'pose_2'
    assert result['policy']['criterion']['cutoff'] == 2


def test_reranking_checks_case_population_and_coordinates():
    case = make_report()
    order = reversed_order(case)
    for bad in (
        None,
        order,
        {},
        {'': order},
        {'a': order, 'b': []},
        {'a': order[:1]},
        {'a': order * 2},
        {'a': [order[0], order[0]]},
        {'a': order[::-1][0]},
        {'a': reversed_order(make_report((4, 2)))},
        {'a': [order[0], None]},
        {'a': [order[0], {'pose_id': 'pose_1'}]},
        {'a': [order[0], dict(order[1], pose_id=['pose_1'])]},
        {'a': [order[0], dict(order[1], pose_id='new')]},
        {'a': [order[0], dict(order[1], score=1)]},
    ):
        with pytest.raises(ArgumentError):
            bmt.evaluate_reranking({'a': case}, bad, ranking_method='reverse')
    for method in (None, '', ' ', 1):
        with pytest.raises(ArgumentError):
            bmt.evaluate_reranking({'a': case}, {'a': order}, ranking_method=method)
    with pytest.raises(ArgumentError):
        bmt.evaluate_reranking({}, {}, ranking_method='reverse')
    with pytest.raises(ArgumentError):
        bmt.evaluate_reranking({'a': failure()}, {'a': []}, ranking_method='reverse')


@pytest.mark.parametrize(
    'field,value',
    [
        ('pose_id', None),
        ('pose_id', 'pose_2'),
        ('coordinates_sha256', None),
        ('coordinates_sha256', 'x' * 64),
    ],
)
def test_reranking_refuses_ambiguous_saved_identity(field, value):
    case = make_report()
    case['poses'][0][field] = value
    case['first_pose'][field] = value
    with pytest.raises(ArgumentError, match='pose IDs|coordinate digest'):
        bmt.evaluate_reranking(
            {'a': case}, {'a': reversed_order(case)}, ranking_method='reverse'
        )


@pytest.mark.parametrize('patch', [{'cpu': 3}, {'seed': None}, {'seed': True}])
def test_reranking_refuses_changed_search_policy(patch):
    cases = {'a': make_report(), 'b': make_report()}
    cases['a']['context']['protocol_info'].update(patch)
    with pytest.raises(ArgumentError, match='seed'):
        bmt.evaluate_reranking(
            cases,
            {k: reversed_order(c) for k, c in cases.items()},
            ranking_method='reverse',
        )
