# BindingMT 0.4.0 scientific qualification plan

The proposed source milestone evaluates known-site Vina redocking on
**1HSG/MK1 and 1STP/BTN**. It asks whether the returned set contains poses
close to the observed ligand and where Vina places those poses. A complete
outcome includes an admitted preparation, a traceable search and a
reproducible evaluation. Both favorable and adverse results answer
the question. [Panel design](scientific_panel_design_2026-11-04.md)
· [BindingMT #8](https://git.uibcdf.org/MolI/bindingmt/issues/8).

The execution registration will freeze the inputs, producer and resource
limits before the first search. This plan keeps the two originally selected
complexes and the rigid receptor profile from the private `0.3.0` milestone.
The interpretation is per complex. Seeds and ligand arms supply observations
within each complex. 181L, 1IEP, 3PTB and 5X72 retain their prior roles as
workflow and regression evidence. The OpenPLBind pilot, broader Extended
MVP qualification and public Conda delivery have their own plans.
[Milestones](../RELEASE_MILESTONES.md#proposed-ladder)
· [OpenPLBind pilot](../pending_proposals/qualify_openplbind_references.md).

Execution began on 2026-11-30. The [completed saved comparison](scientific_panel_checkpoint_2026-11-30.md#completed-saved-panel-comparison--2026-12-01)
records all 24 evaluated rows, the per-complex comparisons and the
remaining closeout work.

## Starting evidence and case identity

Use assembly 1, structure 0, from the frozen PDB of each complex. The
submitted receptor contains the declared protein chains. Preserve waters
and other occupied sites in the observed reference assembly and record
their disposition in the prepared inputs.
[Source identities](scientific_panel_admission_2026-11-04.md#acquired-input-identity)
· [Environment disposition](scientific_panel_environment_disposition_2026-11-25.md).

| Case | Receptor and target | Chemical hypothesis and reference context |
| --- | --- | --- |
| 1HSG/MK1 | Observed dimer, two chains. MK1 in assembly group 198 with 45 observed heavy atoms. | Keep the previously declared receptor states and neutral MK1 hypothesis. The reference preserves the observed waters. |
| 1STP/BTN | Observed-core tetramer, four chains. BTN in assembly group 121 with 16 observed heavy atoms. | Keep the declared terminal treatment of the observed cores and the biotinate hypothesis. The reference preserves the waters and three other BTN sites. |

Confirm the target instance using assembly and group identity, the atom
map and coordinates. The indices above identify the frozen provider axis.
The six chain assessments established graph compatibility and correspondence
on the historical carrier. Template application and docking preparation
remain pending. Keep the receptor and ligand choices as model hypotheses.
[Receptor hypotheses](scientific_panel_receptor_models_2026-11-08.md#scientific-choices-and-their-limits)
· [Ligand hypotheses](scientific_panel_ligand_models_2026-11-07.md#intended-ligand-hypotheses-distinguished-from-observed-state)
· [Chain assessment](panel_chain_assessment_2026-11-25.md).

## 1 Recover the inputs and verify assembly occupancy

- Reuse the two frozen PDBs, six archived chain templates, MK1 CCD input
  and saved biotinate reference. The review verified all ten compressed and
  decoded SHA-256 values against their manifests. The local scratch directory
  for the two post-terminal-completion H5MSM files is unavailable in the
  reviewed checkout. Rebuild the derived carriers from the frozen PDBs with
  the corrected provider and record a new producer, source and output
  hashes. Use the historical maps, reports and hashes for comparison at
  their original scope.
  [Original PDB manifest](data/panel_admission_2026-11-04/manifest.json)
  · [Archived templates and BTN reference](data/panel_references_editable_2026-11-08/manifest.json)
  · [MK1 CCD manifest](data/panel_provider_receiving_2026-11-07/manifest.json).
- Start with a bounded, read-only inspection of the original 1STP and a
  derived assembly write and readback. Record the imported MolSysMT
  source and the SHA-256 of the loaded native extension. Use a composition
  containing the #667 fix and verify its behavior with
  `build.make_bioassembly`. On the verified source and assembly axes, compare
  all 4,004 assembly occupancy values with the 1,001 source values across
  the four assembly operations. The source has 71 non-unit values and
  a minimum of 0.42. Record the ordered correspondence through the operation
  order and verified atom identities. Check the target BTN copy, coordinates
  and resident occupancy again after H5MSM readback. Counts help diagnose
  a mismatch in the mapped array. Use the same checks for 1HSG. A
  case-specific 1STP problem leaves the read-only 1HSG check available.
  [MolSysMT #667](https://git.uibcdf.org/MolI/molsysmt/issues/667)
  · [Historical terminal and occupancy evidence](panel_terminal_completion_2026-11-25.md#native-readback-and-occupancy).

Use the routine `MolI_dev@3.14` editable environment with Pint nm/ps.
The first checkpoint delivers the 1STP occupancy and correspondence
receipt, plus the digest of the reopened assembly. Investigate a mismatch
at the first boundary that changes the data before proceeding to model
application.

**Exit evidence.** Two authenticated observed assemblies with each target
and its protein map resolved, or a case-specific record of the unresolved
source, provider or correspondence issue. Record the accepted assembly
paths and fingerprints for the next phase.

## 2 Apply the models and admit the preparations

1. Extract the protein on a working copy. Recheck chain identities, retained
   coordinates and the map. Use MolSysMT's recorded native terminal route for
   the two 1HSG and four 1STP `OXT` atoms. Confirm each new atom's group and
   bond, source-to-output correspondence and generated status. Retain the
   observed assembly as the reference for occupancy. In the derived
   carriers, record the provider's attribute policy at terminal and H
   generation, including any allowed loss of fields for generated atoms.
   Require reproduction of the original observed coordinates on their
   mapped axes and an explicit disposition for any missing attribute.
   [Terminal completion checkpoint](panel_terminal_completion_2026-11-25.md).
2. Use `assess_chemical_template` on each actual working chain with the
   verified map before applying its template. Check the selected fields
   afterward and compare the remaining chains to their pre-application
   snapshots. Apply the admitted MK1 and BTN reference chemistry to the
   respective mapped ligand copies. Keep the heavy-atom coordinates that
   will serve as the reference in the original receptor frame. Reopen
   the resulting native records and verify axes and preparation history.
   [Template preflight](panel_template_assessment_2026-11-25.md).
3. Prepare one receptor per case and the two ligand arms using the
   established owner operations and BindingMT preparation API. Freeze one
   molecular state and starting geometry per case. Authenticate the output
   typing, charge, H representation, torsion tree and exact PDBQT bytes
   through the preparation and export maps. Record both the full-precision
   mapped coordinates and the expected quantization at writer precision.
   For the flexible arm, record the provider-verified original bond pairs
   and verify their translation to the actual writer axis. Compare both arms
   on atom identity, geometry and chemistry before checking the declared
   torsion and serialization differences.
   [BindingMT preparation profile](preparation_profile.md)
   · [Public API](../PUBLIC_API.md).

**Exit evidence.** An admission record per case binds the archive, provenance,
source and prepared state identities, atom and structure maps, recorded
losses, preparation reports and backend exports. Record admission for each
planned arm on the admitted case. An unresolved identity or incompatible
receptor stops the case. An unsupported torsion or ligand export stops the
affected arm. Preserve the first failing stage and the affected planned rows.

## 3 Register and execute the search matrix

Use the settings of the original design in the registration. Verify the
resolved backend values and scope against the admitted input before execution.
[Original search design](scientific_panel_design_2026-11-04.md#proposed-execution-matrix).

| Dimension | Proposed registered value |
| --- | --- |
| Fixed order | 1HSG then 1STP, rigid then explicitly cut ligand, seeds in listed order, then effort in listed order |
| Seeds and effort | Seeds 7, 42, 2026. Exhaustiveness 1 and 8 |
| Matrix size | 12 planned searches per case. 24 planned searches total |
| Engine | Vina scoring with one CPU, up to nine returned poses, 3 kcal/mol energy range, `capture_backend_inputs=True` and the standard admitted preparation gate |
| Domain | One `BoxRegion.from_selection` per case from mapped observed ligand heavy-atom bounds, with 8 Å padding on each side. Review any dimension above 30 Å at admission. |
| Execution ceiling | One attempt per registered row, with the proposed 600 s wall-time limit per search |

Close the admission decisions for both cases before registering the first
search. Register all 24 planned rows, including any rows affected by a
refusal. A row key is the tuple of case, arm, seed and effort. Each record
binds the prepared digests, domain, resolved engine defaults, producer and
evaluator. Freeze the native binary, dependencies, execution envelope,
output location and resume rules. Preserve the same prepared bytes across
seed and effort rows within each arm. Save the exact submitted inputs and
native invocation from the result provenance. Record any reduced
experimental scope before search under BindingMT #8, preserving the
original candidate and row ledger. The registration also fixes readback
requirements and numerical tolerances for each artifact boundary.

Use the first eligible row in the registered order to receive the complete
capture, save and evaluate path before proceeding. With both cases and their
arms admitted this is 1HSG, rigid, seed 7, exhaustiveness 1. It consumes one
planned attempt. Assess the integrity of the workflow at this checkpoint. Use
the first registered rows of other effort levels and arms to update the timing
estimate as they are reached. Favorable and adverse measurements both enter
the ledger. Reuse the native/displaced-box observations and record-based
refusal controls where their scope applies. Declare the scope and budget
of any additional search control in advance. A defect in custody, input
mapping or provider behavior pauses the affected work. Preserve the first
row's evidence and determine whether the defect is isolated before
continuing. A dated amendment records the impact of a scientific
or execution change on the planned and attempted rows.
[Existing positive and displaced controls](installed_3ptb_execution.md)
· [Exact-input adapter control](vina_adapter_fidelity_2026-11-04.md).

The search-time ceiling is four serial hours at the proposed limit, plus
preparation, readback and evaluation. Schedule batches from the observed
timings under approved Ixtlilton turns. Use the site's unit limits, one logical
CPU, one native worker and the prescribed memory reserve. Start a row only
when the remaining turn can cover its registered ceiling and artifact
closeout. At each new turn, verify the frozen inputs, composition and
completed artifacts before continuing in ledger order. Record a timeout
or resource interruption as an attempted terminal event, including any
saved partial output. Review headroom and scope before resuming eligible
rows in an approved turn. Confirm termination before releasing the turn.
[Ixtlilton site procedure](https://git.uibcdf.org/MolI/MolI-Infraestructura/src/branch/main/operations/ixtlilton-local-ci.md#interim-manual-work-on-ixtlilton).

**Exit evidence.** The ledger accounts for every planned row and identifies
the original result, elapsed wall time, resource outcome and failure stage or
refusal wherever applicable. A row counts as attempted once execution calls
the engine. Preserve captured output when post-search saving or evaluation
fails, so that a recovery can start from the original attempt's evidence.

## 4 Evaluate and interpret the retained results

Verify the correspondence from the observed reference through the prepared
and submitted ligand axes to each returned pose. Construct detached
comparison views restricted to the same 45 MK1 or 16 BTN observed heavy
atoms in every pose and the reference. Bind each view to the digest of its
full parent result, its pose IDs and the verified atom map. The
`evaluate_redocking` selection parameter applies to the reference.
Use the verified comparison views for positional RMSD in the original
receptor frame, with alignment and symmetry correction disabled and
inclusive **RMSD ≤ 2 Å**.
[Evaluation contract](installed_3ptb_evaluation.md).

| Observation | Reported evidence and interpretation |
| --- | --- |
| First pose, top five and any returned | Retain unrounded RMSD by pose with original rank and position. Report first and minimum RMSD, returned and considered counts, and all three recovery indicators. Top-k uses the stored result order. |
| Near-reference pose occurs later in the returned set | The search returned a close pose for that row. Use the original score and order for a ranking diagnostic. |
| Completed, evaluated result without a close pose | Record observed nonrecovery. Sampling, preparation, scoring and output filtering remain candidate explanations. |
| Completed valid search with zero returned poses | Count an evaluated empty set. The three recovery indicators are false and pose RMSD is unavailable. |
| Admission refusal, interruption or invalid correspondence | Preserve the precise stage, original evidence and empty or partial outputs where supplied. Recovery is unknown for that row. |
| Available molecular plausibility evidence | Apply relevant provider-owned checks with explicit scope and their applicable positive and adverse controls. Report adverse findings and unassessed checks alongside the positional RMSD. Record a sensitivity comparison under Q3 prospectively if a justified single-factor question remains. |

Report selected and admitted cases and arms. Count planned, eligible,
attempted, completed and evaluated search rows, and report returned and
measured poses. Use the planned rows for coverage and the evaluated rows
for recovery counts, including valid empty results. Show unassessed rows
alongside those counts.
Use `summarize_redocking` when reports meet its compatibility contract.
Present per-case observations. Compare arms at fixed seed and effort.
Compare effort at fixed arm and seed. Use evaluable pairs for those
comparisons and count missing pairs.
[Q2–Q4 and decision rules](../library_audit_2026-11-04.md#scientific-growth-questions-and-decision-rules)
· [Provider plausibility inventory](molecular_plausibility_inventory_2026-11-04.md).

## 5 Reopen the evidence and close the milestone

Keep a digest manifest linking the input, model declaration, preparation and
map records, box, protocol, submitted bytes, unmodified result, evaluation and
terminal status by row. Use `audit_result` and `verify_captured_inputs`
on the saved records. Verify a known reference and a deliberate mismatch
with the applicable existing custody or mapping controls. Keep the manifest
and compact report in the devguide. Record a durable, authorized location
and digest for retained files that live outside Git. A fresh reader checks
the manifest independently and reproduces the first evaluable result per
case in ledger order under the registered comparison policy.
[Shared development data](https://git.uibcdf.org/MolI/MolI-git/src/branch/main/MOLI_GIT_GUIDE.md#shared-development-data).

For each case with an eligible mapped pose carrier, choose the first such
result in ledger order and verify its pose-to-frame bindings on a relocated
H5BDM copy. Preserve the canonical result and capture for every completed row,
including evaluated empty results. Record any unavailable molecular readback.
[Evidence policy](evidence_publication_policy.md#minimum-evidence-for-a-new-executed-question)
· [H5BDM docking contracts](../h5bdm_implementation_plan.md).

Complete the two-case scientific objective by admitting both cases, providing
evaluable evidence for each, accounting for their ordered search ledger, and
reproducing the interpretation from saved evidence in a fresh reading
process. Report every planned comparison lacking an evaluable pair within
the interpretation's limits. Keep a blocked case and its rows in the ledger.
A smaller registration requires a dated maintainer decision before its
searches. BindingMT #8 carries the panel evidence. Provider issues own
reusable molecular limitations.

Prepare the private source checkpoint after recording the evidence and scope.
Qualify the exact candidate, including the applicable Linux suite, resource
inventory and development-guide indexes. Record the selected source identity
and accepted limitations before the tag decision.
[Interim Linux validation](https://git.uibcdf.org/MolI/MolI/src/branch/main/devguide/policies/interim_linux_validation_and_conda.md)
· [Milestone and publication boundaries](../RELEASE_MILESTONES.md#a-source-tag-a-github-release-and-a-package-are-distinct-events).
