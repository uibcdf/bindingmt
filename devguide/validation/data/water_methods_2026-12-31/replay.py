"""Reopen all dry/water comparisons, without importing the search engine."""

import json
import runpy
import sys
from hashlib import sha256
from pathlib import Path

import molsysmt as msm
import numpy as np
import pyunitwizard as puw
from control import PROBES, SEEDS, read
from pyunitwizard.record import QuantityRecord

import bindingmt as bmt


def checked(path, digest):
    assert sha256(path.read_bytes()).hexdigest() == digest
    return path


def ad4(data, case):
    iep = case == '1IEP'
    if iep:
        folder = data / 'iep-transfer-20261229'
        previous = checked(
            folder / 'analysis/ligand.json',
            '40ffc89ceb754566a4fa6606a47d5b3a806997e090012e359680d743b1d05592',
        )
    else:
        folder = data / 'ad4-adapter-20261229'
        previous = checked(
            data / 'nct-20261228/eval-pm.json',
            'fb79e452e33a7d39af7ea6e9fc9205959450fa0fc25aacfd074fcac044e70caf',
        )
    saved = json.loads(previous.read_bytes())
    first = saved['dry']['123']
    if iep:
        axis = first['context']['problem_info']['physical_indices']
    else:
        assert first['reference']['declared_info']['heavy_serials'] == list(
            range(1, 13)
        )
        axis = list(range(12))
    target = first['reference']['coordinates']
    pairs = {}
    for seed in SEEDS if iep else [123]:
        suffix = f'-{seed}' if iep else ''
        pairs[seed] = {}
        for name in ['dry', 'hydrated']:
            arm = read(folder / f'results/{name}{suffix}.json.gz')
            evidence = saved[name][str(seed)]
            assert target == evidence['reference']['coordinates']
            assert (
                arm.provenance['backend_output']['autodock4']['raw_sha256']
                == evidence['context']['problem_info']['raw_sha256']
            )
            pairs[seed]['dry' if name == 'dry' else 'water'] = arm
    result = bmt.compare_water_recovery(
        pairs,
        puw.quantity(target['value'], target['unit']),
        water_method='hydrated',
        pose_atom_indices=axis,
        rmsd_cutoff='2 angstrom',
    )
    for row in result['seeds']:
        for name in ('dry', 'hydrated'):
            expected = saved[name][str(row['seed'])]
            observed = row['dry' if name == 'dry' else 'water']
            assert observed['n_poses'] == expected['n_poses']
            for pos, field in [('first', 'first_pose'), ('best', 'closest_pose')]:
                np.testing.assert_allclose(
                    observed[pos]['rmsd'], expected[field]['rmsd'], atol=1e-10, rtol=0
                )
                assert observed[pos]['rank'] == expected[field]['rank']
    return result


def vina(data, folder):
    base = data / 'candidate-controls-3611a93c-20261226/inputs'
    source = checked(
        base / 'ligand-fixed-state.h5msm',
        'aa5724e601c2232bbe533b2ad0507adb7e2e0f0b8441e77c5d40eaabde214a32',
    )
    ref = msm.h5msm.read(str(source))
    names = list(msm.get(ref, element='atom', atom_name=True))
    assert len(names) == 25
    reference = msm.get(ref, element='atom', coordinates=True)[0]
    probes = [read(folder / f'probe-{s}.json.gz') for s in PROBES]
    assert bmt.select_water_probe_site(probes) == json.loads(
        (folder / 'selection.json').read_bytes()
    )
    dry = {s: read(folder / f'dry-{s}.json.gz') for s in SEEDS}
    for arm in dry.values():
        assert arm.problem_info['partner']['value']['atom_names'][:25] == names
    for method, label in [('fixed', 'observed'), ('predicted', 'predicted')]:
        pairs = {
            s: dict(dry=dry[s], water=read(folder / f'{label}-{s}.json.gz'))
            for s in SEEDS
        }
        report = bmt.compare_water_recovery(
            pairs,
            reference,
            water_method=method,
            pose_atom_indices=range(25),
            rmsd_cutoff='2 angstrom',
            probe_options=dict(probe_results=probes) if method == 'predicted' else None,
        )
        yield f'7U2Z-{label}', report


