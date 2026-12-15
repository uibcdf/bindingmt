"""Read the paired native files from a bounded local Foldseek-Interface search."""

import hashlib
import math
import re
from collections import defaultdict
from collections.abc import Mapping
from pathlib import Path

from argdigest import arg_digest

from bindingmt._private.interface_records import _require
from bindingmt._private.serialization import json_copy
from bindingmt._private.smonitor import signal

_VERSION = 'b853a934220a12e4a1815dbc7640b88dc9f17c75'
_SCORES = (
    'complexqtmscore',
    'complexttmscore',
    'interfacelddt',
    'qcomplexcoverage',
    'tcomplexcoverage',
)
_HEADER = (
    'query',
    'target',
    'qchains',
    'tchains',
    *_SCORES,
    'complexassignid',
    'qstart',
    'qend',
    'tstart',
    'tend',
    'cigar',
)
_MAX_BYTES = 16 * 1024 * 1024
_MAX_HITS = 50_000


def _sha(value):
    return isinstance(value, str) and re.fullmatch('[0-9a-f]{64}', value) is not None


def _inventory(items, name):
    data = json_copy(items, name)
    for label, entry in data.items():
        _require(
            isinstance(entry, dict) and _sha(entry.get('sha256')),
            name,
            'Identify each transported PDB by SHA-256.',
        )
        ids = entry.get('chain_ids')
        _require(
            isinstance(ids, list)
            and len(ids) == 2
            and all(isinstance(c, str) and re.fullmatch('[a-zA-Z0-9]', c) for c in ids)
            and ids[0] != ids[1]
            and label.endswith('_' + '_'.join(ids))
            and re.fullmatch(r'[A-Za-z0-9_.-]{1,250}', label),
            name,
            'Supply two distinct transport chain IDs in the complex label order.',
        )
        src = entry.get('source')
        _require(
            isinstance(src, dict)
            and isinstance(src.get('file'), str)
            and src['file'].strip(),
            name,
            'Keep a source file identifier for each occurrence.',
        )
        if 'assembly' in src or 'copies' in src:
            copies = src.get('copies')
            _require(
                isinstance(src.get('assembly'), str)
                and src['assembly'].strip()
                and isinstance(copies, list)
                and len(copies) == 2
                and all(
                    isinstance(c, dict)
                    and isinstance(c.get('source_chain_id'), str)
                    and c['source_chain_id'].strip()
                    and type(c.get('operation_index')) is int
                    and c['operation_index'] >= 0
                    for c in copies
                )
                and [c.get('output_chain_id') for c in copies] == ids,
                name,
                'Bind each assembly copy to its source chain, operator and transport ID.',
            )
    return data


def _lines(path, key, evidence):
    path = Path(path)
    _require(path.is_file(), key, 'Supply a regular local file.')
    with path.open('rb') as stream:
        data = stream.read(_MAX_BYTES + 1)
    _require(
        len(data) <= _MAX_BYTES
        and hashlib.sha256(data).hexdigest() == evidence.get(key + '_sha256'),
        key,
        'Expected a matching SHA-256 and at most 16 MiB per file.',
    )
    _require(
        data.isascii()
        and data.count(b'\n') <= 2 * _MAX_HITS + 1
        and not re.search(rb'[^\x20-\x7e\t\n\r]|\r(?!\n)', data),
        key,
        'Use bounded native ASCII reports.',
    )
    return data.decode('ascii').splitlines()


def _number(text, score=True):
    _require(
        len(text) <= 32 and re.fullmatch(r'[+-]?\d+(?:\.\d+)?(?:[Ee][+-]?\d+)?', text),
        'reports',
        'Invalid native number.',
    )
    value = float(text)
    _require(
        math.isfinite(value) and (not score or 0 <= value <= 1),
        'reports',
        'Expected a finite value and scores in [0,1].',
    )
    return value


