"""Native dimer assignments, separate transport copies and explicit non-hits."""

import json
from copy import deepcopy
from hashlib import sha256

import pytest

import bindingmt as bmt

HEADER = 'query target qchains tchains complexqtmscore complexttmscore interfacelddt qcomplexcoverage tcomplexcoverage complexassignid qstart qend tstart tend cigar'.replace(
    ' ', '\t'
)
CHAIN = 'self_A_B_{}\tref_C_D_{}\t\t\t9.372E-01\t9.740E-01\t0.971\t9.530E-01\t9.800E-01\t{}\t1\t52\t1\t51\t49M1I2M\t\t'
REPORT = 'self_A_B\tref_C_D\tA,B\t{}\t0.93725\t0.97400\t1,0,0,0,1,0,0,0,1\t0,0,0\t0.95300\t0.98000\t0.887,0.955\t0.940,0.974\t0.971\t{}'


def files(tmp_path, chains=None, rows=None):
    if chains is None:
        chains = [CHAIN.format('B', 'C', 5), CHAIN.format('A', 'D', 5)]
    if rows is None:
        rows = [REPORT.format('D,C', 5)]
    tsv = tmp_path / 'result'
    report = tmp_path / 'result_report'
    tsv.write_text(HEADER + '\n' + ''.join(row + '\n' for row in chains))
    report.write_text(''.join(row + '\n' for row in rows))
    query = dict(
        chain_ids=['A', 'B'],
        chain_names=['A', 'A'],
        sha256='a' * 64,
        source=dict(file='model.h5msm'),
    )
    target = dict(
        chain_ids=['C', 'D'],
        sha256='b' * 64,
        source=dict(
            file='entry.cif',
            assembly='1',
            copies=[
                dict(source_chain_id='A', output_chain_id=id_, operation_index=i)
                for i, id_ in enumerate('CD')
            ],
        ),
    )
    return dict(
        chain_tsv=tsv,
        complex_report=report,
        queries={'self_A_B': query, 'other_A_B': query},
        references={'ref_C_D': target},
        experimental=True,
        provenance=dict(
            version='b853a934220a12e4a1815dbc7640b88dc9f17c75',
            executable_sha256='c' * 64,
            parameters=dict(
                threads=1,
                distance_threshold_angstrom=10,
                min_interface_residues_perchain=4,
            ),
            status='completed',
            chain_tsv_sha256=sha256(tsv.read_bytes()).hexdigest(),
            complex_report_sha256=sha256(report.read_bytes()).hexdigest(),
        ),
    )


def test_saved_result_preserves_assignments_with_blank_chain_columns(
    tmp_path, monkeypatch
):
    monkeypatch.setenv('PATH', '')
    kwargs = files(tmp_path)
    result = bmt.read_foldseek_interface_search(**kwargs)
    assert json.loads(json.dumps(result, allow_nan=False)) == result
    (hit,) = result['hits']
    assert hit['row'] == 1 and hit['assignment_id'] == '5'
    assert hit['chain_pairs'] == [['A', 'D'], ['B', 'C']]
    assert [a['line'] for a in hit['alignments']] == [3, 2]
    assert hit['complexqtmscore'] == 0.93725 and hit['complexttmscore'] == 0.974
    assert hit['qcomplexcoverage'] == 0.953 and hit['tcomplexcoverage'] == 0.98
    assert hit['interfacelddt'] == 0.971
    assert result['residue_correspondence'] == 'unresolved'
    assert result['alignment_axis'] == 'extracted_interface'
    assert hit['alignments'][0]['cigar'] == '49M1I2M'
    assert result['comparisons'][1] == dict(
        query='other_A_B', target='ref_C_D', status='no_reported_match', hit_indices=[]
    )
    kwargs['references']['ref_C_D']['source']['copies'].clear()
    assert len(result['references']['ref_C_D']['source']['copies']) == 2


def test_same_pair_can_have_competing_assignments(tmp_path):
    rows = [REPORT.format('C,D', 8), REPORT.format('D,C', 5)]
    chains = [
        CHAIN.format('A', 'D', 5),
        CHAIN.format('B', 'C', 5),
        CHAIN.format('A', 'C', 8),
        CHAIN.format('B', 'D', 8),
    ]
    result = bmt.read_foldseek_interface_search(**files(tmp_path, chains, rows))
    assert result['comparisons'][0]['hit_indices'] == [0, 1]
    assert [hit['assignment_id'] for hit in result['hits']] == ['8', '5']


