"""Independent single-frame reference on the original OpenMMTools AMBER triplet."""

import json
import sys
from collections import Counter
from hashlib import sha256
from pathlib import Path

import numpy as np
import openmm as mm
import parmed
import pyunitwizard as puw
from openmm import app, unit

ROLES = ('complex', 'receptor', 'ligand')
KJ = unit.kilojoule_per_mole


def cross_pair_energies(complex_parm, n_receptor):
    """Sum ordinary cross-partner pairs using the AMBER A/B table in Å and kcal/mol."""
    data = complex_parm.parm_data
    n_types = complex_parm.ptr('NTYPES')
    types = np.asarray(data['ATOM_TYPE_INDEX']) - 1
    table = np.asarray(data['NONBONDED_PARM_INDEX']).reshape(n_types, n_types)
    pair_indices = table[types[:n_receptor, None], types[None, n_receptor:]]
    assert np.all(pair_indices > 0)
    coeff_a = np.asarray(data['LENNARD_JONES_ACOEF'])[pair_indices - 1]
    coeff_b = np.asarray(data['LENNARD_JONES_BCOEF'])[pair_indices - 1]
    xyz = complex_parm.coordinates
    distance = np.linalg.norm(xyz[:n_receptor, None] - xyz[None, n_receptor:], axis=2)
    assert np.all(distance > 0)
    charge = np.asarray([a.charge for a in complex_parm.atoms])
    # OpenMM's Coulomb convention, kJ nm / (mol e²). ParmEd coordinates are Å.
    coulomb = 138.93545764438 * np.sum(
        charge[:n_receptor, None] * charge[None, n_receptor:] / (0.1 * distance)
    )
    lj_kcal = np.sum(coeff_a / distance**12 - coeff_b / distance**6)
    lj = puw.get_value(
        lj_kcal * unit.kilocalorie_per_mole, to_unit=KJ, value_type=float
    )
    return {'coulomb': float(coulomb), 'lennard_jones': lj, 'mm': float(coulomb + lj)}


def verify_partition(parms, mapped):
    complex_parm = parms['complex']
    n_receptor = len(parms['receptor'].atoms)
    assert mapped == {
        'receptor': [0, n_receptor],
        'ligand': [n_receptor, len(complex_parm.atoms)],
    }
    for role, (start, stop) in mapped.items():
        partner = parms[role]
        assert 'mbondi2' in partner.parm_data['RADIUS_SET'][0]
        assert np.array_equal(complex_parm.coordinates[start:stop], partner.coordinates)
        for key in (
            'ATOM_NAME',
            'AMBER_ATOM_TYPE',
            'CHARGE',
            'MASS',
            'RADII',
            'SCREEN',
        ):
            assert complex_parm.parm_data[key][start:stop] == partner.parm_data[key], (
                key
            )
        assert [a.residue.name for a in complex_parm.atoms[start:stop]] == [
            a.residue.name for a in partner.atoms
        ]
    assert 'mbondi2' in complex_parm.parm_data['RADIUS_SET'][0]
    # AMBER lists excluded partner serial numbers as one-based, using 0 for padding.
    offset = 0
    excluded = complex_parm.parm_data['EXCLUDED_ATOMS_LIST']
    for i, count in enumerate(complex_parm.parm_data['NUMBER_EXCLUDED_ATOMS']):
        for serial in excluded[offset : offset + count]:
            assert serial == 0 or (i < n_receptor) == (serial <= n_receptor)
        offset += count
    assert offset == len(excluded)
    return n_receptor


def changed_torsions(complex_parm, partner, start, stop):
    """Compare signed torsion definitions on the partner's zero-based atom axis."""

    def terms(parm, first, last):
        counts, energies = Counter(), {}
        for term in parm.dihedrals:
            indices = tuple(
                a.idx for a in (term.atom1, term.atom2, term.atom3, term.atom4)
            )
            if min(indices) < first or max(indices) >= last:
                continue
            indices = tuple(i - first for i in indices)
            key = (
                min(indices, indices[::-1]),
                term.improper,
                term.type.phi_k,
                term.type.per,
                term.type.phase,
            )
            counts[key] += 1
            energies[key] = term
        return counts, energies

    embedded, c_terms = terms(complex_parm, start, stop)
    separate, p_terms = terms(partner, 0, len(partner.atoms))
    result = {}
    for label, changed, original in (
        ('complex', embedded - separate, c_terms),
        ('partner', separate - embedded, p_terms),
    ):
        result[label] = []
        for key, count in sorted(changed.items()):
            indices, improper, k, periodicity, phase = key
            energy = original[key].energy() * unit.kilocalorie_per_mole
            result[label].append(
                {
                    'partner_atom_indices': indices,
                    'improper': improper,
                    'k_kcal_per_mol': k,
                    'periodicity': periodicity,
                    'phase_degrees': phase,
                    'multiplicity': count,
                    'energy_kJ_per_mol': puw.get_value(
                        energy, to_unit=KJ, value_type=float
                    ),
                }
            )
    return result


