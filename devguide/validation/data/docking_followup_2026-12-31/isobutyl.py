"""Trace the registered free isobutyl runs without changing their starts or limits."""

import json
import sys
from pathlib import Path

import molsysmt as msm
import numpy as np
import pyunitwizard as puw
from galectin import WATERS, _nm, environment, field, load, motion
from rdkit import Chem
from scipy.optimize import minimize


def trace(system, axis, reference, arm, core, kept, saved):
    ligand, start, indices = arm
    n = len(start)
    env, order = environment(system, axis, reference, kept)
    ligand.structures = msm.native.Structures(
        coordinates=puw.quantity(start[None, :, :], 'nm')
    )
    mol = msm.convert(msm.merge([ligand, env]), to_form='rdkit.Mol')
    Chem.SanitizeMol(mol)
    ff = field(mol)
    ff.Initialize()
    xyz = puw.get_value(msm.get(mol, coordinates=True), to_unit='angstrom')[0].copy()
    initial = xyz[:n].ravel().copy()
    np.testing.assert_allclose(
        _nm(puw.quantity(xyz, 'angstrom'))[n:], reference[order], atol=1e-12, rtol=0
    )

    def objective(x):
        xyz[:n] = x.reshape(-1, 3)
        flat = xyz.ravel().tolist()
        return ff.CalcEnergy(flat), np.asarray(ff.CalcGrad(flat))[: n * 3]

    first, _ = objective(initial)
    frames = {0: (initial, first)}
    step = 0

    def observe(intermediate_result):
        nonlocal step
        step += 1
        if step in (100, 250, 500, 750, 1000, 1250, 1500):
            frames[step] = (
                intermediate_result.x.copy(),
                float(intermediate_result.fun),
            )

    res = minimize(
        objective,
        initial,
        method='L-BFGS-B',
        jac=True,
        callback=observe,
        options=dict(maxiter=1500, ftol=1e-12, gtol=1e-4),
    )
    frames[step] = (res.x, float(res.fun))
    native = json.loads((saved / 'extended/gal-isobutyl/poses.json').read_bytes())
    row = next(r for r in native['rows'] if r['waters'] == kept)
    assert res.nit == step == row['status']['iterations']
    assert res.status == row['status']['code']
    assert res.nfev == row['status']['evaluations']

    def coordinates(x):
        return _nm(puw.quantity(x.reshape(-1, 3), 'angstrom'))

    np.testing.assert_array_equal(coordinates(res.x), row['coordinates_nm'])
    np.testing.assert_array_equal(coordinates(frames[500][0]), row['step500_nm'])
    checks = []
    for index, (pos, energy) in frames.items():
        m = motion(
            row['id'],
            'isobutyl',
            coordinates(pos),
            indices,
            core,
            reference,
            'free',
            kept,
        )
        _, grad = objective(pos)
        j = int(np.argmax(np.abs(grad)))
        delta = np.zeros_like(pos)
        delta[j] = 1e-5
        slope = (objective(pos + delta)[0] - objective(pos - delta)[0]) / (2e-5)
        np.testing.assert_allclose(slope, grad[j], atol=2e-4, rtol=1e-4)
        checks.append(
            dict(
                iteration=index,
                rmsd_angstrom=m['rmsd']['values'],
                max_angstrom=m['maximum']['values'],
                max_source=core[m['maximum_position']],
                gradient_atom=j // 3,
                gradient_component=j % 3,
                gradient=float(grad[j]),
                finite_difference=float(slope),
                energy_change_kcal_per_mol=float(energy - first),
            )
        )
    return dict(status=int(res.status), trace=checks)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep checks enabled.')
    root, ph, saved, out = map(Path, sys.argv[1:])
    system, axis, reference, ligands, core = load(root, ph)
    data = {}
    for n in (3, 2):
        data[n] = trace(
            system, axis, reference, ligands['isobutyl'], core, WATERS[:n], saved
        )
        print(n, data[n]['trace'][-1])
        out.write_text(json.dumps(data, indent=2, allow_nan=False) + '\n')
