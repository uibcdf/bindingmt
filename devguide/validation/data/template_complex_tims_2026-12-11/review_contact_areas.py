"""Run the isolated classic Voronota 1TCD control pending TopoMT #195."""

import argparse
import io
import json
import os
import subprocess
import tempfile
from hashlib import sha256
from math import fsum, isclose
from pathlib import Path

import molsysmt as msm
import numpy as np
import pyunitwizard as puw
from contact_areas import compare, digest, measure

_SOURCE = '40af13f83cd32034e99d52219513ae8def863a03fc7e82621c3d9edba79be9dd'
_BINARY = '4a10cc0e18497f9a53ddc2230a75f3d8c826eceb6624dc3e510a36af1b07976b'
_PISA = 'd30caa5ecc20ad75c4f5af2d830c2407c685b06f9e0e72b45004bd27eef9d6c5'
_ROLES = ['A', 'B']


def _run(executable, balls, mirrored=False):
    options = ['calculate-contacts', '--probe', '1.4']
    if mirrored:
        options.append('--add-mirrored')
    process = subprocess.run(
        [executable, *options],
        input=balls,
        capture_output=True,
        timeout=45,
        env=dict(os.environ, OMP_NUM_THREADS='1'),
        check=True,
    )
    assert not process.stderr
    return [
        (int(i), int(j), float(area))
        for i, j, area in (line.split() for line in process.stdout.splitlines())
    ]


def _context(system, name, *, source_sha256=_SOURCE, expected_size=(3850, 502)):
    # Preserve the prepared MolSys numbering. All heavy atoms occlude before filtering.
    assert list(msm.get(system, structure_chemical_state_index=True)) == [0]
    selection = msm.select(system, selection='atom_type!="H"')
    data = msm.get(
        system,
        element='atom',
        selection=selection,
        structure_indices=[0],
        chemical_state='structure',
        atom_index=True,
        group_index=True,
        chain_id=True,
        chain_index=True,
        group_id=True,
        group_name=True,
        coordinates=True,
        output_type='dictionary',
    )
    assert data['atom_index'] == list(selection) and len(selection) == expected_size[0]
    xyz = puw.get_value(data['coordinates'], to_unit='angstrom')[0]
    radii = puw.get_value(
        msm.physchem.get_atomic_radius(system, selection=selection, definition='vdw'),
        to_unit='angstrom',
    )
    assert np.isfinite(xyz).all() and np.all(np.isfinite(radii) & (radii > 0))
    groups = {}
    for g, chain, index, label, residue in zip(
        *(
            data[k]
            for k in (
                'group_index',
                'chain_id',
                'chain_index',
                'group_id',
                'group_name',
            )
        ),
        strict=True,
    ):
        groups[g] = dict(
            group_index=g,
            chain_id=chain,
            chain_index=index,
            group_id=label,
            group_name=residue,
        )
    assert len(groups) == expected_size[1]
    stream = io.BytesIO()
    np.savetxt(stream, np.column_stack([xyz, radii]), fmt='%.10f')
    context = dict(
        source_sha256=source_sha256,
        case=name,
        structure_index=0,
        chemical_state_index=0,
        atom_indices=data['atom_index'],
        group_indices=data['group_index'],
        occurrences=data['chain_id'],
        groups=list(groups.values()),
        radii_angstrom=radii.tolist(),
        balls_sha256=sha256(stream.getvalue()).hexdigest(),
    )
    return context, stream.getvalue()


def _evidence(executable, context, balls):
    atoms = context['atom_indices']
    raw = _run(executable, balls)
    assert raw and all(0 <= i < len(atoms) and 0 <= j < len(atoms) for i, j, _ in raw)
    rows = [[atoms[i], atoms[j], v] for i, j, v in raw]
    return dict(
        status='evaluated',
        complete=True,
        direction='once',
        context_sha256=digest(context),
        rows=rows,
        table_sha256=digest(rows),
        convention=dict(
            engine='voronota calculate-contacts',
            version='1.29.4415+ds-1build1',
            executable_sha256=_BINARY,
            probe_angstrom=1.4,
            radius='MolSysMT vdw',
            geometry='nonperiodic',
            occlusion='all heavy atoms of prepared dimer',
            solvent='no explicit solvent',
            area_unit='angstrom**2',
        ),
    )


