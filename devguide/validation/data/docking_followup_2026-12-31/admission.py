"""Audit the declared six entries before choosing any state, box or search."""

import json
import sys
from hashlib import sha256
from pathlib import Path

import molsysmt as msm
import pyunitwizard as puw

BASE = Path(__file__).resolve().parent.parent / 'docking_workflows_2026-12-31'


def inspect(root, key, row, chemistry):
    code, chain, name = key.split('/')
    path = root / 'crystals' / (code + '.cif')
    assert sha256(path.read_bytes()).hexdigest() == row['sha256']
    system = msm.convert(str(path), to_form='molsysmt.MolSys', get_missing_bonds=False)
    ligand = msm.select(system, f'chain_name=="{chain}" and group_name=="{name}"')
    assert ligand == row['ligand_indices']
    protein = msm.select(system, 'molecule_type=="protein"')
    receptor = msm.select(system, f'molecule_type=="protein" and chain_name=="{chain}"')
    waters = msm.select(system, 'group_name=="HOH"')
    elements, names, ids, chains = msm.get(
        system,
        element='atom',
        atom_type=True,
        group_name=True,
        group_id=True,
        chain_name=True,
    )
    assert receptor and not set(ligand).intersection(protein)
    heavy = [i for i, t in enumerate(elements) if t != 'H' and i not in ligand]
    _, d = msm.structure.get_minimum_distances(
        system, selection=heavy, selection_2=ligand, as_entity=False, pbc=False
    )
    distances = puw.get_value(d, to_unit='angstrom')[0]
    assert len(distances) == len(heavy)
    groups = {}
    for i, distance in zip(heavy, distances, strict=True):
        if distance <= 4.0 and i not in receptor and i not in waters:
            label = '/'.join(map(str, (chains[i], names[i], ids[i])))
            groups[label] = min(groups.get(label, float('inf')), float(distance))
    readiness = msm.physchem.get_chemical_readiness(system, selection=receptor)
    fields = {k: r['status'] for k, r in readiness['fields'].items()}
    assert (
        chemistry['CACTVS']['source_status']
        == chemistry['OpenEye OEToolkits']['source_status']
    )
    return dict(
        deposit_sha256=row['sha256'],
        protein_atoms=len(protein),
        author_chain_protein_atoms=len(receptor),
        protein_hydrogens=sum(elements[i] == 'H' for i in receptor),
        protein_readiness=fields,
        ligand_source=chemistry['CACTVS']['source_status'],
        other_nonwater_groups_within_4_angstrom=groups,
        all_water_hydrogens=sum(elements[i] == 'H' for i in waters),
        admitted=False,
    )


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep assertions enabled.')
    root, out = map(Path, sys.argv[1:])
    inputs = json.loads((BASE / 'intake.json').read_bytes())
    chemistry = json.loads((BASE / 'components.json').read_bytes())
    results = {}
    for key, entry in inputs.items():
        result = inspect(root, key, entry, chemistry[key])
        print(
            key,
            result['author_chain_protein_atoms'],
            result['protein_hydrogens'],
            result['other_nonwater_groups_within_4_angstrom'],
        )
        results[key] = result
    out.write_text(json.dumps(results, indent=2, allow_nan=False) + '\n')
