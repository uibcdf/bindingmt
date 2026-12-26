"""Check bounded L99A solvent minimization and projection without propagation."""

import argparse
import runpy
import shutil
from hashlib import sha256
from pathlib import Path

import molsysmt as msm
import numpy as np
import recorda

control = runpy.run_path(str(Path(__file__).with_name('receive.py')))
initial = control['initial']
dry = initial['dry']
read, save = initial['read'], initial['save']
digest, require, xyz = initial['digest'], initial['require'], initial['xyz']
mm, puw = msm.molecular_mechanics, msm.pyunitwizard
BUDGET = 2048
PROPERTIES = {'Threads': '1'}


def coordinate_digest(mol):
    return sha256(xyz(mol).astype('<f8').tobytes()).hexdigest()


def reconstruct(root, pdb):
    archive = root / 'mmgbsa-solvated-181l-187l-20261215'
    manifest = archive / 'SHA256SUMS'
    require(digest(manifest) == control['SHA'], 'Unknown construction.')
    for line in manifest.read_text().splitlines():
        expected, name = line.split(maxsplit=1)
        require(digest(archive / name) == expected, f'Changed {name}.')
    initial['reopen'](root, archive / pdb, pdb)
    source, models, _, _ = dry['admit'](*dry['inputs'](root, 'full', pdb))
    parent = models['complex']
    wet = mm.build_solvated_amber_model(source, parent, random_seed=732, n_anions=9)
    build = read(archive / pdb / 'build.json')
    require(wet['report'] == build, 'Changed periodic model.')
    initial['check_reports'](
        pdb, build, mm.verify_solvated_amber_model(source, parent, wet)
    )
    mapping = msm.element.atom.compose_atom_maps([wet['atom_map']])
    fixed = mapping['source_to_output_atom_indices']
    ligand = fixed[models['ligand']['atom_map']['output_to_source_atom_indices']]
    np.testing.assert_array_equal(
        ligand, read(archive / pdb / 'result.json')['ligand_particle_indices']
    )
    return source, parent, wet, mapping, ligand


def check_pose(mol, wet, fixed, details):
    require(
        coordinate_digest(mol) == details['final_coordinates_nm_sha256']
        and np.isfinite(xyz(mol)).all(),
        'Wrong relaxed coordinates.',
    )
    np.testing.assert_array_equal(xyz(mol)[fixed], xyz(wet['molecular_system'])[fixed])
    np.testing.assert_array_equal(
        puw.get_value(msm.get(mol, box=True), to_unit='nm'), [wet['report']['box_nm']]
    )


def minimize(root, folder, pdb):
    folder.mkdir()
    source, parent, wet, mapping, ligand = reconstruct(root, pdb)
    mobile = mapping['generated_output_atom_indices']
    fixed = mapping['source_to_output_atom_indices']
    result, op = mm.potential_energy_minimization(
        wet['molecular_system'],
        prepared_model=wet,
        model_inputs={'molecular_system': source, 'prepared_model': parent},
        mobile_selection=mobile,
        method='L-BFGS',
        platform='CPU',
        platform_properties=PROPERTIES,
        force_tolerance=puw.quantity(10.0, 'kJ/(mol*nm)'),
        max_iterations=BUDGET,
        history_stride=25,
        return_report=True,
        return_recorda=True,
    )
    report = result['report']
    details = report['solvent_relaxation']
    build = wet['report']
    initial['check_reports'](
        pdb, build, mm.verify_solvated_amber_model(source, parent, wet)
    )
    require(
        details['initial_system_sha256'] == build['system_sha256']
        and details['dry_to_wet_map_sha256'] == build['atom_map_sha256']
        and details['initial_coordinates_nm_sha256'] == build['coordinates_nm_sha256']
        and details['n_fixed_constraints']
        == build['inheritance']['n_hydrogen_constraints']
        and details['n_mobile_constraints'] == 3 * build['effective']['n_waters']
        and details['n_mixed_constraints'] == details['max_solute_displacement_nm'] == 0
        and 0
        <= report['final_constraint_error']
        <= details['relative_constraint_tolerance']
        and report['max_iterations'] == BUDGET
        and 0 < report['iterations'] <= BUDGET,
        'Unexpected relaxation or water constraint report.',
    )
    for axis in ('atom', 'particle'):
        np.testing.assert_array_equal(report[f'mobile_{axis}_indices'], mobile)
        np.testing.assert_array_equal(report[f'fixed_{axis}_indices'], np.sort(fixed))
    for key in ('source_to_output_atom_indices', 'output_to_source_atom_indices'):
        np.testing.assert_array_equal(report['dry_atom_map'][key], mapping[key])
        np.testing.assert_array_equal(
            report['atom_map'][key], np.arange(len(xyz(wet['molecular_system'])))
        )
    mol = result['molecular_system']
    check_pose(mol, wet, fixed, details)
    journal = folder / 'minimize.jsonl'
    shutil.copyfile(op.journal_path, journal)
    saved = recorda.inspect_operation(journal, op.operation_id)
    outputs = saved.operations[0]['outputs']
    require(
        saved.status == 'succeeded'
        and saved.to_json() == op.to_json()
        and outputs['solvent_relaxation'] == details
        and outputs['minimization']['converged'] == report['converged']
        and outputs['minimization']['stop_reason'] == report['stop_reason'],
        'Unexpected Recorda evidence.',
    )
    save(
        folder / 'minimize.json',
        dict(
            pdb=pdb,
            input_manifest_sha256=control['SHA'],
            operation_id=op.operation_id,
            ligand_particle_indices=ligand,
            minimization=outputs['minimization'],
            solvent_relaxation=details,
            optimizer_history=report['optimizer_history'],
        ),
    )
    print(
        pdb,
        outputs['minimization'],
        details['final_mobile_physical_force_rms_kj_mol_nm'],
        flush=True,
    )
    path = folder / 'relaxed.h5msm'
    msm.h5msm.write(mol, str(path))
    check_pose(msm.h5msm.read(str(path)), wet, fixed, details)
    save(
        folder / 'maps.json',
        dict(
            carrier_sha256=digest(path),
            dry_to_wet=report['dry_atom_map'],
            wet_to_particle=report['atom_map'],
        ),
    )


