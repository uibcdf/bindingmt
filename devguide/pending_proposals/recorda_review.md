---
summary: Review optional recording of BindingMT decisions separately from provider calls.
issue: https://git.uibcdf.org/MolI/bindingmt/issues/127
status: partial
opened: 2026-12-29
closed:
verification: measured
area: [provenance, interoperability]
guard: devguide/validation/data/docking_workflows_2026-12-31/recording.py
normative:
blocked_by: []
supersedes: []
---

# Review of public decisions and Recorda

29 December 2026 · [Owner request](https://git.uibcdf.org/MolI/bindingmt/issues/127)
· [Suite review](https://git.uibcdf.org/MolI/MolSysSuite/issues/139)
· [Procedure](https://git.uibcdf.org/MolI/MolSysSuite/src/commit/3d88084a46524f04ca07c8c3f56d4162b002cc4a/devguide/recorda_review.md)

## What

**Eight decisions offer native capture.** Probe grouping joins the classifier, oxygen
evaluation, individual geometry screen, combined water-site comparison,
probe selection, paired recovery and core motion now have their own
operation records. The current BindingMT
result and its audit carry scientific evidence. A Recorda view of
an individual MolSysMT operation covers that provider's decision.
For example, the [solvent check](../validation/data/free_energy_solvent_2026-12-26/README.md)
reopens the MolSysMT operation that performed the relaxation.

| Public family | BindingMT owns | Provider or exclusion |
| --- | --- | --- |
| Receptor and ligand preparation | State and selection policy, acceptance of projections, fixed waters, torsion choices and refusals | MolSysMT reads systems, extracts atoms and supplies molecular mappings. |
| Docking, scoring and ranking | Selected engine and protocol, accepted poses, terms, original order, reranking and failures | Vina owns its calculations. A wrapper around a molecular conversion cannot describe the search. |
| Analysis of saved results, including water sites | Accepted evidence, method, comparison population, site outcomes, unresolved cases and reasons | MolSysMT owns reading and projections. AutoDock supplies filter traces. The consumer reconciles these with the result. |
| Selection, interfaces and free-energy workflows | Binding scope, participant axes, selection, interpretation and partial outcomes | Review the actual child operations when each family or provider changes. No package-wide qualification follows from the present check. |
| Passive accessors and presentation of existing values | No separate scientific choice in a plain lookup | Outside while forwarding only. Revisit if a filter, aggregation, selection or other independent decision is added. |

The [1IEP evaluator](../../examples/binding_cases/evaluate_water_sites.md)
adds a public comparison decision to the saved-result family. BindingMT
chooses the retained population, mutual matching rule and interpretation
of an empty reference. MolSysMT supplies the two projections, atom
selection and minimum distances. The [evaluation replay](../validation/data/independent_panel_2026-12-31/README.md#water-evaluation)
reopens each of the three evaluation parents, with eight child operations
per call. Recorda omits structured values in ordinary scalar parameters.
Both evaluation and comparison now record the numeric thresholds in Å
in explicitly named scalar fields. Retain the earlier omission as evidence.
An empty reference yields null comparison counts. Keep all reference
metadata, coordinates, axes and individual site observations outside the
parent summary.

## Probe grouping on 1 January 2027

[BindingMT #127](https://git.uibcdf.org/MolI/bindingmt/issues/127)
adds the `water_probe_grouping` Recorda profile. Grouping preserves
the native report and uses MolSysMT distances, single linkage
and centers. The record keeps per-search pose counts, total
groups and a report digest. The [7U2Z replay](../validation/data/pocket_water_2027-01-01/README.md#reopen-and-verify)
reopens the selection and its separate grouping child. Tests
cover an abstaining parent and retention of the caller's
session. Review the record boundary again when clustering,
sampling or the provider changes.

## Additional screens and choices on 31 December 2026

[Reopened records](../validation/data/water_methods_2026-12-31/screens.json)
match the four saved screens and the combined report. The latter
includes four screen calls among 40 descendants. The screen stores
thresholds in Å, site counts and digests. Overlapping sites count once
per observation. Tests cover policy exclusion, missing provider,
caller session, disabled output, rejection and exact single execution.
The new probe and recovery summaries retain selection status or paired
counts and digests. The [control](../validation/data/water_methods_2026-12-31/README.md)
reports the measured limits and separate populations.

## Native water decision on 31 December 2026

[The native replay](../validation/data/docking_workflows_2026-12-31/README.md#recorda) inspected the successful
`bindingmt.classify_water_sites` parent, its two actual hydrated-reader
children and a second parent rejecting the wrong map. Recorda 0.3.3
at `90017534` owns journaling. A default call does not require Recorda.
The profile `water_site_classification` records declared hashes,
effective method and policy, a verified report digest, counts and reason
frequencies or the rejection type and argument. Coordinates, paths and
streams stay outside the parent. Excluded operations have no invented ID.

[The tests](../../tests/test_vina_ad4.py) exercise private and borrowed
sessions, excluded profiles, suppressed detail, unavailable or old
providers and single execution. Keep the caller's journal private.
The cross-run comparison owns acceptance of combined evidence and
`evaluate_core_motion` owns the declared ordered axes. Both use
MolSysMT geometry. [The follow-up](../validation/data/docking_followup_2026-12-31/README.md)
adds the profiles `autodock4_water_docking_comparison` and
`docking_core_motion`. The former counts occurrences with explicit
coverage and preserves missing matches. The latter records paired
measurements and their identity. Both use the same optional call
boundary as the classifier.

## Historical provider-only control on 29 December

Use [the original producer](https://git.uibcdf.org/MolI/bindingmt/commit/69d88cc557c39a9027f72260fbaf8d3111451a2e)
for this older assertion about children.
Run the [water-site replay](../validation/data/water_sites_2026-12-29/README.md#replay-on-ixtlilton)
with `bash study.sh repeated ../.. "$saved/results"`. The [review code](../validation/data/water_sites_2026-12-29/check.py)
uses the same source tree, fixture and environment as the classifier.
Recorda 0.3.3 was loaded from the [90017534 checkout](https://git.uibcdf.org/MolI/recorda/commit/90017534c0d4019111f143f5b25c0301a901bb5a)
and MolSysMT from [1e838a157](https://git.uibcdf.org/MolI/molsysmt/commit/1e838a157f6e836517a00f7f5cd8987281cd4eb1).
No runtime dependency or public flag was added.

- The ordinary result and the result inside a caller-owned session
  were identical. The caller explicitly recorded `review.classify`.
  The caller's operation was reopened by ID with no adjacent calls.
  Its seven MolSysMT operations included two hydrated reads, both
  reopened under that same parent ID. The raw pose hash, two models,
  13 physical atoms and two sites per model agreed.
- A second session excluded the caller profile and disabled outputs.
  The excluded call had no operation ID. The two molecular reads still
  succeeded with empty outputs. BindingMT rejected an incorrect W map
  with the native `ArgumentError` before starting the postprocessor.
  The script logs the expected error and checks its argument.
- Session owners finalized their journals. Temporary journals were
  removed after inspection. The shared result contains neither the
  journals nor private paths to them.

## Why

Successful reads give the same provider status before both acceptance
and refusal. A replay needs the binding decision, including its reason,
to distinguish those outcomes.

## What was refuted

The caller's explicit parent is an observation by the replay script.
It cannot establish native BindingMT capture, the actual AutoDock
operation in Recorda, or the cause of a rejected map. The ordinary
BindingMT report and exception supply those facts in this check.

## Scope and exclusions

The installed, distributed and package-wide recording profiles remain
untested. [PR 128](https://git.uibcdf.org/MolI/bindingmt/pulls/128)
delivered the common guide. Its sole file matches the published guide
at SHA-256 `af0e1766239bb8bc41174e04e232df51064492ef72bf5b4e482d28af0bce39f4`.
The [live checker](https://git.uibcdf.org/MolI/MolSysSuite/commit/f43f53e642d847a9c7b67de5307cc38126ba1588)
with `--published-policy` (policy-v1.6.0) found only `GUIDE_DRIFT`.
The same check passed on a temporary copy with the guide from
[990c726f](https://git.uibcdf.org/MolI/bindingmt/commit/990c726ff95fc0614330b9165c3a0c9fc0d24e5c).
[Integration](https://git.uibcdf.org/MolI/bindingmt/commit/a2b84ecdaa4e8c35e5d7544d56c534be4c51d226)
added only that guide to the [tested source](https://git.uibcdf.org/MolI/bindingmt/commit/e81d8d44091058ec03117056382b7038e51d5aae).
The [full source repeat](../validation/data/docking_followup_2026-12-31/README.md#source-qualification)
passed all 4,822 tests. The native decision review remains open.
[Local instructions](../../AGENTS.md) link this procedure.

## Acceptance criteria

On changes to a public decision family, provider or recording capability,
update the relevant row and repeat the applicable procedure. BindingMT
should next consider the first new scientific decision in the
paired-water workflow and review its independent provenance. Test single execution,
ordinary and explicit calls, a borrowed session, disabled detail,
exclusion, rejection and bounded output. Reopen the native parent by ID,
verify its method, inputs, policy and result against child IDs and check
absence without changing ordinary behavior. Keep the suite inventory
pending until native evidence or an explicit scoped exclusion is reviewed.
