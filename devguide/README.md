# BindingMT Development Guide

The untracked material relocated from this clone is stored in
`/fast_data_2/MolI/bindingmt/local_data/clone-custody-20270101/`.
The [clone custody checkpoint](checkpoints/2027-01-01_clone_custody.md)
lists the archived material, compatibility links and verification steps.

The [1 January pause checkpoint](checkpoints/2027-01-01_water_transfer.md)
records the last completed docking controls, the registered water transfer
protocol and the exact 1IEP ligand-preparation step to resume.

For 0.6.0, follow the [current development plan](ROADMAP.md#current-operational-plan)
using the local editable suite in `MolI_dev@3.14`.
[Restrict water selection to a receptor region](../examples/binding_cases/water_recovery.md#choose-a-region-from-the-receptor).
The [two region controls](validation/data/pocket_water_2027-01-01/README.md) preserve
the original Vina experiments and measure their coverage.
[Compare paired water interventions](../examples/binding_cases/water_recovery.md)
or [reopen the evidence](validation/data/water_methods_2026-12-31/README.md). In 7U2Z the
probe recovered a distant deposited oxygen. Only the observed H/556
control recovered L7C within 2 Å. [The separate dry panel](validation/data/panel_outcomes_2026-12-31/README.md)
reconciles all 18 slots with the committed choices, including nine
unavailable searches and zero later-only recoveries.
See the [earlier controls](validation/data/docking_followup_2026-12-31/README.md)
for the artificial exchange and 24-search historical replay.
The [31 December checkpoint](validation/data/docking_workflows_2026-12-31/README.md) covers the water comparator,
mapped scaffolds, analogue controls, viewer, provenance and admission of
the next panel. [Compare saved searches](../examples/binding_cases/compare_water_docking.md)
or [measure a supplied scaffold](../examples/binding_cases/core_motion.md).
The [28 December progress estimate](checkpoints/2026-12-28_progress.md)
shows the evidence and remaining work for each part of the plan.
The [1IEP transfer check](validation/data/iep_transfer_2026-12-29/README.md)
demonstrates the eighth water objective. [Compare retained sites with
observed oxygens](../examples/binding_cases/evaluate_water_sites.md)
and [check clashes and possible bridges](../examples/binding_cases/screen_water_sites.md)
before interpreting a map label. Use the [verified PyUnitWizard source](pending_proposals/review_python_ecosystem_policy_adoption.md#pyunitwizard-minimum-on-31-december-2026)
for development. The [Recorda review](pending_proposals/recorda_review.md) describes
which decisions currently have independent records.
For docking, [choose waters to retain](../examples/binding_cases/fixed_waters.md)
with `prepare_receptor(fixed_waters=...)` and trace them through Vina.
[Compare the saved results](../examples/binding_cases/compare_fixed_waters.md)
or read [how published docking methods handle water](validation/water_docking.md).
For 1UW6, [validate external AD4 maps](../examples/binding_cases/autodock4_maps.md)
and [dock paired ligands through BindingMT](../examples/binding_cases/ad4_docking.md).
[Classify the W sites by pose](../examples/binding_cases/water_sites.md)
using the reviewed postprocessor.
You can also [dock a water probe](../examples/binding_cases/water_probe.md).
The [two checks](validation/data/autodock4_maps_2026-12-28/README.md)
share a receptor and box and use separate scoring functions.
[Summarize saved probes](../examples/binding_cases/water_probe_sites.md)
and review [two search budgets, three crystal models and paired AD4 searches](validation/data/water_probes_2026-12-28/README.md).
For the latter, [read the physical ligand and generated W sites separately](validation/data/water_probes_2026-12-28/README.md#receiving-the-hydrated-reader).
Then [compare dry and hydrated recovery by seed](../examples/binding_cases/paired_redocking.md)
against [deposited nicotine](validation/data/nct_2026-12-28/README.md).
[Test a new order on those same poses](../examples/binding_cases/reranking.md)
using the recorded Vina and Vinardo interaction scores.
The [development checks](validation/data/fixed_waters_2026-12-28/README.md)
cover dry, single-water and three-water export and the limits of raw observations.
The [binding site cookbook](../examples/binding_cases/README.md)
connects 1SUX, 7U2Z, 7QC5 and 7LA9 to the measurements below.
The [chemical reference recipe](../examples/binding_cases/chemical_state.md)
and [replay](validation/data/openplbind_chemical_references_2026-12-27/README.md) show why XR7
preparation remains open and how L7C reproduces the saved results.
The [neutral XR7 model and six receptor variants](validation/data/openplbind_xr7_model_2026-12-27/README.md)
show how a binding site can retain all 115 contacts despite local
overlaps. [Inspect the affected atoms](../examples/binding_cases/xr7_model.md).
The [Leu164 comparison](validation/data/openplbind_7la9_leu164_2026-12-27/README.md)
retains every contact and separates the changes to reconstructed
atoms from [two replaced observations](../examples/binding_cases/leu164.md).
The [7LA9 dimer](validation/data/openplbind_7la9_2026-12-27/README.md)
keeps both receptor chains and records the solvent contacts separately.
The [solvent recipe](../examples/binding_cases/solvent.md) reads
[the three dimers](validation/data/openplbind_7la9_solvent_2026-12-28/README.md) from Git and shows
which waters lie near both Tyr97 and XR7.
The [7QC5 tetramer](validation/data/openplbind_7qc5_2026-12-27/README.md)
shows which AQI orientations share a site and how to replay the
contact comparison under alternative protein coordinates.

The [7U2Z review](validation/data/openplbind_7u2z_review_2026-12-27/README.md)
explains where the closest dry pose differs from the reference and
what the deposited water positions can test.
The [three-water check](validation/data/openplbind_7u2z_shell_2026-12-27/README.md)
links the verified receptor files. [Replay the four seed pairs](validation/data/openplbind_7u2z_pairs_2026-12-27/README.md)
to inspect all 34 poses and compare their observed contacts without
running a new search. The [rank-one review](validation/data/openplbind_7u2z_contacts_2026-12-27/README.md)
identifies all 45 pairs and their distances in the eight first poses.
The [1SUX comparison](archive/compare_reported_binding_sites.md)
preserves both residue lists. Its [contact rules](validation/data/site_1sux_rules_2026-12-27/README.md)
account for the difference at A Phe75 on the same coordinates.

The [private 0.5.0 source tag](releases/0.5.0.md) points to
`e4bba9a4`. Its [offline verification](validation/data/source_0_5_0_2026-12-27/README.md)
covers the full Linux Python 3.14 run and the installed wheel.

On Forgejo `main`, [run or replay a local interface search](validation/data/interface_search_2026-12-27/README.md).
[BindingMT #119](https://git.uibcdf.org/MolI/bindingmt/issues/119) now
covers the ten reference dimers and separate controls for missing
interfaces and missing matches. Keep the [earlier TIMs replay](validation/data/interface_search_2026-12-15/README.md#check-extraction-evidence)
with its original executable identity.

Keep the [prior review](releases/0.5.0_private_review.md) and its
[two receipts](validation/data/candidate_2026-12-27/README.md#verify-the-receipts)
with `b12b1c07`.
The [decision table](checkpoints/2026-12-26_candidate_review.md#what-to-resume)
also tracks the L99A and redocking studies.
The [earlier viewer wheels](checkpoints/2026-12-26_candidate_review.md#private-viewer-wheels)
track the first-display regression and its correction before integration.
Use the [shared results](checkpoints/2026-12-26_candidate_review.md#reopen-the-shared-results)
to replay the Sabueso review, L99A convergence and independent 7U2Z miss.
For L99A, [verify the projected starts](validation/data/free_energy_solvent_2026-12-26/README.md#verify-and-replay-the-starts)
before reviewing the [proposed cost pilot](mm_gbsa_openmm_study.md#paired-cost-pilot).
For audits of the 0.4.0 panel, the [shared producer
history](shared_development_data.md#recovering-the-040-panel-producers)
replaces the retired local branch.

Use the [original installed pair](validation/data/candidate_2026-12-26/README.md#rebuild-the-local-installation)
to reproduce the baseline. The [MolSysViewer View checkpoint](checkpoints/2026-12-25_view.md)
records the earlier source pair, view reuse and the 3PTB filter check.

The [December 14 candidate review](checkpoints/2026-12-14_candidate_review.md)
records the previous source, TIMs findings and proposed L99A study.
The [MM/GBSA review](mm_gbsa_openmm_study.md) compares implementations,
reports the grouped-query experiment and sets out the 181L/187L pilot.
Use the [live evaluator guide](validation/data/free_energy_execution_2026-12-14/README.md)
for Reference, CUDA double, 0.3 records and the verified crystal inventory.
The [partner and polar control](validation/data/free_energy_execution_2026-12-14/README.md#receiving-mapped-partners-and-polar-obc2)
shows how to validate two projections and separate the GB and ACE terms.
The [181L and 187L preparations](validation/data/free_energy_parents_2026-12-14/README.md)
start from the crystals and verify the two dry parents, their maps and
four inherited partners. The [terminal comparison](validation/data/free_energy_tail_2026-12-14/README.md)
adds the deposited sequence models and a verified hydrogen-only relaxation
for both lengths. The [static comparison](validation/data/free_energy_static_2026-12-15/README.md)
reports all four relaxations and the matched sander and Reference checks.
Both [initial periodic models](validation/data/free_energy_solvated_2026-12-15/README.md)
preserve the dry solute. See the [checks before solvent dynamics](mm_gbsa_openmm_study.md#before-starting-solvent-dynamics).
The [TcTIM walkthrough](../examples/interface_energy_contributions.md)
shows how to inspect signed residue-pair contributions.
See the [December 11 audit](checkpoints/2026-12-11_audit.md) for earlier priorities.
TIMs reproduced the [two public interface routes](checkpoints/2026-12-11_praxis_interfaces.md).
For changes on the original contacting residues, use the
[1TCD comparison and saved report](checkpoints/2026-12-11_interface_changes.md#retained-report).
The [1TCD series notebook](../examples/1tcd_interface_ensemble.ipynb)
uses an archived proposal set. See the [original reports](checkpoints/2026-12-11_interface_ensemble.md#retained-evidence)
and the [sampling controls at 0ce915fd](checkpoints/2026-12-11_burial_sampling.md#retained-evidence).

## Start here

The [pilot handoff](checkpoints/2026-12-05_pilot_handoff.md) records the
December 5 closeout and the move to working from a real case.
The [machine handoff](MACHINE_HANDOFF.md) records the earlier evidence and
the shared development environment.
Use the [0.5.0 plan](releases/0.5.0_plan.md) for the functional milestones
and the [document map](DOCUMENT_MAP.md#start-and-resume-development) for
the owning contracts and evidence. Development uses `MolI_dev@3.14`
and private Forgejo.

Use the [shared data guide](shared_development_data.md) to find and verify
the retained benchmarks and saved results on Ixtlilton.
The [worked cases](../examples/README.md) index the runnable routes, measured
samples and benchmarks and their automated checks.

## Source milestone — 2026-11-24

The [0.2.0 milestone record](releases/0.2.0_candidate.md) links the agreed
BindingSite and BindingInterface closeout obligations, the preliminary native
workflow evidence and the later exact-candidate qualification.

## Footprint-to-BindingSite qualification — 2026-11-23

Development resumed in `MolI_dev@3.14`. The experimental footprint-to-Site
workflow passes the pending local checks: 447 native application cases with
pm/fs, 63 SDK-staged cases per unit policy, 18 cold reads, and both public
example snippets under both policies. See the [current checkpoint](checkpoints/2026-11-23_footprint_site.md)
for the current binary, isolated quantity backend and validation evidence.
Both implementation plans retain their independent owner and adoption gates.

The [Site 0.5 lineage checkpoint](checkpoints/2026-11-23_site_origin_lineage.md)
qualifies rejection of known footprint and interface identities in Site
revisions and annotations. Resume owner receiving when the exact input and
its owner's disposition are available.

The [GitHub recovery continuations](checkpoints/2026-11-23_github_recovery_followups.md)
link the verified extended archive and the live issues for #111, #112 and
the related owner requests.

## Old checkout retired — 2026-11-20

The maintainer has authorized and completed removal of `~/repos@uibcdf/bindingmt`.
The [retirement checkpoint](checkpoints/2026-11-20_retired_checkout.md) supersedes
earlier retain-old-source directions. Required data and referenced Git history
remain here; `MolI_dev@3.14` continues to work. GitHub remains prohibited.
Historical receipts keep their original paths.

## Historical maintainer pause — 2026-11-20

The [pause checkpoint](checkpoints/2026-11-20_pause.md) records that pause and
its four-point closeout ledger. The Forgejo recovery and current
`MolI_dev@3.14` environment are retained; the reviewed old-cache cleanup is
complete. The maintainer subsequently resumed work in private Forgejo.
Versioned work is synchronized to private Forgejo at closeout. Raw
auxiliaries and the locally excluded human migration payload remain outside Git.
The older dated next actions below are historical.

## Current checkpoint: internal work in Forgejo — 2026-11-19

The maintainer resumes this workspace through private Forgejo while the LMMV
GitHub suspension continues. Read the [continuity checkpoint](checkpoints/2026-11-19_forgejo_continuity.md)
first. **Use Forgejo only; do not contact GitHub.** It supersedes the earlier
all-origin pause for authorized internal work and preserves the original pause
receipts as historical evidence.

The recovery combines original local commit `916e3c5` with the three existing
Forgejo commits through `b2bf853`, retaining policy 1.6.0, issue correspondence
and scientific producer identities. The maintainer-selected environment is
**`MolI_dev@3.14`** (Python 3.14.10); neutral-directory imports resolve BindingMT
and the checked siblings to `repos@MolI`. No installation or native rebuild is
needed. Ignored development custody and the original migration payload are
received separately from Git. The [internal recovery issue](https://git.uibcdf.org/MolI/bindingmt/issues/40)
owns this handoff; inaccessible historical #111/#112/#50 remain unrecovered.

The footprint-to-Site implementation is retained, with final qualification
still incomplete. Previous 347/347/447 results retain their original source,
environment and unit scope; they are not fresh results in the new environment.
Next finish its pending finite receiving before claiming either full plan
complete. Historical next actions below do not override this checkpoint.

[Issue tracking](ISSUE_TRACKING.md) records the internal tracker,
GitHub issue mappings and recovery status.

## Policy 1.6.0 source review completed — 2026-11-17

[#121's archived review](archive/latest_policy_1_6_0.md) receives both actual
Python policy callers at immutable 1.6.0, preserving #119's completed 1.5.12
history and every scientific/installed/publication SDK pin. Official selected
checking confirms the seven canonical relationships unchanged. The frozen
checker goes from LATEST_POLICY to no findings; all 11 existing administrative
tests, Ruff, indexes, exact 70 runtime / 688 support resources and the example recipe
contract pass. The existing guard now verifies both callers; independent pin
reversions fail it. [Exact local receipt](validation/policy_1_6_0_receiving_20261117.json).

The bounded resource profile uses one inherited CPU/nice 10/native threads 1,
estimated 1 GiB RAM / 256 MiB scratch, per-process AS 2 GiB / CPU 45 s and monitored
owned-session wall 180 s / 13 GiB available reserve. Observations and per-process
controls do not establish reservations or aggregate RAM/admission protection.
No shared-prefix install, scientific/native/browser campaign or owner scratch
cleanup is selected. Preserve existing #50 custody and review dates.

Use the maintainer-authorized `[skip ci]` push; hosted/source/scientific/installed/
public evidence remains with #30/#47 and their agreed checkpoints. No manual CI
is dispatched and skipped CI is not passing evidence. The containing commit and
fresh committed-export results are returned to #121 and central #201/#197.
Next resume the first ready finite owner case under the existing site/interface
plans; this administrative review does not complete those plans or broaden gates.

## Current checkpoint: maintainer pause — 2026-11-15

**Development is paused; this checkpoint is local only and unpublished.** Read
the [resumption checkpoint](checkpoints/2026-11-15_github_suspension.md) first.
The maintainer reports a GitHub account suspension: do not contact origin or
GitHub, retry credentials, publish changes or resume calculations until an
explicit resumption instruction. Older dated next actions below are historical.

The unfinished [contact-footprint interpretation](binding_site_footprint_interpretation.md)
is preserved with experimental Site 0.5, exact source/input identities and frozen
evidence. Current source controls pass **347 cases per normal/pm-fs policy** and
**447 native application cases with ordinary units**. Final pm/fs applications,
current SDK-staged support, final cold reading and literal examples remain
pending. Neither complete #111/#112 plan is finished. The checkpoint records the
environment, retained failed attempts, custody and ordered restart actions;
remote issue synchronization/CI remains deferred.

### Original H5MSM default IO received — 2026-11-15

[The finite #73/#256 report](validation/h5msm_default_client_receiving_2026-11-15.md)
now receives default native write and whole-file migration of the three original
complete/projected/merged 0.6 fixtures, with `format_version` omitted. **All twelve
requested policy/source/route operations pass**, ordinary and pm/fs; all targets
are actual 1.0, reopened full typed snapshots equal the original oracles, migration
roots preserve all original metadata and input hashes stay unchanged. The earlier
explicit-version P5/P6 acceptances are retained, not substituted or repeated.

Actual MolSysMT source remains `6deb0200`, mapped ABI3 `2dbcf13d`; requested
`08442cb14` is fetched/compared, with only two unrelated mmCIF package changes and
unchanged H5/native/Rust inputs. Exact source/byte identities and the separate
stale generated build stamp stay explicit. No merge, shared install or rebuild.
The 76-member primary archive and 16-member independent-reader/origin companion
preserve producer/input/output bytes and full receipts. Independent stored reading
passes without MolSysMT/quantity/molecular replay. Serial CPU-one cells preserve
the monitored 13 GiB reserve; no failure or new resource interruption occurs.

The [immutable report/commit is published in #73](https://github.com/uibcdf/bindingmt/issues/73#issuecomment-6906085364).
Next MolSysMT reviews this exact receipt for its provider acceptance.
The broader scientific/preparation pause, final MolSysMT/MolSysViewer pair,
installed/public/platform/hosted gates retain their separate scope. No docking,
minimization, new campaign/model/package/tag/release or manual CI is launched.
BindingSite/Interface's preceding T0/T1 milestone and outstanding owner inputs
remain unchanged. Raw #50 custody: `.molsyssuite/h5msm-default-client-20261115/`,
review **2026-11-22**.


### Optional saved-interface receiving — 2026-11-15

[The T0/T1 source contract](binding_interface_topomt_receiving.md) delivers
original TopoMT PISA intake and independent reported-contact footprints through
actual public owner/MolSysMT calls. Positive/zero/failed/unknown evidence,
attribution, quantities, both participant arrays, group witnesses and historical
source checks survive save/read. New experimental Interface 0.6 and Footprint 0.2
keep earlier profiles intact. The [copyable example](../examples/preserved_interface/README.md)
shows the user route. The maintainer's request to finish both plans reactivates
this already agreed branch; the earlier native-first deferral remains historical.

**467 complete affected cases pass per normal/pm-fs policy; 118 new owner/core
cases pass per policy with official SDK-staged inputs.** A fresh blocked-owner/asset/molecular/network reader passes 24 reads of
eight actual frozen records across Pint/nm-ps, Pint/pm-fs and unyt/pm-fs. Exact
original inputs, new native-copy producer and actual portable-record producer
retain separate immutable manifests. Serial CPU-one monitored cells preserve a
13 GiB available reserve and have no new interruption. Earlier failed setup,
source-fingerprint and admission attempts are retained, not counted as passes.

Interface M2's finite source receiving is delivered alongside M1/MN1/MN2 and the
bounded ionic/H-R2 slices. **Neither entire plan is complete.** Site T0 still
needs TopoMT #199's four finite owner dispositions; regional H needs
PharmacophoreMT #226's input/policy; Site P and Interface P1/P2/P3 need PeptideMT
#60's real cases/export seams. Ionic/unyt #156 and malformed QuantityRecord #158
remain PyUnitWizard-owned; MolSysSuite #195 owns shared disposition and the new
optional dependency-graph notice. Next receive those actual owner inputs, without
fabricated consumer payloads or a second local molecular implementation.

No shared install, sibling edit, build, tag/package/release or hosted/manual CI.
The `0.1.0` tag remains unchanged; #30/#47 keep exact-candidate installed/public/
platform/hosted evidence. Raw #50 custody:
`.molsyssuite/complete-site-interface-20261115/`, review **2026-11-22**.


### Latest-policy source receiving — 2026-11-15

[#119's reviewed adoption](archive/latest_policy_adoption.md) updates the remaining
current-source policy job from policy-v1.5.4 to the freshly verified immutable
policy-v1.5.12 target. Both actual callers are now current. The official owner
synchronizer receives the common guide (SHA-256 `2e13d565…`); root/local
instructions and independently qualified SDK/scientific/installed pins stay
unchanged. Historical executions retain their original contracts.

The official selected inventory passes, live-source conformance has no findings,
20 existing administrative controls and six workspace/fresh-export gates pass.
This is source/governance receiving, not a new scientific, installed, public or
hosted policy execution. #30 retains exact-candidate hosted evidence; `[skip ci]`
and no automatic manual CI remain the authorized route. Raw #50 custody:
`.molsyssuite/latest-policy-119-20261115/`, review 2026-11-22; task-owned central
checkout/workspace retire after public verification, with no new interruption.

BindingSite M1/M2 and Interface M1/MN1/MN2 are source-delivered in their admitted
profiles. Site M3 and Interface consumer closeout remain pending owner inputs.
At that earlier checkpoint Interface PISA receiving was deferred; the later
T0/T1 delivery above records its reactivation. Neither complete plan is closed.
Next receive the first ready finite T/H/P case and retain
PyUnitWizard #156/#158's separate limitations.

### Saved contact-option admission corrected — 2026-11-15

[#120](archive/contact_record_options.md) now checks both saved contact operation
option objects before inspecting their fields. Public Interface and independent
Footprint readers give the existing structured error for malformed options,
preserving valid history and original resource/process failures. No scientific
value, schema, signature, helper/data/dependency or native asset changes.

**268 complete affected cases pass per normal/pm-fs policy**, including the
172 new controls; the unchanged-runtime baseline has 48 failures/124 passes.
The same 172 controls pass with official SDK-staged inputs and retired support
resources. Reporting/origin and six workspace/fresh-export checks pass. Cells
remain serial/CPU-one with a monitored 13 GiB reserve and no new interruption.
Raw #50 custody: `.molsyssuite/record-admission-112-20261115/`, review 2026-11-22.

[PyUnitWizard #158](https://github.com/uibcdf/pyunitwizard/issues/158) owns the
separate malformed quantity-metadata diagnostic, without a consumer codec.
T/H/P cases remain unreceived; next receive the first ready case. New central
policy receiving is separately tracked in #119/MolSysSuite #201. No install,
build, tag/package/release or manual remote CI; skipped CI is not a pass.

### Runnable Site/interface workflow — 2026-11-15

[The copyable walkthrough](../examples/site_interface/README.md) now connects
captured BindingSite membership, its resolved region, actual native MolSysMT
contacts/burial, the observed footprint and saved-history reading. Three frozen
structures distinguish a state-driven region change from completed-zero
observations on the same region. Existing APIs and scientific definitions stay
unchanged; these experimental source capabilities postdate the `0.1.0` tag.

[#118's delivery record](archive/site_interface_walkthrough.md) retains exact
source/input/provider/native identities. **17 source cases and the same 17
SDK-staged support cases pass**, including Pint/pm-fs/unyt, copied CLI, positive
and empty cold reading, captured-scope refusal and calculation/save failures.
Support trees/imports retire; this is not installed/public/full-suite evidence.
Six workspace/fresh committed-export checks, reporting guards and import-origin
checks pass. Serial monitored cells have no new resource interruption; original
heavy holds remain unretried. Raw #50 custody is
`.molsyssuite/site-interface-walkthrough-20261115/`, review 2026-11-22.

Next review the example's user experience and receive the first ready finite
T/H/P owner case. #111/#112/#30 and TopoMT #199, PharmacophoreMT #226 and PeptideMT
#60 retain their own scope/status. No provider update, tag/package/release or
manual remote CI; skipped CI is not a pass.

### Interface participant frame/state correction — 2026-11-15

[#117's source correction](archive/interface_participant_selection_scope.md) now
forwards the chosen frame and its associated state to MolSysMT when resolving
contact, burial and ionic participants. Chemical/spatial selectors cannot silently
use reference-state or all-frame defaults. Unknown associations refuse before
required calculation; original provider/control failures retain identity.

The old runtime has 28 failures/6 passes on 34 new controls; **138 affected cases
pass per normal/pm-fs policy** after correction. Actual selected-frame results,
Pint/unyt saved readback and annotation composition pass. Six real saved files
also read cold with molecular queries blocked. No new resource interruption
occurs; earlier heavy holds remain unretried. Exact source/assets/providers/native
2dbcf13d and original receipts retain their separate identities.

This advances #112's existing native profile while T/H/P owner inputs remain
pending. It adds no schema, public signature, molecular fallback or method.
Six workspace/fresh committed-export checks pass, export retired; #50 receipts
are in `.molsyssuite/interface-selection-context-112-20261115/`, review 2026-11-22.
No provider install/build, new tag/package or manual remote CI; skipped CI is not
a pass. Existing scientific records are not silently repaired or recalculated.

### Finite owner inputs and current work order — 2026-11-15

[The owner-input checkpoint](binding_site_owner_receiving.md) now records the
precise H request in PharmacophoreMT #226 and the supplied/absent BindingSite P
clarification in PeptideMT #60. TopoMT #199 still owns the four T dispositions.
These are published requests, not received inputs or implemented interoperability.

[Plan section 16](binding_site_implementation_plan.md#16-next-actionable-checkpoint)
and the status matrix now distinguish delivered C1/C2/M1/M2 from pending T/H/P/
shared adoption; old instructions to implement already-delivered operations are
replaced. Interface H0/H1 and P1/P2/P3 retain their different scopes. Next receive
whichever finite owner case becomes ready, admit its profile and qualify its
actual public route. One unavailable branch does not block another ready one.

Documentation/coordination only: no runtime/tests/schema/dependency changes,
scientific execution, new tag/package or manual remote CI. Prior 368/1191-case
populations keep their original sources. Six workspace/fresh committed-export
checks pass; export retired. Source/resource/inventory/publication receipts keep
#50 custody in `.molsyssuite/site-owner-handoffs-111-20261115/`, review 2026-11-22.

### Native-only input admission corrected — 2026-11-15

[The admission correction and exact evidence](binding_site_application.md#native-only-admission-correction--2026-11-15)
now reject foreign objects/formats before discovery on native-only selection,
region source/target and original/normalized member-box export. Declared geometry
already uses the same public MolSys class gate. General DockingProblem format
normalization and all owner molecular operations retain their contracts.

**368 complete affected cases pass per normal/pm-fs policy**, including 36 new
controls; the original-source negative probe has 24 failures/12 passes. This is
new focused evidence, not a rerun of the preceding 1191-case population. Sources,
frozen inputs and actual native 2dbcf13d stay fixed; no new resource interruption
occurs. Six workspace/fresh committed-export checks pass. Raw attempts and exact
receipts retain #50 custody in `.molsyssuite/native-site-admission-111-20261115/`,
review 2026-11-22. No provider merge/install/build, tag or manual remote CI.

TopoMT #199 and PeptideMT #60 still await owner replies. Next receive the finite
TopoMT agreement before T0; other H/P/shared/consumer and broader delivery gates
remain pending. No original engine or scientific-method execution is claimed.

### Declared sphere/box native placement — 2026-11-15

[The admitted and delivered profile](binding_site_geometry_application.md) now
applies original-frame spheres and axis-aligned boxes through public
`to_search_domain(..., frame_id=...)`. Frame association is an explicit caller
precondition, not inferred alignment. Capture/check the whole selected native
source frame and actual normalized receptor, preserving source 2/local 0 and
state/subset maps. Final owner-written PDBQT positions and the rounded engine
box are checked before Vina's constructor; receptor containment is not required.

**1191 selected cases pass per normal/pm-fs policy**, including 73 added
application controls. The application module is qualified in disjoint 63/70-case
selectors after one preserved RSS interruption; no interrupted progress is a
pass and resource limits stay unchanged. Eight separate same-problem staged-
payload/empty-result controls and fresh Pint/unyt source-free readers pass.
The actual previous reader refuses the new recipe; temporary exports retire.
This is bounded source/control evidence, not native docking, complete placement,
shared/consumer adoption or broader full-suite/installed/public/platform gates.

The first prepared-frame profile requires all normalized original atoms to
survive directly with unchanged positions; generated atoms remain explicitly
mapped. Source edits require explicit placement recapture; saved shapes/history
stay readable. Independent targets/transforms, oriented geometry, partial frame
retention, ensembles and stronger findings remain unsupported. Next receive
TopoMT #199 before T0; PeptideMT #60 retains its separate handoff.

Five provider heads/native 2dbcf13d bytes stay unchanged. Exact source/XML/input/
resource/reader/publication receipts retain #50 custody under
`.molsyssuite/geometry-placement-111-20261115/`, review 2026-11-22. Six workspace/
fresh committed-export checks pass. No new tag/package, provider edit/install/
build or manual remote CI; original heavy holds remain unretried.

### Public TopoMT saved-reader readiness — 2026-11-15

[The exact saved candidate](binding_site_topomt_receiving.md#executed-public-reader-readiness--2026-11-15)
now passes actual public load/save/recover and changed-context refusal under
nm/ps and pm/fs. Original identities, rich fields, geometry/quantities and input
bytes survive. The first record has 84 `pocket_residue_atoms`, distinct from
32 sphere-defining lining points and 44 alpha spheres. Historical absent
attribution stays explicit; no original engine is imported or executed.

[TopoMT #199](https://github.com/uibcdf/topomt/issues/199) now owns the finite
input/view/attribution admission request, published with explicit maintainer
authorization and cross-linked to #111. The adapter and complete T0/T1 workflow
remain unimplemented; next receive those owner dispositions and admit T0.
This source-reader readiness is independent of wider shared/consumer adoption.

Final reader source is TopoMT c83ab219 (runtime unchanged from c972b13d), with
MolSysMT 6deb0200 and unchanged actual native 2dbcf13d. Every final source/input
snapshot is stable. Serial CPU6/nice10/one worker, monitored 13GiB reserve and
bounded CPU/RSS/AS/wall checks have no resource interruption; original temporary
files retire. Six workspace/fresh committed-export checks pass. Raw programs,
source/resource/reader/publication receipts retain #50 custody under
`.molsyssuite/topomt-case-111-20261115/`, review 2026-11-22. Prior 1118-case
receiving and old heavy holds retain their exact scopes. No new tag/package,
provider edit/install/build, native calculation or manual remote CI is performed.

### MolSysMT selection resource errors received — 2026-11-14

[The exact-source client receiving](binding_site_selection.md#provider-resource-correction-received--2026-11-14)
now qualifies original MemoryError/OS ENOMEM identity through actual public
`BindingSite.from_selection`, including evaluator failures on initial capture
and consistency recheck, inventory/one structure and atom/group output. Ordinary
parser errors retain owner diagnostics and causes; process controls retain
identity. No cause-unwrapping workaround or selector is added.

The authorized clean MolSysMT update is exactly `6deb0200cd7e384128eded46caaf751a57e65bc6`;
its only runtime delta is the public selection handler. Existing native 2dbcf13d
bytes and all other runtime providers remain unchanged. The same 129-case module
has 20 failures/109 passes on the original source and **129 passes per policy**
after receiving. The complete selected consumer population is **1118 passing
cases per normal/pm-fs policy**. Fresh-process saved-history replay and actual
import/native origins are received separately; no native build or install occurs.

The earlier expression resource-identity gap is received for this bounded
composition. T0/T1 remains unimplemented: [the proposed exact TopoMT case](binding_site_topomt_receiving.md)
now identifies an existing source/bundle and requests owner admission of its
record, maps and intended enclosure. No TopoMT execution or adoption is claimed.
Next agree that finite input/profile, then implement T0. Broader shared/consumer,
full-suite/installed/public/platform/native-engine/final-pair gates and old heavy
holds remain separate. Exact source/XML/resource/replay/candidate/publication
receipts retain #50 custody in `.molsyssuite/selection-resource-756-20261114/`,
review 2026-11-21. No new tag/package or manual remote CI; skipped CI is not a pass.

### Native C2 application and final-payload checks — 2026-11-14

`BindingSite.to_search_domain(..., method="enclosing_box", padding=...)` now
applies complete native atom/group membership as a Cartesian search box.
[The delivered profile](binding_site_application.md) preserves the full Site/C1
projection, bounds, quantities and an exact position witness. DockingProblem
records source/local frame and support correspondence; original source 2 becomes
normalized structure 0. Numerical export rechecks original and actual normalized
inputs. Vina staging additionally checks preparation/writer maps, retained support
and actual PDBQT bytes inside the actual rounded engine box, before constructing
the engine. A historical read grants no live placement or binding finding.

**1070 complete selected cases pass per normal/pm-fs policy**, including 60 new
application controls and 164 existing box/protocol cases. Actual saved history
passes fresh-process Pint/unyt reading; the actual previous decoder refuses the
new recipe. Native writer/reader operations and software engine sentinels are
exercised; no native docking or scientific preparation-method accuracy is run.
The 120-second interrupted attempt is preserved, not counted. After resource
review, final complete cells use one less-contended CPU6/nice10/one worker with
CPU45/wall180, RSS512MiB/AS2GiB and monitored 13GiB reserve. Earlier native498/
evaluator holds remain unretried. Source/frozen inputs/providers/native bytes
stay unchanged across the final populations.

This receives a bounded native C2/M2 source/control profile. Placed saved
sphere/box views, richer addressed/ensemble/stronger finding assurance, T/H/P/
shared/consumer/full-suite/installed/public/platform/native-engine/final-pair
acceptance retain their gates. Next obtain the offered exact saved TopoMT input
before T0/T1 adapter work; receive MolSysMT #756 when its correction is available.
Raw source/XML/resource/reader/gate/export/publication receipts retain #50 custody
in `.molsyssuite/site-application-111-20261114/`, review 2026-11-21. No new tag,
package, install/build or manual remote CI; skipped CI is not a remote pass.

### Native selection snapshots delivered — 2026-11-14

`BindingSite.from_selection` now delegates inventory/one-structure atom/group
selection to MolSysMT and returns fixed experimental Site 0.4 membership.
[The delivered selection profile](binding_site_selection.md) retains the query,
effective source/state scope and owner provenance, with typed historical replay
and captured state/count checks in `resolve_region`. Inventory omits Structures
entirely; spatial queries need one explicit occurrence and a bounded pair square.
No predicate is rerun by saved-record reading or subsequent region projection.

**846 complete selected cases pass per normal/pm-fs policy**, including 81
selection cases. Actual saved Site/region JSON also receives fresh-process
Pint/unyt admission. [MolSysMT #756](https://github.com/uibcdf/molsysmt/issues/756)
owns a reproduced resource-error reclassification in expression selection;
end-to-end original error identity is pending, rather than locally unwrapped.
Normal selection works; this is a bounded C1 slice, not full plan acceptance.

Next receive #756 when corrected and admit the public C2 placement/assurance
profile. Richer addressed/ensemble, T/H/P/shared/consumer/full-suite/installed/
public/platform/final-pair gates remain pending. Keep earlier heavy holds intact.
Exact source/XML/resource/probe/replay/gate/export/publication receipts retain
#50 custody in `.molsyssuite/site-selection-111-20261114/`, review 2026-11-21.
No tag/package/install/build/manual remote CI is performed; skipped CI is missing
remote evidence. Dated earlier checkpoints retain their original populations.

### Public native BindingSite region projection — 2026-11-14

`BindingSite.resolve_region` now projects native source atom/group membership
through public MolSysMT operations. [The delivered C1 profile](binding_site_region.md)
records original/target axes, explicit group expansion, state/occurrence relations,
known omissions/generated atoms and detached experimental 0.1 result replay.
`BindingSite.region_from_dict(..., experimental=True)` verifies saved relationships
without molecular queries. Counts/maps do not authenticate a source or binding.

**765 complete selected tests pass per normal/pm-fs policy**, including 70 new
public-operation controls and 195 existing site tests. Actual saved JSON also
passes fresh-process Pint/unyt replay. Source/native bytes remain pinned to the
preceding #746 receiving; fetched provider advances are not merged. No resource
interruption occurs. Earlier native498/evaluator holds stay unqualified.

Next implement C1's explicit `from_selection` route through MolSysMT, keeping
inventory, spatial/state-dependent selection and retained declaration semantics
separate. Public C2/M2, T/H/P/shared/consumer and broader installed/public/platform
gates remain pending; #111 stays active. Exact source/XML/resource/replay/gate/
export/publication receipts retain #50 custody in
`.molsyssuite/site-region-111-20261114/`, review 2026-11-21. No new tag/package or
manual remote CI is dispatched. The dated checkpoints below retain their original
scope; their historical next actions are superseded by this paragraph.

### Finite C1 facts received in the client environment — 2026-11-14

[MolSysMT #746's finite offer](binding_site_molecular_contract_receiving.md) now
passes its actual client-environment receiving. The authorized clean development
checkout was fast-forwarded to **27ba3d4c8d63a6a40a2d77f0190309ff15f4deef**.
The existing native file stays unchanged at its recorded 2dbcf13d SHA-256;
no installation, source build or native replacement was needed for these controls.
Both complete owner modules pass: **18 membership/map/state/H5MSM cases** and
**18 native/H5MSM selection-bounds cases**. Their exact published assertions,
actual package origins and before/after source/native bytes are retained.

The complete lower-resource **500 BindingMT software cases pass per policy**,
normal and pm/fs, again on the updated provider source. These are distinct
receiving populations, not independent full suites or a rewrite of #116's
original-source evidence. The source/native operations exercised are received;
public C1 implementation/qualification and C2/M2 remain pending. Next implement
`resolve_region` with original/target axes, explicit group expansion, occurrence/
state relations, coverage and the declared source/check-use preconditions.

This new task has no resource interruption and peak group RSS below 301 MiB,
serial CPU0/nice10/one worker with monitored 13 GiB reserve and 512 MiB threshold.
The broader 498-case native problem interruption and earlier evaluator hold stay
preserved and are not retried or replaced. #111 remains active; T/H/P/shared/
consumer/full-suite/installed/public/platform/final-pair receiving keep their
scope. Exact source/frozen-guard/XML/resource/gate/export/publication receipts
retain #50 custody in `.molsyssuite/site-molecular-owner-746-20261114/`, review
2026-11-21. No new tag/package or manual remote CI is dispatched.

### ENOMEM correction and reviewed C1 owner offer — 2026-11-14

[#116](archive/molecular_input_os_resource_error.md) now preserves the original
OS ENOMEM object through molecular input normalization. Other OS/input failures
retain field-local diagnostics and causes. The runtime delta is one errno import
and one conditional bare raise; source/selection/state/value behavior is unchanged.
135 new controls cover three public routes and nine stages: the original runtime
has 27 failures/263 passes in the 290-case resource module. Final smaller complete
selections pass **500 cases per policy**, normal and pm/fs (463 software plus 37
arguments). The broader 498-case native problem selection was RSS-interrupted,
remains unqualified under #30 and is not automatically restarted. Earlier
scientific/evaluator holds and original fixtures/producers remain intact.

[MolSysMT #746](https://github.com/uibcdf/molsysmt/issues/746#issuecomment-6871608700)
is resolved by its finite owner disposition, including the #750 bounds fix.
[BindingMT's review](binding_site_molecular_contract_receiving.md) records exact
source/guard/receipt identities, entry-aligned groups, extraction ordering,
atom maps, structure-occurrence relations, effective states and caller guarantees.
The provider review is complete; actual client source/native receiving and C1
implementation remain pending. Next receive the updated development combination
with a small registered profile, then implement the public native region result.
M1/internal C2 remain delivered within their prior scope; public C2/M2 and
T/H/P/shared/consumer/installed/public/platform/hosted evidence remain separate.
Task receipts keep #50 custody in
`.molsyssuite/molecular-input-enomem-116-20261114/`, review 2026-11-21.
No prefix install, native rebuild, new tag/package or manual remote CI is made
by this source correction. The 0.1.0 tag and prior evidence are preserved.

### BindingSite offline C2 geometry receiving — 2026-11-13

[#111](pending_proposals/binding_site_public_contract.md) now implements the
[internal domain-geometry substep](binding_site_domain_geometry.md): sphere
enclosure and axis-aligned box derivation with explicit scalar padding, complete
original site/claim references, sealed physical outputs and honest loss/assurance
states. Existing BoxRegion records preserve this experimental local recipe;
backend export refuses while placement is not assessed. No public
`to_search_domain` stub or molecular-placement success is advertised.

**557 complete selected cases pass per policy**, normal and pm/fs (520 core plus
37 arguments), including 62 new controls and the complete existing 22-case domain
module. Eighteen original/sorted files read cold under unyt/pm-fs without molecular
operations, optional engines or new originating uses. The actual previous reader
refuses new recipes. Seven support entries preserve five original 0.3 outputs
and their exact producer/source manifest. No new resource interruption occurs.

M1 stays source-received for its admitted static profiles; this internal slice
is not M2. Next fix [#116](archive/molecular_input_os_resource_error.md)'s
separately reproduced ENOMEM wrapper, receive MolSysMT #746's finite C1 facts,
and qualify the public C2 placement/assurance and normalized-input check/use
profile. PeptideMT #60 still awaits inputs. #111/#112 remain active; prior #30
holds and installed/public/platform/hosted/consumer acceptance retain their scope.
Task receipts keep #50 custody in
`.molsyssuite/site-domain-geometry-111-20261113/`, review 2026-11-14.
The immutable 0.1.0 tag, shared prefix/native binary and original scientific
inputs/producers are unchanged.

### BindingSite geometry and static data-core checkpoint — 2026-11-13

[#111](pending_proposals/binding_site_public_contract.md) now adds public
`BindingSite.from_sphere` and `from_box` with explicit length quantities and
Cartesian frame, preserving optional right-handed box orientation. The
[geometry contract](binding_site_geometry.md) admits experimental 0.3, detached
quantity inspection, one source-structure occurrence and immutable versioned
save/read. Actual 0.1/0.2 factories and files remain unchanged/readable. Geometry
supplies no molecular membership, placement assurance or binding-support finding.

**473 complete selected cases pass per policy**, normal and pm/fs: 436 core plus
37 argument/bootstrap controls, including 72 new geometry and two saved-box
OS-error controls. A fresh unyt/pm-fs reader checks 16 original/sorted files;
the actual earlier decoder refuses new 0.3 before molecular work. No optional
engine/molecular calls or originating uses occur. Five new compatibility inputs
retain original 0.2 bytes/producers and exact installed-test support hashes.
[Resource exception #115](archive/length_quantity_oserror.md) preserves original
OS/resource exceptions in shared length admission and saved-box reading.

M1's admitted static/single-view data profiles are source-received; broader
multi-view/ensemble and molecular/application/owner receiving remain pending.
Next receive [MolSysMT #746](https://github.com/uibcdf/molsysmt/issues/746)'s finite
C1 disposition and settle the C2 offline derivation/assurance profile separately
from molecular placement. PeptideMT #60 still awaits cases; #111 stays active.
Exact source/provider/resource/export/publication receipts retain #50 custody in
`.molsyssuite/site-geometry-111-20261113/`, review 2026-11-14. No new interruption,
held-evaluator restart, prefix/native rebuild, hosted/installed/public/platform
or consumer-adoption pass is claimed. The immutable source tag stays 0.1.0.

### BindingSite atom/group declarations and C1 owner request — 2026-11-13

[#111](pending_proposals/binding_site_public_contract.md) adds public
`BindingSite.from_atoms` / `from_groups`, preserving ordered source index spaces,
explicit source/structure/state scope and unknown binding support without a
molecular query. The [membership contract](binding_site_membership.md) admits
experimental 0.2 for these views; existing residue/criterion factories and actual
old files keep 0.1. Evidence revisions retain original claim/observation refs.

**321 complete selected cases pass per policy**, normal and pm/fs, including
64 new membership controls. A cold unyt/pm-fs reader restores 20 original/sorted
records without molecular/optional tools or new originating uses. The actual old
reader refuses 0.2 before molecular work. Five new frozen compatibility inputs
have exact support hashes; original scientific inputs/producers are unchanged.

C1's finite source/map/group/structure/state review is now requested in
[MolSysMT #746](https://github.com/uibcdf/molsysmt/issues/746), reusing applicable
#734 facts without claiming that interface review closes this site profile.
Next receive that disposition and implement actual native-MolSys resolution;
geometry/C2/T/H/P keep their gates. #111 stays open, #30's earlier evaluator hold
is not restarted, and PeptideMT #60 is still awaiting input. Source/provider/
resource/export receipts retain #50 custody in
`.molsyssuite/site-membership-111-20261113/`. No hosted/public/platform or consumer
adoption, prefix rebuild or new package/tag is claimed.

### BindingSite first declaration/persistence profile — 2026-11-13

[#111](pending_proposals/binding_site_public_contract.md) now delivers public
`BindingSite.from_residues` and `from_definition`, detached inspection, immutable
`with_definition`/`with_evidence` and exclusive save/read/copy. The
[data-core contract](binding_site_data_core.md) records experimental 0.1,
coordinate-free addresses, separate definition/evidence scopes and exact original
claim references. Missing, declared-empty and unresolved membership stay distinct;
structures `[2,0,2]` retain occurrences without claiming evaluated realizations.
Binding support stays unknown; no molecular lookup or coordinate copy occurs.

**257 complete selected controls pass per policy**, normal and pm/fs, including
59 new site cases. A cold unyt/pm-fs reader restores six original/six sorted records
without molecular/optional tools or new originating uses. Exact source/provider/
resource/export receipts retain #50 custody in
`.molsyssuite/site-data-core-111-20261113/`. No hosted/installed/public/platform or
consumer adoption is claimed. The prior evaluator interruption remains under #30.

Next admit atom/group declarations and C1's bounded MolSysMT resolution contract.
The remaining B1 geometry and C1/C2/T/H/P steps retain their gates; #111 stays open.
PeptideMT #60 has no supplied cases yet; #112 native work remains independent.
PISA stays deferred optional interoperability, and no held suite/prefix/build is
restarted. The package/source tag remains 0.1.0.

### PeptideMT handoff and historical summary receiving — 2026-11-13

[PeptideMT #60](https://github.com/uibcdf/peptidemt/issues/60) now owns the offered
P1/P2/P3 input/expectation package. The [P receiving ledger](binding_interface_peptide_receiving.md)
records current callable/map/environment limits, native/derived and sequence-role
requirements, complete-system contribution views and outstanding K/N/comparison
seams. Exact cases are not yet supplied; no consumer P execution/adoption is claimed.

The independently closable [summary defect #113](archive/redocking_summary_receiving_controls.md)
is resolved: original evaluator identity and bytes survive schema-1.0 receiving,
producer ambiguity/mixed identities refuse, and the analytical RMSD assertion
admits physical roundoff without changing recovery decisions. **97 complete
summary controls pass per policy**, normal and pm/fs, with eight new identity
controls. Saved summaries cold-read under unyt/pm-fs without molecular/engine
work or new originating uses. One additional broader evaluator selection hit its
task RSS cap and was stopped; its pending qualification remains under #30, with
no automatic restart. No full-suite or hosted pass is inferred.

Next receive PeptideMT #60's immutable cases and actual consumer seams, admit each
profile against the ledger and record shared/consumer disposition under #195.
While waiting, independent #111 work remains available. PyUnitWizard #156 retains
native unyt construction; later PHMT comparison work needs its own source receiving.
PISA T0/T1 remains deferred optional interoperability. Exact receipts retain #50
custody in `.molsyssuite/interface-p-and-summary-112-113-20261113/`.

### Native record order and historical compatibility — 2026-11-13

[BindingMT #114 is resolved](archive/interface_json_object_order.md): contact,
footprint, surface and nested annotation readers retain explicit scientific axes
when JSON objects are sorted or reversed. New ionic record **0.5** saves ordered
analysis labels; actual 0.4 records remain unchanged/readable. Bare old I0 exposes
unknown original order and requires a declared order for new construction.
The package/source tag remains 0.1.0; these are experimental record versions.

Final selected receiving: **229 passed, 1 strict xfailed per policy**, normal
Pint and pm/fs with explicit radians, including **30 new order controls**. Both
cold readers inspect 13 sorted records under unyt/pm-fs without molecular work;
the actual old decoder refuses 0.5. The 105 unaffected redocking/result/helper
cases from the earlier H-R2 selection are outside this rerun. PyUnitWizard #156
still owns native unyt construction. Source/provider/native and resource receipts
retain #50 custody in `.molsyssuite/interface-json-order-114-20261112/`.
Later uncommitted PharmacophoreMT runtime work is preserved separately; these
results qualify the recorded 296cc8f source, not subsequent owner edits.

Next receive exact PeptideMT P inputs and execute their admitted public controls,
with shared/consumer disposition under MolSysSuite #195. Regional H-R1 remains
conditional and PISA T0/T1 deferred optional interoperability. #112 stays open;
#111, #30 and installed/public/platform/hosted evidence retain their own gates.
The shared-prefix/native-build/held-suite pause remains in force.

### H-R2: characterization evidence alongside native queries — 2026-11-12

`BindingInterface.with_characterizations` now composes actual native contact and
surface/burial evidence with the native ionic result and optional saved hypothesis
references. The [H-R2 contract/evidence](binding_interface_characterization_annotation.md)
records current source/group/state/radius/geometry checks, exact atomic witnesses,
original criteria/units/provenance and explicit participant-level scope. A new
immutable record preserves historical checks and leaves native query files,
parameters, constraints and evaluation policy untouched. No feature membership,
importance or affinity is inferred. Core 0.4's optional namespaced annotation
needs no native/optional-provider access on read.

Receiving reports **304 passed, 1 xfailed per policy**, normal Pint and pm/fs
with the matching operation's angle standard; the new module has 33 passes.
The existing unyt construction gap remains PyUnitWizard #156. Real before/after
query decisions, explicit direction/tolerance, core/native persistence and cold
readers pass. Runtime/source/native evidence and preserved concurrent provider
work retain #50 custody under
`.molsyssuite/interface-characterization-annotation-112-20261112/`.

The subsequent [#114 resolution](archive/interface_json_object_order.md) qualifies
sorted/reversed JSON separately; the current checkpoint above resumes P/#195.
H-R1 remains conditional.
PISA is deferred optional interoperability. #112/#111/#30 and installed/public/
platform qualification keep their own gates; no prefix/build/held-suite restart.

### Native ionic grouping and PharmacophoreMT integration — 2026-11-12

The maintainer selects native chemical characterization after contacts/surfaces.
[The H0/H1 contract and evidence](binding_interface_native_interactions.md) now
bind public `characterize_interface_interactions`, `build_interface_pharmacophore`
and `BindingInterface.with_pharmacophore` to actual owner queries/construction.
MolSysMT owns recognition, strict grouped observation selection and full native
persistence; PharmacophoreMT owns hypotheses, composition, evaluation and IO.
Experimental core 0.4 preserves original occurrence/contributor/site references
and leaves native assets under caller/owner custody. No detector/parser/kernel
is duplicated. PISA T0/T1 is explicitly deferred optional interoperability, with
its original obligations intact and priority revisited after the native/consumer slice.

Receiving reports **271 passed, 1 xfailed per policy**, normal and pm/fs; the new
module contributes 33 passes and one strict pending unyt case under
[PyUnitWizard #156](https://github.com/uibcdf/pyunitwizard/issues/156).
Pint construction and independent core/native saved readers are qualified only
for this finite source profile. Core read under unyt/pm-fs needs no recognition;
native construction under unyt remains pending, with no local alias/fallback.
Exact source/native identities, all attempts and serial resource/export receipts
retain #50 custody in `.molsyssuite/interface-native-chemistry-112-20261112/`.

H-R2 is subsequently source-received; the owner correction, P controls and #195
disposition retain their own gates.
#112 stays open. Broader chemistry, #111 and #30 retain their own gates; no shared-
prefix repair, native build, hosted dispatch or held-suite restart is implied.

### Native SASA and both-side burial delivered through MolSysMT — 2026-11-12

[#112](pending_proposals/binding_interface_public_contract.md) now delivers
`calculate_interface_burial` -> immutable `BindingInterface`, composing three
public MolSysMT SASA contexts. The [N2 contract/evidence](binding_interface_burial.md)
records supplied-H/element-vdW/Cartesian admission, explicit probe/sampling, both
side losses, atomic/group witnesses, total versus mean-side convention and a
bounded serial route. `burial_areas` offers quantities; `surface_calculation`
offers detached expert evidence. Signed losses and numerical usability remain
explicit. The current reader admits experimental 0.3 surface records and earlier 0.1/0.2 evidence.

Final source receiving passes **238 cases per unit policy**, normal and pm/fs,
including **51 new burial controls**. Actual positive/zero save/read succeeds in a
fresh process with molecular calls forbidden. Exact clean source/native identities,
all attempts and monitored CPU-one/resource/export receipts retain #50 custody in
`.molsyssuite/interface-sasa-burial-112-20261112/`. No provider tool gap was needed
for this admitted composition; independent MolSysMT #739 retains its own report.

The later maintainer disposition prioritizes native H/P work; PISA is deferred optional interoperability. #112 stays open; #111 and #30 keep their own gates.
No shared-prefix change, native build, installed/public qualification, hosted CI,
large-system claim or automatic held-suite restart accompanies this increment.

### Native Cartesian contacts delivered through MolSysMT — 2026-11-12

[#112](pending_proposals/binding_interface_public_contract.md) now delivers
`calculate_interface_contacts` -> `BindingInterface`, plus independent
`ContactFootprint` persistence. The [contact-profile admission/evidence](binding_interface_contacts.md)
records exact public calls, checked facts/caller preconditions, source/local maps,
sealed units and the explicit dense candidate budget. MolSysMT performs selection,
inspection, map normalization, contacts and distances. BindingMT composes the
binding-domain result and preserves all atomic/group witnesses; it has no molecular
selection parser, coordinate matcher or numerical contact/distance kernel.

Final source receiving passes **187 cases per unit policy**, normal and pm/fs,
including **29 new native-contact controls** and the original data/core/bootstrap
selection. Six actual positive/empty result/footprint records pass fresh-process
readback with molecular operations forbidden and optional scientific providers
unavailable. Native format 0.2 and footprint 0.1 remain experimental; declaration
0.1 behavior is preserved. Raw distance-conversion roundoff has a separate explicit
verification bound; owner contact membership/criterion is unchanged.

The tested molecular source is `ff25f120`, with actual historical native bytes
`2dbcf13d`; neither their builder identity nor the different owner reference ABI
is newly qualified. Exact source/file/native identities, original failures,
resource outcomes and final documentation/export gates retain #50 custody under
`.molsyssuite/interface-native-contacts-112-20261112/`. MolSysMT #739 owns the
independent nullable group-setter defect; no downstream editing workaround is added.

That contact-only checkpoint is superseded by the N2 surface milestone above. T0/T1, H/P inputs/adoption, #111 and #30/#195 remain separately
owned. This source milestone does not close #112 or qualify an installed/public
package, hosted matrix, large-input performance or the whole scientific objective.
No shared-prefix repair/build or automatic held-suite restart is authorized.

### BindingSite work plan reviewed — 2026-11-11

[#111](pending_proposals/binding_site_public_contract.md) now has a
[second design draft](binding_site_design.md), incorporating PeptideMT,
PharmacophoreMT and TopoMT contributions plus the maintainer's structural-scope
review. A definition can be structure-independent, structure-scoped or have
attributed realizations across an ensemble. Ordinary coordinates remain in the
native MolSys; site-owned geometry and optional captures have explicit custody.
The proposed API adds definition/evidence revision and direct region projection,
with scoped context checks and actual application-input accounting.

MolSysMT `aee7aa65` was re-inspected for native domains, structure/state
associations, extraction/iteration and named-analysis invalidation. This does not
provide an external-site observer or runtime/ensemble receiving. Names, profiles
and field spellings remain draft; favorable comments are not shared acceptance.

A [point-by-point audit and worked handoffs](binding_site_review.md) trace all
three contributions. The audited edition clarifies immutable claim/evidence
references, target-local states, molecular versus geometric projection, saved
native hypotheses and observed input/enforcement boundaries. Three synthetic
JSON specimens make partial maps and center-only records reviewable; only their
shared quantity payload is authored/read through an existing provider codec.

All three follow-up reviews are favorable at design level. The maintainer
authorized proceeding and requested a [detailed work plan](binding_site_implementation_plan.md)
before implementation. Its reviewed second version separates local decisions
from operation-specific agreements and consumer inputs. It gives selection
resolution and the TopoMT import adapter explicit work, distinguishes offline
geometry from placement on the actual problem, and adds structural-scope and
check/use controls. M1/M2/M3 identify useful core, application and receiving
milestones. This checkpoint implements no new runtime API.

Next close P0a's minimal local contract and deliver the first B1/B2 declaration/
replay slice. Coordinate P0m/P0s and the offered T/H/P inputs for their respective
operations while that core advances. Shared acceptance, implemented receiving
and each owner's adoption remain separate outcomes; missing first-profile cases
stay pending unless the maintainer explicitly changes their scope.
Documentation gates and a fresh committed-source export are the applicable
verification; no runtime, scientific or exact-head remote pass is claimed.
No provider/environment change or interrupted scientific rerun is commissioned.
The original #73 objective and #28/#33/#49/#60 limits retain their owners.

### BindingMT identity and scope delivered — 2026-11-11

[#108](archive/rename_bindingmt.md) delivers the clean canonical repository/
distribution/import `bindingmt`, addon `molsysviewer_bindingmt` / `bindingmt`,
and unshipped `bmt_test_support`; no compatibility package is kept.
[Vision](VISION.md), [scope](SCIENTIFIC_SCOPE.md), [model](SCIENTIFIC_MODEL.md)
and [architecture](ARCHITECTURE.md) include docking, fixed-identity complex
prediction, refinement, binding free-energy calculation and prediction, and
interface characterization, with implemented and future profiles distinguished.

[Receiving](validation/data/bindingmt_identity_scope_receiving_2026-11-11.json)
records 1,805 unique selected installed cases, 137 source/admin cases and 23 DOM
cases passing. The full ordinary/scientific gate remains incomplete after an
owned-memory interruption; do not restart that heavy selection automatically.
Public/minor/platform/browser and exact-head remote evidence retain their owners.

[MolI #97](https://github.com/uibcdf/moli/issues/97) receives platform naming/
domain; [MolSysSuite #190](https://github.com/uibcdf/molsyssuite/issues/190)
owns canonical registry/policy, guides, development profile, labels and consumer
adoption. Local delivery does not close those central receiving tasks.
Original #33/#49 state/environment/terminal decisions, #28 full validation,
#60 widget/canvas follow-up and separate #109/#110 proposals remain; no new
provider or campaign is commissioned. The 0.1.0 source tag is immutable.

### Terminal maps/history received in development — 2026-11-11

**Work paused at the maintainer's request after this checkpoint.** Resume the
next prescribed step only after the discussion and maintainer resumption.

[#33/#49 receiving](validation/panel_terminal_receiving_2026-11-11.md) resumes the
original panel work after the immutable 0.1.0 source milestone. MolSysMT #558 is
source-resolved; the clean editable provider is fast-forwarded to `aee7aa65` with
unchanged native bytes/build inputs. The full eight-case selection
passes both unit policies on BindingMT `7873ec4` / MolSysMT `aee7aa65`: exact
mapped geometry, typed maps, explicit losses, intact source/history and native
history persistence. All 625 support inputs retire; original failures and the
pre-test wall interruption remain in the 129-member record. Next decide original
panel chemical-state, terminal/truncation and environment prescriptions before
provider-only preparation. Zero new receptors/searches are admitted. Tag 0.1.0
conformance now passes on its immutable target; #74 is archived. Other artifact,
scientific and actual-canvas criteria retain their separate scope.

### Source milestone 0.1.0 delivered — 2026-11-11

Published [lightweight tag **0.1.0**](https://github.com/uibcdf/bindingmt/tree/0.1.0)
targets **1030a29025914e01dff09e5fc606ec73b90f4cd9**, tree
`5f0c98567ae06263c1a43b9a24c63f7c81675539`; GitHub verifies a direct commit ref.
[Source-event notice](https://github.com/uibcdf/molsyssuite/issues/189) records
this delivery. No package or GitHub Release accompanies the source event.

[Terminal receiving](validation/data/current_0_1_0_terminal_20261111.json)
authenticates the same **2658 passing cases per Python 3.11–3.14 minor**, zero
failures/errors/skips, 154 warnings, plus both ten-case storage policies.
All cells consume the same original 0.1.0 wheel with 67 consumer paths, six
provider wheel/native payloads, 4508 unchanged installed entries and 623 retired
support inputs. Three original cells/build/quality/policy stay attempt-1 evidence;
Python 3.13 succeeds in run 43074858531/head 286f811 with the original candidate/
file and unchanged scientific logic. Both failed pre-test attempts remain failed.

The tag-specific [conformance check 43088048207](https://github.com/uibcdf/bindingmt/actions/runs/43088048207)
passes on the exact tag target (job 130757511025); the [final receipt](validation/data/current_0_1_0_tag_policy_20261111.json)
retains its separate conformance/lint/format scope. #74 is complete and its
report is archived. The tag target stays immutable.
#50 custody review is 2026-11-14; no owned local calculation remains active.

The complete #73 objective remains active. Resume #33/#49's original scientific
panel/state/environment/terminal admission and provider #558 maps/history next.
Public package/platform #30/#47, independent science and actual canvas acceptance
retain their criteria/owners and the maintainer's scheduling. Earlier checkpoint
entries below are dated history; no completed scientific workflow is repeated.

[The current 0.1.0 origin checkpoint](validation/current_0_1_0_origin_receiving_2026-11-10.md)
receives ten passing normal-policy storage cases on candidate 9aee16b7 and a
fresh authenticated native build, then preserves the failed final origin gate
for PyUnitWizard's fileless virtual compatibility module. Run 42960218358 stays
cancelled/unqualified; pm/fs and product tests do not execute. Final local
116-case/26-subtest and fresh committed-export controls pass.

Provider [PyUnitWizard #146/PR #147](https://github.com/uibcdf/pyunitwizard/pull/147)
now holds the maintainer-selected review route; MolSysSuite #184 receives the
advance impact notice. Head cf29f39d passes complete routine Linux/Python 3.14
CI (1025 passed/21 conditional skips/one expected warning) and eight focused
metadata/API/negative-origin cases after the preserved two-failure witness.
The shared sibling checkout is unchanged. Next receive the actual owner-merged
reference, update the source pin and freeze a replacement before the original
four-minor/both-policy/full-installed checkpoint. No tag/package/Release or
provider merge is claimed. #74/#50 custody review remains 2026-11-14; whole
Core/Extended/public/platform/interactive gates retain their owners. Earlier
dated next actions below remain historical.

Start here when joining the project or continuing on another machine. BindingMT
is the docking component of MolSysSuite: it owns docking problems, protocols,
engine integration, result meaning and docking-specific exploration. AutoDock
Vina is the first backend; its command-line vocabulary is not our scientific model.

## First reading route

| Order | Read | What you should know afterwards |
| --- | --- | --- |
| 1 | [Contributor instructions](../AGENTS.md), [MolSysSuite guide](../MOLSYSSUITE_GUIDE.md), [local instructions](AGENTS.md) | Ownership, controls and how decisions/issues are recorded. |
| 2 | [Development and onboarding](DEVELOPMENT.md) | Scientific purpose, concepts, setup, source navigation and contribution workflow. |
| 3 | [New-machine handoff](MACHINE_HANDOFF.md) | Verified checkpoint, unfinished work, custody and what a fresh clone does not contain. |
| 4 | [Complete functional plan](PRE_STABILIZATION_PLAN.md), [Core acceptance map](CORE_MVP_STATUS.md) | Implementation, evidence and remaining acceptance. |
| 5 | [Scientific model](SCIENTIFIC_MODEL.md), [architecture](ARCHITECTURE.md), [decisions](DECISIONS.md) | Why the code is organized this way and which choices must not be reopened accidentally. |
| 6 | [Operational roadmap](ROADMAP.md#current-operational-plan), [proposals](pending_proposals/README.md), [bugs](pending_bugs/README.md) | Next contributions and ownership of missing capabilities. |

For public entry points and detailed method contracts, use the
[public API guide](PUBLIC_API.md); it links source declarations and distinguishes
offline reading from molecular and engine work.

Use the [document map](DOCUMENT_MAP.md) for a particular question. Read historical
records when relevant; incorporation does not require reading every notebook or
replaying every experiment.

The delivered [0.1.0 source milestone](releases/0.1.0_current.md) provides the
[quickstart](../QUICKSTART.md), [source recipe](releases/0.1.0_source_install.md)
and received four-minor profile with six exact sources. Original preparation,
failures and fixed private 905abc9 populations remain historical. Source tag
availability is separate from the still-unpublished public package route.
Continue the #33/#49 panel admission in the [current plan](PRE_STABILIZATION_PLAN.md).

[Whole current-cohort batch receiving](validation/installed_batch_current_2026-11-10.md)
now passes 45 cases per policy, with original tiny native calls and independent
282/20-member evidence. Next source/dependency/provenance and public-entry review,
then exact-candidate qualification; custody review stays 2026-11-14.

[Complete installed pose audit](validation/installed_pose_audit_2026-11-10.md)
passes 48 original cases per unit policy on the updated development cohort,
including the original bounded Vina/Vinardo score case. Independent 165/26-member
records preserve both reader-witness failures and authenticate the final outcome
without replay. Next review/register the original batch module; custody review
stays 2026-11-14. [Archive tags](RELEASE_MILESTONES.md#development-checkpoint-tags--review-2026-11-10)
can preserve a reviewed checkpoint once their policy/publisher prerequisites
are received; none is created by this increment.

[Explicit H5MSM 1.0 receiving](validation/h5msm_v10_client_receiving_2026-11-10.md)
now passes ten cases per policy on development source 9df62445/local binary
2dbcf13d, with original 0.6 provenance and all P5 persistence/edit/refusal controls.
MolSysMT formally accepts the earlier fourteen 0.6 cases in their original
composition. The [complete installed score-comparison module](validation/installed_score_comparison_2026-11-10.md)
also passes all 54 cases per policy, with no actual molecular/native/viewer work.
Independent 304/14-member evidence keeps the populations separate and authenticates
actual paths, digests, typed data, source protection and support retirement.
Reference binary 4ffb82e4, general native/default/candidate/public/platform gates
retain their own scope. Next review/register whole pose-audit receiving on the
updated development cohort; custody review stays 2026-11-14.

[Finite P5 client receiving](validation/h5msm_p5_client_receiving_2026-11-10.md)
now passes seven cases per unit policy: exact packet readbacks, prepared axis
reordering/persistence, selective post-read edit invalidation and unknown-report
transport versus projection/export refusal. Independent 365/21-member records
retain source/native identities, typed evidence, all failed attempts and the
bounded floating-point edit criterion. Shared sources/environment and prior
E3 acceptance remain intact. This is experimental 0.6 evidence on a deliberately
bounded isolated composition; stable 1.0/public/platform gates remain separate.
Next register the complete installed score-comparison module on the existing
37a61e6 wheel; review retained custody on 2026-11-14.

[The complete original offline union](validation/installed_offline_union_2026-11-10.md)
now passes 1,287 cases per unit policy on that actual new wheel, keeping four
native exclusions. Independent 291/14-member evidence verifies original case/AST
preservation, both installed roots, 606 support rows and all resource limits.
No actual molecular/native/viewer operation runs in this software gate.
The [MolSysMT #256 scope review](validation/h5msm_p5_client_scope_2026-11-10.md)
retains accepted reference/E3 evidence and identifies the three additional P5
controls; they remain unexecuted. Next agree/register that finite profile and
admit the exact provider composition. Public/full/platform/interactive and
native-build holds retain their owners; custody review stays 2026-11-14.

[The genuine new private wheel](validation/installed_allocation_fixes_2026-11-10.md)
now receives #106/#107 through ordinary installed imports: all 305 resource,
backend/staging, pose-audit and batch cases pass per caller unit policy. Version
`0.0.0+359.g37a61e6` binds to actual producer `37a61e6`; all 67 payload paths,
metadata/RECORD and pip archive identity verify. Independent 419/14-member records
retain seven complete sessions and the original bounded native controls. No
shared install, native build, resource interruption, package publication or remote
CI occurs. Next register the original complete offline union for this new wheel.
Full #30/#47/#73, public/platform/interactive and provider holds stay separate;
review custody 2026-11-14. Earlier dated checkpoints retain their original scope
and next actions; use this route for current resumption.

[#107 is corrected in source](archive/scoring_geometry_masks_resource_errors.md):
fixed-pose geometry reads preserve allocation failures and ordinary input
errors remain structured. Both complete 203-case source profiles pass, including
16 cleanup/early-stop guards and the original tiny native scores.
[Exact evidence](validation/scoring_geometry_resource_errors_2026-11-10.md)
keeps old artifacts/producers distinct. Next receive #106/#107 in a genuine new
private consumer wheel; full/public/platform/interactive gates remain separate.

[Complete source scoring-evidence controls](validation/source_scoring_evidence_2026-11-10.md)
pass 48 pose-audit and 54 saved-comparison cases under both caller policies. Fresh
native scores/audits and original saved-observation controls remain separate;
actual provider geometry reads are bounded and source origins recorded. The
separate [#107 correction](archive/scoring_geometry_masks_resource_errors.md)
above now precedes genuine new-artifact receiving.

[#106 is corrected in source](archive/batch_os_allocation_failure.md): recorded
batches stop on OS memory-allocation failures, preserve the same exception and
leave the next source item unconsumed. Both whole 45-case source profiles pass;
ordinary file errors remain recordable. [Exact receiving and limits](validation/batch_os_allocation_fix_2026-11-10.md)
keep the old installed wheel, generated labels and missing post-origin metadata
separate. Next receive the fresh-native pose-audit node and a future genuine
consumer artifact; full/public/interactive gates remain.

[Installed batch/refusal receiving](validation/installed_execution_boundaries_2026-11-10.md)
passes all 41 batch and 57 backend/staging cases under both caller policies. It
receives the earlier three live exclusions, native individual/batch equality,
missing-file isolation and failure cleanup, without runtime/test/input edits.
The separate [#106 source correction](archive/batch_os_allocation_failure.md)
above precedes complete pose-audit and new-artifact receiving. Public/full-platform/interactive and native-build holds remain.

[Installed fixed-pose scoring](validation/installed_fixed_score_2026-11-10.md)
passes 31+89 admitted cases per caller policy. The
[portable notebook](validation/fixed_pose_scoring.ipynb) now takes explicit
caller inputs and completes all four cells outside the checkout with an ordinary
installed consumer under both policies; bad identity/missing captures stop before
native setup. [#105 is resolved](archive/portable_fixed_pose_scoring_notebook.md).
Original runtime/input producers remain intact. Real kernel/browser/public/full
plan acceptance is separate; next audit #47's remaining installed-workflow ledger.

[Installed live-reader receiving](validation/installed_live_reader_2026-11-10.md)
passes the complete 15-case module and two mapped controls under both unit policies,
including actual native construction, grids, search and output reading. The real
retained engine, exact submitted bytes and unchanged consumer/providers are checked;
original selector failure and all outcomes remain explicit. #521 still owns the
partial/reference reader extension. Next inspect tiny fixed-pose scoring controls;
full/public/source-context/interactive and native-build holds remain separate.

[Installed saved-result receiving](validation/installed_results_2026-11-09.md)
passes the 16/22/6/155-case restoration, molecular-reader and record selections under
both caller policies. Four headless executions also complete the exact eight user
inspection cells on the original record and an explicit incomplete control. The
actual wheel/providers and original producers remain unchanged; actual kernel/
GUI/public/full-scientific acceptance stays separate. Next register tiny installed
live-reader/backend controls with the retained engine and conservative resources.

[Reconstruction/composition receiving](validation/installed_reconstruction_2026-11-09.md)
resolves [#104](archive/prepared_materialization_unit_roundtrip.md) in source and
an actual new installed wheel. The source-only MolSysMT 0c6f9c7 update then receives
#675/#677: whole52/20/64-case installed selections pass under both caller policies,
with original failures and exact artifact/input/native identities preserved. Six
original owner guards also pass. Full/public/hosted/canvas and SSH-source gates
remain separate; next register small saved-result materialization controls.

[Native small-fixture receiving](validation/installed_small_fixtures_2026-11-09.md)
now resolves #103's caller-unit copy defect in source and a genuinely new private
wheel. Both complete 64-case and20-case selections pass under both policies;
original failures, provider warnings and exact input/runtime identities stay
explicit. Full public/scientific/platform/hosted acceptance remains separate.

[Full installed collection](validation/installed_collection_2026-11-09.md) now
receives all 2,593 case imports under deliberate runtime-source isolation and
resolves #102's remaining shared-helper dependencies. Both complete offline
profiles still pass 1,267 cases; collection itself executes no scientific test.
The 104 administrative tests/26 subtests, exact input custody and provider count
feedback are recorded separately from public/full scientific/hosted gates.

The current [CI/source-context review](validation/ci_source_alignment_2026-11-09.md)
keeps #100 partial under MolSysSuite #178, while
[new private installed receiving](validation/record_wheel_inputs_2026-11-09.md)
passes 1,267 cases per unit policy and resolves #101's fixture namespace boundary.
These are separate from public delivery and executed hosted CI. The handoff
retains all original artifact and qualification identities.

The latest [source ownership/I-O checkpoint](validation/declaration_and_io_receiving_2026-11-09.md)
resolves #97/#98/#99: independent declaration snapshots, exact source-read errors
and offline batch-test collection pass complete affected receiving in both unit
policies. The [public inventory](validation/public_candidate_readiness.md#availability-refresh--2026-11-09)
still lacks covering MT/Viewer files; the public/installed and hosted gates remain.

The latest [E3 saved-pose checkpoint](validation/e3_saved_pose_study_2026-11-09.md)
receives the original three-pose comparison/clustering workflow in both unit
policies, after complete [public0.6 reference receiving](validation/e3_h5msm06_reference_receiving_2026-11-09.md).
#79/#88/#96 close their bounded scope; #558, actual canvas and public/hosted gates
remain. The full plan and handoff name the next owners and preserved evidence.

## Accepted destination and present limits

The accepted product scope is **Core C0–C6 plus Extended E1–E5**, bounded scientific
qualification, independent reproducibility and public installation.
[Private 0.5.0](releases/0.5.0.md) records the local evidence for this
objective. Stabilization uses as many
ordinary **0.x.0** releases as verified progress requires, followed by the
**1.0.0** stable-contract decision. [BMT-048](DECISIONS.md#bmt-048--let-pre-10-versions-follow-verified-progress)
records the open-ended version sequence. The separate
fixed private 0.1.0 candidate has [its own dossier](releases/0.1.0.md).

The starting profile is a declared single-state small molecule and rigid protein,
explicit preparation, a physical search box and Vina. Software/private installed
evidence does not certify general chemical validity, affinity, public dependency
closure or live canvas use. The complete objective is not achieved. See the
[current checkpoint](MACHINE_HANDOFF.md#optional-saved-interface-receiving--2026-11-15).

The earlier autonomous goal was paused and cleared before the machine handoff.
The accepted product plan remains incomplete. The maintainer has resumed work
after the installed interaction-binding checkpoint; each
increment must leave an accurate developer-guide checkpoint. Follow the
[current handoff](MACHINE_HANDOFF.md#optional-saved-interface-receiving--2026-11-15)
and operational queue; independent E4/live-observation holds and resource limits
retain their scope.

## Ownership that shapes every change

Molecular inspection, characterization, state/identity, manipulation, geometry,
matching and molecular interchange belong to **MolSysMT**. Reuse its public tools;
request uncovered reusable needs in its repository. BindingMT must not fill those
gaps with a local parser, matcher, chemistry rule or geometric algorithm.

MolSysViewer owns generic rendering/communication; BindingMT owns its addon and
docking interpretation. TopoMT, PharmacophoreMT and ElastNetMT retain their
specialized domains. ArgDigest, DepDigest, SMonitor and PyUnitWizard own their
shared boundary contracts. See the [suite contract](MOLSYSSUITE_CONTRACT.md) and
[contribution workflow](DEVELOPMENT.md#making-a-change).

## Evidence and history

| Need | Entry |
| --- | --- |
| Scientific assumptions/limits | [Scope](SCIENTIFIC_SCOPE.md), [validation strategy](VALIDATION_STRATEGY.md), [2026-11-04 audit](library_audit_2026-11-04.md). |
| Existing recovery/ranking observations | [Scientific overview](validation/scientific_evidence_overview_2026-11-04.md); its sources/populations remain frozen. |
| Installed walkthroughs | [Inspection](validation/installed_result_inspection.md), [preparation](validation/installed_3ptb_preparation.md), [execution](validation/installed_3ptb_execution.md), [evaluation](validation/installed_3ptb_evaluation.md). Check which steps execute science. |
| Extended work | [E1 bounded acceptance](archive/qualify_same_state_rescoring.md), [E2 bounded acceptance](archive/qualify_small_ligand_collection.md), [E3](archive/qualify_pose_comparison_and_clustering.md), [E4](pending_proposals/receive_docking_interaction_analysis.md). |
| E2 source receiving | [P59/P69 current source interpretations](validation/e2_source_admission_2026-11-07.md): source/axis/geometry/readiness/CIP evidence and independent saved reading pass; raw and interpreted representations retain their separate roles. |
| E2 preparation | [Named rigid preparation receiving](validation/e2_preparation_receiving_2026-11-07.md): both preparations and the fresh saved reader pass, preserving H accounting, named parameters, maps and actual exports. That separate phase adds no energies/searches. |
| E2 native acceptance and next workflow | [Native collection and independent reader](validation/e2_native_collection_2026-11-07.md) pass: three outcomes, two searches, five original poses and the declared empirical order. [#81 resolves the bounded rigid25 joint-domain workflow](archive/qualify_small_ligand_collection.md); broader science, public delivery and the complete functional objective remain separate. Next receive [E3 pose comparison/clustering under #79](archive/qualify_pose_comparison_and_clustering.md) through supported MolSysMT tools/composition. |
| Measured interaction workflow | [E4 receiving](validation/installed_3ptb_interactions.md): one case, normal/pm-fs and fresh readers; whole E4 remains partial. |
| E3 provider admission | [Source/population inspection](validation/e3_provider_admission_2026-11-07.md) identifies the retained poses/reference. [Latest H-policy and paired-control receiving](validation/e3_source_control_receiving_2026-11-08.md) reaches strict full39/prepared25 maps and exact current control bytes, then fails native persistence. #79 retains the #256 reference-storage hold; that selection’s pm/fs and final live checks remain unreceived. The separate geometry row below carries current #604/#659 state. |
| E3 geometry tools | [Complete correction receiving](validation/e3_geometry_fix_receiving_2026-11-08.md) passes the original analytic/adverse selection normal/pm-fs with byte-identical worker/assertions, clearing #659's client geometry hold. The old failed selection remains frozen; #256/reference/common-frame/full E3 remain separate. |
| E4 next receiving route | [Saved-analysis admission recipe](validation/e4_saved_analysis_admission_2026-11-07.md) reviews the provider projection/scene boundary before a new API. The separate same-carrier receiving below now passes; the original heavy selection and live visual review remain deferred. |
| E4 saved-carrier receiving | [Normal/pm-fs and independent reader](validation/e4_saved_carrier_receiving_2026-11-07.md) pass for the same complete saved carriers: real Python Viewers, explicit pose association, filtering/attachment/persistence and eleven refusals per profile. Initial receiver failure is preserved. The separate consumer API below now has source controls; whole E4, other scene projections and canvas/public delivery remain open. |
| E4 current Python integration | [Complete editable receiving and original-criterion audit](validation/e4_view_editable_2026-11-08.md): all eight original View/widget/native cells pass normal/pm-fs, retaining full original results and exact source/native custody. Failed setup/reader attempts stay preserved; final independent reading passes. #80/#60 remain partial for actual browser/comm/canvas and separate public/scientific scope. |
| Offline audit resource failures | [#95 source receiving](validation/audit_resource_errors_2026-11-09.md): native memory/control errors remain distinct from inconsistent records; 464 source cases per policy pass, with historical inputs and installed/scientific limits retained. |
| Offline coordinate audits | [Source correction #90](archive/audit_coordinate_record_admission.md) shares the existing pose-reader admission: malformed Boolean/complex coordinates are inconsistent; canonical empty snapshots remain valid with explicit length units. 409 affected record cases pass in each unit policy; no scientific or native execution acceptance follows. |
| Offline identity/rank audits | [Source correction #91](archive/audit_pose_identity_admission.md) validates current declarations and historical observations before comparison, retaining unknown values, NumPy integer ranks and valid reports. 562 affected source cases pass per unit policy; public/scientific/visual acceptance remains separate. |
| Result restoration allocation | [Bounded reader profile #28](validation/result_restore_2026-11-08.md): ordinary JSON peak Python allocations fall about 44%/56% on two fixed inputs; timing tradeoff and rejected compatibility candidate are explicit. 571 affected source cases pass per unit policy; general speed, scientific/public/installed acceptance remains unproven. |
| Public input resource errors | [Source correction #92](archive/input_normalization_masks_resource_failures.md): seven admission handlers preserve MemoryError; 549 complete affected source cases pass per caller policy, with all original failures and private test-support custody retained. |
| Public API and errors | [Source-linked guide](PUBLIC_API.md), [#94 receiving](validation/public_api_namespace_2026-11-09.md): 33 exports/13 exception aliases; 251 source cases per policy and two exact offline snippets pass. This later namespace has no new installed/public claim. |
| Current installed record API | [New private wheel/editable receiving](validation/record_wheel_editable_2026-11-09.md): 1,062 cases per caller policy, complete 67-path payload, 13 public exception aliases, four import refusals and 594-input support retirement. Original source/artifact/public/full-suite limits remain separate. |
| Earlier installed record API | [Private wheel/editable receiving](validation/record_wheel_editable_2026-11-08.md): 990 cases per caller policy, complete 66-path payload, four import refusals and 594-input support retirement. #93 fixes the descriptor; producer/public/full-suite/platform limits remain explicit. |
| Selected-pose interaction API | [`bind_interactions`/`PoseInteractions`](validation/pose_interaction_binding.md) preserve a complete result and detached carrier/analysis access. 190 source cases and [actual installed normal/pm-fs receiving](validation/e4_pose_binding_installed_2026-11-07.md) now pass, with fourteen refusals/profile, two complete carrier roundtrips and independent original-record verification. [Native unevaluated coverage](validation/e4_native_unevaluated_2026-11-07.md) now passes for empty-source invalidation. [The #642 source correction](validation/e4_evidence_catalog_fix_2026-11-07.md) is published; its exact native construction is held after a memory stop, so installed client acceptance remains pending. The explicit view route below retains separate qualification. |
| Ligand-model/source checkpoint | [Source decisions and failed anionic-reference receiving](validation/scientific_panel_ligand_models_2026-11-07.md) preserve both intended candidates and all original criteria; a separate minimal diagnostic identifies MolSysMT #644. First receive the provider correction, then complete fresh reference cells. No case/preparation/search is accepted. |
| Scientific-panel provider receiving | [Bounded normal/pm-fs occupancy and CCD reference receiving](validation/scientific_panel_provider_receiving_2026-11-07.md) passes original MK1/BTN PDB/CIF observations and eight refusals; no preparation, search or docking case is admitted. Next decide states/environment/termini and receive provider #558 public generation maps. |
| Independent workflow reconstruction | [E5 #83 resolved](archive/qualify_independent_installed_reproduction.md): [complete installed receiving](validation/e5_timed_replay_2026-11-07.md) reproduces both stored 1IEP arms normal/pm-fs with zero numerical drift, twelve pre-native/twelve version refusals, detached reader and six-criterion audit. One existing case; original failed cells/history, missing external chemistry and public/panel acceptance remain explicit. Next #33 state/environment/terminal decisions and #558 map receiving; no additional E5 search. |
| Interaction binding view | [`dmt.view(binding)`](validation/pose_interaction_view.md) retains the complete result while displaying only the admitted carrier/pose, live coverage and owned visuals. 186 source/protocol and 23 exact-ESM DOM cases pass. [Its own exact installed candidate](validation/e4_pose_interaction_view_installed_2026-11-07.md) now passes eight real-provider cells normal/pm-fs and independent saved-record reading. Remaining workflow criteria and actual canvas retain separate gates. |
| Public delivery | [Release ladder](RELEASE_MILESTONES.md), [public readiness](validation/public_candidate_readiness.md), [Conda controls](../devtools/conda-build/README.md). Distribution is Conda `uibcdf`. |
| Rationale/history | [Decisions](DECISIONS.md), [roadmap history](ROADMAP.md), [archive](archive/README.md), [original seed](FROZEN_SEED.md). |

The former chronological entry page is preserved at
[the pre-handoff source](https://github.com/uibcdf/bindingmt/blob/8e65091a0002023527ed7d3d6754a50695d2e1bd/devguide/README.md).
Its linked technical records retain their stated producers. Current navigation
does not become a new producer for old observations.

## Maintaining this directory

`NOW`, `DESIGNED FOR` and `HORIZON` distinguish requirements from protected future
possibilities. A concept's presence does not authorize a class, package or
dependency. The [original seed](FROZEN_SEED.md) preserves intent; maintained plans
and explicit decisions record subsequent experience.

Use the [reporting protocol](reporting_protocol.md): open an owning issue before
a durable report, retain failures, regenerate indexes, and archive resolved work.
Scientific evidence follows the [publication policy](validation/evidence_publication_policy.md).
Keep implementation, source qualification, installed artifacts, scientific
inference and visible acceptance distinct. A green check proves only its scope.