def _scores(fields):
    return {key: _number(text) for key, text in zip(_SCORES, fields, strict=True)}


def _alignment(fields, line):
    _require(
        all(re.fullmatch(r'[1-9]\d{0,8}', s) for s in fields[10:14]),
        'chain_tsv',
        'Invalid interface alignment positions.',
    )
    qs, qe, ts, te = map(int, fields[10:14])
    cigar = fields[14]
    _require(
        len(cigar) <= 65536
        and 'M' in cigar
        and re.fullmatch(r'(?:[1-9]\d{0,8}[MID])+', cigar),
        'chain_tsv',
        'Invalid interface CIGAR.',
    )
    query = target = 0
    for count, op in re.findall(r'(\d+)([MID])', cigar):
        if op != 'D':
            query += int(count)
        if op != 'I':
            target += int(count)
    _require(
        query == qe - qs + 1 and target == te - ts + 1 and min(query, target) > 0,
        'chain_tsv',
        'CIGAR and interface spans disagree.',
    )
    return dict(
        line=line,
        query=fields[0],
        target=fields[1],
        qstart=qs,
        qend=qe,
        tstart=ts,
        tend=te,
        cigar=cigar,
        scores=_scores(fields[4:9]),
    )


def _chains(lines):
    _require(
        lines and lines[0] == '\t'.join(_HEADER) and len(lines) <= 2 * _MAX_HITS + 1,
        'chain_tsv',
        'Expected the supported chain header and at most 100000 alignments.',
    )
    grouped = defaultdict(dict)
    for line, row in enumerate(lines[1:], start=2):
        fields = row.rstrip('\t').split('\t', len(_HEADER))
        _require(
            len(fields) == len(_HEADER) and not any(fields[2:4]),
            'chain_tsv',
            'Unsupported chain columns.',
        )
        q, _, a = fields[0].rpartition('_')
        t, _, b = fields[1].rpartition('_')
        group = grouped[q, t, fields[9]]
        _require(
            (a, b) not in group and len(group) < 2,
            'chain_tsv',
            'Duplicate or extra chain row in one assignment.',
        )
        group[a, b] = _alignment(fields, line)
    return grouped


def _hit(row, number, queries, references, grouped):
    fields = row.split('\t', 14)
    _require(
        len(fields) == 14,
        'complex_report',
        'Expected 14 columns in the complex report.',
    )
    q, t, qa, ta = fields[:4]
    aid = fields[13]
    _require(
        q in queries and t in references and re.fullmatch(r'\d{1,12}', aid),
        'complex_report',
        'Unknown input or invalid assignment ID.',
    )
    a, b = qa.split(',', 2), ta.split(',', 2)
    _require(
        sorted(a) == sorted(queries[q]['chain_ids'])
        and sorted(b) == sorted(references[t]['chain_ids']),
        'complex_report',
        'The assignment must cover both dimers exactly.',
    )
    pairs = list(zip(a, b, strict=True))
    rows = grouped.pop((q, t, aid), {})
    _require(
        set(rows) == set(pairs),
        'reports',
        'Missing, competing or inconsistent chain rows for the assignment.',
    )
    scores = _scores([fields[i] for i in (4, 5, 12, 8, 9)])
    alignments = [rows[pair] for pair in pairs]
    # The chain TSV rounds the complex TM scores to four significant digits.
    for alignment in alignments:
        for key, value in scores.items():
            tolerance = 0.0000551 if key in _SCORES[:2] else 0.0
            _require(
                abs(alignment['scores'][key] - value) <= tolerance,
                'reports',
                'Conflicting directional scores or coverage.',
            )
    for i, n in ((6, 9), (7, 3), (10, 2), (11, 2)):
        values = fields[i].split(',', n)
        _require(
            len(values) == n, 'complex_report', 'Unsupported native vector length.'
        )
        for value in values:
            _number(value, score=i >= 10)
    return dict(
        row=number,
        query=q,
        target=t,
        assignment_id=aid,
        chain_pairs=[list(pair) for pair in pairs],
        alignments=alignments,
        native_row=row,
        **scores,
    )


