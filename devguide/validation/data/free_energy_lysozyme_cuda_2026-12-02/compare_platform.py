"""Measure and compare OpenMM platforms on the frozen one-frame p-xylene control."""

import argparse
import json
import os
from hashlib import sha256
from math import fsum
from pathlib import Path
from statistics import median
from time import perf_counter

import molsysmt as msm
import openmm as mm
from openmm import app, unit

from bindingmt.free_energy import validate_mm_gbsa_preparation

REFERENCE_DIR = Path(__file__).resolve().parent.parent / (
    'free_energy_lysozyme_positive_2026-12-02'
)
ROLES = ('complex', 'receptor', 'ligand')


def kj(value):
    return msm.pyunitwizard.get_value(value, to_unit='kJ/mol', value_type=float)


def build_reference_model(path):
    # The external AMBER reference supplies the models for this platform check.
    model = app.AmberPrmtopFile(str(path)).createSystem(
        nonbondedMethod=app.NoCutoff,
        constraints=None,
        rigidWater=False,
        implicitSolvent=app.OBC2,
        implicitSolventKappa=0.0 / unit.nanometer,
        sasaMethod='ACE',
        soluteDielectric=1.0,
        solventDielectric=78.5,
        removeCMMotion=False,
    )
    for index, force in enumerate(model.getForces()):
        force.setForceGroup(index)
    return model


def evaluate(contexts, positions):
    rows = {}
    for role, context in contexts.items():
        msm.set(context, element='atom', coordinates=positions[role])
        terms = msm.molecular_mechanics.get_potential_energy(
            context, decomposition=True
        )
        gbsa = terms.pop('GBSAOBCForce')
        rows[role] = {
            'mm': fsum(kj(term) for term in terms.values()),
            'gbsa': kj(gbsa),
            'total': kj(msm.molecular_mechanics.get_potential_energy(context)),
        }
    return rows