def _distance_pairs(system):
    a, b = [
        msm.select(system, selection=f'chain_index=={i} and atom_type!="H"')
        for i in range(2)
    ]
    (pairs,) = msm.structure.get_contacts(
        system,
        selection=a,
        selection_2=b,
        threshold='5 angstrom',
        output_indices='group',
        output_type='sorted pairs',
        pbc=False,
        cell_list=True,
        use_gpu=False,
        parallel=False,
        num_threads=1,
    )
    return pairs


def _controls(executable):
    # Two test spheres plus two spectators. Classic Voronota needs at least four balls.
    results = {}
    for y in (30, 2.7):
        balls = f'0 0 0 1.7\n3 0 0 1.7\n1.5 {y} 0 1.7\n0 0 30 1.7\n'.encode()
        context = dict(
            atom_indices=[90, 15, 32, 12],
            occurrences=['A', 'B', 'C', 'D'],
            group_indices=[11, 17, 39, 25],
            radii_angstrom=[1.7] * 4,
        )
        evidence = _evidence(executable, context, balls)
        evidence['convention'].update(
            radius='fixed 1.7 angstrom', occlusion='four spheres'
        )
        single = measure(context, _ROLES, evidence)
        rows = [
            [context['atom_indices'][i], context['atom_indices'][j], value]
            for i, j, value in _run(executable, balls, True)
        ]
        mirrored = dict(
            evidence, direction='mirrored', rows=rows, table_sha256=digest(rows)
        )
        double = measure(context, _ROLES, mirrored)
        assert single['pairs'] == double['pairs'] and single['n_atom_contacts'] == 1
        assert single['pairs'][0]['witnesses'][0][:2] == [90, 15]
        results[str(y)] = single['total']
        assert measure(context, _ROLES, dict(evidence, complete=False))['total'] is None
        assert (
            measure(context, _ROLES, dict(evidence, direction='directed'))['total']
            is None
        )
        for invalid in [
            dict(mirrored, direction='once'),
            dict(evidence, direction='mirrored'),
            dict(evidence, rows=rows),
        ]:
            try:
                measure(context, _ROLES, invalid)
            except ValueError:
                continue
            raise AssertionError('Bad contact table accepted')
    assert 0 < results['2.7'] < results['30']
    return results


def _pisa(path):
    # A separate reported surface observation. Never supply it to the area comparator.
    assert sha256(path.read_bytes()).hexdigest() == _PISA
    observation = json.loads(path.read_bytes())
    assert (
        observation['interface_id'] == '1' and observation['interface_area'] == 1482.22
    )
    summaries = []
    for m in observation['molecules']:
        records = list(
            zip(
                m['residue_seq_ids'],
                m['residue_label_seq_ids'],
                m['residue_ins_codes'],
                m['residue_label_comp_ids'],
                m['buried_surface_areas'],
                strict=True,
            )
        )
        assert all(
            int(author) - int(label) == 2 and ins is None
            for author, label, ins, _, _ in records
        )
        summaries.append(
            dict(
                chain=m['chain_id'],
                n_rows=len(records),
                n_positive=sum(v > 0 for *_, v in records),
                first_author=records[0][0],
                first_label=records[0][1],
            )
        )
    assert [(s['chain'], s['n_rows'], s['n_positive']) for s in summaries] == [
        ('A', 248, 40),
        ('B', 249, 37),
    ]
    return dict(
        source_sha256=_PISA,
        reported_interface_area_angstrom2=observation['interface_area'],
        sides=summaries,
    )


