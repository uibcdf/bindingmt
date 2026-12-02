"""Check the three-system energy arithmetic on a two-particle OpenMM fixture."""

import json
from hashlib import sha256
from math import isclose, pi
from pathlib import Path
from sys import version

import openmm as mm
import pyunitwizard as puw
from openmm import unit

COULOMB_CONSTANT = 138.93545764438198


def build_system(particles):
    system = mm.System()
    mechanics = mm.NonbondedForce()
    mechanics.setNonbondedMethod(mm.NonbondedForce.NoCutoff)
    mechanics.setForceGroup(0)
    solvation = mm.GBSAOBCForce()
    solvation.setNonbondedMethod(mm.GBSAOBCForce.NoCutoff)
    solvation.setSoluteDielectric(1.0)
    solvation.setSolventDielectric(78.5)
    solvation.setSurfaceAreaEnergy(
        2.25936 * unit.kilojoule_per_mole / unit.nanometer**2
    )
    solvation.setForceGroup(1)
    for charge, gb_radius, gb_scale in particles:
        system.addParticle(12.0)
        mechanics.addParticle(charge, 0.30, 0.50)
        solvation.addParticle(charge, gb_radius, gb_scale)
    system.addForce(mechanics)
    system.addForce(solvation)
    return system


def evaluate(context, coordinates):
    context.setPositions(
        puw.convert(
            puw.quantity(coordinates, 'nm'), to_unit='nm', to_form='openmm.unit'
        )
    )
    energies = {}
    for name, groups in (('mm', {0}), ('gbsa', {1}), ('total', {0, 1})):
        energy = context.getState(energy=True, groups=groups).getPotentialEnergy()
        energies[name] = puw.get_value(energy, to_unit='kJ/mol', value_type=float)
    assert isclose(
        energies['total'], energies['mm'] + energies['gbsa'], rel_tol=0.0, abs_tol=1e-10
    )
    return energies


def isolated_gbsa(charge, radius):
    born_radius = radius - 0.009
    polar = -0.5 * COULOMB_CONSTANT * (1 - 1 / 78.5) * charge**2 / born_radius
    surface = 2.25936 * 4 * pi * (radius + 0.14) ** 2 * (radius / born_radius) ** 6
    return polar + surface


receptor = (0.3, 0.15, 0.8)
ligand = (-0.3, 0.16, 0.85)
analytical_gbsa = {
    'receptor': isolated_gbsa(*receptor[:2]),
    'ligand': isolated_gbsa(*ligand[:2]),
}
systems = {
    name: build_system(particles)
    for name, particles in {
        'complex': (receptor, ligand),
        'receptor': (receptor,),
        'ligand': (ligand,),
    }.items()
}
hashes = {
    name: sha256(mm.XmlSerializer.serialize(system).encode()).hexdigest()
    for name, system in systems.items()
}
platform = mm.Platform.getPlatformByName('Reference')
integrators = {name: mm.VerletIntegrator(0.001 * unit.picoseconds) for name in systems}
contexts = {
    name: mm.Context(system, integrators[name], platform)
    for name, system in systems.items()
}
rows = []
for distance in (0.4, 0.6, 20.0):
    coordinates = [[0.0, 0.0, 0.0], [distance, 0.0, 0.0]]
    energies = {
        'complex': evaluate(contexts['complex'], coordinates),
        'receptor': evaluate(contexts['receptor'], coordinates[:1]),
        'ligand': evaluate(contexts['ligand'], coordinates[1:]),
    }
    delta = {
        name: energies['complex'][name]
        - energies['receptor'][name]
        - energies['ligand'][name]
        for name in ('mm', 'gbsa', 'total')
    }
    ratio = 0.30 / distance
    analytical_mm = COULOMB_CONSTANT * receptor[0] * ligand[0] / distance + 4 * 0.50 * (
        ratio**12 - ratio**6
    )
    assert isclose(delta['mm'], analytical_mm, rel_tol=0, abs_tol=2e-6)
    assert isclose(
        delta['total'], delta['mm'] + delta['gbsa'], rel_tol=0.0, abs_tol=1e-10
    )
    for name, expected in analytical_gbsa.items():
        assert isclose(energies[name]['gbsa'], expected, rel_tol=0.0, abs_tol=2e-6)
    rows.append(
        {
            'separation_nm': distance,
            'system_energies_kj_per_mol': energies,
            'delta_kj_per_mol': delta,
            'analytical_mm_kj_per_mol': analytical_mm,
            'absolute_mm_error_kj_per_mol': abs(delta['mm'] - analytical_mm),
        }
    )
assert abs(rows[-1]['delta_kj_per_mol']['total']) < 0.01
assert hashes == {
    name: sha256(mm.XmlSerializer.serialize(system).encode()).hexdigest()
    for name, system in systems.items()
}
print(
    json.dumps(
        {
            'python': version.split()[0],
            'openmm': mm.__version__,
            'platform': platform.getName(),
            'fixture': 'two unbonded synthetic particles, no integration',
            'systems_sha256': hashes,
            'analytical_isolated_gbsa_kj_per_mol': analytical_gbsa,
            'frames': rows,
            'producer_sha256': sha256(Path(__file__).read_bytes()).hexdigest(),
        },
        indent=2,
        allow_nan=False,
    )
)
