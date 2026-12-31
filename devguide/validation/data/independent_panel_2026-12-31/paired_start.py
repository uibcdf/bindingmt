"""Recheck one preregistered isobutyl start and both inventories without reseeding."""

import json
import sys
from hashlib import sha256
from pathlib import Path

import molsysmt as msm
import numpy as np
import pyunitwizard as puw
from galectin import (
    FRAME,
    SEEDS,
    TRACE,
    WATERS,
    _nm,
    distance,
    environment,
    field,
    load,
    motion,
    optimize,
)
from rdkit import Chem


def select_start(snapshots, env, reference):
    arms = snapshots['isobutyl_arm']
    assert arms.shape == (432, 13, 3)
    _, nearest = msm.structure.get_minimum_distances(
        puw.quantity(arms.reshape(1, -1, 3), 'nm'),
        molecular_system_2=env,
        as_entity=False,
        pbc=False,
    )
    minima = puw.get_value(nearest, to_unit='angstrom').reshape(432, 13).min(axis=1)
    assert np.isfinite(minima).all()
    old = SEEDS['isobutyl']
    best = max((i for i in range(len(arms)) if i != old), key=minima.__getitem__)
    return dict(
        frame=FRAME,
        trace_sha256=TRACE,
        excluded=old,
        selected=best,
        selection_waters=WATERS,
        n_candidates=len(arms) - 1,
        minima_angstrom=minima.tolist(),
        h49_h8927_angstrom={
            str(i): distance(arms[i, 49 - 44], reference[8927]) for i in (old, best)
        },
    )


def run(root, ph, registration, output=None):
    system, axis, reference, ligands, core = load(root, ph)
    env, _ = environment(system, axis, reference, WATERS)
    with np.load(ph / 'galectin_ligand_geometry_20261229.npz') as snapshots:
        choice = select_start(snapshots, env, reference)
        seed = choice['selected']
        start = np.vstack([snapshots['core'], snapshots['isobutyl_arm'][seed]])
    if output is None:
        with registration.open('x') as stream:
            print(json.dumps(choice, indent=2, allow_nan=False), file=stream)
        print(
            seed,
            choice['minima_angstrom'][seed],
            choice['h49_h8927_angstrom'],
            sha256(registration.read_bytes()).hexdigest(),
        )
        return
    assert json.loads(registration.read_bytes()) == choice
    ligand, previous, indices = ligands['isobutyl']
    np.testing.assert_array_equal(start[indices], previous[indices])
    ligand.structures = msm.native.Structures(
        coordinates=puw.quantity(start[None, :, :], 'nm')
    )
    rows = []
    for kept in (WATERS, WATERS[:2]):
        env, order = environment(system, axis, reference, kept)
        mol = msm.convert(msm.merge([ligand, env]), to_form='rdkit.Mol')
        Chem.SanitizeMol(mol)
        initial = _nm(msm.get(mol, coordinates=True))[0].copy()
        np.testing.assert_allclose(
            initial, np.vstack([start, reference[order]]), rtol=0, atol=1e-12
        )
        n = len(start)
        name = f'isobutyl-{seed}-{len(kept)}-free'
        x, checkpoints, status = optimize(mol, field(mol), n, indices, 'free', 1500)
        np.testing.assert_array_equal(initial[n:], x[n:])
        report = motion(name, 'isobutyl', x[:n], indices, core, reference, 'free', kept)
        print(name, status, report['rmsd']['values'], flush=True)
        rows.append(
            dict(
                id=name,
                waters=kept,
                status=status,
                coordinates_nm=x[:n].tolist(),
                measurement=report,
                **checkpoints,
            )
        )
    result = dict(
        registration_sha256=sha256(registration.read_bytes()).hexdigest(),
        selected=seed,
        start_nm=start.tolist(),
        rows=rows,
    )
    with output.open('x') as stream:
        print(json.dumps(result, indent=2, allow_nan=False), file=stream)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep checks enabled.')
    run(*map(Path, sys.argv[1:]))
