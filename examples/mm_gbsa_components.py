"""Reproduce a reported MM/GBSA control and save its detached endpoint JSON."""

import json
import sys
from hashlib import sha256
from pathlib import Path

from bindingmt.free_energy import MMGBSAResult, validate_mm_gbsa_preparation


def main(output):
    data = Path(__file__).resolve().parents[1] / 'devguide/validation/data'
    inputs = data / 'free_energy_reported_2026-12-02/inputs'
    preparation = json.loads((inputs / 'preparation.json').read_text())
    topologies = {
        role: inputs / f'{role}.xml' for role in ('complex', 'receptor', 'ligand')
    }
    structures = [2, 1, 0]
    validate_mm_gbsa_preparation(
        inputs / 'carrier.h5msm',
        topologies=topologies,
        preparation=preparation,
        structure_indices=structures,
        experimental=True,
    )

    source = (data / 'free_energy_openmm_2026-12-01/receipt.json').read_bytes()
    ref = preparation['evidence_refs']['model']
    if sha256(source).hexdigest() != ref['sha256']:
        raise ValueError(
            'The original energy report differs from the registered digest.'
        )
    report = json.loads(source)['synthetic']
    for role, digest in report['systems_sha256'].items():
        if digest != preparation['input_sha256'][role]:
            raise ValueError(f'The energy report refers to a different {role} model.')
    frames = []
    for index in structures:
        measured = report['frames'][index]['system_energies_kj_per_mol']
        frames.append(
            {
                'structure_index': index,
                'chemical_state_index': 0,
                'systems': {
                    role: {'unit': 'kJ/mol', **values}
                    for role, values in measured.items()
                },
            }
        )
    endpoint = MMGBSAResult.from_components(
        preparation,
        structure_indices=structures,
        frames=frames,
        population=report['fixture'],
        evaluator={
            'name': 'OpenMM',
            'version': report['openmm'],
            'platform': report['platform'],
            'energy_ref': ref,
        },
        experimental=True,
    )
    endpoint.save(output)
    reopened = MMGBSAResult.read(output, experimental=True)
    print(json.dumps(reopened.to_dict()['summary'], indent=2))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
