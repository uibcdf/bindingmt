"""Receive four fixed-state p-xylene checkpoints using the public BindingMT API."""

import argparse
import json
from hashlib import file_digest
from pathlib import Path

from bindingmt.free_energy import MMGBSAResult, validate_mm_gbsa_preparation


def digest(path):
    with path.open('rb') as stream:
        return file_digest(stream, 'sha256').hexdigest()


def receive(base, series, output):
    manifest_path = series / 'preparation.json'
    manifest = json.loads(manifest_path.read_bytes())
    evidence = {
        'chemical_state': series / 'relaxation.json',
        'model': base / 'reference.json',
        'parameterization': base / 'parameterization.json',
    }
    for role, path in evidence.items():
        if manifest['evidence_refs'][role] != {'id': path.name, 'sha256': digest(path)}:
            raise ValueError(f'The {role} evidence differs from the preparation.')
    history = json.loads((series / 'relaxation.json').read_bytes())
    energy_path = series / 'cuda.json'
    measured = json.loads(energy_path.read_bytes())
    qualification = json.loads((series / 'comparison.json').read_bytes())
    roles = ('complex', 'receptor', 'ligand')
    model_hashes = {r: manifest['input_sha256'][r] for r in roles}
    if not (
        measured['preparation_sha256'] == digest(manifest_path)
        and measured['carrier_sha256']
        == manifest['input_sha256']['carrier']
        == history['carrier_sha256']
        == qualification['series_sha256']
        and qualification['passed'] is True
        and digest(energy_path) == qualification['energy_files_sha256']['CUDA']
        and measured['topology_sha256'] == model_hashes == history['topology_sha256']
        and history['parent_preparation_sha256'] == digest(base / 'preparation.json')
        and measured['platform'] == 'CUDA'
        and measured['precision'] == 'double'
    ):
        raise ValueError(
            'The measurements and relaxation record identify different inputs or evaluators.'
        )
    indices = [row['structure_index'] for row in measured['structures']]
    expected = [frame['structure_index'] for frame in history['frames']]
    if sorted(indices) != sorted(expected):
        raise ValueError('The measured rows must cover every recorded structure once.')
    if indices != [row['structure_index'] for row in qualification['frames']]:
        raise ValueError('The measured rows are out of the qualified structure order.')
    validate_mm_gbsa_preparation(
        series / 'series.h5msm',
        topologies={r: base / f'{r}.prmtop' for r in roles},
        preparation=manifest,
        structure_indices=indices,
        experimental=True,
    )
    frames = []
    for row in measured['structures']:
        systems = {
            r: {
                'unit': measured['unit'],
                **{t: row['roles'][r][t] for t in ('mm', 'gbsa', 'total')},
            }
            for r in roles
        }
        frames.append(
            {
                'structure_index': row['structure_index'],
                'chemical_state_index': row['chemical_state_index'],
                'systems': systems,
            }
        )
    result = MMGBSAResult.from_components(
        manifest,
        structure_indices=indices,
        frames=frames,
        population=history['population'],
        evaluator={
            'name': 'MolSysMT / OpenMM',
            'version': f'{measured["molsysmt"]} / {measured["openmm"]}',
            'platform': 'CUDA (double)',
            'energy_ref': {'id': energy_path.name, 'sha256': digest(energy_path)},
        },
        experimental=True,
    )
    result.save(output)
    return MMGBSAResult.read(output, experimental=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path, help='Extracted matched p-xylene inputs')
    parser.add_argument('series', type=Path, help='Extracted relaxation package')
    parser.add_argument('output', type=Path, help='New BindingMT result file')
    args = parser.parse_args()
    received = receive(args.base, args.series, args.output)
    print(json.dumps(received.to_dict()['summary'], indent=2))
