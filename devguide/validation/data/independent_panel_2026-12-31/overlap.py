"""Screen for historical control overlap without using any docking results."""

import gzip
import sys
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

import molsysmt as msm
from states import BASE, atoms, digest, read, write

PAST = BASE.parent / 'panel_references_editable_2026-11-08/attempts/templates-normal'
PROVIDER = (
    BASE.parent
    / 'installed_results_2026-11-09/attempts/pilot-normal-01/inputs/provider'
)
CONTROL = {
    '1HSG': (PAST / '1HSG.pdb.gz', ('A', 'B'), ('MK1',)),
    '1STP': (PAST / '1STP.pdb.gz', ('A',), ('BTN',)),
    '181L': (PROVIDER / '181l.pdb.gz', ('A',), ('BNZ',)),
    '5X72': (
        BASE.parents[3] / 'tests/data/vina_torsions/5x72.pdb',
        ('A',),
        ('P59', 'P69'),
    ),
}


def load(path):
    with TemporaryDirectory() as tmp:
        if path.suffix == '.gz':
            local = Path(tmp) / path.stem
            local.write_bytes(gzip.decompress(path.read_bytes()))
            path = local
        return msm.convert(
            str(path), to_form='molsysmt.MolSys', get_missing_bonds=False
        )


def chain(system, label):
    selection = f'molecule_type=="protein" and chain_name=="{label}"'
    return msm.extract(system, selection=selection)


def heavy(system, name):
    ligand = msm.extract(system, selection=f'group_name=="{name}"')
    assert msm.get(ligand, n_groups=True) == 1
    counts = Counter(atoms(ligand, 'atom_type'))
    counts.pop('H', None)
    assert counts
    return dict(sorted(counts.items()))


def identity(query, reference):
    percent, query_ids, ref_ids = msm.topology.get_sequence_identity(
        query,
        reference_molecular_system=reference,
        scoring_profile='BLOSUM62',
        end_gap_policy='penalized',
    )
    assert len(query_ids) == len(ref_ids)
    return float(percent)


def screen(root):
    records = {}
    chains = {}
    ligands = {}
    for code, (path, labels, names) in CONTROL.items():
        system = load(path)
        for label in labels:
            chains[f'{code}/{label}'] = chain(system, label)
        for name in names:
            ligands[f'{code}/{name}'] = heavy(system, name)
        records[code] = dict(
            path=path.relative_to(BASE.parents[3]).as_posix(), sha256=digest(path)
        )
    rows = {}
    for key, declared in read(BASE / 'intake.json').items():
        code, label, name = key.split('/')
        file = root / 'crystals' / (code + '.cif')
        assert digest(file) == declared['sha256']
        system = load(file)
        candidate = chain(system, label)
        counts = heavy(system, name)
        comparisons = {}
        for previous, protein in chains.items():
            comparisons[previous] = dict(
                candidate_percent=identity(candidate, protein),
                control_percent=identity(protein, candidate),
            )
        print(
            key,
            max(c['candidate_percent'] for c in comparisons.values()),
            max(c['control_percent'] for c in comparisons.values()),
        )
        rows[key] = dict(
            heavy_elements=counts,
            identical_inventories=[k for k, v in ligands.items() if v == counts],
            identity=comparisons,
        )
    return dict(controls=records, control_ligands=ligands, comparisons=rows)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep checks enabled.')
    write(Path(sys.argv[2]), screen(Path(sys.argv[1])))
