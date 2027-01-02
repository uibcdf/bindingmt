# Does one fixed water change ligand recovery?

A repeated water position is a hypothesis. Test it against a dry receptor
and a separate observed-water control, keeping the ligand and search
settings fixed. This example uses a known pocket in 7U2Z. The
[registered control](../../devguide/validation/data/water_methods_2026-12-31/README.md)
has three water searches and nine ligand searches. The examples below
reopen the captures without starting Vina. Verify the [local manifests](../../devguide/shared_development_data.md)
first. For your own experiment keep the corresponding `DockingResult`
objects and substitute your ordered ligand reference.

## Choose one complete water pose

Use a [neutral rigid water probe](water_probe.md) in the dry pocket.
Keep the protein coordinates, state ID and box fixed. Each seed may
contribute several poses. The selection rule counts distinct seeds.

```python
import gzip
import json
from pathlib import Path

import bindingmt as bmt
import molsysmt as msm
from pyunitwizard.record import QuantityRecord

data = Path("/fast_data_2/MolI/bindingmt/local_data")
folder = data / "water-methods-20261231/results"

def load_result(path):
    return bmt.DockingResult.from_dict(json.loads(gzip.decompress(path.read_bytes())))

def load(arm, seed):
    return load_result(folder / f"{arm}-{seed}.json.gz")

options = dict(probe_results=[load("probe", s) for s in (101, 102, 103)], min_seeds=2)
decision = bmt.select_water_probe_site(**options)
print(decision["status"])
site = decision["selected"]
if site is not None:
    xyz = QuantityRecord.from_dict(site["coordinates"]).to_quantity(
        field="bindingmt.water_probe.coordinates", unit="angstrom"
    )
    print(site["n_seeds"], site["seed"], site["pose_id"], xyz)
```

The center and the chosen oxygen must lie strictly inside the box.
The most widely supported site wins. Ties use lower native rank, lower
seed and then lower site index. Preserve all three rows in O,H,H order.
Here the chosen pose is `pose_1` from seed 101 with support from all
three searches. When the decision is `abstained`, leave the predicted
arm unavailable. Keep the dry result.

## Choose a region from the receptor

If the probe box covers more than the pocket of interest, describe the
region before evaluating ligand poses or reference waters. The [paired
study](../../devguide/validation/data/pocket_water_2027-01-01/README.md)
used two named protein atoms on the exact dry PDBQT submitted to Vina.
These are known pocket anchors. Adapt the selection and padding to a
site you can justify from your own receptor.

```python
def pocket_region(dry_receptor_path):
    return bmt.BoxRegion.from_selection(
        dry_receptor_path,
        selection=(
            "chain_id=='A' and "
            "((group_name=='TYR' and group_id=='134' and atom_name=='O') or "
            "(group_name=='ARG' and group_id=='141' and atom_name=='NE'))"
        ),
        padding="3.5 angstrom",
        name="7U2Z receptor anchors",
    )

def select_in_pocket(probe_results, region):
    return bmt.select_water_probe_site(
        probe_results, min_seeds=2, selection_region=region
    )
```

For saved searches apply the region after grouping. Keep each center
and oxygen in the original frame and count only seeds with interior
members. Sites on the region boundary are ineligible. Alternatively,
dock the probe with this `BoxRegion` as its search domain, then apply
the same region in the selector. The two procedures can return
different sites. Keep both decisions when measuring the effect of
changing the sampling domain.

For the paired ligand test, keep the original ligand box on both arms.
When probe sampling used the smaller box, pass
`probe_options=dict(probe_results=probe_results, selection_region=region)`
to `compare_water_recovery`. The comparator checks the region against
the actual submitted probe box and requires containment in the ligand
box. If a recurrent site is absent, use an unavailable predicted arm.

## Build the fixed receptor for a new search

Prepare a neutral HOH template with two bonded, indexed hydrogens and
residue information compatible with the protein. The [7U2Z builder](../../devguide/validation/data/water_methods_2026-12-31/redock.py)
takes an isolated copy of a complete HOH topology, replaces all three
coordinates and assigns new atom and residue IDs. General molecular
operations belong to MolSysMT. The essential preparation sequence below
assumes `source` and `water` are separate, `water` is in O,H,H order
with unique IDs, and `preparation` contains the chosen charge and
typing options. Supply integer group IDs on every atom in a grouped
system. Save the selected pose before ligand docking.

