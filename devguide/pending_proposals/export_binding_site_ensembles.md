---
summary: Export prepared and mapped occurrences of one binding site for receptor pharmacophore screening.
issue: https://git.uibcdf.org/MolI/bindingmt/issues/103
status: partial
opened: 2026-11-30
closed:
verification: measured
area: [binding-site, interoperability, scientific-validation]
guard: tests/test_site_ensemble.py
normative: devguide/pending_proposals/export_binding_site_ensembles.md
blocked_by: [https://git.uibcdf.org/MolI/elastnetmt/issues/13]
supersedes: []
---

# BindingSite ensemble for receptor pharmacophore screening

## 181L handoff

[BindingMT #103](https://git.uibcdf.org/MolI/bindingmt/issues/103) owns the
site definitions and realized occurrences. The first export uses the
archived ElastNetMT 181L source, reference region and three retained ANM
proposals. The archival report and source ensemble are copied byte for byte.
Each exported occurrence retains the original and prepared region records,
archived structure position and ancestry, stable structure and chemical
model identities, and a checksummed native H5MSM file. The per-occurrence
preparation and Ackredit records travel with the receptor.
[ElastNetMT pilot](https://git.uibcdf.org/MolI/elastnetmt/src/commit/b61276ffaa2601f633024c8e9718cff8abf22666/devguide/anm_sampling_plan.md#181l-archive-site-projection-and-exclusion-pilot)
· [Execution receipt](../validation/data/site_ensemble_181l/receipt_2026-11-30.json).

MolSysMT extracted the protein from each archived frame, completed its one
missing terminal oxygen and applied the previously declared HIE,
ammonium and carboxylate hypothesis. It materialized the fixed-state H
inventory. Each of the four prepared receptors has 2,603 atoms and one
known chemical state. The original 1,289 receptor atoms retain their
exact coordinates. The composed map gives every generated atom an absent
observed source index. The original four region projections and the new
prepared projections select the same 35 observed heavy atoms in the same
order.

The shared coordinate frame keeps the archived 181L Cartesian axes.
The site-relative transform uses the uniform centroid of the 35 mapped
reference atoms as the common translation and retains their ordered
coordinates for verification. The reference geometry and transform are
bound to the reference occurrence. The declared site itself comes from
observed 181L benzene contacts. Retain benzene in the development-ligand
inventory for any downstream overlap audit.
[PharmacophoreMT #194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194).

| Archived frame | Role | Site positional RMSD to reference (Å) |
| --- | --- | ---: |
| 0 | Reference | 0 |
| 1 | Sampled | 0.34964 |
| 2 | Sampled | 0.20435 |
| 3 | Sampled | 0.24978 |

A fresh reader reopened all four relocated receptors, their chemical states,
mapping records and the common site transform. PharmacophoreMT
`e826e96447ec08d5f2157f4f67eeb6f4b1f5f90f` rebuilt 35 exclusions per
prepared receptor. All 140 sphere centers and radii matched the corresponding
archived queries through the explicit source map. The measured spread
describes those four aligned occurrences. Access remains unassessed on all
four. The molecular receiving supplies input and geometric controls for the
consumer. Compound screening and enrichment remain part of #194.

The relocated ZIP replay reproduced the same four RMSD values and maps.
The reader refused four controls covering an altered carrier, an exchanged
receptor, a mismatched chemical-state position and an omitted occurrence.
Seven focused projection and reporting tests passed. The original local
attempts and the PharmacophoreMT warning about optional `beartype` are
retained in the receipt. This increment carries local evidence with
remote CI skipped.

## Reproduce and resume

The [producer](../validation/data/site_ensemble_181l/export_181l.py) runs one
`prepare PILOT FRAME OUTPUT` cell per archived frame. Use
`assemble PILOT FRAMES OUTPUT` with those four ordered
`receptor-NNN` directories, and then
`verify PACKAGE MANIFEST_SHA256` from a separate process.
The producer requires the exact archived ElastNetMT pilot. The native reader
needs just the exported directory and its manifest digest. The
[PharmacophoreMT receiver](../validation/data/site_ensemble_181l/receive_pharmacophoremt.py)
also reads the original queries to verify their steric geometry on the
prepared output axes. The ZIP path, SHA-256, source and provider identities
are in the execution receipt.

## PharmacophoreMT occurrence receiving

PharmacophoreMT `7011064f2bb5df32a8d535b4d07a180cfc362ea7` accepted the
original 181L handoff by occurrence ID. All four carrier structure and
chemical-state indices are zero. The consumer reproduced 192 decisions and
used a simulated clock with native calls to verify retention of the last
match in each time-limited arm. Its receipt distinguishes the 16 and 60
attempts from the 80 and 36 later missing placements.
[Consumer replay and checkpoints](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/7011064f2bb5df32a8d535b4d07a180cfc362ea7/devguide/receptor_ensemble_screening.md#execution-with-separate-receptor-files--2026-11-30)
· [Consumer receipt](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/7011064f2bb5df32a8d535b4d07a180cfc362ea7/devguide/evidence/receptor_ensemble_l99a_occurrence_execution_20261130.json).

## Reusable export 0.1

`bindingmt.export_site_ensemble` and `bindingmt.read_site_ensemble` use a
new experimental manifest, with explicit `experimental=True` opt-in.
Provide a single BindingSite, a sequence of accepted occurrences with
stable distinct IDs, and the reference occurrence ID. Each occurrence
binds a prepared H5MSM file and its caller-declared SHA-256 to a complete,
nonempty resolved BindingSite region. The local structure and chemical
state come from the region and are checked against the file. The caller
supplies the prepared receptors and their common alignment.

```python
path = bmt.export_site_ensemble(
    output_directory,
    site=site,
    occurrences=[
        {
            "occurrence_id": prepared_occurrence_id,
            "receptor_h5msm": prepared_file,
            "receptor_sha256": prepared_sha256,
            "region": resolved_region,
            "metadata": {"attribution": preparation_attribution},
        },
    ],
    reference_occurrence_id=prepared_occurrence_id,
    site_to_receptor={
        "rotation": rotation,
        "translation": {"value": translation_nm, "unit": "nm"},
        "relative_landmarks": {"value": site_relative_points_nm, "unit": "nm"},
        "tolerance": {"value": 1e-13, "unit": "nm"},
    },
    experimental=True,
)
ensemble = bmt.read_site_ensemble(path, experimental=True)
reference = ensemble["occurrences"][ensemble["reference_occurrence_id"]]
```

The returned manifest lists ordered `members` with `id`, `directory` and
`sha256` fields for consumer binding. The occurrence records retain
`structure_index`, `chemical_state_index`, `ordered_site_atom_indices` and
`ordered_observed_source_atom_indices`. Their values belong to their own
carrier and source axes. Repeating a local index is supported. Occurrence
IDs are independent of directory names and of the reference's position.
An optional `provider_region={"path": path, "sha256": digest}` keeps the
original JSON bytes for a query previously bound to that region. Its
verified structure position is recorded as `archive_structure_index`.
Finite detached metadata can carry supplied attribution and provenance.

The exporter validates the posed reference landmarks in their supplied
order with the declared proper rotation and translation. See the
caller-supplied `tolerance` for the numerical scope. The reference check
assumes all input receptors already use the intended common frame.
H5MSM payloads are copied byte for byte. The writer validates the new
directory before publication, and the reader rechecks hashes, carrier
axes, site maps and coordinates after relocation. Use
`manifest_sha256` to bind the manifest to an external verification record.
The original pilot producer and its files retain their earlier schema.

The [reusable export witness](../validation/data/site_ensemble_181l/qualify_reusable_export.py)
repacks the original 181L receptors with the reference at position 1 and
matches consumer slots by occurrence ID before independently replaying
the archived benzene decisions. It preserves the originating receptor and
provider region hashes. The [local receipt](../validation/data/site_ensemble_181l/reusable_export_receipt_2026-11-30.json)
records the original and new artifact identities and the measured checks.

BindingMT re-opened the relocated archive with all four local frame and
state indices at zero. The reference was the second exported member.
PharmacophoreMT `7011064` bound its query slots by occurrence ID and
reproduced all 192 archived decisions. The archive and replay ledger
carry distinct manifest and cohort hashes for this new binding. The
focused exporter, existing BindingRequest and reporting selection passed
24 tests. It includes a single changed length-unit policy, duplicated and
missing IDs, incorrect reference placement, improper rotation, incompatible
state and changed-carrier refusals. The registered 0.4.0 runtime was also
reopened from its detached source and reproduced row 1 inputs in a dry
check. Remote CI remains skipped for this increment.

## Accessibility qualification

The accepted-occurrence profile supplies prepared receptors with complete
maps. Close #103 after receiving the qualified
[ElastNetMT #13](https://git.uibcdf.org/MolI/elastnetmt/issues/13) delivery and
exercising mapped open and closed controls. Cover genuine inaccessibility,
absent correspondence and refused receptor preparation as separate cases.
Carry optional owner-measured TopoMT observations when their occurrence
and probe scope are explicit.
[TopoMT #154](https://git.uibcdf.org/MolI/topomt/issues/154)
· [TopoMT #155](https://git.uibcdf.org/MolI/topomt/issues/155).
