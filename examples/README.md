# BindingMT worked cases

Choose a case according to the question you want to answer. Each recipe
specifies its data, reviewed dependency revisions and scientific limits.
Use the [development checkout](../devguide/README.md) and the
[shared data guide](../devguide/shared_development_data.md) for the private
archives on Ixtlilton.

[Test dry, observed, probe-selected and hydrated docking](binding_cases/water_recovery.md)
with one matched recovery table per method.
[Keep selected waters in a rigid receptor](binding_cases/fixed_waters.md)
with `prepare_receptor(fixed_waters=...)`. Follow a water from the
modeled input to its three PDBQT rows, then set up a comparison with
the same ligand, box and protocol using `dock_many`.
[Compare two fixed-water results](binding_cases/compare_fixed_waters.md)
after reopening them, or try the self-contained example with no downloads.

For 1UW6, [check an external AutoDock4 map set](binding_cases/autodock4_maps.md)
and recover the physical box. [Use a single water as a probe](binding_cases/water_probe.md)
with that box or your own. [Summarize the searches](binding_cases/water_probe_sites.md)
and compare the resulting positions with [observed water oxygens](../devguide/validation/data/water_probes_2026-12-28/README.md#crystal-comparison).

The [binding site cookbook](binding_cases/README.md) connects these
recipes with structural examples. [Start with 1SUX](binding_cases/README.md#1sux)
using the PDB included with MolSysMT. No network or shared archive is
needed for that example.
The [chemical reference recipe](binding_cases/chemical_state.md)
shows how to check the CCD assignment before preparing a ligand.
The [7LA9 preparation example](binding_cases/xr7_model.md) shows why a
model can have all the original contacts and still need local repair.
In the [Leu164 example](binding_cases/leu164.md), check which atoms
moved and whether changing the overlap threshold changes the result.
The [solvent recipe](binding_cases/solvent.md) uses only records in
Git and PyUnitWizard to trace individual waters next to Tyr97 and XR7
in three dimers.

## What you can run

| Goal | Starting point | Result you can inspect |
| --- | --- | --- |
| Define a binding region or characterize a mapped interface | [BindingSite and BindingInterface walkthrough](site_interface/README.md) | Declare or resolve a site, measure contacts and burial, project contact atoms and save the observation. MolSysMT owns the underlying selection, molecular geometry and correspondence. |
| Inspect a supplied series of TIM dimers | [1TCD notebook](1tcd_interface_ensemble.ipynb) and [pinned input](../devguide/checkpoints/2026-12-11_interface_ensemble.md) | Compare contact persistence, partner motion and burial sensitivity at two sampling densities. |
| Inspect favorable and unfavorable residue pairs | [TcTIM interaction energies](interface_energy_contributions.md) | Read both signed components, whole-partner residue totals and the contribution outside a heavy-contact list. |
| Place explicit partners on template chains | [Rigid placement and interface example](../devguide/archive/rigid_template_complex_placement.md) | Inspect the fitted anchors, transforms and maps for each input occurrence. Use the maps to measure contacts on a candidate, or inspect the alignment diagnostics for an indeterminate assignment. |
| Prepare, dock and evaluate a small molecule | [3PTB walkthrough](docking_3ptb/README.md) or [PDBQT quickstart](../QUICKSTART.md#use-existing-vina-pdbqt-inputs) | Declare states, preparation, a search box and a Vina protocol. Inspect ordered poses, scores and reference RMSD. Explicit ranking or rescoring retains the original scores. |
| Compare ligands, poses or mapped receptors | [Ligand collection](../devguide/validation/e2_native_collection_2026-11-07.md#short-reviewed-public-route) and [receptor ensemble](../devguide/pending_proposals/export_binding_site_ensembles.md#reusable-export-01) | Keep per-input outcomes, pose identities, named score evaluations and maps after reopening. Positional RMSD, symmetry and clustering use the stated coordinate frame. |
| Reopen an analysis in the viewer | [Save and open H5BDM](../QUICKSTART.md#save-and-open-an-h5bdm-study) and [Sabueso Qt walkthrough](../devguide/validation/e4_qt_final_walkthrough.md) | Inspect the bound pose, search region and interaction coverage in Docking Explorer. A saved evaluated-empty analysis can be distinguished from an unevaluated one. |
| Reproduce an experimental MM/GBSA endpoint | [Reported components](../QUICKSTART.md#combine-reported-mmgbsa-energies) and [four-frame AMBER/OpenMM recipe](../devguide/validation/data/free_energy_lysozyme_relaxation_2026-12-02/README.md) | Combine the three roles, or compute their energies with OpenMM OBC2/ACE using matched AMBER parameters. The example records frame weights, role energies, their differences and omitted terms. |

The docking profile uses a rigid protein, one declared ligand state and a
specified search region. The MM/GBSA examples are endpoint controls with
declared assumptions and omissions. See the [API guide](../devguide/PUBLIC_API.md#choose-an-operation)
and [scientific scope](../devguide/SCIENTIFIC_SCOPE.md#current-received-software-and-scientific-profiles)
for applicability, input requirements and diagnostics.

## Samples, benchmarks and interoperability checks

| System or fixture | Role and evidence |
| --- | --- |
| **3PTB · trypsin–benzamidine** | Start here for known-site redocking, preparation and RMSD. Reopen the original and reordered H5BDMs to check saved pose identity, ordered ligand map, table, scores and native interaction filtering. [Docking example](docking_3ptb/README.md) · [Qt evidence](../devguide/validation/e4_qt_final_walkthrough.md) |
| **5X72 · P59/P69** | The small collection preserves successful and refused outcomes. Two compatible poses exercise Vina/Vinardo same-state rescoring, and a saved P59 study verifies RMSD and clustering with fixed atom axes. [Collection](../devguide/validation/e2_native_collection_2026-11-07.md) · [Rescoring](../devguide/archive/qualify_same_state_rescoring.md#bounded-acceptance-and-resolution--2026-11-07) · [Clustering](../devguide/validation/e3_saved_pose_study_2026-11-09.md) |
| **1IEP · Abl–imatinib** | A reference and a displaced search box exercise saved-input recovery and native replay. Two independent candidate installations reproduced their pose coordinates, ranks and scores. [Replay recipe and results](../devguide/validation/data/e5_candidate_replay_2026-12-04/README.md) |
| **1HSG/MK1 and 1STP/BTN** | The 0.4.0 redocking benchmark has 24 known-site searches and 91 poses across matched arms, seeds and efforts. The complete ledger preserves lower-effort nonrecoveries and the declared 2 Å rule. [Panel and independent readbacks](../devguide/releases/0.4.0.md) |
| **181L · T4 lysozyme L99A, benzene and p-xylene** | A paired four-receptor versus reference-only benchmark preserves 28 searches and 70 poses, together with four named H5BDM entries. The original archives can be inspected and reopened in Chromium and Sabueso Qt. [Comparison and inputs](../devguide/validation/data/site_ensemble_181l/docking_comparison_2026-12-03/README.md) · [Desktop route](../devguide/validation/e4_qt_final_walkthrough.md) |
| **T4 lysozyme L99A–p-xylene · matched AMBER models** | Separate one-frame and four-frame MM/GBSA controls verify the numerical endpoint, inherited partner parameters, reordered frames and a refusal for changed impropers. [One-frame control](../devguide/validation/data/free_energy_lysozyme_positive_2026-12-02/README.md) · [Four-frame control](../devguide/validation/data/free_energy_lysozyme_relaxation_2026-12-02/README.md) |
| **2PK4 and a saved TopoMT PISA reference** | The 2PK4 example reuses a source-bound pocket during mapped receptor preparation and Vina staging. The PISA example projects reported contacts and recovers their original source context. [Mapped pocket](../devguide/checkpoints/2026-11-24_topomt_source_frame.md#production-mapped-receptor-admission) · [Preserved interface](preserved_interface/README.md) |
| **181L with 4W52 and 4W59** | The ensemble handoff exercises per-occurrence sites, chemical states, ordered maps and accessibility controls. PharmacophoreMT received both prepared crystals and compared results in a six-receptor run. Physical access remains unresolved for both crystals. [Manifest, controls and consumer results](../devguide/pending_proposals/export_binding_site_ensembles.md) |
| **1SUX · BTS** | Locate the Phe75 pair that separates two residue lists on identical coordinates. [Recipe](binding_cases/README.md#1sux) · [Rules and controls](../devguide/validation/data/site_1sux_rules_2026-12-27/README.md) |
| **7U2Z · L7C** | Inspect the [interrupted attempt and subsequent five-pose pilot](../devguide/validation/data/openplbind_7u2z_2026-12-26/README.md) separately from the 34 poses in [four paired searches](../devguide/validation/data/openplbind_7u2z_pairs_2026-12-27/README.md). [Compare the first poses](binding_cases/README.md#7u2z) |
| **7QC5 · AQI** | Distinguish two alternative orientations at each of two sites in the tetramer. [Recipe](binding_cases/README.md#7qc5) · [Atom maps and alternate coordinates](../devguide/validation/data/openplbind_7qc5_2026-12-27/README.md) |
| **7LA9 · XR7** | Measure one ligand against chains C and E separately and together. Keep waters and ethylene glycol outside the protein footprint. [Recipe](binding_cases/README.md#7la9) · [Dimer and environment](../devguide/validation/data/openplbind_7la9_2026-12-27/README.md) |
| **Mouse MDM2–p53 · saved HADDOCK3 tutorial** | Two native protein–peptide models exercise H5BDM transport, original score and stage provenance and independent complex geometry by pose ID. This recipe starts from archived poses made by HADDOCK3. [Saved-geometry recipe](../devguide/validation/haddock3_saved_pose_receiving.md) |
| **TIMs · 1TPD and 2JK2** | Both chain assignments per template exercise the alignment ambiguity guard on the retained de novo monomer. A constructed complex independently verifies coordinate replay and interface projection. [Placement controls and offline replay](../devguide/archive/rigid_template_complex_placement.md#receiving) |
| **Four-ion and reported-energy fixtures** | Small deterministic controls exercise Site/Interface state and source mapping, positive and evaluated-empty results, and three-role MM/GBSA arithmetic and detached readback. [Site/Interface fixture](site_interface/README.md) · [Energy fixture](../devguide/validation/data/free_energy_reported_2026-12-02/README.md) |

The [OpenPLBind v2 record](../devguide/pending_proposals/qualify_openplbind_references.md)
documents the source addresses and assay provenance for 7U2Z, 7QC5 and 7LA9.
The [scientific evidence overview](../devguide/validation/scientific_evidence_overview_2026-11-04.md)
indexes additional preparation, seed, effort and scoring controls, including
earlier configurations of 3PTB, 5X72 and 1IEP. The
[0.5.0 candidate record](../devguide/releases/0.5.0_candidate.md) links
each Core and Extended criterion to its original producer or candidate check.

## Automated checks

The source suite includes focused [BindingSite](../tests/test_binding_site.py),
[BindingInterface](../tests/test_binding_interface.py),
[H5BDM](../tests/test_h5bdm.py), [pose–interaction association](../tests/test_interaction_binding.py),
[viewer add-on](../tests/test_viewer_addon.py), [1IEP replay](../tests/test_1iep_replay.py)
and [181L receptor workflow](../tests/test_181l_receptor_workflow.py) tests,
plus [MM/GBSA preparation and endpoint checks](../tests/test_mm_gbsa.py).
These exercise inputs, mappings, refusal cases and regressions. The case
reports above give the scientific populations, preparation choices and
outcomes for the measured benchmarks.
