"""Receive the two initial periodic L99A models. No OpenMM Context is created."""

import argparse
import runpy
import shutil
from hashlib import sha256
from pathlib import Path

import molsysmt as msm
import numpy as np
import openmm
import recorda

STATIC = Path(__file__).resolve().parents[1] / 'free_energy_static_2026-12-15'
dry = runpy.run_path(str(STATIC / 'relax.py'))
require, save, read = dry['require'], dry['save'], dry['read']
xyz, digest = dry['prior'].xyz, dry['digest']
mm = msm.molecular_mechanics
# Published MolSysMT #758 controls, e2fbd869b, OpenMM 8.6.1.
EXPECTED = {
    '181L': (
        2649,
        11902,
        '9d8b70edb05453bb6937527f0048965d87f3af36df786574bbb5b135a95dac50',
    ),
    '187L': (
        2655,
        11872,
        'fb51805617c95bed73134bd977c77ba74aa7b255dd7e3030d8b5503394388287',
    ),
}
JOURNALS = {'build': 'solvated_amber_model', 'verify': 'solvated_amber_verification'}


def check_reports(pdb, build, verification):
    n, waters, fingerprint = EXPECTED[pdb]
    require(
        build['schema'] == 'molsysmt.solvated_amber_model@1'
        and verification
        == dict(
            build,
            schema='molsysmt.solvated_amber_verification@1',
            status='verified',
            reason=None,
        ),
        'Unverified or different initial model.',
    )
    require(
        build['system_sha256'] == fingerprint
        and build['structure_index'] == build['chemical_state_index'] == 0
        and build['inheritance']['status'] == 'verified'
        and build['inheritance']['n_particles'] == n
        and build['request']['random_seed'] == 732
        and build['request']['clearance_nm'] == 1.2,
        'Different construction or solute.',
    )
    settings = dict(
        nonbonded_method='PME',
        cutoff_nm=1.0,
        ewald_error_tolerance=0.0005,
        pme_parameters='automatic_at_context_creation',
        switching=False,
        dispersion_correction=True,
        constraints='HBonds',
        rigid_water=True,
        water_model='TIP3P',
        anion='Cl-',
        ion_parameters='Joung-Cheatham',
        parameter_file_sha256='3f4b188dbcb6c02863230eaca231e927fb6bf3307ce947d8a50d0f46f6dd83d9',
        n_waters=waters,
        n_particles=n + waters * 3 + 9,
        n_anions=9,
        n_cations=0,
        ionic_strength_molar=0,
        implicit_solvent=None,
        surface_model=None,
    )
    effective = build['effective']
    for key, value in settings.items():
        require(effective[key] == value, f'Unexpected {key}.')
    charge = effective['net_charge_e']
    require(
        abs(charge) <= 3e-6 and abs(build['source_charge_e'] - 9 - charge) < 1e-12,
        'Inconsistent charge balance.',
    )


def system_hash(system):
    return sha256(openmm.XmlSerializer.serialize(system).encode()).hexdigest()


def compare_parameters(parent, wet, n, waters):
    # Independent read-only OpenMM checks on these two ordered controls.
    def nonbonded(system):
        (force,) = [
            f for f in system.getForces() if isinstance(f, openmm.NonbondedForce)
        ]
        return force

    a, b = nonbonded(parent), nonbonded(wet)
    require(
        a.getNumParticles() == n and b.getNumParticles() == n + waters * 3 + 9,
        'Unexpected particle counts.',
    )
    for i in range(n):
        require(
            a.getParticleParameters(i) == b.getParticleParameters(i)
            and parent.getParticleMass(i) == wet.getParticleMass(i),
            f'Changed particle {i}.',
        )
    require(
        b.getNumExceptions() == a.getNumExceptions() + 3 * waters,
        'Unexpected solvent exceptions.',
    )
    for i in range(a.getNumExceptions()):
        require(
            a.getExceptionParameters(i) == b.getExceptionParameters(i),
            f'Changed solute exception {i}.',
        )
    return a.getNumExceptions()


