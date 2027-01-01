# How do I keep selected waters in a rigid receptor?

Use `bmt.prepare_receptor(system, fixed_waters=...)` when you have a
modeled structure and a reason to hold specific waters fixed. Pass the
returned `PreparedReceptor` directly to `DockingProblem`. The default
receptor selection is protein. Omitting `fixed_waters` preserves the
previous behavior of any explicit `selection`, including `'all'`.

## Choose the water on the input structure

Supply one structure with a complete chemical graph. MolSysMT uses
RDKit to recognize neutral water with two indexed hydrogens. The input
must include their positions, formal charges, bond orders and aromatic
flags. A deposited oxygen coordinate by itself cannot supply them.
The choice of which waters to keep and which model to use stays with you.

For your own `system`, skip the setup cell and change the selection
and preparation options below. To reproduce this example, run from the checkout
root with the [shared data](../../devguide/shared_development_data.md).
This setup reconstructs the [7U2Z protein and three modeled waters](../../devguide/validation/data/openplbind_7u2z_shell_2026-12-27/README.md)
using the original MolSysMT procedure. The local data and this helper
are needed only for the example.

```python
import runpy
from pathlib import Path

data = Path("/fast_data_2/MolI/bindingmt/local_data")
study = Path("devguide/validation/data/fixed_waters_2026-12-28")
system = runpy.run_path(str(study / "receptors.py"))["load_system"](data)
```

H is the chain label here. Select the oxygen **on the modeled input**
or select the whole molecule. In either case the receptor keeps O and
both H. Multiple waters can be requested in one MolSysMT selection.
Keep the ligand, the waters and any unwanted components out of the
base receptor selection. An empty water selection, an alcohol oxygen,
a lone H or a partial O–H pair stops preparation.

```python
import bindingmt as bmt

options = dict(
    charge_options={"method": "gasteiger_marsili"},
    typing_options={"typing_scheme": "autodock4", "method": "chemical_environment"},
)
dry = bmt.prepare_receptor(system, state_id="dry", **options)
one = bmt.prepare_receptor(
    system,
    state_id="H556",
    fixed_waters="chain_id=='H' and group_id=='556' and atom_type=='O'",
    **options,
)
print(dry.n_atoms, one.n_atoms)
```

This gives 3,408 and 3,411 atoms. The charge and atom typing methods
are explicit choices for this example. For an input with valid assigned
charges and named AutoDock4 types, omit those options.

## Check the exported identity

Atom indices start at zero. The original indices refer to the modeled
structure passed into `prepare_receptor`. The selected indices refer to
the extracted receptor before nonpolar H reduction. PDBQT serials start
at one. Read the chain and group from the input record because the
PDBQT presentation can change labels.

```python
site, = one.metadata["fixed_waters"]["sites"]
print(site["oxygen_chain_id"], site["oxygen_group_id"])
print(site["input_atom_indices"], site["selected_atom_indices"])
print(site["prepared_atom_indices"], site["pdbqt_serials"])
assert bmt.audit_preparation_charges(one)["assessment"] == "consistent"
assert [one.atom_types[i] for i in site["prepared_atom_indices"]] == ["OA", "HD", "HD"]
```

```text
H 556
[5601, 5602, 5603] [5598, 5599, 5600]
[3408, 3409, 3410] [3409, 3410, 3411]
```

The [three-water receptor](../../devguide/validation/data/fixed_waters_2026-12-28/receptors.json)
has the same H/556 at serials 3412–3414. Comparing serials alone
would identify different waters.

## Run matched problems when ready

Supply one prepared ligand and one `BoxRegion` in the same coordinate
frame. Use a distinct state ID for each receptor. Defining this function
does no work. Calling it starts two Vina searches with the same seed
and box. For a single receptor, use `bmt.dock(problem, protocol)`.

```python
def dock_pair(dry, wet, ligand, box, protocol):
    problems = [
        bmt.DockingProblem(receptor=rec, partner=ligand, search_domain=box)
        for rec in (dry, wet)
    ]
    return [outcome.result for outcome in bmt.dock_many(problems, protocol)]

# protocol = bmt.VinaProtocol(cpu=1, seed=123, exhaustiveness=2, n_poses=5)
# dry_result, wet_result = dock_pair(dry, one, ligand, box, protocol)
# preparation = wet_result.provenance["preparation"]["receptor"]
# print(preparation["state_id"], preparation["metadata"]["fixed_waters"]["sites"])
```

Use `result.to_dict()` and `bmt.DockingResult.from_dict(record)` to
keep these decisions with the returned poses. A standalone PDBQT does
not carry this complete record. Keep the modeled source and its parent
map if you need to return to deposited atom identities.

This workflow holds all selected waters fixed. It does not estimate
occupancy, exchange, preferred orientations or displacement energies.
The [earlier 7U2Z searches](README.md#7u2z) compared three waters as a
group against the dry model. The [matched single-water study](water_recovery.md)
uses H/556 alone and a separately selected probe pose. The
[7LA9 observations](solvent.md) illustrate why a recurring oxygen
position still needs a chemical model.
