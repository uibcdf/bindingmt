"""Check one bounded solvent relaxation on an archived L99A starting model."""

import argparse
import runpy
import shutil
from hashlib import sha256
from pathlib import Path

import molsysmt as msm
import numpy as np
import recorda

initial = runpy.run_path(
    str(
        Path(__file__).resolve().parents[1]
        / 'free_energy_solvated_2026-12-15'
        / 'receive.py'
    )
)
dry = initial['dry']
require, digest, xyz = initial['require'], initial['digest'], initial['xyz']
mm, puw = msm.molecular_mechanics, msm.pyunitwizard
SHA = '49f8ee0c5b4866a7e93564552d4b017bc8eb24cac24c7c4fc71e657b23842eb0'


def receive(root, output, pdb):
    archived = root / 'mmgbsa-solvated-181l-187l-20261215'
    manifest = archived / 'SHA256SUMS'
    require(digest(manifest) == SHA, 'Unexpected initial receipt.')
    for row in manifest.read_text().splitlines():
        expected, name = row.split(maxsplit=1)
        require(digest(archived / name) == expected, f'Changed {name}.')
    initial['reopen'](root, archived / pdb, pdb)
    folder, path = dry['inputs'](root, 'full', pdb)
    source, models, _, _ = dry['admit'](folder, path)
    parent = models['complex']
    wet = mm.build_solvated_amber_model(source, parent, random_seed=732, n_anions=9)
    build = initial['read'](archived / pdb / 'build.json')
    require(wet['report'] == build, 'Initial model differs from the archived build.')
    check = mm.verify_solvated_amber_model(source, parent, wet)
    initial['check_reports'](pdb, build, check)
    mapping = msm.element.atom.compose_atom_maps([wet['atom_map']])
    fixed = mapping['source_to_output_atom_indices'].copy()
    mobile = mapping['generated_output_atom_indices'].copy()
    ligand = fixed[models['ligand']['atom_map']['output_to_source_atom_indices']]
    np.testing.assert_array_equal(
        ligand,
        initial['read'](archived / pdb / 'result.json')['ligand_particle_indices'],
    )
    before = xyz(wet['molecular_system']).copy()
    result, op = mm.potential_energy_minimization(
        wet['molecular_system'],
        prepared_model=wet,
        model_inputs={'molecular_system': source, 'prepared_model': parent},
        mobile_selection=mobile,
        method='L-BFGS',
        platform='CPU',
        platform_properties={'Threads': '1'},
        max_iterations=1,
        return_report=True,
        return_recorda=True,
    )
    report = result['report']
    details = report['solvent_relaxation']
    relaxed = result['molecular_system']
    after = xyz(relaxed)
    require(
        relaxed is not wet['molecular_system'] and np.isfinite(after).all(),
        'Missing detached finite result.',
    )
    np.testing.assert_array_equal(xyz(wet['molecular_system']), before)
    np.testing.assert_array_equal(after[fixed], before[fixed])
    np.testing.assert_array_equal(after[ligand], before[ligand])
    np.testing.assert_array_equal(
        puw.get_value(msm.get(relaxed, box=True), to_unit='nm'), [build['box_nm']]
    )
    moved = int(np.count_nonzero(np.any(before[mobile] != after[mobile], axis=1)))
    require(
        moved > 0 and details['max_solute_displacement_nm'] == 0,
        'Unexpected fixed or mobile displacement.',
    )
    for axis in ('atom', 'particle'):
        np.testing.assert_array_equal(report[f'mobile_{axis}_indices'], mobile)
        np.testing.assert_array_equal(report[f'fixed_{axis}_indices'], np.sort(fixed))
    for direction in ('source_to_output_atom_indices', 'output_to_source_atom_indices'):
        np.testing.assert_array_equal(
            report['dry_atom_map'][direction], mapping[direction]
        )
        np.testing.assert_array_equal(
            report['atom_map'][direction], np.arange(len(before))
        )
    require(
        details['initial_verification'] == 'verified'
        and details['dry_to_wet_map_sha256'] == build['atom_map_sha256']
        and details['initial_system_sha256'] == build['system_sha256']
        and details['working_system_sha256'] != build['system_sha256']
        and details['initial_coordinates_nm_sha256'] == build['coordinates_nm_sha256']
        and details['final_coordinates_nm_sha256']
        == sha256(after.astype('<f8').tobytes()).hexdigest()
        and mm.verify_solvated_amber_model(source, parent, wet) == check,
        'Unexpected model identity or pose.',
    )
    require(
        details['fixed_constraint_policy'] == 'omit_in_working_system_only'
        and details['n_fixed_constraints']
        == build['inheritance']['n_hydrogen_constraints']
        and details['n_mobile_constraints'] == 3 * build['effective']['n_waters']
        and details['n_mixed_constraints'] == 0
        and 0
        <= report['final_constraint_error']
        <= details['relative_constraint_tolerance'],
        'Unexpected constraint partition or residual.',
    )
    require(
        report['iterations'] == report['max_iterations'] == 1
        and report['stop_reason'] == 'iteration_budget'
        and report['converged'] is False,
        'Unexpected minimizer termination.',
    )
    energies = [
        float(puw.get_value(report[k], to_unit='kJ/mol'))
        for k in ('initial_energy', 'final_energy')
    ]
    require(
        np.isfinite(energies).all() and energies[1] < energies[0],
        'Expected an energy decrease for this control.',
    )
    archive = output / f'{pdb}.jsonl'
    require(not archive.exists(), 'Use a new output directory.')
    shutil.copyfile(op.journal_path, archive)
    saved = recorda.inspect_operation(archive, op.operation_id)
    outputs = saved.operations[0]['outputs']
    require(
        saved.status == 'succeeded'
        and saved.to_json() == op.to_json()
        and outputs['solvent_relaxation'] == details
        and outputs['local_model']['atom_map_sha256']
        == details['wet_to_particle_map_sha256']
        and outputs['minimization']['stop_reason'] == report['stop_reason'],
        'Recorda evidence differs from the measured state.',
    )
    initial['save'](
        output / f'{pdb}.json',
        dict(
            pdb=pdb,
            input_manifest_sha256=SHA,
            operation_id=op.operation_id,
            ligand_particle_indices=ligand,
            n_moved=moved,
            solvent_relaxation=details,
            minimization=outputs['minimization'],
            local_model=outputs['local_model'],
        ),
    )
    print(
        pdb,
        len(fixed),
        len(mobile),
        moved,
        energies,
        report['final_constraint_error'],
        report['stop_reason'],
    )


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('pdb', choices=initial['EXPECTED'])
    args = parser.parse_args()
    receive(args.root, args.output, args.pdb)
