"""Regenerate the portable two-particle receiving inputs in a new directory."""

import io
import json
import runpy
import sys
from contextlib import redirect_stdout
from hashlib import sha256
from pathlib import Path

import molsysmt as msm
import numpy as np
import openmm
from molsysmt.native import MolSys, Structures


def build(destination):
    original = Path(__file__).resolve().parent.parent / 'free_energy_openmm_2026-12-01'
    receipt_path = original / 'receipt.json'
    receipt = json.loads(receipt_path.read_text())['synthetic']
    producer = original / 'openmm_gbsa_probe.py'
    assert sha256(producer.read_bytes()).hexdigest() == receipt['producer_sha256']
    with redirect_stdout(io.StringIO()):
        systems = runpy.run_path(str(producer))['systems']
    destination.mkdir(exist_ok=False)
    digests = {}
    for role, system in systems.items():
        data = openmm.XmlSerializer.serialize(system).encode()
        digests[role] = sha256(data).hexdigest()
        assert digests[role] == receipt['systems_sha256'][role]
        (destination / f'{role}.xml').write_bytes(data)

    # Carrier order is ligand, receptor. The original evaluator used receptor, ligand.
    xyz = np.zeros((len(receipt['frames']), 2, 3))
    xyz[:, 0, 0] = [frame['separation_nm'] for frame in receipt['frames']]
    carrier = MolSys(n_atoms=2)
    carrier.structures = Structures(coordinates=msm.pyunitwizard.quantity(xyz, 'nm'))
    msm.set(carrier, element='atom', atom_name=['L', 'R'])
    msm.set(carrier, structure_chemical_state_index=[0] * len(xyz))
    path = destination / 'carrier.h5msm'
    msm.h5msm.write(carrier, path, format_version='1.0')
    digests['carrier'] = sha256(path.read_bytes()).hexdigest()

    def atom_map(forward, inverse):
        return {
            'schema': 'molsysmt.atom_map@1',
            'n_source_atoms': len(forward),
            'n_output_atoms': len(inverse),
            'source_to_output_atom_indices': forward,
            'output_to_source_atom_indices': inverse,
        }

    manifest = {
        'format': 'bindingmt.mm_gbsa_preparation',
        'format_version': '0.1',
        'endpoint_profile': 'bindingmt.mm_gbsa.obc2_ace@1',
        'model_format': 'openmm_system_xml',
        'input_sha256': digests,
        'chemical_state_index': 0,
        'atom_maps': {
            'complex': atom_map([1, 0], [1, 0]),
            'receptor': atom_map([0, -1], [0]),
            'ligand': atom_map([-1, 0], [1]),
        },
        'evidence_refs': {
            'chemical_state': {
                'id': 'carrier.h5msm#state-0',
                'sha256': digests['carrier'],
            },
            'parameterization': {
                'id': 'openmm_gbsa_probe.py',
                'sha256': receipt['producer_sha256'],
            },
            'model': {
                'id': 'receipt.json#synthetic',
                'sha256': sha256(receipt_path.read_bytes()).hexdigest(),
            },
        },
    }
    (destination / 'preparation.json').write_text(json.dumps(manifest, indent=2) + '\n')


if __name__ == '__main__':
    build(Path(sys.argv[1]))
