"""Which parts of the BRD4 dimer contact the same XR7 in PDB 7LA9?"""

import argparse
from hashlib import sha256
from pathlib import Path

import molsysmt as msm

import bindingmt as bmt
from bindingmt import pyunitwizard as puw

SOURCE = dict(
    id='RCSB:PDB:7LA9:assembly-3:model-1',
    owner='RCSB PDB',
    revision='859e94a303797cd166d2ddcd0cb7f3778ce1f0e958f0c0916f8191a1c0659954',
)


def read_assembly(path):
    """Keep the original and the assembly report for atom correspondence."""
    if sha256(path.read_bytes()).hexdigest() != SOURCE['revision']:
        raise ValueError(
            'Unexpected 7LA9 input. Check the mmCIF revision in the cookbook.'
        )
    source = msm.convert(str(path), to_form='molsysmt.MolSys', get_missing_bonds=False)
    assembly = msm.build.make_bioassembly(
        source, bioassembly='3', structure_indices=0, return_report=True
    )
    return source, assembly


def observe(system):
    """Measure each partner against the same 61 ligand atoms in assembly 3."""
    ligand = msm.select(system, 'group_name=="XR7" and chain_id=="R"')
    if len(ligand) != 61:
        raise ValueError('Expected the 61 heavy atoms of XR7 on label chain R.')
    protein = 'group_type=="amino acid"'
    interfaces = {}
    for key, role, selection in [
        ('C', 'protein', protein + ' and chain_id=="C"'),
        ('E', 'protein', protein + ' and chain_id=="E"'),
        ('dimer', 'protein', protein),
        ('waters', 'water', 'group_type=="water"'),
        ('EDO', 'edo', 'group_name=="EDO"'),
        ('ions', 'ion', 'group_type=="ion"'),
    ]:
        partner = msm.select(system, selection)
        interfaces[key] = bmt.calculate_interface_contacts(
            system,
            participants={role: partner, 'ligand': ligand},
            cutoff=puw.quantity(4, 'angstrom'),
            structure_index=0,
            source_id=SOURCE['id'],
            max_dense_pairs=len(partner) * len(ligand),
        )
    return interfaces


def receptor_site(dimer):
    """Project only direct protein contacts onto the receptor."""
    footprint = dimer.project_footprint(participant='protein')
    site = footprint.to_binding_site(
        source=SOURCE,
        name='7LA9 XR7 at BRD4 chains C and E',
        claim='Observed candidate region for XR7 on the assembled dimer.',
        reason='Compare placements against both protein chains in the same frame.',
    )
    return footprint, site


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cif', type=Path)
    _, assembly = read_assembly(parser.parse_args().cif)
    interfaces = observe(assembly['molecular_system'])
    print('Partner  Pairs  Groups  XR7 atoms')
    for partner, interface in interfaces.items():
        contacts = interface.contact_calculation
        pairs = contacts['local_pairs']
        groups = contacts['group_pairs']
        ligand_atoms = {j for _, j in pairs}
        print(f'{partner:7} {len(pairs):6} {len(groups):7} {len(ligand_atoms):10}')
    footprint, site = receptor_site(interfaces['dimer'])
    print('Protein atoms in the site:', len(footprint.source_atom_indices))
