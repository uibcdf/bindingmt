"""Apply the registered TIMs pairing criteria to archived JSON observations."""

import argparse
import csv
import json
from collections import Counter
from hashlib import sha256
from io import StringIO
from itertools import product
from math import isfinite
from pathlib import Path
from zipfile import ZipFile

_COUNTS = {'relaxed': (16, 16, 18), 'grid': (29, 11, 24)}
_TARGETS = ('P04789', 'P52270', 'P60174')
_TOTALS = {'P04789': 120, 'P52270': 116, 'P60174': 136}


def label(row):
    recovered, totals, rmsd = (
        row[k] for k in ('recovered', 'denominators', 'irmsd_nm')
    )
    assert (
        len(recovered) == len(totals) == len(rmsd) == 2 and totals[0] == totals[1] > 0
    )
    assert all(0 <= n <= totals[0] for n in recovered)
    assert all(isfinite(x) and x >= 0 for x in rmsd)
    if min(recovered) * 2 >= totals[0] and max(rmsd) < 0.3:
        return 'near'
    if max(recovered) * 2 < totals[0] and min(rmsd) >= 0.3:
        return 'discordant'
    return 'intermediate'


def difference(x, y):
    assert all(isfinite(v) and v >= 0 for v in (x, y)) and x + y > 0
    return 2 * abs(x - y) / (x + y)


def next_offset(boundary, extra, target):
    """Exploratory extension of a 300 pm boundary, using only area."""
    assert boundary['offset_pm'] == 300
    if any(difference(row['area'], target) <= 0.05 for row in [boundary, *extra]):
        return None
    above, below = boundary, None
    for row in extra:
        if row['area'] > target:
            above = row
        else:
            below = row
    if below is None:
        return (450, 600, None)[len(extra)]
    if sum(r['offset_pm'] not in (450, 600) for r in extra) >= 2:
        return None
    weight = (above['area'] - target) / (above['area'] - below['area'])
    lo, hi = above['offset_pm'], below['offset_pm']
    pm = round(lo + weight * (hi - lo))
    return pm if lo < pm < hi else None


def review(rows):
    assert len({r['name'] for r in rows}) == len(rows)
    near = [r for r in rows if label(r) == 'near']
    discordant = [r for r in rows if label(r) == 'discordant']
    comparisons = sorted(
        (difference(a['area'], b['area']), a['name'], b['name'])
        for a, b in product(near, discordant)
        if all(
            a.get(field) == b.get(field) for field in ('seed', 'system', 'chemistry')
        )
    )
    return dict(
        counts=dict(Counter(map(label, rows))),
        comparisons=len(comparisons),
        matched=[c for c in comparisons if c[0] <= 0.05],
        closest=comparisons[0] if comparisons else None,
        smallest_near=min((r['area'] for r in near), default=None),
        largest_discordant=max((r['area'] for r in discordant), default=None),
    )


