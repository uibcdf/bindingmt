---
summary: Compare reported BTS site memberships with explicit local contacts on the 1SUX dimer.
issue: https://git.uibcdf.org/MolI/bindingmt/issues/118
status: resolved
opened: 2026-12-27
closed: 2026-12-27
verification: measured
area: [binding-site, interoperability, scientific-validation]
guard: devtools/tests/test_1sux_sites.py
normative:
blocked_by: []
supersedes: []
---

# Comparing reported binding sites

## What

Can two annotations for the same ligand occurrence survive a local
contact comparison? The [1SUX replay](../validation/data/site_1sux_2026-12-27/README.md)
preserves both protein lists, water contacts and their different scopes.
It uses the [Sabueso review and original source identities](https://git.uibcdf.org/MolI/sabueso/src/commit/e231ccb692345e7d15353dd78cbb96bbc30480e1/devguide/pending_proposals/ligand_source_review.md).

## How

Keep `BindingSite.from_residues` for each ordered author annotation.
Use an explicit address-to-group correspondence checked against the
identified MolSysMT input. On those group indices `BindingSite.from_groups`
and `resolve_region` retain the expanded protein atoms. Compute
`calculate_interface_contacts` separately for protein and waters.
Read the saved Site, region and Interface records with their public
readers. The example joins those records using the pinned ligand and
group witnesses. This follows the existing [two-step projection](../binding_site_owner_receiving.md).

The public API covers the individual records. It leaves the association
of an external ligand occurrence, an author-residue table and a contact
comparison to the caller. The case script preserves that join and checks
it on replay. Keep this as a case until a second input establishes the
need for a general operation. Use MolSysMT for molecular correspondence.

## Why

| Resource | BindingMT decision |
| --- | --- |
| ROAD | Use `1SUX_B401BTS` as a mapped three-residue reference. Keep the functional set and its minimum distance separate from the ligand contacts. |
| Q-BioLiP | Retain `BL554375` as an independent two-residue definition. The [radius control](../validation/data/site_1sux_rules_2026-12-27/README.md) reproduces its membership on the same dimer. |
| PDBe | Preserve `bm8` as a third source with its two water interactions. The local distance profile has separate semantics. |
| ASBench | Defer acquisition. The [AlloMT review](https://git.uibcdf.org/MolI/allomt/src/commit/4a0038de95325148aa266d69936d2a48e04b261e/devguide/site_recovery_references.md#resource-decisions) documents research-only access, redistribution restrictions, ASD ancestry and PASSer training overlap. An authorized subset would need site, structure and family checks. |

For [AlloMT #35](https://git.uibcdf.org/MolI/allomt/issues/35) the
[file comparison](../validation/data/site_1sux_rules_2026-12-27/README.md#independent-file-comparison)
establishes a common atom axis and identical coordinates on import.
Site recovery remains AlloMT's separate question.

## What was refuted

Both 4.0 and 4.5 Å local heavy-atom cutoffs retain A Phe75 on the
fixed input. Switching between those two limits cannot reproduce its
omission in Q-BioLiP. The [published criteria applied locally](../validation/data/site_1sux_rules_2026-12-27/README.md#rules-assembly-and-atoms)
give 30 pairs across three groups for ROAD and 13 across two for
the radius screen. All seven A Phe75 pairs fail the latter. The
closest carbon pair is 3.975552 Å apart against a 3.90 Å limit.
Withholding its map instead yields an unassessed address. No source
is treated as ground truth by majority vote.

## Scope and exclusions

The separate Enamine ALK-5 proposal could exercise [prepared batch docking](../../bindingmt/batch.py)
with a user-supplied, authorized collection and a defined receptor.
Preserve compound and state identities, explicit preparation and each
`DockingOutcome`. The `dock_many` iterator accepts prepared problems.
Use `on_error='record'` to keep supported item failures. It does
not directly ingest a vendor catalog. Catalog membership provides no
activity evidence. No purchase, library acquisition or screening was
part of this review.

## Acceptance criteria

The two memberships, explicit coverage, altered ligand and partial
map controls, fresh-process readback and source rule comparison are
complete for this input. The [strict-boundary guards](../../devtools/tests/test_binding_contact_reviews.py)
cover equality, incomplete evidence and unit changes. The actual
database builders' atom preparation and radii remain unverified.
Sabueso owns source provenance, MolSysMT owns reusable molecular
operations and BindingMT owns this comparison. Revisit a general
comparison API only if another mapped example requires it.
