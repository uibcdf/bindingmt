---
summary: Compare reported BTS site memberships with explicit local contacts on the 1SUX dimer.
issue: https://git.uibcdf.org/MolI/bindingmt/issues/118
status: partial
opened: 2026-12-27
closed:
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
| Q-BioLiP | Retain `BL554375` as an independent definition with two listed addresses. Assembly identity and source contact rules need review before explaining the difference. |
| PDBe | Preserve `bm8` as a third source with its two water interactions. The local distance profile has separate semantics. |
| ASBench | Defer intake until authorized access, redistribution conditions and overlap with related datasets, structures and families are established. Coordinate the site-recovery question through [AlloMT #35](https://git.uibcdf.org/MolI/allomt/issues/35). |

## What was refuted

Both 4.0 and 4.5 Å local heavy-atom cutoffs retain A Phe75 on the
fixed input. Switching between those two limits cannot reproduce its
omission in Q-BioLiP. Withholding its map yields an unassessed address.
No source is treated as ground truth by majority vote.

## Scope and exclusions

The separate Enamine ALK-5 proposal could exercise [prepared batch docking](../../bindingmt/batch.py)
with a user-supplied, authorized collection and a defined receptor.
Preserve compound and state identities, explicit preparation and each
`DockingOutcome`. The iterator accepts prepared problems. It does
not directly ingest a vendor catalog. Catalog membership provides no
activity evidence. No purchase, library acquisition or screening was
part of this review.

## Acceptance criteria

The two memberships, explicit coverage, altered ligand and partial
map controls, and fresh-process readback are complete for this input.
Next check the original methods for assembly choice, atom filters and
minimum contact counts against the saved pair counts. Record which
differences the supplied sources can explain. Leave unsupported causes
unknown. Sabueso owns source provenance and BindingMT owns the comparison.
