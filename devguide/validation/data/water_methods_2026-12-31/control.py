"""Rebuild the registered, open 7U2Z control using local development inputs."""

import gzip
import json
import runpy
import sys
from hashlib import sha256
from pathlib import Path

import molsysmt as msm
import pyunitwizard as puw
from molsysmt.native import Structures

import bindingmt as bmt

HERE = Path(__file__).resolve().parent
FIXED = runpy.run_path(str(HERE.parent / 'fixed_waters_2026-12-28/receptors.py'))
OPTIONS = FIXED['prior']['OPTIONS']
BOX = bmt.BoxRegion(
    puw.quantity([-81.397, -4.8755, 33.086], 'angstrom'),
    puw.quantity([20.356, 24.993, 26.144], 'angstrom'),
)
PROBES = (101, 102, 103)
SEEDS = (123, 124, 125)


def save(path, obj):
    with path.open('xb') as output:
        output.write(gzip.compress(json.dumps(obj, allow_nan=False).encode(), mtime=0))


def read(path):
    return bmt.DockingResult.from_dict(json.loads(gzip.decompress(path.read_bytes())))


def water_template():
    graph = msm.convert('smiles:O', to_form='rdkit.Mol')
    graph = msm.convert(graph, to_form='molsysmt.MolSys')
    origin = Structures(coordinates=puw.quantity([[[0, 0, 0]]], 'angstrom'))
    oxygen = msm.convert([graph, origin], to_form='molsysmt.MolSys')
    water = msm.build.add_missing_hydrogens(
        oxygen,
        mode='fixed_chemical_state',
        pH=None,
        engine='RDKit',
        return_report=True,
    )['molecular_system']
    msm.set(water, element='atom', atom_id=['1', '2', '3'])
    assert msm.physchem.get_water_sites(water)['water_atom_indices'].tolist() == [
        [0, 1, 2]
    ]
    return water


def same_input(prepared, original, old_digest, current_digest):
    old = original.read_bytes()
    new = prepared.to_pdbqt().encode()
    assert sha256(old).hexdigest() == old_digest
    assert sha256(new).hexdigest() == current_digest
    assert all(
        row.startswith(b'REMARK ')
        for row in old.splitlines()[:4] + new.splitlines()[:4]
    )
    assert old.splitlines(keepends=True)[4:] == new.splitlines(keepends=True)[4:]


DRY = 'dae134f15c922b4d247d37dfc52c436a356dbd60258e12e42592991748833efe'


def ligand(data):
    folder = data / 'candidate-controls-3611a93c-20261226/inputs'
    path = folder / 'ligand-hydrogenated-source.h5msm'
    assert (
        sha256(path.read_bytes()).hexdigest()
        == '530a237d30230aab16732dd49ff6a29dbdcc833659eee9395ec27b37d053d714'
    )
    source = msm.h5msm.read(str(path))
    prepared = bmt.prepare_ligand(source, state_id='7U2Z-dry-ligand', **OPTIONS)
    same_input(
        prepared,
        data
        / 'validation-data-2026-12-04/retained-runs/bindingmt-7u2z.3KpTaP/prepared/ligand.pdbqt',
        'fe0db4da7b479c9a663d57a88c1b923dde94b59b9fb2bf431b476e886599ff04',
        'a56332e4368a059a418f84723a6e4297a0dd8b9e520ad03d8840778bcafac411',
    )
    assert list(prepared.pdbqt_atom_indices) == list(range(26))
    assert list(prepared.metadata['retained_atom_indices']) == [*range(25), 40]
    return prepared


def search(rec, partner, arm, seed, output):
    problem = bmt.DockingProblem(receptor=rec, partner=partner, search_domain=BOX)
    probe = arm == 'probe'
    protocol = bmt.VinaProtocol(
        seed=seed,
        cpu=1,
        exhaustiveness=2 if probe else 8,
        n_poses=5 if probe else 2,
        capture_backend_inputs=True,
    )
    path = output / f'{arm}-{seed}.json.gz'
    assert not path.exists()
    result = bmt.dock(problem, protocol)
    save(path, result.to_dict())
    assert bmt.audit_result(read(path).to_dict())['status'] == 'consistent'
    print(arm, seed, len(result))


def sample(data, output):
    source = FIXED['load_system'](data)
    receptor = bmt.prepare_receptor(source, state_id='dry', **OPTIONS)
    same_input(
        receptor,
        data / 'candidate-controls-3611a93c-20261226/inputs/receptor.pdbqt',
        FIXED['DRY'],
        DRY,
    )
    ligand(data)
    water = water_template()
    probe = bmt.prepare_ligand(
        water, selection='all', state_id='water-probe', **OPTIONS
    )
    for seed in PROBES:
        search(receptor, probe, 'probe', seed, output)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    sample(Path(sys.argv[1]), Path(sys.argv[2]))
