"""Challenge the registered displacement readout with known motions, without scoring."""

import argparse
import json
from pathlib import Path

import molsysmt as msm
import numpy as np
from relax import (
    LENGTHS,
    LIGANDS,
    PUW,
    ST,
    admit,
    digest,
    geometry,
    inputs,
    prior,
    read,
    require,
)


def check(root, arm, pdb, static):
    folder, h = inputs(root, arm, pdb)
    mol, _, _, _ = admit(folder, h)
    start = prior.xyz(mol).copy()
    count = LENGTHS[arm]
    rigid = ST.translate(mol, translation=PUW.quantity([[[1.0, -0.5, 0.25]]], 'nm'))
    moved = ST.translate(
        rigid,
        selection=f'group_index=={count}',
        translation=PUW.quantity([[[1.0, 0.0, 0.0]]], 'angstrom'),
    )
    control = geometry(mol, rigid, count, pdb)
    test = geometry(mol, moved, count, pdb)
    require(
        control['heavy_axes'] == test['heavy_axes']
        and np.array_equal(start, prior.xyz(mol)),
        'Changed starting coordinates or axes.',
    )
    for record, expected in [(control, 0.0), (test, 0.1)]:
        for name, value in record['rmsd_nm'].items():
            target = expected if name == 'ligand' else 0.0
            require(abs(value - target) < 1e-10, f'Unexpected {name} displacement.')
        require(
            abs(
                record['before']['val111_chi1_degree']
                - record['after']['val111_chi1_degree']
            )
            < 1e-9,
            'Val111 changed.',
        )
    out = static / arm / pdb
    row = read(out / 'static.json')
    path = out / 'relaxed.h5msm'
    require(
        row['source_sha256'] == digest(h)
        and row['relaxed_sha256'] == digest(path)
        and row['status'] == 'converged'
        and row['geometry']['heavy_axes'] == control['heavy_axes'],
        'Wrong length comparison input.',
    )
    summary = dict(
        n_heavy={k: len(v) for k, v in control['heavy_axes'].items()},
        val111_chi1_degree=control['before']['val111_chi1_degree'],
        rigid_rmsd_nm=control['rmsd_nm'],
        ligand_shift_rmsd_nm=test['rmsd_nm'],
    )
    return summary, (mol, msm.h5msm.read(str(path))), control['heavy_axes']


def paired(root, static, pdb):
    """Directly contrast the two lengths after fitting the shared nonterminal core."""
    cases = {arm: check(root, arm, pdb, static) for arm in LENGTHS}
    axes = {}
    labels = {}
    for arm, (_, (start, _), heavy) in cases.items():
        core = msm.select(start, selection='group_index<161 and atom_type!="H"')
        axes[arm] = dict(core=core, ligand=heavy['ligand'], pocket=heavy['pocket'])
        labels[arm] = {}
        for key, axis in axes[arm].items():
            names, groups = msm.get(
                start, element='atom', selection=axis, atom_name=True, group_name=True
            )
            # The ligand has a different group index in the longer construct.
            indices = (
                []
                if key == 'ligand'
                else msm.get(start, element='atom', selection=axis, group_index=True)
            )
            labels[arm][key] = (list(names), list(groups), list(indices))
    require(labels['full'] == labels['observed'], 'The paired heavy axes differ.')
    distances = {}
    for i, stage in enumerate(('before', 'after')):
        query, ref = cases['observed'][1][i], cases['full'][1][i]
        a, b = axes['observed'], axes['full']
        fitted = ST.least_rmsd_fit(
            query,
            selection='all',
            selection_fit=a['core'],
            reference_molecular_system=ref,
            reference_selection_fit=b['core'],
            use_gpu=False,
            return_report=True,
        )
        require(
            fitted['report']['status'] == 'ok'
            and fitted['report']['atom_correspondence']
            == [list(pair) for pair in zip(a['core'], b['core'], strict=True)],
            'Wrong paired alignment.',
        )
        distances[stage] = {}
        for key in a:
            rms = ST.get_rmsd(
                fitted['molecular_system'],
                selection=a[key],
                reference_molecular_system=ref,
                reference_selection=b[key],
                use_gpu=False,
            )
            distances[stage][key] = float(PUW.get_value(rms, to_unit='nm').item())
    return dict(
        controls={arm: case[0] for arm, case in cases.items()},
        axes=axes,
        paired_rmsd_nm=distances,
    )


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('static', type=Path)
    args = parser.parse_args()
    print(
        json.dumps(
            {pdb: paired(args.root, args.static, pdb) for pdb in LIGANDS},
            indent=2,
            allow_nan=False,
        )
    )
