"""Replay the archived TcTIM orientations against held-out 1TCD, one batch at a time."""

import argparse
import csv
import json
import subprocess
import tarfile
from hashlib import sha256
from math import isclose
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import molsysmt as msm
import numpy as np
import pyunitwizard as puw
from compare_shape import _RADII, _ROSETTA, _ROTATIONS_SC, _rosetta, _side, _submit
from contact_areas import compare, digest, measure
from review_contact_areas import (
    _BINARY,
    _ROLES,
    _SOURCE,
    _context,
    _distance_pairs,
    _evidence,
)

_CONTROL = '97fc24b70c486a11f3a0244057fd6a5df78b0785b6c6972d7f316e061a5b421e'
_REFERENCE = 'bdce7d26d1ad15bc7767f665a29e420e105baf4bab7782569d85da04fddec5a8'
_SUBSET = 'd337b6e80448c09402f67242ce05f982fafaa358abd8b21d38a5bab85828a378'
_INPUTS = {
    'energia_interfaz_2026-12-14.csv': '80c34583b0a1a1f3d599671daa094a1d048e5110b0d01f7e5045fe296f5f82ab',
    'recibo_identidad_2026-12-14.json': '8e26bb6d4021447c5769135f51d07c7961627dc8ebe017e9667bbd9ac2bc01c0',
    'identidad_energia_2026-12-14.tar.gz': 'caf8a35faed961f7b6d49196f573bf01d0fedc94dcf0a1416283657dde30a66f',
    'alternativas_controles_2026-12-14.tar.gz': 'c0d9cf1a16cd9542ee6269fd48ade1e432bda47c3073648a3eb512ffdc645801',
    'relajacion_controles_2026-12-14.tar.gz': '7c60caeaa803f19d7ea955ffd678c333ddf3fba7f04d7a1c97bcfaac0cc7d262',
}
_ALTERNATIVES = dict(small='', medium='', large='', offset='extra/', fine='fine/')
_POSES = (*_ALTERNATIVES, '1MO0', '1TPD', 'crystal')


def _check(path, expected):
    assert sha256(path.read_bytes()).hexdigest() == expected, path


def _members(path, names):
    _check(path, _INPUTS[path.name])
    results = {}
    with tarfile.open(path, 'r|gz') as archive:
        for member in archive:
            if member.name in names:
                assert member.isfile() and member.name not in results
                results[member.name] = archive.extractfile(member).read()
    assert results.keys() == set(names)
    return results


def _originals(folder, seed, poses):
    table, receipt, supplement, alternatives, templates = [
        folder / name for name in _INPUTS
    ]
    for path in (table, receipt):
        _check(path, _INPUTS[path.name])
    with table.open() as stream:
        rows = [
            r
            for r in csv.DictReader(stream)
            if r['accession'] == 'P52270' and r['seed'] == seed
        ]
    assert len(rows) == len(_POSES) and {r['pose'] for r in rows} == set(_POSES)
    receipts = json.loads(receipt.read_bytes())['reports']
    reports = {pose: f'./interfaces/P52270-{pose}-{seed}.json' for pose in poses}
    energies = _members(supplement, reports.values())
    for archive in (alternatives, templates):
        members = {
            pose: f'./{_ALTERNATIVES.get(pose, "")}runs/P52270/{pose}/{seed}/min/modelo.h5msm'
            for pose in poses
            if (pose in _ALTERNATIVES) == (archive == alternatives)
        }
        if not members:
            continue
        models = _members(archive, members.values())
        for pose, member in members.items():
            row = next(r for r in rows if r['pose'] == pose)
            key = Path(reports[pose]).stem
            yield key, models[member], row, energies[reports[pose]], receipts[key]


def _subset(path, seed, poses):
    _check(path, _SUBSET)
    with ZipFile(path) as source:
        index = json.loads(source.read('index.json'))
        for pose in poses:
            key = f'P52270-{pose}-{seed}'
            row, receipt = index[key]
            yield (
                key,
                source.read(key + '.h5msm'),
                row,
                source.read(key + '.json'),
                receipt,
            )


