"""Independent receiver of PharmacophoreMT frame 29. Keep each optimization separate."""

import argparse
import json
from hashlib import sha256
from pathlib import Path

import molsysmt as msm
import numpy as np
import pyunitwizard as puw
from devtools.galectin_water_paths import _INPUTS, _map_graph, _nm
from rdkit import Chem, rdBase
from rdkit.Chem import AllChem
from scipy import __version__ as scipy_version
from scipy.optimize import minimize

import bindingmt as bmt

FRAME = 'galectin-3/thiolactose/29'
TRACE = 'fbedab66f9c47ed4d8aa80e88028c60911ea3eb7b38c9e574e2c8df02ba81195'
FILES = {
    'extension_20261229.json': 'c12c73629abd9a07e5c79d01dfbb9b48192602a89d3e1448eb65cf670af72575',
    'geometry_20261229.npz': 'c979c059b3737922569a270ccf88f0a49940b5d926bb5fba9b3a6b5c935bead3',
    'seeds_20261229.sdf': 'c18d571e40dc097e8cfe2ed50955d8d9ee37174e389e00c9d234376dbf177b54',
}
WATERS = [[8926, 8927, 8928], [8929, 8930, 8931], [19261, 19262, 19263]]
SEEDS = {'parent': None, 'methyl': 0, 'amide': 215, 'isobutyl': 129}
TREATMENTS = ('fixed', 'free', 'restrained')


def check(path, digest):
    assert sha256(path.read_bytes()).hexdigest() == digest, path
    return path


def load(root, ph):
    files = [
        check(ph / ('galectin_ligand_' + key), value) for key, value in FILES.items()
    ]
    info = json.loads(files[0].read_bytes())
    snapshots = np.load(files[1])
    folder = root / 'phmt-galectin-inputs-20261228.RYN6154E/input'
    for name in ('solvated_system.prmtop', 'thiolactose.sdf'):
        check(folder / name, _INPUTS[name])
    trace = np.load(
        check(root / 'phmt-galectin-interval-20261228.BmIZ8Tl4/sample/trace.npz', TRACE)
    )
    assert abs(trace['time_ps'][29] - 2.45) < 1e-10
    xyz = trace['nm'][29:30].copy()
    box = trace['box_nm'][29:30]
    source = msm.convert(
        str(folder / 'solvated_system.prmtop'), to_form='molsysmt.MolSys'
    )
    source.structures = msm.native.Structures(
        coordinates=puw.quantity(xyz, 'nm'), box=puw.quantity(box, 'nm')
    )
    _, system, axis, keys, _ = _map_graph(folder, source, xyz, box, periodic=True)
    waters = msm.physchem.get_water_sites(
        system, structure_indices=0, chemical_state='structure'
    )
    sites = axis[waters['water_atom_indices']].tolist()
    assert all(row in sites for row in WATERS)
    oxygens = [row[0] for row in WATERS]
    centers = msm.native.Structures(
        coordinates=puw.quantity(xyz[:, oxygens], 'nm'), box=puw.quantity(box, 'nm')
    )
    wrapped = msm.pbc.wrap_to_mic(
        centers, mic_origin=puw.quantity(xyz[0, 2249], 'nm'), compact=False
    )
    offsets = _nm(msm.get(wrapped, coordinates=True))[0] - xyz[0, oxygens]
    for site, shift in zip(WATERS, offsets, strict=True):
        xyz[0, site] += shift
    reference = xyz[0]
    core = info['source_indices']
    assert core == [*range(2230, 2273), 2274]
    for key, ids in [('core', core), ('water', 19261), ('arg', [496, 507, 497, 509])]:
        np.testing.assert_allclose(reference[ids], snapshots[key], rtol=0, atol=6e-9)
    assert keys[497][0] == 'NH2'
    ligands = {
        'parent': (
            msm.extract(system, selection=list(range(2230, 2275))),
            reference[2230:2275],
            [i - 2230 for i in core],
        )
    }
    for mol in Chem.SDMolSupplier(str(files[2]), removeHs=False):
        name = mol.GetProp('_Name')
        ligand = msm.convert(mol, to_form='molsysmt.MolSys')
        elements = msm.get(ligand, element='atom', atom_type=True)
        assert list(elements) == info['arms'][name]['elements']
        assert list(elements[:44]) == [keys[i][2] for i in core]
        start = np.vstack([snapshots['core'], snapshots[name + '_arm'][SEEDS[name]]])
        assert start.shape == (len(elements), 3)
        ligands[name] = (ligand, start, list(range(44)))
    assert list(ligands) == list(SEEDS)
    return system, axis, reference, ligands, core


