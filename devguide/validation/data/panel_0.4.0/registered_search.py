"""Register exact panel inputs and audit or evaluate a retained search row."""

import argparse
import importlib
import inspect
import itertools
import json
import platform
import subprocess
import sys
import time
from importlib.metadata import version
from pathlib import Path

import molsysmt as msm
import numpy as np
from apply_models import save
from molsysmt import _rust
from molsysmt import pyunitwizard as puw
from prepare_inputs import PREPARATION
from recover_assembly import digest, get, git

import bindingmt as bmt

ARMS = ('rigid', 'cut')
LIMIT_SECONDS = 600
RMSD_CUTOFF = '2 angstrom'
EDITABLE_PROVIDERS = ('argdigest', 'depdigest', 'pyunitwizard', 'smonitor')
RUNTIME_DISTRIBUTIONS = (*EDITABLE_PROVIDERS, 'h5py', 'numpy', 'pint', 'rdkit')


def read(path):
    return json.loads(path.read_text())


def artifact(path, expected=None):
    sha = digest(path.read_bytes())
    if expected is not None:
        assert sha == expected, path
    return {'path': str(path.resolve()), 'sha256': sha}


def open_artifact(record):
    path = Path(record['path'])
    artifact(path, record['sha256'])
    return path


def input_case(observed_path, receptor_path, ligand_path):
    observed, rec, lig = map(read, (observed_path, receptor_path, ligand_path))
    assert observed['case'] == rec['case'] == lig['case']
    assert rec['engine_attempts'] == lig['engine_attempts'] == 0
    for receipt in (rec, lig):
        assert receipt['molsysmt_commit'] == observed['molsysmt_commit']
        assert (
            receipt['molsysmt_extension_sha256']
            == observed['molsysmt_extension_sha256']
        )
    assert observed['molsysmt_extension_sha256'] == digest(
        Path(_rust.__file__).read_bytes()
    )
    assert observed['molsysmt_commit'] == git(
        Path(msm.__file__).resolve().parents[1], 'rev-parse', 'HEAD'
    )
    receptor = rec['preparation']
    ligand = lig['preparation']
    for result in (receptor['receptor'], *(ligand[arm] for arm in ARMS)):
        assert result['charge_audit']['assessment'] == 'consistent'
        assert result['bindingmt_preparation_assessment'] == 'unassessed'
    return {
        'entry': observed['case'],
        'observed': artifact(observed_path),
        'observed_h5msm': artifact(
            observed_path.with_name('observed.h5msm'), observed['observed_h5msm_sha256']
        ),
        'receptor_summary': artifact(receptor_path),
        'ligand_summary': artifact(ligand_path),
        'expanded_receptor': artifact(
            receptor_path.with_name('expanded.h5msm'),
            receptor['hydrogen']['expanded_h5msm_sha256'],
        ),
        'expanded_ligand': artifact(
            ligand_path.with_name('expanded.h5msm'),
            ligand['hydrogen']['expanded_h5msm_sha256'],
        ),
        'receptor_pdbqt': artifact(
            receptor_path.with_name('receptor.pdbqt'), receptor['receptor']['sha256']
        ),
        'ligand_pdbqt': {
            arm: artifact(ligand_path.with_name(f'{arm}.pdbqt'), ligand[arm]['sha256'])
            for arm in ARMS
        },
        'written_to_observed': {
            arm: artifact(
                ligand_path.with_name(f'{arm}-to-observed.json'),
                ligand[arm]['written_to_observed_sha256'],
            )
            for arm in ARMS
        },
        'writer_map': {
            arm: artifact(
                ligand_path.with_name(f'{arm}-writer-map.json'),
                ligand[arm]['writer_map_sha256'],
            )
            for arm in ARMS
        },
        'cuts': ligand['cuts_on_expanded_axis'],
        'box': ligand['box'],
        'box_lengths_angstrom': ligand['box_lengths_angstrom'],
        'box_axes_above_30_angstrom': ligand['box_axes_above_30_angstrom'],
    }


