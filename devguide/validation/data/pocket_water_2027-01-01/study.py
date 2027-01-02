"""Replay and run two receptor-defined water probe controls registered in #2."""

import argparse
import json
import sys
from collections import Counter
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

import molsysmt as msm
import numpy as np
import pyunitwizard as puw
from pyunitwizard.record import QuantityRecord

import bindingmt as bmt
from bindingmt._private.smonitor import ArgumentError
from bindingmt.water_probes import _box_position

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'water_methods_2026-12-31'))
import control  # noqa: E402
import redock  # noqa: E402

ANCHORS = {
    '7U2Z': (('TYR', '134', 'O'), ('ARG', '141', 'NE')),
    '1IEP': (('THR', '315', 'OG1'), ('ASP', '381', 'OD1')),
}
IEP_DRY = 'f13cf3b36f61d87c3b58983e0b8ecf1c3456a685eb86dfe9ccfb139c7bdc2586'
IEP_PDB = '577386b4b8bc58a570facba0c8a843386842caef5ed7b60106c685d0f68d4218'
OBSERVED = '71e805ebbd6e512fca1f4767db3167e187b5d837db3e1e1b5b738a6a359cd9d1'


def checked(path, expected):
    assert sha256(path.read_bytes()).hexdigest() == expected, path
    return path


def save(folder, name, value):
    with (folder / f'{name}.json').open('x') as stream:
        json.dump(value, stream, indent=2, allow_nan=False)
        stream.write('\n')


def receptor_inputs(data, folder):
    path = folder / '7U2Z.pdbqt'
    if not path.exists():
        source = control.FIXED['load_system'](data)
        dry = bmt.prepare_receptor(source, state_id='dry', **control.OPTIONS)
        path.write_text(dry.to_pdbqt())
    return {
        '7U2Z': checked(path, control.DRY),
        '1IEP': checked(
            data / 'iep-transfer-20261229/inputs/1iep_receptor.pdbqt', IEP_DRY
        ),
    }


def region(path, case):
    selection = (
        "chain_id=='A' and ("
        + ' or '.join(
            f"(group_name=='{name}' and group_id=='{group}' and atom_name=='{atom}')"
            for name, group, atom in ANCHORS[case]
        )
        + ')'
    )
    result = bmt.BoxRegion.from_selection(
        path,
        selection=selection,
        padding='3.5 angstrom',
        name=f'{case} receptor anchors',
    )
    assert len(result.derivation['atom_indices']) == 2
    return result


def probe_results(folder, label):
    return [control.read(folder / f'{label}-{seed}.json.gz') for seed in control.PROBES]


def probe_run(data, folder):
    paths = receptor_inputs(data, folder)
    water = control.water_template()
    probe = bmt.prepare_ligand(
        water, selection='all', state_id='water-probe', **control.OPTIONS
    )
    for case, path in paths.items():
        box = region(path, case)
        print(case, box.to_backend_box(unit='angstrom'))
        save(folder, f'{case}-region', box.to_dict())
        problem = bmt.DockingProblem(
            receptor=path,
            partner=probe,
            search_domain=box,
            metadata=dict(receptor_state_id='dry' if case == '7U2Z' else '1iep-A'),
        )
        for seed in control.PROBES:
            run = bmt.dock(
                problem,
                bmt.VinaProtocol(
                    seed=seed,
                    cpu=1,
                    exhaustiveness=2,
                    n_poses=5,
                    capture_backend_inputs=True,
                ),
            )
            print(case, seed, len(run))
            control.save(folder / f'{case}-probe-{seed}.json.gz', run.to_dict())


def select(folder, case, path):
    box = region(path, case)
    runs = probe_results(folder, f'{case}-probe')
    if any(not len(run) for run in runs):
        return box, runs, None
    decision = bmt.select_water_probe_site(runs, selection_region=box)
    return box, runs, decision


