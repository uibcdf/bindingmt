"""Check OBC2/ACE import on MolSysMT's dry pentalanine subpopulation."""

import json
from hashlib import sha256
from math import isclose
from pathlib import Path
from sys import argv

import openmm as mm
import parmed
import pyunitwizard as puw
from openmm import app, unit
from parmed.tools.actions import changeRadii

prmtop, coordinates, dry = (Path(arg) for arg in argv[1:])
parm = parmed.load_file(str(prmtop), xyz=str(coordinates))
parm.strip(':WAT')
parm.box = None
assert {residue.name for residue in parm.residues} == {'ACE', 'ALA', 'NME'}
changeRadii(parm, 'mbondi2').execute()
parm.save(str(dry), overwrite=False)
source = app.AmberPrmtopFile(str(dry))
system = source.createSystem(
    nonbondedMethod=app.NoCutoff,
    constraints=None,
    rigidWater=False,
    implicitSolvent=app.OBC2,
    sasaMethod='ACE',
    soluteDielectric=1.0,
    solventDielectric=78.5,
    removeCMMotion=False,
)
forces = {type(force).__name__: force for force in system.getForces()}
mechanics = forces['NonbondedForce']
solvation = forces['GBSAOBCForce']
count = system.getNumParticles()
assert (
    count
    == len(parm.atoms)
    == solvation.getNumParticles()
    == mechanics.getNumParticles()
)
for index in range(count):
    charge_mm = puw.get_value(
        mechanics.getParticleParameters(index)[0], to_unit=unit.elementary_charge
    )
    charge_gb = puw.get_value(
        solvation.getParticleParameters(index)[0], to_unit=unit.elementary_charge
    )
    assert isclose(charge_mm, charge_gb, rel_tol=0.0, abs_tol=1e-12)
integrator = mm.VerletIntegrator(0.001 * unit.picoseconds)
context = mm.Context(system, integrator, mm.Platform.getPlatformByName('Reference'))
position = puw.quantity(parm.coordinates, unit.angstrom, form='openmm.unit')
context.setPositions(
    puw.convert(position, to_unit=unit.nanometer, to_form='openmm.unit')
)
energy = context.getState(energy=True).getPotentialEnergy()
print(
    json.dumps(
        {
            'control': 'stripped pentalanine, one solute, no integration',
            'openmm': mm.__version__,
            'parmed': parmed.__version__,
            'platform': 'Reference',
            'particles': count,
            'radii': 'mbondi2, explicitly assigned with ParmEd',
            'forces': list(forces),
            'nonbonded_exceptions': mechanics.getNumExceptions(),
            'total_kj_per_mol': puw.get_value(
                energy, to_unit=unit.kilojoule_per_mole, value_type=float
            ),
            'sha256': {
                p.name: sha256(p.read_bytes()).hexdigest()
                for p in (prmtop, coordinates, dry)
            },
            'producer_sha256': sha256(Path(__file__).read_bytes()).hexdigest(),
        },
        indent=2,
        allow_nan=False,
    )
)