def project(root, folder, pdb):
    """Restore all constraints in a fresh Context and measure the one projection."""
    source, parent, wet, mapping, ligand = reconstruct(root, pdb)
    fixed = mapping['source_to_output_atom_indices']
    mobile = mapping['generated_output_atom_indices']
    path = folder / 'relaxed.h5msm'
    maps = read(folder / 'maps.json')
    receipt = read(folder / 'minimize.json')
    details = receipt['solvent_relaxation']
    require(
        receipt['pdb'] == pdb
        and receipt['input_manifest_sha256'] == control['SHA']
        and maps['carrier_sha256'] == digest(path)
        and details['initial_system_sha256'] == wet['report']['system_sha256']
        and details['dry_to_wet_map_sha256'] == wet['report']['atom_map_sha256'],
        'Different carrier or model.',
    )
    np.testing.assert_array_equal(ligand, receipt['ligand_particle_indices'])
    for key in ('source_to_output_atom_indices', 'output_to_source_atom_indices'):
        np.testing.assert_array_equal(maps['dry_to_wet'][key], mapping[key])
        np.testing.assert_array_equal(
            maps['wet_to_particle'][key], np.arange(len(fixed) + len(mobile))
        )
    relaxed = msm.h5msm.read(str(path))
    check_pose(relaxed, wet, fixed, details)
    ctx = msm.convert(
        wet['system'],
        to_form='openmm.Context',
        coordinates=msm.get(relaxed, element='atom', coordinates=True),
        platform='CPU',
        platform_properties=PROPERTIES,
    )
    np.testing.assert_array_equal(xyz(ctx), xyz(relaxed))
    tolerance = details['relative_constraint_tolerance']
    ctx.applyConstraints(tolerance)
    np.testing.assert_array_equal(
        puw.get_value(msm.get(ctx, box=True), to_unit='nm'), [wet['report']['box_nm']]
    )
    axis = np.arange(len(fixed) + len(mobile))
    distances = msm.structure.get_distances(
        relaxed,
        molecular_system_2=ctx,
        selection=axis,
        selection_2=axis,
        pairs=True,
        pbc=False,
        use_gpu=False,
    )
    delta = puw.get_value(distances, to_unit='nm').reshape(-1)
    require(
        delta.shape == axis.shape and np.isfinite(delta).all(), 'Invalid displacements.'
    )
    initial['check_reports'](
        pdb, wet['report'], mm.verify_solvated_amber_model(source, parent, wet)
    )
    shifts = {
        key: float(delta[indices].max())
        for key, indices in (('solute', fixed), ('ligand', ligand), ('solvent', mobile))
    }
    save(
        folder / 'projection.json',
        dict(
            pdb=pdb,
            carrier_sha256=digest(path),
            system_sha256=wet['report']['system_sha256'],
            projected_coordinates_nm_sha256=coordinate_digest(ctx),
            tolerance=tolerance,
            max_displacement=dict(value=shifts, unit='nm'),
            steps=0,
        ),
    )
    print(pdb, 'single projection, maximum displacement (nm)', shifts)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('pdb', choices=initial['EXPECTED'])
    parser.add_argument('--project', action='store_true')
    args = parser.parse_args()
    action = project if args.project else minimize
    action(args.root, args.output / args.pdb, args.pdb)
