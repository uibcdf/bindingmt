---
summary: Qualify a bounded OpenPLBind v2 reference intake and decide whether to expose selective access.
issue: https://git.uibcdf.org/MolI/bindingmt/issues/100
status: partial
opened: 2026-11-26
closed:
verification: measured
area: [scientific-validation, public-api, interoperability]
guard:
normative:
blocked_by: []
supersedes: []
---

# OpenPLBind v2 reference intake

## What

OpenPLBind pairs observed PDB complexes with selected `Kd`, `Ki` or `IC50`
measurements. Qualify a small molecule reference cohort for pose recovery and
ranking, and for BindingSite/BindingInterface comparisons against observations
computed by MolSysMT. Keep the observed ligand and its derived pocket outside
the inputs of any blind-search comparison. Future affinity comparisons need
verified assay conditions and quantity semantics. Free-energy comparisons
also need a justified relation to the experimental endpoint. Related entries
and target/ligand similarity matter when assessing training overlap.
[OpenPLBind v2](https://scinetics.ai/OpenPLBind/) · [Release article](https://scinetics.ai/blog/openplbind/)

## How

Four public artifacts were retrieved on 2026-11-26. The [publisher's download
page](https://scinetics.ai/OpenPLBind/) identifies the v2 paths. Original bytes
are in the ignored `.molsyssuite/openplbind-v2-20261126/` directory.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `refined-set.tsv` | 88,293 | `159a185919f329e68798212a625cb064ea13329050f9f1e0a5ccfabbe182eb98` |
| `structure-index.tsv` | 579,346 | `8997c8d119b6e4389ab2bda208ad1a716429439ef0960213f2cfccc72b98b274` |
| `training-manifest.tsv` | 3,010,513 | `3e6554dbb4bb3cd7404815e514d06441ee4d8e6bfb37d5bdd179fa8808006af4` |
| `release-notes.zip` | 3,820 | `0d4e80f815c244f336ebf853ceab3f55893ee5830e3f3266ff529f3646e0ea63` |

An offline `csv.DictReader` pass checked the tab-separated row widths,
unique PDB IDs, equal manifest and structure-index ID sets (4,039), matching
release classes and inclusion of all 727 Refined Set IDs. The Refined Set
contains 513 classic `Kd`, 206 classic `Ki`, 5 extended `Kd` and 3 extended
`Ki` records. All 727 indexed focal components are `nonpolymer`. The full
index has 689 extended polymer records. Within those, 153 rows have a `Kd`
label, `selected_single_instance` and the word `peptide` in the ligand label.
That count is a metadata screen for PeptideMT.

The preliminary small-molecule shortlist is 7U2Z, 7QC5 and 7LA9. These
are classic, nonpolymer Refined Set entries with point `Kd` values, `direct_binding`
and distinct named human receptors. They were chosen before any calculations.
The RCSB deposition records agree on the named complexes. The subsequent
[three-case audit](#three-case-environment-and-contact-receiving) checks the
original structures and literature context.
[7U2Z](https://www.rcsb.org/structure/7U2Z) · [7QC5](https://www.rcsb.org/structure/7QC5) · [7LA9](https://www.rcsb.org/structure/7LA9)

### First candidate

BindingMT `a85820a` and MolSysMT `be9aadc06` used the public
`msm.form.file_cif.download(pdb_id='7U2Z', output_filename=..., retries=1, timeout=12)`
and `msm.convert(..., to_form='molsysmt.MolSys')` in `MolI_dev@3.14` to acquire
and read the original RCSB mmCIF. The 637,349-byte file has SHA-256
`aaace5e6fc4548ec57c425d084712d14bfa4160651df9af84cb690367c8d2b61`.
The reader found two `L7C` groups with author residue ID `401`; their native
chain IDs are `C` and `E`. The mmCIF author/label pairs are `A/C` and `B/E`.
The OpenPLBind structure index declares `B/E`, uniquely identifying the
second group. The file hash was unchanged after reading. The single worker
used one logical CPU at low priority. Sampled family RSS peaked at 186 MiB
rounded up with a monitored 13 GiB available-memory reserve. Full programs
and receipts are under `.molsyssuite/t1-installed-20261125/openplbind-7u2z-original-01/`.

The article confirms the manifest's `Kd` of `66.5 ± 31.8 µM` for G12 by
microscale thermophoresis. It also reports a distinct `IC50` endpoint for
the same ligand and describes a water-mediated contact in the observed
complex. Preserve both the measurement context and the structural environment
question for admission. [Original study](https://doi.org/10.3390/ijms23073856)

## Three-case environment and contact receiving

The [detached receipt](../validation/data/openplbind_case_receiving_2026-11-26.json)
records the exact original RCSB files, source and native producer identities,
and the joined instance and contact results. The 7QC5 and 7LA9 mmCIF files
were received individually through `msm.form.file_cif.download`, using the
same single-attempt and 12-second timeout as for 7U2Z. The audit matched the
component code, author and label chain IDs, and author residue number from
the index against both the mmCIF rows and the resident MolSys. It checked
the selected atom names, original-file hashes and recorded assembly rows.
With the first deposited model, MolSysMT computed Cartesian intergroup
heavy-atom contacts at 4 Å without periodic boundary conditions. These
observations describe the deposited frame. The chemistry and assembly
dispositions below govern later preparation.

| Entry | Selected instance, author/label chain | Source assembly for that instance | Contacting groups in deposited frame | Disposition |
| --- | --- | --- | --- | --- |
| 7U2Z | `L7C 401`, `B/E`, 25 heavy atoms, occupancy 1.00 | 2, monomer, identity operation | 11 amino acid groups on `B` and three waters on `H` | First interface reference. The [environment disposition](#7u2z-assembly-and-water-disposition) freezes the complete observation and two mapped receptor views. |
| 7QC5 | `AQI 201`, `A/C`, 21 heavy atoms, altloc `A`, occupancy 0.50 | 1, tetramer, operations `1` and `2` | Nine amino acid groups on `A` and two waters on `E` | The [assembly review](../validation/data/openplbind_7qc5_2026-12-27/README.md) retains C/I as separate orientations and D/J as the second site. |
| 7LA9 | `XR7 201`, `C/R`, 61 heavy atoms, occupancy 1.00 | 3, dimer, identity operation | 14 amino acid groups on `C`, 12 on `E`, nine waters and one `EDO` | The [dimer review](../validation/data/openplbind_7la9_2026-12-27/README.md) retains both chains and separates water and EDO observations from the protein site. |

The catalog records `selected_maximum_protein_burial` for 7U2Z and
`selected_burial_tie` for the other two entries. The explicit instance keys
identify which copies the publisher chose. A tie alone does not establish
equivalence of two receptor environments. The initial audit harness expected
`selected_single_instance` and stopped before calculating. The corrected run
records the actual status and requires a unique exact address match.

The three `Kd` values agree with the original articles. They come from
different assays and structural contexts. For 7U2Z, the MST value is
`66.5 ± 31.8 µM` and the structure article identifies a water-mediated
ligand contact. For 7QC5, Table 4 reports `6.2 nM` by ITC and Figure 5A
describes the noncooperative two-site fit in wild-type transthyretin.
For 7LA9, Table 1 reports `0.095 ± 0.036 nM` for BRD4–1 using a qPCR
assay run in duplicate, and Figure 4 shows the ligand bound across the
dimer. Preserve these contexts with their values when designing an affinity
comparison. [7U2Z study](https://doi.org/10.3390/ijms23073856) · [7QC5 study](https://zaguan.unizar.es/record/120214/files/texto_completo.pdf?version=1) · [7LA9 study](https://pmc.ncbi.nlm.nih.gov/articles/PMC11727429/)

### Received BindingSite and BindingInterface reference

The 7U2Z public BindingMT contact call used the 2,785 heavy atoms of the
selected receptor chain and 25 of the indexed ligand. The explicit limit
covered 69,625 candidate pairs. The 45 observed atom pairs across 11
receptor groups matched the independent direct MolSysMT inventory by group
and number of contributing pairs. `project_footprint(participant='receptor')`
retained 23 receptor atoms. `ContactFootprint.to_binding_site` preserved the
original footprint as evidence for an observed-frame candidate Site. The
three experimental saved records reread exactly, with original provenance
and atom indices. This Site can be kept as an evaluation reference when the
search or site finding is independent of the observed ligand.

All calculations ran at low priority on one logical CPU with one numerical
worker and a monitored 13 GiB memory reserve. The environment audit peaked
at 213 MiB sampled family RSS, rounded up. The public BindingMT check peaked
at 191 MiB. Original inputs and complete records remain in
`.molsyssuite/t1-installed-20261125/` under `openplbind-next-originals-01/`,
`openplbind-environments-02/` and `openplbind-site-interface-01/`. The receipt
records the harness and artifact hashes. This is reference intake with no
chemical preparation, docking or independent affinity-prediction evidence.

### 7U2Z assembly and water disposition

Assembly 2 uses identity operation 1 on the deposited label chains `B/E/F/H`.
MolSysMT extracted these source axes directly after checking the rotation and
translation in the mmCIF. The observed selection contains 2,785 protein atoms,
25 ligand atoms, one chloride and 67 water oxygens. The deposited
unobserved-residue table lists no rows for chain B. This observation leaves
heavy-atom completeness and chemical compatibility to later checks.

The deposited component bonds identify `L7C O` as the carboxamide oxygen
and `O1` as the other carbonyl oxygen. Figure 8c identifies the role of the
carboxamide and Gln185 backbone oxygens. For every assembly 2 water, MolSysMT
measured each oxygen distance and the minimum distance to any ligand atom.
The table lists the three waters whose ligand minimum was at most 4 Å.
[Original article](https://www.mdpi.com/1422-0067/23/7/3856) · [Detached receipt](../validation/data/openplbind_7u2z_water_context_2026-11-26.json)

| Water, label chain `H` | Closest ligand atom | Ligand minimum (Å) | Carboxamide O (Å) | Gln185 O (Å) |
| --- | --- | ---: | ---: | ---: |
| HOH 501 | O1 | 3.626 | 6.453 | 4.720 |
| HOH 556 | F | 2.767 | 3.438 | 3.675 |
| HOH 565 | F | 2.992 | 5.032 | 4.943 |

The initial check required one water within 3.5 Å of both oxygens and stopped
before writing when the result was empty. HOH 556 minimizes the longer of
the two distances and remains a candidate. The other deposited ligand copy
also fails the same joint cutoff. Its closest candidate on that definition,
`G/566`, measures 3.631 and 3.749 Å. The article's assignment and our
cutoff-based observation retain their own provenance. Hydrogen positions and
assignment of a particular water remain unassessed.

The complete H5MSM 1.0 reference preserves every selected atom, including
all 67 waters and the chloride. The chloride lies 14.387 Å from the closest
ligand atom and stays outside both receptor views. The geometric water-shell
view adds `H/501`, `H/556` and `H/565` to the protein. The protein-only
view is the starting point for the first dry preparation baseline. The
water-shell view is retained for later assessment of a water-containing
preparation profile, with explicit water chemistry, typing and observation
coverage. The dry baseline will evaluate direct protein contacts and pose
recovery under its declared preparation assumptions.

MolSysMT `extract` and H5MSM 1.0 write/read preserved exact coordinates,
occupancies and selected author/label identifiers in all three views. Each
view has an ordered map to the original deposited atom axis. Full files,
maps, harnesses and raw evidence live under
`.molsyssuite/t1-installed-20261125/openplbind-7u2z-water-02/` and
`openplbind-7u2z-water-diagnostic-01/` in the same parent. The final bounded
run peaked at 295 MiB sampled
family RSS and retained the 13 GiB reserve. An independent byte check verified
the file and map hashes and the exact three-atom difference between receptor
views. The outputs are observed extracts. Preparation and docking remain pending.

### 7U2Z chemical preflight and terminal completion

The [detached chemistry receipt](../validation/data/openplbind_7u2z_chemical_preflight_2026-11-26.json)
links the frozen input views, provider versions and operation records. The
downloaded RCSB L7C CCD definition was received as exact local bytes.
MolSysMT used its canonical CACTVS descriptor with stored H counts. Its
25-heavy-atom map covers the indexed `L7C 401` instance in assembly 2.
`require_same_graph` returns `compatible` with no issues for this neutral
CCD reference, with chemical applicability and H geometry still unassessed.
[L7C CCD entry](https://www.rcsb.org/ligand/L7C)

The dry protein contains 348 residues from Ser35 to Ala382. All 2,785
observed atoms match the heavy-atom reference by residue, atom name and
element. The only inventory gap was `OXT` at Ala382. On a detached copy,
MolSysMT placed it and introduced one bond to the original terminal carbon.
The strict attribute policy refused expansion and the recorded intersection
policy dropped occupancy and B factors on this working copy. The original
observed copy still carries them. H5MSM 1.0 retained the original coordinates,
labels, completion history and the derived atom map. `OXT` has no original
atom index. The first harness assumed a single new history record. The
corrected check verifies both the owner's heavy-atom and terminal records
and the intact historical prefix.

The completed receptor has a full 2,786-atom name-based map to the
comparison template. `require_same_graph` confirms equal stored atom-pair
relationships. Its bond-order evaluation still reports 259 aromatic
representation items and 44 explicit order conflicts, all at `CZ–NH1` or
`CZ–NH2` in 22 arginines. No stored disulfide or distance candidate was found.
The comparison uses ammonium/carboxylate termini and HIE for seven histidines
as a declared test hypothesis. The later [dry preparation](#7u2z-dry-preparation-and-interrupted-redocking)
retains this name-based conflict and tests equivalent correspondence on a
fresh copy. Source labels and recorded orders remain authority for the
original input. [MolSysMT preparation cookbook](https://git.uibcdf.org/MolI/molsysmt/src/commit/be9aadc06bdb6e5ad2da3dcf35736a24d6ac0b44/docs/content/user/cookbook/applying_chemical_templates.md)

The successful cells ran serially on one logical CPU with a 13 GiB reserve
and sampled family RSS below 299 MiB. Full file and report bytes are under
`.molsyssuite/t1-installed-20261125/` in `openplbind-7u2z-chemistry-01/`,
`openplbind-7u2z-terminal-02/`, `openplbind-7u2z-graph-01/` and
`openplbind-7u2z-graph-conflicts/`.

### 7U2Z dry preparation and interrupted redocking

The [preparation and execution receipt](../validation/data/openplbind_7u2z_preparation_2026-11-26.json)
binds these measurements to the exact observed inputs, prepared PDBQT files,
software binaries, declared search and monitoring outcome. MolSysMT
normalized 259 explicitly aromatic bonds on the receptor copy. The
comparison template already uses the normalized representation. Repeating
the assessment with the name-based map retained the 44 arginine conflicts.
Exchanging just the `NH1`/`NH2` correspondence in the 22 affected template
groups produced `compatible` with zero issues. Each mapped nitrogen has
the same sole heavy neighbor `CZ` within its observed group. The map keeps
a bijection over all 2,786 atoms, and the source names, bonds and coordinates
survive. The initial detached JSON harness encountered the owner's NaN
sentinel for missing original bond orders. The revised receipt projects
those unavailable orders as JSON null and the H5MSM retains native history.

MolSysMT applied both templates on copies, preserving heavy coordinates,
source labels and preparation histories through H5MSM 1.0 roundtrips.
The receptor hypothesis is the dry deposited chain B with seven neutral
HIE histidines, an ammonium N-terminus and a carboxylate C-terminus. The
closest histidine heavy atom is 8.646 Å from the ligand. It is a declared
model choice and the distances give proximity information only. The
receptor keeps the deposited Tyr216 atoms. The original article describes
an experimentally selected phosphorylated Tyr216 sample, so the simulation
proxy and the experimental sample have distinct chemical provenance.
The ligand hypothesis is the neutral CCD reference. [Original study, sections 4.1 and 4.6](https://www.mdpi.com/1422-0067/23/7/3856)

Fixed-state MolSysMT/RDKit local placement added hydrogens before explicit
Gasteiger–Marsili charge assignment and AutoDock4 `chemical_environment`
typing. BindingMT projected the nonpolar H and rendered PDBQT through
MolSysMT. Retained maps cover all heavy atoms and serialized coordinates
agree within 0.0005 Å plus rounding tolerance. The generated receptor H
names were assigned short, residue-local labels for the PDBQT boundary,
with exact relabel evidence. The ligand's H-placement working copy records
occupancy and B-factor loss. Both prepared charge audits were consistent.

| Role | Heavy atoms | Generated H | Exported PDBQT atoms | Total charge (e), rounded |
| --- | ---: | ---: | ---: | ---: |
| Receptor | 2,786 | 2,812 | 3,408 | +6 |
| L7C, rigid | 25 | 20 | 26 | 0 |

The registered test is a **single local rigid-ligand redocking control**. The
bounding box uses the observed ligand plus 8 Å per side and measures
20.356 × 24.993 × 26.144 Å. The Vina protocol fixes CPU 1, seed 7126,
exhaustiveness 2, up to five poses and a 3 kcal/mol output window. The
evaluation uses 25 heavy atoms in the original receptor frame, a 2 Å
symmetry-corrected RMSD cutoff and 4 Å direct contacts against the saved
observed Interface. This is a known-site control with bound ligand geometry.

The first preflight caught the harness's numeric energy-window declaration
before calling `dock`. The next request stopped at dependency admission
because the Conda environment lacked Vina. The pinned `conda-forge` 1.2.7
CPython 3.14 build and its required Boost 1.86 libraries were received in a
process-local overlay using the provider's hashes. The default Conda prefix
was kept intact. After loading the verified extension, the bounded run
reached the docking request and staged both PDBQT inputs. The supervisor
terminated the owned process at a sampled 537,210,880 bytes family RSS
against its 512 MiB cap. Available host memory remained above 38 GiB, and
the process group exited. Zero completed searches and zero saved poses
were observed. The two exact staged temporary copies were retired. No
repeat was launched after the resource stop. [Conda-forge Vina build](https://anaconda.org/conda-forge/vina/files)

Keep the full artifacts under `.molsyssuite/t1-installed-20261125/` in
`openplbind-7u2z-normalization-02/`, `openplbind-7u2z-fixed-state-01/`,
`openplbind-7u2z-prepared-*-01/` and `openplbind-7u2z-local-redocking-03/`.
The overlay lives in `.molsyssuite/openplbind-v2-20261126/vina-1.2.7/`.
The [December search](../validation/data/openplbind_7u2z_2026-12-26/README.md#one-admitted-search)
used a separate monitored session and saved the result. Chemical-state sensitivity,
hydrated preparation and any affinity claim retain independent evidence.

### 7U2Z reference replay on 26 December

The [independent reference check](../validation/data/openplbind_7u2z_2026-12-26/README.md)
verified 30 inputs and reproduced the 45 direct atom pairs and 11 group
pairs. Strict correspondence on the original applied template lacks
explicit stereo metadata at 24 sites. [MolSysMT #777](https://git.uibcdf.org/MolI/molsysmt/issues/777)
tracks that boundary. A checked, detached MolSysMT conversion admits
only the identity and preserves C6 R. A 3 Å translation remains 3 Å.
The one admitted December search returned five poses. An equality
assertion after writing the result left the producer without a receipt.
The [independent readback](../validation/data/openplbind_7u2z_2026-12-26/README.md#saved-result-replay)
reproduced the saved bytes and the full evaluation without another
search. No pose passed at 2 Å. The first was closest at 2.220 Å and
retained 20 of 45 direct atom pairs and 9 of 11 group pairs. Preserve
the original failed attempt and the distinct experimental chemistry.

## Access options and limits

The three small TSVs were independently downloadable. Assay fields and
evidence locators are present in the manifest. The
[assay provenance receipt](#assay-provenance-receipt) adds the versioned
catalogue and verifies the publication DOI for the three selected rows.
Coordinate fields are paths within the published ZIP. A one-byte range
request on 2026-11-26 returned HTTP 200 and `Content-Length: 2040543514`.
The 1 KiB client limit stopped the transfer. This observation establishes
no selective acquisition route for publisher-derived files. The MolSysMT
RCSB route independently returned each of the three original mmCIF files.
The two coordinate producers retain separate identities.

The v2 notes say that the derived receptor keeps non-focal polypeptide
chains from the first deposited model and excludes water and other
nonpolymers. They describe neither assembly expansion nor structure repair
or protonation. The supplied pocket uses residues with a heavy atom within
10 Å of the focal ligand. Coordinate admission remains case-specific.

[Sabueso #151](https://git.uibcdf.org/MolI/sabueso/issues/151) assesses
general source intake and attribution. [PeptideMT #19](https://git.uibcdf.org/MolI/peptidemt/issues/19)
assesses the Extended peptide candidates. BindingMT owns reference selection,
pose and interface validation, and any workflow entry point built on those
provider operations.

## Assay provenance receipt

On 2026-12-05, Sabueso joined all 4,039 PDB IDs across the `2021+ v2`
training manifest, structure index and `catalog.json`. The captured
catalogue was 1,524,399 bytes with SHA-256
`0d7c13535cb4eed049c3f7a49c70755f772b74476a3c0b7afbbff4bf8292e11c`.
All three selected DOIs agree with the RCSB primary citations. BindingMT
compared the four-field instance keys and the structure-index digest in
the Sabueso and BindingMT receipts and confirmed exact agreement.
[Sabueso source assessment](https://git.uibcdf.org/MolI/sabueso/src/commit/d7fde6c9e30e53a5d0f7372b7e66cf5fb60eb68a/devguide/pending_proposals/openplbind_source_assessment.md) ·
[BindingMT structural receipt](../validation/data/openplbind_case_receiving_2026-11-26.json).

| PDB | Component / author chain / label asym ID / author residue | Evidence for the selected measurement |
| --- | --- | --- |
| 7U2Z | `L7C / B / E / 401` | G12 MST `Kd` in Figure 4. Exact ChEMBL queries returned no G12 match, and both BindingDB PDB hits concerned `CL`. The article's G12 `IC50` in Figure 5b is a separate endpoint. [Primary paper](https://doi.org/10.3390/ijms23073856) |
| 7QC5 | `AQI / A / C / 201` | M-23 ITC `Kd` for wild-type transthyretin, with the assay model in Figure 5A. OpenPLBind, ChEMBL and the BindingDB derivative point to the same measurement. [Primary paper](https://doi.org/10.1021/acs.jmedchem.2c01195) · [ChEMBL 24670679](https://www.ebi.ac.uk/chembl/api/data/activity/24670679.json) |
| 7LA9 | `XR7 / C / R / 201` | NC-III-49-1 BromoScan `Kd` for the first BRD4 bromodomain. Match this measurement once across sources and keep the other bromodomain constructs attached to their own rows. [Primary paper](https://doi.org/10.1021/acs.jmedchem.2c00453) · [ChEMBL 24769776](https://www.ebi.ac.uk/chembl/api/data/activity/24769776.json) |

The receipt is under Sabueso's shared `local_data/` at
`sources/openplbind-v2-assessment-2026-12-05/`. Run
`sha256sum --check SHA256SUMS` there. BindingMT verified both listed
members. The manifest digest is
`fe81f8d4de1c67e0ef6ae8e56fefdee06134defa425aac5c0f5abc242fff575a`.

### BindingMT offline receiving

The [BindingMT replay](../validation/data/openplbind_offline_2026-12-05/replay.py)
uses Sabueso's public snapshot reader and mapper from an isolated wheel
built at `a6b7b626904de56aba257af24b29414d2b259d16`. BindingMT fetched
the three original metadata files from the publisher and verified the
documented SHA-256 before reading. The Python 3.14.10 replay blocked
socket access and observed zero network attempts. All three four-field
addresses and selection statuses matched the original BindingMT structural
receipt. MolSysMT `0853f211` independently found both candidate instances
in the original 7U2Z mmCIF and confirmed `L7C / B / E / 401` at group 695.

OpenPLBind remains the source of the assertion. The assertion IDs and
native-row fingerprints agree with Sabueso's qualification. The metadata
retains the three asset digests, each DOI, evidence locator, selected
annotation, literal value and units, assay context, and both reported
uncertainties. The manifest uses `Na` in the construct field for all three
cases. The mapper retains that field and its literal value. Literature
context for the assay constructs remains in the source assessment.
The four refusal checks covered an absent PDB ID, an unsupported polymer
address, a same-size catalogue alteration and a missing catalogue.
[BindingMT receipt](../validation/data/openplbind_offline_2026-12-05/receipt.json) ·
[Sabueso reader recipe and original SHA-256](https://git.uibcdf.org/MolI/sabueso/src/commit/a6b7b626904de56aba257af24b29414d2b259d16/devguide/pending_proposals/openplbind_source_assessment.md#offline-lookup) ·
[Sabueso qualification receipt](https://git.uibcdf.org/MolI/sabueso/src/commit/a6b7b626904de56aba257af24b29414d2b259d16/devguide/evidence/openplbind_v2_snapshot_20261205.json).

From the BindingMT checkout in the qualified environment, pass the
directory holding the three original metadata files, the pinned Sabueso
qualification JSON and the retained original 7U2Z mmCIF. The replay prints
the receipt on standard output.

```bash
python -B devguide/validation/data/openplbind_offline_2026-12-05/replay.py \
  "$snapshot_dir" "$sabueso_receipt" "$original_7u2z_mmcif"
```

## 7U2Z saved geometry on 27 December

The [retrospective review](../validation/data/openplbind_7u2z_review_2026-12-27/README.md)
reproduces the five original RMSDs and all direct contact pairs without
searching. At rank 1, the seven fluorophenyl atoms account for 78.1% of
squared displacement. The other 18 atoms have a positional RMSD of
1.225 Å. Keep the full 25-atom miss at 2.220 Å.

Overlaying all 67 deposited water oxygens flags seven pairs at rank 1
and none in the reference at 0.04 nm. Every pose overlaps H/556 and
H/565. No single oxygen meets the two 3.5 Å limits. The deposited
Tyr216 has no direct 4 Å contact in any geometry. These observations
leave water exchange and indirect phosphorylation effects unresolved.

## 7U2Z three-water receptor on 27 December

The [preparation check](../validation/data/openplbind_7u2z_shell_2026-12-27/README.md)
preserved all 3,408 original protein records and added three neutral
OA/HD/HD waters with a checked map from observed oxygens to written
serials. The default selection reproduced the complete dry file.
The explicit receptor passed both charge and Vina reader checks.
General preparation quality remains unassessed.

The [orientation control](../validation/data/openplbind_7u2z_shell_2026-12-27/README.md#orientation-and-contacts)
found identical exported Vina maps after rotating the six water H.
Removing the waters changed 428,764 of 1,954,701 written values.
These observations justify a fixed-water sensitivity test in this
one reference-derived box.

## 7U2Z paired sensitivity on 27 December

After eight echo and readback controls, the [registered comparison](../validation/data/openplbind_7u2z_pairs_2026-12-27/README.md)
found recovery only with the three fixed waters for all four seeds.
The closest pose always ranked first. The RMSD ranges were 0.406–0.413 Å
with waters and 2.200–2.222 Å dry. The first poses retained 36 and
20–21 of 45 original protein contacts respectively. The 34 poses
replayed without another engine call. These technical repeats leave
transferability, the role of individual waters and affinity open.

## 7U2Z individual contacts on 27 December

The [eight rank-one poses](../validation/data/openplbind_7u2z_contacts_2026-12-27/README.md)
show smaller displacements for all 25 ligand atoms with three waters
in every block. The seven fluorophenyl atoms go from 3.671–3.712 Å
RMSD dry to 0.397–0.412 Å with waters. Of 45 reference pairs, 19
consistently return, four consistently disappear, 15 persist in both
conditions, four are missing in both and three depend on the dry seed.
The four losses fall 0.028–0.166 Å outside the cutoff. MolSysMT
reproduced all 405 distance classifications in the reference and
eight poses. The seven flagged water pairs in every dry overlay
disappear with the three waters. This closes the requested comparison
on the saved poses with no change to the search or preparation defaults.

## 7QC5 assembly and reference choices on 27 December

The [tetramer review](../validation/data/openplbind_7qc5_2026-12-27/README.md) maps
AQI 201, author A and label C, to C and I in assembly 1. Each has
altloc A and occupancy 0.50. The second site has D and J, from
author B and label D, altloc B and occupancy 0.428. The minimum
distance between orientations is below 0.30 Å at either site.
Preserve both orientations as separate references for each site.
Use C and I for the indexed site and D and J as a distinct control.

MolSysMT verified the transform correspondence and all 4,140 primary
occupancies on `942c8483`, receiving [MolSysMT #667](https://git.uibcdf.org/MolI/molsysmt/issues/667)
for this input. The indexed site has 59 protein atom pairs across
15 residues. Changing Ser117 alone replaces four of those pairs.
Each mate has the same contacts after exchanging the protein and
ligand copies together. The [order check](../validation/data/openplbind_7qc5_2026-12-27/README.md#order-of-operations)
exposed a separate problem with stored alternate coordinates on
transformed chains, tracked in [MolSysMT #800](https://git.uibcdf.org/MolI/molsysmt/issues/800).
The [consumer check](../validation/data/openplbind_7qc5_2026-12-27/README.md#provider-confirmation)
on MolSysMT `b003b8a3` gave identical coordinates on all 4,140 atoms
in both orders for three label policies. The original contact summary
also matched. Resolve labels before assembly on `942c8483`.

## 7LA9 dimer and solvent on 27 December

The [reference measurement](../validation/data/openplbind_7la9_2026-12-27/README.md)
retains the 61 XR7 atoms on label R and all 1,920 atom correspondences
in assembly 3. Its 115 direct protein pairs equal the union of 62 on C
and 53 on E. The 26 residues contribute 60 atoms to the protein site.
Six of the 48 contacting ligand atoms touch both chains.

The 14 water and eight EDO pairs agree with the original group counts.
Five waters contact C. Four waters and EDO CA 201 contact E. None of
the three ions contacts XR7 at 4 Å. Keep both protein chains, record
the solvent separately and leave solvent retention open for preparation.
The [cookbook](../../examples/binding_cases/README.md) links all three
OpenPLBind cases to their inputs, runnable comparisons and limits.
The 447 focused tests passed locally. No new docking, installation
qualification or hosted CI ran.

## Chemical references on 27 December

The [7LA9 preflight](../validation/data/openplbind_chemical_references_2026-12-27/README.md) matches
61 XR7 heavy atoms and 66 bonds by the stored declarations. MolSysMT
`565e1b08` identified the [cause of the rejection](https://git.uibcdf.org/MolI/molsysmt/issues/802).
Both canonical descriptors disagree with the original CCD aromatic
flags at eight atoms under both H policies. Seven of the eight take
part in 18 of the 115 direct protein pairs. Preserve the observed
geometry. The table-only template leaves radical assignments unknown.

The [receptor check](../validation/data/openplbind_chemical_references_2026-12-27/README.md#protein-completeness)
matches all 40 absent terminal residues and the 11 missing side-chain
atoms on C. All 26 contacting groups passed the heavy-atom inventory.
Both observed segments have uninterrupted peptide geometry. The two
OXT suggestions on an inferred copy depend on treating Leu164 as a
terminus. The deposited sequence continues through Glu168.

The [7U2Z replay](../validation/data/openplbind_chemical_references_2026-12-27/README.md#l7c-comparison)
confirmed [MolSysMT #777](https://git.uibcdf.org/MolI/molsysmt/issues/777)
on `95e83a3a`, `5a481668` and `565e1b08`. The assessed and applied
CCD template and explicit aromatic normalization give the original
strict map. All 39 saved RMSDs matched. Use this route on those
revisions for new comparisons. Keep the old conversion only with
its original producer. The [cookbook](../../examples/binding_cases/chemical_state.md)
shows both outcomes. All 461 focused tests passed locally. No search,
full suite or hosted validation ran.

## A fixed XR7 model and receptor ends on 27 December

The [neutral model](../validation/data/openplbind_xr7_model_2026-12-27/README.md) uses
CHEMBL5170488 from the same activity as the original assay. The
PubChem encoding admits eight strict maps. All eight maps into
observation order preserve 61 heavy atoms, 66 relationships and the
same 50 H by parent. A separate model carries the measured positions,
occupancies and B factors through H5MSM. Keep the original CCD and
its rejection. Direct application remains unassessed on ten bonds.
This state tests one hypothesis. No pH preference has been established.

All [six variants](../validation/data/openplbind_xr7_model_2026-12-27/README.md#local-geometry)
preserve all 115 pairs. The 11 reconstructed side-chain atoms, OXT
or ACE/NME geometries stay outside the site. The Leu164 rotamer
on C and two Thr60 angle controls reduced six overlaps to two with
the caps. Both remaining overlaps involve Leu164. The OXT controls
leave terminal H placements unassessed. MolSysMT owns the missing
[capped template](https://git.uibcdf.org/MolI/molsysmt/issues/655)
capability. BindingMT owns end selection and docking admission.
The [cookbook](../../examples/binding_cases/xr7_model.md) reproduces the distinction.
The two MolSysMT source exports produced identical results on the
default unit policy. All 480 focused tests passed. No docking, full
suite or hosted CI ran.

## Two Leu164 regions on 27 December

The [local study](../validation/data/openplbind_7la9_leu164_2026-12-27/README.md)
tested 30 single-axis changes against the expanded 24-atom steric
selection. All retained the 115 mapped XR7 contacts and the fixed
site. C χ1 +5° removed the C overlap with every observation fixed.
E χ2 +10° removed the E overlap on a separate model by replacing
CD1 and CD2 positions, at most 0.2591 Å away. On both Thr60 φ
controls the combined maximum was 0.3984 Å. The original ACE
placements retained all three unrelated overlaps at 0.4 Å.

The [threshold check](../validation/data/openplbind_7la9_leu164_2026-12-27/README.md#sensitivity-to-the-threshold)
followed the primary result. At 0.35 Å only the extra +10°/+10°
copy with Thr60 φ −120° cleared the local screen. Its maximum
was 0.3022 Å. Keep it as a geometry control. The [recipe](../../examples/binding_cases/leu164.md)
and 496 focused tests passed locally. The [resource correction](../validation/data/openplbind_7la9_leu164_2026-12-27/README.md#resource-correction-on-27-december)
covers both studies. No full suite, hosted validation or docking ran.

## Solvent oxygens on 28 December

In the [indexed dimer](../validation/data/openplbind_7la9_solvent_2026-12-28/README.md#indexed-dimer)
the same solvent oxygen must approach N or O atoms on both XR7 and
the protein. At 3.5 Å the qualifying waters are JA 301, JA 312
and LA 302. At 3 Å only JA 312 and LA 302 remain. Both lie close
to Tyr97. LA 301 enters only at 4 Å. The two EDO all-heavy minima
involve different oxygen atoms and carbon partners. No EDO oxygen
qualifies. All 115 direct pairs and the 60-atom site are unchanged.

The [within-crystal comparison](../validation/data/openplbind_7la9_solvent_2026-12-28/README.md#tyr97-across-the-three-dimers)
found one water oxygen within 3 Å of Tyr97 OH and XR7 O02 or O08
on each of the six chains. No Tyr97 has a direct 4 Å contact with
XR7. The three author dimers belong to a single deposition.
The [cookbook](../../examples/binding_cases/solvent.md) reads both summaries
without shared inputs. All 24 interface calculations matched on
readback and 514 focused tests passed locally. No full suite,
remote validation or docking ran.

### Fixed-water receptor checks on 28 December 2026

[BindingMT #2](https://git.uibcdf.org/MolI/bindingmt/issues/2) now
accepts modeled waters in `prepare_receptor`. The [replay](../validation/data/fixed_waters_2026-12-28/README.md)
matched the prior 7U2Z dry and three-water PDBQT bytes. Selecting
only H/556 moved that molecule to serials 3409–3411. Vina read the
result. No new reference search ran. All 320 focused tests passed.
The [cookbook](../../examples/binding_cases/fixed_waters.md) demonstrates
the reusable route.

The [subsequent comparison](../validation/water_docking.md#what-the-comparison-checks)
confirmed 3,408 identical base atoms on readback for all three exports.
O index 5601 is shared when the other two waters are added. This checks
the receptor part only. The original searches keep their producer and
population. Use [the paired API](../../examples/binding_cases/compare_fixed_waters.md)
for new captured results.

All six BRD4 chains supply the same 48 backbone atoms across the
twelve shared contact residues. The [15 oxygen separations](../validation/data/fixed_waters_2026-12-28/positions.json)
span 0.042–0.297 Å after fitting to C and 0.051–0.282 Å with Cα alone.
The fits exclude Tyr97, waters and XR7. Raw 7LA9 fails the full-graph
requirement. This within-crystal observation leaves the retention
decision open.

## Acceptance and next action

- For 7U2Z, preserve the prepared inputs and observed contact Site and
  Interface. Use the [saved output](../validation/data/openplbind_7u2z_2026-12-26/README.md#saved-result-replay)
  for the original dry result and the [contact replay](../validation/data/openplbind_7u2z_contacts_2026-12-27/README.md#reproduce-the-measurements)
  for the eight first poses.
  Keep the pilot out of the [registered counts](../validation/data/openplbind_7u2z_shell_2026-12-27/paired.md).
- For 7QC5, [reopen the four observations](../validation/data/openplbind_7qc5_2026-12-27/README.md#replay-offline).
  Use one orientation per site in a physical model. Retain the original
  observations and the separately confirmed provider revision.
- Keep the 7LA9 observation, neutral XR7 hypothesis and receptor
  models separate. Keep JA 312 and LA 302 paired for a later solvent
  control based on the [six observed waters](../validation/data/openplbind_7la9_solvent_2026-12-28/tyr97.json).
  Keep JA 301 separate. No hydrogen bonding or retention is inferred.
  BindingMT owns solvent and boundary choices. The [partial delivery](https://git.uibcdf.org/MolI/molsysmt/issues/655)
  now covers explicit ACE/NME assignments. [BindingMT reproduced](../validation/data/docking_workflows_2026-12-31/README.md#cap-assignment)
  the four cap maps and unchanged 1,955 positions on four derived copies
  using [the provider replay](https://git.uibcdf.org/MolI/molsysmt/src/commit/a2ed8803ef96691e185228e938305158efbb9255/devtools/scripts/replay_7la9_cap_assignments.py).
  Global connectivity and the separate synthetic stereochemistry
  question remain open. Preparation and search remain open for both
  7QC5 and 7LA9.
- Offline metadata receiving is complete for the three references. Use the
  recorded assay and instance context in a chosen BindingMT pilot.
  Keep original structures on the MolSysMT route. Review the need for a
  runtime entry point when a case requires it. Selective acquisition of
  derived coordinates and redistribution terms remain open.
- Keep this proposal independent of the paused original [BindingMT #8 panel](https://git.uibcdf.org/MolI/bindingmt/issues/8).
