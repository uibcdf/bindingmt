"""Verify the 7LA9 cookbook case against the original OpenPLBind receiving inventory."""

import argparse
import json
import runpy
from collections import Counter
from hashlib import sha256
from pathlib import Path

import molsysmt as msm
import numpy as np
from pyunitwizard.record import QuantityRecord

import bindingmt as bmt
from bindingmt import pyunitwizard as puw

HERE = Path(__file__).resolve().parent
recipe = runpy.run_path(str(HERE.parents[3] / 'examples/binding_cases/7la9.py'))
SOURCE = recipe['SOURCE']
PREVIOUS = '31a0db2b03de41b5d1fda06596e7b66380f2f4313d73dc28b5a71d8dae584105'


def checked(path, digest):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != digest:
        raise ValueError(f'Unexpected digest for {path.name}')
    return json.loads(raw)


def previous(path):
    receipt = checked(
        HERE.parent / 'openplbind_case_receiving_2026-11-26.json',
        'cb3e18ca20bef392d0142da82c141410b15b5ee1b3c02fe4f5585d4a96d42b82',
    )
    inventory = checked(path, PREVIOUS)
    assert receipt['environment_inventory_sha256'] == PREVIOUS
    assert inventory['structure_index_sha256'] == receipt['structure_index_sha256']
    (pinned,) = [r for r in receipt['cases'] if r['entry'] == '7LA9']
    (prior,) = [r for r in inventory['cases'] if r['entry'] == '7LA9']
    assert pinned['sha256'] == prior['sha256'] == SOURCE['revision']
    assert pinned['focal_group'] == prior['focal_group']
    assert pinned['selection_status'] == 'selected_burial_tie'
    assert pinned['containing_assembly_rows'] == [
        dict(
            assembly_id='3',
            oper_expression='1',
            asym_id_list='C,E,R,S,T,U,V,W,CA,DA,JA,LA',
        )
    ]
    return prior


def map_atoms(source, system, report):
    """Store each assembly atom with its original row, atom and group identity."""
    assert report['schema'] == 'molsysmt.bioassembly@1' and report['assembly_id'] == '3'
    assert (
        list(report['source_structure_indices'])
        == list(report['output_structure_indices'])
        == [0]
    )
    (op,) = report['operations']
    assert op['is_identity'] and op['operation_index'] == 0
    chains = msm.get(source, element='atom', chain_id=True)
    assert len(chains) == 5836
    assert set(chains[i] for i in msm.select(source, 'group_name=="XR7"')) == {
        'G',
        'O',
        'R',
    }
    copies = report['chain_copies']
    expected = set('C,E,R,S,T,U,V,W,CA,DA,JA,LA'.split(','))
    assert (
        len(copies) == len(expected)
        and {c['source_chain_id'] for c in copies} == expected
    )
    mapping = {}
    for copy in copies:
        assert (
            copy['operation_index'] == 0
            and copy['source_chain_id'] == copy['output_chain_id']
        )
        for i, j in copy['atom_correspondence'].tolist():
            assert j not in mapping and chains[i] == copy['source_chain_id']
            mapping[j] = i
    indices = [mapping[j] for j in range(1920)]
    assert len(mapping) == 1920 and sorted(indices) == [
        i for i, c in enumerate(chains) if c in expected
    ]
    groups = msm.get(source, element='atom', group_index=True)
    (occ,) = msm.get(source, element='atom', occupancy=True)
    (actual,) = msm.get(system, element='atom', occupancy=True)
    np.testing.assert_array_equal(actual, occ[indices])
    atoms = [
        dict(index=i, group_index=int(groups[i]), occupancy=float(occ[i]))
        for i in indices
    ]
    for key in (
        'atom_id',
        'atom_name',
        'chain_id',
        'chain_name',
        'group_name',
        'group_id',
        'group_type',
    ):
        original = msm.get(source, element='atom', **{key: True})
        actual = msm.get(system, element='atom', **{key: True})
        assert list(actual) == [original[i] for i in indices]
        for atom, label in zip(atoms, actual, strict=True):
            atom[key] = str(label)
    xyz = puw.get_value(msm.get(source, coordinates=True), to_unit='angstrom')
    out = puw.get_value(msm.get(system, coordinates=True), to_unit='angstrom')
    np.testing.assert_allclose(out, xyz[:, indices, :], rtol=0, atol=1e-9)
    assert not {'H', 'D'} & set(msm.get(system, element='atom', atom_type=True))
    assert not any(msm.get(system, element='atom', alternate_location=True) or [])
    return atoms