def compare(inputs, profile):
    ref_bytes = (REFERENCE_DIR / 'reference.json').read_bytes()
    reference = json.loads(ref_bytes)
    spec = json.loads((REFERENCE_DIR / 'prescription.json').read_bytes())
    preparation = json.loads((inputs / 'preparation.json').read_bytes())
    if sha256(ref_bytes).hexdigest() != preparation['evidence_refs']['model']['sha256']:
        raise ValueError('The preparation identifies a different numerical reference.')
    topologies = {role: inputs / f'{role}.prmtop' for role in ROLES}
    carrier = inputs / 'carrier.h5msm'
    admission = validate_mm_gbsa_preparation(
        carrier,
        topologies=topologies,
        preparation=preparation,
        structure_indices=[0],
        experimental=True,
    )
    molecular_system = msm.h5msm.read(str(carrier))
    positions = {
        role: msm.get(
            molecular_system,
            element='atom',
            selection=indices,
            structure_indices=[0],
            coordinates=True,
        )
        for role, indices in admission['carrier_atom_indices'].items()
    }
    name, _, precision = profile.partition('-')
    platform = mm.Platform.getPlatformByName(name)
    settings = {}
    if name == 'CUDA':
        if not os.environ.get('CUDA_VISIBLE_DEVICES'):
            raise ValueError('Select the physical GPU with CUDA_VISIBLE_DEVICES.')
        settings = {
            'Precision': precision,
            'DeviceIndex': '0',
            'UseBlockingSync': 'true',
        }
    elif name == 'CPU':
        settings = {'Threads': '1'}
    # Each invocation owns its process. MolSysMT constructs the actual contexts.
    for key, value in settings.items():
        platform.setPropertyDefaultValue(key, value)

    start = perf_counter()
    contexts = {
        role: msm.convert(
            build_reference_model(path),
            to_form='openmm.Context',
            platform=name,
            integrator=mm.VerletIntegrator(0.001 * unit.picosecond),
        )
        for role, path in topologies.items()
    }
    setup = perf_counter() - start
    actual = {}
    for role, context in contexts.items():
        if context.getPlatform().getName() != name:
            raise ValueError(f'{role} used a different OpenMM platform.')
        info = {key: platform.getPropertyValue(context, key) for key in settings}
        if info != settings:
            raise ValueError(f'Unexpected {role} platform properties: {info}')
        if name == 'CUDA':
            info['DeviceName'] = platform.getPropertyValue(context, 'DeviceName')
        actual[role] = info

    start = perf_counter()
    rows = evaluate(contexts, positions)
    first = perf_counter() - start
    warm, variation = [], 0.0
    for _ in range(5):
        start = perf_counter()
        repeat = evaluate(contexts, positions)
        warm.append(perf_counter() - start)
        variation = max(
            variation,
            max(
                abs(repeat[r][term] - value)
                for r in ROLES
                for term, value in rows[r].items()
            ),
        )
    # Isolate the polar contribution after timing the complete endpoint queries.
    for role, context in contexts.items():
        (gb,) = (
            f for f in context.getSystem().getForces() if isinstance(f, mm.GBSAOBCForce)
        )
        gb.setSurfaceAreaEnergy(0.0 * unit.kilojoule_per_mole / unit.nanometer**2)
        context.reinitialize()
        msm.set(context, element='atom', coordinates=positions[role])
        terms = msm.molecular_mechanics.get_potential_energy(
            context, decomposition=True
        )
        rows[role]['polar_gb'] = kj(terms['GBSAOBCForce'])
        rows[role]['ace'] = rows[role]['gbsa'] - rows[role]['polar_gb']

    delta = {
        t: fsum((rows['complex'][t], -rows['receptor'][t], -rows['ligand'][t]))
        for t in rows['complex']
    }
    role_error = {
        r: {t: v - reference['roles'][r][t] for t, v in rows[r].items()} for r in ROLES
    }
    delta_error = {t: v - reference['difference'][t] for t, v in delta.items()}
    pair_error = delta['mm'] - reference['independent_cross_pairs']['mm']
    tolerance = spec['absolute_tolerances_kJ_per_mol']
    passed = {
        'role_terms': all(
            abs(v) <= tolerance['openmm_reference_replay_role']
            for terms in role_error.values()
            for v in terms.values()
        ),
        'endpoint_terms': all(
            abs(v) <= tolerance['openmm_reference_replay_difference']
            for v in delta_error.values()
        ),
        'independent_pairs': abs(pair_error) <= tolerance['cross_pair_sum_delta_mm'],
    }
    return {
        'reference_sha256': sha256(ref_bytes).hexdigest(),
        'profile': profile,
        'openmm': mm.version.full_version,
        'molsysmt': msm.__version__,
        'properties_by_role': actual,
        'structure_index': 0,
        'chemical_state_index': 0,
        'unit': 'kJ/mol',
        'roles': rows,
        'difference': delta,
        'errors_against_reference': {'roles': role_error, 'difference': delta_error},
        'mm_minus_independent_pairs': pair_error,
        'strict_checks': passed,
        'largest_warm_repeat_difference': variation,
        'seconds': {
            'model_and_context_setup': setup,
            'first_evaluation': first,
            'warm_evaluations': warm,
            'median_warm_evaluation': median(warm),
        },
    }


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('inputs', type=Path, help='Extracted matched p-xylene ZIP')
    parser.add_argument(
        'profile', choices=('Reference', 'CPU', 'CUDA-double', 'CUDA-mixed')
    )
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    with msm.pyunitwizard.context(
        default_form='pint',
        default_parser='pint',
        standard_units=['nm', 'ps', 'kJ/mol'],
    ):
        result = compare(args.inputs, args.profile)
    with args.output.open('x') as stream:
        stream.write(json.dumps(result, indent=2, allow_nan=False) + '\n')
    print(
        args.profile,
        result['strict_checks'],
        result['seconds']['median_warm_evaluation'],
    )
    raise SystemExit(0 if all(result['strict_checks'].values()) else 1)