def _inputs(path, seed, poses):
    read = _originals if path.is_dir() else _subset
    for key, model, row, raw, receipt in read(path, seed, poses):
        assert key == f'{row["accession"]}-{row["pose"]}-{row["seed"]}'
        assert sha256(raw).hexdigest() == receipt['sha256']
        assert sha256(model).hexdigest() == row['source_sha256']
        yield key, model, row, json.loads(raw), receipt


def _energy(system, context, pairs, report, receipt, row):
    assert report['status'] == 'evaluated' and report['unit'] == 'kJ/mol'
    assert report['structure_index'] == report['chemical_state_index'] == 0
    assert report['coverage']['n_unassessed'] == 0
    assert report['coverage']['n_group_pairs'] == 251**2
    identity = report['model_identity']
    observed = identity['observed']
    assert identity['status'] == 'verified' and identity['expected'] == observed
    assert all(receipt[k] == observed[k] for k in ('system_sha256', 'chemistry_sha256'))
    assert all(
        report['provider'][k] == observed[k]
        for k in ('coordinates_nm_sha256', 'atom_map_sha256', 'system_sha256')
    )
    xyz = np.asarray(
        puw.get_value(msm.get(system, coordinates=True), to_unit='nm'), dtype='<f8'
    )
    indices = report['particle_to_atom_indices']
    assert xyz.shape == (1, len(indices), 3) and sorted(indices) == list(
        range(len(indices))
    )
    assert sha256(xyz.tobytes()).hexdigest() == observed['source_coordinates_nm_sha256']
    assert (
        sha256(xyz[0, indices].tobytes()).hexdigest()
        == observed['coordinates_nm_sha256']
    )
    assert [s['name'] for s in report['sides']] == _ROLES
    groups = [g for side in report['sides'] for g in side['groups']]
    for g, archived in zip(context['groups'], groups, strict=True):
        assert all(archived[k] == v for k, v in g.items())
    assert sorted(report['group_pairs']) == sorted(pairs) and len(pairs) == int(
        row['contacts']
    )
    total = report['totals']['total_kj_mol']
    assert total == receipt['total_kj_mol']
    assert isclose(total, float(row['ab_kj_mol']), rel_tol=0, abs_tol=1e-5)
    return dict(
        **receipt,
        identity=observed,
        totals=report['totals'],
        remainder=report['remainder'],
    )


def _shape(args, system, context):
    heavy = msm.extract(system, selection=context['atom_indices'])
    turn = _ROTATIONS_SC['quarter_z']
    shape = {}
    for name, sample in [
        ('original', heavy),
        ('quarter_z', msm.structure.rotate(heavy, rotation=turn)),
    ]:
        axes, sides = zip(*[_side(sample, r) for r in _ROLES], strict=True)
        assert [i for axis in axes for i in axis['atom_index']] == context[
            'atom_indices'
        ]
        assert [g for axis in axes for g in axis['group_index']] == context[
            'group_indices'
        ]
        coords = np.concatenate([side[0] for side in sides])
        if name == 'original':
            original = coords
        else:
            np.testing.assert_allclose(coords, original @ turn.T, rtol=0, atol=1e-10)
        request = _submit(sides, axes)
        counts = [len(s[0]) for s in sides]
        radii, result = _rosetta(args.root, args.control, request, 15, counts, False)
        shape[name] = dict(
            request_sha256=sha256(request.encode()).hexdigest(),
            radii_sha256=digest(radii),
            **result,
        )
    assert shape['original']['radii_sha256'] == shape['quarter_z']['radii_sha256']
    return shape


