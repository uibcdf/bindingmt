# Dock a prepared ligand with external AD4 maps

Run the dry and hydrated searches with the **same physical ligand**
and a verified AutoGrid4 inventory. This development example uses
the prepared 1UW6 files, Vina 1.2.7 and MolSysMT with
`read_hydrated_poses`. [Input locations and replay](../../devguide/validation/data/ad4_adapter_2026-12-29/README.md)
are available for the local development suite.

Use the BindingMT source root. Set `AD4_EXAMPLE` to the directory
containing `1uw6_receptor.pdbqt`, `1uw6_ligand.pdbqt` and the maps.
The inventory comes from the [previously reviewed set](autodock4_maps.md).
For your own case use an independently reviewed inventory. Computing
fresh hashes from unverified files cannot establish their origin.

## Reuse the grid and physical ligand

```python
import hashlib
import json
import os
from pathlib import Path

import molsysmt as msm
from pyunitwizard.record import QuantityRecord

import bindingmt as bmt

folder = Path(os.environ["AD4_EXAMPLE"])
data = Path("devguide/validation/data")
maps = json.loads((data / "autodock4_maps_2026-12-28/maps.json").read_text())
control = json.loads((data / "water_probes_2026-12-28/control.json").read_text())


def length(field):
    return QuantityRecord.from_dict(maps["grid"][field]).to_quantity(
        field="bindingmt.autodock4." + field, unit="angstrom"
    )


box = bmt.BoxRegion(center=length("center"), size=length("size"))
receptor = folder / maps["receptor_pdbqt"]
ligand = folder / "1uw6_ligand.pdbqt"
assert hashlib.sha256(ligand.read_bytes()).hexdigest() == control["hydrated"]["ligand_sha256"]
projection = msm.form.file_pdbqt.read_hydrated_poses(ligand)
physical = projection["physical_pdbqt_text"]
assert projection["report"]["physical_sha256"] == control["dry"]["ligand_sha256"]
```

## Change only the generated sites

```python
protocol = bmt.VinaProtocol(
    scoring="ad4", cpu=1, seed=123, exhaustiveness=1, n_poses=2,
    energy_range="3 kcal/mol", capture_backend_inputs=True,
)
results = {}
for mode, partner in [("dry", physical), ("hydrated", ligand)]:
    backend = bmt.VinaBackend.from_autodock4_maps(
        folder / maps["map_prefix"],
        expected_sha256=maps["sha256"],
        hydrated=(mode == "hydrated"),
    )
    problem = bmt.DockingProblem(
        receptor, partner, box,
        metadata={"receptor_state_id": "1uw6", "partner_state_id": "prepared-nct"},
    )
    results[mode] = bmt.dock(problem, protocol, backend=backend)
```

The configured backend checks the grid and the types in the actual
PDBQT. Both searches verify the full inventory. Only the hydrated
search receives the W map. The prepared ligand supplies both sites.
BindingMT does not generate ligand hydration or select receptor waters.

## Inspect the physical poses and the generated sites

```python
for mode, result in results.items():
    record = result.to_dict()
    report = bmt.audit_result(record)
    evidence = record["provenance"]["backend_output"]["autodock4"]
    print(mode, len(result), report["status"], evidence["raw_sha256"])
    assert report["status"] == "consistent"

wet = results["hydrated"]
details = wet.provenance["backend_output"]["autodock4"]
print(wet[0].coordinates.shape)
print(details["output_projection"]["physical_atom_serials"])
for site in details["output_projection"]["poses"][0]["sites"]:
    print(site["serial"], site["branch_serials"], site["coordinates_nm"])
```

Both searches return two poses with **13 physical atoms**. W sites 13
and 15 have separate positions in nm. The polar H at serial 14 stays
in the ligand. Keep the original `raw_pdbqt` for subsequent processing.
A generated site is a candidate. Its presence alone cannot show that a
water is retained, displaced or observed in the crystal.

Save `result.to_dict()` as JSON to reopen it with
`bmt.DockingResult.from_dict` and audit it without running Vina. Keep
the external map files for reruns. The record stores their hashes.
See [paired recovery](paired_redocking.md) and [reranking](reranking.md)
for evaluations of the same physical ligand on a common heavy-atom axis.
