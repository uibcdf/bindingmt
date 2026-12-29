# Which fixed waters changed between two searches?

Use `bmt.compare_fixed_water_docking(before, after)` on two results
from the same modeled structure. It reports added, removed and shared
waters, both native top scores and the RMSD between the two top ligand
poses. You can reopen the results first. The comparison uses MolSysMT
and the saved inputs. It makes no engine calls.

## Prepare a small example

This optional setup uses synthetic methanol and two waters to exercise
the API with RDKit and Vina 1.2.7. It has no biological interpretation.
For your own calculation start with the [fixed-water recipe](fixed_waters.md),
one `PreparedLigand` and a `BoxRegion` in the receptor frame.

```python
import bindingmt as bmt
import molsysmt as msm
import pyunitwizard as puw
from molsysmt.native import Structures

def molecule(smiles, xyz, first_id):
    graph = msm.convert("smiles:" + smiles, to_form="rdkit.Mol")
    graph = msm.convert(graph, to_form="molsysmt.MolSys")
    pose = Structures(coordinates=puw.quantity([xyz], "angstrom"))
    system = msm.convert([graph, pose], to_form="molsysmt.MolSys")
    system = msm.build.add_missing_hydrogens(
        system, mode="fixed_chemical_state", pH=None, engine="RDKit", return_report=True
    )["molecular_system"]
    ids = [str(first_id + i) for i in range(msm.get(system, n_atoms=True))]
    msm.set(system, element="atom", atom_id=ids)
    return system

water_a = molecule("O", [[-3, 0, 0]], 1)
base = molecule("CO", [[0, 0, 0], [1.4, 0, 0]], 11)
water_b = molecule("O", [[4, 0, 0]], 21)
system = msm.merge([water_a, base, water_b])
options = dict(
    charge_options={"method": "gasteiger_marsili"},
    typing_options={"typing_scheme": "autodock4", "method": "chemical_environment"},
)
ligand = bmt.prepare_ligand(base, selection="all", **options)
box = bmt.BoxRegion(
    center=puw.quantity([0, 0, 0], "angstrom"),
    size=puw.quantity([10, 10, 10], "angstrom"),
)
```

The two water oxygens have input indices 0 and 9. The base occupies
indices 3 through 8. Use MolSysMT selections on your own source.

```python
def receptor(label, waters):
    return bmt.prepare_receptor(
        system, selection=[3, 4, 5, 6, 7, 8], state_id=label, fixed_waters=waters, **options
    )

dry = receptor("dry", None)
one = receptor("B", [9])
both = receptor("A+B", [0, 9])
```

## Capture both inputs and keep the same protocol

The following cell runs three small, serial searches. Choose a positive
seed and an explicit CPU count. Keep the same box, base selection,
preparation methods, ligand, atom order and scoring function. Use
`capture_backend_inputs=True` before docking. Only share the saved
results where sharing the embedded molecular inputs is appropriate.

```python
import json

protocol = bmt.VinaProtocol(
    scoring="vina", cpu=1, seed=123, exhaustiveness=1, n_poses=2,
    capture_backend_inputs=True,
)
problems = [
    bmt.DockingProblem(receptor=rec, partner=ligand, search_domain=box)
    for rec in (dry, one, both)
]
saved = [
    json.dumps(outcome.result.to_dict(), allow_nan=False)
    for outcome in bmt.dock_many(problems, protocol)
]
```

## Compare after reopening

```python
import json
import bindingmt as bmt

dry_result, one_result, both_result = [
    bmt.DockingResult.from_dict(json.loads(text)) for text in saved
]
single = bmt.compare_fixed_water_docking(dry_result, one_result)
pair = bmt.compare_fixed_water_docking(one_result, both_result)
print(single["water_oxygen_indices"])
print(pair["water_oxygen_indices"])
print(pair["before"]["score"], pair["after"]["score"])
print(pair["top_pose_rmsd"])
for arm in ("before", "after"):
    for site in pair[arm]["sites"]:
        print(arm, site["input_atom_indices"][0], site["pdbqt_serials"])
```

| Comparison | Added O | Removed O | Shared O |
| --- | --- | --- | --- |
| Dry to B | 9 | — | — |
| B to A+B | 0 | — | 9 |

Water B moves from serials 4–6 to 7–9 in the file. It remains at the
same coordinates. Compare the zero-based input indices and inspect
`sites` for the full O,H,H mapping. Reversing the arguments reverses
added and removed. A changed ligand, base receptor, shared water
geometry, search settings or inconsistent record raises `ArgumentError`.

## Interpret the result

- The RMSD in Å covers the prepared ligand atoms including retained H,
  without alignment or symmetry correction. It measures a change in
  placement. To measure accuracy, [evaluate both searches against a reference](../../devguide/PUBLIC_API.md)
  using the same atom correspondence and report top-one and best-of-k separately.
- The scores in kcal/mol describe different receptors. Their difference
  cannot establish a water displacement free energy or prove which model
  is better. Keep seeds paired across replicates.
- Use native Vina or Vinardo results from the same engine and software
  versions. A standalone PDBQT lacks the original site assignments.
  The checks reach the precision of the submitted files. Keep the
  common source and its indexing for verification.

See [how the comparison works and when to use hydrated docking](../../devguide/validation/water_docking.md).
