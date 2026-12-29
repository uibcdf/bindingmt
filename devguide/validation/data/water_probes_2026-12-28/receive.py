"""Receive MolSysMT's explicit hydrated PDBQT projection in the paired AD4 control."""

import argparse
import json
from hashlib import sha256
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory

import molsysmt as msm
import numpy as np
import pyunitwizard as puw
import recorda
from pyunitwizard.record import QuantityRecord

import bindingmt as bmt
from bindingmt.engines.vina import _verify_pose_coordinates

HERE = Path(__file__).resolve().parent
MAPS = HERE.parent / 'autodock4_maps_2026-12-28/maps.json'


def project(path, count):
    raw = path.read_bytes()
    data, receipt = msm.form.file_pdbqt.read_hydrated_poses(path, return_recorda=True)
    text = data['physical_pdbqt_text']
    report = data['report']
    axis = list(range(count))
    assert report['schema_version'] == 'molsysmt.pdbqt_hydrated_poses@1'
    assert report['source_sha256'] == sha256(raw).hexdigest()
    assert (
        report['physical_sha256']
        == sha256(text.removeprefix('pdbqt_text:').encode()).hexdigest()
    )
    assert report['physical_atom_serials'] == [*range(1, 13), 14]
    assert report['physical_atom_index_to_input_row'] == [*range(12), 13]
    assert report['input_row_to_physical_atom_index'] == [*range(12), None, 12, None]
    assert report['coordinate_unit'] == 'nm' and len(report['poses']) == count
    assert msm.get(text, n_atoms=True) == 13
    assert msm.get(text, element='atom', atom_ff_type=True)[-1] == 'HD'
    assert 'REMARK H PARENT 2 14' in text
    original = 'pdbqt_text:' + raw.decode()
    assert msm.form.string_pdbqt_text.read_hydrated_poses(original) == data
    reopened = recorda.inspect_operation(receipt.journal_path, receipt.operation_id)
    outputs = reopened.operations[0]['outputs']
    assert outputs['input_structure_indices']['indices'] == axis
    details = outputs['hydrated_pdbqt']
    assert details['n_physical_atoms'] == 13 and details['n_sites_per_structure'] == 2
    for name in ('source_sha256', 'physical_sha256'):
        assert details[name] == report[name]
    assert path.read_bytes() == raw
    xyz = puw.get_value(
        msm.get(text, element='atom', coordinates=True), to_unit='angstrom'
    )
    full = np.empty((count, 15, 3))
    full[:, report['physical_atom_index_to_input_row']] = xyz
    for i, pose in enumerate(report['poses']):
        sites = pose['sites']
        assert [s['serial'] for s in sites] == [13, 15]
        assert [s['input_row_index'] for s in sites] == [12, 14]
        assert [s['branch_serials'] for s in sites] == [[1, 7], [2, 14]]
        assert all(s['atom_ff_type'] == 'W' for s in sites)
        for site in sites:
            full[i, site['input_row_index']] = puw.get_value(
                puw.quantity(site['coordinates_nm'], report['coordinate_unit']),
                to_unit='angstrom',
            )
    if count == 2:
        reversed_data = msm.form.string_pdbqt_text.read_hydrated_poses(
            original, structure_indices=[1, 0]
        )
        poses = reversed_data['report']['poses']
        assert [p['model_id'] for p in poses] == ['2', '1']
        assert [p['sites'] for p in poses] == [
            p['sites'] for p in report['poses'][::-1]
        ]
        flipped = msm.get(
            reversed_data['physical_pdbqt_text'], element='atom', coordinates=True
        )
        np.testing.assert_allclose(
            puw.get_value(flipped, to_unit='angstrom'), xyz[::-1], atol=1e-10, rtol=0
        )
    print(
        path.name,
        report['physical_sha256'],
        details['n_physical_atoms'],
        len(report['poses']),
    )
    return text, report, full


