"""Replay the five original OvTIM placements from the TIMs consensus archive."""

import argparse
import json
from hashlib import sha256
from itertools import combinations
from math import isclose
from pathlib import Path
from tarfile import open as open_tar
from tempfile import TemporaryDirectory

import molsysmt as msm

import bindingmt as bmt

_ARCHIVE = '24f741a3ac9b27fd4c6813f3fc18cb05cf565bba10417b36a3312b6af8c158b8'
_IDS = [f'placement-{i}' for i in range(3, 8)]


def read_models(path):
    if sha256(path.read_bytes()).hexdigest() != _ARCHIVE:
        raise ValueError('Expected the original TIMs consensus archive.')
    models, sources = {}, {}
    with TemporaryDirectory() as tmp, open_tar(path) as archive:
        hypotheses = json.load(archive.extractfile('./run/ov/placements.json'))[
            'hypotheses'
        ]
        baseline = json.load(archive.extractfile('./run/ov/comparison.json'))
        rows = {item['hypothesis_id']: item for item in hypotheses}
        for key in _IDS:
            target = Path(tmp) / f'{key}.h5msm'
            target.write_bytes(archive.extractfile(f'./run/ov/{target.name}').read())
            models[key] = dict(
                molecular_system=msm.h5msm.read(str(target)),
                placement=rows[key]['placement'],
            )
            sources[key] = rows[key]['structure_ref']
    return models, sources, baseline


def verify(report, baseline):
    rows = report['comparisons']
    assert [(r['base_id'], r['candidate_id']) for r in rows] == list(
        combinations(_IDS, 2)
    )
    assert all(r['status'] == 'evaluated' for r in rows)
    for row in rows:
        for side in ('A', 'B'):
            coverage = row['coverage'][side]
            assert coverage['paired_groups'] == 252
            assert coverage['paired_backbone_atoms'] == 1008
    assert baseline['reference_id'] == report['reference_id'] == _IDS[0]
    for key, model in report['models'].items():
        previous = baseline['models'][key]
        for field in ('roles', 'placement_sha256'):
            assert model[field] == previous[field]
        assert model['contacts']['pairs'] == previous['contacts']['pairs']
    for row in rows[:4]:
        previous = baseline['models'][row['candidate_id']]
        assert row['contacts'] == previous['vs_reference']
        for direction, fit in row['orientation'].items():
            old = previous['orientation'][direction]
            for field in ('fit_atom_pairs', 'measured_atom_pairs'):
                assert fit[field] == old[field]
            assert isclose(fit['rmsd_nm'], old['rmsd_nm'], abs_tol=1e-10, rel_tol=0)
    all_models, subset = report['all_models'], report['subset']
    assert subset['model_ids'] == _IDS[:3]
    for summary, expected in ((all_models, (103, 150)), (subset, (111, 141))):
        assert (len(summary['intersection']), len(summary['union'])) == expected
    support = all_models['support']
    assert all(len(r['assessable_source_ids']) == 4 for r in support)
    assert sum(len(r['present_source_ids']) >= 2 for r in support) == 136
    assert sum(len(r['present_source_ids']) == 4 for r in support) == 107
    assert {
        tuple(item['pair']): item['present_ids'][-1]
        for item in support
        if len(item['present_source_ids']) == 4 and item['n_present'] == 4
    } == {(73, 101): _IDS[4], (75, 102): _IDS[3], (85, 19): _IDS[3], (102, 75): _IDS[3]}
    print(report['method'])
    print('10 pairs, 20 RMSDs, 4 archived rows matched. All 103/150, subset 111/141.')
    print('136 contacts in at least two sources, 107 in all four.')


def check_bases(models, report):
    """Independently select each baseline with the single-reference API."""
    for i, key in enumerate(_IDS[:-1]):
        reference = bmt.compare_interface_models(
            {k: models[k] for k in _IDS[i:]},
            reference_id=key,
            cutoff='5 angstrom',
            max_dense_pairs=5_000_000,
        )
        for row in report['comparisons']:
            if row['base_id'] == key:
                expected = reference['models'][row['candidate_id']]
                assert row['contacts'] == expected['vs_reference']
                assert row['orientation'] == expected['orientation']
    print('All ten contact differences and both orientations per row matched exactly.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    parser.add_argument(
        '--output',
        type=Path,
        help='Optional new JSON file for the complete pair report.',
    )
    parser.add_argument(
        '--check-bases',
        action='store_true',
        help='Repeat the four individual baseline calculations to check every row.',
    )
    args = parser.parse_args()
    models, sources, baseline = read_models(args.archive)
    report = bmt.compare_interface_model_pairs(
        models,
        reference_id=_IDS[0],
        cutoff='5 angstrom',
        max_comparisons=10,
        subset_ids=_IDS[:3],
        source_ids=sources,
        max_dense_pairs=5_000_000,
    )
    verify(report, baseline)
    if args.check_bases:
        check_bases(models, report)
    if args.output:
        with args.output.open('x', encoding='utf-8') as stream:
            json.dump(report, stream, allow_nan=False)


if __name__ == '__main__':
    main()
