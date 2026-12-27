"""Focused checks for the L99A recipe in the isolated solvent environment."""

import runpy
from pathlib import Path

import numpy as np
import openmm
import pytest

recipe = runpy.run_path(str(Path(__file__).with_name('starts.py')))
puw = recipe['puw']


def test_restraint_centers_in_particle_order_under_angstrom_policy():
    system = openmm.System()
    for _ in range(3):
        system.addParticle(12 * openmm.unit.dalton)
    original = puw.configure.report()['standard_units']
    assert original[:2] == ['nm', 'ps']
    with puw.context(standard_units=['angstrom', 'fs', *original[2:]]):
        targets = puw.quantity(np.array([[3.0, 1.0, 2.0], [4.0, 6.0, 5.0]]), 'angstrom')
        constants = recipe['check_restraints'](system, np.array([2, 0]), targets)
        assert constants == {'value': [1000, 100, 0], 'unit': 'kJ/(mol*nm**2)'}
        assert system.getNumForces() == 0
        assert puw.configure.report()['standard_units'][:2] == ['angstrom', 'fs']
    assert puw.configure.report()['standard_units'] == original


def test_unrestored_bond_is_rejected():
    system = openmm.System()
    for _ in range(2):
        system.addParticle(12 * openmm.unit.dalton)
    system.addConstraint(0, 1, 1 * openmm.unit.angstrom)
    context = recipe['msm'].convert(
        system,
        to_form='openmm.Context',
        coordinates=puw.quantity(np.array([[[0.0, 0.0, 0.0], [0.11, 0.0, 0.0]]]), 'nm'),
        platform='CPU',
        platform_properties={'Threads': '1'},
    )
    with pytest.raises(ValueError, match='Constraint restoration failed'):
        recipe['constraint_errors'](system, context, context, 1e-5)
    context.applyConstraints(1e-5)
    after = recipe['constraint_errors'](system, context, context, 1e-5)['after']
    assert after['outside_tolerance'] == context.getStepCount() == 0


@pytest.mark.parametrize(
    'unit, value', [('angstrom', 0.01), ('ps', 0.01), ('nm', 0.02)]
)
def test_wrong_recorded_shift_is_rejected(unit, value):
    saved = dict(value={'ligand': value}, unit=unit)
    with pytest.raises(ValueError, match='Unexpected displacement|Changed ligand'):
        recipe['check_displacements']({'ligand': 0.01}, saved)