def environment(system, axis, reference, kept):
    ids = set(range(2230)).union(*kept)
    selection = [i for i, row in enumerate(axis) if row in ids]
    assert len(selection) == len(ids)
    env = msm.extract(system, selection=selection)
    order = axis[selection]
    env.structures = msm.native.Structures(
        coordinates=puw.quantity(reference[None, order, :], 'nm')
    )
    return env, order


def distance(x, y):
    d = msm.structure.get_distances(
        puw.quantity(x[None, None, :], 'nm'),
        molecular_system_2=puw.quantity(y[None, None, :], 'nm'),
        pbc=False,
    )
    return float(puw.get_value(d, to_unit='angstrom').item())


def motion(identifier, name, x, indices, core, reference, kind, kept):
    pose = bmt.DockingPose(
        puw.quantity(x, 'nm'),
        pose_id=identifier,
        partner_state_id=name,
        receptor_state_id='three' if len(kept) == 3 else 'two',
    )
    return bmt.evaluate_core_motion(
        pose,
        puw.quantity(reference, 'nm'),
        pose_atom_indices=indices,
        reference_atom_indices=core,
        reference_id=FRAME,
        core_treatment=kind,
        reference_info=dict(trace_sha256=TRACE, water_triples=kept),
    )


def field(mol):
    props = AllChem.MMFFGetMoleculeProperties(mol, mmffVariant='MMFF94s')
    assert props is not None
    return AllChem.MMFFGetMoleculeForceField(
        mol, props, nonBondedThresh=10.0, ignoreInterfragInteractions=False
    )


def optimize(mol, ff, n, indices, kind, limit):
    # The force field sees explicit positions. Restart from the untouched
    # conformer each time and install position restraints only in the last cell.
    if kind == 'restrained':
        for i in indices:
            ff.MMFFAddPositionConstraint(i, 0.0, 100.0)
    ff.Initialize()
    coords = _nm(msm.get(mol, coordinates=True))[0].copy()
    active = [i for i in range(n) if kind != 'fixed' or i not in indices]
    xyz = puw.get_value(msm.get(mol, coordinates=True), to_unit='angstrom')[0].copy()

    def objective(positions):
        xyz[active] = positions.reshape(-1, 3)
        flat = xyz.ravel().tolist()
        e = ff.CalcEnergy(flat)
        grad = np.asarray(ff.CalcGrad(flat)).reshape(-1, 3)[active].ravel()
        return e, grad

    start = xyz[active].ravel()
    e0, g = objective(start)
    j = np.argmax(np.abs(g))
    step = np.zeros_like(start)
    step[j] = 1.0e-5
    slope = (objective(start + step)[0] - objective(start - step)[0]) / (2 * step[j])
    np.testing.assert_allclose(slope, g[j], rtol=1e-4, atol=1e-4)
    checkpoints = {}
    steps = 0

    def observe(xk):
        nonlocal steps
        steps += 1
        if steps == 500:
            checkpoints['step500_nm'] = _nm(
                puw.quantity(xk.reshape(-1, 3), 'angstrom')
            ).tolist()

    result = minimize(
        objective,
        start,
        method='L-BFGS-B',
        jac=True,
        options=dict(maxiter=limit, gtol=1e-4, ftol=1e-12),
        callback=observe if limit > 500 else None,
    )
    coords[active] = _nm(puw.quantity(result.x.reshape(-1, 3), 'angstrom'))
    assert np.isfinite(coords).all()
    return (
        coords,
        checkpoints,
        dict(
            code=int(result.status),
            reason=str(result.message),
            iterations=int(result.nit),
            evaluations=int(result.nfev),
            gradient=float(np.max(np.abs(result.jac))),
            energy_decreased=bool(result.fun <= e0),
        ),
    )


