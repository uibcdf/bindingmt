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
The RCSB deposition records agree on the named complexes. Only the first
candidate has been checked at the molecular and measurement boundaries so far.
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

## Access options and limits

The three small TSVs were independently downloadable. Assay fields and
evidence locators are present in the manifest, with no standalone DOI
column. Exact publication and assay identity require a separate audit.
Coordinate fields are paths within the published ZIP. A one-byte range
request on 2026-11-26 returned HTTP 200 and `Content-Length: 2040543514`.
The 1 KiB client limit stopped the transfer. This observation establishes
no selective acquisition route for publisher-derived files. The MolSysMT
RCSB route independently returned the original mmCIF for the first case.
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

## Acceptance and next action

- Review assembly, selected ligand, retained environment and molecular
  state for 7U2Z with MolSysMT. Review the exact assays and coordinates of
  7QC5 and 7LA9 before accepting a cohort. Preserve unavailable facts and
  rejected cases. Current evidence covers source intake and a ligand identity
  check for one case. All cases await preparation and search admission.
- Use the saved catalog first. If the pilot needs a reusable API, start with
  explicit versioned metadata acquisition, offline entry lookup by PDB ID and
  selected original structures through MolSysMT. Return source identities,
  selection provenance and hashes. Qualify a separate route for derived files
  when required and ask the caller explicitly before a full archive download.
- Keep this proposal independent of the paused original [BindingMT #8 panel](https://git.uibcdf.org/MolI/bindingmt/issues/8).