@signal(tags=['api', 'interface', 'search'])
@arg_digest(config='bindingmt._argdigest')
def read_foldseek_interface_search(
    chain_tsv,
    complex_report,
    *,
    queries,
    references,
    provenance,
    experimental=False,
    skip_digestion=False,
):
    """Replay native Foldseek 11-b853a93 dimer results without invoking an engine.

    Supply the format-mode 4 chain TSV and corresponding headerless _report
    file, plus complete query and reference dictionaries keyed by native
    complex label. Each entry identifies the PDB SHA-256, ordered chain_ids
    and source.file. Assembly sources also require assembly and copies.
    Supply version, executable_sha256, chain_tsv_sha256, complex_report_sha256,
    parameters and completion status in provenance. Only the two result
    file hashes are checked here. Set experimental=True to use this profile.

    Returns a JSON-compatible record. Each hit keeps its original one-based
    report row and directional scores. Alignments refer to extracted
    interfaces, with no inferred full-chain residue mapping. Comparisons
    reference zero-based hit indices. Missing rows do not give a score
    or identify why a search returned no match.
    """
    _require(
        experimental is True,
        'experimental',
        'Opt in to experimental interface search replay.',
    )
    _require(
        isinstance(queries, Mapping)
        and isinstance(references, Mapping)
        and queries
        and references
        and len(queries) * len(references) <= _MAX_HITS,
        'queries',
        'Supply 1 to 50000 explicit query/reference comparisons.',
    )
    queries = _inventory(queries, 'queries')
    references = _inventory(references, 'references')
    evidence = json_copy(provenance, 'provenance')
    _require(
        isinstance(evidence, dict)
        and evidence.get('version') == _VERSION
        and _sha(evidence.get('executable_sha256'))
        and evidence.get('status') in ('completed', 'truncated')
        and isinstance(evidence.get('parameters'), dict),
        'provenance',
        'Identify the supported executable, settings and completion state.',
    )
    params = evidence['parameters']
    _require(
        all(
            type(params.get(key)) in (int, float) and params[key] == value
            for key, value in [
                ('threads', 1),
                ('distance_threshold_angstrom', 10),
                ('min_interface_residues_perchain', 4),
            ]
        ),
        'provenance',
        'Expected the single-threaded 10 angstrom, four-residue profile.',
    )
    grouped = _chains(_lines(chain_tsv, 'chain_tsv', evidence))
    rows = _lines(complex_report, 'complex_report', evidence)
    _require(
        len(rows) <= _MAX_HITS,
        'complex_report',
        'At most 50000 assignments are supported.',
    )
    hits = []
    by_pair = defaultdict(list)
    for number, row in enumerate(rows, start=1):
        hit = _hit(row, number, queries, references, grouped)
        by_pair[hit['query'], hit['target']].append(len(hits))
        hits.append(hit)
    _require(not grouped, 'chain_tsv', 'Unmatched chain rows remain.')
    absent = (
        'no_reported_match' if evidence['status'] == 'completed' else 'indeterminate'
    )
    comparisons = []
    for query in queries:
        for target in references:
            indices = by_pair.get((query, target), [])
            comparisons.append(
                dict(
                    query=query,
                    target=target,
                    status='reported' if indices else absent,
                    hit_indices=indices,
                )
            )
    return dict(
        schema='bindingmt.foldseek_interface_search@0.1',
        provider='Foldseek-Interface',
        route='saved_local_reports',
        status=evidence['status'],
        provenance=evidence,
        queries=queries,
        references=references,
        hits=hits,
        comparisons=comparisons,
        alignment_axis='extracted_interface',
        position_convention='one_based_inclusive',
        residue_correspondence='unresolved',
    )
