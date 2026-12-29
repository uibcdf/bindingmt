"""Fixed-input, external AD4 control for the official hydrated 1UW6 example."""

import argparse
import json
from hashlib import sha256
from pathlib import Path
from shutil import copyfile

import molsysmt as msm
import numpy as np
import pyunitwizard as puw
from pyunitwizard.record import QuantityRecord

import bindingmt as bmt
from bindingmt.engines.vina import _verify_pose_coordinates

HERE = Path(__file__).resolve().parent
MAPS = HERE.parent / 'autodock4_maps_2026-12-28/maps.json'
LIGAND = '1uw6_ligand.pdbqt'
WET = 'd4f80a938e3348c537d98770d7b65ec20908025275c55b24c61448e97565d5ac'
DRY = 'e3c17ad52ce709a11cef464f699f7b5b6464c1ae7344f33aadf6917a1d7e5428'
RAW = {
    'dry': 'e591ef0c419a54539b20ebac0d04c06d7d8f3296d233d3f8e52660925c85689d',
    'hydrated': 'dd6621344aaded47e8e8d9f77816077ac0b6325a5726cd4dd0b5d2cfb51648c5',
}


def physical_tree(path):
    tree = msm.form.file_pdbqt.get_torsion_tree(str(path))
    ids = tree['atom_ids'].tolist()
    assert list(map(int, ids)) == [*range(1, 13), 14]
    pairs = tree['atom_ids'][tree['branch_atom_pairs']].tolist()
    assert pairs == [['1', '7'], ['2', '14']] and tree['torsdof'] == 2
    assert tree['fragment_offsets'].tolist() == [0, 6, 12, 13]
    types = msm.get(str(path), element='atom', atom_ff_type=True).tolist()
    assert types == 'C N C C C C A A A NA A A HD'.split()
    return dict(atom_ids=ids, branches=pairs, torsdof=2, types=types)


def run(reference, output):
    import vina

    assert vina.__version__ == '1.2.7'
    payload = MAPS.read_bytes()
    assert (
        sha256(payload).hexdigest()
        == 'e275d5a16969e00214a355e202036b88d9f89125e1f8ab8c2b74280d0e913770'
    )
    inventory = json.loads(payload)
    wet = (reference / LIGAND).read_bytes()
    assert sha256(wet).hexdigest() == WET
    # Only these exact bytes have been reviewed. Lines 19 and 23 are W
    # serials 13 and 15. Preserve every other byte including H serial 14.
    lines = wet.splitlines(keepends=True)
    dry = b''.join(lines[:18] + lines[19:22] + lines[23:])
    assert sha256(dry).hexdigest() == DRY
    output.mkdir()
    search = dict(exhaustiveness=1, n_poses=2)
    read = dict(n_poses=2, energy_range=3.0)
    result = dict(
        map_report_sha256=sha256(payload).hexdigest(),
        vina=vina.__version__,
        scoring='ad4',
        seed=123,
        cpu=1,
        search=search,
        energy_range=QuantityRecord.from_quantity(
            puw.quantity(read['energy_range'], 'kcal/mol'),
            field='bindingmt.ad4.energy_range',
        ).to_dict(),
    )
    for mode, ligand in [('dry', dry), ('hydrated', wet)]:
        folder = output / mode
        folder.mkdir()
        expected = inventory['sha256'].copy()
        if mode == 'dry':
            del expected['1uw6_receptor.W.map']
        for name in expected:
            copyfile(reference / name, folder / name)
        submitted = folder / LIGAND
        submitted.write_bytes(ligand)
        prefix = folder / inventory['map_prefix']
        report = bmt.validate_autodock4_maps(
            prefix,
            receptor_pdbqt=folder / inventory['receptor_pdbqt'],
            ligand_types=inventory['ligand_types'],
            hydrated=mode == 'hydrated',
            expected_sha256=expected,
        )
        assert report['grid'] == inventory['grid']
        if mode == 'dry':
            result['physical_ligand'] = physical_tree(submitted)
            assert (
                sorted(set(result['physical_ligand']['types']))
                == inventory['ligand_types']
            )
        assert submitted.read_bytes() == ligand
        v = vina.Vina(sf_name='ad4', cpu=1, seed=123, verbosity=0)
        v.set_ligand_from_file(str(submitted))
        v.load_maps(str(prefix))
        v.dock(**search)
        raw = v.poses(**read).encode()
        scores = v.energies(**read)
        coords = v.poses(**read, coordinates_only=True)
        info = v.info()
        assert info['seed'] == 123 and info['scoring_function'] == 'ad4'
        assert scores.shape == (2, 5) and np.isfinite(scores).all()
        assert (
            coords.shape == (2, 13 if mode == 'dry' else 15, 3)
            and np.isfinite(coords).all()
        )
        assert sha256(raw).hexdigest() == RAW[mode]
        path = folder / 'poses.pdbqt'
        path.write_bytes(raw)
        if mode == 'dry':
            assert physical_tree(path) == result['physical_ligand']
            saved = msm.get(str(path), element='atom', coordinates=True)
            # Vina's numeric arrays use internal order. Retain the written
            # identity axis and check each full coordinate multiset.
            xyz = puw.get_value(saved, to_unit='angstrom')
            _verify_pose_coordinates(xyz, coords)
            result['dry_numeric_order_matches_text'] = [
                bool(np.allclose(row, array, rtol=0, atol=0.000501))
                for row, array in zip(xyz, coords, strict=True)
            ]
        result[mode] = dict(
            ligand_sha256=sha256(ligand).hexdigest(),
            map_types=report['map_types'],
            raw_sha256=RAW[mode],
            weights=list(info['weights']),
            shape=list(coords.shape),
            totals=QuantityRecord.from_quantity(
                puw.quantity(scores[:, 0], 'kcal/mol'),
                field='bindingmt.ad4.' + mode + '.totals',
            ).to_dict(),
        )
        print(mode, coords.shape, RAW[mode])
    assert result['dry']['weights'] == result['hydrated']['weights']
    (output / 'control.json').write_text(json.dumps(result, indent=2) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('reference', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    run(args.reference, args.output)