def prepared_problem(case, arm):
    entry = case['entry']
    receptor = bmt.prepare_receptor(
        msm.h5msm.read(open_artifact(case['expanded_receptor'])),
        state_id=f'{entry}-declared-receptor',
        **PREPARATION,
    )
    ligand = bmt.prepare_ligand(
        msm.h5msm.read(open_artifact(case['expanded_ligand'])),
        state_id=f'{entry}-declared-ligand',
        active_torsion_bonds=[tuple(pair) for pair in case['cuts']]
        if arm == 'cut'
        else [],
        **PREPARATION,
    )
    for prepared, frozen in (
        (receptor, case['receptor_pdbqt']),
        (ligand, case['ligand_pdbqt'][arm]),
    ):
        assert prepared.to_pdbqt().encode('ascii') == open_artifact(frozen).read_bytes()
        assert not bmt.assess_preparation(prepared)['provisional_reasons']
    return bmt.DockingProblem(receptor, ligand, bmt.BoxRegion.from_dict(case['box']))


def load_vina(python_dir):
    sys.path.insert(0, str(python_dir.resolve()))
    import vina
    from vina import _vina_wrapper

    return vina, artifact(Path(_vina_wrapper.__file__))


def provider_checkouts():
    return {
        name: git(
            Path(importlib.import_module(name).__file__).resolve().parents[1],
            'rev-parse',
            'HEAD',
        )
        for name in EDITABLE_PROVIDERS
    }


def vina_libraries(extension):
    resolved = subprocess.check_output(['ldd', extension['path']], text=True)
    assert 'not found' not in resolved
    return [
        artifact(Path(line.split('=>', maxsplit=1)[1].split()[0]))
        for line in resolved.splitlines()
        if '=> /' in line
    ]


def register(args):
    cases = {
        '1HSG': input_case(*args.hsg),
        '1STP': input_case(*args.stp),
    }
    assert all(entry == case['entry'] for entry, case in cases.items())
    vina, extension = load_vina(args.vina_python_dir)
    native = {}
    for entry, case in cases.items():
        box = bmt.BoxRegion.from_dict(case['box']).to_backend_box(unit='angstrom')
        for arm in ARMS:
            check = vina.Vina(sf_name='vina', cpu=1, seed=7, verbosity=0)
            check.set_receptor(
                rigid_pdbqt_filename=str(open_artifact(case['receptor_pdbqt']))
            )
            check.set_ligand_from_string(
                open_artifact(case['ligand_pdbqt'][arm]).read_text()
            )
            native[entry + '/' + arm] = {
                'input_parsing': 'accepted',
                'backend_box_angstrom_rounded': {
                    key: [round(float(v), 6) for v in box[key]]
                    for key in ('center', 'size')
                },
            }
    rows = []
    for entry, arm, seed, effort in itertools.product(
        cases, ARMS, (7, 42, 2026), (1, 8)
    ):
        protocol = bmt.VinaProtocol(
            scoring='vina',
            cpu=1,
            seed=seed,
            exhaustiveness=effort,
            n_poses=9,
            energy_range='3 kcal/mol',
            capture_backend_inputs=True,
        )
        rows.append(
            {
                'case': entry,
                'arm': arm,
                'seed': seed,
                'exhaustiveness': effort,
                'protocol': protocol.to_dict(),
                'row_limit_seconds': LIMIT_SECONDS,
                'status': 'eligible_unattempted',
            }
        )
    result = {
        'owner_issue': 'https://git.uibcdf.org/MolI/bindingmt/issues/8',
        'cases': cases,
        'rows': rows,
        'native_input_checks': native,
        'producer': artifact(Path(__file__)),
        'preparation_producer': artifact(Path(__file__).with_name('prepare_inputs.py')),
        'environment': {
            'python': sys.version,
            'interpreter': str(Path(sys.executable).resolve()),
            'platform': platform.platform(),
            'bindingmt_checkout': git(
                Path(bmt.__file__).resolve().parents[1], 'rev-parse', 'HEAD'
            ),
            'bindingmt_runtime_tree': git(
                Path(bmt.__file__).resolve().parents[1], 'rev-parse', 'HEAD:bindingmt'
            ),
            'molsysmt_checkout': git(
                Path(msm.__file__).resolve().parents[1], 'rev-parse', 'HEAD'
            ),
            'molsysmt_extension': artifact(Path(_rust.__file__)),
            'provider_checkouts': provider_checkouts(),
            'distributions': {name: version(name) for name in RUNTIME_DISTRIBUTIONS},
            'unit_form': puw.configure.get_default_form(),
            'standard_units': puw.configure.get_standard_units(),
        },
        'vina': {
            'version': vina.__version__,
            'extension': extension,
            'linked_libraries': vina_libraries(extension),
            'python_dir': str(args.vina_python_dir.resolve()),
            'native_defaults': {
                name: str(inspect.signature(getattr(vina.Vina, name)))
                for name in ('compute_vina_maps', 'dock', 'poses', 'energies')
            },
        },
        'evaluation': {
            'rmsd_cutoff': RMSD_CUTOFF,
            'top_n': [1, 5],
            'alignment': False,
            'symmetry': False,
            'frame': 'original receptor coordinates',
        },
        'planned_rows': len(rows),
        'attempted': 0,
    }
    with args.registration.open('x') as stream:
        json.dump(result, stream, indent=2)
        stream.write('\n')


