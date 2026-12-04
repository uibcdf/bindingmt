"""Export a fixed-camera PNG pair from the saved pose and its display filter."""

import argparse
import json
from hashlib import sha256
from pathlib import Path

import molsysmt as msm
import molsysviewer as msv
import numpy as np
import pyunitwizard as puw
from PIL import Image
from PySide6.QtCore import qVersion

import bindingmt as bmt
from molsysviewer_bindingmt import ensure_runtime

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('input', type=Path)
parser.add_argument('output', type=Path)
args = parser.parse_args()

EXPECTED_ARCHIVE = '586897f24800862e6a6cfc42b8f9713d25b493b13d0b2b937596be0c8eed257c'
assert bmt.__version__ == '0.4.0+30.ga127e0db'
assert sha256(args.input.read_bytes()).hexdigest() == EXPECTED_ARCHIVE
assert not args.output.exists()
args.output.mkdir(parents=True)


def forbidden(*args, **kwargs):
    raise AssertionError('The saved scene must not calculate interactions or dock.')


msm.interactions.hbonds.get_hbonds = forbidden
msm.interactions.hydrophobic.get_hydrophobic_interactions = forbidden
bmt.dock = forbidden

view = bmt.view(args.input)
try:
    runtime = ensure_runtime(view)
    assert runtime.active_pose_index == 3 and view.player.index == 0
    with bmt.h5bdm.read(args.input) as saved:
        assert runtime.result.to_dict() == saved.read_docking_result().to_dict()
        row = saved.verify_pose_binding(3)
        assert (
            row['atom_indices']
            == runtime.interaction_binding.association['pose_atom_indices']
        )
    active = {row['analysis_name']: row['tag'] for row in view.interactions.records()}
    assert set(active) == {'hbonds', 'hydrophobic'}
    coordinates = msm.get(
        view.molsys,
        selection=row['atom_indices'],
        structure_indices=0,
        coordinates=True,
    )
    ligand = np.asarray(puw.get_value(coordinates, to_unit='angstrom'))[0]
    center = ligand.mean(axis=0)
    camera = {
        'mode': 'orthographic',
        'target': center.tolist(),
        'position': (center + np.array([0.0, 0.0, 54.0])).tolist(),
        'up': [0.0, 1.0, 0.0],
        'radius': 14.0,
        'radiusMax': 80.0,
        'fog': 65.0,
        'clipFar': True,
        'minNear': 0.1,
        'minFar': 0.0,
    }
    view.camera.set_snapshot(camera)

    def totals():
        return {
            name: view.interactions.inspect(tag, structure_index=0)['total']
            for name, tag in active.items()
        }

    hydrophobic = view.interactions[active['hydrophobic']]
    initial_filter = hydrophobic.filter
    before = totals()
    assert before == {'hbonds': 3, 'hydrophobic': 2}
    options = dict(
        width_px=720, height_px=620, scale=1.0, preset='current', camera_snapshot=camera
    )
    # The Python Playwright package is absent in this environment; a successful
    # public image export therefore comes from MolSysViewer's Qt WebEngine route.
    view.export.image(str(args.output / 'all-families.png'), **options)
    hydrophobic.set_filter(
        **(initial_filter | {'interaction_types': ['hydrogen_bond']})
    )
    after = totals()
    assert after == {'hbonds': 3, 'hydrophobic': 0}
    assert view.interactions.get_analysis('hydrophobic').n_interactions == 2
    assert view.player.index == 0 and view.camera.get_snapshot() == camera
    view.export.image(str(args.output / 'hydrophobic-filtered.png'), **options)
    assert view.player.index == 0 and view.camera.get_snapshot() == camera
finally:
    view.close()

images = {}
arrays = []
for phase in ('all-families', 'hydrophobic-filtered'):
    path = args.output / (phase + '.png')
    with Image.open(path) as image:
        assert image.format == 'PNG' and image.size == (720, 620)
        pixels = np.asarray(image.convert('RGB'))
        assert np.unique(pixels.reshape(-1, 3), axis=0).shape[0] > 30
        arrays.append(pixels)
        images[path.name] = {
            'size_px': list(image.size),
            'sha256': sha256(path.read_bytes()).hexdigest(),
        }
difference = np.any(arrays[0] != arrays[1], axis=2)
y, x = np.where(difference)
assert len(x) > 0
report = {
    'input_sha256': EXPECTED_ARCHIVE,
    'bindingmt_version': bmt.__version__,
    'qt_version': qVersion(),
    'renderer_sha256': sha256(
        Path(msv.__file__).with_name('viewer.js').read_bytes()
    ).hexdigest(),
    'camera': camera,
    'frame': 0,
    'original_pose_position': 4,
    'before': before,
    'after': after,
    'saved_hydrophobic_observations': 2,
    'images': images,
    'changed_pixels': len(x),
    'difference_bounds_px': [int(x.min()), int(y.min()), int(x.max()), int(y.max())],
}
(args.output / 'receipt.json').write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps(report, indent=2))