def _observation(args, path, key, row=None, report=None, receipt=None):
    system = msm.h5msm.read(str(path))
    context, balls = _context(
        system, key, source_sha256=sha256(path.read_bytes()).hexdigest()
    )
    pairs = _distance_pairs(system)
    assert len(set(map(tuple, pairs))) == len(pairs)
    energy = (
        None if row is None else _energy(system, context, pairs, report, receipt, row)
    )
    area = measure(context, _ROLES, _evidence(args.voronota, context, balls))
    assert area['status'] == 'evaluated' and area['n_group_pairs'] == 251**2
    shape = _shape(args, system, context)
    print(
        key,
        len(pairs),
        area['total'],
        shape['original']['sc'],
        shape['quarter_z']['sc'],
        flush=True,
    )
    return dict(area=area, shape=shape, energy=energy, contacts=pairs)


def _match(reference, sample, order):
    def chain(case, role):
        return [g for g in case['area']['context']['groups'] if g['chain_id'] == role]

    assignment = []
    for left, right in zip(_ROLES, order, strict=True):
        a, b = chain(reference, left), chain(sample, right)
        assert len(a) == len(b) == 251
        groups = []
        for g, h in zip(a, b, strict=True):
            assert (g['group_id'], g['group_name']) == (h['group_id'], h['group_name'])
            groups.append([g['group_index'], h['group_index']])
        assignment.append(dict(left=left, right=right, groups=groups))
    comparison = compare(reference['area'], sample['area'], assignment)
    assert comparison['status'] == 'complete' and comparison['n_mapped'] == 251**2
    a, b = [dict(side['groups']) for side in assignment]
    mapped = {
        (a[i], b[j]) if order == 'AB' else (b[j], a[i])
        for i, j in reference['contacts']
    }
    recovered = sorted(mapped.intersection(map(tuple, sample['contacts'])))
    return dict(area=comparison, recovered=recovered)


def _save(path, record):
    with path.open('x') as stream:
        json.dump(
            record, stream, sort_keys=True, allow_nan=False, separators=(',', ':')
        )
        stream.write('\n')


def run(args):
    _check(args.reference, _SOURCE)
    _check(args.voronota, _BINARY)
    _check(args.control, _CONTROL)
    _check(args.root / 'database/scoring/score_functions/sc/sc_radii.lib', _RADII)
    assert (
        subprocess.check_output(
            ['git', '-C', args.root, 'rev-parse', 'HEAD'], text=True
        ).strip()
        == _ROSETTA
    )
    target = args.output / '1TCD.json'
    if not target.exists():
        _save(target, _observation(args, args.reference, '1TCD'))
    _check(target, _REFERENCE)
    reference = json.loads(target.read_bytes())
    assert (
        len(reference['contacts']) == 116
        and reference['area']['n_contact_pairs'] == 127
    )
    with TemporaryDirectory() as work:
        for key, source, row, report, receipt in _inputs(
            args.evidence, args.seed, args.poses
        ):
            path = Path(work) / f'{key}.h5msm'
            path.write_bytes(source)
            sample = _observation(args, path, key, row, report, receipt)
            matches = {
                order: _match(reference, sample, order) for order in ('AB', 'BA')
            }
            assert row['reference'] == '1TCD' and int(row['total']) == len(
                reference['contacts']
            )
            for order, column in [('AB', 'recovered'), ('BA', 'swapped_recovered')]:
                assert len(matches[order]['recovered']) == int(row[column])
            _save(
                args.output / f'{key}.json',
                dict(**sample, matches=matches, reference_sha256=digest(reference)),
            )


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Use Python without optimization for the control checks.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        'evidence',
        type=Path,
        help='Original TIMs evidence directory or the verified P52270.zip subset',
    )
    for field in ('reference', 'voronota', 'root', 'control', 'output'):
        parser.add_argument(field, type=Path)
    parser.add_argument('seed', choices=('732', '1732'))
    parser.add_argument('poses', nargs='+', choices=_POSES)
    options = parser.parse_args()
    if len(set(options.poses)) != len(options.poses):
        parser.error('Supply each pose once per seed.')
    run(options)