def receive(root, out, pdb):
    folder, path = dry['inputs'](root, 'full', pdb)
    source, models, _, _ = dry['admit'](folder, path)
    parent = models['complex']
    before = xyz(source).copy()
    n, waters, fingerprint = EXPECTED[pdb]
    total = n + 3 * waters + 9
    out.mkdir()
    wet, construction = mm.build_solvated_amber_model(
        source,
        parent,
        structure_index=0,
        random_seed=732,
        n_anions=9,
        clearance='1.2 nm',
        cutoff_distance='1 nm',
        return_recorda=True,
    )
    save(out / 'build.json', wet['report'])
    verification, operation = mm.verify_solvated_amber_model(
        source, parent, wet, return_recorda=True
    )
    save(out / 'verify.json', verification)
    build = read(out / 'build.json')
    check_reports(pdb, build, verification)
    require(system_hash(wet['system']) == fingerprint, 'Unexpected OpenMM System.')
    require(
        system_hash(parent['system'])
        == parent['report']['system_sha256']
        == build['source_system_sha256']
        and digest(folder / 'complex.prmtop') == build['source_topology_sha256']
        and parent['report'] == read(folder / 'models.json')['imports']['complex'],
        'Dry model changed.',
    )
    mapping = msm.element.atom.compose_atom_maps([wet['atom_map']])
    forward = mapping['source_to_output_atom_indices']
    reverse = mapping['output_to_source_atom_indices']
    np.testing.assert_array_equal(forward, np.arange(n))
    np.testing.assert_array_equal(reverse[forward], np.arange(n))
    np.testing.assert_array_equal(
        mapping['generated_output_atom_indices'], np.arange(n, total)
    )
    np.testing.assert_array_equal(reverse[n:], -1)
    ligand = models['ligand']['atom_map']['output_to_source_atom_indices']
    np.testing.assert_array_equal(
        ligand, msm.select(source, selection='group_index==164')
    )
    np.testing.assert_allclose(
        build['box_nm'],
        np.eye(3) * (np.ptp(before, axis=0).max() + 2.4),
        rtol=0,
        atol=1e-12,
    )
    # Compare in the original carrier order using the documented inverse translation.
    positions = xyz(wet['molecular_system'])
    require(
        positions.shape == (total, 3) and np.isfinite(positions).all(),
        'Invalid wet frame.',
    )
    residual = positions[forward] - build['translation_nm'] - before
    error = float(np.abs(residual).max())
    require(error < 1e-12, 'Solute moved.')
    exceptions = compare_parameters(parent['system'], wet['system'], n, waters)
    require(
        exceptions == build['inheritance']['n_exceptions'], 'Wrong exception count.'
    )
    # Supply a detached, stale generated-particle axis without altering the original.
    shortened = dict(
        wet['atom_map'],
        generated_output_atom_indices=mapping['generated_output_atom_indices'][:-1],
    )
    negative = mm.verify_solvated_amber_model(
        source, parent, dict(wet, atom_map=shortened)
    )
    require(
        negative['status'] == 'mismatch' and negative['reason'] == 'changed_atom_map',
        'Missing chloride was not detected.',
    )
    np.testing.assert_array_equal(before, xyz(source))
    require(build == wet['report'], 'Construction report mutated.')
    ids = {}
    for name, op in [('build', construction), ('verify', operation)]:
        shutil.copyfile(op.journal_path, out / f'{name}.jsonl')
        ids[name] = op.operation_id
    save(
        out / 'result.json',
        dict(
            pdb=pdb,
            carrier_sha256=digest(path),
            operation_ids=ids,
            max_abs_solute_error_nm=error,
            ligand_particle_indices=forward[ligand],
            max_abs_ligand_error_nm=float(np.abs(residual[ligand]).max()),
            n_exceptions_compared=exceptions,
            stale_generated_axis=negative,
        ),
    )


def reopen(root, out, pdb):
    folder, path = dry['inputs'](root, 'full', pdb)
    result = read(out / 'result.json')
    reports = {name: read(out / f'{name}.json') for name in JOURNALS}
    check_reports(pdb, reports['build'], reports['verify'])
    require(
        result['pdb'] == pdb
        and result['carrier_sha256'] == digest(path)
        and reports['build']['source_topology_sha256']
        == digest(folder / 'complex.prmtop'),
        'Wrong original.',
    )
    for name, output in JOURNALS.items():
        op = recorda.inspect_operation(
            out / f'{name}.jsonl', result['operation_ids'][name]
        )
        require(
            op.status == 'succeeded'
            and op.operations[0]['outputs'][output] == reports[name],
            f'Wrong {name} record.',
        )
    print(
        pdb,
        reports['build']['effective']['n_particles'],
        result['max_abs_solute_error_nm'],
        result['stale_generated_axis']['reason'],
    )


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('pdb', choices=EXPECTED)
    parser.add_argument('--reopen', action='store_true')
    args = parser.parse_args()
    case = args.output / args.pdb
    if not args.reopen:
        receive(args.root, case, args.pdb)
    reopen(args.root, case, args.pdb)
