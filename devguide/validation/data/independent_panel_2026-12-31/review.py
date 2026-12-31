"""Verify the pre-search receipt including repairs in every assembly copy."""

import sys
from pathlib import Path

import molsysmt as msm
import numpy as np
from freeze import REGISTERED
from states import SLOTS, atoms, digest, distances, read, write, xyz


def verify(folder, witness):
    assert digest(SLOTS) == REGISTERED
    assert digest(folder / 'frozen.json') == witness
    for name, expected in read(folder / 'frozen.json').items():
        assert digest(folder / name) == expected
    return read(folder / 'states.json')


def review(folder, witness):
    audit = verify(folder, witness)
    results = {}
    for key, row in audit.items():
        if row['status'] != 'admitted':
            assert row['gaps']
            continue
        source = folder / key[:4]
        data = read(source / 'review.json')
        ligand = msm.h5msm.read(str(source / 'partner.h5msm'))
        partner = msm.extract(ligand, selection='atom_type!="H"')
        raw = read(source / 'private.json')
        np.testing.assert_allclose(
            xyz(partner), raw['coordinates']['value'], rtol=0, atol=1e-10
        )
        rec = msm.h5msm.read(str(source / 'receptor.h5msm'))
        axis = read(source / 'receptor.axis.json')
        group = atoms(rec, 'group_index')
        copies = atoms(rec, 'chain_index')
        kind = atoms(rec, 'atom_type')
        ref = distances(rec, partner)
        nearest = []
        for i in range(row['assembly_copies']):
            sel = (copies == i) & (kind != 'H')
            groups = group - group[sel].min()
            assert len(np.unique(group[sel])) == row['residues'] + int(
                row['terminal'] == 'NME'
            )
            repairs = [int(x['group_id']) - 1 for x in row['missing_side_chains']]
            if repairs:
                assert key == '3MQD/A/3MQ' and repairs == [44, 56, 207, 375]
            measured = [float(ref[sel & (groups == j)].min()) for j in repairs]
            cap = None
            if row['terminal'] == 'NME':
                cap = float(ref[sel & (groups == row['residues'])].min())
                assert cap > 10
            nearest.append(
                dict(
                    copy=i,
                    nearest_heavy=float(ref[sel].min()),
                    nearest_repaired=measured,
                    nearest_cap=cap,
                )
            )
            assert all(d > 10 for d in measured) and ref[sel].min() > 2
        assert set(axis) >= set(np.flatnonzero(kind != 'H'))
        assert len(data['donors']) == row['n_donors']
        assert all(
            data['input_sha256'][k] == digest(source / (k + '.pdbqt'))
            for k in ('receptor', 'partner')
        )
        results[key] = nearest
        print(key, nearest)
    return dict(frozen_sha256=witness, distances_angstrom=results)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep checks enabled.')
    write(Path(sys.argv[3]), review(Path(sys.argv[1]), sys.argv[2]))
