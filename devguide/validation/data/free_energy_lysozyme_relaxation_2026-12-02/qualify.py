"""Compare each frozen relaxation frame with AMBER sander and a direct pair sum."""

import argparse
import json
import runpy
import subprocess
from hashlib import file_digest
from math import fsum
from pathlib import Path

import molsysmt as msm
import numpy as np
import parmed

from bindingmt.free_energy import validate_mm_gbsa_preparation

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / 'free_energy_lysozyme_2026-12-02'
AMBER = runpy.run_path(str(ORIGINAL / 'compare.py'))
PAIR_SUM = runpy.run_path(str(ORIGINAL / 'openmm_reference.py'))['cross_pair_energies']
ROLES = ('complex', 'receptor', 'ligand')
ENERGIES = ('mm', 'gbsa', 'total')


def digest(path):
    with path.open('rb') as stream:
        return file_digest(stream, 'sha256').hexdigest()


def difference(roles, term):
    return fsum(
        (roles['complex'][term], -roles['receptor'][term], -roles['ligand'][term])
    )


def amber_frame(base, carrier, axes, index, sander, work):
    rows, raw, restarts = {}, {}, {}
    for role, axis in axes.items():
        coordinates = msm.get(
            carrier,
            element='atom',
            selection=axis,
            structure_indices=[index],
            coordinates=True,
        )
        angstroms = np.asarray(
            msm.pyunitwizard.get_value(coordinates, to_unit='angstrom')
        )
        restart = parmed.amber.Rst7(
            natom=len(axis), title=f'p-xylene frame {index}, {role}'
        )
        restart.coordinates = angstroms
        coordinate_file = work / f'{index}-{role}.ncrst'
        restart.write(str(coordinate_file), netcdf=True)
        assert np.array_equal(
            parmed.amber.Rst7.open(str(coordinate_file)).coordinates, angstroms
        )
        restarts[role] = digest(coordinate_file)
        topology = base / f'{role}.prmtop'
        if role == 'complex':
            complex_parm = parmed.load_file(str(topology), xyz=str(coordinate_file))
            assert np.array_equal(complex_parm.coordinates, angstroms[0])
            pairs = PAIR_SUM(complex_parm, len(axes['receptor']))
        name = f'{index}-{role}'
        subprocess.run(
            [
                str(sander),
                '-i',
                str(ORIGINAL / 'sander.in'),
                '-o',
                f'{name}.out',
                '-p',
                str(topology),
                '-c',
                str(coordinate_file),
                '-r',
                f'{name}.rst',
                '-inf',
                f'{name}.info',
            ],
            cwd=work,
            check=True,
        )
        terms = raw[role] = AMBER['sander_terms'](work / f'{name}.out')
        rows[role] = {
            'mm': AMBER['kj'](fsum(terms[k] for k in AMBER['MM_TERMS'])),
            'polar_gb': AMBER['kj'](terms['EGB']),
        }
    return rows, raw, pairs, restarts


