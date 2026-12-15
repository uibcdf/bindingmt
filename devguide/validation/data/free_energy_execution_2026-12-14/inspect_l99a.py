"""Check the five unmodified mmCIF inputs before selecting a preparation."""

import argparse
import json
from collections import Counter
from hashlib import sha256
from pathlib import Path

import molsysmt as msm

SOURCE = Path(__file__).resolve().parents[1] / 'free_energy_lysozyme_2026-12-02'
PDB_IDS = ('181L', '187L', '188L', '1NHB', '186L')
PROTEIN = 'molecule_type=="protein"'


def inspect(path, ref):
    digest = sha256(path.read_bytes()).hexdigest()
    if digest != ref['mmcif_sha256']:
        raise ValueError(f'Unregistered structure {path.name}')
    carrier = msm.convert(str(path), to_form='molsysmt.MolSys')
    source = msm.convert(str(path), to_form='mmcif.PdbxContainers.DataContainer')
    missing = msm.build.get_missing_residues(source)
    ids, names, groups = msm.get(
        carrier,
        element='group',
        selection=PROTEIN,
        group_id=True,
        group_name=True,
        group_index=True,
    )
    sequence = ''.join(f'{i}:{name}\n' for i, name in zip(ids, names, strict=True))
    sequence_hash = sha256(sequence.encode()).hexdigest()
    if sequence_hash != ref['ordered_group_id_and_name_sha256']:
        raise ValueError('The ordered protein groups changed.')
    val = groups[list(map(str, ids)).index('111')]
    if names[list(groups).index(val)] != 'VAL':
        raise ValueError('Expected Val111.')
    quartet = []
    for name in ('N', 'CA', 'CB', 'CG1'):
        (atom,) = msm.select(
            carrier, selection=f'group_index=={val} and atom_name=="{name}"'
        )
        quartet.append(int(atom))
    angle = msm.structure.get_dihedral_angles(
        carrier,
        dihedral_quartets=[quartet],
        structure_indices=[0],
        use_gpu=False,
    )
    chi = msm.pyunitwizard.get_value(angle, to_unit='degrees')
    ligand = f'group_name=="{ref["ccd"]}"'
    indices, atoms, ligand_groups, author_ids = msm.get(
        carrier,
        element='atom',
        selection=ligand,
        atom_index=True,
        atom_name=True,
        group_index=True,
        group_id=True,
    )
    if list(atoms) != ref['selected_atom_names'] or len(set(ligand_groups)) != 1:
        raise ValueError('The deposited ligand or its atom order changed.')
    other_names = msm.get(
        carrier,
        element='group',
        selection=f'not ({PROTEIN} or {ligand})',
        group_name=True,
    )
    heavy = msm.build.get_missing_heavy_atoms(carrier, selection=PROTEIN)
    return {
        'pdb': ref['pdb'],
        'mmcif_sha256': digest,
        'structure_index': 0,
        'protein_groups': len(groups),
        'ordered_group_id_and_name_sha256': sequence_hash,
        'missing_residues': [
            {'chain_index': int(chain), 'position': int(pos), 'names': residues}
            for (chain, pos), residues in missing.items()
        ],
        'groups_flagged_for_missing_heavy_atoms': len(heavy),
        'deposited_hydrogens': len(msm.select(carrier, selection='atom_type=="H"')),
        'val111_chi1': {
            'atom_indices': quartet,
            'value': float(chi.item()),
            'unit': 'degree',
        },
        'ligand': {
            'ccd': ref['ccd'],
            'group_index': int(ligand_groups[0]),
            'group_id': str(author_ids[0]),
            'atom_indices': list(map(int, indices)),
            'atom_names': list(atoms),
        },
        'other_group_counts': dict(Counter(other_names)),
    }


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('crystals', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    refs = {
        row['pdb']: row for row in json.loads((SOURCE / 'crystals.json').read_bytes())
    }
    rows = [inspect(args.crystals / f'{key}.cif', refs[key]) for key in PDB_IDS]
    if len({row['ordered_group_id_and_name_sha256'] for row in rows}) != 1:
        raise ValueError(
            'Require one observed protein sequence in the five-ligand pilot.'
        )
    with args.output.open('x') as stream:
        json.dump(
            {'molsysmt': msm.__version__, 'inputs': rows},
            stream,
            allow_nan=False,
            indent=2,
        )
        stream.write('\n')
    for row in rows:
        print(
            row['pdb'],
            row['val111_chi1'],
            row['missing_residues'],
            row['other_group_counts'],
        )
