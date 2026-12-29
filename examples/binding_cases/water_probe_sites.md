# Which probe positions recur in separate searches?

Use `bmt.summarize_water_probes` to review saved results or a series of
live `DockingResult` objects. You can reopen the searches without Vina,
a receptor file or external maps.

## Open the three 1UW6 searches

After [docking a water probe](water_probe.md), you can use your own
`records` list directly. To use the [saved searches on Ixtlilton](../../devguide/validation/data/water_probes_2026-12-28/README.md#replay-locally),
run this cell first.

```python
from hashlib import sha256
from pathlib import Path

folder = Path("/fast_data_2/MolI/bindingmt/local_data/ad4-maps-20261228/searches")
expected = {
    123: "8ec3bcc70a3b35eedbf720d6c902e7a7b66d2893b550e6e6ed4ce0b6f4d39739",
    124: "0654ce2646c68d25af4ac16157f012c403ef02a67a9c8174ac620b7d76383231",
    125: "d6751f4eb1ff98267124809bac043f3a29824863391d320758b54fa75fc1b0cb",
}
records = []
for seed, digest in expected.items():
    data = (folder / f"probe-{seed}.json").read_bytes()
    assert sha256(data).hexdigest() == digest
    records.append(data.decode())
```

## Summarize without rerunning docking

```python
import json
import bindingmt as bmt
from pyunitwizard.record import QuantityRecord

searches = [bmt.DockingResult.from_dict(json.loads(text)) for text in records]
summary = bmt.summarize_water_probes(searches)
centers = QuantityRecord.from_dict(summary["centers"]).to_quantity(
    field="bindingmt.water_probe.centers", unit="angstrom"
)
for site in summary["sites"]:
    i = site["site_index"]
    print(i, centers[i], site["box_position"], site["n_poses"], site["seeds"])
```

There are six positions. Site 1 has four poses from three seeds. Look
at `summary["sites"][1]["members"]` to see the two poses from seed
125. Each pair of seed and pose ID identifies one observation. Site
numbers are local to this report and start at zero.

Use at least two different positive seeds. Keep the Vina 1.2.7
protocol, CPU count, versions, receptor, box and prepared probe fixed.
Set `capture_backend_inputs=True`. Give a receptor passed as a PDBQT
path an explicit `receptor_state_id` in the problem metadata. Use
original backend rankings. Establish neutral water chemistry with
MolSysMT before preparing the probe. The summary checks the captured
OA,HD,HD model, identities and charges. The saved PDBQT cannot establish
complete chemical connectivity.

## Explore the choice of distances

The defaults use the two clustering distances from
[WaterDock](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0032036).
MolSysMT applies single linkage and averages each group, first over
oxygen positions, then over the resulting centers. Each center from
the first pass gets equal weight. Single linkage can join points
through an intermediate neighbor.

```python
alternative = bmt.summarize_water_probes(
    searches, overlap_cutoff="0.05 nm", site_cutoff="0.10 nm"
)
print(summary["n_overlap_clusters"], len(summary["sites"]), len(alternative["sites"]))
```

This recipe keeps every returned pose and omits WaterDock's filtering
and classification. Inspect all positions. In the [crystal comparison](../../devguide/validation/data/water_probes_2026-12-28/README.md#crystal-comparison),
site 4 appeared with just one seed and matched an oxygen in two
structures. The two positions from all three seeds had no match.
Recurrence measures sampling under one protocol. It cannot establish
occupancy or identify a water to retain in a ligand docking search.
