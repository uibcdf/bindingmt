# Did adding water sites change ligand recovery?

This example uses nicotine in 1UW6. Each search produced a ranked list
of poses. We compare a dry search with one that includes two generated
water sites. Both use AutoDock4 scoring in Vina. An independent
[atom correspondence check](../../devguide/validation/data/nct_2026-12-28/README.md#which-atoms-count)
links both inputs to the same crystal ligand.

## Reopen the saved evaluations

Start in the BindingMT repository root. The saved reports are in Git.
This recipe works offline without Vina, the receptor or the grid maps.

```python
import json
from pathlib import Path
import bindingmt as bmt

folder = Path("devguide/validation/data/nct_2026-12-28")
runs = json.loads((folder / "effort-1.json").read_bytes())
paired = bmt.compare_redocking(runs["dry"], runs["hydrated"])
for outcome in paired["top_n"]:
    print(outcome)
```

Each key is a seed. With a 2 Å cutoff, the first pose misses the
reference for both protocols on all three seeds. Looking at up to
two poses per search, `baseline_only` contains `"123"`,
`candidate_only` contains `"124"` and `neither` contains `"125"`.
One recovery on each side hides a change in **which** search succeeds.

## Inspect the ranking

```python
for pair in paired["pairs"]:
    seed = pair["case_id"]
    for arm in ("dry", "hydrated"):
        report = runs[arm][seed]
        assert report["criterion"]["unit"] == "angstrom"
        print(seed, arm, [round(p["rmsd"], 3) for p in report["poses"]])
```

The hydrated search at seed 124 returned a pose 0.334 Å from the
crystal in second place. Its first pose was 2.089 Å away. At seed 125
only one hydrated pose was returned. A pose limit is an upper bound.

## Change one search parameter

```python
more = json.loads((folder / "effort-8.json").read_bytes())
second = bmt.compare_redocking(more["dry"], more["hydrated"])
print(second["top_n"])
print(second["any_returned"])
```

With `exhaustiveness=8` and the same two-pose cap, only seed 124
recovers the ligand in the returned set, this time under **both**
protocols. Both qualifying poses again rank second. Across all
12 searches the best 12-atom RMSD is 0.334 Å. None of the first
poses meets the 2 Å cutoff. See the [full table and limits](../../devguide/validation/data/nct_2026-12-28/README.md).

## Use your own searches

Call [`evaluate_redocking`](../../devguide/validation/redocking_evaluation.md)
for each result with a common positional criterion, the same evaluator
and the same ordered `top_n`. Each pair needs the exact same reference
snapshot. Include the ligand map and frame evidence in `reference_info`.
Use stable case IDs in both mappings. Keep all reports from one arm
on the same protocol and preparation, allowing only a matched positive
seed to vary across cases. Compare each search budget separately.

A missing evaluation stops the [paired comparison](../../devguide/validation/redocking_summary.md#paired-recovery).
Record failed searches separately. A completed search with zero poses
counts as a miss. Keep the original evaluations to inspect pose IDs,
RMSDs and ranking history. Pairing does not establish which waters
were retained or whether one scoring model is better in other pockets.
