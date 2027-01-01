# Binding site cookbook

Start with **1SUX** if you have the development checkout and MolSysMT.
It uses a small bundled PDB. Each recipe stands alone. You can read the
results and follow the links to the measurements without any local files.

| Question | Recipe | What runs |
| --- | --- | --- |
| Why do two residue lists disagree? | [1SUX · BTS](#1sux) | Measure contacts and one closest pair on a dimer. |
| Did retaining waters change the result? | [7U2Z · L7C](#7u2z) | Read the saved contact counts for the first poses of four paired searches. |
| How do I keep only selected waters during docking? | [Fixed waters](fixed_waters.md) | Prepare two receptors, check water identities and define a paired Vina run. |
| How much did the top pose move when I changed the water selection? | [Compare fixed waters](compare_fixed_waters.md) | Run a small example, reopen the results and check which waters and poses changed. |
| Are my AutoDock4 maps consistent? | [1UW6 · External grids](autodock4_maps.md) | Validate the inventory, receptor name, samples and hashes, then recover the search box. |
| How do I dock with generated water sites? | [1UW6 · AD4 docking](ad4_docking.md) | Run dry and hydrated AD4 searches through `bmt.dock` and reopen physical poses and W sites separately. |
| Which sites did AutoDock retain or displace? | [1UW6 · water decisions](water_sites.md) | Run the reviewed postprocessor per pose and keep overlap removals and missing samples separate. |
| Which predicted sites match observed water oxygens? | [1IEP · compare water sites](evaluate_water_sites.md) | Reopen a classified result and inspect one-to-one matches, unmatched predictions and missed oxygens per pose. |
| Does one water change positional ligand recovery? | [7U2Z and 1IEP · paired recovery](water_recovery.md) | Select one complete probe pose and compare first and best returns with the dry control. |
| Which W decisions agree with geometry and oxygen matches across seeds? | [1IEP · compare captured searches](compare_water_docking.md) | Reconcile classifications, oxygen matches, ligand recovery and missing evidence. |
| How far did a mapped ligand scaffold move? | [Galectin · compare core displacement](core_motion.md) | Check an ordered map and measure displacement without fitting. |
| Could choosing another pose help? | [Separate choices and references](pose_choices.md) | Freeze choices before evaluating recoveries, losses and abstentions. |
| Could the retained sites fit between the partners? | [1IEP · screen water sites](screen_water_sites.md) | Inspect nearest atoms, conflicts and possible bridges per pose, even for WAT names. |
| Where might a water bind without the drug ligand? | [1UW6 · Water probe](water_probe.md) | Dock one water with Vina and group the oxygen positions by distance across seeds. |
| Which sites recur across searches? | [Summarize water probes](water_probe_sites.md) | Reopen captured searches without Vina, inspect the seeds and change the clustering distances. |
| Did adding water sites improve ligand recovery? | [Paired redocking](paired_redocking.md) | Compare saved dry and hydrated 1UW6 searches by seed against the same twelve atoms. |
| Would a different order put a good pose first? | [Rerank fixed poses](reranking.md) | Test two scoring rules on the same poses and check gains, losses and changes in first-pose RMSD. |
| Are there four sites or four ligand placements? | [7QC5 · AQI](#7qc5) | Build the tetramer and measure one orientation at a time. |
| What would I miss by keeping only one chain? | [7LA9 · XR7](#7la9) | Measure both chains and project a single protein site. |
| Which waters lie close to both partners? | [7LA9 · Tyr97 and XR7](solvent.md) | Inspect four cutoffs and three dimers using only the saved tables in Git. |

Use the [local development environment](../../devguide/MACHINE_HANDOFF.md).
The code uses experimental source APIs. MolSysMT manages the molecules,
assembly, correspondence and geometry. BindingMT records the participants,
contact definition and interpretation of a site. Distances below are in
ångströms (Å) in the deposited frame. The fixed-water recipe separates
preparation from an optional call that starts two searches.

Before using a ligand for preparation, try the [chemical reference
recipe](chemical_state.md). It compares a successful L7C assignment
with the XR7 aromaticity discrepancy and shows when to stop.

## 1SUX

**Does a different fixed distance explain the missing Phe75?** Keep BTS
and both protein chains. Vary only the distance cutoff. Look at both the
number of atom pairs and the number of residue–ligand pairs.

```python
from pathlib import Path

import bindingmt as bmt
import molsysmt as msm
from bindingmt import pyunitwizard as puw

path = Path(msm.__file__).parent / "data/pdb/1sux.pdb"
system = msm.convert(str(path), to_form="molsysmt.MolSys", get_missing_bonds=False)
protein = msm.select(system, 'group_type=="amino acid"')
ligand = msm.select(system, 'group_name=="BTS"')

for cutoff in (4, 4.5):
    interface = bmt.calculate_interface_contacts(
        system, participants={"protein": protein, "ligand": ligand},
        cutoff=puw.quantity(cutoff, "angstrom"), structure_index=0,
        source_id="MolSysMT:data/pdb/1sux.pdb",
    )
    contacts = interface.contact_calculation
    print(cutoff, len(contacts["local_pairs"]), len(contacts["group_pairs"]))

phe = msm.select(system, 'chain_name=="A" and group_id=="75" and group_name=="PHE"')
pair, distance = msm.structure.get_minimum_distances(
    system, selection=phe, selection_2=ligand, structure_indices=[0], pbc=False
)
i, j = pair[0]
names = msm.get(system, element="atom", atom_name=True)
print(names[phe[i]], names[ligand[j]], round(float(puw.get_value(distance, to_unit="angstrom")[0]), 6))
```

Expect **19 pairs at 4 Å and 30 at 4.5 Å**, both covering A Arg71,
A Phe75 and B Tyr102. The closest Phe75 pair, CE1–C2, measures
**3.975552 Å**. Both spheres include it. A rule requiring a distance
strictly below the two local carbon radii plus 0.5 Å gives a 3.90 Å
limit and excludes it. That explains how the two lists can arise on the
same coordinates. The original database preprocessing remains unknown.

[Original annotations and mapping](../../devguide/validation/data/site_1sux_2026-12-27/README.md)
· [Repeat the ROAD and Q-BioLiP rules](../../devguide/validation/data/site_1sux_rules_2026-12-27/README.md)

## 7U2Z

**Which observed atom pairs return with three fixed waters?** Start
with the [four paired searches](../../devguide/validation/data/openplbind_7u2z_pairs_2026-12-27/README.md).
Each seed used one dry receptor and one with waters, the same rigid
ligand and a box derived from the known site. There are 34 poses.
Use the eight rank-one results below. Count a contact only when the
same protein and ligand atoms are within 4 Å as in the reference.

This recipe needs the saved [contact review](../../devguide/validation/data/openplbind_7u2z_contacts_2026-12-27/README.md#reproduce-the-measurements).
Set `path` to your verified copy of `7u2z.json`. The example uses the
[shared data directory](../../devguide/shared_development_data.md) on Ixtlilton.

```python
import json
from hashlib import sha256
from pathlib import Path

path = Path("/fast_data_2/MolI/bindingmt/local_data/site-contact-reviews-20261227/7u2z.json")
raw = path.read_bytes()
assert sha256(raw).hexdigest() == "4553b6f0e0fcc2aefe8c66bfeff918724c0b62a92fde43edc985cfe7330ee95d"
review = json.loads(raw)
for seed in range(7127, 7131):
    dry = review["arms"][f"{seed}-dry"]
    wet = review["arms"][f"{seed}-wet"]
    print(seed, dry["retained"], wet["retained"])
restored = [p for p in review["observed_pairs"] if not p["dry"] and len(p["wet"]) == 4]
print(len(restored), restored[0]["protein"], restored[0]["ligand"])
```

Of the 45 reference pairs, dry poses retained **20, 20, 21 and 20**.
Each pose with waters retained **36**. Nineteen pairs returned in all
four comparisons, including Ile62 O–C15. Four disappeared consistently.
At the 2 Å ligand RMSD criterion, recovery was 0/4 dry and 4/4 with
waters. This is one known site. Keep the [separate five-pose pilot](../../devguide/validation/data/openplbind_7u2z_2026-12-26/README.md)
outside those counts. Inspect the [pair distances](../../devguide/validation/data/openplbind_7u2z_contacts_2026-12-27/README.md)
before interpreting a change close to the cutoff.

## 7QC5

**Which placements belong to the same site?** Use the original
[7QC5 mmCIF](https://www.rcsb.org/structure/7QC5) in the working
directory or change the first argument of `msm.convert` to its path.
On Ixtlilton the pinned copy is
`openplbind-7qc5-20261227/7QC5.cif` under the shared data directory.
Select the highest occupancy positions on the source first. Keep the
mapping from each source chain to its assembly copies.

```python
import bindingmt as bmt
import molsysmt as msm
from bindingmt import pyunitwizard as puw

source = msm.convert("7QC5.cif", to_form="molsysmt.MolSys", get_missing_bonds=False)
msm.build.solve_atoms_with_alternate_location(source, structure_indices=0, location_id="occupancy")
assembly = msm.build.make_bioassembly(source, bioassembly="1", structure_indices=0, return_report=True)
system = assembly["molecular_system"]
protein = msm.select(system, 'group_type=="amino acid"')
for copy in assembly["report"]["chain_copies"]:
    if copy["source_chain_id"] not in ("C", "D"):
        continue
    ligand = [int(j) for _, j in copy["atom_correspondence"]]
    interface = bmt.calculate_interface_contacts(
        system, participants={"protein": protein, "ligand": ligand},
        cutoff=puw.quantity(4, "angstrom"), structure_index=0,
        source_id="RCSB:PDB:7QC5:assembly-1:model-1:primary",
        max_dense_pairs=len(protein) * len(ligand),
    )
    print(copy["source_chain_id"], copy["output_chain_id"],
          len(interface.contact_calculation["local_pairs"]))
```

Expect **C → C and I** with 59 pairs each and **D → D and J** with
55 each. Within each pair of orientations, the closest ligand atoms
are less than 0.30 Å apart. Treat the orientations as alternatives.
For the indexed site compare a pose separately with C and I. Use D
and J as a second-site control. Equal counts alone cannot identify a
site or prove that its contacts are unchanged.

[Check the overlaps, operators and Ser117 control](../../devguide/validation/data/openplbind_7qc5_2026-12-27/README.md)
· [When the order of operations matters](../../devguide/validation/data/openplbind_7qc5_2026-12-27/README.md#order-of-operations)

## 7LA9

**Can one protein chain describe this ligand?** Run the [standalone
example](7la9.py) from the repository root with the original
[7LA9 mmCIF](https://www.rcsb.org/structure/7LA9). Substitute the
path to your copy if needed. The script checks the exact input
[revision](../../devguide/validation/data/openplbind_7la9_2026-12-27/README.md#replay-offline)
before reading it.

For either assembly recipe, use the original PDB entry. If you need a
fresh copy, MolSysMT provides
`msm.form.file_cif.download(pdb_id="7LA9", output_filename="7LA9.cif")`.
Use an empty working directory and the corresponding ID and name for
7QC5. A later PDB revision can differ from the pinned file.

```bash
python -I -B examples/binding_cases/7la9.py /fast_data_2/MolI/bindingmt/local_data/openplbind-7la9-20261227/7LA9.cif
```

The source contains three XR7 molecules. `read_assembly` builds
assembly 3. `observe` uses XR7 on label chain R (author C, residue
201) for every comparison. The last column counts distinct ligand
atoms within 4 Å of each partner.

```text
Partner  Pairs  Groups  XR7 atoms
C           62      14         29
E           53      12         25
dimer      115      26         48
waters      14       9          9
EDO          8       1          6
ions         0       0          0
Protein atoms in the site: 60
```

Keeping C alone loses 53 pairs on E. The two chains share six
contacting XR7 atoms, so the ligand count is 29 + 25 − 6 = **48**.
`receptor_site` projects the dimer interface onto the 60 protein atoms
that contact XR7. It turns that footprint into a `BindingSite` with
an explicit claim and reason. Waters and ethylene glycol (EDO) stay in
separate interfaces. Their proximity alone cannot decide which to retain
during receptor preparation.

[Check the XR7 aromaticity flags](chemical_state.md#inspect-rejected-xr7-matches)
· [Test a separate neutral model and inspect six receptor variants](xr7_model.md)
· [Trace which Leu164 positions moved and check two overlap thresholds](leu164.md)
· [Locate the waters near both Tyr97 and XR7](solvent.md)
· [Review the missing protein atoms](../../devguide/validation/data/openplbind_chemical_references_2026-12-27/README.md#protein-completeness)
· [Inspect the original atom map and solvent distances](../../devguide/validation/data/openplbind_7la9_2026-12-27/README.md)
· [Build a site from a footprint](../footprint_site/README.md)
· [All worked cases](../README.md)
