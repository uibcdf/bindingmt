"""Native dimer assignments, separate transport copies and explicit non-hits."""

import json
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
