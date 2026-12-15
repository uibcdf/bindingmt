"""Reconcile the TIMs tables on a local, already verified extraction."""

import argparse
import csv
import json
from hashlib import sha256
from pathlib import Path

import bindingmt as bmt


def replay(root, provenance):
    archive = json.loads((root / 'exportacion.json').read_text())
    archive['queries/control.pdb'] = archive['refs/1TCDbio1.pdb']
    catalogs = {'queries': {}, 'refs': {}}
    for name, meta in archive.items():
        path = Path(name)
        label = path.stem + '_' + '_'.join(meta['chain_ids'])
        catalogs[path.parent.name][label] = meta
    result = bmt.read_foldseek_interface_search(
        root / 'fold/lote',
        root / 'fold/lote_report',
        queries=catalogs['queries'],
        references=catalogs['refs'],
        provenance=json.loads(provenance.read_text()),
        experimental=True,
    )
    assert json.loads(json.dumps(result, allow_nan=False)) == result
    assert len(result['queries']) == 31 and len(result['references']) == 10
    native = result['hits']
    assert len(native) == 210 and len(result['comparisons']) == 310
    lookup = {(r['query'], r['target']): r for r in result['comparisons']}
    with (root / 'interfaces.csv').open() as stream:
        for row in csv.DictReader(stream):
            comparison = lookup.pop((row['query'], row['target']))
            if row['status'] == 'not_reported':
                assert (
                    comparison['status'] == 'no_reported_match'
                    and comparison['hit_indices'] == []
                )
                continue
            assert row['status'] == comparison['status'] == 'reported'
            (i,) = comparison['hit_indices']
            hit = native[i]
            assert i + 1 == hit['row'] == int(row['row'])
            assert hit['assignment_id'] == row['assignment']
            assert hit['chain_pairs'] == [
                list(pair)
                for pair in zip(
                    row['query_order'].split(','),
                    row['target_order'].split(','),
                    strict=True,
                )
            ]
            for key, source in zip(
                (
                    'complexqtmscore',
                    'complexttmscore',
                    'interfacelddt',
                    'qcomplexcoverage',
                    'tcomplexcoverage',
                ),
                (
                    'query_TM',
                    'target_TM',
                    'interface_LDDT',
                    'query_coverage',
                    'target_coverage',
                ),
                strict=True,
            ):
                assert hit[key] == float(row[source])
            for alignment, (a, b) in zip(
                hit['alignments'], hit['chain_pairs'], strict=True
            ):
                assert (
                    alignment['query'] == row['query'] + '_' + a
                    and alignment['target'] == row['target'] + '_' + b
                )
                assert alignment['qend'] <= int(row['extracted_' + a])
    assert not lookup
    return result


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('provenance', type=Path)
    args = parser.parse_args()
    assert (
        sha256(args.provenance.read_bytes()).hexdigest()
        == 'b723dc4e740a29e8aa91328f6e172c000fa15e021b8808337eeac76bbdd2d890'
    )
    result = replay(args.root, args.provenance)
    print(
        len(result['comparisons']), 'comparisons,', len(result['hits']), 'assignments'
    )
