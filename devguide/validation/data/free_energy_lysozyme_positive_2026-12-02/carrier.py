"""Receive the three p-xylene reference models' bound atom axes through MolSysMT."""

import json
import sys
from hashlib import file_digest
from pathlib import Path
from tempfile import TemporaryDirectory

import molsysmt as msm
import numpy as np

HERE = Path(__file__).resolve().parent
ROLES = ('complex', 'receptor', 'ligand')


def digest(path):
    with path.open('rb') as stream:
        return file_digest(stream, 'sha256').hexdigest()


def write(path, obj):
    with path.open('x') as stream:
        stream.write(json.dumps(obj, indent=2, allow_nan=False) + '\n')


def xyz(system, selection='all'):
    coordinates = msm.get(system, element='atom', selection=selection, coordinates=True)
    return np.asarray(msm.pyunitwizard.get_value(coordinates, to_unit='nm'))


def bonds(system):
    pairs = msm.get(system, element='bond', bonded_atom_pairs=True)
    return {tuple(sorted(pair)) for pair in np.asarray(pairs, dtype=int).tolist()}


def verify_role(carrier, model, indices):
    query = {
        'element': 'atom',
        'atom_name': True,
        'atom_type': True,
        'group_name': True,
        'group_index': True,
    }
    lhs = msm.get(carrier, selection=indices, **query)
    rhs = msm.get(model, **query)
    assert all(np.array_equal(a, b) for a, b in zip(lhs[:3], rhs[:3], strict=True))
    assert np.array_equal(
        np.asarray(lhs[3]) - lhs[3][0], np.asarray(rhs[3]) - rhs[3][0]
    )
    assert np.array_equal(xyz(carrier, indices), xyz(model))
    return {tuple(sorted((int(indices[i]), int(indices[j])))) for i, j in bonds(model)}


def build(inputs, reference_path, output):
    reference = json.loads(reference_path.read_text())
    models, topology_hashes = {}, {}
    for role in ROLES:
        topology, coordinates = inputs / f'{role}.prmtop', inputs / f'{role}.inpcrd'
        topology_hashes[role] = digest(topology)
        assert topology_hashes[role] == reference['topology_sha256'][role]
        assert digest(coordinates) == reference['coordinates_sha256'][role]
        models[role] = msm.convert(
            [str(topology), str(coordinates)], to_form='molsysmt.MolSys'
        )

    output.mkdir()
    path = output / 'carrier.h5msm'
    msm.h5msm.write(models['complex'], str(path), format_version='1.0')
    carrier = msm.h5msm.read(str(path))
    assert msm.get(
        carrier, n_atoms=True, n_structures=True, n_chemical_states=True
    ) == [2621, 1, 1]
    assert list(msm.get(carrier, structure_chemical_state_index=True)) == [0]
    assert msm.get(carrier, connectivity_completeness=True) == 'complete'
    axes = {
        'complex': msm.select(carrier),
        'receptor': msm.select(carrier, selection='group_name!="TMP"'),
        'ligand': msm.select(carrier, selection='group_name=="TMP"'),
    }
    assert [len(i) for i in axes.values()] == [2621, 2603, 18]
    assert np.array_equal(
        np.concatenate((axes['receptor'], axes['ligand'])), axes['complex']
    )
    role_bonds = {
        role: verify_role(carrier, models[role], indices)
        for role, indices in axes.items()
    }
    assert (
        bonds(carrier)
        == role_bonds['complex']
        == role_bonds['receptor'] | role_bonds['ligand']
    )
    counts = {role: len(pairs) for role, pairs in role_bonds.items()}
    assert counts == {'complex': 2641, 'receptor': 2623, 'ligand': 18}
    hydrogens = {
        r: len(msm.select(m, selection='atom_type=="H"')) for r, m in models.items()
    }
    assert hydrogens == {'complex': 1323, 'receptor': 1313, 'ligand': 10}
    assert all(q is None for q in msm.get(carrier, element='atom', formal_charge=True))
    assert all(
        order is None for order in msm.get(carrier, element='bond', bond_order=True)
    )
    assert msm.get(carrier, element='atom', partial_charge=True) is None
    write(
        output / 'chemistry.json',
        {
            'carrier_sha256': digest(path),
            'source_topologies_sha256': topology_hashes,
            'molsysmt': msm.__version__,
            'state_index': 0,
            'structure_index': 0,
            'state_source': 'Explicit H and covalent graph of the deposited OpenMMTools AMBER bound preparation',
            'connectivity_completeness': 'complete',
            'bonds': counts,
            'hydrogens': hydrogens,
            'h5msm_formal_charges': 'unspecified',
            'h5msm_bond_orders': 'unspecified',
            'partial_charges': 'supplied by the matching AMBER topologies',
        },
    )
    maps = {}
    for role, indices in axes.items():
        inverse = np.full(len(axes['complex']), -1, dtype=int)
        inverse[indices] = np.arange(len(indices))
        maps[role] = {
            'schema': 'molsysmt.atom_map@1',
            'n_source_atoms': len(inverse),
            'n_output_atoms': len(indices),
            'source_to_output_atom_indices': inverse.tolist(),
            'output_to_source_atom_indices': np.asarray(indices, dtype=int).tolist(),
        }
    parameter_path = inputs / 'parameterization.json'
    params = json.loads(parameter_path.read_text())
    assert params['topology_sha256'] == topology_hashes
    write(
        output / 'preparation.json',
        {
            'format': 'bindingmt.mm_gbsa_preparation',
            'format_version': '0.1',
            'endpoint_profile': 'bindingmt.mm_gbsa.obc2_ace@1',
            'model_format': 'amber_prmtop',
            'chemical_state_index': 0,
            'input_sha256': {'carrier': digest(path), **topology_hashes},
            'atom_maps': maps,
            'evidence_refs': {
                'chemical_state': {
                    'id': 'chemistry.json',
                    'sha256': digest(output / 'chemistry.json'),
                },
                'parameterization': {
                    'id': 'parameterization.json',
                    'sha256': digest(parameter_path),
                },
                'model': {'id': 'reference.json', 'sha256': digest(reference_path)},
            },
        },
    )


if __name__ == '__main__':
    inputs, reference_path, destination = map(Path, sys.argv[1:])
    if destination.exists():
        raise FileExistsError(destination)
    with TemporaryDirectory(dir=destination.parent) as temporary:
        staged = Path(temporary) / 'carrier'
        build(inputs, reference_path, staged)
        staged.rename(destination)
