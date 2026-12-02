"""Prepare bound relaxation checkpoints and evaluate the archived molecular control."""

import argparse
import json
import os
import runpy
from hashlib import file_digest, sha256
from pathlib import Path
from tempfile import TemporaryDirectory

import molsysmt as msm
import numpy as np
import openmm as mm
from openmm import unit

from bindingmt.free_energy import validate_mm_gbsa_preparation

HERE = Path(__file__).resolve().parent
SPEC = json.loads((HERE / 'prescription.json').read_bytes())
ORACLE = runpy.run_path(
    str(HERE.parent / 'free_energy_lysozyme_cuda_2026-12-02' / 'compare_platform.py')
)
ROLES = ('complex', 'receptor', 'ligand')
PUW = msm.pyunitwizard


def digest(path):
    with path.open('rb') as stream:
        return file_digest(stream, 'sha256').hexdigest()


def save_json(path, record):
    with path.open('x') as stream:
        stream.write(json.dumps(record, indent=2, allow_nan=False) + '\n')


def models(base):
    return {role: base / f'{role}.prmtop' for role in ROLES}


def xyz(system, index=0, selection='all'):
    return msm.get(
        system,
        element='atom',
        selection=selection,
        structure_indices=[index],
        coordinates=True,
    )


def coordinate_digest(coordinates):
    values = np.asarray(PUW.get_value(coordinates, to_unit='nm'), dtype='<f8')
    if values.shape != (1, 2621, 3) or not np.isfinite(values).all():
        raise ValueError('Expected finite coordinates for the complete bound complex.')
    return sha256(values.tobytes(order='C')).hexdigest()


def make_context(topology, platform):
    # The frozen independent AMBER recipe supplies a parameterized validation model.
    engine = mm.Platform.getPlatformByName(platform)
    if platform == 'CUDA':
        if not os.environ.get('CUDA_VISIBLE_DEVICES'):
            raise ValueError('Select a physical GPU before starting the process.')
        for key, value in {
            'Precision': 'double',
            'DeviceIndex': '0',
            'UseBlockingSync': 'true',
        }.items():
            engine.setPropertyDefaultValue(key, value)
    context = msm.convert(
        ORACLE['build_reference_model'](topology),
        to_form='openmm.Context',
        platform=platform,
        integrator=mm.VerletIntegrator(0.001 * unit.picosecond),
    )
    if context.getPlatform().getName() != platform or (
        platform == 'CUDA' and engine.getPropertyValue(context, 'Precision') != 'double'
    ):
        raise ValueError('Unexpected platform or precision for the supplied model.')
    return context


def prepare(base, output):
    parent = base / 'carrier.h5msm'
    manifest = json.loads((base / 'preparation.json').read_bytes())
    if digest(parent) != SPEC['parent_carrier_sha256']:
        raise ValueError('The input carrier differs from the registered bound frame.')
    for role, name in (
        ('chemical_state', 'chemistry.json'),
        ('model', 'reference.json'),
        ('parameterization', 'parameterization.json'),
    ):
        if manifest['evidence_refs'][role] != {
            'id': name,
            'sha256': digest(base / name),
        }:
            raise ValueError(f'Unexpected evidence for {name}.')
    validate_mm_gbsa_preparation(
        parent,
        topologies=models(base),
        preparation=manifest,
        structure_indices=[0],
        experimental=True,
    )
    original = msm.h5msm.read(str(parent))
    ensemble = msm.copy(original)
    context = make_context(models(base)['complex'], 'CUDA')
    positions = xyz(original)
    msm.set(context, element='atom', coordinates=positions)
    frames = [
        {
            'structure_index': 0,
            'cumulative_iterations': 0,
            'coordinates_nm_f64le_sha256': coordinate_digest(positions),
        }
    ]
    completed = 0
    for index, budget in enumerate(SPEC['successive_iteration_budgets'], start=1):
        report = msm.molecular_mechanics.potential_energy_minimization(
            context,
            method='L-BFGS',
            in_place=True,
            max_iterations=budget,
            force_tolerance=PUW.quantity(
                SPEC['force_tolerance_kJ_per_mol_nm'], 'kJ/(mol*nm)'
            ),
            return_report=True,
        )['report']
        completed += report['iterations']
        positions = xyz(context)
        frame = msm.copy(original)
        msm.set(frame, element='atom', coordinates=positions)
        msm.append_structures(ensemble, frame, in_place=True, attribute_policy='strict')
        frames.append(
            {
                'structure_index': index,
                'cumulative_iterations': completed,
                'budget': budget,
                'iterations': report['iterations'],
                'stop_reason': report['stop_reason'],
                'converged': report['converged'],
                'force_measure': report['force_measure'],
                'force_rms_kJ_per_mol_nm': PUW.get_value(
                    report['force_rms'], to_unit='kJ/(mol*nm)', value_type=float
                ),
                'coordinates_nm_f64le_sha256': coordinate_digest(positions),
            }
        )
    carrier = output / 'series.h5msm'
    msm.h5msm.write(ensemble, str(carrier), format_version='1.0')
    reopened = msm.h5msm.read(str(carrier))
    assert msm.get(
        reopened, n_atoms=True, n_structures=True, n_chemical_states=True
    ) == [2621, 4, 1]
    assert list(msm.get(reopened, structure_chemical_state_index=True)) == [0] * len(
        frames
    )
    hashes = [
        coordinate_digest(xyz(reopened, frame['structure_index'])) for frame in frames
    ]
    assert hashes == [frame['coordinates_nm_f64le_sha256'] for frame in frames] and len(
        set(hashes)
    ) == len(frames)
    state = output / 'relaxation.json'
    save_json(
        state,
        {
            'population': SPEC['case'],
            'parent_carrier_sha256': digest(parent),
            'carrier_sha256': digest(carrier),
            'parent_preparation_sha256': digest(base / 'preparation.json'),
            'parent_chemical_state_evidence': manifest['evidence_refs'][
                'chemical_state'
            ],
            'topology_sha256': {r: manifest['input_sha256'][r] for r in ROLES},
            'chemical_state_index': 0,
            'platform': 'CUDA',
            'precision': 'double',
            'openmm': mm.version.full_version,
            'molsysmt': msm.__version__,
            'method': SPEC['geometry_producer'],
            'frames': frames,
        },
    )
    manifest['input_sha256']['carrier'] = digest(carrier)
    manifest['evidence_refs']['chemical_state'] = {
        'id': state.name,
        'sha256': digest(state),
    }
    save_json(output / 'preparation.json', manifest)
    validate_mm_gbsa_preparation(
        carrier,
        topologies=models(base),
        preparation=manifest,
        structure_indices=SPEC['requested_order'],
        experimental=True,
    )


