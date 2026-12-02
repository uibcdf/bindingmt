"""Recompute the archived MM/GBSA control with the public MolSysMT AMBER importer."""

import argparse
import json
from hashlib import file_digest
from math import fsum
from pathlib import Path
from tempfile import TemporaryDirectory

import molsysmt as msm
import numpy as np

from bindingmt.free_energy import MMGBSAResult, validate_mm_gbsa_preparation

ROLES = ('complex', 'receptor', 'ligand')
TERMS = ('mm', 'gbsa', 'total')
ENERGY_UNIT = 'kJ/mol'
PLATFORM = 'Reference'
REFERENCE_ROLE_LIMIT = 1e-6


def digest(path):
    with path.open('rb') as stream:
        return file_digest(stream, 'sha256').hexdigest()


def read_json(path):
    return json.loads(path.read_bytes())


def write_json(path, record):
    with path.open('x') as stream:
        stream.write(json.dumps(record, indent=2, allow_nan=False) + '\n')


def energy_value(quantity):
    return float(msm.pyunitwizard.get_value(quantity, to_unit=ENERGY_UNIT))


def evaluate_role(carrier, topology, atom_map, order, state):
    imported = msm.molecular_mechanics.import_amber_model(
        carrier, topology, atom_map, structure_indices=order
    )
    report = imported['report']
    if (
        report['schema'] != 'molsysmt.amber_obc2_ace_model@1'
        or report['structure_indices'] != order
        or report['chemical_state_index'] != state
        or report['topology_sha256'] != digest(topology)
        or any(
            not np.array_equal(atom_map[key], imported['atom_map'][key])
            for key in (
                'output_to_source_atom_indices',
                'source_to_output_atom_indices',
            )
        )
    ):
        raise ValueError(
            f'MolSysMT returned an unexpected scope or map for {topology}.'
        )
    names = {force['index']: force['name'] for force in report['forces']}
    if len(set(names.values())) != len(names):
        raise ValueError('This control requires uniquely named forces.')
    context = msm.convert(
        imported['system'], to_form='openmm.Context', platform=PLATFORM
    )
    rows = []
    for index in order:
        coordinates = msm.get(
            carrier,
            element='atom',
            selection=imported['atom_map']['output_to_source_atom_indices'],
            structure_indices=[index],
            coordinates=True,
        )
        msm.set(context, element='atom', coordinates=coordinates)
        energies = msm.molecular_mechanics.get_potential_energy(
            context, decomposition=True
        )
        rows.append(
            {
                'unit': ENERGY_UNIT,
                'mm': fsum(
                    energy_value(energies[names[i]]) for i in report['mm_groups']
                ),
                'gbsa': energy_value(energies[names[report['gbsa_group']]]),
                'total': energy_value(
                    msm.molecular_mechanics.get_potential_energy(context)
                ),
            }
        )
    return rows, report


def check_permuted_axis(carrier, topologies, role_maps, frame):
    count = msm.get(carrier, n_atoms=True)
    permuted = msm.permute_atoms(carrier, range(count - 1, -1, -1), return_report=True)
    remapped_carrier = permuted['molecular_system']
    report = permuted['report']
    undo = {
        'schema': 'molsysmt.atom_map@1',
        'n_source_atoms': count,
        'n_output_atoms': count,
        'source_to_output_atom_indices': report['output_to_source_atom_indices'],
        'output_to_source_atom_indices': report['source_to_output_atom_indices'],
    }
    order = [frame['structure_index']]
    try:
        msm.molecular_mechanics.import_amber_model(
            remapped_carrier,
            topologies['complex'],
            role_maps['complex'],
            structure_indices=order,
        )
    except msm.StructuralInconsistencyError:
        pass
    else:
        raise AssertionError(
            'AMBER import accepted a stale map after carrier reversal.'
        )
    errors = {}
    for role in ROLES:
        corrected = msm.element.atom.compose_atom_maps([undo, role_maps[role]])
        (row,), _ = evaluate_role(
            remapped_carrier,
            topologies[role],
            corrected,
            order,
            frame['chemical_state_index'],
        )
        errors[role] = max(abs(row[t] - frame['systems'][role][t]) for t in TERMS)
    if max(errors.values()) > REFERENCE_ROLE_LIMIT:
        raise ValueError(f'Carrier reversal changed the role energies by {errors}.')
    return {
        'structure_index': order[0],
        'role_errors': errors,
        'stale_map_rejected': True,
    }