@pytest.mark.parametrize(
    'status,expected',
    [('completed', 'no_reported_match'), ('truncated', 'indeterminate')],
)
def test_empty_never_means_zero(tmp_path, status, expected):
    args = files(tmp_path, [], [])
    args['provenance']['status'] = status
    result = bmt.read_foldseek_interface_search(**args)
    assert result['status'] == status and not result['hits']
    assert [row['status'] for row in result['comparisons']] == [expected, expected]


@pytest.mark.parametrize(
    'bad',
    [
        REPORT.format('D,C', 5).replace('0.93725', 'nan'),
        REPORT.format('D,C', 5).replace('0.93725', '0.93800'),
        REPORT.format('D,C', 5).replace('0.95300', '0.98000'),
        REPORT.format('D,C', 5).replace('ref_C_D', 'new_C_D'),
        REPORT.format('D,C', 5).replace('0,0,0\t', '0,0,1e999\t'),
        REPORT.format('D,D', 5),
        REPORT.format('D,C', 6),
        REPORT.format('C,D', 5),
        'short',
    ],
)
def test_malformed_report_cannot_become_a_non_hit(tmp_path, bad):
    with pytest.raises(bmt.exceptions.ArgumentError):
        bmt.read_foldseek_interface_search(**files(tmp_path, rows=[bad]))


@pytest.mark.parametrize(
    'bad', ['missing', 'duplicate', 'orphan', 'cigar', 'columns', 'number']
)
def test_chain_join_requires_two_exact_spans(tmp_path, bad):
    a, b = CHAIN.format('A', 'D', 5), CHAIN.format('B', 'C', 5)
    cases = dict(
        missing=[a],
        duplicate=[a, b, b],
        orphan=[a, b, CHAIN.format('A', 'C', 3)],
        cigar=[a, b.replace('49M', '48M')],
        columns=[a, b.replace('\t\t\t', '\tD\tC\t')],
        number=[a, b.replace('0.971', 'inf')],
    )
    with pytest.raises(bmt.exceptions.ArgumentError):
        bmt.read_foldseek_interface_search(**files(tmp_path, chains=cases[bad]))


@pytest.mark.parametrize(
    'bad',
    [
        'hash',
        'copy',
        'label',
        'failed',
        'version',
        'opt_in',
        'parameters',
        'empty_inventory',
    ],
)
def test_inventory_and_provenance_are_required(tmp_path, bad):
    args = files(tmp_path)
    info = args['provenance']
    if bad == 'hash':
        args['chain_tsv'].write_bytes(b'changed')
    elif bad == 'copy':
        args['references']['ref_C_D']['source']['copies'][1]['output_chain_id'] = 'C'
    elif bad == 'label':
        args['queries']['self_A_B']['chain_ids'] = ['A', 'A']
    elif bad == 'failed':
        info['status'] = 'failed'
    elif bad == 'version':
        info['version'] = 'unknown'
    elif bad == 'opt_in':
        del args['experimental']
    elif bad == 'parameters':
        info['parameters']['threads'] = True
    else:
        args['queries'] = {}
    with pytest.raises(bmt.exceptions.ArgumentError):
        bmt.read_foldseek_interface_search(**args)


def extraction(args):
    info = args['provenance']
    # Two queries with different input bytes can have different extraction outcomes.
    args['queries']['other_A_B'] = dict(args['queries']['self_A_B'], sha256='d' * 64)
    return dict(
        schema='bindingmt.foldseek_interface_extraction@0.1',
        version=info['version'],
        executable_sha256=info['executable_sha256'],
        parameters=deepcopy(info['parameters']),
        status='completed',
        queries={
            'self_A_B': dict(
                pdb_sha256='a' * 64,
                status='extracted',
                chain_lengths={'B': 53, 'A': 52},
            ),
            'other_A_B': dict(pdb_sha256='d' * 64, status='empty', chain_lengths={}),
        },
        references={
            'ref_C_D': dict(
                pdb_sha256='b' * 64,
                status='extracted',
                chain_lengths={'C': 51, 'D': 52},
            )
        },
    )


