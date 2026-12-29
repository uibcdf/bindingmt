# Check an external AutoDock4 map set before docking

Call `bmt.validate_autodock4_maps` before using a set of AutoGrid4 maps
for a Vina 1.2.7 experiment. It reads local files without importing Vina
or running a search. The map prefix is the part before `.TYPE.map`.
Supply the physical ligand's AutoDock4 types. A native `PreparedLigand`
already has them in `atom_types`. Use `hydrated=True` for generated `W`
sites. Ordinary O,H,H waters held in a receptor need no such flag.

## Try the 1UW6 reference

This setup uses the [existing example files on Ixtlilton](../../devguide/validation/water_docking.md#replay-locally).
For another system set `prefix`, `receptor` and `ligand_types` for your own
prepared files. Use the producer's hash inventory when available.

```python
from hashlib import sha256
from pathlib import Path
import bindingmt as bmt

root = Path("/fast_data_2/MolI/bindingmt/local_data/water-docking-20261228")
folder = root / "reference/example/hydrated_docking/solution"
prefix = folder / "1uw6_receptor"
receptor = folder / "1uw6_receptor.pdbqt"
ligand_types = ["A", "C", "HD", "N", "NA"]
manifest = (root / "inputs.sha256").read_bytes()
assert sha256(manifest).hexdigest() == "775514eb3994b5f99247537b09d183ef056ca5f475584426a40a0a38ac92ef44"
expected = {}
for line in manifest.decode().splitlines():
    digest, name = line.split(maxsplit=1)
    if name.endswith((".map", "1uw6_receptor.pdbqt")):
        expected[Path(name).name] = digest
```

```python
report = bmt.validate_autodock4_maps(
    prefix, receptor_pdbqt=receptor, ligand_types=ligand_types,
    hydrated=True, expected_sha256=expected,
)
print(report["sha256_status"], len(report["map_types"]))
print(report["required_map_types"])
print(report["grid"]["shape"], report["grid"]["samples_per_map"])
```

The example matches 18 maps and the receptor. Eight maps are required
for the declared search, five ligand types plus `W`, `e` (electrostatic)
and `d` (desolvation). Omitting `hydrated` removes the requirement for
`W`. All maps with this prefix are still checked. The grid has 40
intervals per axis, giving 41 × 41 × 41 samples per file.

If you omit `expected_sha256`, the status is `recorded`. Save the JSON
report with your experiment. A later check against the reviewed
`report["sha256"]` detects renamed, added, missing and modified files.
On first inspection a matching receptor filename cannot prove that its
bytes generated the maps. Treat the ligand type list as an explicit
declaration. The validator never infers it from the external ligand.

## Reuse the physical box

Read the sealed PyUnitWizard records with their field names. You can
use the same region for a separate Vina search such as the
[water probe](water_probe.md).

```python
from pyunitwizard.record import QuantityRecord

def grid_length(key):
    return QuantityRecord.from_dict(report["grid"][key]).to_quantity(
        field="bindingmt.autodock4." + key, unit="angstrom"
    )

box = bmt.BoxRegion(center=grid_length("center"), size=grid_length("size"))
print(grid_length("spacing"), grid_length("size"))
```

The spacing is 0.375 Å and the size is 15 Å on each axis. This box
carries geometry only. The normal BindingMT Vina adapter still computes
its own maps. The [external AD4 example](../../devguide/validation/water_docking.md#external-1uw6-check)
uses a separately prepared hydrated ligand and the upstream engine.