def evaluate(base, series, platform, output):
    manifest = json.loads((series / 'preparation.json').read_bytes())
    admission = validate_mm_gbsa_preparation(
        series / 'series.h5msm',
        topologies=models(base),
        preparation=manifest,
        structure_indices=SPEC['requested_order'],
        experimental=True,
    )
    carrier = msm.h5msm.read(str(series / 'series.h5msm'))
    contexts = {
        role: make_context(topology, platform)
        for role, topology in models(base).items()
    }
    positions = {
        i: {
            r: xyz(carrier, i, axis)
            for r, axis in admission['carrier_atom_indices'].items()
        }
        for i in SPEC['requested_order']
    }
    rows = {i: ORACLE['evaluate'](contexts, frame) for i, frame in positions.items()}
    # Reuse each context for the independent polar-GB comparison after the full ACE evaluation.
    for role, context in contexts.items():
        (gb,) = (
            f for f in context.getSystem().getForces() if isinstance(f, mm.GBSAOBCForce)
        )
        gb.setSurfaceAreaEnergy(0.0 * unit.kilojoule_per_mole / unit.nanometer**2)
        context.reinitialize()
        for index, frame in positions.items():
            msm.set(context, element='atom', coordinates=frame[role])
            terms = msm.molecular_mechanics.get_potential_energy(
                context, decomposition=True
            )
            rows[index][role]['polar_gb'] = ORACLE['kj'](terms['GBSAOBCForce'])
            rows[index][role]['ace'] = (
                rows[index][role]['gbsa'] - rows[index][role]['polar_gb']
            )
    save_json(
        output,
        {
            'platform': platform,
            'precision': 'double' if platform == 'CUDA' else 'Reference',
            'openmm': mm.version.full_version,
            'molsysmt': msm.__version__,
            'unit': 'kJ/mol',
            'carrier_sha256': digest(series / 'series.h5msm'),
            'preparation_sha256': digest(series / 'preparation.json'),
            'topology_sha256': {r: manifest['input_sha256'][r] for r in ROLES},
            'structures': [
                {'structure_index': i, 'chemical_state_index': 0, 'roles': roles}
                for i, roles in rows.items()
            ],
        },
    )


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    create = sub.add_parser('prepare')
    create.add_argument('base', type=Path)
    create.add_argument('series', type=Path)
    run = sub.add_parser('evaluate')
    run.add_argument('base', type=Path)
    run.add_argument('series', type=Path)
    run.add_argument('platform', choices=['CUDA', 'Reference'])
    run.add_argument('output', type=Path)
    args = parser.parse_args()
    if args.command == 'prepare':
        if args.series.exists():
            raise FileExistsError(args.series)
        with TemporaryDirectory(dir=args.series.parent) as tmp:
            stage = Path(tmp) / 'series'
            stage.mkdir()
            prepare(args.base, stage)
            stage.rename(args.series)
    else:
        evaluate(args.base, args.series, args.platform, args.output)
