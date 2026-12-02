"""Identify the deposited ligands and protein sequences through MolSysMT."""

import json
import sys
from hashlib import sha256
from pathlib import Path

import molsysmt as msm


def inspect(directory):
    assays = json.loads(Path(__file__).with_name('assays.json').read_text())
    rows = []
    for assay in assays.values():
        for ligand in assay['ligands']:
            for pdb in ligand['structures']:
                path = directory / f'{pdb}.cif'
                mol = msm.convert(str(path), to_form='molsysmt.MolSys')
                ccd = ligand['ccd']
                atoms = msm.get(
                    mol,
                    element='atom',
                    selection=f'group_name=="{ccd}"',
                    atom_name=True,
                )
                assert len(atoms) > 0 and len(atoms) == len(set(atoms))
                ids, names = msm.get(
                    mol,
                    element='group',
                    selection='molecule_type=="protein"',
                    group_id=True,
                    group_name=True,
                )
                seq = list(zip(map(str, ids), names, strict=True))
                assert seq and len(dict(seq)) == len(seq)
                encoded = ''.join(f'{i}:{name}\n' for i, name in seq).encode()
                row = {
                    'pdb': pdb,
                    'mmcif_sha256': sha256(path.read_bytes()).hexdigest(),
                    'source_url': f'https://files.rcsb.org/download/{pdb}.cif',
                    'ccd': ccd,
                    'selected_atom_names': list(atoms),
                    'observed_protein_groups': len(seq),
                    'ordered_group_id_and_name_sha256': sha256(encoded).hexdigest(),
                }
                if pdb != '3PTB':
                    row['residues_54_97_99'] = [
                        dict(seq)[i] for i in ('54', '97', '99')
                    ]
                else:
                    row['deposited_calcium_atoms'] = len(
                        msm.select(mol, selection='group_name=="CA"')
                    )
                rows.append(row)
    return rows


if __name__ == '__main__':
    print(json.dumps(inspect(Path(sys.argv[1])), indent=2))
