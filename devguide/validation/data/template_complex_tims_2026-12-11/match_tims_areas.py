"""Compare archived TIMs observations by area before consulting Sc or energy."""

import argparse
import csv
import io
import json
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import molsysmt as msm
import numpy as np
import pyunitwizard as puw
from contact_areas import measure
from replay_rigid_trials import center, grid, load, pairs
from review_contact_areas import _BINARY, _ROLES, _context, _evidence
from review_reference import _ROLES as SELECTIONS
from review_reference import _maps
from review_tctim import _ALTERNATIVES, _INPUTS, _SUBSET, _check, _members, _save

import bindingmt as bmt

_SIZES = {'P04789': (3782, 500), 'P52270': (3850, 502), 'P60174': (3752, 498)}
_DIGESTS = {
    'P04789': '1840874b24c1c5d7c43f374b35a3a3e50d1b551e3e88a6dedddf1bdf1b1cd8a8',
    'P52270': '40af13f83cd32034e99d52219513ae8def863a03fc7e82621c3d9edba79be9dd',
    'P60174': '8ebf59b81abbe82c93f88d52401a5ce0edd8729de679ae238a1ef4fd1fa66d6e',
}
_CONTROLS = 'controles_homodimeros_2026-12-14.tar.gz'


def _reference(folder, key):
    path = folder / (key + '.h5msm')
    _check(path, _DIGESTS[key])
    return msm.extract(msm.h5msm.read(str(path)), selection='atom_type!="H"')


def _assessment(sample, reference, maps, name, key):
    result = bmt.assess_interface_against_reference(
        sample,
        reference,
        participants=SELECTIONS,
        reference_participants=SELECTIONS,
        source_id=name,
        reference_id='sha256:' + _DIGESTS[key] + '#heavy',
        assignments=maps,
        max_dense_pairs=4_400_000,
    )
    assert result['status'] == 'evaluated'
    return result


def _metrics(result):
    rows = [result['assignments'][n] for n in ('fixed', 'swapped')]
    return dict(
        recovered=[r['fnat']['numerator'] for r in rows],
        denominators=[r['fnat']['denominator'] for r in rows],
        irmsd_nm=[r['interface_rmsd']['rmsd_nm'] for r in rows],
    )


def _same_axes(sample, reference, contacts, control):
    # The rotations and translations below leave every atom and group in place
    # on its original axis. Reuse the two full #109 maps and reference patch.
    native = set(map(tuple, control['reference']['contact_pairs']))
    recovered, rmsd = [], []
    for order in ('fixed', 'swapped'):
        row = control['assignments'][order]
        mapping = dict(row['group_pairs'])
        projected = {(mapping[i], mapping[j]) for i, j in contacts}
        if order == 'swapped':
            projected = {(j, i) for i, j in projected}
        recovered.append(len(native & projected))
        fit = row['interface_rmsd']
        assert fit['fit_atom_pairs'] == fit['measured_atom_pairs']
        src, dst = zip(*fit['fit_atom_pairs'], strict=True)
        result = msm.structure.get_least_rmsd(
            sample,
            selection=list(src),
            reference_molecular_system=reference,
            reference_selection=list(dst),
            use_gpu=False,
            parallel=False,
            num_threads=1,
        )
        rmsd.append(np.asarray(puw.get_value(result, to_unit='nm')).item())
    return dict(recovered=recovered, denominators=[len(native)] * 2, irmsd_nm=rmsd)


