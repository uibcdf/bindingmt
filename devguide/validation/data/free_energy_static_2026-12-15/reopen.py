"""Reopen static engine checks and challenge axis identity and both error limits."""

import argparse
from pathlib import Path

import molsysmt as msm
import numpy as np
from engines import AMBER, check_positions, compare, read_sander
from relax import LENGTHS, LIGANDS, PUW, admit, digest, inputs, prior, read, require

from bindingmt.free_energy import MMGBSAResult


def verify(root, receipt, arm, pdb):
    folder, h = inputs(root, arm, pdb)
    source = receipt / 'static' / arm / pdb
    work = receipt / 'engines' / arm / pdb
    state = read(source / 'static.json')
    result = read(work / 'comparison.json')
    decoded = work / 'decoded.h5msm'
    path = source / 'relaxed.h5msm'
    require(
        state['source_sha256'] == digest(h)
        and result['source_sha256'] == state['relaxed_sha256'] == digest(path)
        and result['stage'] == state['status']
        and result['decoded_sha256'] == digest(decoded)
        and result['pdb'] == state['pdb'] == pdb
        and result['protein_residues'] == state['protein_residues'] == LENGTHS[arm],
        'Different case, geometry or convergence.',
    )
    mol, models, preparation, paths = admit(folder, decoded)
    require(preparation == read(work / 'preparation.json'), 'Changed preparation.')
    endpoint = MMGBSAResult.read(work / 'endpoint.json', experimental=True)
    endpoint.verify_inputs(decoded, topologies=paths)
    systems = endpoint.to_dict()['frames'][0]['systems']
    reports = read(work / 'exports.json')
    frames = {}
    for role in AMBER.ROLES:
        crd = work / f'{role}.inpcrd'
        require(digest(crd) == reports[role]['file_sha256'], 'Changed restart.')
        xyz = msm.get(str(crd), element='atom', coordinates=True)
        frames[role] = PUW.get_value(xyz, to_unit='nm')[0]
        row = result['openmm'][role]
        require(
            all(row[k] == v for k, v in systems[role].items())
            and row['ace'] == row['gbsa'] - row['polar_gb'],
            'Changed endpoint.',
        )
    require(
        np.array_equal(frames['complex'], prior.xyz(mol)), 'Changed decoded positions.'
    )
    original = prior.xyz(msm.h5msm.read(str(path)))
    check_positions(original, models, frames)
    amber = read_sander(work)
    record = compare(amber, result['openmm'])
    require(
        record['passed'] and all(v == result[k] for k, v in record.items()),
        'Different comparison.',
    )
    # These changes must fail even though the atom count and file order agree.
    wrong = frames['ligand'].copy()
    wrong[[0, 1]] = wrong[[1, 0]]
    try:
        check_positions(original, models, {**frames, 'ligand': wrong})
    except ValueError as e:
        require(str(e) == 'Wrong ligand coordinates.', 'Unexpected rejection.')
    else:
        raise ValueError('Swapped ligand positions accepted.')
    for roles, shift in [(('complex', 'receptor'), 3.0), (('ligand',), 0.1)]:
        changed = {key: dict(row) for key, row in amber.items()}
        for role in roles:
            changed[role]['mm'] += shift
        require(not compare(changed, result['openmm'])['passed'], 'Uncaught MM bias.')
    print(arm, pdb, record['delta_offsets'], flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('receipt', type=Path)
    args = parser.parse_args()
    for arm in LENGTHS:
        for pdb in LIGANDS:
            verify(args.root, args.receipt, arm, pdb)
