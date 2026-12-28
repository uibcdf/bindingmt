"""Contrast exported affinity maps without sampling, minimizing or scoring poses."""

import argparse
import runpy
from pathlib import Path
from tempfile import TemporaryDirectory

import molsysmt as msm
import numpy as np
import pyunitwizard as puw

import bindingmt as bmt

case = runpy.run_path(str(Path(__file__).with_name('shell.py')))
original = case['previous']['original']
sha, column = case['sha'], case['column']
WET = '24328ca02d62b2ed25b05dd7bcf15fe5c33d8ebc3e0d0c3db3e3f363cf5aa448'
ANGLES = (90, 180, -90)


def rotate_waters(source):
    """Rotate only the two H of each mapped water. Keep the rounded input axis."""
    native = msm.convert('pdbqt_text:' + source, to_form='molsysmt.MolSys')
    xyz = column(native, 'coordinates')
    lengths = case['previous']['distances']
    groups = []
    for start, angle in zip(range(3408, 3417, 3), ANGLES, strict=True):
        atoms = [start, start + 1, start + 2]
        assert list(column(native, 'atom_type', atoms)) == ['O', 'H', 'H']
        groups.append((atoms, lengths(native, atoms, atoms)))
        rotation = msm.structure.get_rotation_matrix_from_axis_angle(
            [1, 0, 0], puw.quantity(angle, 'degrees')
        )
        msm.structure.rotate(
            native,
            selection=atoms[1:],
            rotation=rotation,
            rotation_center=xyz[0, start],
            in_place=True,
        )
    charges = column(native, 'partial_charge')
    if puw.is_quantity(charges):
        charges = puw.get_value(charges, to_unit='elementary_charge')
    rotated = bmt.PreparedReceptor(
        state_id='7U2Z-rotation-control',
        atom_names=list(column(native, 'atom_name')),
        group_names=list(column(native, 'group_name')),
        group_ids=list(map(int, column(native, 'group_id'))),
        coordinates=column(native, 'coordinates')[0],
        charges=list(charges),
        atom_types=list(column(native, 'atom_ff_type')),
    ).to_pdbqt()

    def rows(text):
        return [r for r in text.splitlines() if r.startswith('ATOM  ')]

    changes = []
    assert len(rows(source)) == 3417
    for serial, (a, b) in enumerate(zip(rows(source), rows(rotated), strict=True), 1):
        if a != b:
            assert a[:30] == b[:30] and a[54:] == b[54:]
            changes.append(serial)
    assert changes == [3410, 3411, 3413, 3414, 3416, 3417]
    copy = msm.convert('pdbqt_text:' + rotated, to_form='molsysmt.MolSys')
    for atoms, before in groups:
        np.testing.assert_allclose(
            lengths(copy, atoms, atoms), before, rtol=0, atol=1e-10
        )
    return rotated


def grids(receptor, ligand, settings, directory):
    from vina import Vina

    engine = Vina(sf_name='vina', cpu=1, seed=7126, verbosity=0)
    engine.set_receptor(str(receptor))
    engine.set_ligand_from_file(str(ligand))
    engine.compute_vina_maps(**settings)
    directory.mkdir()
    engine.write_maps(str(directory / 'grid'))
    out = {p.name: p for p in directory.glob('grid.*.map')}
    assert out
    return out


def decode(path):
    with path.open() as stream:
        header = [next(stream).strip() for _ in range(6)]
        values = np.loadtxt(stream, dtype=np.float64)
    assert header[4].startswith('NELEMENTS ')
    counts = [int(n) + 1 for n in header[4].split()[1:]]
    assert len(counts) == 3 and all(n > 1 for n in counts)
    assert values.shape == (np.prod(counts),) and np.isfinite(values).all()
    return header, values


def compare(wet, dry, turned):
    assert wet.keys() == dry.keys() == turned.keys() and wet
    rows = {}
    for name, path in sorted(wet.items()):
        header, reference = decode(path)
        row = dict(sha256=sha(path), count=len(reference), header=header)
        for key, files in [('dry', dry), ('rotated', turned)]:
            control, values = decode(files[name])
            assert control == header
            row[key] = dict(
                sha256=sha(files[name]),
                changed=int(np.count_nonzero(values != reference)),
                max_abs=float(np.max(np.abs(values - reference))),
            )
        rows[name] = row
    return rows


def run(inputs, wet, out):
    plan, box, _, source = original['registration'](inputs)
    assert sha(wet) == WET
    out.mkdir()
    turn = out / 'rotated.pdbqt'
    turn.write_text(rotate_waters(wet.read_text()))
    case_box = box.to_backend_box(unit='angstrom')
    settings = dict(
        center=[round(float(v), 6) for v in case_box['center']],
        box_size=[round(float(v), 6) for v in case_box['size']],
        spacing=0.375,
        force_even_voxels=True,
    )
    runtime = original['verify_engine'](source)
    ligand = inputs / 'ligand.pdbqt'
    receptors = {'wet': wet, 'dry': inputs / 'receptor.pdbqt', 'rotated': turn}
    with TemporaryDirectory() as scratch:
        maps = {}
        for name, path in receptors.items():
            maps[name] = grids(path, ligand, settings, Path(scratch) / name)
            print(name, sorted(maps[name]), flush=True)
        rows = compare(maps['wet'], maps['dry'], maps['rotated'])
    assert sha(wet) == WET and sha(ligand) == plan['ligand_pdbqt_sha256']
    assert sha(receptors['dry']) == plan['receptor_pdbqt_sha256']
    case['save'](
        out / 'maps.json',
        dict(
            runtime=runtime,
            settings=settings,
            seed=7126,
            cpu=1,
            x_degrees=ANGLES,
            ligand=sha(ligand),
            receptors={k: sha(p) for k, p in receptors.items()},
            maps=rows,
            searches=0,
            pose_scores=0,
        ),
    )


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('inputs', type=Path)
    parser.add_argument('wet', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    run(args.inputs, args.wet, args.output)
