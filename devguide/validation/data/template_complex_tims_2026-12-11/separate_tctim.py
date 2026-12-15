"""Measure a reduced-area separation control on fixed archived TcTIM molecules."""

import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import molsysmt as msm
import numpy as np
import pyunitwizard as puw
from match_tims_areas import _area, _assessment, _metrics, _prior, _reference
from replay_rigid_trials import center, pairs
from review_contact_areas import _BINARY, _context
from review_reference import _maps
from review_tctim import _check, _inputs, _save
from summarize_area_matches import difference, label, next_offset, summarize

_KEY = 'P52270'
_PARENTS = ('1MO0', '1TPD', 'small')


def _source(args, pose=None):
    key, raw, record, _, receipt = next(
        _inputs(args.previous / 'P52270.zip', args.seed, [pose or args.pose])
    )
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / 'model.h5msm'
        path.write_bytes(raw)
        s = msm.h5msm.read(str(path))
    return key, s, record['source_sha256'], receipt


def _axis(source):
    a, b = [
        msm.select(source, selection=f'chain_index=={i} and atom_type!="H"')
        for i in range(2)
    ]
    vector = center(source, b) - center(source, a)
    return a, b, vector / np.linalg.norm(vector)


def _shift(source, direction, distance):
    return msm.structure.translate(
        source,
        selection='chain_index==1',
        translation=puw.quantity((direction * distance).reshape(1, 1, 3), 'pm'),
    )


def _observations(args, source, name, sha, offsets):
    a, b, direction = _axis(source)
    series = []
    for pm in offsets:
        if pm == 0:
            result = _prior(args.previous, name, sha)
            system = source
        else:
            system = _shift(source, direction, pm)
            result = _area(args.voronota, system, _KEY, f'{name}-{pm}pm', sha)
        contacts = pairs(system, a, b, '5 angstrom', 'group')
        short = pairs(system, a, b, '1.8 angstrom', 'atom')
        series.append(
            dict(**result, offset_pm=pm, contacts=len(contacts), short=len(short))
        )
        print(name, pm, len(contacts), result['area'], flush=True)
    return dict(name=name, source_sha256=sha, direction=direction.tolist(), rows=series)


def _select(args, source, name, sha, receipt, extra=()):
    blocks = [
        json.loads((args.output / f'{name}-block{i}.json').read_bytes())
        for i in range(3)
    ]
    a, b, direction = _axis(source)
    assert all(
        (r['name'], r['source_sha256'], r['direction'])
        == (name, sha, direction.tolist())
        for r in blocks
    )
    rows = [row for block in blocks for row in block['rows']]
    assert [r['offset_pm'] for r in rows] == list(range(0, 301, 10))
    original = json.loads(
        (args.output / f'relaxed-{_KEY}-{args.seed}.json').read_bytes()
    )
    near = next(r for r in original if r['name'] == name)
    target = next(r for r in original if r['name'] == f'{_KEY}-fine-{args.seed}')
    assert label(near) == 'near' and label(target) == 'discordant'
    assert target['chemistry'] == near['chemistry'] == receipt['chemistry_sha256']
    assert target['system'] == near['system'] == receipt['system_sha256']
    assert near['area'] == rows[0]['area']
    rows.extend(extra)
    best = min(
        rows, key=lambda r: (difference(r['area'], target['area']), r['offset_pm'])
    )
    gap = difference(best['area'], target['area'])
    offset = best['offset_pm']
    sample = _shift(source, direction, offset)
    for i in (0, 1):
        sel = f'chain_index=={i}'
        coords = [
            np.asarray(
                puw.get_value(msm.get(s, selection=sel, coordinates=True), to_unit='nm')
            )
            for s in [source, sample]
        ]
        expected = coords[0] + i * direction * (offset / 1000)
        np.testing.assert_allclose(coords[1], expected, atol=1e-12, rtol=0)
    assert len(pairs(sample, a, b, '1.8 angstrom', 'atom')) == best['short']
    assert len(pairs(sample, a, b, '5 angstrom', 'group')) == best['contacts']
    model = msm.extract(sample, selection='atom_type!="H"')
    ref = _reference(args.references, _KEY)
    trial = f'{name}-{offset}pm'
    context, _ = _context(sample, trial, source_sha256=sha)
    assert context['balls_sha256'] == best['balls_sha256']
    assessment = _assessment(model, ref, _maps(model, ref, True), trial, _KEY)
    metrics = _metrics(assessment)
    record = dict(
        name=name,
        source_sha256=sha,
        target=target,
        selected=best,
        direction=direction.tolist(),
        gap=gap,
        **metrics,
        classification=label(metrics),
        matched=gap <= 0.05 and label(metrics) == 'near' and best['short'] == 0,
    )
    print(name, offset, gap, metrics, record['matched'], flush=True)
    return record


