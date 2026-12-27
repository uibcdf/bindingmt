"""Verify the local 1TCD controls and compare independent axes with the TIMs panel."""

import argparse
import hashlib
import json
import runpy
import shutil
from pathlib import Path

import bindingmt as bmt

BINARY = '07c2d2c00b2304c45e3bbcb05c3af07a96ee22c609516294803ff71e4dc31e48'
READER = (
    Path(__file__).resolve().parents[1]
    / 'interface_search_2026-12-15'
    / 'check_extraction.py'
)


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def live(raw, output, references):
    import molsysmt as msm
    import numpy as np

    command = shutil.which('foldseek')
    assert command and digest(Path(command)) == BINARY
    systems = {}
    for label, entry in references.items():
        source = entry['source']
        path = raw / Path(source['file']).name
        mol = msm.convert(str(path.resolve()), to_form='molsysmt.MolSys')
        assembly = msm.build.make_bioassembly(
            mol, bioassembly=source['assembly'], return_report=True
        )
        copies = [
            {
                key: row[key]
                for key in ('source_chain_id', 'output_chain_id', 'operation_index')
            }
            for row in assembly['report']['chain_copies']
            if row['output_chain_id'] in entry['chain_ids']
        ]
        assert copies == source['copies']
        systems[label.rsplit('_', 2)[0]] = dict(
            molecular_system=assembly['molecular_system'], source=source
        )

    control = systems['1TCDbio1']
    original = control['molecular_system']
    before = msm.get(original, coordinates=True).copy()
    apart = msm.structure.translate(
        original,
        selection='chain_index==1',
        translation=bmt.pyunitwizard.quantity([[[30.0, 0.0, 0.0]]], 'nm'),
    )
    # Synthetic transport control. No biological interpretation.
    first = msm.extract(original, selection='chain_index==0 and group_index<20')
    shifted = msm.structure.translate(
        first, translation=bmt.pyunitwizard.quantity([0.5, 0.0, 0.0], 'nm')
    )
    short = msm.merge([first, shifted])
    msm.set(short, element='chain', chain_id=['A', 'B'])
    occupancy = msm.get(short, element='atom', occupancy=True).copy()
    occupancy[0, 0] = np.nan
    msm.set(short, element='atom', occupancy=occupancy.copy())
    queries = dict(
        control=control,
        apart=dict(
            molecular_system=apart,
            source=dict(
                file='raw/1TCD.bcif.gz',
                control='assembly 1, chain index 1 shifted +30 nm along x',
            ),
        ),
        short=dict(
            molecular_system=short,
            source=dict(
                file='raw/1TCD.bcif.gz',
                control='assembly 1, chain 0 groups <20 and copy shifted +0.5 nm along x, first occupancy missing',
            ),
        ),
    )
    result = bmt.run_foldseek_interface_search(
        output, queries=queries, references=systems, experimental=True
    )
    assert result['route'] == 'local_executable'
    assert (msm.get(original, coordinates=True) == before).all()
    np.testing.assert_array_equal(
        msm.get(short, element='atom', occupancy=True), occupancy
    )
    return result


def replay(root):
    metadata = json.loads((root / 'run.json').read_bytes())
    assert metadata['provenance']['executable_sha256'] == BINARY
    for path, checksum in metadata['provenance']['extraction_files'].items():
        assert digest(root / path) == checksum
    for role in ('queries', 'references'):
        for label, entry in metadata[role].items():
            path = root / role / (label.rsplit('_', 2)[0] + '.pdb')
            assert digest(path) == entry['sha256']
    return bmt.read_foldseek_interface_search(
        root / 'hits',
        root / 'hits_report',
        extraction_report=root / 'extraction.json',
        experimental=True,
        **metadata,
    )


def compare(root, result, base, panel, queries):
    assert result['references'].keys() == panel['references'].keys()
    for label, entry in result['references'].items():
        for name, value in panel['references'][label].items():
            assert entry[name] == value, (label, name)
    assert result['references']['1TPDbio1_A_B']['chain_names'] == ['A', 'A']
    assert result['queries']['short_A_B']['observation_fields'] == 'omitted'
    assert (
        result['queries']['control_A_B']['sha256']
        == panel['queries']['control_A_B']['sha256']
    )
    states = {
        'control_A_B': 'reported',
        'apart_A_B': 'no_interface_extracted',
        'short_A_B': 'no_reported_match',
    }
    assert len(result['comparisons']) == 30
    for pair in result['comparisons']:
        assert pair['status'] == states[pair['query']], pair
    assert len(result['hits']) == 10
    for old, new in [('lote', 'hits'), ('lote_report', 'hits_report')]:
        original = (base / 'fold' / old).read_bytes().splitlines(keepends=True)
        current = (root / new).read_bytes().splitlines(keepends=True)
        assert current == [
            line for line in original if line.startswith((b'control_A_B', b'query\t'))
        ]
    print('30 comparisons, 10 hits, 10 absent interfaces, 10 unreported matches')
    # Keep the two producer identities separate. Check all native spans directly.
    evidence = result['extraction']
    assert evidence['executable_sha256'] != queries['executable_sha256']
    assert evidence['parameters'] == queries['parameters']
    assert len(queries['queries']) == 31 and len(evidence['references']) == 10
    assert len(panel['comparisons']) == 310 and len(panel['hits']) == 210
    count = 0
    for hit in panel['hits']:
        q = queries['queries'][hit['query']]['chain_lengths']
        t = evidence['references'][hit['target']]['chain_lengths']
        for (a, b), row in zip(hit['chain_pairs'], hit['alignments'], strict=True):
            assert 1 <= row['qstart'] <= row['qend'] <= q[a]
            assert 1 <= row['tstart'] <= row['tend'] <= t[b]
            count += 1
    assert count == 420
    assert sum(c['status'] == 'no_reported_match' for c in panel['comparisons']) == 100
    print('310 original comparisons, 420 alignments within both measured axes')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path, help='Verified December 15 replay directory')
    parser.add_argument(
        'run', type=Path, help='Existing run or new destination with --live'
    )
    parser.add_argument(
        '--live',
        metavar='RAW',
        type=Path,
        help='Explicitly run the pinned CLI using these eight BCIF files',
    )
    args = parser.parse_args()
    previous = runpy.run_path(str(READER))
    panel = previous['verified_panel'](args.base)
    queries = previous['query_report'](args.base, panel)
    if args.live:
        measured = live(args.live, args.run, panel['references'])
    result = replay(args.run)
    if args.live:
        assert measured == dict(result, route='local_executable')
    compare(args.run, result, args.base, panel, queries)
