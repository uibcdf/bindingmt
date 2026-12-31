# Which generated water sites did AutoDock retain?

Start from a [hydrated AD4 docking result](ad4_docking.md) with
`capture_backend_inputs=True`. The question concerns a generated W
row **in one ligand pose**. The same serial can have different outcomes
in two poses. The report keeps the physical ligand and its scores intact.

For the [1UW6 replay](../../devguide/validation/data/water_sites_2026-12-29/README.md)
set `AD4_RESULT` to the saved `hydrated.json.gz`, `AD4_EXAMPLE` to the
directory containing the original W map and `AD4_DRY_SCRIPT` to the
reviewed upstream `example/autodock_scripts/dry.py`. Use a local
MolSysMT build with `read_hydrated_poses`. No Vina search is needed.

## Open the result

```python
import gzip
import json
import os
from pathlib import Path

import bindingmt as bmt
import pyunitwizard as puw
from pyunitwizard.record import QuantityRecord

with gzip.open(os.environ["AD4_RESULT"]) as stream:
    result = bmt.DockingResult.from_dict(json.load(stream))
```

With a live result, start below with `result = results["hydrated"]`.
Supply the actual map used for that ligand and receptor. The script
is an explicit local executable input. BindingMT checks its exact
[reviewed version](../../devguide/validation/data/water_sites_2026-12-29/README.md#protocol)
and the map digest, then runs the script once per pose. A different
version, a changed map or a recognized fixed water in the receptor
stops the analysis. Check nonstandard receptor group names yourself.

```python
report = bmt.classify_water_sites(
    result,
    dry_script=Path(os.environ["AD4_DRY_SCRIPT"]),
    water_map=Path(os.environ["AD4_EXAMPLE"]) / "1uw6_receptor.W.map",
    timeout_seconds=60,
)
print(report["counts"])
```

## Read the decision for each pose

```python
for pose in report["poses"]:
    for site in pose["sites"]:
        score = site["map_affinity"]
        value = None
        if score is not None:
            quantity = QuantityRecord.from_dict(score).to_quantity(
                field="bindingmt.autodock4.water_affinity", unit="kcal/mol"
            )
            value = float(puw.get_value(quantity, to_unit="kcal/mol"))
        print(
            pose["pose_id"], site["serial"], site["status"],
            site["provider_label"], value, site["reason"],
        )
```

| Original pose | W serial | Decision | Upstream label | Printed map score (kcal/mol) |
| --- | ---: | --- | --- | ---: |
| pose_1 | 13 | retained | STRONG | −0.92 |
| pose_1 | 15 | retained | WEAK | −0.33 |
| pose_2 | 13 | retained | WEAK | −0.42 |
| pose_2 | 15 | displaced | DISPLC | −0.20 |

The fourth decision comes from a sampled map value. A missing sample
or a row filtered by overlap has `status="unresolved"` with an explicit
reason and no affinity. Missing or contradictory processor output
raises `bmt.exceptions.WaterSiteOutputError`. Read the label directly.
The rounded score may fall on a threshold.

Use `input_row_index` for the zero-based row within the hydrated model.
The generated site has `coordinates_nm` and branch identity. It has
no index on the physical ligand coordinate axis. Model order stays
fixed when you rerank the result. The report includes each current rank.

**Interpretation limit.** In 1UW6, all four sites have
`overlap_name_eligible=False`. The reviewed script scores type `W`
but skips its name-based overlap checks for `WAT`. A retained site
is a grid prediction. Neither occupancy, a verified bridge nor a
change in the ligand's docking score follows from this table.
Use [the independent geometry check](screen_water_sites.md) to find
overlaps in the saved poses. In the first model W15 sits only 1.223 Å
from receptor oxygen 1385.