def _extend(args, source, name, sha, receipt):
    original = json.loads((args.output / f'{name}-selection.json').read_bytes())
    boundary = original['selected']
    target = original['target']['area']
    assert original['gap'] > 0.05 and boundary['area'] > target
    extra = []
    while (pm := next_offset(boundary, extra, target)) is not None:
        extra.extend(_observations(args, source, name, sha, [pm])['rows'])
    chosen = _select(args, source, name, sha, receipt, extra)
    return dict(additional=extra, selection=chosen)


def _diagnose(args, source, name, sha, receipt):
    # Separate pass. The selection uses only the two total contact areas.
    from contact_areas import measure
    from replay_interface_energies import _reference as energy_check
    from review_contact_areas import _ROLES, _distance_pairs, _evidence
    from review_tctim import _CONTROL, _RADII, _REFERENCE, _match, _shape

    import bindingmt as bmt

    _check(args.control, _CONTROL)
    _check(args.root / 'database/scoring/score_functions/sc/sc_radii.lib', _RADII)
    _check(args.previous / '1TCD.json', _REFERENCE)
    ref = json.loads((args.previous / '1TCD.json').read_bytes())
    extension = json.loads((args.output / f'{name}-extended.json').read_bytes())
    chosen = extension['selection']
    assert chosen == _select(args, source, name, sha, receipt, extension['additional'])
    best = chosen['selected']
    sample = _shift(source, np.array(chosen['direction']), best['offset_pm'])
    trial = f'{name}-{best["offset_pm"]}pm'
    context, balls = _context(sample, trial, source_sha256=sha)
    area = measure(context, _ROLES, _evidence(args.voronota, context, balls))
    assert (
        area['total'] == best['area']
        and area['provider']['table_sha256'] == best['table_sha256']
    )
    observation = dict(contacts=_distance_pairs(sample), area=area)
    matches = {order: _match(ref, observation, order) for order in ('AB', 'BA')}
    assert [len(r['recovered']) for r in matches.values()] == chosen['recovered']
    model = msm.third_party.openmm.build_parameterized_system(
        sample,
        {},
        forcefield='AMBER14',
        non_bonded_method='CutoffNonPeriodic',
        cutoff_distance='1 nm',
        constraints=None,
        rigid_water=False,
        remove_cm_motion=False,
    )
    energy = bmt.measure_interface_energies(
        sample,
        model=model,
        participants={'A': 'chain_index==0', 'B': 'chain_index==1'},
        source_id=trial,
        max_group_pairs=70000,
        group_pairs=observation['contacts'],
    )
    assert (
        energy['status'] == 'evaluated'
        and energy['model_identity']['status'] == 'verified'
    )
    assert all(
        energy['model_identity']['observed'][k] == receipt[k]
        for k in ('chemistry_sha256', 'system_sha256')
    )
    independent = float(energy_check(sample, model))
    assert abs(independent - energy['totals']['total_kj_mol']) < 1e-5
    shape = _shape(args, sample, context)
    print(
        trial,
        independent,
        shape['original']['sc'],
        shape['quarter_z']['sc'],
        flush=True,
    )
    return dict(
        **observation,
        selection=chosen,
        matches=matches,
        energy=energy,
        shape=shape,
        openmm_reference_kj_mol=independent,
    )


