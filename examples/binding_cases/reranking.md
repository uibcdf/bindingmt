# Would a different order put a good pose first?

This recipe uses 23 poses already returned by 12 searches on 1UW6.
The [original comparison](paired_redocking.md) found four searches
with a pose inside 2 Å of deposited nicotine. In all four the pose
came second. We can now measure what changes if we keep every pose
and only change the order.

Run the cells from the BindingMT source root. The two methods have
already scored each fixed ligand. Reading these files needs no Vina,
network access or private data directory.

## Propose the order before consulting the reference

Use one column at a time. For each search, put the lowest ligand–receptor
interaction score first and preserve the engine order on ties. Every
row carries the ID and the coordinate digest of the 12 measured atoms.
The [scoring record](../../devguide/validation/data/nct_2026-12-28/ranking.md)
explains how they correspond to the 13 atoms used for scoring.

```python
import json
from pathlib import Path

import bindingmt as bmt

root = Path("devguide/validation/data/nct_2026-12-28")
scores = json.loads((root / "fixed.json").read_text())


def propose(cases, method):
    orders = {}
    for case, data in cases.items():
        rows = sorted(data["poses"], key=lambda p: p["lig_inter"][method])
        orders[case] = [
            {key: p[key] for key in ("pose_id", "coordinates_sha256")}
            for p in rows
        ]
    return orders


plans = {
    (effort, mode, method): propose(cases, method)
    for effort, arms in scores["efforts"].items()
    for mode, cases in arms.items()
    for method in ("vina", "vinardo")
}
```

## Evaluate the proposal

Keep efforts and preparations separate. The reader checks each order
against the corresponding saved evaluation. It rejects a missing pose,
a repeated ID or a digest that belongs to another conformation.

```python
results = {}
for key, orders in plans.items():
    effort, mode, method = key
    saved = json.loads((root / f"effort-{effort}.json").read_text())
    results[key] = bmt.evaluate_reranking(
        saved[mode],
        orders,
        ranking_method=f"{method} 1.2.7 lig_inter ascending, original order on ties",
    )
    first = results[key]["top_n"][0]
    print(key, first["candidate_only"], first["baseline_only"])
```

At effort 1 the dry search gains seed 123 and the hydrated search
gains 124. At effort 8 both gain 124. Both methods produce the same
order. There were no original top-one hits to lose here. A case in
`baseline_only` would be a loss. `any_returned` stays constant.

## Look for deterioration within the misses

```python
dry = results["8", "dry", "vina"]
print(dry["first_rmsd_change"])
for pair in dry["pairs"]:
    print(pair["seed"], pair["baseline"]["first_rmsd"], pair["candidate"]["first_rmsd"])
```

For seed 123 the RMSD increases from 2.168 to 4.829 Å. Both miss the
cutoff. Across the 12 searches, four first poses improve, three worsen
and five stay unchanged. The same pocket occurs throughout. These data
cannot establish that either method will improve a new target.

For another ranking rule, retain the original case and pose identifiers
and the measured coordinate hashes when you prepare its inputs. Save the
evidence for that order separately. BindingMT checks the permutation and
the [evaluation policy](../../devguide/validation/redocking_summary.md#fixed-pose-reranking).
The caller establishes that scores can be compared within a search.
