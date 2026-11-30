# Redock 3PTB and reopen the study

This walkthrough runs the declared dry, rigid 3PTB–benzamidinium case once,
shows its returned poses in MolSysViewer and saves a portable H5BDM study.
Use an installed BindingMT with H5BDM 0.1 and a compatible MolSysMT with
H5MSM 1.0 support. The docking and viewing cells need the optional Vina and
MolSysViewer providers respectively.

## Export the admitted molecular inputs

Run the [3PTB preparation notebook](../../devguide/validation/installed_3ptb_preparation.md)
with its archived input and declaration hashes. The notebook verifies the
declared chemical states, heavy-atom correspondence, explicit hydrogens and
prepared inputs. At the end of that notebook, export its hydrogenated
molecular systems to a new directory.

```python
from pathlib import Path

import molsysmt as msm

work = Path('3ptb-docking')
work.mkdir()
msm.h5msm.write(receptor_h, work / 'receptor.h5msm', format_version='1.0')
msm.h5msm.write(ligand_h, work / 'ligand.h5msm', format_version='1.0')
```

## Dock once from H5MSM

Start a new kernel in the parent of `3ptb-docking`. The 20 Å cube is
centered on the nine bound BEN heavy atoms retained by the preparation
recipe. The workflow uses the declared dry receptor and rigid
benzamidinium, one Vina worker and the known binding site.

```python
import json
from pathlib import Path

import bindingmt as bmt
import molsysmt as msm
import pyunitwizard as puw

work = Path('3ptb-docking')
result_path = work / '3ptb-result.json'
study_path = work / '3ptb-study.h5bdm'
for path in (result_path, study_path):
    if path.exists() or path.is_symlink():
        raise FileExistsError(f'Choose a fresh working directory before docking. Found {path}')

receptor = msm.h5msm.read(work / 'receptor.h5msm')
ligand = msm.h5msm.read(work / 'ligand.h5msm')
heavy_atoms = msm.select(ligand, selection="atom_type != 'H'")
assert len(heavy_atoms) == 9
center = msm.structure.get_center(ligand, selection=heavy_atoms, weights=None)[0, 0]
box = bmt.BoxRegion(center=center, lengths=puw.quantity([20, 20, 20], 'angstrom'))

preparation = {
    'selection': 'all',
    'charge_options': {'method': 'gasteiger_marsili'},
    'typing_options': {'typing_scheme': 'autodock4', 'method': 'chemical_environment'},
}
prepared_receptor = bmt.prepare_receptor(
    receptor,
    state_id='3PTB-HID57-HIE40-HIE91-CYX-ammonium-carboxylate-dry',
    **preparation,
)
prepared_ligand = bmt.prepare_ligand(
    ligand, state_id='3PTB-benzamidinium-plus1', active_torsion_bonds=[], **preparation
)
problem = bmt.DockingProblem(prepared_receptor, prepared_ligand, box)
protocol = bmt.VinaProtocol(
    cpu=1,
    seed=7,
    scoring='vina',
    exhaustiveness=1,
    n_poses=9,
    energy_range=puw.quantity(3, 'kcal/mol'),
    active_torsion_bonds=[],
    capture_backend_inputs=True,
)
result = bmt.dock(problem, protocol)
record = result.to_dict()
with result_path.open('x', encoding='utf-8') as stream:
    json.dump(record, stream, allow_nan=False)
print('Audit', bmt.audit_result(record)['status'])
for pose in result.poses:
    print(pose.pose_id, pose.rank, pose.scores)
```

The result records the score definitions and the PDBQT inputs submitted to the
engine. Vina can return fewer poses than requested.

## Inspect the poses and save the study

Continue in the same kernel. BindingMT's docking view places its prepared
receptor first and the verified ligand pose atoms next. Use that order for
this complex, then let the H5BDM writer verify the ordered atom identities,
coordinates and chemical state of each frame.

```python
from molsysviewer_bindingmt import set_active_pose

if not result.poses:
    raise ValueError('The result contains no poses to inspect or save.')

view = bmt.view(result, receptor=prepared_receptor, partner=prepared_ligand)
first_ligand_atom = prepared_receptor.n_atoms
ligand_atom_indices = list(range(first_ligand_atom, msm.get(view.molsys, n_atoms=True)))
view.regions.add(
    atom_indices=ligand_atom_indices, tag='docked-ligand',
    representation='ball-and-stick', color='orange',
)
set_active_pose(view, len(result.poses))
print('Selected collection position', view.player.index + 1)

bmt.h5bdm.write_docking_result(
    study_path,
    result,
    view.molsys,
    pose_to_structure={position: position for position in range(len(result.poses))},
    ligand_atom_indices=ligand_atom_indices,
)
view
```

Use `set_active_pose(view, 1)` to move to the first pose. The argument
is a one-based collection position. Each pose carries its original rank
and scores. Keep the two input H5MSM files for their original molecular
states. The result keeps the submitted backend inputs and preparation
attributions. MolSysMT also reports which source-axis attributes it
discards when assembling the display complex.

## Reopen the H5BDM in another session

Copy `3ptb-study.h5bdm` into another directory and start a new kernel there.
Open the file directly in BindingMT's Docking Explorer.

```python
import bindingmt as bmt

saved_view = bmt.view('3ptb-study.h5bdm', pose_rank=5)
saved_view
```

Once the canvas appears, open **Studio → Add-ons → BindingMT**. A fresh
notebook may need the [explicit activation cell](../../QUICKSTART.md#open-a-saved-docking-study).

Click a pose row to switch to its verified saved frame. The table keeps the
original position, pose ID, rank and scores. The mapped ligand is highlighted
and the search box is shown when it was recorded with the result.

To compare visually with the crystallographic ligand, also copy `ligand.h5msm`
from the preparation outputs and supply its nine observed heavy atoms.

```python
import molsysmt as msm

ligand = msm.h5msm.read('ligand.h5msm')
reference = msm.extract(ligand, selection="atom_type != 'H'")
bmt.view('3ptb-study.h5bdm', reference=reference, view=saved_view)
```

To inspect the ligand overlay, select **pose 2** in Docking Explorer, hide
the search box, then focus on the reference region. Collapse Studio for an
unobstructed view of the pocket.

```python
saved_view.regions.get('reference_ligand').focus(extra_radius='4 angstrom')
saved_view.set_panel_mode(None, expanded=False)
```

Reopen Studio and use **Hide Reference** and **Show Reference** to compare
the two views at the same camera position. The orange representation is
the selected docking pose.

The docking scores describe the recorded Vina model. For a numerical
comparison against the original bound ligand, use the declared
[nine-heavy-atom evaluation](../../devguide/validation/installed_3ptb_evaluation.md).