def execute(registration, row, output):
    environment = registration['environment']
    assert sys.version == environment['python']
    assert str(Path(sys.executable).resolve()) == environment['interpreter']
    assert all(
        version(name) == value for name, value in environment['distributions'].items()
    )
    assert provider_checkouts() == environment['provider_checkouts']
    bmt_root = Path(bmt.__file__).resolve().parents[1]
    assert (
        git(bmt_root, 'rev-parse', 'HEAD:bindingmt')
        == environment['bindingmt_runtime_tree']
    )
    assert not git(bmt_root, 'status', '--porcelain', '--', 'bindingmt')
    assert puw.configure.get_default_form() == environment['unit_form']
    assert puw.configure.get_standard_units() == environment['standard_units']
    assert (
        git(Path(msm.__file__).resolve().parents[1], 'rev-parse', 'HEAD')
        == environment['molsysmt_checkout']
    )
    assert (
        digest(Path(_rust.__file__).read_bytes())
        == environment['molsysmt_extension']['sha256']
    )
    assert digest(Path(__file__).read_bytes()) == registration['producer']['sha256']
    open_artifact(registration['preparation_producer'])
    vina, extension = load_vina(Path(registration['vina']['python_dir']))
    assert extension['sha256'] == registration['vina']['extension']['sha256']
    assert vina_libraries(extension) == registration['vina']['linked_libraries']
    assert vina.__version__ == registration['vina']['version']
    case = registration['cases'][row['case']]
    problem = prepared_problem(case, row['arm'])
    protocol = bmt.VinaProtocol.from_dict(row['protocol'])
    save(output, 'dispatch', row)
    start = time.monotonic()
    result = bmt.dock(problem, protocol)
    result_path = output / 'result.json'
    save(output, 'result', result.to_dict())
    save(
        output,
        'engine-return',
        {
            'seconds': time.monotonic() - start,
            'result_sha256': digest(result_path.read_bytes()),
        },
    )
    evaluate(registration, row, result_path, output)