def _overlaps(args, source, name, sha):
    """Explain the large Lennard-Jones terms after selection, without reselection."""
    record = json.loads((args.output / f'{name}-diagnostic.json').read_bytes())
    chosen = record['selection']
    assert chosen['source_sha256'] == sha
    offset = chosen['selected']['offset_pm']
    opened = _shift(source, np.array(chosen['direction']), offset)
    _, fine, fine_sha, _ = _source(args, 'fine')
    assert fine_sha == chosen['target']['source_sha256']
    results = {}
    for case, system, digest in (
        ('parent', source, sha),
        ('opening', opened, sha),
        ('fine', fine, fine_sha),
    ):
        context, _ = _context(system, case, source_sha256=digest)
        if case == 'opening':
            assert context['balls_sha256'] == chosen['selected']['balls_sha256']
        reports = {}
        for kind in ('heavy', 'all'):
            report = msm.structure.get_steric_overlaps(
                system,
                'chain_index==0',
                'chain_index==1',
                include_hydrogens=kind == 'all',
                overlap_threshold='0.04 nm',
                max_witnesses=5,
            )
            assert report['status'] == 'evaluated' and report['n_pairs_unassessed'] == 0
            reports[kind] = report
            print(
                case, kind, report['n_overlaps'], report['max_overlap_nm'], flush=True
            )
        results[case] = dict(
            source_sha256=digest, balls_sha256=context['balls_sha256'], **reports
        )
    return results


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ('previous', 'references', 'voronota', 'output'):
        parser.add_argument(field, type=Path)
    parser.add_argument('pose', choices=_PARENTS)
    parser.add_argument('seed', choices=('732', '1732'))
    parser.add_argument(
        '--extend',
        action='store_true',
        help='Separate 1MO0 boundary check. Supply both calculators to score the archived extension.',
    )
    parser.add_argument(
        '--root', type=Path, help='Rosetta source for the separate measurement pass.'
    )
    parser.add_argument(
        '--control', type=Path, help='Atom-only executable for that pass.'
    )
    parser.add_argument(
        '--overlaps',
        action='store_true',
        help='Check the fixed 1MO0 extension after scoring.',
    )
    parser.add_argument(
        '--block',
        type=int,
        choices=range(3),
        help='Measure a block. Omit to compare the three blocks.',
    )
    args = parser.parse_args()
    if args.extend and (args.pose != '1MO0' or args.block is not None):
        parser.error('Only the separate 1MO0 control supports --extend.')
    _check(args.voronota, _BINARY)
    assert all(not r['matched'] for r in summarize(args.output).values())
    key, source, sha, receipt = _source(args)
    if args.overlaps:
        if not args.extend or args.control or args.root:
            parser.error('Use --overlaps with --extend after the measurement pass.')
        _save(args.output / f'{key}-overlaps.json', _overlaps(args, source, key, sha))
    elif args.control or args.root:
        if not (args.root and args.control and args.extend):
            parser.error('Supply --root and --control with --extend.')
        _save(
            args.output / f'{key}-diagnostic.json',
            _diagnose(args, source, key, sha, receipt),
        )
    elif args.extend:
        _save(
            args.output / f'{key}-extended.json',
            _extend(args, source, key, sha, receipt),
        )
    elif args.block is None:
        _save(
            args.output / f'{key}-selection.json',
            _select(args, source, key, sha, receipt),
        )
    else:
        _save(
            args.output / f'{key}-block{args.block}.json',
            _observations(
                args,
                source,
                key,
                sha,
                range(0, 301, 10)[11 * args.block : 11 * (args.block + 1)],
            ),
        )
