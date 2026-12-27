"""Reproduce the two constrained L99A starts and measure them without propagation."""

import argparse
import runpy
from hashlib import sha256
from pathlib import Path

import numpy as np
import openmm

here = Path(__file__).resolve().parent
control = runpy.run_path(str(here / 'convergence.py'))
extension = runpy.run_path(str(here / 'extension.py'))
msm, puw = control['msm'], control['puw']
read, require, sha = control['read'], control['require'], extension['sha']
RESULTS = 'candidate-results-3611a93c-20261226'
MANIFEST = '2a64294b9ecb23c2cb5c679fd82de426b4245738661b3f09548f2a3744ecd119'


def inputs(root, pdb):
    archive = root / RESULTS
    manifest = archive / 'SHA256SUMS'
    require(sha(manifest) == MANIFEST, 'Unexpected results manifest.')
    hashes = {}
    for line in manifest.read_text().splitlines():
        checksum, name = line.split('  ', 1)
        hashes[name] = checksum
    folder = archive / 'relax' / pdb
    for name in (
        'relaxed.h5msm',
        'maps.json',
        'minimize.json',
        'minimize.jsonl',
        'projection.json',
    ):
        require(sha(folder / name) == hashes[f'relax/{pdb}/{name}'], f'Changed {name}.')
    receipt = extension['inspect'](folder.parent, pdb, extended=True)
    run = receipt['minimization']
    require(
        run['converged'] is True and run['stop_reason'] == 'engine_returned',
        'Solvent minimization did not converge.',
    )
    require(run['engine_version'] == openmm.version.version, 'Wrong OpenMM version.')
    return folder, receipt, read(folder / 'projection.json')


def distances(mol, first, second, other=None):
    values = msm.structure.get_distances(
        mol,
        molecular_system_2=other,
        selection=first,
        selection_2=second,
        pairs=True,
        pbc=False,
        use_gpu=False,
    )
    nm = puw.get_value(values, to_unit='nm').reshape(-1)
    require(
        nm.shape == (len(first),) and np.isfinite(nm).all(), 'Invalid pair distances.'
    )
    return nm


def constraint_errors(system, before, after, tolerance):
    # Use the original System, including bonds omitted during solvent relaxation.
    first, second, lengths = zip(
        *(system.getConstraintParameters(i) for i in range(system.getNumConstraints())),
        strict=True,
    )
    target = np.asarray(
        puw.get_value(openmm.unit.Quantity(list(lengths)), to_unit='nm')
    )
    require(np.all(np.isfinite(target) & (target > 0)), 'Invalid constraint length.')
    result = {}
    for label, mol in [('before', before), ('after', after)]:
        observed = distances(mol, np.asarray(first), np.asarray(second))
        error = np.abs(observed / target - 1)
        result[label] = dict(
            max_relative_error=float(error.max()),
            outside_tolerance=int(np.count_nonzero(error > tolerance)),
        )
    require(result['after']['outside_tolerance'] == 0, 'Constraint restoration failed.')
    return result


def check_displacements(observed, saved):
    require(
        saved['unit'] == 'nm' and set(saved['value']) == set(observed),
        'Unexpected displacement fields or unit.',
    )
    for name, value in observed.items():
        expected = puw.quantity(saved['value'][name], saved['unit'])
        require(
            value == puw.get_value(expected, to_unit='nm'), f'Changed {name} shift.'
        )


def check_restraints(system, heavy, targets):
    """Inspect detached MolSysMT forces without changing the original Hamiltonian."""
    constants = [1000, 100, 0]
    unit = 'kJ/(mol*nm**2)'
    original = system.getNumForces()
    points = puw.get_value(targets, to_unit='nm')
    # Pint and the OpenMM converter can round a scaled center one float apart.
    max_ulp = 0 if puw.has_unit(targets, 'nm') else 1
    require(
        points.shape == (len(heavy), 3) and np.isfinite(points).all(), 'Invalid sites.'
    )
    for k in constants:
        force = msm.thirds.openmm.forces.add_point_harmonic_restraint(
            system,
            selection=heavy,
            point=targets,
            pbc=True,
            return_force=True,
            force_constant=puw.quantity(k, unit),
        )
        require(
            system.getNumForces() == original
            and force.usesPeriodicBoundaryConditions()
            and force.getEnergyFunction()
            == '0.5*k*periodicdistance(x, y, z, x0, y0, z0)^2'
            and force.getGlobalParameterName(0) == 'k'
            and force.getGlobalParameterDefaultValue(0) == k,
            'Unexpected periodic restraint.',
        )
        indices, centers = zip(
            *(force.getParticleParameters(i) for i in range(force.getNumParticles())),
            strict=True,
        )
        np.testing.assert_array_equal(indices, heavy)
        np.testing.assert_array_max_ulp(centers, points, maxulp=max_ulp)
    return dict(value=constants, unit=unit)