def replay(base, series, output):
    archived = MMGBSAResult.read(series / 'endpoint.json', experimental=True).to_dict()
    reference = read_json(series / 'reference-frames.json')
    manifest_path = series / 'preparation.json'
    preparation = read_json(manifest_path)
    carrier_path = series / 'series.h5msm'
    topologies = {role: base / f'{role}.prmtop' for role in ROLES}
    order = archived['structure_indices']
    admitted = validate_mm_gbsa_preparation(
        carrier_path,
        topologies=topologies,
        preparation=preparation,
        structure_indices=order,
        experimental=True,
    )
    if (
        reference['platform'] != PLATFORM
        or reference['unit'] != ENERGY_UNIT
        or reference['preparation_sha256'] != digest(manifest_path)
        or reference['carrier_sha256'] != preparation['input_sha256']['carrier']
        or reference['topology_sha256']
        != {role: preparation['input_sha256'][role] for role in ROLES}
        or [row['structure_index'] for row in reference['structures']] != order
        or archived['preparation_sha256'] != admitted['preparation_sha256']
    ):
        raise ValueError(
            'The archived controls identify different inputs or structure order.'
        )
    state = admitted['chemical_state_index']
    carrier = msm.h5msm.read(str(carrier_path))
    frames = [
        {'structure_index': i, 'chemical_state_index': state, 'systems': {}}
        for i in order
    ]
    models, role_maps = {}, {}
    for role in ROLES:
        maps = preparation['atom_maps']
        chain = (
            [maps['complex']] if role == 'complex' else [maps['complex'], maps[role]]
        )
        role_maps[role] = msm.element.atom.compose_atom_maps(chain)
        rows, models[role] = evaluate_role(
            carrier, topologies[role], role_maps[role], order, state
        )
        for frame, row in zip(frames, rows, strict=True):
            frame['systems'][role] = row
    opens = {model['software']['openmm'] for model in models.values()}
    (openmm_version,) = opens
    reference_error = max(
        abs(frame['systems'][role][term] - expected['roles'][role][term])
        for frame, expected in zip(frames, reference['structures'], strict=True)
        for role in ROLES
        for term in TERMS
    )
    if reference_error > REFERENCE_ROLE_LIMIT:
        raise ValueError(f'Reference role mismatch of {reference_error:.9g} kJ/mol.')
    permutation = check_permuted_axis(carrier, topologies, role_maps, frames[0])
    output.mkdir()
    energies = output / 'imported-energies.json'
    write_json(energies, {'models': models, 'frames': frames})
    result = MMGBSAResult.from_components(
        preparation,
        structure_indices=order,
        frames=frames,
        evaluator={
            'name': 'MolSysMT / OpenMM',
            'version': f'{msm.__version__} / {openmm_version}',
            'platform': PLATFORM,
            'energy_ref': {'id': energies.name, 'sha256': digest(energies)},
        },
        population=archived['population'],
        experimental=True,
    )
    comparison = read_json(series / 'comparison.json')
    cuda_limit = read_json(Path(__file__).with_name('prescription.json'))['checks'][
        'cuda_vs_reference_each_signed_MM_GBSA_total_abs_kJ_per_mol'
    ]
    cuda_error = max(
        abs(frame['difference'][term] - frozen['difference'][term])
        for frame, frozen in zip(
            result.to_dict()['frames'], archived['frames'], strict=True
        )
        for term in TERMS
    )
    if (
        not comparison['passed']
        or comparison['energy_files_sha256']['CUDA']
        != archived['evaluator']['energy_ref']['sha256']
        or cuda_error > cuda_limit
    ):
        raise ValueError(
            f'CUDA comparison failed with an error of {cuda_error:.9g} kJ/mol.'
        )
    endpoint = output / 'endpoint.json'
    result.save(endpoint)
    reopened = MMGBSAResult.read(endpoint, experimental=True)
    if reopened.to_dict() != result.to_dict():
        raise ValueError('BindingMT readback changed the saved record.')
    reopened.verify_inputs(carrier_path, topologies=topologies)
    write_json(
        output / 'comparison.json',
        {
            'platform': PLATFORM,
            'unit': ENERGY_UNIT,
            'structure_indices': order,
            'max_abs_reference_role_error': reference_error,
            'reference_role_limit': REFERENCE_ROLE_LIMIT,
            'max_abs_cuda_signed_error': cuda_error,
            'cuda_signed_limit': cuda_limit,
            'reversed_carrier_axis': permutation,
            'endpoint_record_id': reopened.to_dict()['record_id'],
            'endpoint_sha256': digest(endpoint),
            'energy_sha256': digest(energies),
        },
    )


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('base', 'series', 'output'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)
    with TemporaryDirectory(dir=args.output.parent) as stage:
        candidate = Path(stage) / 'result'
        replay(args.base, args.series, candidate)
        candidate.rename(args.output)
    print((args.output / 'comparison.json').read_text(), end='')
