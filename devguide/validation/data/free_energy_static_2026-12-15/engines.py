"""Compare two engines on a single decoded dry frame per crystal and length."""

import argparse
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

import molsysmt as msm
import numpy as np
from relax import (
    DATA,
    LENGTHS,
    LIGANDS,
    MM,
    PUW,
    admit,
    assess,
    digest,
    inputs,
    prior,
    read,
    recipe,
    require,
    save,
)

from bindingmt.free_energy import MMGBSAResult, estimate_mm_gbsa

SINGLE = DATA / 'free_energy_lysozyme_2026-12-02'
AMBER = recipe('compare', SINGLE / 'compare.py')
REFERENCE = recipe(
    'receive_amber', DATA / 'free_energy_execution_2026-12-14' / 'receive_amber.py'
)
LIMITS = read(SINGLE / 'prescription.json')['absolute_tolerances_kJ_per_mol']
COORD_TOL = 5.1e-9


def check_positions(xyz, models, frames):
    for role in AMBER.ROLES:
        axis = models[role]['atom_map']['output_to_source_atom_indices']
        decoded = frames[role]
        require(
            decoded.shape == (len(axis), 3)
            and np.max(np.abs(decoded - xyz[axis])) <= COORD_TOL,
            f'Wrong {role} coordinates.',
        )
        require(
            np.array_equal(decoded, frames['complex'][axis]),
            f'{role} differs from the decoded complex.',
        )


def export(mol, models, output):
    frames = {}
    reports = {}
    original = prior.xyz(mol).copy()
    for role, model in models.items():
        path = output / f'{role}.inpcrd'
        data = MM.export_amber_coordinates(
            mol, model, output_filename=path, structure_index=0
        )
        report = data['report']
        axis = model['atom_map']['output_to_source_atom_indices']
        require(
            Path(data['output_filename']).resolve() == path.resolve()
            and report['file_sha256'] == digest(path)
            and all(
                report[key] == model['report'][key]
                for key in (
                    'atom_map_sha256',
                    'system_sha256',
                    'topology_sha256',
                    'carrier_sha256',
                )
            )
            and np.array_equal(report['output_to_source_atom_indices'], axis)
            and report['structure_index'] == report['chemical_state_index'] == 0
            and 0 <= report['max_abs_error_nm'] <= COORD_TOL,
            'Unverified coordinate export.',
        )
        positions = PUW.get_value(data['coordinates'], to_unit='nm')
        require(
            positions.shape == (1, len(axis), 3), 'Wrong structure or particle count.'
        )
        frames[role] = positions[0]
        reports[role] = report
    require(np.array_equal(prior.xyz(mol), original), 'Export changed the source.')
    check_positions(original, models, frames)
    save(output / 'exports.json', reports)
    decoded = msm.copy(mol)
    msm.set(
        decoded,
        element='atom',
        coordinates=PUW.quantity(frames['complex'][None, :, :], 'nm'),
    )
    path = output / 'decoded.h5msm'
    msm.h5msm.write(decoded, str(path))
    require(
        np.array_equal(prior.xyz(msm.h5msm.read(str(path))), frames['complex']),
        'Decoded complex did not round-trip.',
    )
    return path


def reference(decoded, preparation, paths, models, output, population):
    endpoint = estimate_mm_gbsa(
        decoded,
        topologies=paths,
        preparation=preparation,
        structure_indices=[0],
        experimental=True,
        platform='Reference',
        population=population,
    )
    endpoint.save(output / 'endpoint.json')
    result = MMGBSAResult.read(output / 'endpoint.json', experimental=True)
    result.verify_inputs(decoded, topologies=paths)
    document = result.to_dict()
    require(document == endpoint.to_dict(), 'Detached result changed.')
    polar = REFERENCE.companions(models)
    positions = prior.xyz(msm.h5msm.read(str(decoded)))
    roles = {}
    for role, model in polar.items():
        block = document['frames'][0]['systems'][role]
        require(
            block['unit'] == 'kJ/mol'
            and document['amber_evidence']['models'][role] == models[role]['report'],
            'Different endpoint model.',
        )
        context = msm.convert(
            model['system'], to_form='openmm.Context', platform='Reference'
        )
        xyz = msm.get(str(output / f'{role}.inpcrd'), element='atom', coordinates=True)
        axis = model['atom_map']['output_to_source_atom_indices']
        require(
            np.array_equal(PUW.get_value(xyz, to_unit='nm')[0], positions[axis]),
            'Published restart changed on readback.',
        )
        msm.set(context, element='atom', coordinates=xyz)
        term = MM.get_potential_energy(
            context, force_groups=[model['report']['gbsa_group']]
        )
        gb = PUW.get_value(term, to_unit='kJ/mol', value_type=float)
        roles[role] = {**block, 'polar_gb': gb, 'ace': block['gbsa'] - gb}
    save(output / 'polar_models.json', {role: m['report'] for role, m in polar.items()})
    return roles