def qualify(base, series, sander, work):
    spec = json.loads((HERE / 'prescription.json').read_bytes())
    order, bounds = spec['requested_order'], spec['checks']
    manifest_path = series / 'preparation.json'
    manifest = json.loads(manifest_path.read_bytes())
    carrier_path = series / 'series.h5msm'
    axes = validate_mm_gbsa_preparation(
        carrier_path,
        topologies={r: base / f'{r}.prmtop' for r in ROLES},
        preparation=manifest,
        structure_indices=order,
        experimental=True,
    )['carrier_atom_indices']
    rows = {}
    for platform, name in [
        ('CUDA', 'cuda.json'),
        ('Reference', 'reference-frames.json'),
    ]:
        measured = json.loads((series / name).read_bytes())
        assert measured['platform'] == platform and measured['unit'] == 'kJ/mol'
        assert measured['preparation_sha256'] == digest(manifest_path)
        assert measured['carrier_sha256'] == digest(carrier_path)
        assert measured['topology_sha256'] == {
            r: manifest['input_sha256'][r] for r in ROLES
        }
        assert [row['structure_index'] for row in measured['structures']] == order
        assert all(row['chemical_state_index'] == 0 for row in measured['structures'])
        rows[platform] = {
            row['structure_index']: row['roles'] for row in measured['structures']
        }
    single = json.loads((base / 'reference.json').read_bytes())
    parent_limits = json.loads(
        (
            HERE.parent
            / 'free_energy_lysozyme_positive_2026-12-02'
            / 'prescription.json'
        ).read_bytes()
    )['absolute_tolerances_kJ_per_mol']
    initial_error = max(
        abs(value - single['roles'][r][t])
        for r in ROLES
        for t, value in rows['Reference'][0][r].items()
    )
    carrier = msm.h5msm.read(str(carrier_path))
    receptor_heavy = msm.select(
        carrier, selection='group_name!="TMP" and atom_type!="H"'
    )
    ligand_heavy = msm.select(carrier, selection='group_name=="TMP" and atom_type!="H"')
    frames = []
    for index in order:
        amber, raw, pairs, restarts = amber_frame(
            base, carrier, axes, index, sander, work
        )
        gpu, cpu = rows['CUDA'][index], rows['Reference'][index]
        delta = {
            name: {t: difference(by_frame[index], t) for t in cpu['complex']}
            for name, by_frame in rows.items()
        }
        cuda_role = max(abs(gpu[r][t] - cpu[r][t]) for r in ROLES for t in ENERGIES)
        cuda_delta = max(
            abs(delta['CUDA'][t] - delta['Reference'][t]) for t in ENERGIES
        )
        pair_error = delta['Reference']['mm'] - pairs['mm']
        amber_delta = {t: difference(amber, t) for t in ('mm', 'polar_gb')}
        amber_errors = {}
        for name, roles in [('CUDA', gpu), ('Reference', cpu)]:
            amber_errors[name] = {
                'max_abs_role': max(
                    abs(roles[r][t] - amber[r][t]) for r in ROLES for t in amber_delta
                ),
                'signed_difference': {
                    t: delta[name][t] - value for t, value in amber_delta.items()
                },
            }
        checks = {
            'reference_pair_sum': abs(pair_error)
            <= bounds['reference_pairs_abs_kJ_per_mol'],
            'cuda_role_energies': cuda_role
            <= bounds['cuda_vs_reference_each_role_MM_GBSA_total_abs_kJ_per_mol'],
            'cuda_signed_terms': cuda_delta
            <= bounds['cuda_vs_reference_each_signed_MM_GBSA_total_abs_kJ_per_mol'],
            'independent_sander_roles': all(
                error['max_abs_role']
                <= bounds[
                    'sander_vs_each_platform_MM_and_polar_each_role_abs_kJ_per_mol'
                ]
                for error in amber_errors.values()
            ),
            'independent_sander_differences': all(
                abs(v)
                <= bounds[
                    'sander_vs_each_platform_MM_and_polar_each_signed_difference_abs_kJ_per_mol'
                ]
                for error in amber_errors.values()
                for v in error['signed_difference'].values()
            ),
        }
        distances = msm.structure.get_distances(
            carrier,
            selection=receptor_heavy,
            selection_2=ligand_heavy,
            structure_indices=[index],
            structure_indices_2=[index],
            pbc=False,
        )
        frames.append(
            {
                'structure_index': index,
                'delta': delta,
                'direct_cross_pairs': pairs,
                'reference_mm_minus_pairs': pair_error,
                'max_abs_cuda_reference_role': cuda_role,
                'max_abs_cuda_reference_signed': cuda_delta,
                'sander_roles': amber,
                'sander_signed': amber_delta,
                'sander_printed_kcal_per_mol': raw,
                'openmm_minus_sander': amber_errors,
                'amber_restart_sha256': restarts,
                'checks': checks,
                'minimum_interpartner_heavy_distance_nm': float(
                    np.min(msm.pyunitwizard.get_value(distances, to_unit='nm'))
                ),
            }
        )
    passed = initial_error <= parent_limits['openmm_reference_replay_role'] and all(
        all(f['checks'].values()) for f in frames
    )
    return {
        'passed': passed,
        'unit': 'kJ/mol',
        'frame_0_max_abs_error_vs_frozen_reference': initial_error,
        'prescription_sha256': digest(HERE / 'prescription.json'),
        'series_sha256': digest(carrier_path),
        'energy_files_sha256': {
            'CUDA': digest(series / 'cuda.json'),
            'Reference': digest(series / 'reference-frames.json'),
        },
        'sander_sha256': digest(sander),
        'sander_input_sha256': digest(ORIGINAL / 'sander.in'),
        'frames': frames,
    }


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ('base', 'series', 'sander', 'work', 'output'):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    args.work.mkdir()
    receipt = qualify(
        args.base.resolve(),
        args.series.resolve(),
        args.sander.resolve(),
        args.work.resolve(),
    )
    with args.output.open('x') as stream:
        stream.write(json.dumps(receipt, indent=2, allow_nan=False) + '\n')
    raise SystemExit(0 if receipt['passed'] else 1)
