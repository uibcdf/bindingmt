# Could these retained waters fit between the partners?

A favorable AD4 map value does not rule out a clash. Check each
retained W site against the physical receptor, the ligand in that
pose and the other retained sites in the same model. This works
even when the [original processor](water_sites.md) skipped overlap
checks for atoms named `WAT`.

## Reopen a classified search

Set `IEP_ARCHIVE` to the verified `iep-transfer-20261229` directory
in the [shared data area](../../devguide/shared_development_data.md).
Use MolSysMT with its hydrated PDBQT reader. The result contains
the original receptor and ligand. No reference structure, W map,
processor or Vina search is needed here.

```python
import gzip
import json
import os
from pathlib import Path

import bindingmt as bmt
import pyunitwizard as puw
from pyunitwizard.record import QuantityRecord

archive = Path(os.environ["IEP_ARCHIVE"])
with gzip.open(archive / "results/hydrated-123.json.gz") as stream:
    result = bmt.DockingResult.from_dict(json.load(stream))
classification = json.loads((archive / "analysis/classification-123.json").read_text())
```

## Find conflicts and possible bridges

The overlap test uses the nearest heavy atoms. A ligand distance
below 2.03 Å counts as an overlap. Distances to the receptor and
other retained sites include that boundary. A site must have no
overlap and an N or O within 3.5 Å on each partner to be a
geometric bridge candidate. Change the two cutoffs explicitly
when a different question calls for it.

```python
screen = bmt.screen_water_sites(
    result, classification,
    overlap_cutoff="2.03 angstrom", contact_cutoff="3.5 angstrom",
)
for pose in screen["poses"]:
    print(pose["pose_id"], "rank", pose["rank"])
    for row in pose["sites"]:
        print(row["serial"], row["provider_label"], row["overlaps"],
              row["overlapping_serials"], "candidate", row["bridge_candidate"])
```

## Inspect a position with a deposited counterpart

In the first pose the [oxygen comparison](evaluate_water_sites.md)
paired W21 with HOH A/75. Inspect both partners independently.
The closest heavy atom can differ from the closest N or O. Indices
are zero-based positions in the receptor or physical ligand. Use
`atom_id` for the serial in the corresponding PDBQT.

```python
first = next(p for p in screen["poses"] if p["pose_id"] == "pose_1")
w21 = next(row for row in first["sites"] if row["serial"] == 21)
for side in ("receptor", "ligand"):
    for suffix in ("", "_n_or_o"):
        atom = w21["nearest_" + side + suffix]
        if atom is None:
            continue
        distance = QuantityRecord.from_dict(atom["distance"]).to_quantity(
            field="bindingmt.water_sites.distance", unit="angstrom"
        )
        d = puw.get_value(distance, to_unit="angstrom")
        print(side + suffix, atom["atom_type"], atom["atom_id"], f"{d:.3f} Å")
```

The report keeps the original pose ranks and map labels. A site
without any N or O on one partner has no corresponding neighbor.
Missing hydrogens, protonation, orientation, donor and acceptor
chemistry, and alternative positions can change the interpretation.
This screen cannot establish a hydrogen bond, occupancy or an
energetic benefit.

For seed 123, W21 in the first model has no overlap. Its nearest
receptor N or O is N474 at 4.589 Å, so it fails the two-sided test.
W19 passes that test but lacks a reference match. Its closest receptor
oxygen is only 2.162 Å away. Check the distances before deciding how
much weight a cutoff deserves. Review [both pockets and all seven poses](../../devguide/validation/data/water_screen_2026-12-31/README.md).
