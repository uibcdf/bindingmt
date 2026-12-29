"""Run three paired Vina 1.2.7 searches on the pinned 1UW6 AutoGrid inputs."""

import argparse
import json
from hashlib import sha256
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory

import molsysmt as msm
import pyunitwizard as puw
from pyunitwizard.record import QuantityRecord

import bindingmt as bmt

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / 'water_probes_2026-12-28'
MAPS = HERE.parent / 'autodock4_maps_2026-12-28/maps.json'
SEEDS = (123, 124, 125)
MODES = ('dry', 'hydrated')


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def inputs(reference):
    control = PREVIOUS / 'control.json'
    assert (
        digest(control)
        == '1e9a7b661a0bd486720ec8484556f28a4267636015b87e78d41abd74dad92eaa'
    )
    baseline = json.loads(control.read_bytes())
    assert digest(MAPS) == baseline['map_report_sha256']
    ligand = reference / '1uw6_ligand.pdbqt'
    projected = msm.form.file_pdbqt.read_hydrated_poses(ligand)
    physical = projected['physical_pdbqt_text']
    report = projected['report']
    assert report['source_sha256'] == baseline['hydrated']['ligand_sha256']
    assert report['physical_sha256'] == baseline['dry']['ligand_sha256']
    return baseline, physical, report


def sample(reference, output, effort):
    import vina

    baseline, physical, _ = inputs(reference)
    search = dict(baseline['search'], exhaustiveness=effort)
    assert vina.__version__ == baseline['vina'] == '1.2.7'
    maps = json.loads(MAPS.read_bytes())
    window = QuantityRecord.from_dict(baseline['energy_range']).to_quantity(
        field='bindingmt.ad4.energy_range', unit='kcal/mol'
    )
    output.mkdir()
    hashes = {}
    for mode in MODES:
        with TemporaryDirectory() as scratch:
            folder = Path(scratch)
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
            path = folder / '1uw6_ligand.pdbqt'
            path.write_bytes(
                physical.removeprefix('pdbqt_text:').encode()
                if mode == 'dry'
                else (reference / path.name).read_bytes()
            )
            assert digest(path) == baseline[mode]['ligand_sha256']
            for seed in SEEDS:
                engine = vina.Vina(sf_name='ad4', cpu=1, seed=seed, verbosity=0)
                engine.set_ligand_from_file(str(path))
                engine.load_maps(str(prefix))
                engine.dock(**search)
                assert engine.info()['seed'] == seed
                raw = engine.poses(
                    n_poses=baseline['search']['n_poses'],
                    energy_range=float(puw.get_value(window, to_unit='kcal/mol')),
                ).encode()
                filename = f'{mode}-{seed}.pdbqt'
                assert raw
                hashes[filename] = sha256(raw).hexdigest()
                if search == baseline['search'] and seed == baseline['seed']:
                    assert hashes[filename] == baseline[mode]['raw_sha256']
                (output / filename).write_bytes(raw)
                print(filename, hashes[filename], flush=True)
    (output / 'hashes.json').write_text(json.dumps(hashes, indent=2) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('reference', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--effort', type=int, choices=(1, 8), default=1)
    args = parser.parse_args()
    sample(args.reference, args.output, args.effort)
