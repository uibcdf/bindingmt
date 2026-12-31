# Which predicted waters recur across searches?

A retained W site can match a crystal oxygen while failing a geometric
bridge check. Keep all three observations on the **same ligand pose**.
Use this recipe with saved [classifications](water_sites.md). To vary
the fixed receptor waters instead, [compare fixed-water runs](compare_fixed_waters.md).

## Reopen the three 1IEP searches

Point `IEP_ARCHIVE` at the verified `iep-transfer-20261229` directory
in the [shared data area](../../devguide/shared_development_data.md).
Provide each result and classification together. A saved oxygen
[evaluation](evaluate_water_sites.md), ligand evaluation and geometric
[screen](screen_water_sites.md) are optional. Regenerating the geometry
needs the captured physical coordinates. It never calls Vina or `dry.py`.

```python
import gzip
import json
import os
from pathlib import Path

import bindingmt as bmt

root = Path(os.environ["IEP_ARCHIVE"])
analysis = root / "analysis"
ligand = json.loads((analysis / "ligand.json").read_bytes())["hydrated"]
runs = {}
for key in ("123", "124", "125"):
    with gzip.open(root / f"results/hydrated-{key}.json.gz") as source:
        result = bmt.DockingResult.from_dict(json.load(source))
    runs[key] = dict(
        result=result,
        classification=json.loads((analysis / f"classification-{key}.json").read_bytes()),
        evaluation=json.loads((analysis / f"water-{key}.json").read_bytes()),
        ligand_evaluation=ligand[key],
    )
report = bmt.compare_water_docking(runs)
```

## Compare matches and conflicts

```python
for name, run in report["runs"].items():
    print(name, run["returned"], "of", run["requested"], run["counts"])
    for pose in run["poses"]:
        for site in pose["sites"]:
            if site["matched"]:
                print(pose["rank"], pose["ligand"]["rmsd_angstrom"],
                      site["serial"], site["oxygen_index"],
                      site["overlaps"], site["bridge_candidate"])
```

The native first pose in each search has one retained W21 near oxygen
4582. None passes the two-sided N/O contact test. The three ligand
RMSDs are 0.932, 0.929 and 0.927 Å. The second search returned only
one pose. Counting a missing second pose as a miss would change the
question.

`matched` is true or false only for a retained site compared with a
nonempty oxygen set. Look at `reference_status` to distinguish
`not_supplied` from `no_reference`. A displaced or unresolved row has
no geometry decision. Site serials identify rows within a model, so
matching serials alone across ligands cannot demonstrate recurrence.
Keep original RMSD cutoffs and source indices with each run. The
[worked comparison](../../devguide/validation/data/docking_workflows_2026-12-31/README.md)
also includes a search with no reference.

## Check what the comparison measured

When Recorda is available, this optional check records one parent
for the entire comparison. A temporary caller-owned journal keeps the
example separate from your other work.

```python
import recorda
from tempfile import TemporaryDirectory

with TemporaryDirectory() as tmp:
    journal = Path(tmp) / "comparison.jsonl"
    with recorda.session("water", path=journal):
        checked, view = bmt.compare_water_docking(runs, return_recorda=True)
    assert checked == report
    reopened = recorda.inspect_operation(journal, view.operation_id)
    parameters = reopened.operations[0]["parameters"]
    assert parameters["overlap_cutoff_angstrom"] == 2.03
    assert parameters["contact_cutoff_angstrom"] == 3.5
    counts = reopened.operations[0]["outputs"]["decision"]
    assert counts["reference_status"] == {"compared": 5}
    assert counts["site_occurrences"]["matches"] == 3
```

[Adding two models without references](../../devguide/validation/data/docking_followup_2026-12-31/README.md#native-decisions)
increases the pose count to seven and leaves five compared. Without
any eligible comparisons, the match count is missing. An observed
zero requires at least one comparison.
