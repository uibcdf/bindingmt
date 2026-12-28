# Which waters lie near both XR7 and the protein in 7LA9?

[Binding site cookbook](README.md#7la9) · [Measured contacts](../../devguide/validation/data/openplbind_7la9_solvent_2026-12-28/solvent.json) · [Study and reproduction](../../devguide/validation/data/openplbind_7la9_solvent_2026-12-28/README.md)

The [direct site](README.md#7la9) contains 60 protein atoms within
4 Å of XR7. Neither Tyr97 belongs to that site. Yet on each chain,
an observed water oxygen lies within 3 Å of the Tyr97 hydroxyl
oxygen and an XR7 oxygen. This recipe checks those positions and
explains why we keep them separate from the direct site.

Run the cells in order from the repository root with PyUnitWizard.
They read the small result in Git. No network, shared drive or
structure preparation is needed.

## Require the same oxygen on both sides

Start with the nine waters and one ethylene glycol (EDO) that touch
XR7 at 4 Å. EDO has two oxygens. For each cutoff keep a solvent
oxygen if it has **both** a protein N or O neighbor and an XR7 N or
O neighbor. The cutoff applies independently to both distances.

```python
import json
from hashlib import sha256
from pathlib import Path
import pyunitwizard as puw
from pyunitwizard.record import QuantityRecord

path = Path("devguide/validation/data/openplbind_7la9_solvent_2026-12-28/solvent.json")
raw = path.read_bytes()
assert sha256(raw).hexdigest() == "5b323e1dad57f13d687b160bd9639a08f86a04582940533c8606e0e5fe903fa0"
report = json.loads(raw)
atoms = report["atoms"]

def lengths(record, field):
    q = QuantityRecord.from_dict(record).to_quantity(
        field="7LA9.solvent." + field, unit="angstrom", dimensionality={"[L]": 1}
    )
    return puw.get_value(q, to_unit="angstrom")

def label(i):
    a = atoms[str(i)]
    return f"{a['chain_id']}.{a['group_name']}{a['group_id']}.{a['atom_name']}"

cutoffs = lengths(report["cutoffs"], "cutoffs")
screens = dict(zip(cutoffs, report["screens"], strict=True))
for cutoff, result in screens.items():
    ids = result["shared_oxygen"]
    print(f"{cutoff:.1f} Å", len(result["shared_groups"]), *(label(i) for i in ids))
```

```text
3.0 Å 2 JA.HOH312.O LA.HOH302.O
3.2 Å 3 JA.HOH301.O JA.HOH312.O LA.HOH302.O
3.5 Å 3 JA.HOH301.O JA.HOH312.O LA.HOH302.O
4.0 Å 4 JA.HOH301.O JA.HOH312.O LA.HOH301.O LA.HOH302.O
```

The two waters numbered 301 are different observations. At 3.5 Å
only JA 301 qualifies. LA 301 needs 3.754682 Å to reach XR7 O09.
Use the chain label and the atom index to preserve this distinction.

## Look up the neighbors at 3.5 Å

Use the saved pair membership. The distances are displayed in Å.
The last column checks whether that partner atom also occurs in the
original **direct** protein–XR7 contacts at 4 Å.

```python
primary = screens[3.5]
for role in ("protein", "ligand"):
    table = report["contacts"][role]
    distances = lengths(table["distances"], "distances")
    for row in primary["pair_rows"][role]:
        oxygen, partner = table["pairs"][row]
        if oxygen in primary["shared_oxygen"]:
            covered = report["direct_membership"][role][str(partner)]
            status = "atom" if covered["atom"] else "group only" if covered["group"] else "neither"
            print(label(oxygen), label(partner), f"{distances[row]:.6f}", status)
```

```text
JA.HOH301.O C.PRO86.O 2.502117 atom
JA.HOH312.O C.TYR97.OH 2.820490 neither
JA.HOH312.O C.CYS136.N 3.250919 group only
LA.HOH302.O E.TYR97.OH 2.579005 neither
JA.HOH301.O R.XR7201.O01 3.080185 atom
JA.HOH312.O R.XR7201.O02 2.720100 atom
LA.HOH302.O R.XR7201.O08 2.853598 atom
```

For Cys136 on C another atom of the residue contacts XR7 directly.
Its backbone N enters the solvent comparison. On E, the distance
from water LA 302 to Cys136 N is 3.500823 Å. Rounding to two decimals
before applying the cutoff would incorrectly add that neighbor.
Both Tyr97 hydroxyl oxygens are outside the original contact residues.
The direct site still contains the same 60 protein atoms.

## Why did ethylene glycol drop out?

Repeat the earlier comparison allowing **any heavy atom**. Check which
EDO atom gives the shortest distance on each side.

```python
for role in ("ligand", "protein"):
    entry = report["closest_edo_all_heavy"][role]
    solvent, partner = entry["pair"]
    distance, = lengths(entry["distances"], "distances")
    print(label(solvent), label(partner), f"{distance:.6f}")
```

```text
CA.EDO201.O1 R.XR7201.C17 2.951731
CA.EDO201.O2 E.MET149.CE 3.393489
```

These minima use different EDO oxygens and both partner atoms are
carbon. Even at 4 Å neither EDO oxygen has a protein N or O neighbor.
Only O1 has an XR7 oxygen neighbor at that cutoff.

The observed water positions lack hydrogens. This comparison measures
proximity. Hydrogen bonding, water orientation and whether to retain
any solvent during docking remain open.

## Does the Tyr97 pattern recur in the other dimers?

The deposited structure has two other dimers. For this follow-up,
look at all the observed waters in each dimer. Ask whether the same
water oxygen lies within 3 Å of Tyr97 OH and XR7 O02 or O08. The last
two columns give distances in that order. Use the indices in each
assembly's own atom table.

```python
raw = path.with_name("tyr97.json").read_bytes()
assert sha256(raw).hexdigest() == "93333fa67b8a4d5da1902080e2fe353d1715ed74cf6290372a497017df0f70e4"
dimers = json.loads(raw)["assemblies"]
for number, dimer in dimers.items():
    first, second = dimer["screens"]
    assert first["triples"] == second["triples"] and not dimer["direct_pairs"]
    distances = lengths(first["distances"], "distances")
    for triple, (left, right) in zip(first["triples"], distances, strict=True):
        tyr, water, xr7 = [dimer["atoms"][str(i)] for i in triple]
        print(number, tyr["chain"], water["chain"], water["group"],
              xr7["chain"], xr7["name"], f"{left:.3f}", f"{right:.3f}")
```

```text
1 A HA 303 G O02 2.544 2.850
1 D KA 305 G O08 2.568 2.807
2 B IA 316 O O08 2.724 2.723
2 F MA 301 O O02 2.453 2.689
3 C JA 312 R O02 2.820 2.720
3 E LA 302 R O08 2.579 2.854
```

Each chain has one such water. The same six triples occur at 3.5 Å.
For dimer 2, chain B is near O08 and chain F near O02. Inferring the
ligand oxygen from the order of the protein chains would swap them.
These [six observations](../../devguide/validation/data/openplbind_7la9_solvent_2026-12-28/tyr97.json) come from one crystal.
They suggest a pair of water positions to test separately during
preparation. They do not establish a binding advantage.