def attach(args, record):
    path = args['chain_tsv'].with_name('extraction.json')
    path.write_bytes(
        json.dumps(record).encode() if isinstance(record, dict) else record
    )
    args['extraction_report'] = path
    args['provenance']['extraction_report_sha256'] = sha256(
        path.read_bytes()
    ).hexdigest()


def test_empty_native_reports_distinguish_extraction_from_search(tmp_path):
    args = files(tmp_path, [], [])
    before = bmt.read_foldseek_interface_search(**args)
    assert before['schema'] == 'bindingmt.foldseek_interface_search@0.1'
    assert 'extraction' not in before
    report = extraction(args)
    report['queries']['self_A_B']['chain_lengths'] = {'A': 5, 'B': 9}
    attach(args, report)
    result = bmt.read_foldseek_interface_search(**args)
    assert result['schema'] == 'bindingmt.foldseek_interface_search@0.2'
    assert result['extraction'] == report
    assert result['residue_correspondence'] == 'unresolved'
    assert [r['status'] for r in result['comparisons']] == [
        'no_reported_match',
        'no_interface_extracted',
    ]
    assert not result['hits'] and not any(
        r['hit_indices'] for r in result['comparisons']
    )
    assert json.loads(json.dumps(result, allow_nan=False)) == result
    args['provenance']['status'] = 'truncated'
    truncated = bmt.read_foldseek_interface_search(**args)
    assert all(r['status'] == 'indeterminate' for r in truncated['comparisons'])
    assert truncated['extraction'] == report


def test_extraction_on_references_only(tmp_path):
    args = files(tmp_path, [], [])
    report = extraction(args)
    del report['queries']
    report['references']['ref_C_D'].update(status='empty', chain_lengths={})
    attach(args, report)
    result = bmt.read_foldseek_interface_search(**args)
    assert all(r['status'] == 'no_interface_extracted' for r in result['comparisons'])
    assert 'queries' not in result['extraction']


def test_span_checks_follow_assigned_chain_ids_not_row_order(tmp_path):
    args = files(
        tmp_path,
        [
            CHAIN.format('B', 'C', 5),
            CHAIN.format('A', 'D', 5).replace('1\t52\t1\t51', '1\t52\t2\t52'),
        ],
    )
    baseline = bmt.read_foldseek_interface_search(**args)
    report = extraction(args)
    attach(args, report)
    result = bmt.read_foldseek_interface_search(**args)
    assert result['hits'] == baseline['hits']
    assert result['comparisons'][0]['status'] == 'reported'
    assert result['comparisons'][1]['status'] == 'no_interface_extracted'
    report['references']['ref_C_D']['chain_lengths'] = {'C': 52, 'D': 51}
    attach(args, report)
    with pytest.raises(bmt.exceptions.ArgumentError):
        bmt.read_foldseek_interface_search(**args)
    del report['references']
    attach(args, report)
    assert bmt.read_foldseek_interface_search(**args)['hits'] == baseline['hits']


def test_shared_transport_must_agree_across_roles(tmp_path):
    args = files(tmp_path, [], [])
    report = extraction(args)
    args['references'] = {'self_A_B': deepcopy(args['queries']['self_A_B'])}
    report['references'] = {'self_A_B': deepcopy(report['queries']['self_A_B'])}
    attach(args, report)
    result = bmt.read_foldseek_interface_search(**args)
    assert result['comparisons'][0]['status'] == 'no_reported_match'
    report['references']['self_A_B']['chain_lengths']['B'] = 52
    attach(args, report)
    with pytest.raises(bmt.exceptions.ArgumentError):
        bmt.read_foldseek_interface_search(**args)