def run(reference, output):
    import vina

    assert vina.__version__ == '1.2.7'
    baseline = json.loads((HERE / 'control.json').read_bytes())
    maps = json.loads(MAPS.read_bytes())
    assert sha256(MAPS.read_bytes()).hexdigest() == baseline['map_report_sha256']
    ligand = reference / '1uw6_ligand.pdbqt'
    physical, incoming, _ = project(ligand, 1)
    assert incoming['source_sha256'] == baseline['hydrated']['ligand_sha256']
    assert incoming['physical_sha256'] == baseline['dry']['ligand_sha256']
    systems = {}
    for mode in ('dry', 'hydrated'):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            expected = maps['sha256'].copy()
            if mode == 'dry':
                del expected['1uw6_receptor.W.map']
            for name in expected:
                copyfile(reference / name, folder / name)
            prefix = folder / maps['map_prefix']
            checked = bmt.validate_autodock4_maps(
                prefix,
                receptor_pdbqt=folder / maps['receptor_pdbqt'],
                ligand_types=maps['ligand_types'],
                hydrated=mode == 'hydrated',
                expected_sha256=expected,
            )
            assert checked['map_types'] == baseline[mode]['map_types']
            path = folder / ligand.name
            path.write_bytes(
                physical.removeprefix('pdbqt_text:').encode()
                if mode == 'dry'
                else ligand.read_bytes()
            )
            assert (
                sha256(path.read_bytes()).hexdigest() == baseline[mode]['ligand_sha256']
            )
            engine = vina.Vina(sf_name='ad4', cpu=1, seed=123, verbosity=0)
            engine.set_ligand_from_file(str(path))
            engine.load_maps(str(prefix))
            engine.dock(exhaustiveness=1, n_poses=2)
            raw = engine.poses(n_poses=2, energy_range=3.0).encode()
            assert sha256(raw).hexdigest() == baseline[mode]['raw_sha256']
            numeric = engine.poses(n_poses=2, energy_range=3.0, coordinates_only=True)
            if mode == 'hydrated':
                poses = folder / 'poses.pdbqt'
                poses.write_bytes(raw)
                text, returned, ordered = project(poses, 2)
                for key in (
                    'physical_atom_serials',
                    'physical_atom_index_to_input_row',
                    'input_row_to_physical_atom_index',
                ):
                    assert returned[key] == incoming[key]
            else:
                text = 'pdbqt_text:' + raw.decode()
                ordered = puw.get_value(
                    msm.get(text, element='atom', coordinates=True), to_unit='angstrom'
                )
            _verify_pose_coordinates(ordered, numeric)
            # Compare each result to the submitted physical ligand in written order.
            for field in ('atom_id', 'atom_name', 'atom_ff_type', 'partial_charge'):
                original = msm.get(physical, element='atom', **{field: True})
                actual = msm.get(text, element='atom', **{field: True})
                np.testing.assert_array_equal(actual, original)
            tree = msm.form.string_pdbqt_text.get_torsion_tree(text)
            assert tree['atom_ids'][tree['branch_atom_pairs']].tolist() == [
                ['1', '7'],
                ['2', '14'],
            ]
            systems[mode] = msm.get(text, element='atom', coordinates=True)
            print(mode, sha256(raw).hexdigest(), numeric.shape)

    # Dry models are rows, hydrated models are columns. No spatial fit.
    report = dict(
        control_sha256=sha256((HERE / 'control.json').read_bytes()).hexdigest(),
        physical_ligand_sha256=incoming['physical_sha256'],
        physical_poses_sha256=returned['physical_sha256'],
        physical_atom_serials=returned['physical_atom_serials'],
        input_row_to_physical_atom_index=returned['input_row_to_physical_atom_index'],
        model_ids=[p['model_id'] for p in returned['poses']],
        site_serials=[s['serial'] for s in incoming['poses'][0]['sites']],
        site_branches=[s['branch_serials'] for s in incoming['poses'][0]['sites']],
        site_positions=QuantityRecord.from_quantity(
            puw.quantity(
                [[s['coordinates_nm'] for s in p['sites']] for p in returned['poses']],
                returned['coordinate_unit'],
            ),
            field='bindingmt.ad4.site_positions',
        ).to_dict(),
    )
    for field, count in [('heavy', 12), ('physical', 13)]:
        axis = list(range(count))
        columns = []
        for j in range(2):
            q = msm.structure.get_rmsd(
                systems['dry'],
                selection=axis,
                reference_molecular_system=systems['hydrated'],
                reference_selection=axis,
                reference_structure_index=j,
                num_threads=1,
                use_gpu=False,
            )
            columns.append(puw.get_value(q, to_unit='angstrom'))
        rmsd = np.column_stack(columns)
        print(field, rmsd)
        assert rmsd.shape == (2, 2) and np.isfinite(rmsd).all()
        report[field] = QuantityRecord.from_quantity(
            puw.quantity(np.round(rmsd, 6), 'angstrom'),
            field='bindingmt.ad4.rmsd.' + field,
        ).to_dict()
    output.write_text(json.dumps(report, indent=2) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('reference', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    run(args.reference, args.output)
