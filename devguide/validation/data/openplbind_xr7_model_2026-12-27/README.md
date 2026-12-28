# 7LA9 · testing a neutral XR7 model and six receptor geometries

27 December 2026 · [BindingMT #100](https://git.uibcdf.org/MolI/bindingmt/issues/100)
· [Cookbook](../../../../examples/binding_cases/xr7_model.md)
· [Original protein site](../openplbind_7la9_2026-12-27/README.md)
· [Chemical reference checks](../openplbind_chemical_references_2026-12-27/README.md)

**Keep the experimental site and the separate neutral ligand model.
Defer docking.** All six receptor variants retain the same 115 heavy
atom pairs at 4 Å. Every variant has at least two local overlaps
involving generated atoms. None has a complete assigned protein
chemical state. No search, affinity calculation or optimization ran.

## Which ligand did we model?

[Guan et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC11727429/) associate
NC-III-49-1 with [7LA9](https://www.rcsb.org/structure/7LA9).
[Activity 24769776](https://www.ebi.ac.uk/chembl/api/data/activity/24769776.json)
identifies the BRD4-1 44–168 construct and
[CHEMBL5170488](https://www.ebi.ac.uk/chembl/api/data/molecule/CHEMBL5170488.json).
The two ChEMBL records share the exact same canonical SMILES.
[PubChem CID 162394475](https://pubchem.ncbi.nlm.nih.gov/compound/162394475)
and the [XR7 definition](https://www.rcsb.org/ligand/XR7) agree on
`VGOFJMULWAVDMV-UHFFFAOYSA-N`. These records describe the compound.
The [original measurement](../../../pending_proposals/qualify_openplbind_references.md#assay-provenance-receipt)
does not establish protonation, receptor geometry or a docking score.
The 7LA9 mmCIF leaves crystal growth pH unspecified.

[model.py](model.py) uses the ChEMBL representation as a **neutral
hypothesis**. On the MolSysMT SMILES route with RDKit 2026.09.2, its
formula is C44H50N4O11S2. All 61 heavy atoms have formal charge zero
and zero unpaired electrons. The 50 H include one on N01 and one on
N04, none on N02 or N03. No pH or solution population is inferred.
The second encoding from [PubChem](https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/162394475/property/IsomericSMILES,InChIKey,MolecularFormula,Charge/JSON)
gave eight strict correspondences in a complete search with a limit
of 128. The records can share underlying data. Agreement is a
representation check.

### How the 61 names were assigned

1. Rebuild assembly 3 and verify all 1,920 original atoms. Extract
   label R, XR7 201, on the saved interface axis. Keep the original
   CCD and its refusal. The [diagnostic](https://git.uibcdf.org/MolI/molsysmt/issues/802)
   identifies eight different atom aromaticity flags.
2. On a detached CCD table copy, use MolSysMT conversion through
   `rdkit.Mol` for the perceived graph. The specific ChEMBL string
   also works as a full SMARTS query on this copy. Its unique atom
   set gives one starting order. Check the names and elements against
   the original table and observation. This step supplies indices
   only. Stored explicit and implicit H policies remain distinct.
3. Permute a labelled copy of the ChEMBL graph through MolSysMT.
   Transfer the isolated `molsysmt.Structures` frame, retaining the
   experimental positions, occupancies and B factors. No observed
   chemical field is replaced. All eight strict maps to this new
   model preserve per-parent H counts and agree with the original
   66 heavy-atom relationships. The initial order is one of them.
   All maps, the selected one and the assembly indices are in
   `ligand.json`. Array positions and source indices start at zero.
4. Direct template assessment remains `unassessed` on every map.
   Normalizing declared aromatic bonds changes 24 orders in the
   observation. The proposed state has 32 aromatic atoms and 34
   aromatic bonds. Ten order discrepancies remain. The independent
   model leaves the direct template and CCD descriptor gates intact.
5. Reopen `neutral.h5msm`, then use MolSysMT fixed-state H addition
   with RDKit, `pH=None` and no optimization. Compose the permutation
   and H-addition reports. Reopen `explicit.h5msm` and check all 111
   atoms, the 50 parent assignments and the neutral charge. Generated
   positions are model coordinates. Their occupancies and B factors
   are missing. Both ligand carriers are separate from the six
   assembly copies, which retain the original XR7 observation.

## What did the two boundaries change?

[boundaries.py](boundaries.py) starts from the same assembly, frame
zero, two protein chains C and E, waters, EDO and ions. The observed
range is Thr60–Leu164 in both chains. Residues 44–59 and 165–168 remain
absent. The [sequence check](../openplbind_chemical_references_2026-12-27/README.md#protein-completeness)
shows the sequence continues to Pro165. Treating Leu164 as a free
terminus is a sensitivity control. ACE and NME are explicit proposed
surrogates for continuing peptide bonds, without a claim that the
experimental protein was capped.

MolSysMT inferred 208 peptide bonds on a copy. Its native rotamer
repair added 11 side-chain atoms on C at Lys102, Lys112 and Leu164.
We then compared OXT at both C ends against ACE and NME on both
chains. The uncapped run used the tool's pH 7.4 input for terminal
completion only. It added two OXT and reported two unassessed
N-terminal H placements because the original Thr60 backbone H is
absent on each chain. The capped run added 10 heavy atoms and 14 H.

For each saved and reopened H5MSM, use the original-to-derived map
to check the 1,920 measured positions, occupancies, B factors and
labels. Check generated positions for finite values and missing
experimental annotations. Compare all protein heavy atoms, including
the added heavy atoms, to the same 61 observed XR7 atoms. Both the
identities and multiplicities of the original 115 pairs are required.
The nearest new heavy atom to XR7 was Lys112 NZ on C, 12.168259 Å
from O01. Its distance to the saved 60-atom footprint was 9.832906 Å.
The added OXT atoms were at least 25.176739 Å from XR7. Added cap
heavy atoms were at least 24.551195 Å away.

### Local geometry

Use MolSysMT elemental van der Waals radii. Screen each generated heavy
atom against all heavy atoms of the same copy, including other generated
atoms. Count an unordered pair once if the radius sum exceeds distance
by at least 0.4 Å. Exclude paths of up to three stored bonds. Use no
periodic imaging. Every OXT model evaluated 24,991 pairs after 47
exclusions. Every capped model evaluated 40,453 after 77 exclusions.
There were no unassessed pairs or truncated witnesses in this screen.
The threshold is a diagnostic choice. Partial connectivity limits
exclusions to the stored graph.

| Variant | New heavy atoms | XR7 pairs | Overlaps | Largest overlap (Å) |
| --- | ---: | ---: | ---: | ---: |
| `initial-oxt` | 13 | 115 | 3 | 1.15291 |
| `initial-caps` | 21 | 115 | 6 | 1.15291 |
| `tp-oxt` | 13 | 115 | 2 | 0.49455 |
| `tp-caps` | 21 | 115 | 5 | 0.95209 |
| `tp-phi-60` | 21 | 115 | 2 | 0.52574 |
| `tp-phi-120` | 21 | 115 | 2 | 0.52574 |

The initial maximum was between C Leu164 CG and Glu163 O. The
[MolSysMT sampler](https://git.uibcdf.org/MolI/molsysmt/issues/738)
tested all eight library alternatives for that Leu before terminal
completion. Only its three generated atoms could move. The first
ranked proposal, `tp`, left a 0.49455 Å overlap between Leu164 CG
and its own O. The additional joint Lys102/Lys112/Leu164 probe in
`evidence/review.log` tried 32 of 19,880 combinations. It was
incomplete and supplied no extra variant.

With `tp`, the initial ACE placement near ±180° left three overlaps
with Thr60 OG1. Setting the Thr60 φ angle of both chains to either
−60° or −120° removed all three. Exactly the 12 ACE atoms moved.
The other residual overlap in these two variants is E NME N with
Leu164 CD1. In the OXT control the E Leu164 OXT instead overlaps
CD1 by 0.4709 Å. A small count alone cannot justify a free terminus.

## Chemical limits and next step

The [capped template request](https://git.uibcdf.org/MolI/molsysmt/issues/655)
is relevant here. In `tp-phi-60.h5msm`, `get_chemical_readiness`
reports coordinates on all 12 cap atoms per chain, partial
connectivity and missing charge, H-count, aromaticity and bond-order
declarations. The saved `caps.py` probe also confirms that
`get_peptide_chemical_template` accepts the uncapped ammonium and
carboxylate Ala control and rejects ACE or NME terminal state names.
These are the documented limits of that provider revision.

BindingMT retains these models for comparison. Next, review
whether a local treatment of the two Leu164 regions can resolve the
remaining overlaps with the observed site fixed. Require complete
declared receptor chemistry through MolSysMT before considering
docking. Keep solvent selection and any XR7 charge alternatives
separate. The local checks cannot validate the tails or their
possible effects.

## Replay offline

Use [the shared inputs](../../../shared_development_data.md), the
[local limits](../../../local_development_resources.md) and
`MolI_dev@3.14`. Run from BindingMT with `scratch` set to an empty
owned directory. Use the sibling MolSysMT repository with the named
commit and the verified native extension. The replay loads a
temporary package export. It leaves the editable environment intact.
Both producers write new H5MSM files and reopen them before emitting
their JSON results. Compare those results. Binary H5MSM containers
can have different producer identifiers.

```bash
set -euo pipefail
test -d "${scratch:?Set scratch to a new task directory}"
data=/fast_data_2/MolI/bindingmt/local_data
study="$data/openplbind-xr7-model-20261227"
prior="$data/openplbind-chemical-references-20261227"
scripts="$PWD/devguide/validation/data/openplbind_xr7_model_2026-12-27"
verify_files() (
    cd "$1"
    echo "$2  SHA256SUMS" | sha256sum -c -
    sha256sum --quiet -c SHA256SUMS
)
verify_files "$study" d014f98455ae89d5ebda0726fe3305a6ede43bf10a79641ae4a6e6dc954bbd53
verify_files "$prior" a45387ec935b57243ecd92ce8812614abe5666d092e1364dcfe5cf9bfdd0d5d9
verify_files "$data/openplbind-7la9-20261227" 0c2e93994a6ac2a979065d3167b8e29e3385a68ae05736521fb0b45a58e77887
echo "00b50bf79babcb3fd455dcff8c254ac614145fa5dcd4263096fec24b4a766504  $scripts/model.py" | sha256sum -c -
echo "f54611d8ca453b26d1895fa4ee20d7dcda7b4209460ff009665ea0ef5729b29d  $scripts/boundaries.py" | sha256sum -c -
provider="$scratch/provider"
mkdir "$provider"
fix=565e1b08d0770f8f766c68dd5599190052f2c94b
git -C ../molsysmt archive "$fix" molsysmt | tar -xf - -C "$provider"
cp -L ../molsysmt/molsysmt/_rust.abi3.so "$provider/molsysmt/"
run_case() {
    python -I -B "$prior/overlay.py" "$provider" "$@"
}
run_case "$scripts/model.py" "$data" "$study" "$scratch/ligand" > "$scratch/ligand.json"
cmp "$scratch/ligand.json" "$study/ligand.json"
run_case "$scripts/boundaries.py" "$data" "$scratch/protein" > "$scratch/protein.json"
cmp "$scratch/protein.json" "$study/protein.json"
```

## Evidence and limits

The study directory is `openplbind-xr7-model-20261227/`.
Its `manifest.json` records the source URLs, file sizes and hashes.
`run.json` identifies the producers, attempts and resource samples.
Use `protein.json` to look up the six observed-to-output maps,
generated indices and contact witnesses. `protein/` holds the
corresponding assembly copies. Use `ligand.json` with `ligand/` for
the separately mapped ligand. Do not transfer an index between the
two without its map. `evidence/` retains the diagnostics and the
Pytest Receptor record. BindingMT maintains these files through the
next receptor decision.

| Result | SHA-256 |
| --- | --- |
| `ligand.json` | `dc4199a2c90417af6bd93a9690aa89157c8d3244ef98a6da22572763cf5357b0` |
| `protein.json` | `ad4b7c0a2c3d732f65d21235a20d8d406a6542a58d95ec6c2ae1814a27f8a2ea` |

BindingMT `959fa26c8e433126924f642fb43771bf84349d95` plus these
producers, Python 3.14.10, PyUnitWizard `e26492d6`, Pint 0.25.3,
NumPy 2.5.5, mmCIF 1.1.1 and h5py 3.16.0. Both MolSysMT
[565e1b08](https://git.uibcdf.org/MolI/molsysmt/commit/565e1b08d0770f8f766c68dd5599190052f2c94b)
and [560fdfd9](https://git.uibcdf.org/MolI/molsysmt/commit/560fdfd94ab4ef46edf6097b9054fc0ade60c028)
produced both JSON files byte for byte with the baseline nm, ps and
radians. The package exports have no build stamp. Both used the
unchanged native extension checked by the previous study's
`overlay.py`. The pm and degree run reproduced each count and map.
Its ligand report was identical. The receptor report differed only
in floating-point values by less than 1e−10 in their reported units.

The inputs were checked before transfer. An early probe tried to
append the whole chemically different ligand and was refused.
A separate probe tried to display an absent synthetic group label.
Use the recorded atom names and maps for identity. The exploratory
ideal SDF explicit-H search exceeded its 128-candidate limit. It
supplied no mapping. The first receptor run stopped when the two
unassessed N-terminal H placements were detected. The producer now
requires those exact omissions for the OXT controls. A pm/ps-only
unit policy omitted the angular standard needed for torsions.
`compare_units.py` retains the complete alternate policy.

Serial runs on Ixtlilton used CPU 13 at nice 10, 12 GiB maximum, 16 GiB
reserve and no GPU. The paired producers took 29.06 s on the baseline.
No resource interruption occurred. The [new controls](../../../../devtools/tests/test_7la9_model.py)
cover wrong input, incomplete and duplicate maps, substituted pairs,
missing fields and unassessed steric checks. All 480 focused tests
passed locally. No installation change, full suite or hosted CI ran.

## Follow-up on 27 December

The [Leu164 study](../openplbind_7la9_leu164_2026-12-27/README.md)
tests local changes on separate copies. For the resource readings
of these 17 earlier jobs, use the [corrected table](../openplbind_7la9_leu164_2026-12-27/README.md#resource-correction-on-27-december).
The original logs and all six receptor geometries remain unchanged.