@pytest.mark.parametrize(
    'bad',
    [
        'missing_file',
        'missing_hash',
        'wrong_hash',
        'no_path',
        'invalid_path',
        'malformed',
        'duplicate',
        'nonfinite',
        'oversized',
    ],
)
def test_extraction_cannot_be_silently_ignored(tmp_path, bad, monkeypatch):
    args = files(tmp_path)
    report = extraction(args)
    attach(args, report)
    if bad == 'missing_file':
        args['extraction_report'].unlink()
    elif bad == 'missing_hash':
        del args['provenance']['extraction_report_sha256']
    elif bad == 'wrong_hash':
        # The JSON is still valid. Only the bytes covered by the digest changed.
        with args['extraction_report'].open('ab') as stream:
            stream.write(b'\n')
    elif bad == 'no_path':
        del args['extraction_report']
    elif bad == 'invalid_path':
        args['extraction_report'] = False
    elif bad == 'malformed':
        attach(args, b'{')
    elif bad == 'duplicate':
        attach(args, b'{"status":"completed",' + json.dumps(report).encode()[1:])
    elif bad == 'nonfinite':
        attach(args, dict(report, score=float('nan')))
    elif bad == 'oversized':
        monkeypatch.setattr(
            'bindingmt.interface_search._MAX_BYTES',
            args['extraction_report'].stat().st_size - 1,
        )
    with pytest.raises(bmt.exceptions.ArgumentError):
        bmt.read_foldseek_interface_search(**args)


@pytest.mark.parametrize(
    'bad',
    [
        'schema',
        'version',
        'binary',
        'parameter',
        'profile',
        'failed',
        'truncated',
        'no_roles',
        'wrong_role',
        'unknown_field',
        'missing',
        'extra',
        'swapped_pdb',
        'conflict',
        'one_side',
        'unknown_chain',
        'short',
        'fraction',
        'boolean',
        'queried_span',
        'empty_with_lengths',
        'hit_on_empty',
        'target_hit_on_empty',
        'empty_without_status',
    ],
)
def test_rehashed_extraction_must_agree_with_inputs_and_hits(tmp_path, bad):
    args = files(tmp_path)
    report = extraction(args)
    query = report['queries']['self_A_B']
    other = report['queries']['other_A_B']
    if bad == 'schema':
        del report['schema']
    elif bad == 'version':
        report['version'] = 'new'
    elif bad == 'binary':
        report['executable_sha256'] = 'f' * 64
    elif bad == 'parameter':
        report['parameters']['threads'] = True
    elif bad == 'profile':
        report['parameters']['extra_filter'] = True
    elif bad in ('failed', 'truncated'):
        report['status'] = bad
    elif bad == 'no_roles':
        del report['queries'], report['references']
    elif bad == 'wrong_role':
        report['targets'] = report.pop('references')
    elif bad == 'unknown_field':
        query['residue_correspondence'] = 'verified'
    elif bad == 'missing':
        del report['queries']['other_A_B']
    elif bad == 'extra':
        report['references']['unknown_C_D'] = other
    elif bad == 'swapped_pdb':
        query['pdb_sha256'] = other['pdb_sha256']
    elif bad == 'conflict':
        args['queries']['other_A_B']['sha256'] = other['pdb_sha256'] = 'a' * 64
    elif bad == 'one_side':
        del query['chain_lengths']['B']
    elif bad == 'unknown_chain':
        query['chain_lengths'] = {'A': 52, 'C': 53}
    elif bad in ('short', 'fraction', 'boolean'):
        other.update(
            status='extracted',
            chain_lengths={
                'A': 4,
                'B': {'short': 3, 'fraction': 9.5, 'boolean': True}[bad],
            },
        )
    elif bad == 'queried_span':
        query['chain_lengths']['A'] = 51
    elif bad == 'empty_with_lengths':
        other['chain_lengths'] = {'A': 4, 'B': 4}
    elif bad == 'hit_on_empty':
        query.update(status='empty', chain_lengths={})
    elif bad == 'target_hit_on_empty':
        report['references']['ref_C_D'].update(status='empty', chain_lengths={})
    elif bad == 'empty_without_status':
        del other['status']
    attach(args, report)
    with pytest.raises(bmt.exceptions.ArgumentError):
        bmt.read_foldseek_interface_search(**args)


def test_two_version_strings_do_not_justify_mixing_producers(tmp_path):
    args = files(tmp_path)
    report = extraction(args)
    report['version'] = '11.b853a93'
    attach(args, report)
    with pytest.raises(bmt.exceptions.ArgumentError, match='same binary'):
        bmt.read_foldseek_interface_search(**args)