def ligand_run(data, folder):
    path = receptor_inputs(data, folder)['7U2Z']
    box, runs, decision = select(folder, '7U2Z', path)
    previous = data / 'water-methods-20261231/results'
    broad = probe_results(previous, 'probe')
    postfilter = bmt.select_water_probe_site(broad, selection_region=box)
    save(folder, '7U2Z-broad-filtered', postfilter)
    print('old population filtered', postfilter['status'])
    if not decision or not decision['selected']:
        print('restricted search did not select a site')
        return
    source = control.FIXED['load_system'](data)
    merged, expected = redock.modeled(source, decision['selected'])
    receptor = bmt.prepare_receptor(
        merged, state_id='pocket-predicted', fixed_waters=[5607], **control.OPTIONS
    )
    (site,) = receptor.metadata['fixed_waters']['sites']
    np.testing.assert_allclose(
        puw.get_value(
            receptor.coordinates[site['prepared_atom_indices']], to_unit='angstrom'
        ),
        puw.get_value(expected, to_unit='angstrom'),
        atol=1e-10,
        rtol=0,
    )
    partner = control.ligand(data)
    assert bmt.audit_preparation_charges(receptor)['assessment'] == 'consistent'
    for seed in control.SEEDS:
        control.search(receptor, partner, 'restricted-ligand', seed, folder)


def position(data, case, decision):
    if case == '7U2Z':
        path = checked(
            data / 'candidate-controls-3611a93c-20261226/inputs/observed.h5msm',
            OBSERVED,
        )
        observed = msm.h5msm.read(str(path))
        ligand_axis = msm.select(observed, "group_name=='L7C' and atom_type!='H'")
        ligand_count = 25
    else:
        path = checked(data / 'iep-transfer-20261229/inputs/1iep.pdb', IEP_PDB)
        observed = msm.convert(str(path), to_form='molsysmt.MolSys')
        ligand_axis = msm.select(
            observed,
            "chain_id=='A' and group_id=='201' and group_name=='STI' and atom_type!='H'",
        )
        ligand_count = 37
    assert len(ligand_axis) == ligand_count
    water_axis = msm.select(observed, "group_type=='water' and atom_type=='O'")
    if not decision or not decision['selected']:
        return dict(status='no_prediction', reference_oxygens=len(water_axis))
    xyz = QuantityRecord.from_dict(decision['selected']['coordinates']).to_quantity(
        field='bindingmt.water_probe.coordinates', unit='angstrom'
    )
    if not len(water_axis):
        nearest, within = None, None
    else:
        values = distances(xyz, observed, water_axis)
        closest = int(np.argmin(values))
        atom = int(water_axis[closest])
        chain, group = msm.get(
            observed, element='atom', selection=[atom], chain_id=True, group_id=True
        )
        nearest = dict(
            atom_index=atom,
            chain=str(chain[0]),
            group=str(group[0]),
            distance_angstrom=float(values[closest]),
        )
        within = int(np.count_nonzero(values <= 1.5))
    water_xyz = msm.get(
        observed, element='atom', selection=water_axis, coordinates=True
    )[0]
    region_positions = [
        _box_position(point, decision['selection_box']) for point in water_xyz
    ]
    region_summary = dict(Counter(region_positions))
    positive_control = None
    if case == '7U2Z':
        (h556,) = msm.select(
            observed, "chain_id=='H' and group_id=='556' and atom_type=='O'"
        )
        local = list(water_axis).index(h556)
        positive_control = dict(
            atom_index=int(h556),
            group='H/556',
            region_position=region_positions[local],
            predicted_distance_angstrom=float(values[local]),
        )
    return dict(
        status='measured',
        reference_oxygens=len(water_axis),
        nearest=nearest,
        within_1_5_angstrom=within,
        observed_oxygen_region_counts=region_summary,
        positive_control=positive_control,
        ligand_distance_angstrom=float(np.min(distances(xyz, observed, ligand_axis))),
    )


def distances(xyz, observed, axis):
    q = msm.structure.get_distances(
        observed,
        selection=axis,
        molecular_system_2=xyz[None, :1, :],
        selection_2=[0],
        pbc=False,
        num_threads=1,
        use_gpu=False,
    )
    return puw.get_value(q, to_unit='angstrom')[0, :, 0]