```python
def prepare_pair(source, water, xyz, preparation):
    msm.set(water, element="atom", coordinates=xyz[None, :, :])
    assembled = msm.merge([source, water], return_report=True)
    system = assembled["molecular_system"]
    mapping = dict(assembled["report"]["occurrences"][1]["atom_correspondence"])
    indices = [mapping[i] for i in range(3)]
    assert indices in msm.physchem.get_water_sites(system)["water_atom_indices"].tolist()
    dry = bmt.prepare_receptor(system, state_id="dry", **preparation)
    predicted = bmt.prepare_receptor(
        system, state_id="predicted", fixed_waters=[indices[0]], **preparation
    )
    return dry, predicted
```

Keep the submitted dry receptor identical to the one used to dock the
probe. For a separate observed arm [select the original water](fixed_waters.md)
on the same modeled input. Run [matched Vina searches](compare_fixed_waters.md)
with the same prepared ligand, CPU count, positive seed, effort, cap,
energy window and `capture_backend_inputs=True` for each arm. Here the
only observed oxygen used is H/556. Both of its hydrogens were modeled.

## Compare first and best recovery

Pick the physical pose rows in **reference order**. Use zero-based
indices after preparation and any PDBQT reordering. Check correspondence
and supply length coordinates in the same receptor frame. The study
checked the first 25 written L7C atoms against the 25 heavy atoms in
the deposited model. The last written atom is a hydrogen.

```python
inputs = data / "candidate-controls-3611a93c-20261226/inputs"
crystal = msm.h5msm.read(str(inputs / "ligand-fixed-state.h5msm"))
reference = msm.get(crystal, element="atom", coordinates=True)[0]
dry = {s: load("dry", s) for s in (123, 124, 125)}
names = list(msm.get(crystal, element="atom", atom_name=True))
assert len(names) == 25
assert dry[123].problem_info["partner"]["value"]["atom_names"][:25] == names
for method, arm in [("fixed", "observed"), ("predicted", "predicted")]:
    pairs = {s: dict(dry=r, water=load(arm, s)) for s, r in dry.items()}
    report = bmt.compare_water_recovery(
        pairs, reference, water_method=method, pose_atom_indices=range(25),
        rmsd_cutoff="2 angstrom",
        probe_options=options if method == "predicted" else None,
    )
    print(arm, report["counts"])
    for row in report["seeds"]:
        print(row["seed"], row["water"]["first"]["rmsd"], row["water"]["best"]["rank"])
```

`first` measures native rank one. `best` is the smallest positional RMSD
among the returned poses. Both use an inclusive cutoff, without fitting or
permuting atoms. Count `water_only` as gains and `dry_only` as losses.
H/556 produced three gains here. The predicted water produced none.
The same three dry searches enter both tables. Avoid counting them twice.

Register every planned seed. Use `None` for an unavailable arm or a
`DockingOutcome` to preserve a failure. Empty returns, unavailable inputs,
failures and short returns have separate counts. Only complete pairs enter
the recovery tables. Inspect `row["paired"]` before reading both arms.
To capture a decision with Recorda add `return_recorda=True` and unpack
`report, operation`.

## Use generated W sites instead

Use one [external AD4 inventory](ad4_docking.md) including W for both
arms. Require the same receptor and the exact dry physical ligand after
MolSysMT removes generated W rows. The [1IEP replay](../../devguide/validation/data/water_methods_2026-12-31/replay.py)
also checks every first and best RMSD against the earlier evaluation.

```python
import pyunitwizard as puw

iep = data / "iep-transfer-20261229"
saved = json.loads((iep / "analysis/ligand.json").read_bytes())["dry"]["123"]
ref = saved["reference"]["coordinates"]
ad4 = {
    s: dict(
        dry=load_result(iep / f"results/dry-{s}.json.gz"),
        water=load_result(iep / f"results/hydrated-{s}.json.gz"),
    )
    for s in (123, 124, 125)
}
result = bmt.compare_water_recovery(
    ad4, puw.quantity(ref["value"], ref["unit"]), water_method="hydrated",
    pose_atom_indices=saved["context"]["problem_info"]["physical_indices"],
    rmsd_cutoff="2 angstrom",
)
assert result["counts"]["first"]["both"] == 3
```

Keep AD4 separate from ordinary Vina. No native scores are subtracted.
To study which W sites survived and where they lie, [compare each pose's
water evidence](compare_water_docking.md).
