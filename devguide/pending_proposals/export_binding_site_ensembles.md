---
summary: Export prepared and mapped occurrences of one binding site for receptor pharmacophore screening.
issue: https://git.uibcdf.org/MolI/bindingmt/issues/103
status: partial
opened: 2026-11-30
closed:
verification: measured
area: [binding-site, interoperability, scientific-validation]
guard:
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

The current profile uses a pilot manifest and existing BindingSite and
H5MSM contracts. Close #103 after receiving the qualified
[ElastNetMT #13](https://git.uibcdf.org/MolI/elastnetmt/issues/13) delivery
and exercising a reusable export with mapped open and closed controls.
Cover genuine inaccessibility, absent correspondence and refused receptor
preparation as separate cases. Carry optional owner-measured TopoMT
observations when their occurrence and probe scope are explicit.
[TopoMT #154](https://git.uibcdf.org/MolI/topomt/issues/154)
· [TopoMT #155](https://git.uibcdf.org/MolI/topomt/issues/155).
