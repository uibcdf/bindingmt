"""Recheck retained TcTIM measurements and print the paired comparison as CSV."""

import argparse
import csv
import json
import sys
from collections import defaultdict
from math import fsum, isclose
from pathlib import Path

from contact_areas import compare, digest

_POSES = ('1MO0', '1TPD', 'small', 'fine', 'offset', 'medium', 'crystal', 'large')


def _read(path):
    case = json.loads(path.read_bytes())
    area = case['area']
    assert area['context']['case'] == path.stem
    assert area['provider']['context_sha256'] == digest(area['context'])
    assert area['n_group_pairs'] == 251**2
    assert area['total'] == fsum(p['area'] for p in area['pairs'])
    for pair in area['pairs']:
        assert fsum(w[2] for w in pair['witnesses']) == pair['area']
    for side in area['sides'].values():
        assert isclose(
            fsum(g['area'] for g in side), area['total'], rel_tol=0, abs_tol=1e-10
        )
    for key in ('original', 'quarter_z'):
        sc = case['shape'][key]
        assert (
            sc['status'] == 'evaluated' and sc['settings']['dots_per_angstrom2'] == 15
        )
        assert sc['sc'] == sum(side['sc'] for side in sc['partners']) / 2
    return case


def _replay(reference, sample, order):
    match = sample['matches'][order]
    assignment = match['area']['assignment']
    assert [s['right'] for s in assignment] == list(order)
    area = compare(reference['area'], sample['area'], assignment)
    assert area == match['area'] and area['n_mapped'] == 251**2
    a, b = [dict(side['groups']) for side in assignment]
    mapped = {
        (a[i], b[j]) if order == 'AB' else (b[j], a[i])
        for i, j in reference['contacts']
    }
    recovered = sorted(mapped.intersection(map(tuple, sample['contacts'])))
    assert recovered == list(map(tuple, match['recovered']))
    return len(recovered), area['overlap']


def summarize(folder):
    reference = _read(folder / '1TCD.json')
    assert len(reference['contacts']) == 116
    groups = defaultdict(set)
    geometries = set()
    rows = []
    for pose in _POSES:
        for seed in (732, 1732):
            sample = _read(folder / f'P52270-{pose}-{seed}.json')
            assert sample['reference_sha256'] == digest(reference)
            energy = sample['energy']
            key = energy['chemistry_sha256'], energy['system_sha256']
            groups[key].add(pose)
            geometries.add(energy['identity']['source_coordinates_nm_sha256'])
            direct, overlap = _replay(reference, sample, 'AB')
            swapped, other = _replay(reference, sample, 'BA')
            rows.append(
                dict(
                    pose=pose,
                    seed=seed,
                    chemistry=key[0],
                    system=key[1],
                    contacts=len(sample['contacts']),
                    reference=len(reference['contacts']),
                    recovered_AB=direct,
                    recovered_BA=swapped,
                    total_kj_mol=energy['total_kj_mol'],
                    remainder_kj_mol=energy['remainder']['total_kj_mol'],
                    area_pairs=sample['area']['n_contact_pairs'],
                    area_angstrom2=sample['area']['total'],
                    overlap_AB=overlap,
                    overlap_BA=other,
                    sc=sample['shape']['original']['sc'],
                    sc_quarter_z=sample['shape']['quarter_z']['sc'],
                )
            )
    assert len(geometries) == 16
    assert list(groups.values()) == [set(_POSES) - {'large'}, {'large'}]
    return rows


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Use Python without optimization for the control checks.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    rows = summarize(parser.parse_args().folder)
    writer = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
