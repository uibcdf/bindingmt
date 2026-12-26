"""Exercise the reader with one input echo and dummy zeros. No native search."""

import runpy
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import molsysmt as msm
import numpy as np
import vina

import bindingmt as bmt

if not __debug__:
    raise RuntimeError('Verification requires assertions.')
script, folder, reference = (Path(path).resolve() for path in sys.argv[1:])
recipe = runpy.run_path(str(script))
plan, domain, protocol, source = recipe['registration'](folder)
print('Native libraries checked by hash only', recipe['verify_engine'](source))
problem = recipe['docking_problem'](folder, domain, source)
echo = (folder / 'ligand.pdbqt').read_text()
mol = msm.convert(
    'pdbqt_text:' + echo, to_form='molsysmt.MolSys', discard_torsion_tree=True
)
xyz = msm.pyunitwizard.get_value(msm.get(mol, coordinates=True), to_unit='angstrom')
assert xyz.shape == (1, 26, 3)


class EchoOnly:
    def __init__(self, **kwargs):
        assert kwargs['cpu'] == 1 and kwargs['seed'] == 7126

    def set_receptor(self, rigid_pdbqt_filename):
        assert (
            Path(rigid_pdbqt_filename).read_bytes()
            == (folder / 'receptor.pdbqt').read_bytes()
        )

    def set_ligand_from_file(self, filename):
        assert Path(filename).read_text() == echo

    def set_ligand_from_string(self, text):
        assert text == echo

    def compute_vina_maps(
        self, center, box_size, spacing=0.375, force_even_voxels=False
    ):
        np.testing.assert_allclose(box_size, [20.356, 24.993, 26.144])

    def dock(self, exhaustiveness, n_poses, min_rmsd=1.0, max_evals=0):
        assert exhaustiveness == 2 and n_poses == 5

    def energies(self, n_poses, energy_range):
        return np.zeros((1, 5))

    def poses(self, n_poses, energy_range, coordinates_only):
        return xyz if coordinates_only else echo

    def info(self):
        return {'weights': [1.0], 'box_spacing': 0.375, 'seed': 7126}


with patch.object(vina, 'Vina', EchoOnly):
    echo_result = bmt.dock(problem, protocol=protocol)
print('Echo-only consistency check', bmt.audit_result(echo_result.to_dict())['status'])
recipe['verify_result'](folder, echo_result, plan, domain, protocol)
control = recipe['read'](reference)
assert control['new_searches'] == 0 and recipe['evaluate'](folder) == control
with TemporaryDirectory(prefix='integrity-') as tmp:
    bad = Path(tmp) / 'control'
    for filename in [
        'plan.json',
        'ligand.pdbqt',
        'ligand-axis.json',
        'L7C.cif',
        'observed-axis.json',
    ]:
        bad.mkdir(exist_ok=True)
        for f in folder.iterdir():
            path = bad / f.name
            if path.is_symlink():
                path.unlink()
            if f.name == filename:
                path.write_bytes(f.read_bytes() + b' ')
            else:
                path.symlink_to(f)
        try:
            recipe['evaluate'](bad)
        except (ValueError, AssertionError):
            print('Refused changed', filename)
        else:
            raise RuntimeError('Accepted ' + filename)
        (bad / filename).unlink()
    try:
        recipe['save'](reference, {})
    except FileExistsError:
        print('Refused to replace the original receipt')
    else:
        raise RuntimeError('Existing file overwritten')
print('Reader checks passed. No native search or pose output.')
