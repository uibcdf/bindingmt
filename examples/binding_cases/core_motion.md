# How far did a ligand scaffold move?

Use two ordered axes in the same receptor frame. A ligand extension
can move without displacing its core. Comparing the entire ligand to
a shorter parent would conflate those changes.

## Check a known displacement

Here pose rows 1 and 2 correspond to reference rows 2 and 0,
respectively. The first pair coincides and the second pair moved 3 Å.
The reported protocol describes the source of the pose. Calling this
function never applies a constraint.

```python
import bindingmt as bmt
import pyunitwizard as puw

pose = bmt.DockingPose(
    puw.quantity([[1., 0., 0.], [0., 2., 0.], [4., 0., 0.]], "angstrom"),
    pose_id="example",
)
reference = puw.quantity([[0.1, 0., 0.], [0.9, 0., 0.], [0., 0.2, 0.]], "nm")
motion = bmt.evaluate_core_motion(
    pose, reference,
    pose_atom_indices=[1, 2], reference_atom_indices=[2, 0],
    reference_id="parent", core_treatment="free",
)
i = motion["maximum_position"]
print(motion["rmsd"]["values"], motion["maximum"]["values"])
print(motion["pose_atom_indices"][i], motion["reference_atom_indices"][i])
```

The RMS displacement is 2.121 Å. The largest displacement is 3 Å at
pair position 1. Distances are stored as PyUnitWizard quantity records.
A rigid translation counts in full. There is no superposition.

## Record the correspondence check

With Recorda available, request a view of that decision. The view
records a digest of the ordered map and the maximum position. Keep the
original report to identify the actual atoms. This example uses a
temporary caller-owned journal.

```python
import recorda
from pathlib import Path
from tempfile import TemporaryDirectory

with TemporaryDirectory() as tmp:
    with recorda.session("core", path=Path(tmp) / "example.jsonl"):
        measured, view = bmt.evaluate_core_motion(
            pose, reference,
            pose_atom_indices=[1, 2], reference_atom_indices=[2, 0],
            reference_id="parent", core_treatment="free", return_recorda=True,
        )
    assert motion == measured
    summary = view.operations[0]["outputs"]["decision"]
    assert summary["pairs"] == 2 and summary["maximum_position"] == 1
```

## Inspect a paired relaxation

Set `DOCKING_ARCHIVE` to `docking-workflows-20261231` in the
[shared data area](../../devguide/shared_development_data.md).
Inspect the original atom axes and optimization status before using a
pose. For the amide analogue, the first 44 atoms correspond to the
parent after skipping the hydroxyl H at source index 2273. Ligand atom
46 is the proposed acceptor. A clash involving atom 47 is a separate
test.

```python
import json
import os
from pathlib import Path

import numpy as np

folder = Path(os.environ["DOCKING_ARCHIVE"]) / "results/gal-amide"
data = json.loads((folder / "poses.json").read_bytes())
frame = puw.quantity(np.load(folder / "reference_nm.npy"), "nm")
for row in data["rows"]:
    pose = bmt.DockingPose(
        puw.quantity(row["coordinates_nm"], data["unit"]),
        pose_id=row["id"], partner_state_id=row["ligand"],
        receptor_state_id="three" if len(row["waters"]) == 3 else "two",
    )
    motion = bmt.evaluate_core_motion(
        pose, frame,
        pose_atom_indices=data["starts"][row["ligand"]]["pose_atom_indices"],
        reference_atom_indices=data["source_indices"],
        reference_id=data["frame"], core_treatment=row["treatment"],
        reference_info=dict(trace_sha256=data["trace_sha256"], water_triples=row["waters"]),
    )
    print(row["id"], row["status"]["code"], motion["rmsd"]["values"],
          motion["maximum"]["values"], row["distance_47_497_angstrom"])
```

Pair two versus three retained waters within the same ligand and
treatment. Both sides retain waters 8926 and 8929. Only the three-water
case contains 19261. All three numbers refer to oxygen indices in the
original frame. Each retained molecule includes both hydrogens.

The [study](../../devguide/validation/data/docking_workflows_2026-12-31/README.md)
uses local MMFF94s relaxation on a frozen environment. Vina still
rejects core constraints. [The contact check](../../devguide/validation/data/docking_followup_2026-12-31/README.md#galectin)
illustrates why the treatment matters. With two waters the amide has
one direct Arg144 contact under restraint and two after free relaxation,
when the Trp181 path is incomplete. Inspect the starting clashes and
optimizer status before interpreting these changes.

## Check sensitivity to the starting pose

Repeat each water inventory with the same new conformer and the same
iteration budget. Preserve the original pair, including the iteration stop.

| Isobutyl start | Waters | Iterations | Optimizer status | Core RMS displacement (Å) |
| --- | ---: | ---: | --- | ---: |
| 129 | 3 | 1,500 | limit | 4.159 |
| 129 | 2 | 763 | converged | 2.018 |
| 364 | 3 | 1,038 | converged | 4.733 |
| 364 | 2 | 1,131 | converged | 4.484 |

[How we chose the new start](../../devguide/validation/data/independent_panel_2026-12-31/README.md#paired-start)
matters here. We used the largest minimum separation of the added arm from
the protein and all three waters. Both minimizations then converged, with
a large change in core position. Using only this pair to decide which water
to keep would favor the conditions used to choose the start.