def evaluate(registration, row, result_path, output):
    case = registration['cases'][row['case']]
    target = read(open_artifact(case['observed']))['verified']['target_atom_indices']
    written_to_observed = read(open_artifact(case['written_to_observed'][row['arm']]))
    indices = [written_to_observed.index(index) for index in target]
    written_order = read(open_artifact(case['writer_map'][row['arm']]))[
        'output_to_source_atom_indices'
    ]
    saved = read(result_path)
    audit = bmt.audit_result(saved)
    artifacts = saved['provenance']['backend_artifacts']
    sizes = bmt.verify_captured_inputs(artifacts)
    assert audit['status'] != 'inconsistent'
    assert artifacts['receptor']['sha256'] == case['receptor_pdbqt']['sha256']
    assert artifacts['partner']['sha256'] == case['ligand_pdbqt'][row['arm']]['sha256']
    result = bmt.DockingResult.from_dict(saved)
    if result.poses:
        reading = result.provenance['backend_output']['pose_reading']
        assert reading['method'] == 'molsysmt.form.string_pdbqt_text.read_poses'
        completed_export = reading['report']['export_map']
        assert (
            completed_export['payload_sha256']
            == case['ligand_pdbqt'][row['arm']]['sha256']
        )
        assert completed_export['output_to_source_atom_indices'] == written_order
    poses = []
    for pose in result.poses:
        assert pose.metadata['pose_atom_order'] == 'verified_pdbqt_order'
        assert pose.metadata['prepared_atom_indices'] == written_order
        coords_nm = puw.get_value(pose.coordinates, to_unit='nm')
        assert len(coords_nm) == len(written_order)
        poses.append(
            bmt.DockingPose(
                coordinates=puw.quantity(np.asarray(coords_nm)[indices], 'nm'),
                scores=pose.scores,
                rank=pose.rank,
                pose_id=pose.pose_id,
                partner_state_id=pose.partner_state_id,
                receptor_state_id=pose.receptor_state_id,
                score_definitions=pose.metadata.get('score_definitions'),
            )
        )
    comparison = bmt.DockingResult(
        poses,
        problem_info=result.problem_info,
        protocol_info=result.protocol_info,
        provenance=result.provenance,
    )
    reference = msm.h5msm.read(open_artifact(case['observed_h5msm']))
    coordinates = get(
        reference, selection=np.asarray(target), coordinates=True, structure_indices=0
    )[0]
    report = bmt.evaluate_redocking(
        comparison,
        coordinates,
        rmsd_cutoff=RMSD_CUTOFF,
        top_n=(1, 5),
        reference_info={
            'observed_h5msm_sha256': case['observed_h5msm']['sha256'],
            'parent_result_sha256': digest(result_path.read_bytes()),
            'atom_map_sha256': case['written_to_observed'][row['arm']]['sha256'],
            'pose_written_indices': indices,
            'observed_atom_indices': target,
        },
    )
    assert 'symmetry_evaluation' not in report
    save(output, 'audit', {'audit': audit, 'captured_input_sizes': sizes})
    save(output, 'redocking', report)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    preflight = commands.add_parser('register')
    preflight.add_argument('registration', type=Path)
    preflight.add_argument('--vina-python-dir', type=Path, required=True)
    for name in ('hsg', 'stp'):
        preflight.add_argument(
            f'--{name}',
            nargs=3,
            type=Path,
            required=True,
            metavar=('OBSERVED', 'RECEPTOR', 'LIGAND'),
        )
    for command in ('execute', 'evaluate'):
        entry = commands.add_parser(command)
        entry.add_argument('registration', type=Path)
        entry.add_argument('index', type=int)
        if command == 'evaluate':
            entry.add_argument('result', type=Path)
        entry.add_argument('output', type=Path)
    args = parser.parse_args()
    if args.command == 'register':
        register(args)
        return
    registration = read(args.registration)
    assert 0 <= args.index < len(registration['rows'])
    args.output.mkdir()
    row = registration['rows'][args.index]
    if args.command == 'execute':
        execute(registration, row, args.output)
    else:
        evaluate(registration, row, args.result, args.output)


if __name__ == '__main__':
    main()
