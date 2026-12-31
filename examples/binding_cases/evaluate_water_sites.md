# Which retained water sites coincide with observed oxygens?

Use a [captured AD4 result and its classification](water_sites.md) to
ask whether a predicted water position has an observed counterpart.
Keep the measurement separate from the ligand RMSD and rank. Here
the same [1IEP pocket](../../devguide/validation/data/iep_transfer_2026-12-29/README.md)
has 15 reference oxygens in every comparison.

## Reopen one search

Set `IEP_ARCHIVE` to the verified `iep-transfer-20261229` directory
in the [shared data area](../../devguide/shared_development_data.md).
Use MolSysMT with the hydrated PDBQT reader. This example reuses the
saved decisions without a Vina search, a W map or a call to `dry.py`.

```python
import gzip
import json
import os
from hashlib import sha256
from pathlib import Path

import bindingmt as bmt
import pyunitwizard as puw
from pyunitwizard.record import QuantityRecord

archive = Path(os.environ["IEP_ARCHIVE"])
analysis = Path(os.environ.get("IEP_ANALYSIS", archive / "analysis"))
plan = json.loads((archive / "locked/protocol.json").read_text())
reference = archive / "inputs/1iep.pdb"
checksum = sha256(reference.read_bytes()).hexdigest()
assert checksum == plan["input_sha256"]["1iep.pdb"]
with gzip.open(archive / "results/hydrated-123.json.gz") as stream:
    result = bmt.DockingResult.from_dict(json.load(stream))
classification = json.loads((analysis / "classification-123.json").read_text())
```

## Select observed positions

Use the same receptor frame. Check the structure, model and atom order
before reusing zero-based indices. This case has two ligand copies in
the deposited structure. The registered box around STI A/201 selects
the oxygens of interest, including one on the boundary. For another
case, pass your own MolSysMT selection of water oxygens. Exclude
hydrogens, ligand oxygens and other solvent molecules.

```python
oxygen_indices = [row["atom_index"] for row in plan["waters"]]
evaluation = bmt.evaluate_water_sites(
    result, classification, str(reference),
    selection=oxygen_indices,
    site_cutoff="1.5 angstrom",
    reference_info={"entry": plan["entry"], "sha256": checksum},
)
print(len(evaluation["oxygen_indices"]))
```

## Check each pose

A match requires the two positions to be each other's nearest neighbors
within the cutoff, including the endpoint. If two predictions have the
same nearest oxygen, at most one can match it. Equal distances favor
the first local position. The distances follow `retained_serials`.

```python
for pose in evaluation["poses"]:
    if pose["status"] == "no_reference":
        print(pose["pose_id"], "No reference oxygens selected")
        continue
    print(pose["pose_id"], "matched", pose["matches"])
    print("Unmatched predictions", pose["unmatched_serials"])
    print("Missed oxygen indices", pose["missed_oxygen_indices"])
    if pose["nearest_distances"] is None:
        continue
    distances = QuantityRecord.from_dict(pose["nearest_distances"]).to_quantity(
        field="bindingmt.water_sites.nearest_distances", unit="angstrom"
    )
    for serial, oxygen, distance in zip(
        pose["retained_serials"], pose["nearest_oxygen_indices"],
        puw.get_value(distances, to_unit="angstrom"), strict=True,
    ):
        print(f"W {serial} nearest to atom {oxygen} at {distance:.3f} Å")
```

A pose with no retained sites misses every selected oxygen. An empty
selection leaves both unmatched populations unknown. A site is a prediction
for one pose. In this case the upstream processor skips the overlap test
for the name `WAT`. Even a close positional match leaves steric feasibility,
bridging interactions and water occupancy open.

With seed 123, the first pose pairs W21 with oxygen 4582 (HOH A/75)
at 1.166 Å. Five retained sites lack a partner and 14 oxygen positions
are missed. The second pose has seven unmatched sites and all 15
oxygens are missed. W43 in that second pose had no grid sample. It
was excluded from the comparison. Inspect [all three seeds](../../devguide/validation/data/iep_transfer_2026-12-29/observations.json)
without access to the local archive.
Next [inspect W21 against both physical partners](screen_water_sites.md)
to see why a positional match alone cannot establish a water bridge.

## Keep a decision record

With Recorda installed, add `return_recorda=True` to the call above and
unpack `evaluation, view`. Reopen the decision with
`recorda.inspect_operation(view.journal_path, view.operation_id)`.
The first operation describes the matching rule and reports
`parameters["site_cutoff_angstrom"]`. Read
`outputs["decision"]["site_occurrences"]` on that operation.

For seed 123 the two poses contribute 13 retained occurrences. One
matches, 12 remain unmatched and 29 oxygen occurrences are missed.
The same 15 observed oxygens enter **each** pose comparison. Zero
matches means that a comparison failed to find a pair. A null count
means there was no comparison. The summary omits the reference
coordinates and individual site rows. Keep the full journal private
because child operations have their own capture policies.

[Reproduce all three evaluations](../../devguide/validation/data/independent_panel_2026-12-31/README.md#water-evaluation)
or [compare the searches](compare_water_docking.md).