def review(root, pdb):
    folder, receipt, projection = inputs(root, pdb)
    details = receipt['solvent_relaxation']
    source, _, wet, mapping, ligand = control['reconstruct'](root, pdb)
    system = wet['system']
    require(
        projection['system_sha256'] == wet['report']['system_sha256']
        and projection['system_sha256'] != details['working_system_sha256'],
        'Wrong constraint model.',
    )
    fixed = mapping['source_to_output_atom_indices']
    mobile = mapping['generated_output_atom_indices']
    axis = np.arange(system.getNumParticles())
    np.testing.assert_array_equal(ligand, receipt['ligand_particle_indices'])
    maps = read(folder / 'maps.json')
    for key in ('source_to_output_atom_indices', 'output_to_source_atom_indices'):
        np.testing.assert_array_equal(maps['dry_to_wet'][key], mapping[key])
        np.testing.assert_array_equal(maps['wet_to_particle'][key], axis)
    require(
        system.getNumConstraints()
        == details['n_fixed_constraints'] + details['n_mobile_constraints']
        and details['n_mixed_constraints'] == 0,
        'Unexpected constraint inventory.',
    )

    relaxed = msm.h5msm.read(str(folder / 'relaxed.h5msm'))
    control['check_pose'](relaxed, wet, fixed, details)
    ctx = msm.convert(
        system,
        to_form='openmm.Context',
        coordinates=msm.get(relaxed, element='atom', coordinates=True),
        platform='CPU',
        platform_properties=control['PROPERTIES'],
    )
    xyz = control['xyz']
    np.testing.assert_array_equal(xyz(ctx), xyz(relaxed))
    tolerance = projection['tolerance']
    ctx.applyConstraints(tolerance)
    digest = control['coordinate_digest'](ctx)
    require(
        ctx.getStepCount() == 0
        and digest == projection['projected_coordinates_nm_sha256'],
        'Wrong projected coordinates or step count.',
    )
    np.testing.assert_array_equal(
        puw.get_value(msm.get(ctx, box=True), to_unit='nm'), [details['box_nm']]
    )
    errors = constraint_errors(system, relaxed, ctx, tolerance)
    delta = distances(relaxed, axis, axis, ctx)
    shifts = {
        key: float(delta[group].max())
        for key, group in [('solute', fixed), ('ligand', ligand), ('solvent', mobile)]
    }
    check_displacements(shifts, projection['max_displacement'])

    # Define restraint sites on the dry parent and carry them into particle order.
    heavy = fixed[msm.select(source, selection='atom_type!="H"')]
    in_ligand = np.isin(heavy, ligand)
    require(in_ligand.sum() == {'181L': 6, '187L': 8}[pdb], 'Wrong ligand heavy atoms.')
    sites = {'protein': heavy[~in_ligand], 'ligand': heavy[in_ligand]}
    require(
        len(sites['protein']) == 1306 and len(np.unique(heavy)) == len(heavy),
        'Changed heavy atom inventory.',
    )
    targets = msm.get(ctx, element='atom', selection=heavy, coordinates=True)[0]
    np.testing.assert_array_equal(puw.get_value(targets, to_unit='nm'), xyz(ctx)[heavy])
    constants = check_restraints(system, heavy, targets)
    return dict(
        pdb=pdb,
        carrier_sha256=projection['carrier_sha256'],
        system_sha256=projection['system_sha256'],
        projected_coordinates_nm_sha256=digest,
        steps=ctx.getStepCount(),
        constraints=system.getNumConstraints(),
        relative_tolerance=tolerance,
        residuals=errors,
        max_displacement=projection['max_displacement'],
        heavy_atom_counts={k: len(v) for k, v in sites.items()},
        heavy_particle_indices_sha256=sha256(heavy.astype('<i8').tobytes()).hexdigest(),
        detached_restraint_constants=constants,
        heavy_max_displacement=dict(
            value={k: float(delta[v].max()) for k, v in sites.items()}, unit='nm'
        ),
    )


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Verification requires assertions.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('local_data', type=Path)
    parser.add_argument('pdb', choices=extension['CASES'])
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    if args.output.exists():
        parser.error('Use a new output file.')
    result = review(args.local_data, args.pdb)
    control['save'](args.output, result)
    print(result)