def record_selection(out, runs, box, expected):
    import recorda

    with TemporaryDirectory(dir=out) as scratch:
        path = Path(scratch) / 'journal.jsonl'
        with recorda.session('water-region', path=path):
            with recorda.call('before'):
                pass
            selected, operation = bmt.select_water_probe_site(
                runs, selection_region=box, return_recorda=True
            )
        assert selected == expected
        assert recorda.inspect_operation(path, operation.operation_id) == operation
        root, *children = operation.operations
        (grouping,) = [
            op for op in children if op['name'] == 'bindingmt.summarize_water_probes'
        ]
        assert grouping['parent_id'] == root['id']
        assert grouping['outputs']['decision']['return_counts'] == [
            len(run) for run in runs
        ]
        assert 'before' not in {op['name'] for op in children}
        save(
            out,
            'recording',
            dict(
                selector=root['outputs']['decision'],
                grouping=grouping['outputs']['decision'],
                implementation=root['implementation'],
                children=len(children),
            ),
        )


def replay(data, folder, out):
    out.mkdir()
    sys.modules['vina'] = None
    paths = receptor_inputs(data, folder)
    previous = data / 'water-methods-20261231/results'
    legacy = probe_results(previous, 'probe')
    assert bmt.select_water_probe_site(legacy) == json.loads(
        (previous / 'selection.json').read_text()
    )
    for case, path in paths.items():
        box, runs, decision = select(folder, case, path)
        save(out, f'{case}-selection', decision)
        save(out, f'{case}-geometry', position(data, case, decision))
        print(
            case,
            [len(run) for run in runs],
            decision['status'] if decision else 'empty_probe',
        )
        if case != '7U2Z':
            continue
        postfilter = bmt.select_water_probe_site(legacy, selection_region=box)
        assert postfilter == json.loads(
            (folder / '7U2Z-broad-filtered.json').read_text()
        )
        save(out, '7U2Z-broad-filtered', postfilter)
        save(out, '7U2Z-broad-filtered-geometry', position(data, case, postfilter))
        reference_path = checked(
            data
            / 'candidate-controls-3611a93c-20261226/inputs/ligand-fixed-state.h5msm',
            'aa5724e601c2232bbe533b2ad0507adb7e2e0f0b8441e77c5d40eaabde214a32',
        )
        crystal = msm.h5msm.read(str(reference_path))
        names = list(msm.get(crystal, element='atom', atom_name=True))
        reference = msm.get(crystal, element='atom', coordinates=True)[0]
        pairs = {}
        for seed in control.SEEDS:
            dry = control.read(previous / f'dry-{seed}.json.gz')
            assert dry.problem_info['partner']['value']['atom_names'][:25] == names
            predicted = folder / f'restricted-ligand-{seed}.json.gz'
            pairs[seed] = dict(
                dry=dry, water=control.read(predicted) if predicted.exists() else None
            )
        if decision is None:
            continue
        options = dict(
            reference=reference,
            water_method='predicted',
            pose_atom_indices=range(25),
            rmsd_cutoff='2 angstrom',
        )
        record_selection(out, runs, box, decision)
        try:
            bmt.compare_water_recovery(
                {123: pairs[123]}, probe_options=dict(probe_results=runs), **options
            )
        except ArgumentError as exc:
            assert 'explicit probe region' in str(exc)
        else:
            raise AssertionError('Unregistered probe box was accepted.')
        result = bmt.compare_water_recovery(
            pairs,
            probe_options=dict(probe_results=runs, selection_region=box),
            **options,
        )
        save(out, '7U2Z-recovery', result)
        print(result['counts'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('probe', 'ligand', 'replay'))
    parser.add_argument('data', type=Path)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    if args.mode == 'replay':
        replay(args.data, args.folder, args.output)
    elif args.mode == 'probe':
        probe_run(args.data, args.folder)
    else:
        ligand_run(args.data, args.folder)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    main()
