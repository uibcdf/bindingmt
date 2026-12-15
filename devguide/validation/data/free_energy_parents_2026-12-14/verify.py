"""Verify a relocated two-crystal receipt without AmberTools or scoring."""

import argparse
import json
from hashlib import sha256
from pathlib import Path

import molsysmt as msm
import numpy as np

from bindingmt.free_energy import validate_mm_gbsa_preparation

MM = msm.molecular_mechanics
AXES = ('source_to_output_atom_indices', 'output_to_source_atom_indices')


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def check(folder, other):
    preparation = json.loads((folder / 'preparation.json').read_text())
    for ref in preparation['evidence_refs'].values():
        require(
            sha256((folder / ref['id']).read_bytes()).hexdigest() == ref['sha256'],
            'Stale evidence.',
        )
    report = json.loads((folder / 'models.json').read_text())
    files = {
        'complex': folder / 'complex.prmtop',
        'receptor': folder / 'derived/partner_1.prmtop',
        'ligand': folder / 'derived/partner_2.prmtop',
    }
    h5 = folder / 'carrier.h5msm'
    admission = validate_mm_gbsa_preparation(
        h5,
        topologies=files,
        preparation=preparation,
        structure_indices=[0],
        experimental=True,
    )
    carrier = msm.h5msm.read(str(h5))
    maps = preparation['atom_maps']
    imported = {}
    for role, path in files.items():
        axis = [maps['complex']] if role == 'complex' else [maps['complex'], maps[role]]
        mapping = msm.element.atom.compose_atom_maps(axis)
        require(
            mapping[AXES[1]].tolist() == admission['carrier_atom_indices'][role],
            'Axis differs on readback.',
        )
        model = MM.import_amber_model(carrier, path, mapping, structure_indices=[0])
        require(model['report'] == report['imports'][role], 'Model import changed.')
        imported[role] = model
    for i, role in enumerate(('receptor', 'ligand')):
        evidence = MM.compare_amber_parameter_inheritance(
            imported['complex'], imported[role]
        )
        require(
            evidence == report['derivation']['inheritance'][i]
            and evidence['inherited'],
            'Changed partner.',
        )
    cross = MM.import_amber_model(
        carrier,
        other / 'derived/partner_1.prmtop',
        imported['receptor']['atom_map'],
        structure_indices=[0],
    )
    comparison = MM.compare_amber_parameter_inheritance(imported['complex'], cross)
    require(
        comparison['inherited'] and not comparison['differences'],
        f'Crossed protein parameters differ: {str(comparison["differences"])[:150]}',
    )
    # Exchange two same-element ring atoms while retaining an invertible map.
    n = msm.get(carrier, n_atoms=True)
    permutation = np.arange(n)
    i, j = admission['carrier_atom_indices']['ligand'][:2]
    permutation[[i, j]] = permutation[[j, i]]
    wrong = dict(
        schema='molsysmt.atom_map@1',
        n_source_atoms=n,
        n_output_atoms=n,
        source_to_output_atom_indices=permutation,
        output_to_source_atom_indices=permutation,
    )
    try:
        MM.import_amber_model(carrier, files['complex'], wrong, structure_indices=[0])
    except msm.StructuralInconsistencyError as exc:
        require(
            'names or elements' in str(exc), 'Unrelated rejection of carbon exchange.'
        )
    else:
        raise ValueError('Accepted exchanged ring carbon labels.')
    print(
        folder.name,
        admission['preparation_sha256'],
        'two partners, crossed receptor and carbon negative passed',
        flush=True,
    )


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('receipt', type=Path)
    args = parser.parse_args()
    a, b = args.receipt.resolve() / '181L', args.receipt.resolve() / '187L'
    check(a, b)
    check(b, a)
