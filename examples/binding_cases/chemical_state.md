# Can I use this ligand as a chemical reference?

[Binding site cookbook](README.md) · [Measurements and replay](../../devguide/validation/data/openplbind_chemical_references_2026-12-27/README.md)

An atom map tells you where the observations belong. Preparing a ligand
also requires agreement on the chemical state. Use these two examples to
decide when to stop and what evidence to keep.

## Inspect the component before using a pose

Use MolSysMT [565e1b08](https://git.uibcdf.org/MolI/molsysmt/commit/565e1b08d0770f8f766c68dd5599190052f2c94b)
for the detailed diagnostics below. Put the two original component
definitions, [XR7.cif](https://files.rcsb.org/ligands/download/XR7.cif)
and [L7C.cif](https://files.rcsb.org/ligands/download/L7C.cif), in the
working directory. These are CCD definitions. The corresponding
complexes are [7LA9](README.md#7la9) and [7U2Z](README.md#7u2z).
On Ixtlilton, [the replay](../../devguide/validation/data/openplbind_chemical_references_2026-12-27/README.md#replay-offline)
identifies both verified copies.

```python
from pathlib import Path
import molsysmt as msm

references = {}
for name in ("XR7", "L7C"):
    references[name] = msm.physchem.get_chemical_template(
        name, source=Path(name + ".cif").read_bytes(),
        method="ccd_canonical_descriptor", descriptor_program="CACTVS",
        hydrogen_policy="stored_counts",
    )
    report = references[name]["report"]
    descriptor = report["descriptor"]
    print(name, report["status"], descriptor["n_graph_matches"],
          descriptor["n_compatible_matches"])
```

```text
XR7 conflict 8 0
L7C constructed 1 1
```

## Inspect rejected XR7 matches

Run this in the same session. Count the correspondence maps that fail
each chemical check, then inspect the affected CCD atom names.

```python
descriptor = references["XR7"]["report"]["descriptor"]
detail = descriptor["chemistry_conflicts"]
assert descriptor["search_complete"] and not detail["witnesses_truncated"]
print(detail["matches_by_field"])
print([row["source_atom_id"] for row in detail["witnesses"]])
```

Expect `{'atom_is_aromatic': 8}` and the names **C04, C11, C13, C27,
C28, C30, N02 and N03**. The count refers to eight rejected maps.
Each map disagrees at all eight atoms. At those rows the CCD reports
nonaromatic atoms. RDKit perceives them as aromatic in the sanitized
CCD graph and the parsed canonical descriptor.

**Stop before applying the template.** Normalizing orders on already
declared aromatic bonds cannot settle an atom flag discrepancy. The
[7LA9 observation](../../devguide/validation/data/openplbind_7la9_2026-12-27/README.md) still describes 115
direct protein contacts. Seven of the affected atoms participate in
18 of them. Keep that result while reviewing which chemical state, if
any, is appropriate for preparation.
The [next recipe](xr7_model.md) evaluates a separate neutral model
and shows how to locate residual overlaps outside the site.

## L7C · check the symmetry map

The L7C template passed the descriptor check. To compare symmetry,
explicitly normalize its 12 declared aromatic bonds on a copy and
check whether the map search was exhaustive.

```python
assert references["L7C"]["report"]["status"] == "constructed"
template = references["L7C"]["template"]
projection = msm.physchem.normalize_aromatic_bond_orders(template)
maps = msm.chemical_states.get_atom_correspondences(
    projection["molecular_system"], max_matches=256
)
print(len(projection["report"]["changed_bond_indices"]))
print(maps["search_complete"], maps["atom_correspondences"].shape)
```

Expect `12` and `True (1, 25, 2)`. There is one map of 25 atom pairs.
For a previously prepared ligand, first check the atom names and
elements, assess compatibility and apply the template on a copy.
The [7U2Z example](../../devguide/validation/data/openplbind_chemical_references_2026-12-27/l7c.py) does that, preserves the
stored coordinates through H5MSM and reopens the original five pilot
and 34 paired poses. An applicable comparison map says nothing about
the preferred protonation state in another environment.