def solvent_axis(atoms, pairs):
    # Include every atom of each contacting solvent molecule, including EDO.
    groups = {
        atoms[i]['group_index'] for key in ('waters', 'EDO') for i, _ in pairs[key]
    }
    return [i for i, atom in enumerate(atoms) if atom['group_index'] in groups]


def capture(cif):
    source, assembly = recipe['read_assembly'](cif)
    system = assembly['molecular_system']
    atoms = map_atoms(source, system, assembly['report'])
    views = recipe['observe'](system)
    footprint, site = recipe['receptor_site'](views['dimer'])
    pairs = {k: v.contact_calculation['local_pairs'] for k, v in views.items()}
    solvent = solvent_axis(atoms, pairs)
    protein = msm.select(system, 'group_type=="amino acid"')
    views['environment'] = bmt.calculate_interface_contacts(
        system,
        participants={'protein': protein, 'solvent': solvent},
        cutoff=puw.quantity(4, 'angstrom'),
        structure_index=0,
        source_id=SOURCE['id'],
        max_dense_pairs=len(protein) * len(solvent),
    )
    assert sha256(cif.read_bytes()).hexdigest() == SOURCE['revision']
    return dict(
        source=SOURCE,
        atoms=atoms,
        interfaces={k: v.to_dict() for k, v in views.items()},
        footprint=footprint.to_dict(),
        site=site.to_dict(),
    )


def check_union(pairs):
    left, right, joint = (Counter(map(tuple, pairs[k])) for k in ('C', 'E', 'dimer'))
    if left & right or left + right != joint or any(n != 1 for n in joint.values()):
        raise ValueError(
            'Dimer contacts must be the disjoint union of C and E atom pairs'
        )


def check_inventory(atoms, pairs, prior):
    """The full asymmetric unit and the dimer must agree on all 36 original groups."""
    counts = Counter(
        atoms[i]['group_index']
        for k in ('dimer', 'waters', 'EDO', 'ions')
        for i, _ in pairs[k]
    )
    expected = {
        row['group_index']: row['n_atom_pairs'] for row in prior['contact_groups']
    }
    if counts != expected:
        raise ValueError('Original group identities or contact counts changed')
    for row in prior['contact_groups']:
        atom = next(a for a in atoms if a['group_index'] == row['group_index'])
        assert all(atom[k] == v for k, v in row.items() if k != 'n_atom_pairs')


def angstrom(calc, key):
    q = QuantityRecord.from_dict(calc[key]).to_quantity(
        field='bindingmt.contacts.' + key, unit='nm', dimensionality={'[L]': 1}
    )
    return puw.get_value(q, to_unit='angstrom')


def solvent_minima(atoms, pairs, distances):
    """Report the nearest observed partner for each solvent group at the same cutoff."""
    neighbors = {}
    for key in ('waters', 'EDO', 'environment'):
        for (i, j), d in zip(pairs[key], distances[key], strict=True):
            solvent = atoms[j if key == 'environment' else i]
            name = f'{solvent["chain_id"]}:{solvent["group_name"]}{solvent["group_id"]}'
            neighbor = neighbors.setdefault(name, {})
            partner = atoms[i]['chain_id'] if key == 'environment' else 'XR7'
            if partner not in neighbor or d < neighbor[partner]:
                neighbor[partner] = float(d)
    return {
        name: {key: round(d, 6) for key, d in distances_by_chain.items()}
        for name, distances_by_chain in sorted(neighbors.items())
    }


