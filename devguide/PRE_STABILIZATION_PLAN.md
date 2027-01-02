# Core and Extended delivery before stabilization

The [1 January checkpoint](checkpoints/2027-01-01_water_transfer.md) pauses before the
next search group. The 7U2Z wider region is registered and the 1IEP dry
receptor has passed its preparation checks. The outstanding preparation
step is the 1IEP ligand conversion and map. Current source qualification
for the parked evaluator is pending.

Continue [scientific work](ROADMAP.md#current-operational-plan) with local
editable installations. The maintainer deferred installation qualification
while the suite is in development.
The [28 December estimate](checkpoints/2026-12-28_progress.md) assigns
12 of 15 points for local functional coverage. All **eight practical
water objectives** have a local demonstration after the [1IEP comparison](validation/data/iep_transfer_2026-12-29/README.md).
Independent scientific qualification across pockets remains open.

[BindingMT #2](https://git.uibcdf.org/MolI/bindingmt/issues/2) now
supports [explicit fixed-water receptors](../examples/binding_cases/fixed_waters.md)
in development. The [320 focused tests and reference checks](validation/data/fixed_waters_2026-12-28/README.md)
cover the rigid receptor and preparation record. The [matched comparison](../examples/binding_cases/compare_fixed_waters.md)
checks captured searches, including changed receptor and ligand controls.
674 focused tests passed. The [method review and 1UW6 check](validation/water_docking.md)
support using existing Vina AD4 tools in a separate workflow.
The [map validator and probe replay](validation/data/autodock4_maps_2026-12-28/README.md)
matched all 19 files, reproduced the upstream raw output and found
six candidate oxygen positions with ordinary Vina scoring. The focused
regression selection passed 453 tests.
The [probe summary and dry AD4 control](validation/data/water_probes_2026-12-28/README.md)
now have 484 passing focused tests. The larger search recovered both
positions shared between 1UW6 and 5BP0, with more unmatched sites.
Separate the effects of the two sampling parameters and evaluate
other pockets before recommending a water selection.
[MolSysMT #807](https://git.uibcdf.org/MolI/molsysmt/issues/807)
delivered [the explicit W reader](validation/data/water_probes_2026-12-28/README.md#receiving-the-hydrated-reader).
The projected ligand and both paired raw outputs matched the original
hashes. The [prepared-to-crystal check](validation/data/nct_2026-12-28/README.md)
evaluated 23 poses in the common receptor frame. The
[paired comparison](../examples/binding_cases/paired_redocking.md)
retains which seeds changed outcome. The [fixed-pose comparison](validation/data/nct_2026-12-28/ranking.md)
found four gains at 2 Å and three increases in first-pose RMSD under
both candidate rules. The [configured Vina backend](../examples/binding_cases/ad4_docking.md)
reproduced both external seed-123 controls with AD4 scoring. The
[site classifier](../examples/binding_cases/water_sites.md) recovered
three retained rows and one displacement. Its 1,065 focused tests
passed. [1IEP](validation/data/iep_transfer_2026-12-29/README.md) added
six paired-arm searches under the [registered rules](validation/water_docking.md#independent-pocket-protocol).
The [geometry check](validation/data/water_screen_2026-12-31/README.md)
found eight geometric candidates among 36 retained rows across both
pockets. The three recurring oxygen matches fall outside that set.
[The comparison and source checks](validation/data/docking_workflows_2026-12-31/README.md)
join decisions by seed and pose, preserving missing references. The
[classifier, evaluator, comparison and core measurement](pending_proposals/recorda_review.md)
offer optional native Recorda capture. [The next checks](validation/data/docking_followup_2026-12-31/README.md)
cover ligand motion and pose handoff. [Core motion](pending_proposals/compare_core_constrained_water_poses.md)
uses supplied axes and an external relaxation study. Reopen the 24
endpoints and eight free repeats in PharmacophoreMT. Review convergence and chemistry
before interpreting contacts. Complete the six-target preparation
before testing water policies. The [first versus later pose protocol](archive/independent_redocking_panel.md)
reserves the 18 dry slots. The [two-table exercise](validation/data/docking_followup_2026-12-31/README.md#blind-exchange-control)
passes on artificial coordinates. [The real receiver input](validation/data/independent_panel_2026-12-31/README.md)
has nine returns and nine unavailable slots. [The committed comparison](validation/data/panel_outcomes_2026-12-31/README.md)
reproduced all decisions and found no later-only recovery. Pocket and
series independence remain uncertain. [The separate water comparison](validation/data/water_methods_2026-12-31/README.md)
checks explicit H/556, a repeated probe site and two AD4 controls.
[The region study](validation/data/pocket_water_2027-01-01/README.md) defines two cases
from written receptor atoms. The narrower 7U2Z region missed
the H/556 positive control, and 1IEP recovered one oxygen.
The follow-up needs broader receptor-defined coverage and
ligand recovery on a second target. The grouping, selector,
screen and recovery comparison offer native Recorda capture.
Preserve the
paired start alongside the original convergence failure.
The [source repeat](validation/data/docking_followup_2026-12-31/README.md#source-qualification)
passed 4,822 tests without skips. Hosted evidence remains open.

The [private 0.5.0 source](releases/0.5.0.md) at `e4bba9a4` passed the
Linux Python 3.14 suite with 4,559 tests and zero skips. The
[installed checks](validation/data/source_0_5_0_2026-12-27/README.md)
include separate offline and live [local interface retrieval](archive/local_interface_search.md).
The [separate installation review](validation/data/installation_2026-12-27/README.md)
reconstructed eight provider identities and passed 180 wheel cases and
26 source cases on an isolated Linux 3.14 base. The declared CI revisions
predate the tested `View` integration. Platform coverage and public
delivery remain open.

The [private source review](releases/0.5.0_private_review.md) stays at its measured revision.
It maps each Core and Extended criterion to its original evidence and
the checks on `b12b1c07`. The [focused runs](validation/data/candidate_2026-12-27/README.md)
covered all 26 earlier skips on source and wheel, reopened E1–E3 and
1IEP and reproduced the experimental Reference endpoint in both
environments. Independent native 1IEP replay stays with `a127e0db`.

The [saved-panel diagnostics](validation/data/panel_diagnostics_2026-12-26/README.md#results-on-the-frozen-panel)
found no later-only recoveries across 24 searches. Both observed
geometries triggered the 0.04 nm overlap screen. Keep this measurement
diagnostic. The [7U2Z reference](validation/data/openplbind_7u2z_2026-12-26/README.md)
had zero overlaps at that threshold and passed the identity and
translation checks. The independent dry search missed at 2 Å for
all five poses. Its closest pose was already ranked first.
The [7U2Z overlay](validation/data/openplbind_7u2z_review_2026-12-27/README.md)
found overlaps with H/556 and H/565 in each dry pose. The comparison
used fixed deposited oxygens. The [three-water receptor](validation/data/openplbind_7u2z_shell_2026-12-27/README.md)
retained all nine water atoms and preserved the dry protein rows.
In the [four registered pairs](validation/data/openplbind_7u2z_pairs_2026-12-27/README.md)
only the three-water input recovered L7C in every block. At rank one it
retained 36 of 45 observed contacts, versus 20–21 dry. All 34 poses
replayed. The [first-pose comparison](validation/data/openplbind_7u2z_contacts_2026-12-27/README.md)
found 19 consistently restored pairs, eight on the fluorophenyl group,
and four consistent losses. Keep the pilot separate and the conclusion
specific to this site.

The [7QC5 reference](validation/data/openplbind_7qc5_2026-12-27/README.md)
preserves both orientations of AQI at the indexed site. Each has
59 protein pairs across 15 residues. Changing the Ser117 alternative
leaves 59 pairs but replaces four. BindingMT retained the primary
coordinates with source-first resolution on `942c8483`. The
[MolSysMT correction](validation/data/openplbind_7qc5_2026-12-27/README.md#provider-confirmation)
reproduced the same coordinates in either order on `b003b8a3`.

The [7LA9 dimer](validation/data/openplbind_7la9_2026-12-27/README.md)
places 60 protein atoms in the XR7 footprint. Both chains contribute.
Water, EDO and ion comparisons are independent records. The
[chemical reference checks](validation/data/openplbind_chemical_references_2026-12-27/README.md)
confirmed MolSysMT's XR7 diagnostic and the direct L7C comparison.
All 26 contacting residues have the expected heavy atoms. Eight
XR7 aromaticity declarations still conflict. A [separate neutral
model](validation/data/openplbind_xr7_model_2026-12-27/README.md) preserves the 61 observed
positions. All six receptor variants retain all 115 contact pairs.
The [Leu164 comparison](validation/data/openplbind_7la9_leu164_2026-12-27/README.md)
kept the site fixed and replaced two observed E positions only on
model copies. One additional geometry passed the 0.35 Å local
screen. The [solvent study](validation/data/openplbind_7la9_solvent_2026-12-28/README.md)
found a water near Tyr97 and XR7 on each of the six chains in the
three author dimers. The site definition stays fixed. The [fit
and preparation check](validation/data/fixed_waters_2026-12-28/README.md#limits-of-observed-oxygen-positions)
leaves [terminal chemistry](pending_proposals/qualify_openplbind_references.md#acceptance-and-next-action)
open. The earlier [cookbook](../examples/binding_cases/solvent.md)
and 514 focused tests passed locally. No full suite or hosted workflow ran.

The [1SUX pilot](archive/compare_reported_binding_sites.md)
keeps ROAD and Q-BioLiP membership distinct while comparing the same
BTS occurrence. It covers partial mapping and incompatible ligand
controls. [Applying both rules](validation/data/site_1sux_rules_2026-12-27/README.md)
accounts for A Phe75 with a 3.975552 Å carbon pair against a 3.90 Å
radius limit. Keep the exact database production details unverified.
These case scripts consume MolSysMT's public molecular operations.
The [DepDigest correction](archive/receive_depdigest_tracing_guide.md)
changes documentation only. Keep the current requirements and review
the migration notes before adopting a new runtime.

The [View migration](checkpoints/2026-12-25_view.md) passed 124 focused
tests and the reordered 3PTB Python check. The integrated source passed
4,466 tests with 26 missing-input skips. Its installed development pair
restored both 3PTB files and all four 181L entries through Python.
All six selections opened and reopened on the
[View-compatible host](validation/e4_qt_final_walkthrough.md#view-compatible-receiver)
with the expected frame, coverage and table layout. The
[earlier private target](checkpoints/2026-12-26_candidate_review.md#private-source-selection)
is `3611a93c`. The [installed viewer](validation/data/candidate_2026-12-26/README.md#jupyterlab-walkthrough)
needed explicit workspace selection and retained an obsolete edit target.
The [source retest](checkpoints/2026-12-26_candidate_review.md#viewer-panel-retest)
passed both cases on MolSysViewer `7f5339cf`. Its wheel still requested
two mounts on entry. The [revised wheel](checkpoints/2026-12-26_candidate_review.md#private-viewer-wheels)
at `3cd17c6d` requested one. The [integrated viewer](checkpoints/2026-12-26_candidate_review.md#integrated-viewer)
also requested one, but exposed a separate double mount when opening
a saved file from Studio. The [successor at b12b1c07](checkpoints/2026-12-26_candidate_review.md#corrected-source)
passed the full Linux source suite and both notebook transitions
on the integrated viewer. Reassess the proposed source and the camera
readback when the release resumes.
A minimum supported viewer version still
requires a compatible published pair.

The [experimental interface search reader](validation/data/interface_search_2026-12-15/README.md)
was independently replayed by TIMs at `6adac575`. All 310 comparisons,
210 assignments and 420 chain alignments matched. Marking the batch
truncated changed the 100 missing comparisons to `indeterminate`.
The new [extraction replay](validation/data/interface_search_2026-12-15/README.md#check-extraction-evidence)
verified 62 extracted query sides. All ten queries without hits had two
sides. The [new local search](validation/data/interface_search_2026-12-27/README.md)
measured the twenty reference sides independently. The two executable
digests differ. All historical spans fit the assigned axes. The
experimental runner keeps full-chain residue mapping unresolved.

Review [the local candidate evidence](checkpoints/2026-12-14_candidate_review.md)
separately from exact-tag, hosted and platform qualification. Keep the
[TIMs diagnostics](checkpoints/2026-12-14_candidate_review.md#tims-review)
and the [signed pair example](../examples/interface_energy_contributions.md)
available for interpretation. Praxis owns the next series integration.

The [MM/GBSA study](mm_gbsa_openmm_study.md) measured a 33.6% reduction
in Reference query time on four archived frames. The [subsequent implementation](validation/data/free_energy_execution_2026-12-14/README.md)
changes the default query and adds CUDA double. The December 26 wheel
passed the Reference controls, with CUDA as an archived comparator.
The [clean b4b69e3b replay](validation/data/free_energy_execution_2026-12-14/README.md#pinned-execution-on-ixtlilton)
passed the four numerical cases and 53 focused tests. The [MolSysMT follow-up](validation/data/free_energy_execution_2026-12-14/README.md#receiving-mapped-partners-and-polar-obc2)
recovered 60 terms and 20 signed differences, with separate polar and ACE
diagnostics. The [observed-chain pilot](validation/data/free_energy_parents_2026-12-14/README.md)
verified the 181L and 187L exports and all four partner projections.
The two receptor cross-checks and two negative carbon exchanges passed.
The [terminal comparison](validation/data/free_energy_tail_2026-12-14/README.md) includes two new
full-length models and four converged H-only relaxations. The [static
controls](validation/data/free_energy_static_2026-12-15/README.md) converged in 189–237 iterations.
All 24 role comparisons and eight signed differences passed for MM
and polar GB. ACE remains specific to OpenMM in this test. Both
[periodic inputs](validation/data/free_energy_solvated_2026-12-15/README.md)
passed parameter inheritance, neutralization and solute recovery.
The [one-iteration solvent checks](validation/data/free_energy_solvent_2026-12-26/README.md)
kept both solutes and boxes fixed. Neither minimization converged.
The [longer tests](validation/data/free_energy_solvent_2026-12-26/README.md#results-and-decision)
measured the displacement on restoring constraints and reached 2,048
callbacks without convergence. The [paired extension](validation/data/free_energy_solvent_2026-12-26/README.md#paired-extension)
converged in 2,295 and 2,282 iterations. Both [projected starts](validation/data/free_energy_solvent_2026-12-26/README.md#projected-starts)
passed all constraint and detached restraint checks. Review the
[two discarded trials](mm_gbsa_openmm_study.md#paired-cost-pilot)
before budgeting the proposed six replicas. Dynamics, the exact assay
termini and sampling precision remain open.

The [area comparison](checkpoints/2026-12-14_tims_area_matching.md)
found no near and discordant pair within 5% among 88 relaxed and 248
distinct grid comparisons. Defer further Sc work. A future test of
discrimination at comparable area would need an independent archive.

In the [TcTIM panel](checkpoints/2026-12-14_tctim_orientations.md),
two within-seed Sc comparisons reversed after a common rotation.
Retain both copy assignments and the chemical strata.

The [capped-chain control](checkpoints/2026-12-14_terminal_caps.md)
covers single comparisons, ordered pairs and series. TIMs reproduced
the lysozyme comparison in Praxis. Multi-frame support has BindingMT
coverage pending independent Praxis series reception.

The [pair-area study](pending_proposals/interface_contact_areas.md)
uses the classic Voronota executable only in validation. Replay
the complete and partial controls with TopoMT before API adoption.

The [interface energy contract](archive/interface_energies.md)
covers one geometry and comparison across explicitly mapped runs.
TIMs confirmed the 54 reports, four comparisons and negative identity
controls for [#116](https://git.uibcdf.org/MolI/bindingmt/issues/116).
Keep direct nonbonded contributions separate from binding free energy.
The [optional coverage control](checkpoints/2026-12-14_candidate_review.md#optional-cell-coverage)
passed on MolSysMT `75bbb6a46`. The full source run stays on `2611a71c6`.

The [rigid trial contract](archive/rigid_body_trials.md)
matched 84 individual MolSysMT readings. TIMs verified 24 additional
trials. BindingMT replayed the published reports and resolved
[#115](https://git.uibcdf.org/MolI/bindingmt/issues/115). Keep the local
refinement policy in [#113](https://git.uibcdf.org/MolI/bindingmt/issues/113)
separate from screening.

The [bounded pairwise API](archive/pairwise_interface_models.md)
passed 134 focused checks. TIMs confirmed 30 OvTIM comparisons in [#114](https://git.uibcdf.org/MolI/bindingmt/issues/114).
Praxis owns the review of relaxed preparations and admission.

Start with the [December 11 audit](checkpoints/2026-12-11_audit.md).
The [first mechanical control](checkpoints/2026-12-12_interface_mechanics.md)
passed reciprocity and finite spring checks. The [S100A6 observations](checkpoints/2026-12-14_s100a6_motion.md)
agree on the opening sign but the tangent underestimates its magnitude.
The [MalK contraction control](checkpoints/2026-12-14_malk_motion.md)
gave higher directional agreement for the predeclared domain load in all
48 settings. Retain the disagreement with the original contact distances
in the Praxis review. No public prediction route follows from this case.

TIMs received the [same-axis profile](checkpoints/2026-12-11_same_axis.md#praxis-receipt)
for rotamers, rigid motion and dry minimization. The separate
[rigid-body controls](checkpoints/2026-12-11_rigid_body.md#praxis-receipt)
covered 12 and 24 attempts. Scientific review remains in Praxis.
The [1TCD replay](checkpoints/2026-12-11_interface_changes.md) now checks
mapped distances, buried area and exposure under known relative motion.
The [mapped 1TCD series](checkpoints/2026-12-11_interface_ensemble.md)
received the ElastNetMT archive. TIMs reproduced both original reports
and the [comparison across densities](checkpoints/2026-12-11_burial_sampling.md#independent-comparison-receipt).
The [sampling controls](checkpoints/2026-12-11_burial_sampling.md)
leave the direction of the positive endpoint unresolved even at 3,840 points.
Check that the Praxis protocol preserves this limit in its own replay.
Selection, further mode grids and scientific admission belong to Praxis.
TIMs reproduced the [two public interface routes](checkpoints/2026-12-11_praxis_interfaces.md).
Keep the three-model diagnostics separate from the single retained model
for each sequence. Praxis owns admission.
The [reference controls](checkpoints/2026-12-11_reference_interface.md)
check both copy assignments for TcTIM and a displaced non-TIM complex.
Both complete JSON reports reproduced from the retained H5MSM candidates.
TIMs received both assignments in [Praxis](checkpoints/2026-12-11_reference_interface.md#praxis-receipt).
Use 1TPD to assess agreement with placement and 1TCD to assess same-target
recovery. Prospective validation remains open in Praxis.
For [shape complementarity](pending_proposals/interface_shape.md), the
[matched controls](checkpoints/2026-12-12_shape_controls.md) show sensitivity
to orientation and density. Review surface maps with TopoMT and resolve
provider provenance before considering adoption.
The [1TCD series notebook](../examples/1tcd_interface_ensemble.ipynb)
uses an archived proposal set. See the [original reports](checkpoints/2026-12-11_interface_ensemble.md#retained-evidence)
and the [sampling controls at 0ce915fd](checkpoints/2026-12-11_burial_sampling.md#retained-evidence).

The [pilot handoff](checkpoints/2026-12-05_pilot_handoff.md) records the
scope for closing the current development phase and resuming with a real case.

The [Praxis template placement case](archive/rigid_template_complex_placement.md)
exercises rigid placement from explicit partners and known template chains,
with per-occurrence maps and provider fit diagnostics. Its strict route was
received in Praxis. The [opt-in invariant profile](archive/invariant_template_complex_placement.md)
records full-axis sequence evidence, fitted pairs and coverage. Praxis
confirmed technical receipt and owns scientific review.

The [0.5.0 work plan](releases/0.5.0_plan.md) sets the evidence and order
for the complete functional objective and the comparative 181L docking
study. The integrated source has reopened the first matched 181L
search pair and recovered the E4 browser inputs. The [completed 181L study](validation/data/site_ensemble_181l/docking_comparison_2026-12-03/README.md)
contains 28 verified native searches and four named entries. Both benzene
arms recovered both paired blocks. The [Studio style and usability review](MOLSYSVIEWER_INTEGRATION.md#studio-style-and-usability)
sets the visual and keyboard criteria for the remaining live E4 work.
Docking Explorer follows System's separation of inspection and selection
and keeps the active pose and saved coverage above its results list.
The capture notebooks use the verified MolSysViewer height-only API with
provider revision `6f85283a`.
[Notebook evidence](validation/data/studio_notebook_dimensions_2026-12-04/README.md).

The direct-opening review received saved associations, native filtering
and overlay cleanup in Chromium. Reuse its inputs and observed states in
the candidate walkthrough. The
accepted E1, E2, E3 and E5 cases supply the rest of the Extended walkthrough
and the independent receiving controls. [Candidate walkthrough](releases/0.5.0_plan.md#run-the-candidate-walkthrough) ·
[Direct-opening receipt](validation/data/e4_direct_open_2026-12-03/README.md) ·
[181L paired study](validation/data/site_ensemble_181l/docking_pair_2026-12-03/README.md) ·
[E4 inputs](validation/data/e4_browser_2026-12-03/README.md).

The [candidate qualification](releases/0.5.0_candidate.md) records the
installed readback of 181L, 1IEP, E1 through E3 and the Reference MM/GBSA
control alongside all 35 Core criteria. The identified source passed the
complete Linux Python 3.14 suite with 4,274 passes and 26 expected skips.
The candidate-specific 1IEP replay and the fixed-camera 3PTB PNG pair
passed. The [final desktop walkthrough](validation/e4_qt_final_walkthrough.md#received-in-qt-on-2026-12-05)
also passed with Viewer `843b802f` in offscreen Sabueso Qt. Both original
3PTB files and all four named 181L entries restored their tables. Score
inspection and native filtering passed on 3PTB.
The [integrated Sabueso revision](validation/e4_qt_final_walkthrough.md#integrated-sabueso-replay)
`19d9ce72` is the current H5BDM pin after repeating reordered 3PTB and all
four 181L entries.
The [narrow table follow-up](validation/e4_qt_final_walkthrough.md#narrow-table-follow-up)
reopened 3PTB with single-line table headings and IDs at 337 px.
[Sabueso #154](https://git.uibcdf.org/MolI/sabueso/issues/154) ·
[MolSysViewer #390](https://git.uibcdf.org/MolI/molsysviewer/issues/390).

The [Binding Free Energies plan](binding_free_energy_implementation_plan.md)
defines an experimental 0.5.0 extension with its own evidence. Its first
milestone is a received OpenMM MM/GBSA operation and a reproducible
protein–ligand endpoint example. The [numerical control](validation/data/free_energy_reported_2026-12-02/README.md)
exercises the implemented role manifest, arithmetic and detached result
through the public API. The [molecular receiving record](validation/data/free_energy_lysozyme_2026-12-02/README.md)
cross-checks p-xylene MM and polar GB in two engines. Four changed
impropers cause the published partners to fail parameter inheritance.
The [matched positive control](validation/data/free_energy_lysozyme_positive_2026-12-02/README.md)
reproduces the cross-pair sum within 4.11 × 10⁻⁸ kJ/mol and supplies
the first saved molecular endpoint from reported components. BindingMT
reproduced the four archived structures through `estimate_mm_gbsa` using
MolSysMT `0771b0d7c`. The operation checks parameter inheritance for both
partners before any energy evaluation. The five-ligand experimental series
anchored at 181L follows the Reference qualification. [Live endpoint](validation/data/free_energy_lysozyme_relaxation_2026-12-02/README.md#bindingmt-live-endpoint).
The [CUDA evaluation](validation/data/free_energy_lysozyme_cuda_2026-12-02/README.md)
qualifies the local GPU route against the AMBER MM and polar-GB checks on
this frame. For the [four distinct bound geometries](validation/data/free_energy_lysozyme_relaxation_2026-12-02/README.md),
CUDA double and Reference agree on every total endpoint within 0.000173 kJ/mol.
The independently installed BindingMT receiver preserved the requested order.
[Importer replay](validation/data/free_energy_lysozyme_relaxation_2026-12-02/README.md#replay-through-the-public-amber-importer) ·
[MolSysMT #711](https://git.uibcdf.org/MolI/molsysmt/issues/711).

The [0.2.0 source milestone](releases/0.2.0_candidate.md) marks the agreed
initial receiving for BindingSite and BindingInterface at `7f870bf` in
private Forgejo. Deferred validation and the Core-plus-Extended objective
retain their respective evidence.

The [private 0.3.0 source milestone](RELEASE_MILESTONES.md#development-toward-030)
points to `f7e6df6b` and includes [direct H5BDM reopening](h5bdm_implementation_plan.md#reopen-a-saved-docking-study-in-docking-explorer)
and the matched 3PTB RMSD report. The [Core candidate review](CORE_MVP_STATUS.md#candidate-review-for-the-rigid-vina-profile)
records 403 tests on the private `a7ddbb3f` wheel and evidence against the
35 criteria. The [complete Linux run](RELEASE_MILESTONES.md#full-linux-qualification-of-the-030-source-candidate)
passed on the tagged commit. The [0.4.0 scientific plan](validation/scientific_panel_plan_0.4.0.md)
carries the original two-case diagnostic panel forward. Conda delivery is deferred.

The [installed Site and Interface check](releases/0.2.0_candidate.md#installed-site-and-interface-check-on-the-successor-wheel)
receives the native, TopoMT and PharmacophoreMT profiles and the saved
PeptideMT exchanges on `9442a721`. Carry the exact packets and the migrated
PeptideMT reader into the public candidate review under
[BindingMT #66](https://git.uibcdf.org/MolI/bindingmt/issues/66).

The [0.4.0 panel checkpoint](validation/scientific_panel_checkpoint_2026-11-30.md)
records both verified assembly readbacks, six terminal additions and eight
chemical applications, and the four eligible arms in the frozen 24-row
search registration. [The first search and independent relocated readback](validation/scientific_panel_checkpoint_2026-11-30.md#first-registered-search-and-relocated-readback)
passed execution and custody checks with a measured nonrecovery.
[Row 1](validation/scientific_panel_checkpoint_2026-11-30.md#second-registered-search-and-relocated-readback--2026-12-01)
recovered the reference at rank 1 and reproduced both poses through
relocated readback. The [completed 1HSG case](validation/scientific_panel_checkpoint_2026-11-30.md#completed-1hsg-case--2026-12-01)
has twelve evaluated rows. Both arms recovered in the first pose
for one of three seeds at exhaustiveness 1 and all three at
exhaustiveness 8. The [first 1STP rigid pair](validation/scientific_panel_checkpoint_2026-11-30.md#first-1stp-rigid-pair--2026-12-01)
recovered the reference at both efforts. The [completed 1STP rigid arm](validation/scientific_panel_checkpoint_2026-11-30.md#completed-1stp-rigid-arm--2026-12-01)
establishes the rigid baseline. The [completed saved comparison](validation/scientific_panel_checkpoint_2026-11-30.md#completed-saved-panel-comparison--2026-12-01)
accounts for all 24 rows. All four arms recovered in the first pose at
exhaustiveness 8 for all three seeds. The [0.4.0 record](releases/0.4.0.md)
links the shared archives, provider-scoped review and private source
qualification. The
[binding request quickstart receipt](binding_site_owner_receiving.md#public-request-quickstart)
records the source example under both Pint policies.

The [native docking quickstart receipt](PUBLIC_API.md#native-docking-quickstart-receiving)
covers one source search from H5MSM and replay of JSON and mapped H5MSM
pose export without a new engine call.

The [HADDOCK3 saved-pose example](validation/haddock3_saved_pose_receiving.md)
qualifies the relocated geometry and native identity of two whole complexes.
The local consumer rehearsal checks the documented PeptideMT observable
and rejects missing peptide backbone coverage. The stage audit composes
the archived input and prepared atom maps to the two saved poses. PeptideMT
owner readback remains pending for #54. An executable adapter and complete
1YCR preparation keep their separate admission scope.

The [181L site ensemble](pending_proposals/export_binding_site_ensembles.md) supplies [BindingMT #103](https://git.uibcdf.org/MolI/bindingmt/issues/103) with four prepared
occurrences and an independently checked PharmacophoreMT handoff. The
reusable export preserves the reference by occurrence ID.
[Exact occurrence readback](pending_proposals/export_binding_site_ensembles.md#exact-coordinate-readback-on-27-december)
now agrees across nm, Å and pm for all four carriers. Rehashed
coordinate or atom-order changes remain invalid. The
[accessibility controls](pending_proposals/export_binding_site_ensembles.md#accessibility-qualification)
supply occurrence-keyed results, deposited-to-carrier maps and a pair of
physical certificates on synthetic inputs. PharmacophoreMT received all five
controls. The [prepared manifest revision](pending_proposals/export_binding_site_ensembles.md#prepared-crystal-manifests--2026-12-01)
links the validated H5MSMs, states and maps by occurrence ID. Prepared
query receiving and the [fixed-query comparison](pending_proposals/export_binding_site_ensembles.md#pharmacophoremt-receiving-and-paired-comparison--2026-12-01)
are complete for the six-receptor profile. Sampling and physical
qualification of the crystal paths retain their own open work.

The [H5BDM 0.1 receiving record](h5bdm_implementation_plan.md#implemented-and-received)
covers portable docking and site/interface snapshots. The owner readers
preserve native records and H5MSM inside the archive. Both workflows exercise
native readback and checked molecular scope under two unit policies.
The [partial docking profile](h5bdm_implementation_plan.md#partial-pose-coverage)
also preserves a complete result with a subset of mapped structures.
The relocated E4 readback and isolated development wheel passed the
[recorded acceptance](h5bdm_implementation_plan.md#relocated-e4-readback).
The [pose association writer](h5bdm_implementation_plan.md#authoring-from-a-pose-association)
uses the same H5BDM verification when saving an existing `PoseInteractions`.
Its [local receiving](h5bdm_implementation_plan.md#public-writer-receiving)
includes both Pint policies and the private development wheel.
The [in-memory result writer](h5bdm_implementation_plan.md#authoring-from-a-mapped-multi-structure-complex)
accepts explicit pose-to-structure mappings on an existing complex.
The [relocated check](h5bdm_implementation_plan.md#relocated-multi-structure-readback)
verified complete and partial coverage on the two-pose case in both Pint policies.
The [current format support table](h5bdm_implementation_plan.md#current-h5bdm-support)
records the independent read revision and writer default. Migration requires a
concrete successor schema and its own receiving checks.
The [named 5X72 docking study](h5bdm_implementation_plan.md#named-5x72-docking-study)
preserves the original results, separate carrier associations and native E2
outcomes in one 0.1 archive. The relocated reader verified five poses and
the writer refused a crossed carrier. The
[private wheel check](h5bdm_implementation_plan.md#installed-development-check)
reopened the same archive and passed the three targeted tests.
The [successor source result](h5bdm_implementation_plan.md#successor-source-validation)
at `9442a721` passed the complete 4,254-item run with exact editable metadata
and fixed providers. The 55 earlier failures passed along with all H5BDM
tests. The [installed successor](h5bdm_implementation_plan.md#installed-successor-wheel-and-5x72-chromium-readback)
preserved the named 5X72 study and rendered all five selected frames using
the private wheel. The [3PTB receiving](h5bdm_implementation_plan.md#3ptb-from-h5msm-to-a-portable-docking-study)
used the same wheel for one H5MSM-to-H5BDM docking walkthrough. The fresh
reader verified all five stored poses and their frame and atom bindings.

The [OpenPLBind v2 proposal](pending_proposals/qualify_openplbind_references.md)
records three original structures, the 7U2Z observed Site and Interface,
and its full assembly, protein and water-shell projections. Verified dry
PDBQT exports and the frozen Vina plan produced five poses after the
November resource stop. The [independent reader](validation/data/openplbind_7u2z_2026-12-26/README.md#saved-result-replay)
preserves the post-write failure and reproduces the evaluation. The
[offline replay](pending_proposals/qualify_openplbind_references.md#bindingmt-offline-receiving)
verified the three original assays and their structural instances with the
pinned Sabueso reader. Review BindingMT API scope when a pilot needs it.

The [MolSysMT atom-map API receiving checkpoint](checkpoints/2026-11-25_molsysmt_atom_map_api.md)
records the provider transition for site projection, interface context and
map-aware export under [BindingMT #41](https://git.uibcdf.org/MolI/bindingmt/issues/41).
The [installed development wheel](checkpoints/2026-11-25_molsysmt_atom_map_api.md#installed-development-wheel)
passed the focused selection through both provider entries.

The [current Site and Interface closeout record](checkpoints/2026-11-24_site_interface_closeout.md#current-owner-and-consumer-dispositions)
links the exercised source profiles, actual owner dispositions and follow-ups.

The [joint P2 decision](binding_interface_peptide_receiving.md#p2-joint-acceptance--2026-11-24)
accepts the three verified synthetic pairs at the published PeptideMT
producer commit.
The [P3 publication receipt](binding_interface_peptide_receiving.md#p3-published-source-and-agreed-reference--2026-11-25)
confirms source publication at the tested tree and the common saved
reference. The [joint P3 decision](https://git.uibcdf.org/MolI/bindingmt/issues/44#issuecomment-11466)
accepts the finite synthetic reporting call.
The [joint first P1 decision](https://git.uibcdf.org/MolI/bindingmt/issues/44#issuecomment-11572)
accepts the finite export and comparison at the verified published tree.
The [shared review update](https://git.uibcdf.org/MolI/MolSysSuite/issues/126#issuecomment-11580)
submits all three decisions to MolSysSuite.
The [migrated second P1](binding_interface_peptide_receiving.md#migrated-second-p1-replay-with-current-molsysmt)
passed on the published PeptideMT export with the current MolSysMT entry and
[received joint acceptance](https://git.uibcdf.org/MolI/bindingmt/issues/44#issuecomment-11740).

The [installed development check](releases/0.2.0_candidate.md#installed-development-check-for-p1-and-h)
verifies the saved P1 and H profiles from the development wheel. The final
candidate's own qualification follows the two closeouts.

The [K/N input receipt](binding_site_owner_receiving.md#independent-receiving-of-the-receptor-and-c15)
qualifies the common receptor and separate C15 native projection. The
[receptor/site rehearsal](binding_site_owner_receiving.md#receptor-and-site-envelope-rehearsal)
verifies their packaging and readback boundary. The
[independent public K/N receiving](binding_site_owner_receiving.md#independent-receiving-of-the-peptidemt-kn-packages)
reproduced the two actual PeptideMT packages and isolated N under both unit
policies. [Joint pre-provider acceptance](https://git.uibcdf.org/MolI/bindingmt/issues/43#issuecomment-11738).
The [BindingRequest source regression](binding_site_owner_receiving.md#bindingrequest-regression-with-current-molsysmt)
extends focused source coverage to MolSysMT `98d662b`.

The [placement replay checkpoint](checkpoints/2026-11-24_site_placement_unit_replay.md)
covers cross-policy problem reconstruction and box export for both native
BindingSite placement profiles. Earlier recipes retain their original reading
and use conventions.

The [regional pharmacophore association](binding_site_pharmacophore_association.md)
covers the supplied Site Case H in source, cross-policy replay and the separate
native hypothesis controls.
The [joint H acceptance](binding_site_pharmacophore_association.md#joint-case-h-acceptance-and-python-consumer-adoption)
records the exact provider packet and the verified Python consumer replay.

The [Interface geometry replay checkpoint](checkpoints/2026-11-24_interface_geometry_replay.md)
qualifies cross-policy reuse of saved native ionic, contact and burial records.
The [installed replay check](releases/0.2.0_candidate.md#installed-development-check-for-cross-policy-replay)
passed six focused tests over Interface annotation and Site placement.
The separate H/P owner cases continue under the two implementation plans.
The optional [PyUnitWizard #85 source replay](checkpoints/2026-11-24_unit_policy_receiving.md#pyunitwizard-85-receiving--2026-11-24)
passes on the corrected development provider. Use Pint for the milestone.

The [TopoMT source-frame checkpoint](checkpoints/2026-11-24_topomt_source_frame.md)
qualifies the 0.2 application's whole-frame witness at problem and export use.
Historical 0.1 TopoMT boxes require recapture before live application.
The [normalized T1 input](checkpoints/2026-11-24_topomt_source_frame.md#exact-normalized-input-and-preparation-preflight--2026-11-24)
passed file replay. The [production mapped-receptor admission](checkpoints/2026-11-24_topomt_source_frame.md#production-mapped-receptor-admission)
verified the exact PDBQT using the explicit prepared input and original box.
The [finite T1 source acceptance](https://git.uibcdf.org/MolI/bindingmt/issues/43#issuecomment-11555)
is recorded in #43. The [installed T1 development check](releases/0.2.0_candidate.md#installed-development-check-for-mapped-t1)
reproduced the exact payload and refusal on both Pint policies.

The [source-bound TopoMT Site checkpoint](checkpoints/2026-11-24_topomt_site_application.md)
qualifies the admitted saved pocket's native enclosure, frame transport and
problem persistence. Exact prepared payload and broader adoption stay in the plan.

The [viewer panel shutdown checkpoint](checkpoints/2026-11-24_viewer_panel_shutdown.md)
qualifies explicit close and interpreter exit in the editable Viewer composition.
Use the [BindingMT workspace](pending_proposals/qualify_saved_result_addon.md#studio-addon-title)
in Studio Addons for the pending browser review.

The [reported Site application checkpoint](checkpoints/2026-11-24_reported_site_application.md)
covers use and offline readback for the saved reported-contact Site profile.

The [Site and Interface closeout checkpoint](checkpoints/2026-11-24_site_interface_closeout.md)
records the verified owner inputs and the agreed acceptance scope. The
bounded native and saved-interface deliveries have their own source evidence.

The [saved TopoMT Interface scope check](checkpoints/2026-11-24_topomt_interface_scope.md)
qualifies preservation of participants, group order and contexts in 0.6. The
existing TopoMT, PharmacophoreMT and PeptideMT receiving cases remain owner-led.

The [shared unit policy check](checkpoints/2026-11-24_unit_policy_receiving.md)
covers the shared Pint baseline and preservation of an active pm/fs policy
across both import orders. Pint defines the 0.2.0 qualification scope. The
optional unyt ionic construction control stays with PyUnitWizard #85.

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

The [current TopoMT reader check](binding_site_topomt_receiving.md#current-reader-check-in-forgejo-development--2026-11-23)
reproduces the saved observations under both unit policies. The owner
dispositions in TopoMT #73 govern the next Site receiving increment.

The [native Interface scope checkpoint](checkpoints/2026-11-23_native_interface_scope.md)
qualifies the correction for saved contact, burial and ionic records. TopoMT #73
has received the current reader evidence and exact owner questions.
PyUnitWizard #85 has the isolated elementary-charge reproduction.

## Old checkout retired — 2026-11-20

The maintainer has authorized and completed removal of `~/repos@uibcdf/bindingmt`.
The [retirement checkpoint](checkpoints/2026-11-20_retired_checkout.md) supersedes
earlier retain-old-source directions. Required data and referenced Git history
remain here; `MolI_dev@3.14` continues to work. Development remains paused and
GitHub remains prohibited. Historical receipts keep their original paths.

## Historical maintainer pause — 2026-11-20

**Development is paused.** Begin with the [current pause checkpoint](checkpoints/2026-11-20_pause.md)
and its four-point closeout ledger. The Forgejo recovery and current
`MolI_dev@3.14` environment are retained; the reviewed old-cache cleanup is
complete. Resume only on explicit maintainer instruction. GitHub remains
prohibited, and pending Site/Interface scientific receiving is not a completed
plan. Versioned work is synchronized to private Forgejo at closeout; raw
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

## Current stabilization checkpoint: paused — 2026-11-15

The [maintainer-pause checkpoint](checkpoints/2026-11-15_github_suspension.md)
is the controlling work order. Development and scientific qualification are
paused; do not contact origin/GitHub or publish until explicitly resumed.
This local-only checkpoint preserves an unfinished footprint-to-Site 0.5
increment. **347 source cases pass per normal/pm-fs policy; 447 native application
cases pass with ordinary units.** Final pm/fs application, current SDK support,
cold-reader and literal-example checks remain pending, separately listed with
source/input hashes and retained earlier evidence.

This is no completion of #111/#112, stabilization, exact-commit installed/public
qualification or new tag/release. The existing 0.1.0 tag and earlier scoped
acceptances remain unchanged. Missing remote gates stay missing. After explicit
resumption, finish finite local receiving, review owner inputs and synchronize
the owning records under the restored publication authority. Historical next
actions below do not override the pause.

## Original H5MSM default IO received — 2026-11-15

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


## Optional saved-interface receiving — 2026-11-15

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


## Latest-policy source receiving — 2026-11-15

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

## Saved contact-option admission corrected — 2026-11-15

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

## Runnable Site/interface workflow — 2026-11-15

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

## Interface participant frame/state correction — 2026-11-15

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

## Finite owner inputs and current work order — 2026-11-15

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

## Native-only input admission corrected — 2026-11-15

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

## Central identity and guide receiving — 2026-11-11

MolSysSuite #190 publishes the continuing BindingMT registry at
`bb641488bc22b262549f795857d6ede529b14ca1` and immutable
`policy-v1.5.12` (annotated tag object
`7294f684dbaf3f0267c6e978937475d3deb8f633`). The component caller now uses
that snapshot; earlier policy tags and the existing 0.1.0 source tag remain
unchanged. Registered guide copies are received through the official central
synchronizer from their published owners. Central governance has executed;
these documentary/source checks do not qualify this component's scientific,
installed/public, browser or full Python/platform gates.

The current #111 scientific design work and all original receiving/interruption
identities retain their owners. This incremental checkpoint uses `[skip ci]`;
no automatic manual remote CI or scientific run is dispatched. Owner-controlled
exact-source hosted conformance remains explicitly pending at the next agreed
checkpoint under #30 / MolSysSuite #190. Retain that missing evidence rather
than treating the skipped push as passing.

Owner: [BindingMT #73](https://github.com/uibcdf/bindingmt/issues/73).
Accepted maintainer objective: 2026-11-06, [BMT-046](DECISIONS.md#bmt-046--deliver-the-complete-functional-objective-before-stabilization).
Status: **active; first native C1/C2/M2 source/control profile received; expression resource identity received at MolSysMT 6deb0200; transformed/ensemble placement and #112 P/shared receiving remain pending**.
Inspected starting source: `530a4cf`.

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

### Native C1 selection and fixed meaning — 2026-11-14

[The delivered selection snapshot](binding_site_selection.md) adds
`from_selection` through public MolSysMT on resident inventory or one explicitly
selected structure. Separate Site 0.4 preserves original query, effective state,
scope and provenance; typed historical admission/region projection never rerun
the predicate. Captured source counts/state must agree at projection. Existing
records, original fixtures/producers, environment and native bytes are intact.

846 complete selected cases pass per normal/pm-fs policy: 81 new selection,
70 region, 195 earlier site, 463 lower-resource software and 37 argument/bootstrap.
Actual saved Site/region JSON receives a separate Pint/unyt fresh-process reader
with molecular routes blocked. MolSysMT #756 owns a reproduced exception-identity
gap under synthetic memory errors; this probe is defect evidence, not a pass.
No consumer workaround, full C1/M2, remote/full-suite/installed/public/platform
or final-pair acceptance is claimed. Existing heavy holds are not rerun.

Next receive #756's correction and admit the public C2 placement profile before
implementing it. Exact source/probe/XML/resource/replay/workspace/committed-export/
publication receipts retain #50 custody under
`.molsyssuite/site-selection-111-20261114/`, review 2026-11-21. #111 stays active;
no new tag/package/build/install or manual remote CI is performed.

### Public C1 native region and historical replay — 2026-11-14

[The delivered atom/group profile](binding_site_region.md) adds
`BindingSite.resolve_region` and the explicit experimental `region_from_dict`
reader using public MolSysMT queries/maps. Preserve source versus target indices,
entry order, selected state/occurrences, missing/generated members and immutable
site/evidence. Default complete coverage refuses omissions. Historical replay
checks recorded relationships without asserting current applicability.

765 complete selected cases pass per normal/pm-fs policy (70 new region, 195
earlier site, 463 resource/helper/serialization/internal C2, 37 argument/bootstrap).
Actual saved JSON passes fresh-process Pint/unyt admission with molecular queries
blocked. No provider/environment/native/scientific input is changed; no new
resource interruption occurs. Earlier native498 and evaluator holds are preserved.
Six applicable checks cover workspace and fresh committed export; hosted CI,
full-suite/installed/public/platform/final-pair receiving is not inferred.

Next complete the explicit C1 selection workflow; public C2/M2 and T/H/P/shared/
consumer adoption keep independent gates. Source/native closure, limits and #50
custody are in the contract and `.molsyssuite/site-region-111-20261114/`, review
2026-11-21. #111 stays active, with no new tag/package or manual remote CI.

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

The maintainer accepts [the current 0.1.0 source milestone](releases/0.1.0_current.md):
a usable public workflow, reliable execution, provenance/storage, fresh source
reproduction, exact-candidate validation and coherent docs/version, followed by
a lightweight canonical tag. No archive tag, GitHub Release or public package is
selected. Preserve the old fixed 905abc9 dossier/artifacts as historical; prepare
and explicitly freeze a new candidate incorporating the current improvements.

[Complete current-cohort batch receiving](validation/installed_batch_current_2026-11-10.md)
passes all 45 original cases per unit policy on unchanged consumer 37a61e6 and
9df62445/2dbcf13d. Each profile retains ten tiny searches with original four/two-
atom inputs, CPU 1/seed 123, all failure/resource controls and 39 result/outcome
exports. Actual public molecular/provider/MolSysMT-native calls are zero.
Independent 282/20-member evidence authenticates both sessions/68 source files
and preserves the initial stored-reader return-type witness failure. All 606
support inputs retire; groups terminate without resource interruption.

Next review clean source dependencies, native-build provenance and a short
current public entry workflow; prepare the deliberate current-candidate 0.1.0
checkpoint. No held local build is resumed. Full #30/#47/#73, later Core/Extended/
scientific/public/platform/interactive gates stay owned; custody review remains
2026-11-14. Earlier next actions below retain their historical scope.

[Complete installed pose audit](validation/installed_pose_audit_2026-11-10.md)
now passes all 48 original cases per policy on unchanged consumer 37a61e6 and
updated development source/native 9df62445/2dbcf13d. Each policy retains two tiny
Vina/Vinardo score calls, CPU 1/seed 17 and original four/two-atom inputs, plus
two bounded two-atom topology calls. All sixteen saved scores and the 404-check
internal audit pass; no new search or independent molecular case is added.

Independent 165/26-member records authenticate paired tests, exact submitted
inputs/native components, 68 source files and all 606 support declarations/
retirement without replay. Two stored-reader witness failures remain preserved;
the final reader respects unloaded optional addons and the existing nm pose
contract. All test groups terminate without resource interruption. Native build
provenance remains unassessed; reference 4ffb82e4 is not received.

Next review/register the whole original batch module on this cohort, preserving
its three tiny native cases and CPU/seed/input/resource bounds. Full #30/#47/#73,
public/platform/interactive gates and existing holds remain. Custody review is
2026-11-14. The [archive-tag review](RELEASE_MILESTONES.md#development-checkpoint-tags--review-2026-11-10)
identifies a useful historical-marker route and its policy-caller/publisher
prerequisites; no tag, package, Release or automatic remote CI is created.
Earlier dated next actions below retain their historical scope.

[Explicit H5MSM 1.0 client receiving](validation/h5msm_v10_client_receiving_2026-11-10.md)
passes ten cases per unit policy: original 0.6 files migrate to new 1.0 roots
with source provenance intact, followed by typed/map/edit/unknown-report controls.
The maintainer updates development MolSysMT to 9df62445; product/Rust matches
05865fbb and actual local ABI3 is 2dbcf13d. Its separate bounded admission passes;
reference 4ffb82e4 has not been received; local compilation provenance is unassessed.
The provider also formally accepts the earlier fourteen 0.6 P5 cases in their
original 5e7d65a6/5715bda context; historical evidence is not relabelled.

[Complete installed score comparison](validation/installed_score_comparison_2026-11-10.md)
passes all 54 original cases per unit policy on the unchanged actual 37a61e6
wheel/current development cohort. No actual molecular/native/viewer operation
runs in comparison; all 606 shared support inputs retire. Independent combined
304/14-member records authenticate five sessions/68 files and inspect 22 generic
HDF roots without test/molecular/Rust replay. P6 admits only four final-pair
one-atom topology calls. No failed attempt or resource interruption occurs.

No agent shared update/install, runtime/test/helper edit, native build, new
package/publication or remote CI occurs. The human source update stays explicit;
all earlier cohorts retain their own identities. Full #30/#47/#73, default/
complete-format/native/candidate/platform/public/interactive gates remain.
Custody #73/#47/#256/#50 review stays 2026-11-14. Next review/register the complete
original pose-audit module on this updated cohort, retaining tiny fresh scores,
CPU 1/seed/input bounds and original producer/fixture assertions. Earlier next
actions below are historical; use this checkpoint for current resumption.

[Finite H5MSM P5 client receiving](validation/h5msm_p5_client_receiving_2026-11-10.md)
now passes all seven cases under normal and pm/fs policies: packet readbacks,
explicit atom/structure `[2, 0]` correspondence, selective coordinate-edit analysis
invalidation and unknown-report transport/projection-export refusals. Original
9b077fab/#79/#88/#96 stays accepted. Isolated provider source 5e7d65a6 uses original
5715bda bytes with only two bounded one-atom topology calls per policy; changed
neighbors/other kernels remain blocked. This is distinct from provider 4ffb82e4
and stable H5MSM 1.0 acceptance.

Independent 365/21-member evidence retains actual typed/maps/refusal/native records,
all failed attempts and the corrected stored-reader physical edit criterion.
Other fields remain exact; the maximum cross-policy edited-coordinate delta is
4.44e-16 nm within the registered 1e-15 nm criterion. No shared source/environment,
runtime/test/helper input change, preparation/docking, native build, resource
interruption, remote CI or publication occurs. Custody #73/#256/#50 review stays
2026-11-14; broader #30/#47/#73 and public/platform/interactive gates remain.

Next review/register the complete original `tests/test_score_comparison.py`
installed selection on retained actual 37a61e6 wheel/original 0c6f9c7 cohort.
Stable-format repeats wait for an exact owner-delivered 1.0 composition; no repeat
of completed E3 calculations follows. Earlier next actions below are historical.

[The complete original offline union](validation/installed_offline_union_2026-11-10.md)
now passes all 1,287 cases under each caller unit policy on the same actual
37a61e6 private wheel, retaining four native exclusions and zero failures/errors/
skips/warnings. All original 1,267 case identities and 320 selected function/class
ASTs remain; exactly twenty #106/#107 controls are added. Both actual installed
core/addon roots, all 67 payload files, 305 qualification inputs, six providers
and 606 support declarations/retirement verify. Independent 291/14-member records
authenticate four sessions and 93 qualified files without test/native replay.
No implementation/input/provider change, native build, shared install, resource
interruption, package build/publication or remote CI occurs. Original native/
notebook/scientific evidence retains its original producer; #30/#47/#73 stays
partial for full/public/platform/interactive acceptance. Custody #47/#50 review
remains 2026-11-14.

The maintainer's MolSysMT #256 handoff is mapped in the
[finite P5 client-scope review](validation/h5msm_p5_client_scope_2026-11-10.md).
Accepted 9b077fab reference/E3 and closed #79/#88/#96 stay intact; explicit atom/
structure permutation, restored coordinate-edit coverage and unknown-assignment
transport/refusal are additional unexecuted controls. Next agree/register that
small profile and admit its exact provider source/native composition before
execution. Keep the current cohort and native-build hold. Earlier checkpoint
next actions below retain their historical scope; use this route to resume.

[Genuine new private installed receiving](validation/installed_allocation_fixes_2026-11-10.md)
now receives #106/#107 from exact producer `37a61e6`, actual wheel version
`0.0.0+359.g37a61e6`. All 67 runtime paths, generated/metadata/imported version,
RECORD and normal pip archive identity verify. Both complete 305-case resource/
backend/staging/audit/batch profiles pass, plus the overlapping four-case pilot.
The original four native score calls and twenty searches retain their tiny inputs,
seeds, CPU 1 and exact output/loaded-extension identities. No scientific definition
or source/test/helper/fixture/provider changes during this receiving.

Independent authentication covers 419 primary/14 reader members, seven complete
JUnit/Receptor sessions, ten qualified source/test files and 606 shared support
declarations/retirement per cell. The old aeae47d wheel and earlier source/installed
populations stay unchanged. Peak RSS is 523,571,200 B; minimum available RAM is
58,975,883,264 B against a 13 GiB reserve. No resource interruption, native build,
shared install, package publication or remote CI occurs.

Next review/register the complete original offline union for this new wheel,
keeping explicit native exclusions and exact artifact/cohort identities. Full
#30/#47/#73, public Conda/closure/eight OS-minor lanes, SSH-source/hosted/interactive
and original panel/provider holds retain their owners. Private wheel, new receiver/
source-free harness and original engine/SDK stay under
`.molsyssuite/installed-allocation-fixes-20261110`, #47/#50 custody, review
2026-11-14. Managed build clone is retired; the human migration backup is untouched.
Earlier checkpoints below retain their original next-action and producer scope;
use this genuine installed receiving for current resumption.

[#107 scoring-resource correction](validation/scoring_geometry_resource_errors_2026-11-10.md)
now propagates exact MemoryError/OS ENOMEM objects during prepared geometry reads;
ordinary malformed-value/I/O diagnostics and causes stay intact. The original
public guard has eight resource failures/eight ordinary passes; both complete
203-case source profiles now pass, preserving 187 original cases and 16 new
controls. Every new control stops further provider/native work, cleans owned
staging paths and preserves input/protocol. Four original tiny Vina/Vinardo score
calls retain the original CPU 1/seed/geometry and pass their internal audits.

Independent authentication covers 119 primary/14 reader members, six qualified
source files, public red/green populations and exact resource-handler-only AST
delta. Original observations/fixtures, generated label and old installed consumer
remain separate from actual source Git/overlay identity. Source origins are
recorded before/after; all 788 inputs and 606 support declarations stay exact apart
from the two declared runtime/test edits. No native build, shared install, resource
interruption or remote CI.

Next register a genuine private Python wheel build/ordinary installed receiving
for #106/#107 with the retained cohort, then new resource and original native
regressions. Preserve original aeae47d and source populations. Full #30/#47/#73,
public Conda/closure/eight OS-minor lanes, SSH-source/hosted/interactive and original
panel/provider holds retain their owners; review custody 2026-11-14.

[Complete source scoring-evidence receiving](validation/source_scoring_evidence_2026-11-10.md)
passes all 48 pose-audit and 54 saved-comparison controls per caller unit policy,
without exclusions/errors/skips/warnings. Fresh eight/sixteen-value native records
and their audit pass; software comparison retains original observations/ranks and
explicitly synthetic molecular seams. No new chemical/preparation/accuracy claim.
The main pair has four actual tiny native scores. The initial audit also passes
its 48 cases, but its original zero-provider expectation is explicitly unreceived:
the corrected admission observes only two conversions/six reads of the submitted
two-atom geometry. No actual molecular/native work occurs in comparison.

Independent authentication covers 171 primary/14 reader members, five complete
JUnit/Receptor streams, original fixtures/native maps, fresh outputs and eight
qualified source files. All 788 source/support/data inputs and 606 declarations stay
exact. Initial/final core source origins are actually recorded in this population;
no old missing metadata is reconstructed. Source Git 02228c3 remains distinct from
the retained generated label and old unchanged aeae47d wheel. No resource stop,
source/test/fixture change, build, shared install or remote CI.

#107's separate public resource-error correction is received above. Next receive
those source changes in a genuine private consumer artifact. Future
artifact delivery of #106/#107 stays #47. Full/public/platform/SSH-source/hosted/
interactive and provider-panel holds retain their owners; review custody 2026-11-14.

[#106 source correction](validation/batch_os_allocation_fix_2026-11-10.md)
now propagates OS memory-allocation failures from recorded batches as the same
exception, without consuming another input. Ordinary missing-file/full-disk
errors still record and continue. The regression fails before the fix; both
complete 45-case source profiles pass, retaining all 41 original assertions and
four new cases. Their 20 native searches use the original tiny inputs/seed/CPU 1;
no molecular preparation, build or shared installation occurs.

Independent reading authenticates 257 primary/20 reader members, three qualified
source files, original tests and exact source/native overlays. The original
selector failure and missing serialized post-origin field remain explicit; the
executed driver checks initial source import, while its old generated version
label does not identify the source producer. The old installed aeae47d wheel is
unchanged and remains outside this fix's receiving. Next register complete
`test_pose_audit.py` source receiving, including its fresh native scoring node;
receive #106 in a genuine future artifact under #47. Full/public/platform,
SSH-source/hosted/interactive and provider-panel holds retain their owners.
Review retained resources on 2026-11-14; no remote CI is launched.

[Installed batch and refusal boundaries](validation/installed_execution_boundaries_2026-11-10.md)
receive the complete 41-case batch module and 57 backend/staging controls under
both caller unit policies, without exclusions, errors, skips or warnings. All
three earlier live batch exclusions now run: individual/batch records match
with the same seed, and an intervening missing file does not contaminate the
next success. Original lazy iteration, result/traceback release and primary-error/
cleanup-warning controls pass. Native calls remain CPU 1 on the four/two-record
inputs; 22 searches include the overlapping pilot. Controls make zero actual
native constructions or observed public molecular calls. Peak RSS is below 452 MiB;
there is no resource interruption or runtime/test/input change.

Independent authentication covers 331 primary/14 reader members, five complete
JUnit/Receptor streams, original input/output/native maps, 39 actual exports per
batch policy and ten qualified source files. The focused 98-node ledger retains
the original graph/earlier selection without claiming whole-suite coverage.
#106's separate source correction is received above. Next register complete
`test_pose_audit.py` receiving with a score-only observer:
its original fresh-native audit node remains outside earlier offline evidence.
Original artifacts/providers and 606 support inputs stay exact. MolSysMT #521/#558
remain open after review 2026-11-10. Full #47/#30/#73, public/minor/platform,
SSH #100/#178, hosted/interactive and native-build holds stay separate; no remote CI.
Review retained custody and the reader exception on 2026-11-14.

[Installed fixed-pose scoring](validation/installed_fixed_score_2026-11-10.md)
receives 31 small-input scoring and 89 record/reference/audit cases under each
caller unit policy, with zero errors/skips/warnings. Direct/API native Vina and
Vinardo components agree exactly; record-only cases make zero molecular/native
calls. The overlapping pilot and two notebook profiles bring actual score calls
to 20; no search or optimization runs. The single larger receptor/30-angstrom
case remains explicitly unexecuted. Runtime/test/helper/scientific input bytes,
the genuine aeae47d wheel and the six-provider/native cohort remain unchanged.

[#105's portable notebook](archive/portable_fixed_pose_scoring_notebook.md) now
uses explicit caller file/SHA256 inputs and public admission APIs without a
checkout or named developer environment. All four exact cells pass outside the
checkout with the actual installed consumer under both policies. Wrong identity
and missing captures stop before native setup; coordinates, two histories and
detached score records remain intact. Original developer qualification and frozen
installed-support snapshots keep their original identities. This is headless
source-cell evidence; actual Jupyter/comm/browser/canvas remains separate.

Independent authentication covers 365 primary and 14 reader members, five complete
JUnit/Receptor sessions, actual loaded native maps and nine qualified source
files. Peak native RSS stays below 656 MiB; no resource interruption occurs. Next
audit #47's installed workflow ledger and register a small uncovered boundary.
MolSysMT #521/#558 remain open after review 2026-11-10; original #33/#49 panel
state/environment/terminal admission must precede preparation. Review custody and
the bounded reader exception on 2026-11-14. Full #47/#30/#73, SSH #100/#178,
public/platform/hosted and native-build holds retain separate scope; no remote CI.

[Installed live-reader receiving](validation/installed_live_reader_2026-11-10.md)
passes the complete 15-case prepared-reader module and two mapped live cases under
both caller policies, with zero errors/skips/warnings. All nine previously excluded
module searches now execute; native counters record 11 constructors/searches per
policy, plus the successful pilot. Every call uses one CPU and the unchanged tiny
four-record receptor. Peak group RSS stays below 553 MiB; no resource interruption
occurs. The initial unsafe-selector admission fails before pytest and is retained.

Actual Vina1.2.7 origin/native mappings, input/output bytes and CPU/seed/grid/search
parameters bind to the original authenticated engine and unchanged aeae47d wheel.
All 606 support records retire; the six-provider cohort and original fixtures stay
exact. Independent authentication covers 241 primary and 14 reader records, five
JUnit/Receptor sessions, actual loaded native extension hashes and four exact
qualified source files without molecular replay. Known-source reader
failures and cleanup controls pass; preselected uncovered profiles remain explicit
legacy routes under open MolSysMT #521. Review that bounded #49/#33 exception on
2026-11-14; no provider contract or parser is expanded here. Next inspect/register
small installed fixed-pose scoring controls with the retained engine and measured
resource limits. Full #47/#30/#73, SSH #100/#178, public/platform/hosted/canvas and
native-build holds remain separate; no remote CI or shared environment mutation.

[Installed saved-result receiving](validation/installed_results_2026-11-09.md)
passes all four complete selections with normal and pm/fs units: 16 restoration/
materialization, 22 mapped-reader, 6 staged-reader and 155 record-admission cases.
There are no errors, skips or warnings. Eleven live-engine cases remain explicitly
outside these selections. All 606 support records retire; the original aeae47d
wheel, 67-path payload and reviewed six-provider cohort remain unchanged.

Four ordinary Python processes also complete the eight exact user-notebook cells:
the original five-pose result and a detached no-capture control, each under both
policies. Original producer/current reader remain separate; consistent versus
incomplete audits, capture availability, caller policy and detached records remain
explicit. This is headless execution, with no actual kernel/browser/canvas claim.
No implementation/test/input edit, new package build, provider refresh or remote CI
is needed. Independent authentication covers 389 primary records, 14 reader records,
eight JUnit/Receptor sessions and all four headless-cell receipts; eleven exact
qualified source files and all original identities bind without molecular replay. Next inspect and
register tiny installed live-reader/backend controls on the finite existing fixtures
and retained original engine, one CPU; no native rebuild follows. Full #47/#30/#73,
SSH #100/#178 and public/platform/hosted/canvas evidence retain separate scope.

[Reconstruction/composition receiving](validation/installed_reconstruction_2026-11-09.md)
resolves #104 in source and the genuine aeae47d wheel. Independent native copies
retain unchanged canonical geometry exactly; explicit edits still reach the
public setter. The complete 52-case and 20-case selections pass with both unit
policies on the original provider cohort. The payload keeps 67 runtime paths,
and all 606 support records retain their original bytes.

MolSysMT then fast-forwards to reviewed 0c6f9c7, receiving #675 and #677. Native,
build, data and installed metadata bytes stay unchanged; other providers stay
fixed. The complete 52-, 20- and 64-case installed selections pass with both
policies. Only the three explicit legacy-H5MSM warnings remain in each 52-case
cell. Six separate original provider guards pass, including a genuine lost-time
warning and actual 22-atom catalog/manifest/input agreement.

Independent authentication covers 1,412 primary records, 14 reader records and
23 stored JUnit/Receptor sessions, without molecular replay. Nine qualified source
files bind to the final source/installed inputs. Original failures, one wall stop
and an unclassified finalization signal remain separate. Next register bounded
installed result materialization/inspection controls from saved inputs. Full
#47/#30/#73, SSH #100/#178, public/platform/canvas/hosted and native-build holds
retain their separate scope. CI pins/frozen candidates stay unchanged; no remote CI.

[Native small-fixture receiving](validation/installed_small_fixtures_2026-11-09.md)
resolves #103 in source and the new genuinely installed bba53f6 wheel: unchanged
native exports stay readonly across caller units, and one-ULP edits still require
copying. Both whole64-case affected and20-case regression selections pass under
normal/pm-fs policies, with explicit12/20 provider warnings and zero skips/errors.
All606 support inputs/provider/native bytes stay unchanged. Only exporter/version
runtime bytes differ; all67 paths/metadata/RECORD/PEP610/imports and normal private
installation pass. Independent999-member reading plus12 JUnit/Receptor audits
preserve all original failures without replay. MolSysMT#675/#677 own nonblocking
warning/catalog feedback. Next register small installed reconstruction/composition
controls against this wheel. Full#47/#30/#73, SSH#100/#178, public/platform/canvas/
hosted limits and the native-build hold remain separate; no remote CI is launched.

[Full isolated installed collection](validation/installed_collection_2026-11-09.md)
resolves #102: all 2,593 cases collect with zero tests/fixtures or molecular work
executed, using the unchanged real 9a40e385 wheel and retained original Vina bytes.
Eleven unshipped shared helper modules remove all sibling-test imports; structural
receiving preserves helper bodies, 31 test-module ASTs, all 595 old support rows,
original data/producers and 67 runtime paths.606 declared support inputs now retire.
Both whole offline profiles pass 1,267 cases with four explicit native exclusions;
104 administrative tests/26 subtests pass, including source-free file routing.
The original missing-import/tool failures and native/compact Receptor#46 count
comparison stay explicit. #47 full scientific/public/platform receiving and#100
under MolSysSuite#178 stay partial. Next register a small installed scientific
selection against the collected graph; preserve scheduled canvas/native-build
holds and missing hosted evidence. No provider refresh/build/shared install or
remote workflow dispatch. Retention review 2026-11-14 includes the reused E5 engine.

Independent214-member primary/eight-member reader receiving authenticates all
stored/decoded records, original failures and exact qualified source bytes
without replay. Collection completion and actually executed tests retain their
separate counts; the archive claims no full scientific/source-context acceptance.

The first committed export catches five ignored inert compressed evidence
members before push. Explicit tracking preserves their original bytes/manifests;
a 13-member failure appendix keeps that failed admission. Final export admission
covers all 235 archived members and exact qualified source bytes.

[Current CI context alignment](validation/ci_source_alignment_2026-11-09.md)
selects the already received ArgDigest07126411/MTefbe67e1/Viewer1187fc18
revisions for ordinary four-minor CI and explicit current bootstrap floors.
Original E4 source/environment and the fixed0.1.0 candidate stay independent;
only E4 preflight source IDs change. Complete administrative gates pass 101 tests
plus 26 subtests. #100 remains partial: actual routine installed-context receiving
is refused by the shared SDK's documented HTTPS-only origin profile for the
ordinary SSH development clones. MolSysSuite #178 owns a supported route or
reviewed extension. No user remotes/shared metadata/verifier logic are changed
and no source-context/hosted PASS is inferred.

[New private installed receiving](validation/record_wheel_inputs_2026-11-09.md)
passes 1,267 cases normal/pm-fs on the single original wheel from runtime producer
9a40e385, version 0.0.0+345.g9a40e38, with four explicit native exclusions each.
#101 resolves the installed fixture-import boundary: two original PDBQT literals
move to declared unshipped support and 20 test-module imports preserve all other
scientific AST. All original 594 records remain exact;595 support inputs retire.
The67-path runtime/payload/metadata/RECORD/PEP610/private import controls pass.
Independent415-member/25-member reading preserves the failed first collection,
old/current context refusals, original/intermediate/final producers and reader
failures without replay. Runtime packages are unchanged in this increment;
older wheel files/receipts retain their own code/provider composition.

Next receive #178's owning source-context route when delivered and audit #47's
remaining full installed-test collection prerequisites before registering native
scientific execution. #30/#47 public Conda/closure/eight installed OS-minor cells,
#21/#28 exact-head hosted evidence, #558 panel maps/history and scheduled actual
browser/comm/canvas #52/#60 remain pending. No shared install, provider/native
build, new molecular calculation, package publication or remote CI dispatch.


[Preparation/problem ownership and I/O receiving](validation/declaration_and_io_receiving_2026-11-09.md)
resolves #97/#98/#99 in source: public declaration exports detach mutable lists/
metadata, problem restoration copies only consumed declarations while keeping
explicit live inputs borrowed, and identified source-file read failures retain
their exact original exception. A test-only typing import moves into its two
scientific users, allowing offline batch collection without importing Vina.
Complete final affected selections pass 521 tests normal/pm-fs, with three
explicit unchanged native deselections each and no warnings. Independent
200-member/16-member receiving authenticates source/AST/JUnit/Receptor/resource
facts and all failed/intermediate populations without replay. Shared helper/data
inputs, all original scientific producers and dependency routes remain exact.

The [public availability refresh](validation/public_candidate_readiness.md#availability-refresh--2026-11-09)
checks ten official inventory/index documents: no covering MolSysMT/Viewer
replacement is identified; #334/#294 remain their public-artifact owners. New
support micro versions are availability only. #30/#47 still need an exact Conda
candidate/public closure and eight installed OS/minor cells. Current private
wheels retain their original source/bytes/composition and do not receive these
later fixes. Next inspect current immutable hosted sibling routes against the
received development APIs before preparing an authorized CI checkpoint. No
automatic remote CI or build; #28/#21 evidence remains missing. #558 panel maps/
history and actual browser/comm/canvas #52/#60 keep their original holds.


[E3 bounded comparison/clustering now received](validation/e3_saved_pose_study_2026-11-09.md)
passes both complete normal/pm-fs profiles on BindingMT `ae0db98`, editable
MolSysMT `efbe67e1` and unchanged native `5715bda2`. The original three P59 poses
pass fixed-state/common-frame admission, reconstruction, strict heavy24/full25
correspondence, two pairwise metrics, independent-reference RMSD and public
complete/single linkage. At2angstrom both return three singleton medoid groups.
The 256-member primary/nine-member reader verifies 34 physical fields, four invalid
handshakes and cross-policy agreement within 1e-12 nm without molecular replay.
Final [public H5MSM0.6 reference receiving](validation/e3_h5msm06_reference_receiving_2026-11-09.md)
passes both complete profiles and 261-member/nine-member reading, including five
actual mechanical-loss refusals with literal text preserved. #79/#88/#96 are
resolved for this bounded profile; all old failures and initial weaker seals stay.
No runtime/helper/test change, new search, shared install, build or remote CI.

This user-requested provider check safely fast-forwards only clean MolSysMT
27 commits after checking unchanged native/build inputs. Other siblings stay
fixed; Viewer54behind is deliberately not updated for this non-view workflow.
#256 delivers useful experimental explicit0.6 but remains open for provider
stable/default and broader receiving scope. #558 remains open for panel maps/
history. Next inspect #30/#47's public-provider/artifact readiness against its existing
candidate dossier before registering any new installation or build. Panel
preparation waits for #558 maps/history. Actual browser/comm/canvas #52/#60
still needs the maintainer's scheduled observation; exact public/installed/
platform closure and required hosted #28/#21 evidence remain missing. No automatic CI/build restart.
The historical native-build interruption remains preserved; editable #642 was
already received at `c238513a1e76715a56abffb6528ba31bf913e226`, so it is not a
current editable codec blocker. Earlier private wheels retain their original
provider composition; they do not certify this new source. Older checkpoint
paragraphs below keep their dated historical scope.


[New private installed API receiving](validation/record_wheel_editable_2026-11-09.md)
passes 1,062 cases normal then pm/fs using the single genuine wheel from producer
`841a34d`, version `0.0.0+342.g841a34d`, with unchanged editable siblings. The
complete 67-path payload/metadata/RECORD/PEP610, real private venv, public exception
aliases, four import refusals and all 594 support-input cleanup/import retirement
pass. Independent 130-member primary/nine-member reader receiving passes without
replay. The new file receives #94/#95 behavior; the earlier `6310a97` wheel and
its historical failures/66-path receiving stay unchanged. One original actual-
native scoring test remains explicitly outside each offline profile. Full public/
installed/scientific/platform/canvas and hosted gates remain partial; #256/#558
and the native-build hold stay. No provider refresh/build, shared install,
molecular operation, package publication or remote CI.


[Offline audit resource correction #95](validation/audit_resource_errors_2026-11-09.md)
now preserves the exact native MemoryError at length/protocol/reference-energy
checks instead of reporting bad saved data. Three bare-raise handlers (six lines)
are the only executable AST changes. Original source retains 15 failures/45 passes;
final complete affected selections pass 464 cases normal then pm/fs, including
60 new public controls and one explicit unchanged native-test deselection each.
Independent 102-member primary/nine-member reader receiving passes without replay.
Fixture/support hashes, 67 runtime paths, units, ordinary reports and historical
producers remain exact. #19/#28/#73 and full installed/public/scientific/platform/
canvas/hosted gates stay partial; #256/#558 and the native-build hold remain.
No provider refresh, shared install, molecular operation or remote CI.


[Public exception access and API reference #94](validation/public_api_namespace_2026-11-09.md)
now expose the same 13 local diagnostic classes through `bindingmt.exceptions`.
The source-linked guide covers all 33 root exports, 13 model/extension classes,
units/ownership/positions, work boundaries and explicit CPU use. Complete affected
source selections pass 251 cases normal then pm/fs; two exact offline snippets
and all alias identities pass in both policies. Original 12 missing-namespace
failures and fourteen harness-only availability-probe failures remain preserved.
Independent 157-member primary/nine-member reader receiving passes without replay.
The resource descriptor now requires 67 runtime paths; 594 helper/data inputs
remain unchanged. Complete distribution controls pass 19 tests/five subtests. This later namespace is source-qualified only: the prior wheel
retains its original 66-path qualification. #19/#28/#73 and scientific/public/
installed/platform/canvas/hosted gates remain partial; #256/#558 holds stay.
No provider refresh/build, shared install, molecular operation or remote CI.

[Current private installed-record receiving](validation/record_wheel_editable_2026-11-08.md)
passes 990 cases normal then pm/fs, the fixed union of recent source selections,
using the actual unchanged wheel from producer `6310a97` with editable siblings.
A real private venv, exact payload/source/RECORD/PEP610, four shared-validator
refusals and unchanged 594-input support retirement pass. #93 corrects one omitted
required path (`interactions.py`): the wheel already shipped it; preserve the same
original wheel, failed 65-path gate and producer/qualification distinction.
Complete distribution controls pass 19 tests/five subtests. Independent 193-member
primary/nine-member reader receiving passes without replay. #47/#30, full installed/
scientific/public/platform/canvas and hosted acceptance remain partial. No provider
refresh/build, shared install, new molecular work or remote CI; #256/#558 holds stay.

[Native resource propagation #92](archive/input_normalization_masks_resource_failures.md)
now preserves the exact MemoryError object at seven public input/quantity
boundaries. Ordinary field-local diagnostics and provider causes remain, as do
process-control exceptions and valid axes/states. The complete old runtime keeps
34 failures/515 passes; final complete affected source selections pass 549 cases
normal then pm/fs, including 139 new controls. Missing unyt test support is
received in a verified private prefix; the shared environment is unchanged.
Independent 164-member primary/nine-member reader receiving passes without replay;
only seven exception handlers change AST. This strengthens Core C0/C1; full #73,
#19/public/installed/canvas/hosted scope and the #256/#558 holds remain separate.

[Result restoration profiling](validation/result_restore_2026-11-08.md) now
receives a bounded allocation improvement under #28: peak Python allocations
fall about 44%/56% on two fixed mapped JSON fixtures. Final medians are
20.151→24.188 / 212.414→205.881 ms; no general acceleration is claimed. Rich
Python copy/alias behavior retains its original route. The faster initial
candidate's one compatibility failure remains; final complete affected source
gates pass 571 cases normal then pm/fs, with one explicit native execution
deselection each. Independent receiving verifies 278 primary/nine reader members
without replay. This is a Core C5 source increment; #28 stays partial, with full
workflow/hosted/installed/scientific/public/canvas gates separate. The maintainer's
wait for #256 and #558's maps/history requirement remain.

[Identity/rank audit #91](archive/audit_pose_identity_admission.md) closes another
Core C5 source boundary: current declarations and ranking observations use the
existing pose rules before comparison. Malformed scalars/arrays are inconsistent;
unknown optional fields, NumPy integers, valid report digests, order and ties
remain. Original red: 70 failures/33 passes; final affected gates pass 562 cases
normal then pm/fs, including 103 new controls and one explicit native-test
deselection. Independent receiving preserves every assertion and failed outcome.
Source qualification remains distinct from scientific/public/installed/canvas
acceptance. Continue waiting for #256's H5MSM delivery as the maintainer requests.

[Coordinate-audit correction #90](archive/audit_coordinate_record_admission.md)
closes a Core C5 source defect independently of the provider holds. Standalone,
docking and scored-collection audits now use the reader's existing xyz schema
before coercion, refusing Boolean/complex values and admitting canonical empty
snapshots without inventing evidence. The original corrected guard has 13
failures/28 passes; final complete affected source selection passes 409 cases
per normal/pm-fs policy, one native execution case explicitly deselected. The
148-member primary/nine-member reader evidence preserves every failed attempt
and native JUnit/Receptor/source agreement. Reader behavior, historical inputs,
native test assertions and scientific/installed/public scope stay separate.
Panel preparation still needs #558 maps/history; wait for the ongoing #256
handoff before E3's full reference receiving. No remote CI is dispatched.

[Current E4 Python integration](validation/e4_view_editable_2026-11-08.md)
passes the complete original eight-cell matrix on actual editable sources
`204f5f6c`/MolSysMT `fab8cbccf`/Viewer `1187fc18`, normal then pm/fs. Original
scientific/action blocks, all five result records, coverage, actual widgets,
navigation, refusals, native two-frame regression and cleanup remain intact.
The 351-member primary/17-member reader evidence preserves two setup failures
and one reader failure; final independent reading passes without molecular
replay. The original five-criterion audit retains actual browser/comm/canvas
under #52/#60 as unreceived; #80/#60 and the complete objective remain partial.
MolSysMT #256 is currently being worked on according to the maintainer: wait for
its owning handoff, preserve the lossless original-reference gate and continue
independent accepted work without polling/building or a downstream substitute.

[The complete original E3 geometry selection](validation/e3_geometry_fix_receiving_2026-11-08.md)
now passes normal and pm/fs on editable MolSysMT `fab8cbccf`, with unchanged
worker/fixtures/assertions, native/Rust bytes and no build/reinstall. Per policy
all 18 pairwise/23 cluster calls, 22 typed refusals and final live checks pass.
The 176-member primary/nine-member reader archives receive 76 physical fields
without molecular replay. #659's client geometry hold is cleared; old failures
remain unchanged. #256's original reference persistence, #88's partial source
control, saved-pose/common-frame/full E3 and scientific/canvas/installed/public
criteria remain. No synthetic fixture replaces the original reference.

[Source admission #89](archive/interaction_binding_partial_carrier_diagnostic.md)
now gives a local `molecular_system` diagnostic for absent carrier atom/frame
counts or coordinates, preserving real provider errors and existing binding
semantics. Original six failures remain; final affected binding/view guards pass
78 cases per normal/pm-fs caller policy. The 60-member primary/nine-member reader
evidence qualifies source records without molecular replay. #80 remains partial;
E3's #659/#256, full independent science, actual canvas and public/installed gates
remain. No new scientific operation or replacement workflow is accepted.

[The delivered E3 geometry tools](validation/e3_geometry_provider_receiving_2026-11-08.md)
are now independently exercised on clean editable MolSysMT `8af8628e6`, unchanged
native/Rust bytes. Complete normal controls pass, including 22 typed refusals;
pm/fs fails at inclusive clustering equality. Newly reported MolSysMT #659 owns
the demonstrated cutoff-only unit roundtrip; #604 is source-resolved. The
136-member primary/nine-member reader evidence receives 84 physical fields,
preserving the failure and unreached pm/fs final checks. Next receive the
provider fix with unchanged complete controls. #256 still owns original
reference persistence; synthetic controls do not admit its reference, the saved
population/common frame or full E3. Historical whole-cohort receipts remain
scoped to their original source; no rebuild/package wait follows this pure
Python source refresh.

[E3's new editable receiving](validation/e3_source_control_receiving_2026-11-08.md)
passes the explicit H-policy/strict full39 prefix and, after #88's registered
same-producer control amendment, exact source/control bytes, strict prepared25,
stereo and H/rigid controls. Both whole normal selections remain FAIL; pm/fs and
final live checks are unreached. The second failure is the provider's documented
H5MSM 0.5 mechanics refusal. MolSysMT #256 owns the lossless storage question;
#604 still owns N×N/clustering. The 156-member primary/nine-member reader records
qualify evidence reading, zero complete scientific profiles. Next obtain a
supported lossless composition or retain the hold, then register fresh complete
normal/pm-fs receiving. Do not discard mechanics, alter old input/producers,
relax chemical/coordinate gates or infer full E3/public acceptance.

[The original panel-reference workflows](validation/panel_references_editable_2026-11-08.md)
now pass all four complete editable selections: six protein chains and the
explicit ligand reference, each normal/pm-fs, with original assertions and full
native/history/storage/refusal controls unchanged. Exact source/native identities
and all records are authenticated by the 239-member primary/nine-member reader
evidence. #33/#49 remain partial: this admits reference software profiles, no
prepared receptor or independent docking case. Next receive #79 through the
provider-owned #645 policy; #558/#604 and the original source/environment,
scientific, canvas and installed/public/minor/platform requirements remain.

[The original E4 catalog-persistence selection](validation/e4_evidence_catalog_editable_2026-11-08.md)
now passes completely in both unit profiles on the actual refreshed editable
composition, retaining the immutable old failing carrier, unchanged scientific
assertions, complete native/typed state, five original result records and source
nonmutation. A zero-call setup failure is preserved. The 86-member primary and
eight-member independent-reader evidence accept this one-carrier development
profile only; #80 retains its remaining workflow/canvas scope. Resume original
reference selections under #33/#49/#79; full independent-science, installed,
public/minor/platform and complete objective acceptance remain unproven.

The maintainer's subsequent editable reinstall has passed actual import/origin
and caller-policy checks, `pip check`, 115 selected provider regressions and 383
consumer source cases, zero failures/errors/skips. The new native SHA-256 is
`5715bda28be19820e96c2b81e4734bf75e1a9f05dd660d9c7e2817bc6bcd79d3`.
[The receiving record](validation/provider_fix_artifact_admission_2026-11-08.md#rebuilt-editable-provider-receiving--2026-11-08)
supersedes the earlier unrebuilt-native hold for this routine composition.
Original whole workflow/scientific/installed/public/canvas gates are not cleared
by these focused source controls. Resume their complete separate selections on
the refreshed editable checkout; no external artifact wait is required.

Current routine route, reaffirmed by the maintainer on 2026-11-08: work with the
editable sibling checkouts. `../molsysmt` is now clean at
`2325038e8c68157f5c730693ffbb8535f0b45540` after a 174-commit fast-forward;
the existing Python 3.14.10 editable installation resolves to it. Package
publication is not a prerequisite for continuing development. At the initial
pull, its pre-existing native extension had not incorporated changed Rust inputs;
the subsequent reinstall and focused receiving above supersede that initial hold.
[The current handoff](MACHINE_HANDOFF.md#maintainer-directed-editable-provider-refresh--2026-11-08)
and [provider correction](validation/provider_fix_artifact_admission_2026-11-08.md#maintainer-directed-editable-development-route--2026-11-08)
supersede historical artifact-first resumption instructions below. This source
refresh changes no original scientific result or public/installed acceptance.

[#87's result-collection correction](archive/result_pose_collection_admission.md)
delivers strict saved-axis/member admission and an ordered live pose boundary,
preserving genuine empties, legacy defaults, generators and source semantics.
Original 31-failure evidence remains; complete source gates pass 383 cases per
unit policy. A fresh successful registry observation retains 107 unchanged file
identities. Compatible artifact, installed/public/scientific and full objective
acceptance remain missing in their separate scopes.
[#86's pose-record correction](archive/pose_coordinate_record_admission.md)
delivers canonical empty-data roundtrips and coordinate field/unit diagnostics,
retaining strict scalar/shape/length admission and caller policy. Its original
21-failure selection stays FAIL; complete source gates pass 302 cases per unit
policy. Zero-row record restoration is not a scientific/native-input acceptance;
installed/public/hosted and complete functional gates remain distinct.
[The #85 saved-box correction](archive/box_record_coerces_invalid_vectors.md)
delivers strict vector/field admission, typed unit failures and preserved valid/
legacy records. Its original 38-failure selection remains FAIL; final affected
source gates pass 234 cases per unit policy. Bounded discovery identifies two
older native-source contexts that cannot supply the required Rust inputs.
No artifact, installed/public or scientific gate is accepted by that inspection.
[The #84 protocol-reader correction](archive/protocol_energy_record_coerces_invalid_values.md)
delivers strict saved-energy scalar/parameter admission and actionable unit
diagnostics without changing valid/legacy records or caller policy. The old
18-failure population stays failed; final affected source gates pass 156 cases
per unit policy. Installed/public/scientific/hosted evidence is separate. The
complete objective is not reduced to this local boundary correction.
[The accepted routine dependency audit](validation/support_library_review_2026-11-04.md#accepted-depdigest-correction-in-the-routine-environment--2026-11-08)
receives DepDigest #47 on `032d345`: seven original controls and 36 unchanged
support/bootstrap cases pass. #19 remains partial for wider adoption/public
closure; this changes no runtime, scientific input or required gate.
MolSysMT #645 is now source-resolved at `4f7c7e4` with an explicit experimental
indexed-H policy; compatible artifact and full original reference receiving
remain unperformed. #604 separately blocks E3 clustering. Do not relabel the
old failed selection or infer compatibility with the earlier ad67e0e request.
[The source/artifact admission review](validation/provider_fix_artifact_admission_2026-11-08.md)
now independently verifies published #644/#646 source fixes and one ad67e0e
target containing #642 as well. Its complete Rust/build-source inputs match
#642, while the old qualified native is different. The 107 advertised Conda
identities are unchanged; a whole covering artifact and client receiving remain
missing. First obtain that exact artifact/supported composition, then register
the original separate selections. No build restart or source/runtime pin change.
[Protein-reference receiving](validation/scientific_panel_receptor_models_2026-11-08.md)
now declares both original cases' states/termini, while all three whole selections
remain FAIL and the remaining chains/full pm-fs profiles unattempted. The owner's
canonical text-storage interpretation is established separately from a valid
comparison flag rejected by digestion. MolSysMT #646 receives a minimal two-policy
reproduction; receive that correction before fresh whole reference receiving.
No receptor/case is admitted; #644/#558, environment and full scientific/public
acceptance remain separate. The full objective and original criteria stay intact.
[Experimental-reference receiving](validation/e3_experimental_reference_2026-11-08.md)
adds a concrete E3 prerequisite result: public full39 correspondence reports two
candidates and zero maps after fixed-state H generation. The indexed H implicit-
permission policy differs across producers. The whole normal selection stays
FAIL; pm/fs, rigid25, persistence and common-frame admission remain unreceived.
MolSysMT #645 owns supported explicit normalization; #604 independently owns
pairwise/clustering. No reference or E3 acceptance, downstream repair or search.
[User/developer navigation](MACHINE_HANDOFF.md#workflow-guide-navigation-correction--2026-11-07)
now routes directly to received E1/E2/E5 evidence, separating incomplete profiles
and historical registrations. This documentation correction changes no public
API/example, scientific observation, producer or acceptance scope. The latest
[ligand-model/source checkpoint](validation/scientific_panel_ligand_models_2026-11-07.md)
records concrete source/hypothesis decisions and a failed whole anionic-reference
selection. A separate two-policy one-atom diagnostic reproduces the leaked unit-
form error, reported in MolSysMT #644. No full reference or docking case is
admitted; original controls and full scope remain intact. First receive that
correction's source/artifact before a complete fresh reference selection; #558
and receptor/environment/terminal decisions remain separate prerequisites.
The previous
[panel provider receiving](validation/scientific_panel_provider_receiving_2026-11-07.md)
passes read-only occupancy/neutral CCD reference/maps/assessments for both
original PDB/CIF candidates normal/pm-fs, with eight typed refusals and
independent sealed-record reading. This uses a complete private faab Python
wheel with unchanged qualified native/build inputs; no compilation, runtime
change, template application or docking case admission occurs. #556/#557 are
received only for that bounded consumer use; #558 and case-specific chemical/
environment/terminal decisions remain. The previous
[E5 complete reconstruction checkpoint](MACHINE_HANDOFF.md#e5-complete-installed-reconstruction-checkpoint--2026-11-07)
receives both complete stored 1IEP workflows in independent normal/pm-fs
installations with zero observed numerical drift, all adverse/version controls,
independent sealed-record reading and a six-criterion missing-information audit.
[#83 is resolved/archived](archive/qualify_independent_installed_reproduction.md)
for that original representative scope. Earlier interrupted attempts remain
failed; six new native entries/ten cumulative, one existing molecular case and
zero new independent complexes. No more searches follow this completed campaign.
Next decide #33's original case states/environment/termini and receive provider
#558 maps/history before any preparation; the 24-search proposal is unregistered. Full Core/Extended/scientific/public/
stabilization acceptance remains unproven. E3 #604, #642 construction and actual
canvas holds stay in force; no automatic rebuild or remote CI.

## Outcome and version boundary

Deliver the complete Core C0–C6 and Extended E1–E5 workflows, bounded scientific
qualification, independent reproducibility and public installation as the
prospective **0.5.0** functional milestone in the existing
[release ladder](RELEASE_MILESTONES.md). Then stabilize the accepted surface across the
ordinary 0.x.0 releases actually needed; reserve 1.0.0 for the subsequent
stable-release decision. [BMT-048](DECISIONS.md#bmt-048--let-pre-10-versions-follow-verified-progress)
removes a mandatory 0.9.0 endpoint; 0.23.0 is illustrative, not selected. This identifies
the development target, not a selected candidate, completed gate, tag or package.
Earlier milestones may consolidate genuinely qualified subsets. The separate
fixed 0.1.0 candidate `905abc9` is not advanced by this plan.

A scientist must be able to start from declared receptor/ligand sources and
states, prepare explicit inputs, dock/redock, evaluate and interpret poses,
inspect interactions and compare alternatives within supported scope. Stored
records must explain inputs, transformations, methods, parameters, mappings,
failures and unknown information. Another installation must be able to inspect
and reconstruct the representative workflow to the documented degree.

## Requirements and current evidence

The [35-criterion Core map](CORE_MVP_STATUS.md), [MVP](MVP.md),
[scientific model](SCIENTIFIC_MODEL.md), [validation strategy](VALIDATION_STRATEGY.md)
and [Core/Extended comparison](CORE_EXTENDED_COMPARISON.md) retain their detailed
authority. The table maps the whole objective to its remaining work; an
implemented API or record-only test is not acceptance of a scientific workflow.

| Requirement | Evidence that would establish completion | Starting disposition / next action |
| --- | --- | --- |
| C0 foundations and support contracts | Qualified public model/protocol/backend, quantities, validation, availability and diagnostic contracts in complete workflows. | Representative source/private evidence exists; #19 and actual public/minor admission remain partial. |
| C1 explicit preparation | A declared conventional protein/small-ligand profile, selected states, source/output maps, preparation assessment and reproducible supported transformations. | Worked preparation exists; #4/#33/#49 retain broader source/state and independent admission questions. Reuse provider operations. |
| C2/C3 redocking/local docking | Complete reproducible searches, normalized poses/scores, input/domain provenance and explicit reference recovery within the admitted scientific profile. | Existing 3PTB/1IEP and other finite controls retain their producers. Receive changed boundaries and panel admission separately; do not relabel old observations. |
| C4 selection-derived domain | Provider-owned selection/geometry, stored derivation/projection and observed domain/reference/pose correspondence. | Construction/record evidence exists; visible acceptance remains #52/#60. |
| C5 results/provenance | Saved scores/rankings/evaluations, actual input identities/maps, traceable preparation/protocol and explicit recoverable/missing information. | #75–#77 deliver bounded reading/audits. [#90](archive/audit_coordinate_record_admission.md) aligns offline coordinate audits with the existing reader; 409 affected source cases pass per unit policy. General source restoration and partial/reference coverage remain #4/#49 and MolSysMT #521. |
| C6 visualization | Real addon controls, communication and canvas display correctly paired receptor/domain/poses/reference, with actual interaction evidence. | Python/DOM/export/private evidence exists; live acceptance is still unproven. Respect the maintainer's scheduling decision. |
| E1 named rescoring/ranking | Existing poses acquire distinct named evaluations; original scores survive; declared comparable collections can be ordered and audited reproducibly. | [#78 resolved](archive/qualify_same_state_rescoring.md#bounded-acceptance-and-resolution--2026-11-07) for the full-source rigid prepared13 profile: both actual original poses complete public reconstruction/preparation/additive Vina/Vinardo 1.2.7 scoring and separate method-local interaction comparison. Eight old values/ranks/history survive with 32 new values; native receiving and independent persistence pass. The original generator qualification remains failed with unreached original live checks. Broader E1, total/reference comparisons, independent science and public delivery retain their owners. |
| E2 modest ligand collections | A declared study isolates individual failures, retains ligand/state/run identity and supports scientifically delimited aggregation/ranking. | [#81 resolved](archive/qualify_small_ligand_collection.md#bounded-acceptance-and-resolution--2026-11-07) for the P59(R)/P69(S) rigid25 joint-domain profile. Source/preparation reproduction and exact PDBQT gates precede native success/refusal/success, 3+2 poses and two original-rank-1 representatives. Five native columns, own per-run references, original scores/histories, three public outcome reconstructions and fresh independent receiving pass. The receptor remains externally prepared/unassessed; other E2 profiles, screening effectiveness, #73 and public delivery remain unaccepted. |
| E3 comparison/clustering | Supported pose/reference and pose/pose measurements and useful clustering with explicit populations, correspondence, units, method/thresholds and degeneracies. | [#79 resolved](archive/qualify_pose_comparison_and_clustering.md): [complete original three-pose workflow](validation/e3_saved_pose_study_2026-11-09.md) and public-0.6 reference receiving pass normal/pm-fs and independent reading. Original analytic/adverse geometry controls remain qualified. Both linkages at 2 angstrom yield three singleton medoid groups. Broader accuracy/diversity and installed/public/canvas/hosted scope remain separate. |
| E4 interaction analysis | A minimal structured interaction record supports interpretation/filtering/visualization with named molecular definitions, selections, units, identities and unsupported cases. | [#80](pending_proposals/receive_docking_interaction_analysis.md) retains its original molecular population. [Complete catalog receiving](validation/e4_evidence_catalog_editable_2026-11-08.md) passes normal/pm-fs on editable `2325038e8`, clearing the historical #642 one-carrier persistence hold. [Complete current editable Python View receiving](validation/e4_view_editable_2026-11-08.md) passes all eight original normal/pm-fs cells, with full original result/action/native controls and independent reading. Original same-carrier, installed binding and DOM producers remain distinct. The five-criterion audit keeps actual browser/comm/canvas and full E4 unaccepted. Four original poses remain unevaluated; no detector/search repeats. |
| E5 independent reproduction | A separate receiving installation reconstructs a representative stored workflow from documented inputs, with observed agreement/tolerances, failures and missing information. | [#83 resolved](archive/qualify_independent_installed_reproduction.md#bounded-acceptance-and-resolution--2026-11-07): complete stored 1IEP pair receives fresh normal/pm-fs installations, zero observed drift, twelve pre-native refusals, twelve version refusals, independent reader and all six original criteria. [Exact receiving](validation/e5_timed_replay_2026-11-07.md) keeps external chemistry, historical failures, public/platform and independent molecular accuracy separate. |
| Bounded scientific qualification | An admitted transparent independent panel and informative positive/adverse controls, explicit preparation/search/ranking hypotheses, denominators, budgets and all outcomes. | Audit Q2–Q4 and #33/#49 own admission. Existing within-case repetitions do not become independent complexes. |
| Public delivery and support | Actual compatible public dependencies, exact staged Conda artifact, required source/native gates and eight Linux/macOS arm64 × Python 3.11–3.14 installed cells, same-byte promotion and public receiving. | #30/#47 remain partial. Refresh artifact availability before acquiring/receiving; old private receipts do not certify a new public file. Distribution is Conda `uibcdf`. |
| Usable API/records and documentation | Coherent documented public contracts, examples, schema/quantity/diagnostic behavior, migrations for intentional changes and explicit scientific limits. | Preserve existing contracts and receive changes with applicable guards. Functional delivery precedes the later stabilization/final-compatibility decision. |
| Resource control | Caller-visible execution limits, isolated failures and measured representative CPU/RAM behavior without silent global caches or whole-machine assumptions. | Reuse serial execution; local agent qualification remains one logical CPU, low priority, one native/build worker, monitored reserve and no automatic heavy restart. #28/#50 own evidence/custody. |

## Immediate sequence

1. Keep exact-head hosted evidence missing under #28 during the authorized
   incremental `[skip ci]` route. Run applicable local checks and final shared
   resource validation, including on a fresh committed export. Do not dispatch
   manual CI automatically. Source/installed/release evidence remains separate.
2. Preserve the bounded resolved [E1](archive/qualify_same_state_rescoring.md),
   [E2](archive/qualify_small_ligand_collection.md) and
   [E5](archive/qualify_independent_installed_reproduction.md) profiles, their
   original data, producers, failures and exact receiving scope. No repeated
   search or relaxed ranking is needed. Receptor chemistry remains externally
   prepared/unassessed where declared; those cases are not independent samples.
3. Preserve [E3's resolved bounded workflow](validation/e3_saved_pose_study_2026-11-09.md),
   complete public-0.6 reference receiving, original analytic/adverse geometry
   controls and all failed populations. #79/#88/#96 are resolved for these exact
   inputs/composition. #256's stable/default and broader provider gates remain
   its owner's scope; no additional search, private codec or synthetic reference
   is needed. Receive future changed boundaries separately.
4. Preserve [E4/#80's](pending_proposals/receive_docking_interaction_analysis.md)
   completed five-criterion audit, catalog/native/history/persistence,
   saved binding and eight-cell current editable Python View receiving.
   Preserve original molecular/installed/DOM producers and the
   separately retained failed setup/reader attempts. #642's earlier native-build
   memory interruption and artifact-first hold are historical; complete editable
   `2325038e8` receiving supersedes that one-carrier hold. Actual browser/comm/
   canvas stays under the maintainer's #52/#60 scheduling decision. Do not start
   a server/kernel/browser or re-evaluate the four unmeasured poses implicitly.
5. Continue the original scientific panel under the
   [0.4.0 plan](validation/scientific_panel_plan_0.4.0.md) and the
   [executed checkpoint](validation/scientific_panel_checkpoint_2026-11-30.md).
   [BindingMT #8](https://git.uibcdf.org/MolI/bindingmt/issues/8) owns admission.
   Use the retained maps, exact preparation evidence and the declared panel
   matrix. General restoration and partial-input limits under #599/#447/#521
   retain provider owners.
6. Keep routine work on participating editable source checkouts and verify
   changed boundaries with exact source/native identities. Current `efbe67e1` receives the new bounded E3 profile. The
   earlier `fab8cbccf` geometry/eight-cell E4 Python selections retain their
   producers; those do not re-execute older `2325038e8` whole-workflow/115-provider/383-consumer guards.
   Record #657's owning build stamp separately from mutable source and
   distribution metadata; no package wait or
   native rebuild is inferred. Separately complete #30/#47 exact Conda artifact,
   public dependency closure and eight Linux/macOS arm64 × Python 3.11–3.14
   installed lanes, resource/launcher, scientific and same-byte delivery gates.
7. Select the actual functional release candidate only when every requirement
   row supports its complete scope. Follow version-specific release/package/
   notice gates, then stabilize the accepted surface through as many 0.x releases
   as needed before the 1.0 decision. No fixed 0.9 endpoint or completed full
   objective is implied by provider-source or bounded-profile acceptance.

## Ownership and completion discipline

BindingMT owns docking protocols, backend result meaning, score/ranking policy,
workflow orchestration and interpretation. Molecular inspection, characterization,
editing, coordinate projection, identity, matching and reusable geometry belong
to MolSysMT. Inspect existing supported APIs/issues first; report missing tools
in their provider with concrete consumer evidence and receive their contracts.
Specialized capabilities retain their own component owners; MolSysViewer owns
generic rendering/communication, while BindingMT owns its addon semantics.

The maintainer explicitly reaffirmed this boundary and the MolSysMT issue route
on 2026-11-06. It remains a requirement throughout the accepted development
scope. Preserve local sibling work and inspect immutable remote/provider sources separately from
qualified runtime pins. No molecular fallback or guessed chemistry can satisfy
a missing provider requirement.

The remaining general molecular bridges tracked by #49 must be received from
their provider for the accepted input profiles. Do not obtain completion by
silently dropping an accepted prepared/partial-input workflow or treating an
unknown molecular state as verified. Numerical admission of BindingMT's own
serialized records and backend-specific score interpretation remain consumer
responsibilities; reusable molecular work does not move here.

Completion requires a requirement-by-requirement evidence audit, with the actual
candidate/artifact, dependency closure, native/software/scientific/installed and
visible scope matched to each claim. Pending evidence remains pending. Scope
selection, tests of a helper, source equality or a private installation cannot
substitute for another acceptance category. The accepted product objective stays
incomplete until the full functional outcome and appropriate 0.x.0 consolidation
are verified. Session/automation status is separate: the previous autonomous goal
was paused and cleared before the [new-machine handoff](MACHINE_HANDOFF.md).
This product plan does not restart execution.