def sander(paths, output):
    control = read(SINGLE / 'execution.json')['sander']
    binary = Path(shutil.which('sander')).resolve()
    settings = SINGLE / 'sander.in'
    require(
        digest(binary) == control['executable_sha256']
        and digest(settings) == control['input_sha256'],
        'Changed AMBER prescription.',
    )
    for role, path in paths.items():
        # Use short names for the executable and isolate its scratch files.
        with TemporaryDirectory(dir=output) as tmp:
            work = Path(tmp)
            for name, source in [
                ('mdin', settings),
                ('prmtop', path),
                ('inpcrd', output / f'{role}.inpcrd'),
            ]:
                shutil.copyfile(source, work / name)
            subprocess.run(
                [binary, '-i', 'mdin', '-p', 'prmtop', '-c', 'inpcrd', '-o', 'mdout'],
                cwd=work,
                check=True,
            )
            log = output / f'{role}.out'
            shutil.copyfile(work / 'mdout', log)
    return read_sander(output)


def read_sander(output):
    require(__debug__, 'The original sander parser needs assertions enabled.')
    roles = {}
    for role in AMBER.ROLES:
        terms = AMBER.sander_terms(output / f'{role}.out')
        roles[role] = dict(
            mm=AMBER.kj(sum(terms[k] for k in AMBER.MM_TERMS)),
            polar_gb=AMBER.kj(terms['EGB']),
        )
    return roles


def compare(amber, openmm):
    offsets = {
        role: {key: amber[role][key] - openmm[role][key] for key in ('mm', 'polar_gb')}
        for role in AMBER.ROLES
    }
    signed = {
        key: AMBER.delta(amber, key) - AMBER.delta(openmm, key)
        for key in ('mm', 'polar_gb')
    }
    passed = all(
        abs(v) <= LIMITS['sander_mm_and_polar_each_role']
        for row in offsets.values()
        for v in row.values()
    ) and all(
        abs(v) <= LIMITS['sander_mm_and_polar_each_difference'] for v in signed.values()
    )
    return dict(
        unit='kJ/mol',
        sander=amber,
        openmm=openmm,
        role_offsets=offsets,
        delta_offsets=signed,
        passed=passed,
    )


def run(root, output, static, arm, pdb):
    folder, h = inputs(root, arm, pdb)
    src = static / arm / pdb
    row = read(src / 'static.json')
    path = src / 'relaxed.h5msm'
    require(
        row['source_sha256'] == digest(h)
        and row['relaxed_sha256'] == digest(path)
        and row['pdb'] == pdb
        and row['protein_residues'] == LENGTHS[arm],
        'Different static input.',
    )
    report = src / 'minimization.json'
    require(digest(report) == row['minimization_sha256'], 'Changed stopping record.')
    original = read(folder / 'models.json')['imports']['complex']
    stage = assess(
        read(report),
        original,
        read(folder / 'preparation.json')['atom_maps']['complex']['n_source_atoms'],
    )
    require(stage == row['status'], 'Wrong convergence label.')
    mol, models, _, _ = admit(folder, path)
    output.mkdir(parents=True)
    decoded = export(mol, models, output)
    _, refmodels, preparation, paths = admit(folder, decoded)
    save(output / 'preparation.json', preparation)
    population = (
        f'{pdb} {LENGTHS[arm]} residues, {stage}, single decoded engine control'
    )
    openmm = reference(decoded, preparation, paths, refmodels, output, population)
    amber = sander(paths, output)
    result = compare(amber, openmm)
    result.update(
        stage=stage,
        pdb=pdb,
        protein_residues=LENGTHS[arm],
        source_sha256=digest(path),
        decoded_sha256=digest(decoded),
    )
    save(output / 'comparison.json', result)
    print(population, result['passed'], result['delta_offsets'], flush=True)
    return result['passed']


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--static', type=Path, required=True)
    parser.add_argument('--arm', choices=LENGTHS)
    args = parser.parse_args()
    require(__debug__, 'The original sander parser needs assertions enabled.')
    passed = [
        run(args.root, args.output / arm / pdb, args.static, arm, pdb)
        for arm in ([args.arm] if args.arm else LENGTHS)
        for pdb in LIGANDS
    ]
    require(all(passed), 'An MM or polar OBC2 difference exceeded its limit.')
