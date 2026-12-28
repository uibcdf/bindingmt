# Can the site stay the same while the receptor has clashes?

[Binding site cookbook](README.md#7la9) · [XR7 diagnostic](chemical_state.md#inspect-rejected-xr7-matches) · [Measurements and replay](../../devguide/validation/data/openplbind_xr7_model_2026-12-27/README.md)

**Yes.** The same 115 atom pairs occur in all six 7LA9 models. Even
the model with the worst overlap preserves every contact. Use the two
checks below to separate a question about binding geometry from a
question about model preparation.

## Check a proposed ligand state

In the [7LA9 experiment](https://pmc.ncbi.nlm.nih.gov/articles/PMC11727429/),
the inhibitor is NC-III-49-1. We tested the neutral representation
of [CHEMBL5170488](https://www.ebi.ac.uk/chembl/api/data/molecule/CHEMBL5170488.json)
against [PubChem CID 162394475](https://pubchem.ncbi.nlm.nih.gov/compound/162394475).
Use MolSysMT [565e1b08](https://git.uibcdf.org/MolI/molsysmt/commit/565e1b08d0770f8f766c68dd5599190052f2c94b)
with RDKit. The two SMILES below are from the saved database records.
This first check needs no files or network access.

```python
import molsysmt as msm

chembl = "CCS(=O)(=O)Nc1ccc(OCCOCCOCCOCCOc2ccc(NS(=O)(=O)CC)cc2-c2cn(C)c(=O)c3ccccc23)c(-c2cn(C)c(=O)c3ccccc23)c1"
pubchem = "CCS(=O)(=O)NC1=CC(=C(C=C1)OCCOCCOCCOCCOC2=C(C=C(C=C2)NS(=O)(=O)CC)C3=CN(C(=O)C4=CC=CC=C43)C)C5=CN(C(=O)C6=CC=CC=C65)C"
model, check = (msm.convert("smiles:" + s, to_form="molsysmt.MolSys")
                for s in (chembl, pubchem))
maps = msm.chemical_states.get_atom_correspondences(
    model, reference_molecular_system=check, max_matches=128
)
inventory = msm.physchem.get_hydrogen_inventory(model)
assert inventory["status"] == "available"
print(maps["search_complete"], maps["atom_correspondences"].shape)
print(sum(inventory["total_hydrogen_counts"]))
```

```text
True (8, 61, 2)
50
```

Each of the eight maps pairs all 61 heavy atoms. The two encodings
describe the same state under this comparison. They cannot tell us
which state predominates in the crystal. The [named atom check](../../devguide/validation/data/openplbind_xr7_model_2026-12-27/model.py)
retains the failed direct template assessment, puts the observed
coordinates on the separate model, then checks the 50 generated H
against the counts for each parent. The original CCD stays unchanged.

## Inspect what the contact count misses

For this part use the [verified local files](../../devguide/validation/data/openplbind_xr7_model_2026-12-27/README.md#replay-offline)
on Ixtlilton. The saved protein variants contain the original XR7 as
a positional reference. `initial` uses the first side-chain repair,
`tp` changes the reconstructed Leu164 on C, `oxt` adds terminal oxygens,
and `caps` adds acetyl and N-methylamide groups. The two `phi` controls
change only the acetyl orientations on the `tp` model.

```python
from pathlib import Path
import json
from bindingmt import pyunitwizard as puw

study = Path("/fast_data_2/MolI/bindingmt/local_data/openplbind-xr7-model-20261227")
variants = json.loads((study / "protein.json").read_text())["variants"]
for name, row in variants.items():
    screen = row["overlaps"]
    assert screen["unit"] == "nm" and screen["n_pairs_unassessed"] == 0
    peak = puw.quantity(screen["max_overlap_nm"], "nm")
    print(name, row["contacts"], screen["n_overlaps"],
          round(float(puw.get_value(peak, to_unit="angstrom")), 3))
```

```text
initial-oxt 115 3 1.153
initial-caps 115 6 1.153
tp-oxt 115 2 0.495
tp-caps 115 5 0.952
tp-phi-60 115 2 0.526
tp-phi-120 115 2 0.526
```

The columns give the variant, direct protein–XR7 pairs at 4 Å,
overlaps of at least 0.4 Å involving a generated heavy atom and
the largest overlap in Å. The [producer](../../devguide/validation/data/openplbind_xr7_model_2026-12-27/boundaries.py)
checks the identity of every contact using the atom maps.

## Locate a remaining overlap

Continue in the same session. Open the matching H5MSM file before
looking up indices. Inserting groups changes the numbering.

```python
import molsysmt as msm

name = "tp-phi-60"
system = msm.h5msm.read(str(study / "protein" / (name + ".h5msm")))
def labels(field):
    return msm.get(system, element="atom", **{field: True})

chains, groups, atoms = map(labels, ["chain_id", "group_name", "atom_name"])
for pair in variants[name]["overlaps"]["witnesses"]:
    print(*(f"{chains[i]}.{groups[i]}.{atoms[i]}" for i in pair["atom_indices"]))
```

```text
E.NME.N E.LEU.CD1
C.LEU.CG C.LEU.O
```

Both involve Leu164, the last visible residue in each chain. Neither is
near the binding site. Neither control with OXT supplies the missing
N-terminal hydrogens. Retain the six geometries for comparison. A
docking receptor still needs justified ends, a local geometry check
and a complete assigned chemical state.
