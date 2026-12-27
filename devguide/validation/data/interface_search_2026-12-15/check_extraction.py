"""Replay the TIMs panel with its independently reported query-side lengths."""

import argparse
import csv
import json
import runpy
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

import bindingmt as bmt

MANIFEST = '76fcfe96fbec701edc2de93b66644849d6c3ad7791c57bc35842331f00b15570'
SELF = 'control_A_B'
REFERENCE = '1TCDbio1_A_B'


def verified_panel(root):
    manifest = (root / 'SHA256SUMS').read_bytes()
    assert sha256(manifest).hexdigest() == MANIFEST
    for line in manifest.decode().splitlines():
        expected, path = line.split('  ', 1)
        assert sha256((root / path).read_bytes()).hexdigest() == expected, path
    original = runpy.run_path(str(Path(__file__).with_name('replay.py')))
    return original['replay'](root, root / 'provenance.json')


def query_report(root, panel):
    """Use the two extraction columns even for queries that have no hits."""
    queries = {}
    with (root / 'interfaces.csv').open(newline='') as stream:
        for row in csv.DictReader(stream):
            label = row['query']
            entry = panel['queries'][label]
            lengths = {c: int(row['extracted_' + c]) for c in entry['chain_ids']}
            item = dict(
                pdb_sha256=entry['sha256'], status='extracted', chain_lengths=lengths
            )
            assert queries.setdefault(label, item) == item
    assert queries.keys() == panel['queries'].keys()
    assert queries['tccrystals1732_A_B']['chain_lengths'] == {'A': 5, 'B': 9}
    assert queries['tccrystals732_A_B']['chain_lengths'] == {'A': 5, 'B': 10}
    p = panel['provenance']
    return dict(
        schema='bindingmt.foldseek_interface_extraction@0.1',
        version=p['version'],
        executable_sha256=p['executable_sha256'],
        parameters=p['parameters'],
        status='completed',
        queries=queries,
    )


def read(chains, complexes, report, queries, references, provenance):
    hashes = dict(
        chain_tsv_sha256=sha256(chains.read_bytes()).hexdigest(),
        complex_report_sha256=sha256(complexes.read_bytes()).hexdigest(),
        extraction_report_sha256=sha256(report.read_bytes()).hexdigest(),
    )
    return bmt.read_foldseek_interface_search(
        chains,
        complexes,
        queries=queries,
        references=references,
        provenance=dict(provenance, **hashes),
        extraction_report=report,
        experimental=True,
    )


def identity_control(root, scratch, panel, extraction):
    """Restrict to 1TCD and reuse the query copy only on identical PDB bytes."""
    entry = panel['references'][REFERENCE]
    assert panel['queries'][SELF] == entry
    selected = dict(extraction, references={REFERENCE: extraction['queries'][SELF]})
    report = scratch / 'both.json'
    report.write_text(json.dumps(selected))
    chains, complexes = scratch / 'chains', scratch / 'complexes'
    for source, target in [('lote', chains), ('lote_report', complexes)]:
        rows = (root / 'fold' / source).read_bytes().splitlines(keepends=True)
        header = rows.pop(0) if target == chains else b''
        with target.open('wb') as out:
            out.write(header)
            for row in rows:
                label = row.split(b'\t', 2)[1].decode()
                if target == chains:
                    label = label.rsplit('_', 1)[0]
                if label == REFERENCE:
                    out.write(row)
    result = read(
        chains,
        complexes,
        report,
        panel['queries'],
        {REFERENCE: entry},
        panel['provenance'],
    )
    expected = [h for h in panel['hits'] if h['target'] == REFERENCE]
    assert len(expected) == len(result['hits']) == 21
    for original, hit in zip(expected, result['hits'], strict=True):
        assert original['native_row'] == hit['native_row']
        for first, second in zip(
            original['alignments'], hit['alignments'], strict=True
        ):
            assert first == dict(second, line=first['line'])
    assert len(result['comparisons']) == 31
    assert sum(c['status'] == 'no_reported_match' for c in result['comparisons']) == 10
    print('1TCD identity control · 31 comparisons, 21 assignments, 42 alignments')


def check(root, output):
    panel = verified_panel(root)
    assert panel['schema'] == 'bindingmt.foldseek_interface_search@0.1'
    extraction = query_report(root, panel)
    data = (json.dumps(extraction, indent=2, sort_keys=True) + '\n').encode()
    digest = sha256(data).hexdigest()
    with TemporaryDirectory() as temp:
        scratch = Path(temp)
        report = scratch / 'queries.json'
        report.write_bytes(data)
        inputs = (
            root / 'fold/lote',
            root / 'fold/lote_report',
            report,
            panel['queries'],
            panel['references'],
        )
        provenance = panel['provenance']
        result = read(*inputs, provenance)
        assert result == dict(
            panel,
            schema='bindingmt.foldseek_interface_search@0.2',
            provenance=dict(provenance, extraction_report_sha256=digest),
            extraction=extraction,
        )
        assert json.loads(json.dumps(result, allow_nan=False)) == result
        misses = [
            c for c in result['comparisons'] if c['status'] == 'no_reported_match'
        ]
        labels = {c['query'] for c in misses}
        assert len(misses) == 100 and len(labels) == 10
        assert all(extraction['queries'][q]['status'] == 'extracted' for q in labels)
        truncated = read(*inputs, dict(provenance, status='truncated'))
        assert truncated['hits'] == panel['hits']
        assert truncated['comparisons'] == [
            c if c['hit_indices'] else dict(c, status='indeterminate')
            for c in panel['comparisons']
        ]
        print('31 extracted queries · 310 comparisons, 210 assignments, 420 alignments')
        print(
            '100 unreported pairs across 10 extracted queries · 100 indeterminate if truncated'
        )
        identity_control(root, scratch, panel, extraction)
    if output is not None:
        with output.open('xb') as stream:
            stream.write(data)
    print('Query extraction SHA-256', digest)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument(
        '--output', type=Path, help='Write the verified query record to a new file.'
    )
    args = parser.parse_args()
    check(args.root, args.output)