def summarize(data, prior):
    assert data['source'] == SOURCE
    atoms = data['atoms']
    ligand = [i for i, a in enumerate(atoms) if a['group_name'] == 'XR7']
    assert len(ligand) == len({atoms[i]['atom_name'] for i in ligand}) == 61
    for i in ligand:
        assert atoms[i]['occupancy'] == 1 and all(
            atoms[i][k] == v for k, v in prior['focal_group'].items()
        )
    protein = [i for i, a in enumerate(atoms) if a['group_type'] == 'amino acid']
    partners = {
        'C': ('protein', [i for i in protein if atoms[i]['chain_id'] == 'C']),
        'E': ('protein', [i for i in protein if atoms[i]['chain_id'] == 'E']),
        'dimer': ('protein', protein),
        'waters': (
            'water',
            [i for i, a in enumerate(atoms) if a['group_type'] == 'water'],
        ),
        'EDO': ('edo', [i for i, a in enumerate(atoms) if a['group_name'] == 'EDO']),
        'ions': ('ion', [i for i, a in enumerate(atoms) if a['group_type'] == 'ion']),
        'environment': ('protein', protein),
    }
    assert sorted(
        ligand
        + protein
        + partners['waters'][1]
        + partners['EDO'][1]
        + partners['ions'][1]
    ) == list(range(1920))
    pairs, distances, summary = {}, {}, {}
    for key, (role, axis) in partners.items():
        record = bmt.BindingInterface.from_dict(
            data['interfaces'][key], experimental=True
        )
        calc = record.contact_calculation
        assert (
            calc['context']['source_id'] == SOURCE['id'] and not calc['context']['pbc']
        )
        assert (
            calc['context']['structure_index']
            == calc['context']['structure_chemical_state_index']
            == 0
        )
        assert calc['group_coverage'] == 'complete' and angstrom(calc, 'cutoff') == 4
        assert calc['participants'][role]['local_atom_indices'] == axis
        target, other = (
            ('solvent', solvent_axis(atoms, pairs))
            if key == 'environment'
            else ('ligand', ligand)
        )
        assert calc['participants'][target]['local_atom_indices'] == other
        pairs[key] = calc['local_pairs']
        distances[key] = angstrom(calc, 'distances')
        if key == 'environment':
            continue
        names = sorted({atoms[j]['atom_name'] for _, j in pairs[key]})
        counts = Counter(
            f'{atoms[i]["chain_id"]}:{atoms[i]["group_name"]}{atoms[i]["group_id"]}'
            for i, _ in pairs[key]
        )
        assert len(counts) == len(calc['group_pairs'])
        summary[key] = dict(
            atoms=len(axis),
            pairs=len(pairs[key]),
            groups=dict(sorted(counts.items())),
            ligand_atoms=names,
        )
        if key == 'dimer':
            footprint = bmt.ContactFootprint.from_dict(
                data['footprint'], experimental=True
            )
            site = bmt.BindingSite.from_dict(data['site'], experimental=True)
            assert (
                data['footprint']['parent_record_id'] == record.record_id
                and data['footprint']['calculation'] == calc
            )
            assert site.to_dict()['footprint_origin']['record'] == footprint.to_dict()
            assert (
                site.views[0]['payload']['source_indices']
                == footprint.source_atom_indices
            )
            assert sorted(footprint.source_atom_indices) == sorted(
                {i for i, _ in pairs[key]}
            )
    check_union(pairs)
    check_inventory(atoms, pairs, prior)
    common = sorted(
        set(summary['C']['ligand_atoms']) & set(summary['E']['ligand_atoms'])
    )
    return dict(
        source=SOURCE,
        previous=PREVIOUS,
        frame=0,
        unit='angstrom',
        cutoff=4,
        partners=summary,
        shared_ligand_atoms=common,
        site_atoms=len(footprint.source_atom_indices),
        solvent_minima=solvent_minima(atoms, pairs, distances),
    )


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Verification requires assertions.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['capture', 'read'])
    parser.add_argument('inventory', type=Path)
    parser.add_argument('records', type=Path)
    parser.add_argument('--cif', type=Path)
    parser.add_argument('--digest')
    args = parser.parse_args()
    prior = previous(args.inventory)
    if args.mode == 'capture':
        if not args.cif:
            parser.error('Supply --cif for measurement.')
        data = capture(args.cif)
    else:
        if not args.digest:
            parser.error('Supply --digest for readback.')
        data = checked(args.records, args.digest)
    result = summarize(data, prior)
    if args.mode == 'capture':
        with args.records.open('x') as stream:
            json.dump(data, stream, allow_nan=False, separators=(',', ':'))
    print(json.dumps(result, indent=2, allow_nan=False))
