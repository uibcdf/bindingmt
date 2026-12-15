"""Static controls for the four registered L99A complexes, one frame per case."""

import argparse
import importlib.util
import json
from pathlib import Path

import molsysmt as msm
import numpy as np

from bindingmt.free_energy import validate_mm_gbsa_preparation

DATA = Path(__file__).resolve().parents[1]
MM = msm.molecular_mechanics
ST = msm.structure
PUW = msm.pyunitwizard
LENGTHS = {'full': 164, 'observed': 162}
LIGANDS = {'181L': 6, '187L': 8}


def recipe(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


tail = DATA / 'free_energy_tail_2026-12-14'
prior = recipe('hydrogens', tail / 'hydrogens.py')
audit = recipe('audit', tail / 'audit.py')
require, digest = prior.require, prior.digest


def save(path, value):
    with path.open('x') as stream:
        json.dump(value, stream, default=prior.encode, allow_nan=False, indent=2)
        stream.write('\n')


def read(path):
    return json.loads(path.read_text())


def inputs(root, arm, pdb):
    parent = root / 'mmgbsa-observed-181l-187l-20261214'
    controls = root / 'mmgbsa-terminal-controls-20261214'
    for folder, checksum in [
        (parent, '97a52eddaeec8c51d4018bb02503f4a27a770dc14116e017279a5a075dbae425'),
        (controls, '7d1d25ece7eb0af2983eb5e086cfc001e545ded97b8716803a83bfabf87bf31a'),
    ]:
        manifest = folder / 'SHA256SUMS'
        require(digest(manifest) == checksum, 'Unknown manifest.')
        for row in manifest.read_text().splitlines():
            expected, name = row.split(maxsplit=1)
            require(digest(folder / name) == expected, f'Changed input {name}.')
    folder = (parent if arm == 'observed' else controls / 'parents') / pdb
    h = controls / 'hydrogen' / arm / pdb
    audit.read(folder, h, LENGTHS[arm])
    return folder, h / 'hydrogens.h5msm'


def admit(folder, carrier):
    preparation = read(folder / 'preparation.json')
    preparation['input_sha256']['carrier'] = digest(carrier)
    paths = dict(
        complex=folder / 'complex.prmtop',
        receptor=folder / 'derived/partner_1.prmtop',
        ligand=folder / 'derived/partner_2.prmtop',
    )
    check = validate_mm_gbsa_preparation(
        carrier,
        topologies=paths,
        preparation=preparation,
        structure_indices=[0],
        experimental=True,
    )
    mol = msm.h5msm.read(str(carrier))
    axes = check['carrier_atom_indices']
    require(
        axes['complex'] == list(range(msm.get(mol, n_atoms=True))),
        'Unexpected particle order.',
    )
    maps = preparation['atom_maps']
    expected = read(folder / 'models.json')['imports']
    models = {}
    for role, path in paths.items():
        axis = (
            maps['complex']
            if role == 'complex'
            else msm.element.atom.compose_atom_maps([maps['complex'], maps[role]])
        )
        model = MM.import_amber_model(mol, path, axis, structure_indices=[0])
        require(
            model['report'] == expected[role]
            and np.array_equal(
                model['atom_map']['output_to_source_atom_indices'], axes[role]
            ),
            f'Changed {role} model.',
        )
        if role != 'complex':
            require(
                MM.compare_amber_parameter_inheritance(models['complex'], model)[
                    'inherited'
                ],
                'Inconsistent parameters.',
            )
        models[role] = model
    return mol, models, preparation, paths


def geometry(before, after, count, pdb):
    # Keep the same ordered pocket even when the ligand loses contacts.
    protein = msm.select(before, selection=f'group_index<{count} and atom_type!="H"')
    ligand = msm.select(before, selection=f'group_index=={count} and atom_type!="H"')
    require(len(ligand) == LIGANDS[pdb], 'Unexpected ligand.')
    contacts = ST.get_contacts(
        before,
        selection=protein,
        selection_2=ligand,
        threshold='5 angstrom',
        pbc=False,
        use_gpu=False,
    )
    pocket = np.asarray(protein)[np.any(contacts[0], axis=1)].tolist()
    require(len(pocket) > 0, 'No initial pocket.')
    fit = ST.least_rmsd_fit(
        after,
        selection='all',
        selection_fit=protein,
        reference_molecular_system=before,
        reference_selection_fit=protein,
        use_gpu=False,
        return_report=True,
    )
    require(
        fit['report']['status'] == 'ok'
        and fit['report']['atom_correspondence'] == [[i, i] for i in protein],
        'Wrong receptor fit.',
    )
    axes = dict(protein=protein, ligand=ligand, pocket=pocket)
    rmsd = {}
    for key, axis in axes.items():
        distance = ST.get_rmsd(
            fit['molecular_system'],
            selection=axis,
            reference_molecular_system=before,
            reference_selection=axis,
            use_gpu=False,
        )
        rmsd[key] = float(PUW.get_value(distance, to_unit='nm').item())
    ids, names = msm.get(before, element='group', group_id=True, group_name=True)
    require(str(ids[110]) == '111' and names[110] == 'VAL', 'Missing Val111.')
    quartet = []
    for name in ('N', 'CA', 'CB', 'CG1'):
        (atom,) = msm.select(
            before, selection=f'group_index==110 and atom_name=="{name}"'
        )
        quartet.append(int(atom))
    observations = {}
    for label, mol in [('before', before), ('after', after)]:
        chi = ST.get_dihedral_angles(
            mol, dihedral_quartets=[quartet], pbc=False, use_gpu=False
        )
        scans = prior.scan(mol, count)
        if count == 164:
            scans['lys162'] = ST.get_steric_overlaps(
                mol,
                'group_index==161',
                'all',
                include_hydrogens=True,
                exclude_bonded_within=3,
                overlap_threshold='0.04 nm',
                max_witnesses=20,
            )
            require(
                scans['lys162']['status'] == 'evaluated'
                and scans['lys162']['n_pairs_unassessed'] == 0,
                'Incomplete Lys162 assessment.',
            )
        observations[label] = dict(
            val111_chi1_degree=float(PUW.get_value(chi, to_unit='degree').item()),
            overlaps=scans,
        )
    return dict(
        heavy_axes=axes,
        fit=fit['report'],
        rmsd_nm=rmsd,
        val111_quartet=quartet,
        **observations,
    )


def assess(report, original, n_atoms):
    axis = list(range(n_atoms))
    require(
        report['parameterization'] == original
        and report['structure_index'] == report['chemical_state_index'] == 0
        and report['atom_map']['output_to_source_atom_indices'] == axis
        and not report['fixed_atom_indices']
        and report['method'] == 'L-BFGS'
        and report['platform'] == 'CPU'
        and report['max_iterations'] == 1000
        and 0 <= report['iterations'] <= 1000
        and report['physical_model']['n_constraints'] == 0
        and not report['physical_model']['periodic']
        and report['active_force_groups'] == -1
        and report['mobile_particle_indices'] == report['mobile_atom_indices'] == axis
        and not report['fixed_particle_indices']
        and not report['omitted_atom_indices'],
        'Wrong physical model, method or movable axis.',
    )
    rms, tolerance = report['force_rms'], report['force_tolerance']
    require(
        rms['unit'] == tolerance['unit'] == 'kilojoule / mole / nanometer'
        and tolerance['value'] == 10
        and 0 <= rms['value'] < float('inf')
        and report['converged'] == (rms['value'] <= tolerance['value']),
        'Inconsistent convergence evidence.',
    )
    return 'converged' if report['converged'] else 'unconverged'


def run(root, arm, pdb, output, verify):
    folder, h = inputs(root, arm, pdb)
    mol, models, _, _ = admit(folder, h)
    initial = prior.xyz(mol).copy()
    original = read(folder / 'models.json')['imports']['complex']
    final = output / 'relaxed.h5msm'
    raw = output / 'minimization.json'
    if not verify:
        output.mkdir(parents=True)
        result = MM.potential_energy_minimization(
            mol,
            prepared_model=models['complex'],
            platform='CPU',
            platform_properties={'Threads': '1'},
            method='L-BFGS',
            force_tolerance='10 kJ/(mol*nm)',
            mobile_selection='all',
            return_report=True,
            max_iterations=1000,
        )
        save(raw, result['report'])
        require(np.array_equal(prior.xyz(mol), initial), 'Source changed.')
        msm.h5msm.write(result['molecular_system'], str(final))
    report = read(raw)
    status = assess(report, original, len(initial))
    prior_energy = read(h.parent / 'relaxation.json')['report']['final_energy']
    require(
        report['initial_energy']['unit'] == prior_energy['unit']
        and abs(report['initial_energy']['value'] - prior_energy['value']) <= 1e-5,
        'Energy discontinuity at the hydrogen-only handoff.',
    )
    reopened, _, preparation, _ = admit(folder, final)
    if not verify:
        require(
            np.array_equal(prior.xyz(reopened), prior.xyz(result['molecular_system'])),
            'H5MSM changed positions.',
        )
        save(output / 'preparation.json', preparation)
    require(read(output / 'preparation.json') == preparation, 'Wrong relaxed manifest.')
    summary = dict(
        pdb=pdb,
        protein_residues=LENGTHS[arm],
        status=status,
        stop_reason=report['stop_reason'],
        iterations=report['iterations'],
        force_rms=report['force_rms'],
        source_preparation_sha256=digest(folder / 'preparation.json'),
        source_sha256=digest(h),
        minimization_sha256=digest(raw),
        relaxed_sha256=digest(final),
        geometry=geometry(mol, reopened, LENGTHS[arm], pdb),
    )
    summary = json.loads(json.dumps(summary, default=prior.encode, allow_nan=False))
    path = output / 'static.json'
    if verify:
        require(summary == read(path), 'Changed static control.')
    else:
        save(path, summary)
    print(
        pdb,
        arm,
        status,
        report['iterations'],
        report['force_rms'],
        summary['geometry']['rmsd_nm'],
        flush=True,
    )


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--verify', action='store_true')
    parser.add_argument('--arm', choices=LENGTHS)
    args = parser.parse_args()
    for arm in [args.arm] if args.arm else LENGTHS:
        for pdb in LIGANDS:
            run(args.root, arm, pdb, args.output / arm / pdb, args.verify)