def location(data, folder):
    source = checked(
        data / 'candidate-controls-3611a93c-20261226/inputs/observed.h5msm',
        '71e805ebbd6e512fca1f4767db3167e187b5d837db3e1e1b5b738a6a359cd9d1',
    )
    system = msm.h5msm.read(str(source))
    oxygens = msm.select(system, "group_type=='water' and atom_type=='O'")
    proposal = json.loads((folder / 'selection.json').read_bytes())['selected']
    probe = QuantityRecord.from_dict(proposal['coordinates']).to_quantity(
        field='bindingmt.water_probe.coordinates', unit='angstrom'
    )
    distances = msm.structure.get_distances(
        system,
        selection=oxygens,
        molecular_system_2=probe[None, :1, :],
        selection_2=[0],
        pbc=False,
        num_threads=1,
        use_gpu=False,
    )
    values = puw.get_value(distances, to_unit='angstrom')[0, :, 0]
    extracted = msm.get(system, element='atom', selection=oxygens, coordinates=True)
    check = msm.structure.get_distances(
        extracted,
        molecular_system_2=probe[None, :1, :],
        selection_2=[0],
        pbc=False,
        num_threads=1,
        use_gpu=False,
    )
    np.testing.assert_allclose(
        values, puw.get_value(check, to_unit='angstrom')[0, :, 0], rtol=0, atol=1e-10
    )
    chains, groups = msm.get(
        system, element='atom', selection=oxygens, chain_id=True, group_id=True
    )
    ligand = msm.h5msm.read(
        str(
            checked(
                source.with_name('ligand-fixed-state.h5msm'),
                'aa5724e601c2232bbe533b2ad0507adb7e2e0f0b8441e77c5d40eaabde214a32',
            )
        )
    )

    def to_ligand(points):
        q = msm.structure.get_distances(
            points,
            molecular_system_2=ligand,
            selection_2='all',
            pbc=False,
            num_threads=1,
            use_gpu=False,
        )
        return np.min(puw.get_value(q, to_unit='angstrom')[0], axis=1)

    ligand_distances = to_ligand(extracted)

    def row(i):
        return dict(
            index=int(oxygens[i]),
            chain=str(chains[i]),
            group=str(groups[i]),
            distance_angstrom=float(values[i]),
            nearest_ligand_angstrom=float(ligand_distances[i]),
        )

    shell = [
        row(i)
        for i, (chain, group) in enumerate(zip(chains, groups, strict=True))
        if chain == 'H' and str(group) in ('501', '556', '565')
    ]
    assert len(shell) == 3
    return dict(
        oxygen_count=len(oxygens),
        probe_to_ligand_angstrom=float(to_ligand(probe[None, :1, :])[0]),
        nearest=row(int(np.argmin(values))),
        shell=shell,
        within_1_5_angstrom=int(np.count_nonzero(values <= 1.5)),
    )


def screens(data):
    helpers = runpy.run_path(
        str(
            Path(__file__).resolve().parent.parent
            / 'docking_followup_2026-12-31/recording.py'
        )
    )
    compare, capture = helpers['compare'], helpers['capture']
    kw, expected = compare(data)
    records = {}
    for name, row in kw['water_runs'].items():
        params = {key: row[key] for key in ('result', 'classification')}
        records[name] = capture(bmt.screen_water_sites, params, row['screen'])
    records['comparison'] = capture(bmt.compare_water_docking, kw, expected)
    children = records['comparison']['children']
    assert children.count('bindingmt.screen_water_sites') == 4
    print('verified screens', len(records) - 1, 'children', len(children))
    return records


def main(data, folder, out):
    out.mkdir()

    def store(name, report):
        print(name, report.get('counts'))
        (out / f'{name}.json').write_text(
            json.dumps(report, allow_nan=False, indent=2) + '\n'
        )

    for case in ['1UW6', '1IEP']:
        store(case, ad4(data, case))
    for name, result in vina(data, folder):
        store(name, result)
    store('location', location(data, folder))
    store('screens', screens(data))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    sys.modules['vina'] = None
    main(*(Path(p) for p in sys.argv[1:]))