def openmm_energies(topology, coordinates):
    source = app.AmberPrmtopFile(str(topology))
    system = source.createSystem(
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
    forces = system.getForces()
    (gb,) = (force for force in forces if isinstance(force, mm.GBSAOBCForce))
    assert system.getNumConstraints() == 0
    assert gb.getNonbondedMethod() == mm.GBSAOBCForce.NoCutoff
    assert (gb.getSoluteDielectric(), gb.getSolventDielectric()) == (1.0, 78.5)
    coefficient = puw.get_value(
        gb.getSurfaceAreaEnergy(), to_unit=KJ / unit.nanometer**2
    )
    assert abs(coefficient - 2.25936) < 1e-10
    gb.setForceGroup(1)
    platform = mm.Platform.getPlatformByName('Reference')
    integrator = mm.VerletIntegrator(0.001 * unit.picosecond)
    context = mm.Context(system, integrator, platform)
    positions = app.AmberInpcrdFile(str(coordinates)).positions
    context.setPositions(positions)

    def energy(groups):
        quantity = context.getState(energy=True, groups=groups).getPotentialEnergy()
        return puw.get_value(quantity, to_unit=KJ, value_type=float)

    mechanical, gbsa, total = energy({0}), energy({1}), energy({0, 1})
    assert abs(total - (mechanical + gbsa)) < 1e-8
    gb.setSurfaceAreaEnergy(0.0)
    context.reinitialize()
    context.setPositions(positions)
    polar = energy({1})
    return {
        'mm': mechanical,
        'gbsa': gbsa,
        'total': total,
        'polar_gb': polar,
        'ace': gbsa - polar,
    }, [type(force).__name__ for force in forces]


def main(directory, output):
    spec = json.loads(Path(__file__).with_name('prescription.json').read_text())
    parameters = {}
    for role in ROLES:
        for ext in ('prmtop', 'crd'):
            path = directory / f'{role}.{ext}'
            assert (
                sha256(path.read_bytes()).hexdigest() == spec['files_sha256'][path.name]
            )
        parameters[role] = parmed.load_file(
            str(directory / f'{role}.prmtop'), xyz=str(directory / f'{role}.crd')
        )
    n_receptor = verify_partition(parameters, spec['roles_in_complex_order'])
    pair = cross_pair_energies(parameters['complex'], n_receptor)
    torsions = {
        role: changed_torsions(parameters['complex'], parameters[role], start, stop)
        for role, (start, stop) in spec['roles_in_complex_order'].items()
    }
    rows, forces = {}, {}
    for role in ROLES:
        rows[role], forces[role] = openmm_energies(
            directory / f'{role}.prmtop', directory / f'{role}.crd'
        )
    delta = {
        k: rows['complex'][k] - rows['receptor'][k] - rows['ligand'][k]
        for k in rows['complex']
    }
    result = {
        'engine': mm.version.full_version,
        'platform': 'Reference',
        'parmed': parmed.__version__,
        'pyunitwizard': puw.__version__,
        'unit': 'kJ/mol',
        'roles': rows,
        'complex_minus_receptor_minus_ligand': delta,
        'independent_cross_pairs': pair,
        'changed_torsions': torsions,
        'pair_residual_kJ_per_mol': delta['mm'] - pair['mm'],
        'passes_cross_pair_check': abs(pair['mm'] - delta['mm'])
        <= spec['absolute_tolerances_kJ_per_mol']['cross_pair_sum_delta_mm'],
        'forces': forces,
        'atoms': {role: len(p.atoms) for role, p in parameters.items()},
        'hydrogens': {
            role: sum(a.atomic_number == 1 for a in p.atoms)
            for role, p in parameters.items()
        },
        'net_partial_charge_e': {
            role: sum(a.charge for a in p.atoms) for role, p in parameters.items()
        },
    }
    with output.open('x') as target:
        target.write(json.dumps(result, indent=2, allow_nan=False) + '\n')


if __name__ == '__main__':
    main(*(Path(arg) for arg in sys.argv[1:]))
