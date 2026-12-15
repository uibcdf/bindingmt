# Which residue pairs contribute most to the direct interaction?

Take one prepared dimer. For each residue of the first partner and each
residue of the second, inspect the **sum of the Coulomb and Lennard-Jones
terms** at the supplied coordinates. Negative contributions favor the
interaction in this model. Positive contributions oppose it. The components
can have opposite signs.

This example uses the archived TcTIM model P52270 fine, seed 1732.
It is a proposed orientation. A favorable term cannot validate that
orientation or establish a residue's effect on binding. A binding free
energy would also require a reference state and treatment of solvent and
configurational sampling. See the [independent reference comparison](../devguide/checkpoints/2026-12-14_tctim_orientations.md).

## Open the prepared model

Run the blocks in order on Ixtlilton with the [reviewed sources](../devguide/checkpoints/2026-12-14_candidate_review.md).
The [shared ZIP](../devguide/checkpoints/2026-12-14_tctim_orientations.md#offline-replay)
includes the exact H5MSM and a previous report restricted to 60 heavy-atom
contacts at 5 Å. Only the H5MSM provides coordinates.

```python
import json
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import bindingmt as bmt
import molsysmt as msm

root = Path("/fast_data_2/MolI/bindingmt/local_data/tctim-orientations-2026-12-14")
archive = root / "P52270.zip"
assert sha256(archive.read_bytes()).hexdigest() == (
    "d337b6e80448c09402f67242ce05f982fafaa358abd8b21d38a5bab85828a378"
)
with ZipFile(archive) as bundle, TemporaryDirectory() as folder:
    path = Path(folder) / "P52270-fine-1732.h5msm"
    path.write_bytes(bundle.read(path.name))
    selected = json.loads(bundle.read(path.with_suffix(".json").name))
    system = msm.h5msm.read(str(path))
```

## Measure all pairs

Reuse the [preparation recipe](../devguide/checkpoints/2026-12-14_interface_energies.md#offline-replay)
for this particular structure. Both selections include hydrogens. The input
has two complete chains with 251 groups each. MolSysMT builds and verifies
the model and evaluates the partitions. BindingMT assigns them to the
original groups. Keep the previous parent identifier across measurements.

```python
model = msm.third_party.openmm.build_parameterized_system(
    system, {}, forcefield="AMBER14", non_bonded_method="CutoffNonPeriodic",
    cutoff_distance="1 nm", constraints=None, rigid_water=False, remove_cm_motion=False,
)
row = bmt.measure_interface_energies(
    system, model=model, participants={"A": "chain_index==0", "B": "chain_index==1"},
    source_id=selected["source_id"], group_pairs=None, max_group_pairs=70000,
)
if row["status"] != "evaluated":
    raise RuntimeError(row["reason"])
assert row["coverage"]["mode"] == "complete"
assert row["coverage"]["n_unassessed"] == 0
print(row["unit"], row["totals"])
```

## Read both ends of the distribution

The report uses kJ/mol. Use the numerical tolerance to set aside terms
indistinguishable from zero at that precision. It carries no statistical
or biological significance. Keep original group indices when labels
repeat. Within each sign, break ties by the ordered pair of indices.

```python
labels, net = {}, {}
for side in row["sides"]:
    for group in side["groups"]:
        index = group["group_index"]
        net[index] = group["totals"]["total_kj_mol"]
        labels[index] = (
            side["name"], group["chain_id"], group["group_name"], group["group_id"], index
        )

energy = row["energies"]
atol = row["provider"]["reference_tolerance"]["atol_kj_mol"]
totals = energy["total_kj_mol"]
pairs = row["group_pairs"]
for title, sign in [("favorable", -1), ("unfavorable", 1)]:
    indices = [i for i, value in enumerate(totals) if sign * value > atol]
    indices.sort(key=lambda i: (-sign * totals[i], pairs[i]))
    print(title, len(indices), "of", len(pairs))
    for i in indices[:5]:
        a, b = pairs[i]
        print(labels[a], labels[b], {key: values[i] for key, values in energy.items()})
        print("Each residue against its entire opposite chain", net[a], net[b])
```

At the stated 10⁻⁵ kJ/mol numerical tolerance, 275 pairs have a negative
total and 176 a positive one. The other 62,550 include 62,548 exact zeros.
The same residue participates in both extremes. All values below are kJ/mol.

| A | B | Original indices | Coulomb | Lennard-Jones | Pair total |
| --- | --- | --- | ---: | ---: | ---: |
| Thr76 | Gln66 | 75, 316 | −34.692 | −3.461 | −38.152 |
| Thr76 | Glu78 | 75, 328 | +7.804 | −1.009 | +6.795 |

**Glu78 has a positive term with Thr76 and a negative net term with chain A**
(−7.690 kJ/mol). Thr76 contributes −132.364 kJ/mol across all of chain B.
These net values come from `group["totals"]`. Adding the group totals on
either side recovers the same interface energy. Adding both sides counts
it twice.

## Check what a contact list leaves out

The 5 Å display selection and the 1 nm interaction cutoff answer different
questions. Check the reported subset against the complete calculation.

```python
from math import fsum, isclose

by_pair = dict(zip(map(tuple, pairs), totals, strict=True))
subtotal = fsum(by_pair[tuple(pair)] for pair in selected["group_pairs"])
total = fsum(totals)
assert isclose(subtotal, selected["reported_totals"]["total_kj_mol"], abs_tol=atol)
assert isclose(total - subtotal, selected["remainder"]["total_kj_mol"], abs_tol=atol)
print(len(selected["group_pairs"]), subtotal, total - subtotal, total)
```

The 60 reported pairs contribute −503.099 kJ/mol. The remaining
62,941 cells together contribute −83.085 kJ/mol, giving −586.184 kJ/mol.
An omitted pair in the archived selection has unknown individual energy
until measured. Zero energy alone cannot tell whether all atomic pairs
were outside the cutoff, excluded or evaluated with zero sum. The default
counts apply to the entire request. The final optional block uses a newer
MolSysMT revision to distinguish these cases.

To ask whether the sign persists, use
[`compare_interface_energies` with explicit group maps](../devguide/archive/interface_energies.md#compare-runs).
Report the assessed runs and distinct parent counts for each pair. In the
[four contact lists](../devguide/checkpoints/2026-12-14_interface_energies.md#committed-source-verification),
only 15 of 164 pairs occurred in all four lists. Five pairs changed sign
across their available measurements. An absent observation cannot establish
agreement.

## Check the group axes directly in MolSysMT

This optional check repeats the partition calculation. It tests the
attribution to residues. It uses the same numerical engine as BindingMT.
Ask MolSysMT for one list of prepared atom indices per group. A flat list
for each chain would give just the whole interface.

```python
from itertools import product

axes = [
    msm.get(system, element="group", selection=f"chain_index=={i}", atom_index=True)
    for i in (0, 1)
]
direct = msm.molecular_mechanics.get_non_bonded_partition_energies(model, *axes)
assert direct["status"] == "evaluated" and direct["energy_unit"] == row["unit"]
group_axes = []
for key, side in zip(("selection", "selection_2"), row["sides"], strict=True):
    assert direct[key] == [group["atom_indices"] for group in side["groups"]]
    group_axes.append([group["group_index"] for group in side["groups"]])
assert list(product(*group_axes)) == list(map(tuple, pairs))
for term, matrix in direct["energies"].items():
    assert [value for line in matrix for value in line] == energy[term]
print(direct["shape"], direct["coverage"])
```

Here `direct["energies"]["total_kj_mol"][i][j]` belongs to the pair
`(group_axes[0][i], group_axes[1][j])`. Matrix positions and original
group indices differ on the second chain. For a separate OpenMM Reference
check, use [the crossed potential on mapped particles](../devguide/validation/data/template_complex_tims_2026-12-11/replay_interface_energies.py)
with `get_non_bonded_potential_energy`. In an OpenMM Context the selections
must refer to the particle order.

## Optional coverage for individual cells

For this block use [MolSysMT 75bbb6a46](https://git.uibcdf.org/MolI/molsysmt/commit/75bbb6a46ec2107912eb43dfd5981ac9fbf63b3e)
or a compatible provider from the start. The earlier provider in the
candidate receipt supports the preceding blocks. Request counts directly
from MolSysMT, preserving the same prepared model and both axes.

```python
import numpy as np

detail = msm.molecular_mechanics.get_non_bonded_partition_energies(
    model, *axes, return_cell_coverage=True,
)
if detail["status"] != "evaluated":
    raise RuntimeError(detail["reason"])
assert detail["energies"] == direct["energies"]
counts = {key: np.asarray(value) for key, value in detail["cell_coverage"].items()}
sizes = np.outer([len(g) for g in axes[0]], [len(g) for g in axes[1]])
evaluated = counts["n_evaluated"]
outside = counts["n_outside_cutoff"]
excluded = counts["n_excluded"]
assert np.array_equal(evaluated + outside + excluded, sizes)
assert np.all(counts["n_modified"] <= evaluated)
for key, matrix in counts.items():
    assert matrix.sum() == detail["coverage"][key]

zero = np.asarray(detail["energies"]["total_kj_mol"]) == 0.0
print("All outside cutoff", np.count_nonzero(zero & (outside == sizes)))
print("All excluded", np.count_nonzero(zero & (excluded == sizes)))
print("Mixed exclusions and cutoff", np.count_nonzero(
    zero & (evaluated == 0) & (excluded > 0) & (outside > 0)
))
print("Evaluated with zero net energy", np.count_nonzero(zero & (evaluated > 0)))
```

These are exact zeros. The sign table additionally sets aside nonzero
values within numerical tolerance. Modified exceptions already contribute
to the evaluated counts, even beyond the ordinary cutoff.

For this geometry all 62,548 exact zeros are outside the cutoff. Of 453
residue pairs with at least one evaluated atomic interaction, two fall
within tolerance. The remaining 451 supply the two signed lists above.
For Thr76–Gln66 the calculation included all 238 atomic pairs. For
Thr76–Glu78 it included 168 of 210. These counts describe how the model
was evaluated. They are not confidence scores.