def _area(executable, system, key, name, source):
    context, balls = _context(
        system, name, source_sha256=source, expected_size=_SIZES[key]
    )
    area = measure(context, _ROLES, _evidence(executable, context, balls))
    assert (
        area['status'] == 'evaluated'
        and area['n_group_pairs'] == (_SIZES[key][1] // 2) ** 2
    )
    return dict(
        area=area['total'],
        balls_sha256=context['balls_sha256'],
        table_sha256=area['provider']['table_sha256'],
        n_area_pairs=area['n_contact_pairs'],
    )


def _prior(folder, name, source):
    # A complete previous measurement, tied to the same H5MSM and executable.
    manifest = folder / 'SHA256SUMS'
    _check(manifest, 'f210fe6c0f1c3e70ab33146eaa05c21f54da7c813fdbd447a907eca1aed60811')
    checks = {f: h for h, f in (s.split() for s in manifest.read_text().splitlines())}
    path = folder / (name + '.json')
    _check(path, checks[path.name])
    area = json.loads(path.read_bytes())['area']
    assert area['context']['source_sha256'] == source and area['status'] == 'evaluated'
    assert area['provider']['convention']['executable_sha256'] == _BINARY
    return dict(
        area=area['total'],
        balls_sha256=area['context']['balls_sha256'],
        table_sha256=area['provider']['table_sha256'],
        n_area_pairs=area['n_contact_pairs'],
    )


def _files(args, archive, names):
    if args.evidence.is_dir():
        return _members(archive, names)
    if args.accession == 'P52270' and args.panel == 'relaxed':
        # Reuse the earlier subset rather than archiving the same models twice.
        prior = args.previous / 'P52270.zip'
        _check(prior, _SUBSET)
        with ZipFile(prior) as src:
            return {
                item: src.read('-'.join(item.split('/')[-5:-2]) + '.h5msm')
                for item in names
            }
    with ZipFile(args.evidence) as src:
        return {item: src.read(item) for item in names}


def _relaxed(args):
    table, receipt, _, alternatives, templates = [args.evidence / n for n in _INPUTS]

    def read(path):
        if args.evidence.is_file():
            with ZipFile(args.evidence) as src:
                data = src.read(path.name)
        else:
            data = path.read_bytes()
        assert sha256(data).hexdigest() == _INPUTS[path.name]
        return data

    receipts = json.loads(read(receipt))['reports']
    key = args.accession
    rows = [
        r
        for r in csv.DictReader(io.StringIO(read(table).decode()))
        if r['accession'] == key
    ]
    assert len(rows) == {'P04789': 16, 'P52270': 16, 'P60174': 18}[key]
    with TemporaryDirectory() as folder:
        path = Path(folder) / 'model.h5msm'
        for archive in (alternatives, templates):
            chosen = {}
            for r in rows:
                pose, seed = r['pose'], r['seed']
                if seed == args.block and (pose in _ALTERNATIVES) == (
                    archive == alternatives
                ):
                    prefix = _ALTERNATIVES.get(pose, '')
                    chosen[f'./{prefix}runs/{key}/{pose}/{seed}/min/modelo.h5msm'] = r
            # Preserve the original tar member order also for the reduced ZIPs.
            for member, data in sorted(_files(args, archive, chosen).items()):
                r = chosen[member]
                source = sha256(data).hexdigest()
                assert source == r['source_sha256']
                name = '-'.join((key, r['pose'], r['seed']))
                record = receipts[name]
                path.write_bytes(data)
                s = msm.h5msm.read(str(path))
                a, b = [
                    msm.select(s, selection=expr + ' and atom_type!="H"')
                    for expr in SELECTIONS.values()
                ]
                assert len(pairs(s, a, b, '5 angstrom', 'group')) == int(r['contacts'])
                assert not pairs(s, a, b, '1.8 angstrom', 'atom')
                areas = (
                    _prior(args.previous, name, source)
                    if args.previous and key == 'P52270'
                    else _area(args.voronota, s, key, name, source)
                )
                yield dict(
                    name=name,
                    source_sha256=source,
                    seed=r['seed'],
                    chemistry=record['chemistry_sha256'],
                    system=record['system_sha256'],
                    contacts=int(r['contacts']),
                    recovered=[int(r[c]) for c in ('recovered', 'swapped_recovered')],
                    denominators=[int(r['total'])] * 2,
                    irmsd_nm=[float(r[c]) for c in ('irmsd_nm', 'swapped_irmsd_nm')],
                    **areas,
                )


def _grid(args):
    key = args.accession
    if args.evidence.is_file():
        with TemporaryDirectory() as tmp, ZipFile(args.evidence) as archive:
            path = Path(tmp) / '1MO0.h5msm'
            data = archive.read(f'./run/{key}/1MO0.h5msm')
            path.write_bytes(data)
            original, source = msm.h5msm.read(str(path)), sha256(data).hexdigest()
    else:
        original, source = load(args.evidence / _CONTROLS, key)
    reference = _reference(args.references, key)
    maps = _maps(original, reference, True)
    a, b = [msm.select(original, selection=x) for x in SELECTIONS.values()]
    pivot = grid(original, a, b)[0]['rotation_center'].reshape(1, 1, 3)
    ab = center(original, b) - center(original, a)
    axes = {'AB': ab / np.linalg.norm(ab), **dict(zip('XYZ', np.eye(3), strict=True))}
    archive = args.evidence / list(_INPUTS)[3]
    names = [f'./{prefix}series/{key}/trials.csv' for prefix in ('', 'extra/', 'fine/')]
    data = _files(args, archive, names)
    index = 0
    control = None
    for file in names:
        rows = list(csv.DictReader(io.StringIO(data[file].decode())))
        assert len(rows) == dict(zip(names, (2100, 2268, 1155), strict=True))[file]
        for r in rows:
            if int(r['short']) or int(r['contacts']) < 55:
                continue
            index += 1
            if (index - 1) // 6 != int(args.block):
                continue
            rotation = msm.structure.get_rotation_matrix_from_axis_angle(
                axes[r['axis']], r['degrees'] + ' degrees'
            )
            s = msm.structure.rotate(
                original, selection=b, rotation=rotation, rotation_center=pivot
            )
            shift = int(r['offset_pm']) * axes['AB']
            if 'shift_axis' in r:
                shift += int(r['shift_pm']) * axes[r['shift_axis']]
                shift += int(r.get('shift_y_pm', 0)) * axes['Y']
            msm.structure.translate(
                s,
                selection=b,
                translation=puw.quantity(shift.reshape(1, 1, 3), 'pm'),
                in_place=True,
            )
            assert not pairs(s, a, b, '1.8 angstrom', 'atom')
            contacts = pairs(s, a, b, '5 angstrom', 'group')
            assert len(contacts) == int(r['contacts'])
            name = '-'.join((key, r['band'], r['trial']))
            if control is None or args.full:
                control = _assessment(s, reference, maps, name, key)
                metrics = _metrics(control)
                reduced = _same_axes(s, reference, contacts, control)
                for field in metrics:
                    np.testing.assert_allclose(
                        reduced[field], metrics[field], atol=1e-9, rtol=0
                    )
            else:
                metrics = _same_axes(s, reference, contacts, control)
            yield dict(
                name=name,
                trial=r,
                source_sha256=source,
                contacts=int(r['contacts']),
                **metrics,
                **_area(args.voronota, s, key, name, source),
            )


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ('evidence', 'references', 'voronota', 'output'):
        parser.add_argument(field, type=Path)
    parser.add_argument('panel', choices=('relaxed', 'grid'))
    parser.add_argument('accession', choices=_SIZES)
    parser.add_argument(
        '--previous',
        type=Path,
        help='Reuse the pinned relaxed P52270 area observations',
    )
    parser.add_argument(
        '--full',
        action='store_true',
        help='Use the full reference calculation on every grid entry',
    )
    parser.add_argument(
        'block', help='Seed for relaxed, zero-based six-row block for grid'
    )
    args = parser.parse_args()
    if args.evidence.is_file():
        _check(
            args.evidence,
            '1549bd58c4cb1a9f11ae584104ae828386bba205a74aeba4597e2ce5cc14c519',
        )
        if args.accession == 'P52270' and args.panel == 'relaxed' and not args.previous:
            parser.error('Supply --previous with the shared TcTIM subset.')
    _check(args.voronota, _BINARY)
    results = []
    for item in (_grid if args.panel == 'grid' else _relaxed)(args):
        results.append(item)
        print(
            item['name'],
            item['contacts'],
            item['recovered'],
            round(item['area'], 2),
            flush=True,
        )
    assert results and len({r['name'] for r in results}) == len(results)
    _save(args.output / f'{args.panel}-{args.accession}-{args.block}.json', results)
