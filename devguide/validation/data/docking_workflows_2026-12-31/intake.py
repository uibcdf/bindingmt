"""Audit deposited fields only on the six registered S1 candidates."""

import json
import sys
from hashlib import sha256
from pathlib import Path

import molsysmt as msm

HERE = Path(__file__).resolve().parent


def analyze(file, chain, name):
    entry = msm.convert(str(file), to_form='mmcif.PdbxContainers.DataContainer')
    assert entry.getObj('entry').getValue('id', 0) == file.stem
    reference = entry.getObj('struct_ref')
    assert reference.getRowCount() == 1 and reference.getValue('db_name', 0) == 'UNP'
    system = msm.convert(str(file), to_form='molsysmt.MolSys', get_missing_bonds=False)
    assert msm.get(system, n_structures=True) == 1
    ligand = msm.select(system, f'chain_name=="{chain}" and group_name=="{name}"')
    waters = msm.select(system, f'chain_name=="{chain}" and group_name=="HOH"')
    elements = msm.get(system, element='atom', atom_type=True)
    chains = msm.get(system, element='atom', chain_id=True)
    groups = msm.get(system, element='atom', group_index=True)
    assert len(ligand) > 0 and len(waters) > 0

    def readiness(selection):
        fields = msm.physchem.get_chemical_readiness(system, selection=selection)[
            'fields'
        ]
        return {k: v['status'] for k, v in fields.items()}

    return dict(
        sha256=sha256(file.read_bytes()).hexdigest(),
        uniprot=reference.getValue('pdbx_db_accession', 0),
        atoms=len(elements),
        ligand_indices=[int(index) for index in ligand],
        ligand_chains=sorted({chains[i] for i in ligand}),
        ligand_copies=len({groups[i] for i in ligand}),
        ligand_hydrogens=sum(elements[i] == 'H' for i in ligand),
        water_oxygens=sum(elements[i] == 'O' for i in waters),
        water_hydrogens=sum(elements[i] == 'H' for i in waters),
        deposited=readiness('all'),
        ligand=readiness(ligand),
    )


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep validation assertions enabled.')
    results = {}
    for key in json.loads((HERE / 'panel.json').read_bytes())['selection']:
        pdb, chain, name = key.split('/')
        row = analyze(Path(sys.argv[1]) / (pdb + '.cif'), chain, name)
        print(
            key,
            row['uniprot'],
            row['ligand_chains'],
            row['ligand_copies'],
            len(row['ligand_indices']),
            row['water_oxygens'],
            row['water_hydrogens'],
        )
        results[key] = row
    assert len({v['uniprot'] for v in results.values()}) == 6
    Path(sys.argv[2]).write_text(json.dumps(results, indent=2) + '\n')
