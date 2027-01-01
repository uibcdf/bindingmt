---
summary: Keep search order and reference measurements separate for an independent first and later pose comparison.
issue: https://git.uibcdf.org/MolI/bindingmt/issues/130
status: resolved
opened: 2026-12-31
closed: 2026-12-31
verification: measured
area: [docking, scientific-validation, interoperability]
guard: devtools/tests/test_blind_handoff.py
normative:
blocked_by: []
supersedes: []
---

# Which searches permit a different pose choice?

## What

[PharmacophoreMT #214](https://git.uibcdf.org/MolI/pharmacophoremt/issues/214)
needs native search results before choosing a pose. BindingMT owns
the saved searches, correspondence, control and reference ledger.
PharmacophoreMT owns the query, its center-only control, ties and
abstention policy. Freeze these before disclosing outcomes.

## How

Use only the [18 registered dry Vina searches](../validation/data/docking_workflows_2026-12-31/slots.json)
in the [six-entry panel](../validation/data/docking_workflows_2026-12-31/README.md#independent-panel).
This registration predates receptor preparation and pose generation.
Each entry contributes three seeds and at most two returned poses per
seed. Keep IDs stable across ledgers, including failed preparations
and empty returns. Preserve short returns and every original rank.

1. Freeze the input states, heavy-atom correspondence to the deposit,
   receptor frame, search box and full search inputs before launching.
   Inspect target relatedness and possible overlap with query development.
2. Supply the search IDs, status, native pose IDs, ranks, ligand and
   receptor maps, coordinates, units and protocol. Exclude reference
   ligand positions, bridge labels and recovery measurements from the
   search handoff. Ask the receiver to commit the frozen choices by ID.
3. Retain a separate ledger of reference positions and IDs, ordered map,
   per-pose positional heavy-atom RMSD at most 2 Å for recovery, no
   fitting or symmetry permutation. Record a failed admission separately
   from an evaluated search with no qualifying pose. Release this ledger
   for comparison after the receiver freezes its choices.

## Registered receiver

[PharmacophoreMT #214](https://git.uibcdf.org/MolI/pharmacophoremt/issues/214)
froze the [three choices](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/cd425d1a59e4a2e0778d28e85bd6bc2d7b422b4c/devguide/fkbp_transfer_sequence.md#application-controls)
and published its [two-table reader](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/e156e877fa3050bd6ddf00227170c34c9ec89213/devtools/blind_redocking.py).
The [BindingMT adapter](../../devtools/blind_handoff.py) projects only
the registered fields. [The artificial round trip](../validation/data/docking_followup_2026-12-31/README.md#blind-exchange-control)
reproduced identical RMSD and comparison files in nm and Å. Keep the
larger provider ledger private. Send
the search table after review, require the receiver's independent
choice commitment and then release the RMSD table. An empty engine
return remains explicit and is unavailable in the receiver's comparison.
The provider inventory counts an executed empty search as no recovery.
Keep these denominator definitions separate.

## Why

Report the opportunities to gain and lose separately. Count first-pose
successes with and without a failing alternative, later-only successes,
no recovery, abstentions, and missing outcomes over all 18 slots. Preserve
per-target rows. Repeated searches are correlated.

## What was refuted

The [older 24 searches](../validation/data/panel_diagnostics_2026-12-26/README.md)
have 17 first-pose recoveries and seven misses. No saved later pose can
rescue one of those misses. The [ligand ranking study](../pending_proposals/evaluate_multiple_docking_modes.md)
compares compounds and answers a different question.

## Scope and exclusions

Keep water-policy comparisons, 181L and previously inspected outcomes
outside this estimate. Never replace a failed entry or add poses on
observing an empty category. No new scoring method is needed.

## Acceptance criteria

Reopen both ledgers and reconcile each slot and pose with the frozen
inputs and choices. Preserve empty categories and report losses as well
as gains. [The source tool](../../examples/binding_cases/pose_choices.md)
reproduces every measurement of the [historical control](../validation/data/docking_followup_2026-12-31/README.md#search-handoff).

## Real panel on 31 December 2026

[The state review](../validation/data/independent_panel_2026-12-31/README.md#states)
admits 3MQD, 5HKO and 3SSJ under the registered dry protein and rigid
ligand hypotheses. Observed peptide gaps keep all nine slots of the
other three targets unavailable. [The search table](../validation/data/independent_panel_2026-12-31/README.md#blind-handoff)
has nine returns, including two singletons. All 16 poses retain their
native ranks. The producer checks the actual ordered maps against the
pre-search receipt and across seeds.

[The additional overlap check](../validation/data/independent_panel_2026-12-31/README.md#historical-overlap-check)
finds no identical chain in 30 comparisons and no matching whole ligand
element inventory. Common substructures and binding-site similarity
remain open. Preserve the distinction between zero empty returns and
nine unavailable searches requested in the
[recipient audit](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/3b18b8c1ae51b11fc691f64aa1d8370bb759c83a/docs/content/validation/blind_admission.md).

[PharmacophoreMT #214](https://git.uibcdf.org/MolI/pharmacophoremt/issues/214)
confirmed its independent review and committed choices. BindingMT
reproduced the choices before opening references. The [final exchange](../validation/data/panel_outcomes_2026-12-31/README.md)
and [receiver confirmation](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/161e942022657ec3bdaeea93b554e34d73a6b3ee/devguide/evidence/blind_outcomes_20261231.json)
reconcile all 18 searches and 16 poses. Seven searches had two options,
two had one. The two filters agreed on all 16 eligibility values and
all nine decisions. Both abstained on all three 3MQD searches. Five
first poses were hits, three had a failing alternative and no later
pose rescued a miss. Zero gains and losses. The new `inspect_choices`
checks eligibility and rank differences by target without a reference.

This resolves the producer request. PharmacophoreMT owns comparisons
beyond this panel. Keep the original producer archive restricted and
preserve this denominator. A different receptor policy for incomplete
chains would need its own study.