def _compare(rows):
    original = rows['original']
    # The supplied controls use the exact same atom and group axes.
    assert all(
        row['context']['groups'] == original['context']['groups']
        for row in rows.values()
    )
    maps = [
        dict(
            left=r,
            right=r,
            groups=[[g['group_index'], g['group_index']] for g in original['sides'][r]],
        )
        for r in _ROLES
    ]
    results = {name: compare(original, row, maps) for name, row in rows.items()}
    assert results['exchange']['overlap'] == results['original']['overlap'] == 1.0
    # Separate hypothesis on this verified homodimer, using both ordered sequences.
    groups = original['context']['groups']
    assert [g['group_name'] for g in groups[:251]] == [
        g['group_name'] for g in groups[251:]
    ]
    swapped = [
        dict(left='A', right='B', groups=[[i, i + 251] for i in range(251)]),
        dict(left='B', right='A', groups=[[i + 251, i] for i in range(251)]),
    ]
    results['alternate_assignment'] = compare(original, original, swapped)
    assert 0 < results['alternate_assignment']['overlap'] < 1
    for name in ('joint', 'shift'):
        assert [p['groups'] for p in original['pairs']] == [
            p['groups'] for p in rows[name]['pairs']
        ]
    assert results['joint']['l1'] < 0.01 and 3.29 < results['shift']['l1'] < 3.30
    assert results['separated']['overlap'] == 0.0
    empty = compare(rows['separated'], rows['separated'], maps)
    assert empty['n_zero_on_both'] == 251**2 and empty['overlap'] is None
    omitted = original['pairs'][0]['groups'][0]
    partial = [
        dict(maps[0], groups=[p for p in maps[0]['groups'] if p[0] != omitted]),
        maps[1],
    ]
    subset = compare(original, rows['shift'], partial)
    assert (
        subset['status'] == 'partial'
        and subset['n_mapped'] == 250 * 251
        and subset['overlap'] is None
    )
    assert subset['unmapped_contacts']['left'] and subset['mapped_overlap'] is not None
    assert subset['left']['mapped_area'] < original['total']
    assert (
        compare(original, dict(original, status='unavailable'), maps)['status']
        == 'unavailable'
    )
    other = dict(original['provider']['convention'], probe_angstrom=1.6)
    altered = dict(original, provider=dict(original['provider'], convention=other))
    assert compare(original, altered, maps)['status'] == 'incompatible'
    return dict(**results, empty=empty, partial=subset)


def review(path, executable):
    assert sha256(path.read_bytes()).hexdigest() == _SOURCE
    assert sha256(executable.read_bytes()).hexdigest() == _BINARY
    control = _controls(executable)
    source = msm.h5msm.read(str(path))
    rotated = msm.structure.rotate(
        source, rotation=np.array([[0.0, -1.0, 0.0], [1.0, 0.0, 0.0], [0.0, 0.0, 1.0]])
    )
    systems = {'original': source, 'joint': rotated}
    for name, offset in [('shift', 0.01), ('separated', 100.0)]:
        systems[name] = msm.structure.translate(
            source,
            selection='chain_index==1',
            translation=puw.quantity([[[offset, 0.0, 0.0]]], 'angstrom'),
        )
    distance_pairs = _distance_pairs(source)
    assert (
        len(distance_pairs) == 116
        and _distance_pairs(systems['shift']) == distance_pairs
    )
    rows = {}
    for name, system in systems.items():
        context, balls = _context(system, name)
        evidence = _evidence(executable, context, balls)
        row = measure(context, _ROLES, evidence)
        rows[name] = row
        if name == 'original':
            rows['exchange'] = measure(context, ['B', 'A'], evidence)
            assert row['n_contact_pairs'] == 127 and row['n_atom_contacts'] == 696
        assert all(
            isclose(
                fsum(g['area'] for g in side), row['total'], abs_tol=1e-10, rel_tol=0
            )
            for side in row['sides'].values()
        )
        print(
            name,
            row['n_atom_contacts'],
            row['n_contact_pairs'],
            row['total'],
            flush=True,
        )
    assert rows['separated']['total'] == 0
    return dict(
        measurements=rows,
        comparisons=_compare(rows),
        sphere_control=control,
        heavy_pairs_at_5_angstrom=distance_pairs,
    )


def main():
    if not __debug__:
        raise RuntimeError('Use Python with assertions enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('executable', type=Path)
    parser.add_argument('--pisa', type=Path)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    with puw.context(default_form='pint', standard_units=['nm', 'ps']):
        record = review(args.source, args.executable)
    if args.pisa:
        record['reported_pisa'] = _pisa(args.pisa)
    with tempfile.TemporaryDirectory() as scratch:
        path = args.output or Path(scratch) / 'evidence.json'
        with path.open('x') as handle:
            json.dump(record, handle, allow_nan=False, sort_keys=True)
        stored = json.loads(path.read_bytes())
        assert (
            stored == record
            and _compare(stored['measurements']) == stored['comparisons']
        )
        for key, comparison in stored['comparisons'].items():
            print(
                key,
                comparison['n_mapped'],
                comparison['l1'],
                comparison['sum_min'],
                comparison['sum_max'],
                comparison['overlap'],
            )
        print('evidence', digest(stored))


if __name__ == '__main__':
    main()
