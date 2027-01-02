# Document Map

For current docking work, start with the [water transfer checkpoint](checkpoints/2027-01-01_water_transfer.md).
It maps the pilot evidence, partial registration, parked source,
data manifest and next validation steps.

Use the [current plan](ROADMAP.md#current-operational-plan) for work in the
local development environment. The [scientific follow-ups](checkpoints/2026-12-26_candidate_review.md#what-to-resume)
link each open question to its saved results.
See the [28 December estimate](checkpoints/2026-12-28_progress.md)
for the calculation of local coverage and water docking progress.
The [fixed-water recipe](../examples/binding_cases/fixed_waters.md)
covers receptor selection, PDBQT numbering and paired docking. See
[preparation decisions](pending_proposals/select_molecular_states_and_record_preparation_decisions_for_docking.md#fixed-waters-in-rigid-receptors)
and [the two reference checks](validation/data/fixed_waters_2026-12-28/README.md).
The [comparison recipe](../examples/binding_cases/compare_fixed_waters.md)
uses saved captures. The [water docking review](validation/water_docking.md)
separates rigid receptor waters, predicted sites and ligand hydration.
Use the [1UW6 replay](validation/data/autodock4_maps_2026-12-28/README.md)
for [external map validation](../examples/binding_cases/autodock4_maps.md)
and [oxygen positions from three searches](../examples/binding_cases/water_probe.md).
The [probe summary](../examples/binding_cases/water_probe_sites.md)
links recurring positions to seed and pose. See the [crystal matches](validation/data/water_probes_2026-12-28/README.md#crystal-comparison)
and the [paired external AD4 control](validation/data/water_probes_2026-12-28/README.md#external-ad4-control).
The [hydrated reader check](validation/data/water_probes_2026-12-28/README.md#receiving-the-hydrated-reader)
compares paired ligand poses with and without the polar H.
The [AD4 docking recipe](../examples/binding_cases/ad4_docking.md)
uses the configured Vina backend. See the [1UW6 results and replay](validation/data/ad4_adapter_2026-12-29/README.md)
for the checks on W identity and the saved coordinate axis.
The [site analysis](../examples/binding_cases/water_sites.md) and
[replay](validation/data/water_sites_2026-12-29/README.md) account for
every W decision. See the [Recorda review](pending_proposals/recorda_review.md)
for the distinction between a provider call and a BindingMT decision.
Use [the 1IEP recipe](../examples/binding_cases/evaluate_water_sites.md)
to match retained predictions to observed oxygens in individual poses.
The [transfer report](validation/data/iep_transfer_2026-12-29/README.md)
keeps those measurements separate from ligand recovery across paired seeds.
The [geometry recipe](../examples/binding_cases/screen_water_sites.md)
explains how to inspect each retained site against both partners.
[Seven saved poses](validation/data/water_screen_2026-12-31/README.md)
show where geometric checks and reference matches differ.
[Compare across runs](../examples/binding_cases/compare_water_docking.md)
or [measure mapped cores](../examples/binding_cases/core_motion.md).
[Freeze pose choices](../examples/binding_cases/pose_choices.md) and
[check the follow-up](validation/data/docking_followup_2026-12-31/README.md).
For the registered real searches, receipt hashes, paired start and
evaluation replay, [start here](validation/data/independent_panel_2026-12-31/README.md).
[Inspect the frozen choices and reconciliation](validation/data/panel_outcomes_2026-12-31/README.md).
[Compare first and best recovery](../examples/binding_cases/water_recovery.md)
using the [matched water evidence](validation/data/water_methods_2026-12-31/README.md).
[Inspect the receptor region controls](validation/data/pocket_water_2027-01-01/README.md) for
7U2Z and 1IEP, including selection-only and resampled probes.
The [worked studies](validation/data/docking_workflows_2026-12-31/README.md) also cover cap assignment, the Jupyter
camera, crossed probe settings, the S1 panel and mode sensitivity.
The [1UW6 reference map](validation/data/nct_2026-12-28/README.md#which-atoms-count)
defines the physical comparison. [Compare saved evaluations](../examples/binding_cases/paired_redocking.md)
using the [paired recovery policy](validation/redocking_summary.md#paired-recovery).
The [reranking recipe](../examples/binding_cases/reranking.md)
uses the [fixed-pose records](validation/data/nct_2026-12-28/ranking.md)
to isolate order changes within each search.
The [binding site cookbook](../examples/binding_cases/README.md) is the
reader entry point for 1SUX, 7U2Z, 7QC5 and 7LA9. The [7LA9 record](validation/data/openplbind_7la9_2026-12-27/README.md)
maps the two protein chains to the joint XR7 site and gives the water
and EDO distances.
For the [solvent oxygen comparison](../examples/binding_cases/solvent.md),
read the two summaries in Git or [replay the 24 interfaces](validation/data/openplbind_7la9_solvent_2026-12-28/README.md#replay-offline).
For ligand identity, aromaticity conflicts and protein gaps use
the [chemical reference checks](validation/data/openplbind_chemical_references_2026-12-27/README.md)
and the [cookbook recipe](../examples/binding_cases/chemical_state.md).
For the neutral model and receptor variants, [inspect the residual
overlaps](../examples/binding_cases/xr7_model.md) or [rebuild the eight H5MSM files](validation/data/openplbind_xr7_model_2026-12-27/README.md#replay-offline).
For the two Leu164 regions, [trace the moved atoms](../examples/binding_cases/leu164.md)
or [replay both overlap thresholds](validation/data/openplbind_7la9_leu164_2026-12-27/README.md#replay-offline).
The same record [corrects resource summaries](validation/data/openplbind_7la9_leu164_2026-12-27/README.md#resource-correction-on-27-december)
for both studies.
The [7QC5 assembly review](validation/data/openplbind_7qc5_2026-12-27/README.md)
maps original AQI observations to four placements and documents
the alternate-coordinate control for MolSysMT.

The [7U2Z analysis](validation/data/openplbind_7u2z_review_2026-12-27/README.md)
covers ligand displacement, fixed water positions and the Tyr216
preparation decision.
Use the [7U2Z receptor check](validation/data/openplbind_7u2z_shell_2026-12-27/README.md)
for the water atom map, the orientation control and the paired design.
The [four completed pairs](validation/data/openplbind_7u2z_pairs_2026-12-27/README.md)
record the recovery counts, exact inputs and offline replay.
The [rank-one review](validation/data/openplbind_7u2z_contacts_2026-12-27/README.md)
locates the 7U2Z displacements, recovered pairs and distance changes.
See [reported site definitions](archive/compare_reported_binding_sites.md)
for source decisions and [1SUX replay](validation/data/site_1sux_2026-12-27/README.md)
for residue mapping, separate water contacts and coverage controls.
The [1SUX rule comparison](validation/data/site_1sux_rules_2026-12-27/README.md)
explains the membership difference on one dimer.
The [DepDigest receipt](archive/receive_depdigest_tracing_guide.md)
identifies the synchronized guide and the scope of its migration notes.

The [0.5.0 source record](releases/0.5.0.md) identifies the private tag,
wheel, checks and limits. [Reopen its evidence](validation/data/source_0_5_0_2026-12-27/README.md)
before comparing a successor. The [installation comparison](validation/data/installation_2026-12-27/README.md)
records the provider versions, offline Linux lock and gaps in the CI inputs.

Use the [Foldseek-Interface runner and verification steps](validation/data/interface_search_2026-12-27/README.md),
[offline file contract](validation/data/interface_search_2026-12-15/README.md)
and [local qualification](archive/local_interface_search.md) for supplied dimers.
Use the [earlier private source review](releases/0.5.0_private_review.md)
for the 35 Core criteria, E1–E5, 181L and MM/GBSA. The
[focused checks](validation/data/candidate_2026-12-27/README.md)
cover the previously skipped tests and saved studies on the
[candidate installation](validation/data/candidate_2026-12-26/README.md).
Use the [notebook walkthrough](validation/data/candidate_2026-12-26/README.md#jupyterlab-walkthrough)
for the first display, interaction filter and offline comparison across hosts.
The [viewer panel retest](validation/data/candidate_2026-12-26/README.md#viewer-panel-retest)
records the first source result. The [private viewer wheels](validation/data/candidate_2026-12-26/README.md#private-viewer-wheels)
include the failed display, the two kernel traces and the three-host comparison.
The [integrated viewer](validation/data/candidate_2026-12-26/README.md#integrated-viewer-and-studio)
separates the first display from opening another saved study directly from Studio.
The [second turn](checkpoints/2026-12-26_candidate_review.md#admitted-results)
links the Qt captures, converged L99A pair and saved 7U2Z evaluation.
The [December 11 audit](checkpoints/2026-12-11_audit.md) covers earlier work.
TIMs reproduced the [two public interface routes](checkpoints/2026-12-11_praxis_interfaces.md).
For changes on the original contacting residues, use the
[1TCD comparison and saved report](checkpoints/2026-12-11_interface_changes.md#retained-report).
The [1TCD series notebook](../examples/1tcd_interface_ensemble.ipynb)
uses an archived proposal set. See the [original reports](checkpoints/2026-12-11_interface_ensemble.md#retained-evidence)
and the [sampling controls at 0ce915fd](checkpoints/2026-12-11_burial_sampling.md#retained-evidence).

See the earlier [pilot handoff](checkpoints/2026-12-05_pilot_handoff.md)
for the December 5 closeout. The
[machine handoff](MACHINE_HANDOFF.md) links the earlier technical evidence.
Find reusable benchmarks, original saved results and checksum instructions
in [Shared development data on Ixtlilton](shared_development_data.md).
Use the [local resource lifecycle](local_development_resources.md) for
task environments, caches and closeout.
The [worked cases](../examples/README.md) map capabilities to verified
molecular systems, reports and runnable examples.

The [GitHub recovery continuations](checkpoints/2026-11-23_github_recovery_followups.md)
link the extended private archive and current owner issues. The
[interim plan](github_partial_recovery_plan.md) covers reconciliation through
MolI-git.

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

Current work uses **Forgejo only** and the maintainer-selected `MolI_dev@3.14`
workspace. Begin with the [2026-11-19 continuity checkpoint](checkpoints/2026-11-19_forgejo_continuity.md)
and [internal recovery issue](https://git.uibcdf.org/MolI/bindingmt/issues/40).
The dated suspension checkpoint and its evidence remain historical; their
all-origin pause no longer blocks authorized internal Forgejo work. GitHub
access remains forbidden. Full Site/Interface qualification is still incomplete.

**Historical 15 November pause.** See the
[maintainer-pause checkpoint](checkpoints/2026-11-15_github_suspension.md) and
its [machine ledger](checkpoints/2026-11-15_github_suspension.json). No origin or
GitHub operations, scientific qualification or development resumes until the
maintainer explicitly lifts the pause. Other "current" entries below retain
their last delivered scope; their next actions are deferred.

Current storage-only handoff: [default H5MSM #73/#256 receiving](validation/h5msm_default_client_receiving_2026-11-15.md),
with unchanged earlier P5/P6 acceptance and separate final-pair/public gates.

Current optional-interface checkpoint: [T0/T1 source receiving](binding_interface_topomt_receiving.md)
and its [copyable saved-analysis example](../examples/preserved_interface/README.md).
Both complete plans retain their explicit owner-input/shared/consumer gates.

Start with the current-work documents. Design documents explain intent; dated
audits, notebooks and receipts retain evidence at their stated source/artifact
identities. A historical "next" action is not automatically today's queue.
Use the relevant workflow evidence rather than reading every experiment before
making a bounded contribution.

## Start and resume development

| Document | Primary question |
| --- | --- |
| [H5BDM implementation plan](h5bdm_implementation_plan.md) | Which workflows and file revisions are supported, what has been verified and when do migration and deprecation begin? |
| [H5BDM storage direction](ARCHITECTURE.md#h5bdm-storage-direction) | How can BindingMT results and native H5MSM systems travel together, and what did the two relocated probes establish? |
| [Binding data in MolSys and H5MSM](ARCHITECTURE.md#study-of-binding-data-in-molsys-and-h5msm) | What already travels with the molecular system, and what would an H5MSM extension entail? |
| [checkpoints/2026-11-23_footprint_site.md](checkpoints/2026-11-23_footprint_site.md) | Which footprint-to-Site checks passed in the current workspace, and which owner inputs remain? |
| [checkpoints/2026-11-20_retired_checkout.md](checkpoints/2026-11-20_retired_checkout.md) | Why is the old checkout gone, where is required historical Git data retained, and which source-independent checks support resumption? |
| [checkpoints/2026-11-20_pause.md](checkpoints/2026-11-20_pause.md) | Are the checkpoint, local files, reviewed cache cleanup and clean Forgejo publication ready for the maintainer pause, and what starts after explicit resumption? |
| [checkpoints/2026-11-19_forgejo_continuity.md](checkpoints/2026-11-19_forgejo_continuity.md) | Which histories and auxiliary files were recovered, which environment imports this checkout, and what remains before further scientific development? |
| [archive/latest_policy_1_6_0.md](archive/latest_policy_1_6_0.md) | Which two actual callers receive #121/1.6.0, which resource controls execute, and which hosted/product gates remain pending? |
| [checkpoints/2026-11-15_github_suspension.md](checkpoints/2026-11-15_github_suspension.md) | What is saved locally, what passed or remains incomplete, what must stay untouched, and how do we resume after the maintainer lifts the pause? |
| [binding_site_footprint_interpretation.md](binding_site_footprint_interpretation.md) | Which explicit footprint-to-Site 0.5 hypothesis is implemented locally, and which final receiving remains paused? |
| [../examples/footprint_site/README.md](../examples/footprint_site/README.md) | What is the draft user route for explicitly interpreting observed contacts, with unknown binding support and retained original evidence? |
| [archive/latest_policy_adoption.md](archive/latest_policy_adoption.md) | Which actual callers/guide receive #119/#201, which independent pins stay frozen, and which local versus hosted/adoption evidence remains distinct? |
| [archive/contact_record_options.md](archive/contact_record_options.md) | How do saved contact/footprint readers reject malformed operation options with structured errors, preserve resource failures and qualify the exact 268-case source/172-case staged scope? |
| [../examples/site_interface/README.md](../examples/site_interface/README.md) | How do I copy/run the current native Site/region/contact/burial workflow and read its history without molecular input? |
| [archive/site_interface_walkthrough.md](archive/site_interface_walkthrough.md) | Which frozen source, exact providers and 17-case source/staged-support controls qualify #118, with what limits and custody? |
| [archive/interface_participant_selection_scope.md](archive/interface_participant_selection_scope.md) | How do contact/burial/ionic participant selectors honor the actual frame/state, with which positive/empty, refusal and historical-read controls? |
| [binding_site_owner_receiving.md](binding_site_owner_receiving.md) | What finite T/H/P inputs are requested, which native profiles are already delivered, and what should happen when an owner case becomes ready? |
| [binding_site_geometry_application.md](binding_site_geometry_application.md) | Which declared sphere/box placement, caller frame assumptions and actual normalized/payload checks are source-received, and with what limits? |
| [binding_site_application.md](binding_site_application.md) | Which native C2 application, source/local/staged-payload checks and historical receipts are delivered, with which original and subsequent native-admission evidence and remaining owner gates? |
| [binding_site_topomt_receiving.md](binding_site_topomt_receiving.md) | Which exact saved TopoMT reader controls pass, what finite agreement does TopoMT #199 own, and what remains before T0/T1? |
| [binding_site_selection.md](binding_site_selection.md) | Which public inventory/one-structure selection snapshots, Site 0.4 codec and region checks are received, how do exact MolSysMT #756 receiving and the later native-admission correction retain their independent populations? |
| [binding_site_region.md](binding_site_region.md) | Which bounded public C1 native atom/group projections and saved-result reader are delivered, with which maps/coverage/state/trust limits and 765-case normal/pm-fs qualification? |
| [binding_interface_topomt_receiving.md](binding_interface_topomt_receiving.md) | Which original PISA intake, exact participant/contact footprints, independent core records, source checks and optional-route evidence are received, with what limits and remaining gates? |
| [binding_interface_peptide_receiving.md](binding_interface_peptide_receiving.md) | What exact P1/P2/P3 inputs does PeptideMT #60 own, which existing API/map/environment limits apply, and what is still pending before consumer adoption? |
| [archive/redocking_summary_receiving_controls.md](archive/redocking_summary_receiving_controls.md) | How are original evaluator identities/hashes preserved, which complete summary controls pass, and which broader evaluator attempt was interrupted? |
| [archive/interface_json_object_order.md](archive/interface_json_object_order.md) | How do saved axes survive sorted/reversed JSON, what changes in ionic record 0.5, how are actual 0.4 records read, and what exact regression/cold-reader evidence qualifies #114? |
| [binding_interface_characterization_annotation.md](binding_interface_characterization_annotation.md) | How do contact/surface observations accompany native query references without changing query constraints, and which source/units/contributors/readback facts are qualified? |
| [binding_interface_native_interactions.md](binding_interface_native_interactions.md) | How do native ionic grouping, observed-participant pharmacophore construction and exact saved site references work, and which unyt/provider/consumer controls remain pending? |
| [binding_interface_burial.md](binding_interface_burial.md) | Which fixed-input SASA/burial profile is implemented, how are both side losses/contributions retained, and what source, numerical and offline-read evidence qualifies it? |
| [binding_interface_contacts.md](binding_interface_contacts.md) | Which native contact profile is actually implemented through MolSysMT, which exact axes/units/limits are admitted and how do independent footprints survive readback? |
| [binding_interface_data_core.md](binding_interface_data_core.md) | What first interface API/experimental record is implemented, which P0a decisions are closed and what actual source evidence/limits apply? |
| [binding_interface_implementation_plan.md](binding_interface_implementation_plan.md) | What is #112's staged data/contact/SASA/burial plan, with the received molecular offer, finite H/P cases and retained PISA/consumer obligations? |
| [binding_interface_plan_review.md](binding_interface_plan_review.md) | Where are the complete source review, final collaborator dispositions and readiness ledger distinguishing an actionable plan from pending inputs/decisions/runtime evidence? |
| [binding_interface_design.md](binding_interface_design.md) | How does revision 2 address the #112 follow-ups through analysis-level outcomes, public assurance/fact checks, the exact PISA footprint and independent native/consumer profiles? |
| [binding_site_membership.md](binding_site_membership.md) | How do atom/group source declarations use experimental 0.2, preserve actual old 0.1 records, and hand off the next molecular-resolution facts to MolSysMT #746? |
| [binding_site_molecular_contract_receiving.md](binding_site_molecular_contract_receiving.md) | Which exact #746/#750 owner facts and source/native module checks supply the admitted molecular context for the subsequently implemented C1/C2 operations? |
| [binding_site_domain_geometry.md](binding_site_domain_geometry.md) | What internal C2 box/sphere derivation is received, how are original sites and quantities preserved, why does unassessed placement refuse backend export, and what remains before public application? |
| [archive/molecular_input_os_resource_error.md](archive/molecular_input_os_resource_error.md) | How does #116 preserve original ENOMEM and ordinary OS diagnostics, which 500-case receiving passes, and which broader native selection was interrupted? |
| [binding_site_geometry.md](binding_site_geometry.md) | How are sphere/oriented-box quantities, frames, single-structure scope and wire 0.3 admitted, and what exact M1/source evidence and placement limits apply? |
| [archive/length_quantity_oserror.md](archive/length_quantity_oserror.md) | How does #115 preserve original OS/resource exceptions in shared length admission and saved-box reading? |
| [binding_site_data_core.md](binding_site_data_core.md) | Which first BindingSite factories, exact claim/evidence refs, source/structure/address distinctions and experimental save/read profile are delivered, and what remains before molecular use? |
| [binding_site_pharmacophore_association.md](binding_site_pharmacophore_association.md) | How do I associate a saved regional hypothesis and recover its native artifact? |
| [binding_site_implementation_plan.md](binding_site_implementation_plan.md) | What is the reviewed #111 work order, which local decisions and owner inputs does each operation need, and what evidence closes the data-core, application and receiving milestones? |
| [binding_site_design.md](binding_site_design.md) | Which revision-2 definition/structural-realization/ensemble model, public API, record/projection semantics and cross-component decisions are proposed before #111 implementation? |
| [binding_site_review.md](binding_site_review.md) | How does the audited second draft address every PeptideMT, PharmacophoreMT and TopoMT contribution, which concrete specimens/workflows can be reviewed, and what remains unqualified? |
| [archive/rename_bindingmt.md](archive/rename_bindingmt.md) | Which canonical identity/domain is received, what was tested, and which owners receive the remaining central adoption? |
| [README.md](README.md) | Where should a new developer start? |
| [PUBLIC_API.md](PUBLIC_API.md) | Which public operations/methods/errors exist, what work do they perform and which unit/ownership contracts apply? |
| [DEVELOPMENT.md](DEVELOPMENT.md) | How do I reconstruct the development setup, locate code and choose the appropriate checks? |
| [MACHINE_HANDOFF.md](MACHINE_HANDOFF.md) | What is the verified checkpoint, what remains, and which local resources need custody when moving to another machine? |
| [PRE_STABILIZATION_PLAN.md](PRE_STABILIZATION_PLAN.md) | What evidence is required for the complete Core-plus-Extended functional objective before stabilization? |
| [validation/panel_terminal_receiving_2026-11-11.md](validation/panel_terminal_receiving_2026-11-11.md) | Which original eight-case controls pass both unit policies for #558 maps/history, with which failed attempts and remaining preparation decisions? |
| [ROADMAP.md](ROADMAP.md#current-operational-plan) | What is the current work queue, distinct from checkpoint history? |
| [CORE_MVP_STATUS.md](CORE_MVP_STATUS.md) | Which of the 35 Core criteria have evidence, with which limits and owners? |
| [CORE_EXTENDED_COMPARISON.md](CORE_EXTENDED_COMPARISON.md) | What do Core C0–C6 and Extended E1–E5 include, and which pieces already exist? |
| [RELEASE_MILESTONES.md](RELEASE_MILESTONES.md) | How do evidence-based 0.x increments, functional delivery, stabilization and eventual 1.0.0 differ from an actual release? |
| [releases/0.2.0_candidate.md](releases/0.2.0_candidate.md) | What must close in both plans before selecting the `0.2.0` candidate, and which native baseline passed? |
| [releases/0.4.0.md](releases/0.4.0.md) | What does the private 0.4.0 source milestone cover, and where are the shared panel and exact-source evidence? |
| [releases/0.5.0_plan.md](releases/0.5.0_plan.md) | How do we deliver a portable comparative receptor-ensemble docking study and qualify the complete Core-plus-Extended workflows? |
| [releases/0.5.0_candidate.md](releases/0.5.0_candidate.md) | What passed on the exact 0.5.0 candidate and which evidence is still needed for admission? |
| [releases/0.5.0.md](releases/0.5.0.md) | Which checks ran on the tagged source and private wheel, and which results retain earlier producers? |
| [releases/0.1.0.md](releases/0.1.0.md) | What is the fixed private source candidate, its received evidence and its still-unpublished disposition? |
| [archive/qualify_same_state_rescoring.md](archive/qualify_same_state_rescoring.md) | Which bounded E1/#78 profile is accepted, with which original evidence, failures and remaining broader limits? |
| [archive/qualify_small_ligand_collection.md](archive/qualify_small_ligand_collection.md) | Which bounded E2/#81 collection, adverse control and empirical study order are accepted, and which broader scientific/public/full-plan gates remain? |
| [validation/e2_source_admission_2026-11-07.md](validation/e2_source_admission_2026-11-07.md) | Which two current ligand sources/interpretations are received, and what changed during conversion without restoring historical chemistry? |
| [validation/e2_preparation_receiving_2026-11-07.md](validation/e2_preparation_receiving_2026-11-07.md) | Which named rigid P59/P69 preparations, maps/H accounting/exports and independent saved receiving pass without restoring MM? |
| [validation/e2_native_collection_2026-11-07.md](validation/e2_native_collection_2026-11-07.md) | Which three-outcome/two-search collection and independent reader pass, preserving original poses, five-column native energies and four public scores, and which reference/scientific limits and failed guard attempt remain? |
| [pending_proposals/qualify_pose_comparison_and_clustering.md](archive/qualify_pose_comparison_and_clustering.md) | What is the next E3/#79 pose-comparison/clustering workflow, and which supported MolSysMT tools/composition must be received? |
| [validation/e3_provider_admission_2026-11-07.md](validation/e3_provider_admission_2026-11-07.md) | Which exact provider sources and P59/reference candidates were inspected, and why is E3 blocked before calculation? |
| [validation/e3_source_control_receiving_2026-11-08.md](validation/e3_source_control_receiving_2026-11-08.md) | Which H-policy and paired-control prefixes pass, why do both whole normal selections remain FAIL, and what lossless persistence route is needed next? |
| [validation/e3_geometry_provider_receiving_2026-11-08.md](validation/e3_geometry_provider_receiving_2026-11-08.md) | How do the delivered pairwise/clustering tools behave on independent controls, and why does pm/fs fail the inclusive-cutoff gate under MolSysMT #659? |
| [validation/e3_geometry_fix_receiving_2026-11-08.md](validation/e3_geometry_fix_receiving_2026-11-08.md) | How does the byte-identical original selection receive #659 in both unit policies, and which reference/common-frame/full E3 gates remain? |
| [validation/e4_view_editable_2026-11-08.md](validation/e4_view_editable_2026-11-08.md) | Do all eight original Python View/widget/native cells pass on current editable sources, and which original #80 criteria still need visible acceptance? |
| [validation/audit_resource_errors_2026-11-09.md](validation/audit_resource_errors_2026-11-09.md) | How do offline audits preserve resource failures and ordinary malformed-value reports without changing source/fixture/producer identities? |
| [archive/audit_coordinate_record_admission.md](archive/audit_coordinate_record_admission.md) | How do offline audits refuse Boolean/complex coordinates and admit canonical empty snapshots through the existing pose-reader schema? |
| [archive/audit_pose_identity_admission.md](archive/audit_pose_identity_admission.md) | How do offline audits validate current/historical identity and rank fields without false scalar agreement or array truth errors? |
| [validation/result_restore_2026-11-08.md](validation/result_restore_2026-11-08.md) | Which fixed-input restoration allocation savings and timing costs are received, with original/final compatibility evidence and explicit scope? |
| [archive/input_normalization_masks_resource_failures.md](archive/input_normalization_masks_resource_failures.md) | How do public molecular/quantity inputs preserve resource failures while retaining ordinary field diagnostics and exact provider causes? |
| [validation/public_api_namespace_2026-11-09.md](validation/public_api_namespace_2026-11-09.md) | How are all 13 public exception aliases, 33 source exports, exact snippets and affected source gates received without changing class identity or certifying earlier wheels? |
| [validation/record_wheel_editable_2026-11-09.md](validation/record_wheel_editable_2026-11-09.md) | Does the actual new private wheel receive all 67 runtime paths and current exception/audit APIs, preserving original source/artifact/support identities and remaining public/full scientific limits? |
| [validation/record_wheel_editable_2026-11-08.md](validation/record_wheel_editable_2026-11-08.md) | Which current record APIs pass in an actual private wheel with editable siblings, and how are the original wheel and corrected qualification descriptor distinguished? |
| [validation/e4_saved_analysis_admission_2026-11-07.md](validation/e4_saved_analysis_admission_2026-11-07.md) | What saved-analysis projection/scene recipe must be admitted before an E4 consumer/addon API? |
| [validation/e4_saved_carrier_receiving_2026-11-07.md](validation/e4_saved_carrier_receiving_2026-11-07.md) | What normal/pm-fs saved-carrier, Python Viewer and independent-reader evidence passes, which failures remain, and what binding API is next? |
| [validation/pose_interaction_binding.md](validation/pose_interaction_binding.md) | How do `bind_interactions`/`PoseInteractions` associate one original pose with its admitted carrier, and which source versus installed qualification remains? |
| [validation/e4_pose_binding_installed_2026-11-07.md](validation/e4_pose_binding_installed_2026-11-07.md) | Which exact new wheel passes real normal/pm-fs binding, full-carrier persistence and independent record checks, and which information-state/addon gates remain? |
| [validation/e4_native_unevaluated_2026-11-07.md](validation/e4_native_unevaluated_2026-11-07.md) | Which native unevaluated-family population passes, which positive-source persistence fails under MolSysMT #642, and which resource interruption remains? |
| [validation/e4_evidence_catalog_fix_2026-11-07.md](validation/e4_evidence_catalog_fix_2026-11-07.md) | Why is the published #642 fix still client-unreceived, which native builds were interrupted, and what artifact/hold is required? |
| [validation/scientific_panel_ligand_models_2026-11-07.md](validation/scientific_panel_ligand_models_2026-11-07.md) | Which source revisions and intended ligand/core models are declared, why does full anionic-reference receiving fail, how is provider #644 minimally reproduced, and what exact fix/admission precedes the next complete selection? |
| [validation/scientific_panel_provider_receiving_2026-11-07.md](validation/scientific_panel_provider_receiving_2026-11-07.md) | Which original panel occupancy/neutral CCD references/maps/assessments pass normal/pm-fs, using which exact private whole-provider wheel and failed attempts, and which scientific/terminal prerequisites still prevent preparation? |
| [validation/e5_timed_replay_2026-11-07.md](validation/e5_timed_replay_2026-11-07.md) | How does the complete stored representative 1IEP workflow reproduce in exact independent normal/pm-fs installations, with all six criteria received and all earlier failures preserved? |
| [validation/e5_native_replay_2026-11-07.md](validation/e5_native_replay_2026-11-07.md) | Which exact installed admission passes, why are both native attempts incomplete, where are all failures sealed, and what zero-search diagnostic must precede a fresh complete budget? |
| [validation/e5_installed_replay_2026-11-07.md](validation/e5_installed_replay_2026-11-07.md) | Which installed-attribution defect is fixed, what source/real staging evidence passes, and where does the later interrupted whole-workflow receiving resume? |
| [archive/qualify_independent_installed_reproduction.md](archive/qualify_independent_installed_reproduction.md) | Which original six E5 criteria are received, why is #83 resolved, and which broader scientific/public requirements remain? |
| [validation/e4_pose_interaction_view_installed_2026-11-07.md](validation/e4_pose_interaction_view_installed_2026-11-07.md) | Which new wheel passes eight real-provider View/native cells normal/pm-fs and independent saved-record checks, preserving the full original result? |
| [validation/pose_interaction_view.md](validation/pose_interaction_view.md) | How does `dmt.view(binding)` preserve the full result and one-pose geometry/analysis association, which source/DOM and actual installed checks pass, and which broader gates remain? |
| [pending_proposals/receive_docking_interaction_analysis.md](pending_proposals/receive_docking_interaction_analysis.md) | Which E4/#80 interaction receiving passes, and what remains for structured consumer/addon admission? |
| [validation/e3_h5msm06_reference_receiving_2026-11-09.md](validation/e3_h5msm06_reference_receiving_2026-11-09.md) | Which public0.6 reference readbacks pass complete unit-policy receiving, why are initial observer claims narrowed, and how are actual mechanics/reports/literal strings checked? |
| [validation/e3_saved_pose_study_2026-11-09.md](validation/e3_saved_pose_study_2026-11-09.md) | Which original three-pose frame/state/chemical comparison and clustering profile resolves E3, with what finite outcomes, failures and independent receiving? |
| [validation/declaration_and_io_receiving_2026-11-09.md](validation/declaration_and_io_receiving_2026-11-09.md) | How do preparation/problem snapshots detach only consumed declarations, preserve exact file-I/O failures and collect offline batch tests without importing an optional engine? |
| [validation/installed_offline_union_2026-11-10.md](validation/installed_offline_union_2026-11-10.md) | Does the complete original 26-module union pass in the actual new wheel, which 1,287 cases/four native exclusions are retained per policy, and how do origin/AST/support/resource witnesses authenticate? |
| [validation/current_0_1_0_preparation_2026-11-10.md](validation/current_0_1_0_preparation_2026-11-10.md) | Which current quickstart/source profile and native-build/origin gates are prepared for 0.1.0, what passes locally, and which exact-candidate work remains? |
| [validation/current_0_1_0_origin_receiving_2026-11-10.md](validation/current_0_1_0_origin_receiving_2026-11-10.md) | Which normal-policy cases pass before the virtual-module origin gate, what provider PR is qualified, and what exact receiving remains before the lightweight tag? |
| [releases/0.1.0_source_install.md](releases/0.1.0_source_install.md) | How does the source-assisted recipe use six exact development sources, and how are its actual fresh receiving and resource/closure limits recorded? |
| [releases/0.1.0_current.md](releases/0.1.0_current.md) | Which exact source target, four-minor receiving, source notice and public-package limits define the delivered lightweight 0.1.0 milestone? |
| [validation/installed_batch_current_2026-11-10.md](validation/installed_batch_current_2026-11-10.md) | Do all 45 original installed batch cases pass on the current cohort, with which native/resource/return-type witnesses and stored evidence? |
| [validation/installed_pose_audit_2026-11-10.md](validation/installed_pose_audit_2026-11-10.md) | Do all 48 original installed audit cases pass on the updated cohort, which tiny native calls and actual nm/addon boundaries apply, and how are the two failed stored readers preserved? |
| [validation/h5msm_v10_client_receiving_2026-11-10.md](validation/h5msm_v10_client_receiving_2026-11-10.md) | Which actual development source/native combination passes explicit 0.6-to-1.0 migration and ten client cases per policy, how is source provenance preserved, and which default/reference-binary/candidate gates remain? |
| [validation/installed_score_comparison_2026-11-10.md](validation/installed_score_comparison_2026-11-10.md) | Do all 54 original comparison cases pass in the actual installed consumer with the updated cohort, how are records/units/refusals/support verified, and what actual molecular/scientific work remains separate? |
| [validation/h5msm_p5_client_receiving_2026-11-10.md](validation/h5msm_p5_client_receiving_2026-11-10.md) | Which seven finite P5 cases pass per unit policy, how are typed data/maps/edit invalidation/unknown refusals independently authenticated, and which source/native/stable-format limits and original failures remain? |
| [validation/h5msm_p5_client_scope_2026-11-10.md](validation/h5msm_p5_client_scope_2026-11-10.md) | What reference/E3 evidence was already accepted by MolSysMT #256, how was the additional P5 client scope bounded, and where is its later experimental-0.6 receiving recorded? |
| [validation/installed_allocation_fixes_2026-11-10.md](validation/installed_allocation_fixes_2026-11-10.md) | Which genuine new private wheel receives #106/#107, how do all 305 installed cases per unit policy and actual payload/version identities verify, and which full/public/platform gates remain? |
| [validation/scoring_geometry_resource_errors_2026-11-10.md](validation/scoring_geometry_resource_errors_2026-11-10.md) | How does #107 preserve public scoring allocation exceptions and cleanup, which complete source/native controls pass, and what was its original artifact boundary? |
| [validation/source_scoring_evidence_2026-11-10.md](validation/source_scoring_evidence_2026-11-10.md) | Which complete fresh-score audit/saved-comparison modules pass, which provider reads are actually required, and how are source origins, old observations and #107 kept separate? |
| [validation/batch_os_allocation_fix_2026-11-10.md](validation/batch_os_allocation_fix_2026-11-10.md) | How does #106 propagate OS allocation failures while preserving ordinary item errors, which red/green source/native controls pass, and which installed/origin metadata remains unavailable? |
| [validation/installed_execution_boundaries_2026-11-10.md](validation/installed_execution_boundaries_2026-11-10.md) | Which complete batch/refusal selections close the earlier live exclusions, how are failure isolation/native exports checked, and which fresh audit/public gates remain? |
| [validation/installed_fixed_score_2026-11-10.md](validation/installed_fixed_score_2026-11-10.md) | Which admitted installed scoring/record controls and portable notebook profiles pass, how do bad identity/missing captures stop, and which original/native/public limits remain? |
| [archive/portable_fixed_pose_scoring_notebook.md](archive/portable_fixed_pose_scoring_notebook.md) | How does #105 remove developer-checkout assumptions while preserving exact inputs, public admission and historical qualification? |
| [validation/installed_live_reader_2026-11-10.md](validation/installed_live_reader_2026-11-10.md) | Which actual installed native reader controls pass, how are one-CPU calls and binary/input/output identities checked, and which partial-reference/public gates remain? |
| [validation/installed_results_2026-11-09.md](validation/installed_results_2026-11-09.md) | Which unchanged-wheel result/materialization/reader populations pass, how are the exact user cells received without a kernel, and which live/public gates remain? |
| [validation/installed_reconstruction_2026-11-09.md](validation/installed_reconstruction_2026-11-09.md) | How does #104 preserve independent native copies, which new-wheel/source-only #675/#677 populations pass, and which original failures and distribution limits remain? |
| [validation/installed_small_fixtures_2026-11-09.md](validation/installed_small_fixtures_2026-11-09.md) | Which native small-fixture controls actually execute, how is #103 corrected across caller units, and what remains before a new installed pass? |
| [validation/installed_collection_2026-11-09.md](validation/installed_collection_2026-11-09.md) | How do all 2,593 installed cases collect with declared shared helpers, what offline cases actually execute, and which optional-tool/provenance/platform limits remain? |
| [validation/ci_source_alignment_2026-11-09.md](validation/ci_source_alignment_2026-11-09.md) | How are current and frozen CI contexts separated, which source/bootstrap guards pass, and why does actual SSH installed-context receiving remain partial under MolSysSuite #178? |
| [validation/record_wheel_inputs_2026-11-09.md](validation/record_wheel_inputs_2026-11-09.md) | Which single original private wheel receives current input APIs in1,267 tests per policy, how are unshipped fixture imports corrected, and which initial failures and public/full installed limits remain? |
| [reporting_protocol.md](reporting_protocol.md) | How are owning issues, active reports, indexes and archived resolutions maintained? |
| [pending_bugs/README.md](pending_bugs/README.md), [pending_proposals/README.md](pending_proposals/README.md), [archive/README.md](archive/README.md) | Where is the generated issue-backed inventory of open work and resolved history? |

The root [AGENTS.md](../AGENTS.md) and synchronized
[MOLSYSSUITE_GUIDE.md](../MOLSYSSUITE_GUIDE.md) govern contributor actions.
Provider-owned root guides are read-only copies, not local policy forks.

## Scientific design and implementation

| Document | Primary question |
|---|---|
| [VISION.md](VISION.md) | What should BindingMT become? |
| [DESIGN_PRINCIPLES.md](DESIGN_PRINCIPLES.md) | What must implementation not accidentally violate? |
| [SCIENTIFIC_SCOPE.md](SCIENTIFIC_SCOPE.md) | What is NOW, DESIGNED FOR, or a HORIZON? |
| [MOLSYSSUITE_CONTRACT.md](MOLSYSSUITE_CONTRACT.md) | What does BindingMT inherit and what must be delegated to MolSysMT or another provider? |
| [GLOSSARY.md](GLOSSARY.md) | What do the central terms mean? |
| [SCIENTIFIC_MODEL.md](SCIENTIFIC_MODEL.md) | What scientific concepts must BindingMT represent? |
| [binding_free_energy_design.md](binding_free_energy_design.md) | How should BindingMT introduce MM/GBSA with OpenMM and prepare for PBSA, standard-state calculations and model inference? |
| [binding_free_energy_implementation_plan.md](binding_free_energy_implementation_plan.md) | How do I receive reported MM/GBSA components today, and what remains for a qualified protein–ligand calculation? |
| [MM/GBSA study](mm_gbsa_openmm_study.md) | Which OpenMM changes are worth testing, what did grouped queries save, and how will we assess ligand preferences on L99A? |
| [Periodic L99A models](validation/data/free_energy_solvated_2026-12-15/README.md) | How do I verify the initial 181L and 187L water boxes and recover the dry solute before sampling? |
| [Solvent relaxation](validation/data/free_energy_solvent_2026-12-26/README.md) | Did the solvent move while the ligand, protein and box stayed fixed? Did either run converge? |
| [Projected L99A starts](validation/data/free_energy_solvent_2026-12-26/README.md#projected-starts) | Which positions satisfy the original constraints and which checks precede the [proposed cost pilot](mm_gbsa_openmm_study.md#paired-cost-pilot)? |
| [MM/GBSA execution](validation/data/free_energy_execution_2026-12-14/README.md) | How do I run either query mode on Reference or CUDA double, read 0.3 results and check the five starting structures? |
| [Matched lysozyme–p-xylene example](validation/data/free_energy_lysozyme_positive_2026-12-02/README.md) | How do I reproduce the molecular MM/GBSA endpoint, reopen the result and exercise both parameter-inheritance controls? |
| [Four lysozyme–p-xylene geometries](validation/data/free_energy_lysozyme_relaxation_2026-12-02/README.md) | How much does relaxation change the endpoint, and how do I reproduce the CUDA, Reference and AMBER checks or reopen the four-frame result? |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Where is the current code, and which architecture diagrams remain conceptual? |
| [ENGINES.md](ENGINES.md) | How do Vina and future backends/providers fit? |
| [MVP.md](MVP.md) | What workflows define the Core and Extended MVPs? |
| [VALIDATION_STRATEGY.md](VALIDATION_STRATEGY.md) | How do we distinguish software correctness from scientific validity? |
| [MOLSYSSUITE_INTEGRATION.md](MOLSYSSUITE_INTEGRATION.md) | How does BindingMT interact scientifically with sibling components? |
| [MOLSYSVIEWER_INTEGRATION.md](MOLSYSVIEWER_INTEGRATION.md) | What does the existing addon do, and what remains unaccepted in real visual use? |
| [IMPLEMENTATION_STRATEGY.md](IMPLEMENTATION_STRATEGY.md) | How should a contributor advance accepted workflows without repeating bootstrap or overengineering? |
| [SCIENTIFIC_HORIZONS.md](SCIENTIFIC_HORIZONS.md) | Which future scientific directions must remain possible? |
| [DECISIONS.md](DECISIONS.md) | Which architectural/scientific choices have actually been made, and why? |

## Workflow evidence and qualification

| Document | Primary question |
| --- | --- |
| [library_audit_2026-11-04.md](library_audit_2026-11-04.md) | What did the 2026-11-04 audit conclude about technical correctness, scientific approach and improvement priorities? |
| [human_workflow_review.md](human_workflow_review.md) | Which installed public-operation walkthroughs are delivered, with which original producers and limits? |
| [validation/installed_result_inspection.md](validation/installed_result_inspection.md) | How can an installed-package user inspect saved results with explicit trust, units and recovery limits? |
| [validation/installed_3ptb_preparation.md](validation/installed_3ptb_preparation.md) | How can an installed-package user reproduce the declared preparation and admit a plan without executing Vina? |
| [validation/installed_3ptb_execution.md](validation/installed_3ptb_execution.md) | How does the registered two-search demonstration execute and inspect saved records? |
| [validation/installed_3ptb_execution_registration.md](validation/installed_3ptb_execution_registration.md) | Which population, controls and failure policy were fixed before those searches? |
| [validation/installed_3ptb_evaluation.md](validation/installed_3ptb_evaluation.md) | How are saved poses evaluated over nine observed heavy atoms while preserving full results? |
| [validation/installed_3ptb_evaluation_registration.md](validation/installed_3ptb_evaluation_registration.md) | Which atom population, positional criterion and unit-policy receiving were fixed before RMSD? |
| [validation/scoring_reference.md](validation/scoring_reference.md) | What native reference convention and audit evidence apply to fixed scoring, independently of comparison permission? |
| [validation/installed_3ptb_interactions.md](validation/installed_3ptb_interactions.md) | What passes in the bounded provider-owned interaction workflow, and which failures, original files and interface limits remain? |
| [validation/installed_3ptb_interactions_hosted_registration.md](validation/installed_3ptb_interactions_hosted_registration.md) | Which exact inputs, unit profiles, budgets and amendments preceded hosted interaction receiving? |
| [validation/public_candidate_readiness.md](validation/public_candidate_readiness.md) | Which reviewed public files cover required behavior, and which actual delivery gates remain? |
| [validation/player_notifications_receiving.md](validation/player_notifications_receiving.md) | How was delivered MolSysViewer #291 received in controlled source/private installations? |
| [View migration](checkpoints/2026-12-25_view.md) | Which sources passed molecular view reuse, pose and reference handling, panel subscriptions and the saved 3PTB filter? |
| [validation/public_viewer_receiving.md](validation/public_viewer_receiving.md) | Why did the reviewed public Viewer 0.24.0 build 1 fail that addon profile? |
| [validation/installed_validator_receiving.md](validation/installed_validator_receiving.md) | Does the shared multi-root verifier protect the actual private installed core/addon, and which candidate gates remain? |
| [validation/installed_support_receiving.md](validation/installed_support_receiving.md) | How are unshipped scientific helpers isolated and what did the private installed receiving qualify? |
| [validation/scientific_evidence_overview_2026-11-04.md](validation/scientific_evidence_overview_2026-11-04.md) | Which finite recovery/ranking outcomes are supported by frozen records, and what do E1–E11 still not establish? |
| [validation/evidence_publication_policy.md](validation/evidence_publication_policy.md) | Who maintains evidence, how is it published now, and when should presentation/storage/reruns be reconsidered? |
| [validation/scientific_panel_plan_0.4.0.md](validation/scientific_panel_plan_0.4.0.md) | What must 1HSG/MK1 and 1STP/BTN pass before a search, how is the panel executed, and what evidence closes 0.4.0? |
| [validation/scientific_panel_checkpoint_2026-11-30.md](validation/scientific_panel_checkpoint_2026-11-30.md) | Which assemblies and models were verified, what did the first search and relocated readback establish, and where should the 0.4.0 panel resume? |
| [validation/scientific_panel_design_2026-11-04.md](validation/scientific_panel_design_2026-11-04.md) | Which two new candidate cases and controlled matrix are proposed, and what must be admitted before searching? |
| [validation/scientific_panel_admission_2026-11-04.md](validation/scientific_panel_admission_2026-11-04.md) | What did MolSysMT observe in the four acquired source files, and which chemistry/environment decisions still prevent search admission? |
| [validation/scientific_panel_environment_2026-11-04.md](validation/scientific_panel_environment_2026-11-04.md) | What do provider water/ligand/terminal queries establish, and which CCD-template and terminal-chemistry prerequisites remain? |
| [validation/scientific_panel_environment_disposition_2026-11-25.md](validation/scientific_panel_environment_disposition_2026-11-25.md) | Which groups are selected for the panel preflight, which stay in the reference, and how was the extraction correspondence checked? |
| [validation/panel_template_assessment_2026-11-25.md](validation/panel_template_assessment_2026-11-25.md) | Which ligand templates pass read-only assessment, and which atoms still prevent complete protein correspondence? |
| [validation/panel_terminal_completion_2026-11-25.md](validation/panel_terminal_completion_2026-11-25.md) | Which terminal atoms were generated, how did the native maps and readback validate, and where is the occupancy loss tracked? |
| [validation/panel_chain_assessment_2026-11-25.md](validation/panel_chain_assessment_2026-11-25.md) | Which chains pass the read-only compatibility check, what does the evidence cover, and where should panel admission resume? |
| [pending_proposals/qualify_openplbind_references.md](pending_proposals/qualify_openplbind_references.md) | Which OpenPLBind v2 inputs were verified and what remains before case admission and selective public access? |
| [pending_proposals/evaluate_multiple_docking_modes.md](pending_proposals/evaluate_multiple_docking_modes.md) | Can distinct docking modes improve ligand ranking, and what would justify empirical or thermodynamic aggregation? |
| [validation/scientific_panel_terminal_probe_2026-11-04.md](validation/scientific_panel_terminal_probe_2026-11-04.md) | What does native OXT completion return on the 1HSG control, and which exact reconstruction-map/history boundary remains in MolSysMT #558? |
| [validation/molecular_plausibility_inventory_2026-11-04.md](validation/molecular_plausibility_inventory_2026-11-04.md) | Which molecular checks already have provider primitives, and what reusable assessment contract is requested in MolSysMT #555? |