def summarize(folder):
    reports = {}
    for panel, counts in _COUNTS.items():
        for target, n in zip(_TARGETS, counts, strict=True):
            key = f'{panel}-{target}'
            blocks = (
                ['732', '1732'] if panel == 'relaxed' else list(range((n + 5) // 6))
            )
            rows = [
                r
                for block in blocks
                for r in json.loads((folder / f'{key}-{block}.json').read_bytes())
            ]
            assert len(rows) == n and all(
                r['name'].startswith(target + '-') for r in rows
            )
            for r in rows:
                assert r['denominators'] == [_TOTALS[target]] * 2
                assert max(r['recovered']) <= r['contacts']
                if panel == 'relaxed':
                    assert r['seed'] in ('732', '1732') and r['name'].endswith(
                        '-' + r['seed']
                    )
                    assert len(r['chemistry']) == len(r['system']) == 64
                else:
                    assert not {'seed', 'chemistry', 'system'}.intersection(r)
                    assert int(r['trial']['short']) == 0
                    assert int(r['trial']['contacts']) == r['contacts'] >= 55
            unique, repeats = {}, []
            for row in rows:
                first = unique.setdefault(row['balls_sha256'], row)
                if row is not first:
                    assert panel == 'grid' and label(row) == label(first)
                    assert row['table_sha256'] == first['table_sha256']
                    repeats.append([first['name'], row['name']])
            reports[key] = dict(
                **review(rows),
                unique_inputs=len(unique),
                repeats=repeats,
                unique_comparisons=review(list(unique.values()))['comparisons'],
            )
    return reports


def check_population(folder, archive):
    """Reconstruct the grid prefilter and check identities against the source rows."""
    counts = {}
    with ZipFile(archive) as inputs:
        for key, n in zip(_TARGETS, _COUNTS['grid'], strict=True):
            source = sha256(inputs.read(f'./run/{key}/1MO0.h5msm')).hexdigest()
            trials = []
            for prefix in ('', 'extra/', 'fine/'):
                data = inputs.read(f'./{prefix}series/{key}/trials.csv')
                trials.extend(csv.DictReader(StringIO(data.decode())))
            eligible = [r for r in trials if int(r['short']) == 0]
            selected = [r for r in eligible if int(r['contacts']) >= 55]
            measured = [
                r
                for i in range((n + 5) // 6)
                for r in json.loads((folder / f'grid-{key}-{i}.json').read_bytes())
            ]
            assert len(trials) == 5523 and len(selected) == n
            for r, observed in zip(selected, measured, strict=True):
                assert observed['source_sha256'] == source
                assert observed['trial'] == r
                assert observed['name'] == '-'.join((key, r['band'], r['trial']))
            counts[key] = dict(
                trials=len(trials), without_short_pairs=len(eligible), selected=n
            )
    return counts


def check_separation(folder):
    """Re-select without loading any shape or energy scores."""
    selections = []
    for seed in ('732', '1732'):
        relaxed = json.loads((folder / f'relaxed-P52270-{seed}.json').read_bytes())
        fine = next(x for x in relaxed if x['name'] == f'P52270-fine-{seed}')
        assert label(fine) == 'discordant'
        for pose in ('1MO0', '1TPD', 'small'):
            key = f'P52270-{pose}-{seed}'
            source = next(x for x in relaxed if x['name'] == key)
            assert label(source) == 'near'
            assert all(source[k] == fine[k] for k in ('system', 'chemistry'))
            selection = json.loads((folder / f'{key}-selection.json').read_bytes())
            assert selection['target'] == fine and selection['name'] == key
            rows = []
            for i in range(3):
                block = json.loads((folder / f'{key}-block{i}.json').read_bytes())
                assert (
                    block['name'] == key
                    and block['direction'] == selection['direction']
                )
                assert (
                    block['source_sha256']
                    == selection['source_sha256']
                    == source['source_sha256']
                )
                rows.extend(block['rows'])
            assert [r['offset_pm'] for r in rows] == list(range(0, 301, 10))
            assert rows[0]['area'] == source['area']
            gap, offset = min(
                (difference(r['area'], fine['area']), r['offset_pm']) for r in rows
            )
            best = rows[offset // 10]
            assert (best, gap) == (selection['selected'], selection['gap'])
            assert selection['denominators'] == fine['denominators']
            assert max(selection['recovered']) <= best['contacts']
            assert label(selection) == selection['classification']
            assert selection['matched'] == (
                gap <= 0.05 and best['short'] == 0 and label(selection) == 'near'
            )
            selections.append(
                dict(
                    parent=key,
                    offset_pm=offset,
                    area=best['area'],
                    gap=gap,
                    contacts=best['contacts'],
                    recovered=selection['recovered'],
                    irmsd_nm=selection['irmsd_nm'],
                    classification=label(selection),
                    matched=selection['matched'],
                )
            )
    return selections


def check_overlaps(folder, selection):
    key = selection['name']
    parent = json.loads((folder / f'{key}-block0.json').read_bytes())['rows'][0]
    records = json.loads((folder / f'{key}-overlaps.json').read_bytes())
    counts = {}
    for case, geometry in (
        ('parent', parent),
        ('opening', selection['selected']),
        ('fine', selection['target']),
    ):
        assert records[case]['balls_sha256'] == geometry['balls_sha256']
        counts[case] = {}
        for kind, size in (('heavy', 1925), ('all', 3886)):
            screen = records[case][kind]
            assert screen['status'] == 'evaluated' and screen['n_pairs_unassessed'] == 0
            assert screen['n_pairs_evaluated'] == size**2
            assert screen['overlap_threshold_nm'] == 0.04
            n = screen['n_overlaps']
            assert len(screen['witnesses']) == min(5, n)
            if n:
                assert screen['max_overlap_nm'] == screen['witnesses'][0]['overlap_nm']
            counts[case][kind] = dict(count=n, maximum_nm=screen['max_overlap_nm'])
    return counts


def check_extensions(folder, previous):
    """Check the area-only stopping rule before reopening the separate scores."""
    from summarize_tctim import _read, _replay

    reference = _read(previous / '1TCD.json')
    result = []
    for seed in ('732', '1732'):
        key = f'P52270-1MO0-{seed}'
        original = json.loads((folder / f'{key}-selection.json').read_bytes())
        extended = json.loads((folder / f'{key}-extended.json').read_bytes())
        selection = extended['selection']
        for field in ('source_sha256', 'name', 'direction', 'target', 'denominators'):
            assert selection[field] == original[field]
        target = original['target']
        boundary = original['selected']
        extra = extended['additional']
        for i, row in enumerate(extra):
            assert next_offset(boundary, extra[:i], target['area']) == row['offset_pm']
        assert next_offset(boundary, extra, target['area']) is None
        gap, offset = min(
            (difference(r['area'], target['area']), r['offset_pm'])
            for r in [boundary, *extra]
        )
        best = selection['selected']
        assert best in [boundary, *extra] and (gap, offset) == (
            selection['gap'],
            best['offset_pm'],
        )
        assert label(selection) == selection['classification']
        assert selection['matched'] == (
            gap <= 0.05 and best['short'] == 0 and label(selection) == 'near'
        )
        sample = json.loads((folder / f'{key}-diagnostic.json').read_bytes())
        assert sample['selection'] == selection
        area = sample['area']
        assert area['total'] == best['area']
        assert area['provider']['table_sha256'] == best['table_sha256']
        assert area['context']['balls_sha256'] == best['balls_sha256']
        assert len(sample['contacts']) == best['contacts']
        mapped = [_replay(reference, sample, order) for order in ('AB', 'BA')]
        assert [r[0] for r in mapped] == selection['recovered']
        energy = sample['energy']
        identity = energy['model_identity']
        assert (
            identity['status'] == 'verified'
            and identity['expected'] == identity['observed']
        )
        for field in ('chemistry', 'system'):
            assert identity['observed'][field + '_sha256'] == target[field]
        assert energy['coverage']['n_unassessed'] == 0
        assert sorted(energy['group_pairs']) == sorted(sample['contacts'])
        total = energy['totals']['total_kj_mol']
        assert abs(total - sample['openmm_reference_kj_mol']) < 1e-5
        result.append(
            dict(
                parent=key,
                offset_pm=offset,
                gap=gap,
                area=best['area'],
                classification=label(selection),
                recovered=selection['recovered'],
                irmsd_nm=selection['irmsd_nm'],
                overlap=[r[1] for r in mapped],
                total_kj_mol=total,
                steric=check_overlaps(folder, selection),
                sc=[sample['shape'][k]['sc'] for k in ('original', 'quarter_z')],
            )
        )
    return result


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Use Python with assertions enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument(
        '--inputs', type=Path, help='Verify grid rows against the shared ZIP.'
    )
    parser.add_argument('--separation', action='store_true')
    parser.add_argument(
        '--previous',
        type=Path,
        help='Also replay the diagnostic extensions against the earlier 1TCD record.',
    )
    args = parser.parse_args()
    report = summarize(args.folder)
    if args.separation or args.previous:
        assert all(not row['matched'] for row in report.values())
        report['separation'] = check_separation(args.folder)
    if args.inputs:
        report['population'] = check_population(args.folder, args.inputs)
    if args.previous:
        report['extensions'] = check_extensions(args.folder, args.previous)
    print(
        json.dumps(
            report,
            indent=2,
            sort_keys=True,
            allow_nan=False,
        )
    )
