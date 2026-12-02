"""Receive the bound p-xylene reference components and save a portable BindingMT result."""

import json
import sys
from hashlib import sha256
from pathlib import Path

from bindingmt.free_energy import MMGBSAResult, validate_mm_gbsa_preparation


def main(inputs, output):
    preparation = json.loads((inputs / 'preparation.json').read_text())
    evidence = {}
    for role, name in (
        ('chemical_state', 'chemistry.json'),
        ('parameterization', 'parameterization.json'),
        ('model', 'reference.json'),
    ):
        ref = preparation['evidence_refs'][role]
        raw = (inputs / name).read_bytes()
        if ref != {'id': name, 'sha256': sha256(raw).hexdigest()}:
            raise ValueError(f'The {role} evidence differs from the preparation.')
        evidence[role] = json.loads(raw)
    reference = evidence['model']
    roles = ('complex', 'receptor', 'ligand')
    topologies = {r: inputs / f'{r}.prmtop' for r in roles}
    for role in roles:
        coordinates = (inputs / f'{role}.inpcrd').read_bytes()
        if sha256(coordinates).hexdigest() != reference['coordinates_sha256'][role]:
            raise ValueError(f'The {role} coordinates differ from the bound frame.')
    hashes = {r: preparation['input_sha256'][r] for r in roles}
    if not (
        hashes
        == reference['topology_sha256']
        == evidence['parameterization']['topology_sha256']
        == evidence['chemical_state']['source_topologies_sha256']
    ):
        raise ValueError('The reports refer to different AMBER models.')
    state = preparation['chemical_state_index']
    frame = reference['structure_index']
    if (
        evidence['chemical_state']['state_index'] != state
        or evidence['chemical_state']['structure_index'] != frame
        or evidence['chemical_state']['carrier_sha256']
        != preparation['input_sha256']['carrier']
        or evidence['parameterization']['coordinates_sha256']
        != reference['coordinates_sha256']
    ):
        raise ValueError(
            'The reports refer to different bound coordinates or chemical states.'
        )
    validate_mm_gbsa_preparation(
        inputs / 'carrier.h5msm',
        topologies=topologies,
        preparation=preparation,
        structure_indices=[frame],
        experimental=True,
    )
    systems = {}
    for role in roles:
        values = reference['roles'][role]
        systems[role] = {
            'unit': reference['unit'],
            'mm': values['mm'],
            'gbsa': values['gbsa'],
            'total': values['total'],
        }
    result = MMGBSAResult.from_components(
        preparation,
        structure_indices=[frame],
        population=reference['case'],
        frames=[
            {
                'structure_index': frame,
                'chemical_state_index': state,
                'systems': systems,
            }
        ],
        evaluator={
            'name': 'OpenMM',
            'version': reference['openmm'],
            'platform': reference['platform'],
            'energy_ref': preparation['evidence_refs']['model'],
        },
        experimental=True,
    )
    result.save(output)
    return MMGBSAResult.read(output, experimental=True)


if __name__ == '__main__':
    endpoint = main(*(Path(arg) for arg in sys.argv[1:]))
    print(json.dumps(endpoint.to_dict()['summary'], indent=2))