def run(root, ph, output, only=None, ligand_name=None, extended=False):
    if extended and only:
        raise ValueError('Use all paired free arms for the budget check.')
    limit = 1500 if extended else 500
    treatments = ('free',) if extended else TREATMENTS
    system, axis, reference, ligands, core = load(root, ph)
    output.mkdir(exist_ok=False)
    record = dict(
        frame=FRAME,
        trace_sha256=TRACE,
        unit='nm',
        rdkit=rdBase.rdkitVersion,
        molsysmt=msm.__version__,
        protocol=dict(
            method='MMFF94s',
            nonBondedThresh=10,
            ignoreInterfragInteractions=False,
            optimizer='L-BFGS-B',
            scipy=scipy_version,
            gtol=1e-4,
            ftol=1e-12,
            maxiter=limit,
            position_constraint=[0.0, 100.0],
        ),
        source_indices=core,
        starts={},
        rows=[],
    )
    np.save(output / 'reference_nm.npy', reference)
    for name, (ligand, start, indices) in ligands.items():
        ligand.structures = msm.native.Structures(
            coordinates=puw.quantity(start[None, :, :], 'nm')
        )
        row = dict(
            coordinates_nm=start.tolist(),
            pose_atom_indices=indices,
            conformer=SEEDS[name],
            elements=list(msm.get(ligand, element='atom', atom_type=True)),
        )
        if name == 'amide':
            assert row['elements'][46] == 'O'
            row['distance_47_497_angstrom'] = distance(start[47], reference[497])
            assert round(row['distance_47_497_angstrom'], 2) == 1.58
        record['starts'][name] = row
    for kept in (WATERS, WATERS[:2]):
        env, order = environment(system, axis, reference, kept)
        for name, (ligand, start, indices) in ligands.items():
            if ligand_name and ligand_name != name:
                continue
            if only and not only.startswith(f'{name}-{len(kept)}-'):
                continue
            complex_mol = msm.convert(msm.merge([ligand, env]), to_form='rdkit.Mol')
            Chem.SanitizeMol(complex_mol)
            assert AllChem.MMFFHasAllMoleculeParams(complex_mol)
            n = len(start)
            initial = _nm(msm.get(complex_mol, coordinates=True))[0]
            np.testing.assert_allclose(
                initial, np.vstack([start, reference[order]]), rtol=0, atol=1e-12
            )
            ff = field(complex_mol)
            for kind in treatments:
                identifier = f'{name}-{len(kept)}-{kind}'
                if only and only != identifier:
                    continue
                print('starting', identifier, flush=True)
                x, checkpoints, status = optimize(
                    complex_mol, ff, n, indices, kind, limit
                )
                np.testing.assert_array_equal(
                    initial, _nm(msm.get(complex_mol, coordinates=True))[0]
                )
                np.testing.assert_array_equal(initial[n:], x[n:])
                if kind == 'fixed':
                    np.testing.assert_array_equal(initial[indices], x[indices])
                report = motion(
                    identifier, name, x[:n], indices, core, reference, kind, kept
                )
                row = dict(
                    id=identifier,
                    ligand=name,
                    waters=kept,
                    treatment=kind,
                    status=status,
                    rmsd_angstrom=report['rmsd']['values'],
                    max_angstrom=report['maximum']['values'],
                    max_source=core[report['maximum_position']],
                    coordinates_nm=x[:n].tolist(),
                    measurement=report,
                    **checkpoints,
                )
                if name == 'amide':
                    row['distance_47_497_angstrom'] = distance(x[47], reference[497])
                print(
                    identifier,
                    status,
                    row['rmsd_angstrom'],
                    row.get('distance_47_497_angstrom'),
                    flush=True,
                )
                record['rows'].append(row)
                (output / 'poses.json').write_text(
                    json.dumps(record, allow_nan=False) + '\n'
                )
                if only:
                    return
    assert len(record['rows']) == 2 * len(treatments) * (
        1 if ligand_name else len(SEEDS)
    )


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep validation assertions enabled.')
    parser = argparse.ArgumentParser()
    for key in ('root', 'ph', 'output'):
        parser.add_argument(key, type=Path)
    group = parser.add_mutually_exclusive_group()
    parser.add_argument('--extended', action='store_true')
    group.add_argument('--ligand-name', choices=list(SEEDS))
    group.add_argument(
        '--only',
        choices=[
            f'{name}-{n}-{kind}'
            for name in SEEDS
            for n in (2, 3)
            for kind in TREATMENTS
        ],
    )
    args = parser.parse_args()
    run(**vars(args))
