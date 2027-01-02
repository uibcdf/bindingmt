# New-machine development handoff

Read the [clone custody checkpoint](checkpoints/2027-01-01_clone_custody.md)
for the location of the historical archive, the editable metadata
and the recoverable water-transfer draft.

The [water transfer checkpoint](checkpoints/2027-01-01_water_transfer.md)
pauses before new probe or ligand searches. Verify the shared archive,
resume the 1IEP SDF and ordered heavy-atom map, then complete its region
receipt. The widened 7U2Z region and the native 1IEP receptor are retained.

For the [follow-up](validation/data/docking_followup_2026-12-31/README.md)
use verified PyUnitWizard 0.29.8 and ensure a child Python in isolated
mode can import the same Vina, units and source as its parent. Check
the [choice protocol](archive/independent_redocking_panel.md)
before providing any reference data to a receiver. Reopen
`docking-followup-20261231/run.json` after [verifying the manifest](validation/data/docking_followup_2026-12-31/README.md#local-evidence-and-review).
The [artificial example](validation/data/docking_followup_2026-12-31/README.md#blind-exchange-control)
tests both processes. The [independent panel](validation/data/independent_panel_2026-12-31/README.md)
now includes nine real searches. The receiver committed its choices.
[Both ledger checks](validation/data/panel_outcomes_2026-12-31/README.md#receipt-and-replay)
reproduced the handoff. Retain producer custody of the original inputs.
[Repeat the matched water study](validation/data/water_methods_2026-12-31/README.md#local-replay)
with its own control archive and `replay.py`.
The [receptor region replay](validation/data/pocket_water_2027-01-01/README.md#reopen-and-verify)
uses `study.py` and the new shared archive. Keep the 7U2Z
H/556 control outside the tested region in the record. The next
registration needs a pocket definition with measured coverage. [The overlap screen](validation/data/independent_panel_2026-12-31/README.md#historical-overlap-check)
requires only the pinned source structures. The same checkpoint
includes the paired isobutyl repeat and three Recorda evaluation receipts.

Use Forgejo `main` and the local editable suite in `MolI_dev@3.14` for
[current development](ROADMAP.md#current-operational-plan). Resume the
workflow under study directly. To inspect the original producers of
11 panel receipts, [restore their incremental bundle](shared_development_data.md#recovering-the-040-panel-producers)
in a disposable repository. The former local branch is unnecessary.

For [BindingMT #2](https://git.uibcdf.org/MolI/bindingmt/issues/2), run
the [paired recipe](../examples/binding_cases/compare_fixed_waters.md)
and [local replay](validation/water_docking.md#replay-locally).
`water-docking-20261228/` has the 674-test selection and upstream
1UW6 inputs. `fixed-waters-20261228/` preserves the H/556 preparation
at `147e5481`. The standalone Vina 1.2.7 AD4 run reproduced its water
map and processed the reference output. No full suite or hosted CI ran.

Use [the first replay](https://git.uibcdf.org/MolI/bindingmt/src/commit/7c1524d093338ae87605bf0ba48b1d208b5ea3b3/devguide/validation/data/autodock4_maps_2026-12-28/README.md#replay-locally)
for `validate_autodock4_maps` and three single-water searches with
MolSysMT `950998d1`. `ad4-maps-20261228/` contains the captures and
453-test regression record. The upstream raw output and both summaries
repeated exactly.

[Reopen six water searches and the paired AD4 control](validation/data/water_probes_2026-12-28/README.md#replay-locally)
using `water-probes-20261228/` with the two previous archives. The
[cookbook](../examples/binding_cases/water_probe_sites.md) needs only
the original captures for its three cells. The 484-test selection and
91-test replay overlap. Review site coverage and unmatched predictions
before testing another pocket. The [crossed grid](validation/data/docking_workflows_2026-12-31/README.md#probe-sampling)
separates exhaustiveness from the pose cap.

For [MolSysMT #807](https://git.uibcdf.org/MolI/molsysmt/issues/807),
[repeat the consumer check](validation/data/water_probes_2026-12-28/README.md#repeat-the-provider-check)
with `hydrated-reader-20261228/` and isolated MolSysMT `1e838a157`.
The physical ligand projection matched the dry input. The separate
91-test provider selection passed.

Use [the paired cookbook](../examples/binding_cases/paired_redocking.md)
to reopen the 1UW6 evaluations directly from Git. The
[NCT A/1208 check](validation/data/nct_2026-12-28/README.md#replay-on-ixtlilton)
uses `nct-20261228/` for all raw poses, pm/fs reports and 752
passing local tests. In both budgets the first pose missed 2 Å
for every seed and preparation. All four recovered poses were second.
The [reranking recipe](../examples/binding_cases/reranking.md)
reopens 46 scores without Vina. [Replay the captures](validation/data/nct_2026-12-28/ranking.md#replay-on-ixtlilton)
from `ranking-20261228/`. Both orders put four qualifying poses first
and worsened three first RMSDs.

Use the [AD4 recipe](../examples/binding_cases/ad4_docking.md)
and [adapter replay](validation/data/ad4_adapter_2026-12-29/README.md#replay-on-ixtlilton)
with `ad4-adapter-20261229/`. The MolSysMT export at `1e838a157`
has the W reader missing in the local `950998d1` checkout. Both
BindingMT runs matched the original outputs. The 1,037 focused
tests passed. Run the [site recipe](../examples/binding_cases/water_sites.md)
and [replay](validation/data/water_sites_2026-12-29/README.md#replay-on-ixtlilton)
using `water-sites-20261229/`. The scored bytes matched the control,
with three retained rows and one displacement. All 1,065 focused tests
passed. [Reopen the 1IEP transfer test](validation/data/iep_transfer_2026-12-29/README.md#replay-on-ixtlilton)
from `iep-transfer-20261229/`. The original producer used 0.29.7. Use
0.29.8 or later for new work.
The [site comparison](../examples/binding_cases/evaluate_water_sites.md)
uses a captured hydrated result, its saved classification and a common
reference frame. [Replay the independent WAT checks](validation/data/water_screen_2026-12-31/README.md#replay-on-ixtlilton)
from `water-screen-20261231/` with the same verified providers. All
seven models kept the original labels and ranks.
[Replay the combined workflow](validation/data/docking_workflows_2026-12-31/README.md) from `docking-workflows-20261231/`.
Use `results/gal-amide/poses.json` and the matching `reference_nm.npy`
for the first PharmacophoreMT readback. In `results/extended/` the eight
free repeats have the same layout. Seven converged. Keep the three-water
isobutyl endpoint flagged alongside all original status 1 endpoints.
Prioritize independent pose and role checks. Revisit the three interrupted
backbones separately for any future water comparison. Preserve the [18 dry slots and the separate
reference ledger](archive/independent_redocking_panel.md).
The [source repeat](validation/data/docking_followup_2026-12-31/README.md#source-qualification)
passed all 4,822 tests with the integrated guide. Check the queue
before another full run. Installed and hosted validation remain separate.

For [BindingMT #127](https://git.uibcdf.org/MolI/bindingmt/issues/127)
see the [three public decisions and provider Recorda checks](pending_proposals/recorda_review.md).
[PR 128](https://git.uibcdf.org/MolI/bindingmt/pulls/128) delivered the
canonical guide after the repeat. Continue with `evaluate_water_sites`.

The [7LA9 cap replay](validation/data/docking_workflows_2026-12-31/README.md#cap-assignment)
reopened the four derived copies. Preserve the copies separately from
the source models while reviewing remaining charges and stereochemistry.

For 7LA9 start with the [solvent cookbook](../examples/binding_cases/solvent.md).
The two summaries are in Git. [Recalculate the 24 interfaces](validation/data/openplbind_7la9_solvent_2026-12-28/README.md#replay-offline)
from the original dimer inputs using MolSysMT `942c8483`. Compare
with `openplbind-7la9-solvent-20261228/`. Tyr97 has one nearby
water next to XR7 on each of six chains in one crystal. The
[position comparison](validation/data/fixed_waters_2026-12-28/README.md#limits-of-observed-oxygen-positions)
keeps those waters outside the fit. Four earlier example cells and 514 focused
tests passed locally. No full suite or hosted validation ran.

For the separate receptor models, [reopen the Leu164 controls](validation/data/openplbind_7la9_leu164_2026-12-27/README.md#replay-offline)
from `openplbind-7la9-leu164-20261227/`. With MolSysMT `560fdfd9`,
compare `tp-phi-60-generated` (all observations fixed) to
`tp-phi-120-sensitivity` (two E observations replaced). Use
`comparison.json` for movements and `protein.json` in the [parent
study](validation/data/openplbind_xr7_model_2026-12-27/README.md#replay-offline)
for each parent map. Read the [corrected resource values](validation/data/openplbind_7la9_leu164_2026-12-27/README.md#resource-correction-on-27-december)
for both studies. All 115 contacts are unchanged. Capped chemistry
remains incomplete and neutral XR7 is a separate hypothesis.
The [Leu164 recipe](../examples/binding_cases/leu164.md) compares
the two movement rules and checks the threshold sensitivity.

Use [the chemical reference replay](validation/data/openplbind_chemical_references_2026-12-27/README.md#replay-offline)
with `openplbind-chemical-references-20261227/`. MolSysMT `565e1b08`
identifies all eight CCD aromaticity conflicts and reproduces 39
saved L7C RMSDs. The `942c8483` editable can run the original 7LA9
assessment. Keep its installation untouched during the replay. The
shared `run.json` covers the initial checks. The [diagnostic output](validation/data/openplbind_chemical_references_2026-12-27/aromaticity.json)
and 461 focused tests include the later provider check. No full
suite or hosted CI ran for that earlier assessment.

Start with the [binding site cookbook](../examples/binding_cases/README.md)
or [replay 7LA9](validation/data/openplbind_7la9_2026-12-27/README.md#replay-offline)
from `openplbind-7la9-20261227/` using `previous.json` from the 7QC5
directory. The 115 protein pairs span C and E. The four original
recipes and 447 focused tests passed in
`MolI_dev@3.14` with optional test packages in scratch. `run.json`,
`evidence/review.log` and `evidence/fixtures.log` identify the producers
and checks. No full suite or hosted CI ran for this increment.

[Replay 7QC5](validation/data/openplbind_7qc5_2026-12-27/README.md#replay-offline)
from `openplbind-7qc5-20261227/`. The four AQI placements, interfaces,
footprints and sites reopen without an engine. The 437 focused tests
passed in `MolI_dev@3.14` with optional test dependencies in scratch.
Use `run.json` and `evidence/review2.log` for exact inputs and
provider identities. Resolve alternatives before assembly on `942c8483`.
The [provider check](validation/data/openplbind_7qc5_2026-12-27/README.md#provider-confirmation)
confirmed both orders on MolSysMT `b003b8a3`. Its separate output is
`openplbind-7la9-20261227/evidence/control.log`. Keep the indexed C/I
site separate from D/J.

For [1SUX](validation/data/site_1sux_2026-12-27/README.md#replay-and-remeasure)
use the Sabueso comparison, `site-1sux-20261227/` and the PDB in
MolSysMT. The [source rules](validation/data/site_1sux_rules_2026-12-27/README.md#repeat-locally)
recover both annotations, including the A Phe75 difference.
`site-contact-reviews-20261227/` contains the two case reviews,
the 7U2Z distance table and the optional AlloMT input comparison.
Use `run.json` and `evidence/projection.log` to identify the producers.
MolSysMT `942c8483` and PyUnitWizard `e26492d6` match the original
editable environment. Keep those identities when comparing later runs.
Both case reports and all 405 distances matched under nm and pm.
The 29 focused tests passed with Pytest Receptor. No full suite, wheel
or hosted validation accompanied this review. Repeat from the repository
root in Bash under the [local limits](local_development_resources.md).

```bash
python -B -m pytest --receptor=llm \
  devtools/tests/test_{binding_contact_reviews,1sux_sites}.py \
  devtools/tests/test_7u2z_{pairs,review,maps,shell}.py \
  tests/test_reporting_protocol.py
```

Use the [received DepDigest guide](archive/receive_depdigest_tracing_guide.md)
for caller tracing and the boundary between 0.15.2 and development
source. Continue local work on Python 3.14.

For the [private 0.5.0 milestone](releases/0.5.0.md) use `e4bba9a4`.
[Verify the retained wheel and run](validation/data/source_0_5_0_2026-12-27/README.md)
from the later documentation commit on `main`. The source suite included
all 26 site cases. Preserve the nine fixture hashes.

If installation qualification resumes, the [comparison](validation/data/installation_2026-12-27/README.md#verify-offline)
and [recovery command](validation/data/installation_2026-12-27/README.md#repeat-the-comparison)
preserve the separate inventories of 257 and 174 distributions.

For [BindingMT #119](https://git.uibcdf.org/MolI/bindingmt/issues/119),
[reopen the two receipts](validation/data/interface_search_2026-12-27/README.md#repeat-the-controls)
before running a new search. Use the December 15 panel and the
`foldseek-interface-local-20261227` directory. Replay needs no executable.
The optional live check needs the exact Bioconda binary. The older TIMs
query report and the current reference extractions came from separate
binaries. Check their assigned spans independently. Do not combine their
provenance. The 0.5.0 private wheel exercised both paths.

For the earlier review use the
[corrected source](checkpoints/2026-12-26_candidate_review.md#corrected-source)
at `b12b1c07`, MolSysViewer `8e7f336a` and MolSysMT `942c8483c`.
[Verify the integration and follow-up](validation/data/candidate_2026-12-27/README.md#verify-the-receipts)
before rebuilding. For the next authorized full suite, [export the pinned
site fixtures](validation/data/candidate_2026-12-27/README.md#previously-skipped-tests)
in scratch and pass all three input variables to pytest. Use the explicit
candidate configuration in isolated wheel runs. Preserve the failed
original notebook and the separate Studio reproduction. Keep the camera observation with
[MolSysViewer #414](https://git.uibcdf.org/MolI/molsysviewer/issues/414).

For the [26 December baseline](checkpoints/2026-12-26_candidate_review.md#integrated-source-and-wheels)
use the [isolated installation and preflight profiles](validation/data/candidate_2026-12-26/README.md#rebuild-the-local-installation).
Verify the receipt before loading the two wheels. The receiving pair
uses BindingMT `3611a93c`, MolSysMT `942c8483c` and MolSysViewer
`a35d909f`. Use the additional solvent environment described below.
Keep the [saved panel](validation/data/panel_diagnostics_2026-12-26/README.md)
separate from new docking calculations. Verify the [follow-up receipt](checkpoints/2026-12-26_candidate_review.md#follow-up-controls)
before staging the View-compatible Sabueso host or the 7U2Z inputs.
Use the [second turn results](checkpoints/2026-12-26_candidate_review.md#reopen-the-shared-results)
to check six Qt selections, the five saved poses and both solvent
histories in one offline readback.
The [notebook readback](validation/data/candidate_2026-12-26/README.md#verify-the-notebook-evidence)
checks six selections against Python and Qt with the standard library.
On the original viewer wheel, select the BindingMT workspace after the first
canvas appears. For [PR 412](https://git.uibcdf.org/MolI/molsysviewer/pulls/412)
run [`verify_lab.py` with the shared root and `--pair`](validation/data/candidate_2026-12-26/README.md#private-viewer-wheels).
It includes the earlier source retest. On [the integrated viewer](checkpoints/2026-12-26_candidate_review.md#integrated-viewer)
count one explorer request and one mount before the second cell and
again when opening a saved study directly from Studio. Check for page
errors even when the five rows appear. Require an empty creation form
after switching to geometry alone. Use the pinned version bases below the
[installation steps](validation/data/candidate_2026-12-26/README.md#rebuild-the-local-installation)
when later MolSysMT tags change the computed version.

For the earlier [View source pair](checkpoints/2026-12-25_view.md) use the add-on
with MolSysViewer [`f91a6164`](https://git.uibcdf.org/MolI/molsysviewer/commit/f91a6164a9f23205e59bba85f8cd427e498fc652)
and MolSysMT `4c120436`. The requested viewer revision is now in the
history of Forgejo `main` at `a35d909f`. Preserve the original providers
for older wheel and notebook receipts.

Use the [December 14 review](checkpoints/2026-12-14_candidate_review.md)
for the earlier candidate pins and receipt.
For the [residue-pair walkthrough](../examples/interface_energy_contributions.md)
reuse the P52270 ZIP in [shared storage](shared_development_data.md).
Retain the prepared indices when calling the MolSysMT partition API.
For the independent OpenMM Context check use mapped particle indices.
The [optional cell counts](checkpoints/2026-12-14_candidate_review.md#optional-cell-coverage)
need MolSysMT `75bbb6a46` from the start of the example.

The [MM/GBSA study](mm_gbsa_openmm_study.md) uses that MolSysMT revision
and the candidate wheel for its [Reference query comparison](validation/data/free_energy_queries_2026-12-14/README.md#replay-and-custody).
Check the shared manifest before rerunning. Use the [execution record](validation/data/free_energy_execution_2026-12-14/README.md)
for the new estimator, both query modes and the deposited 181L/187L
inputs. Reopen the [four pinned endpoints](validation/data/free_energy_execution_2026-12-14/README.md#pinned-execution-on-ixtlilton)
without a GPU via the shared receipt. Use MolSysMT `f4aec301e` for the [derived-partner
and polar replay](validation/data/free_energy_execution_2026-12-14/README.md#receiving-mapped-partners-and-polar-obc2).
Reuse the supplied complex for this control. For the two new crystal
parents run [the shared 181L/187L readback](validation/data/free_energy_parents_2026-12-14/README.md#replay-on-ixtlilton).
It requires no AmberTools executables. Preserve both sets of original
particles and maps. The charged Lys162 models are unrelaxed controls.
Run [the terminal comparison readback](validation/data/free_energy_tail_2026-12-14/README.md#replay-on-ixtlilton)
against both shared directories. The 164-residue parents include a modeled
tail. All four hydrogen-only files were rechecked on the shared mount.
Use the relaxation records to bind the new coordinates to their parent.
For the [static controls](validation/data/free_energy_static_2026-12-15/README.md#replay-on-ixtlilton)
pin MolSysMT `26aa3071d`. The shared receipt covers the four all-atom
minimizations, 12 AMBER restarts and four detached endpoint reports.
Reopen with the two earlier input receipts. The numerical comparison
used decoded AMBER coordinates for both engines.
Reopen the [two periodic controls](validation/data/free_energy_solvated_2026-12-15/README.md#replay-on-ixtlilton)
using the original H-only 164-residue inputs and MolSysMT `e2fbd869b`.
The reports, atom maps and four Recorda operations passed. Preserve
those inputs and use MolSysMT `3685b7072` for the [solvent-only replay](validation/data/free_energy_solvent_2026-12-26/README.md#replay-on-ixtlilton).
Both Recorda journals reopened. Each run stopped at one iteration.
The [2,048-callback runs](validation/data/free_energy_solvent_2026-12-26/README.md#receiving-the-convergence-test)
provide separate H5MSM carriers for the constraint check. Both reached
the budget. Restore the historical MolSysMT Python provider to reproduce
complete AMBER import reports. The newer provider adds a diagnostic.
The [paired extension](validation/data/free_energy_solvent_2026-12-26/README.md#extension-results)
started from the original periodic models. Both converged. The carriers
precede the zero-step constraint projections. [Verify both starts](validation/data/free_energy_solvent_2026-12-26/README.md#verify-and-replay-the-starts)
with the solvent wheel interpreter. Both reports reproduced exactly.
Use the projected positions for the solute restraint centers. Review the
[paired cost pilot](mm_gbsa_openmm_study.md#paired-cost-pilot) before
requesting a new operator turn. No dynamics ran.

Reproduce the [TIMs area comparison](checkpoints/2026-12-14_tims_area_matching.md#offline-replay)
with the shared input ZIP and the earlier TcTIM records. Python alone
can verify the trial selection, matched pairs and separation controls.
Use a fresh output directory for any molecular replay.

Start the [TcTIM orientation replay](checkpoints/2026-12-14_tctim_orientations.md#offline-replay)
from the shared P52270 subset and prepared 1TCD. The CSV check only
needs Python and the two local reduction scripts. Full measurements
also need MolSysMT and the pinned external calculators.

Reopen the [capped-chain control](checkpoints/2026-12-14_terminal_caps.md)
with the bundled L99A H5MSM, BindingMT `0bbc78db` and MolSysMT `2611a71c6`. Preserve cap
indices during contact comparisons and use only amino-acid anchors.

Use the [1TCD contact-area study](checkpoints/2026-12-14_interface_contact_areas.md)
for the temporary Voronota binary digest check, verified TIMs input and
separate Sabueso surface record. No system installation is needed.

For [P52270 energy attribution](checkpoints/2026-12-14_interface_energies.md#offline-replay)
use BindingMT `88f0e090`, MolSysMT `2611a71c6` and the TIMs alternatives
archive. Rebuild each model to obtain its construction identity.
Each run needs all prepared atoms, including hydrogens. Use the original
heavy contacts only to select the reported pairs. The
[TIMs receipt](checkpoints/2026-12-14_interface_energies.md#tims-reception)
links the wider panel to those revisions.

For [rigid screening](checkpoints/2026-12-14_rigid_trials.md#offline-replay)
use BindingMT `833d7e80`, MolSysMT `c4c0c08b9` and the pinned TIMs
homodimer archive. Read 1MO0 for each accession.
The example keeps the whole radial sweep and replays three IDs per source.
Use the [second archive](checkpoints/2026-12-14_rigid_trials.md#tims-reception)
for the 24 received controls, with the original 1MO0 inputs.

For [OvTIM](checkpoints/2026-12-14_ovtim_pairs.md#offline-replay),
use BindingMT `5e6c15da`, MolSysMT `bfa604e1c` and the pinned TIMs
consensus archive. Compare placements 3 through 7 in that order and
keep the first three as a separate subset. The [TIMs receipt](checkpoints/2026-12-14_ovtim_pairs.md#tims-receipt)
identifies the second archive and the consumer for both relaxation seeds.

Start with the [December 11 audit](checkpoints/2026-12-11_audit.md).
For [mechanical response](checkpoints/2026-12-12_interface_mechanics.md#offline-replay),
start with the archived JSON and the shared SKEMPI snapshot. Replay the
ranks and rejection checks before any new network solves. Use the five
pinned source revisions to reproduce the measurements.
For the [second dimer](checkpoints/2026-12-14_s100a6_motion.md#offline-replay),
start with the NumPy reader and shared S100A6 data. The full replay uses
four pinned libraries. Compare both chain orders and preserve the 99
original pair identities.
The [MalK replay](checkpoints/2026-12-14_malk_motion.md#evidence-and-offline-replay)
prints both domain and contact changes from the archived data. Use the
open state as the reference and preserve both chain assignments.

For supplied dimers use the [coordinate-only replay](checkpoints/2026-12-11_same_axis.md)
with MolSysMT `db49e9a3e`. Check both backbone fits and the lost and
gained pairs. The original placement replay still exercises profile 0.1.
The [Praxis comparison receipt](checkpoints/2026-12-11_same_axis.md#praxis-receipt)
includes the dry minimization and two-Met37 controls.
Use the [1TCD replay](checkpoints/2026-12-11_interface_changes.md) to
check distances and areas on the original heavy-atom axes. Record versions
from the source being tested when comparing complete reports. Check out
`26841b73` for the [retained JSON](checkpoints/2026-12-11_interface_changes.md#retained-report).
For the [series replay](checkpoints/2026-12-11_interface_ensemble.md),
use the saved signed basis, central frame 1 and the two endpoints.
Pin `bf4c04a9` for the [two saved area reports](checkpoints/2026-12-11_interface_ensemble.md#retained-evidence).
Pin `0ce915fd` for the [new comparison](checkpoints/2026-12-11_burial_sampling.md#retained-evidence)
and its independent rotation scripts. TIMs reproduced both area reports
and the [full comparison](checkpoints/2026-12-11_burial_sampling.md#independent-comparison-receipt).
They reviewed the saved rotation summary. Keep interpretation
and further proposal selection in [Praxis #21](https://git.uibcdf.org/MolI/praxis/issues/21).
Run the [rigid-body replay](archive/rigid_body_sampling.md#local-checks-and-receipt)
one input at a time with MolSysMT `1d22aff13`. Compare the original and each
copy against the [shared receipt](checkpoints/2026-12-11_rigid_body.md#retained-files).
Use the [TIMs archive](checkpoints/2026-12-11_rigid_body.md#praxis-receipt)
for the separate 24-attempt check.
TIMs reproduced the [two public interface routes](checkpoints/2026-12-11_praxis_interfaces.md).
Run the replay with `--compare` to check copy maps and both RMSD directions.
Omit it to measure the original H5MSM poses directly in nm² and Å².
For [reference-based assessment](checkpoints/2026-12-11_reference_interface.md),
verify the shared `reference-interface-2026-12-11` receipt or use the Python
3.14 generator and an isolated Python 3.12 DockQ control.
For the [Praxis receipt](checkpoints/2026-12-11_reference_interface.md#praxis-receipt)
use `reference-praxis-2026-12-11` and source stamps on fresh checkouts.
BindingMT `5f4a357a` predates the reference function.
For [shape controls](checkpoints/2026-12-12_shape_controls.md), start
with the saved reports and offline summary. Recalculation requires the
pinned wheel and an authorized local Rosetta tree. No backend is enabled.
The corrected source passed 369 focused tests. See the later [0.5.0 qualification](releases/0.5.0.md).

For the transition to case-led work, start from Forgejo `main` with the
[pilot handoff](checkpoints/2026-12-05_pilot_handoff.md) and the
[worked cases](../examples/README.md).

The [template complex placement handoff](archive/rigid_template_complex_placement.md)
records the strict Praxis receipt. The [invariant-anchor replay](archive/invariant_template_complex_placement.md#invariant-anchor-replay)
uses five originals in the shared `tims-invariant-anchors-2026-12-11` directory.

Reusable Ixtlilton data are available through the [shared development data guide](shared_development_data.md).
It gives fresh clones the archive and manifest paths for the 0.4.0 panel,
3PTB, the 181L ensemble input and the saved validation runs.
See the [local resource lifecycle](local_development_resources.md) for
isolated environments, cleanup and the resources kept for the 0.5.0 candidate.

## 0.4.0 closeout and 0.5.0 planning

The [0.4.0 source record](releases/0.4.0.md) describes the shared 24-row
redocking panel, its independent saved-result replays and the bounded
molecular review. The private tag resolves to `f27608c1`. The exact
Ixtlilton Linux source suite passed 4,237 tests with 26 expected skips.
[Published tag](https://git.uibcdf.org/MolI/bindingmt/src/tag/0.4.0) ·
[BindingMT #7](https://git.uibcdf.org/MolI/bindingmt/issues/7).

The [0.5.0 work plan](releases/0.5.0_plan.md) pairs the live 3PTB E4
review with a comparative docking study on the verified 181L ensemble.
The integration branch `dev/0.5.0-integration` combined the MM/GBSA Reference
archive tag with the three HADDOCK3 receiving commits. The integration
verified byte-identical HADDOCK3 fixtures and passed
99 focused tests for H5BDM, ensemble intake, MM/GBSA and reporting.
The relocated 3PTB H5BDM displayed the bound pose and both analysis
counts in Chromium. The [System follow-up](validation/data/studio_system_review_2026-12-03/README.md)
records the compact active-pose summary and keyboard score inspector.
The follow-up with MolSysViewer `6f85283a` verified the height-only
public API and archived updated 3PTB and 181L notebooks.
[Notebook captures](validation/data/studio_notebook_dimensions_2026-12-04/README.md).

The ordinary H5BDM route now reopens the saved association. Chromium
received both 3PTB cases, the translated coverage control and the named
181L entries in the same view. Sabueso `448a43c7` reopened the original
standalone 3PTB archive and verified the pose, atom map and native filter.
Sabueso `2bb4bcb5` reopened all four named entries in the exact original
181L study on Qt 6.11.2.
[Direct-opening receipt](validation/data/e4_direct_open_2026-12-03/README.md) ·
[Sabueso #154](https://git.uibcdf.org/MolI/sabueso/issues/154) ·
[0.5.0 candidate walkthrough](releases/0.5.0_plan.md#run-the-candidate-walkthrough).
For 181L, the first paired search saved and independently
reopened both entries. The [completed 181L comparison](validation/data/site_ensemble_181l/docking_comparison_2026-12-03/README.md)
retains 28 native results and 70 poses. Both benzene arms recovered in both
paired blocks at matched docking CPU cost. An independent wheel reopened
the named H5BDM and recomputed the comparison. The same archive supplies
the later desktop replay. The held-out assessment remains a separate step.
[E4 browser inputs](validation/data/e4_browser_2026-12-03/README.md) ·
[181L paired receipt](validation/data/site_ensemble_181l/docking_pair_2026-12-03/README.md).

The [0.5.0 candidate record](releases/0.5.0_candidate.md) preserves the earlier
qualification. The isolated wheel at `a127e0db` has installed Extended and 181L
evidence, 12 H5BDM failure controls and the MM/GBSA Reference and detached
reader receipts. The exact Linux Python 3.14 source suite passed with
4,274 passes and 26 expected skips. The Ixtlilton turn is released and
the private manifest is verified. The separate candidate installs have
replayed the 1IEP pair with zero drift, and the archived 3PTB capture recipe
reproduces both fixed-camera PNGs byte for byte. The
[final desktop walkthrough](validation/e4_qt_final_walkthrough.md#received-in-qt-on-2026-12-05)
passed with Viewer `843b802f` in Sabueso Qt. The two 3PTB files and all
four named 181L entries restored their original tables and active pose.
Use Sabueso main `19d9ce72` for the next H5BDM run. Sabueso passed
36 offline checks and reopened reordered 3PTB and all four 181L entries
on the [integrated host](validation/e4_qt_final_walkthrough.md#integrated-sabueso-replay).
The [narrow table follow-up](validation/e4_qt_final_walkthrough.md#narrow-table-follow-up)
keeps Rank and pose IDs on one line in the same 3PTB Qt window.
[1IEP replay](validation/data/e5_candidate_replay_2026-12-04/README.md) ·
[Fixed-camera PNGs](validation/data/e4_fixed_camera_2026-12-04/README.md) ·
[MolSysViewer #390](https://git.uibcdf.org/MolI/molsysviewer/issues/390).

The [Binding Free Energies plan](binding_free_energy_implementation_plan.md)
uses the native OpenMM 8.6.1 controls for its first MM/GBSA operation.
The [runnable endpoint control](../examples/mm_gbsa_components.py) verifies
the manifest and role maps, computes the three-state differences and
reopens the saved result. The [receiving record](validation/data/free_energy_reported_2026-12-02/README.md)
covers live MolSysMT queries and readback on an independently installed wheel.
The [archived endpoint](validation/data/free_energy_reported_2026-12-02/endpoint.json)
retains the reported-component control.
The [real molecular reference](validation/data/free_energy_lysozyme_2026-12-02/README.md)
reproduces OpenMM and AMBER on the original OpenMMTools p-xylene frame.
Four changed improper torsions make the original partners a negative
control. The [matched p-xylene package](validation/data/free_energy_lysozyme_positive_2026-12-02/README.md)
adds the inherited AMBER partners, fixed-state H5MSM, role maps and the
wheel-produced result. The source installation reopened the record and
reproduced ΔMM +200.077864 and ΔGBSA +1.099535 kJ/mol. The public AMBER
importer at MolSysMT `ab434ec69` now reproduces all 36 Reference energies.
The public BindingMT `estimate_mm_gbsa` now combines it with MolSysMT's
inheritance check at `0771b0d7c`. Both altered partners fail before energy
evaluation. The installed Linux wheel verifies calculation and detached
readback. Resume with the 0.5.0 release matrix and the common
preparation for the five crystals starting at 181L. [Live endpoint](validation/data/free_energy_lysozyme_relaxation_2026-12-02/README.md#bindingmt-live-endpoint).
Local execution receipts are in `.molsyssuite/bindingmt-release-040.zhFwb4/`.
Ixtlilton's RTX 2080 Ti can run the real OBC2/ACE models with process-local
NVRTC 13.0.88. The [four-structure receiving record](validation/data/free_energy_lysozyme_relaxation_2026-12-02/README.md)
links both downloadable inputs and the commands for replay. GPU 2 reproduced
GPU 1's frozen energy file exactly. CPU Reference and AMBER covered all
four geometries. The public estimator reproduced the ordered Reference result.
The [GPU invocation](validation/data/free_energy_lysozyme_cuda_2026-12-02/README.md)
records the historical compiler setup. For a new run use the current
driver and verify compiler compatibility in task-owned scratch.
[MolSysMT #715](https://git.uibcdf.org/MolI/molsysmt/issues/715) now
provides per-context controls. The [four-frame replay](validation/data/free_energy_execution_2026-12-14/README.md#numerical-replay)
checks CUDA double and Reference through the BindingMT evaluator.
[AMBER model request](https://git.uibcdf.org/MolI/molsysmt/issues/711) ·
[Selection defect](https://git.uibcdf.org/MolI/molsysmt/issues/710) ·
[Provider controls](validation/data/free_energy_openmm_2026-12-01/README.md#molsysmt-provider-operations-on-2026-12-02).

## Current checkpoint — 2026-11-29

Resume on `main` in `MolI_dev@3.14` with private Forgejo as `origin`.
The [workspace continuity record](checkpoints/2026-11-19_forgejo_continuity.md)
explains the editable installs, local custody and Forgejo-only route.

The [private 0.3.0 source milestone](RELEASE_MILESTONES.md#development-toward-030)
points to `f7e6df6b` for the declared Core profile. The
[direct H5BDM viewer intake](h5bdm_implementation_plan.md#reopen-a-saved-docking-study-in-docking-explorer)
uses the original bindings. The 3PTB RMSD report and browser receipts are under
`.molsyssuite/bindingmt-core-review.CnbNxq/`. Open `review/3ptb-review.ipynb`
with the `MolI_dev@3.14` kernel to load the copied archive and explicit
reference together. `live-visual-wheel/` holds the five canvas captures and
independent pixel comparison. `private-wheel/` holds the exact `a7ddbb3f`
artifact and its receipt, and `core-installed-suite.*` records 403 installed
passes. The [full Linux source gate](RELEASE_MILESTONES.md#full-linux-qualification-of-the-030-source-candidate)
passed on selected `f7e6df6b` with 4,229 passes and 26 optional reference
cases skipped. Its Ixtlilton unit exited and the turn is released.
Raw evidence is in `.molsyssuite/bindingmt-f7e6df6b.cl37_bsk/`. The next
planned milestone follows the [0.4.0 scientific qualification plan](validation/scientific_panel_plan_0.4.0.md).
Its resumption checkpoint is recorded below. Conda delivery is deferred.

The [installed Site and Interface check](releases/0.2.0_candidate.md#installed-site-and-interface-check-on-the-successor-wheel)
records 126 tests and the original mapped T1 and PeptideMT exchanges on the
private `9442a721` wheel. Retain `.molsyssuite/site-interface-9442a721.wtoSuH/`
for exact inputs and receipts. The public candidate review under
[BindingMT #66](https://git.uibcdf.org/MolI/bindingmt/issues/66) can use
these same checks when the provider combination is selected.

H5BDM 0.1 has an explicit reader and writer default. The reader reports
the stored container version and distinguishes malformed headers,
unsupported revisions and unsupported profiles. Its `docking_study` profile
opens multiple saved results by name. The [relocated 5X72 study](h5bdm_implementation_plan.md#named-5x72-docking-study)
verified three P59 and two P69 poses, each entry's own carrier and maps,
and the original E2 report and success/refusal/success outcomes. The writer
refused a P59 pose paired with the P69 carrier. The local H5BDM selection
passed 54 tests using routine Pint nm/ps. The
[quickstart](../QUICKSTART.md#save-and-open-several-named-docking-results)
shows the public route for saving and reading those entries.

The [private wheel check](h5bdm_implementation_plan.md#installed-development-check)
reopened that exact archive and passed the three targeted tests from the
installed `3147eaac` artifact. The wheel and receipt are in
`/tmp/bindingmt-h5bdm-installed.sWjPpf/`. After the multi-structure,
historical fixture and diagnostic repairs, the
[successor source run](h5bdm_implementation_plan.md#successor-source-validation)
at `9442a721` passed 4,172 items and skipped 82 provider-specific cases.
All 55 previously failed items passed, as did all H5BDM checks. The run
verified exact editable metadata and fixed provider inputs. The
[installed successor](h5bdm_implementation_plan.md#installed-successor-wheel-and-5x72-chromium-readback)
passed four tests and rendered the five verified 5X72 frames in Chromium.
Ixtlilton released the turn. The [3PTB walkthrough](../examples/docking_3ptb/README.md)
used that wheel to dock from H5MSM, view five poses and reopen only the saved
H5BDM in a fresh process. The [executed receipt](h5bdm_implementation_plan.md#3ptb-from-h5msm-to-a-portable-docking-study)
identifies the artifacts in `.molsyssuite/bindingmt-3ptb.xdgXOO/`.

The independent [7U2Z pilot](pending_proposals/qualify_openplbind_references.md)
has a [reproducible five-pose review](validation/data/openplbind_7u2z_review_2026-12-27/README.md#reproduce-the-measurements)
in the local editable environment. Use `openplbind-7u2z-review-20261227/`
with the original controls and results. [Reproduce the receptor and maps](validation/data/openplbind_7u2z_shell_2026-12-27/README.md#repeat-locally)
from `openplbind-7u2z-shell-20261227/` and
`openplbind-7u2z-maps-20261227/`. The engine comes from
verified local inputs in task scratch. [Reopen the four seed pairs](validation/data/openplbind_7u2z_pairs_2026-12-27/README.md#replay-without-docking)
with `openplbind-7u2z-pairs-20261227/`, the shell and December 26
controls. This replay needs no Vina. It reproduces all 34 poses and
the four recoveries with fixed waters. [Replay the eight first poses](validation/data/openplbind_7u2z_contacts_2026-12-27/README.md#reproduce-the-measurements)
to verify all 45 contact histories and 405 distances. The separate
[7QC5 observations](validation/data/openplbind_7qc5_2026-12-27/README.md) use their
own original assembly, atom map and occupancies.

The original scientific panel stays paused at its recorded template assessment.

## Other active and historical workstreams

The [`0.2.0` source checkpoint](releases/0.2.0_candidate.md) records the
initial BindingSite and BindingInterface closeout.
PeptideMT published the two outstanding acceptances in
[BindingSite #43](https://git.uibcdf.org/MolI/bindingmt/issues/43#issuecomment-11738)
and [BindingInterface #44](https://git.uibcdf.org/MolI/bindingmt/issues/44#issuecomment-11740).
The lightweight tag points to `7f870bf`. The complete suite and installed
verification are [deferred validation](releases/0.2.0_candidate.md#deferred-validation).
Preserve the `3b9f2a0` wheel and receipt as the preliminary baseline.

The [0.4.0 panel checkpoint](validation/scientific_panel_checkpoint_2026-11-30.md)
records the corrected occupancy round trip for both references, the reconstructed
terminals and application of the archived templates. Both cases passed
preparation and native Vina input parsing. [Row 0](validation/scientific_panel_checkpoint_2026-11-30.md#first-registered-search-and-relocated-readback)
completed, the relocated H5BDM reproduced its result and evaluation, and the
turn was released. [Row 1](validation/scientific_panel_checkpoint_2026-11-30.md#second-registered-search-and-relocated-readback--2026-12-01)
recovered the reference at rank 1. The relocated H5BDM reproduced both
poses and the original evaluation. The [completed 1HSG rigid arm](validation/scientific_panel_checkpoint_2026-11-30.md#completed-1hsg-rigid-arm--2026-12-01)
accounts for six rows. The [completed 1HSG case](validation/scientific_panel_checkpoint_2026-11-30.md#completed-1hsg-case--2026-12-01)
includes all six matched arm pairs and verified archives. The
[first 1STP rigid pair](validation/scientific_panel_checkpoint_2026-11-30.md#first-1stp-rigid-pair--2026-12-01)
recovered the reference at both efforts. The [completed 1STP rigid arm](validation/scientific_panel_checkpoint_2026-11-30.md#completed-1stp-rigid-arm--2026-12-01)
establishes the rigid baseline. The [completed saved comparison](validation/scientific_panel_checkpoint_2026-11-30.md#completed-saved-panel-comparison--2026-12-01)
accounts for all 24 evaluated rows and 91 poses. The
[0.4.0 record](releases/0.4.0.md) gives the shared archive and the
provider-scoped review. It is the entry point for the private exact-source
qualification.
The registered runtime tree is retained at
`.molsyssuite/bindingmt-panel-040.xVerSV/bindingmt-source-b73a8f7b/`.
Put that root on `PYTHONPATH` before the current checkout when replaying
a row with the registered BindingMT runtime.

For [BindingMT #54](https://git.uibcdf.org/MolI/bindingmt/issues/54), use the
[saved HADDOCK3 example and receipt](validation/haddock3_saved_pose_receiving.md).
The two tutorial poses have verified maps for both participants. The
[consumer rehearsal](validation/haddock3_saved_pose_receiving.md#rehearsal-of-the-peptidemt-evaluation)
reproduces the receptor-based comparison. The owner receiving input is the
same H5BDM, the consumer script and its receipt. The
[stage audit](validation/haddock3_saved_pose_receiving.md#atom-correspondence-through-the-archived-stages)
adds submitted-to-saved maps, native model ancestry and unmatched hydrogen
indices as a companion manifest.

The [181L site ensemble](pending_proposals/export_binding_site_ensembles.md) is available for [BindingMT #103](https://git.uibcdf.org/MolI/bindingmt/issues/103),
with the exact ZIP identity and reusable export receipt.
[Verify the unchanged ZIP under three unit policies](pending_proposals/export_binding_site_ensembles.md#exact-coordinate-readback-on-27-december)
before repeating consumer annotation. The reader uses native nm for
each ordered site and preserves the caller's units. Resume the
accessibility qualification from the
[control manifest and ZIP](pending_proposals/export_binding_site_ensembles.md#accessibility-qualification).
PharmacophoreMT verified all five observed controls by occurrence ID.
The [prepared manifest revision](pending_proposals/export_binding_site_ensembles.md#prepared-crystal-manifests--2026-12-01)
now carries the H5MSMs and maps from
[MolSysMT #702](https://git.uibcdf.org/MolI/molsysmt/issues/702). The
relocated readback verified both chemical states and all 35 ordered
site atoms per crystal. PharmacophoreMT completed the
[prepared query intake and fixed-query comparison](pending_proposals/export_binding_site_ensembles.md#pharmacophoremt-receiving-and-paired-comparison--2026-12-01).
Use the confirmed 19-compound results as a frozen baseline. Independent
confirmation belongs to PharmacophoreMT and physical access remains
unresolved for the observed crystals.

The
[binding request quickstart](../QUICKSTART.md#export-a-binding-request) has
[executed source evidence](binding_site_owner_receiving.md#public-request-quickstart).

The [native docking quickstart receipt](PUBLIC_API.md#native-docking-quickstart-receiving)
identifies the exercised guide, exact provider composition and retained JSON
and H5MSM outputs. Reuse the saved result for persistence checks.

[OpenPLBind v2 receiving](pending_proposals/qualify_openplbind_references.md)
records exact catalog and coordinate hashes, three selected ligand instances
and the saved 7U2Z Site, Interface and footprint. Resume from its mapped
assembly 2 H5MSM views. Both mapped dry PDBQT inputs and the Vina 1.2.7
overlay are retained. Use the [shared 30-input replay](validation/data/openplbind_7u2z_2026-12-26/README.md)
and preserve the November interruption and December post-write assertion.
The independent receipt and evaluation reproduce without loading Vina.
Keep the recorded proximal waters with the observed reference.
The [BindingMT offline replay](pending_proposals/qualify_openplbind_references.md#bindingmt-offline-receiving)
verified all three assay assertions and structural instance keys using the
pinned Sabueso reader. Reuse its receipt when admitting a pilot case.
The independent original panel has its own resumption checkpoint.

The [MolSysMT atom-map API receiving checkpoint](checkpoints/2026-11-25_molsysmt_atom_map_api.md)
records the provider transition for site projection, interface context and
map-aware export under [BindingMT #41](https://git.uibcdf.org/MolI/bindingmt/issues/41).
The [installed development wheel](checkpoints/2026-11-25_molsysmt_atom_map_api.md#installed-development-wheel)
passed the focused selection through both provider entries.
Forgejo [PR #98](https://git.uibcdf.org/MolI/bindingmt/pulls/98) and
[PR #99](https://git.uibcdf.org/MolI/bindingmt/pulls/99) closed after
reconciling their already integrated changes on `main`. Seven focused
structure and atom-map cases passed on the integration branch.

The [current owner and consumer dispositions](checkpoints/2026-11-24_site_interface_closeout.md#current-owner-and-consumer-dispositions)
are the starting point for the next case. They record the historical central
thread at [MolSysSuite #126](https://git.uibcdf.org/MolI/MolSysSuite/issues/126),
the bounded Interface source-development disposition and the follow-ups.
The [shared review update](https://git.uibcdf.org/MolI/MolSysSuite/issues/126#issuecomment-11580)
submits the three PeptideMT consumer acceptances for reconciliation.

The [placement replay checkpoint](checkpoints/2026-11-24_site_placement_unit_replay.md)
records current native box recipe versions, exact cross-policy tests and
historical replay. The [finite T1 decision](https://git.uibcdf.org/MolI/bindingmt/issues/43#issuecomment-11555)
records the subsequent acceptance of the exact TopoMT payload.

The [regional pharmacophore association](binding_site_pharmacophore_association.md)
records source receiving for Case H, including the exact owner files, optional
native reader, mapped synthetic control and replay after changing policy.
The
[joint PeptideMT P2 decision](binding_interface_peptide_receiving.md#p2-joint-acceptance--2026-11-24)
records the published producer commit and three verified pairs.
The [joint H decision](binding_site_pharmacophore_association.md#joint-case-h-acceptance-and-python-consumer-adoption)
records the verified Python consumer under #43. The
[P3 publication receipt](binding_interface_peptide_receiving.md#p3-published-source-and-agreed-reference--2026-11-25)
confirms that PeptideMT published the tested P2/P3 source tree and agreed
the exact BindingMT reference. The [joint P3 decision](https://git.uibcdf.org/MolI/bindingmt/issues/44#issuecomment-11466)
accepts the finite synthetic reporting call. The [joint first P1 decision](https://git.uibcdf.org/MolI/bindingmt/issues/44#issuecomment-11572)
accepts the finite pair and comparison at the published tree. The
[migrated second P1 replay](binding_interface_peptide_receiving.md#migrated-second-p1-replay-with-current-molsysmt)
passed at the published producer with the current MolSysMT path and is
[jointly accepted](https://git.uibcdf.org/MolI/bindingmt/issues/44#issuecomment-11740).
The [K/N input receipt](binding_site_owner_receiving.md#independent-receiving-of-the-receptor-and-c15)
verifies the common receptor and the separate 15-group C15 projection.
The [receptor/site rehearsal](binding_site_owner_receiving.md#receptor-and-site-envelope-rehearsal)
exercises relocation, absent-site isolation and crossed-input refusal.
The [independent K/N receiving](binding_site_owner_receiving.md#independent-receiving-of-the-peptidemt-kn-packages)
reproduced both published outputs and isolated N. The
[joint pre-provider decision](https://git.uibcdf.org/MolI/bindingmt/issues/43#issuecomment-11738)
records the accepted exchange.
The [BindingRequest source regression](binding_site_owner_receiving.md#bindingrequest-regression-with-current-molsysmt)
passed with MolSysMT `98d662b`. Use the
[prepared regression scope](releases/0.2.0_candidate.md#regression-preparation).

The [installed development check](releases/0.2.0_candidate.md#installed-development-check-for-p1-and-h)
uses the verified `33b5a36` wheel for 16 saved P1 and ten saved H checks.
Retain that evidence for its declared installed development profiles.

The [Interface geometry replay checkpoint](checkpoints/2026-11-24_interface_geometry_replay.md)
records the new fingerprint convention, historical compatibility and the
actual replay results. The [installed replay check](releases/0.2.0_candidate.md#installed-development-check-for-cross-policy-replay)
passed for both native Site placement profiles and Interface annotation.
The optional [PyUnitWizard #85 replay](checkpoints/2026-11-24_unit_policy_receiving.md#pyunitwizard-85-receiving--2026-11-24)
uses the corrected editable source and the isolated unyt overlay.

The [TopoMT source-frame checkpoint](checkpoints/2026-11-24_topomt_source_frame.md)
records the failure reproduction, 0.2 compatibility and 261 passing checks
per policy. The [exact normalized #73 input](checkpoints/2026-11-24_topomt_source_frame.md#exact-normalized-input-and-preparation-preflight--2026-11-24)
passed H5MSM readback. The [production mapped-receptor admission](checkpoints/2026-11-24_topomt_source_frame.md#production-mapped-receptor-admission)
verifies the exact T1 payload and crossed-map refusal through the normal
problem and staging path under both unit policies. The [finite T1 source acceptance](https://git.uibcdf.org/MolI/bindingmt/issues/43#issuecomment-11555)
is recorded in #43. The [installed T1 development check](releases/0.2.0_candidate.md#installed-development-check-for-mapped-t1)
verifies the exact admission and crossed-map controls from the private wheel.

The [source-bound TopoMT Site checkpoint](checkpoints/2026-11-24_topomt_site_application.md)
records the admitted #73 input, source composition and 160 passing cases per
unit policy.

The [viewer panel shutdown checkpoint](checkpoints/2026-11-24_viewer_panel_shutdown.md)
records the Python exit reproduction, finalizer correction and the 35 passing
widget/player checks under both unit policies. Reopen Studio Addons from the
editable checkout and select [BindingMT](pending_proposals/qualify_saved_result_addon.md#studio-addon-title)
for the live 3PTB review.

The [reported Site application checkpoint](checkpoints/2026-11-24_reported_site_application.md)
records the saved A/B/mixed cases, their original native source and the exact
source and staged checks.

The [Site and Interface closeout checkpoint](checkpoints/2026-11-24_site_interface_closeout.md)
records all current owner handoffs and the exact public saved Interface replay.

The [saved TopoMT Interface scope check](checkpoints/2026-11-24_topomt_interface_scope.md)
records the reproduction, source and staged tests under nm/ps and pm/fs.
Use the existing receiving issues for the next exact provider input.

The [shared unit policy check](checkpoints/2026-11-24_unit_policy_receiving.md)
records the two import orders, exact provider sources and isolated unyt overlay
used for the 14 passing `MolI_dev@3.14` checks. Use Pint as the reference for
0.2.0. Track the optional native unyt construction control with PyUnitWizard
#85 and update its targeted regression when a supported correction is received.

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

## Start here: local maintainer-pause checkpoint — 2026-11-15

**Work is paused until an explicit maintainer instruction. Do not interact with
origin/GitHub.** Read the [complete pause checkpoint](checkpoints/2026-11-15_github_suspension.md)
and [machine-readable ledger](checkpoints/2026-11-15_github_suspension.json) before
using older restart instructions. They preserve the unfinished footprint-to-Site
0.5 implementation, exact runtime/input/native identities, immutable evidence,
known failures, pending receiving and the ordered restart route. Cached
`origin/main` at `a17e6f3` is last-known state, not a fresh remote observation.

The local source currently has 347 passing core cases under each unit policy
and 447 passing native applications with ordinary units. Final pm/fs application,
current SDK pair, cold reader and literal snippets remain pending. No own
scientific process/subagent remains active. Retain raw task custody at
`.molsyssuite/footprint-site-20261115/` (review 2026-11-22, no automatic deletion),
the borrowed Conda prefix, sibling changes and the human untracked migration
directory. No installation, native rebuild, tag, release or remote CI is part of
this closeout. The new checkpoint commit is local only; never infer a push.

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

Owner: [BindingMT #82](https://github.com/uibcdf/bindingmt/issues/82).
Checkpoint date: **2026-11-14**; original machine handoff: **2026-11-06**.
The destination is another **machine**, using the
same `uibcdf/bindingmt` repository, issue history and scientific producers.
The original migration preserves repository/issue/scientific identities; the
separate source milestone is recorded below.

Read [development/onboarding](DEVELOPMENT.md) for setup and code navigation.
[PRE_STABILIZATION_PLAN.md](PRE_STABILIZATION_PLAN.md) owns the full product
requirements; this file explains how to resume without recovering chat history.

### Resume here: declared sphere/box native placement — 2026-11-15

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

### Earlier checkpoint: public TopoMT saved-reader readiness — 2026-11-15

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

### Earlier checkpoint: MolSysMT selection resource errors received — 2026-11-14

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

### Earlier checkpoint: native C2 application and final-payload checks — 2026-11-14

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

### Earlier checkpoint: native selection snapshot — 2026-11-14

[The implemented C1 selection profile](binding_site_selection.md) supplies
`BindingSite.from_selection` on the original resident MolSys with caller source
descriptor. It delegates inventory/one-structure atom/group queries to MolSysMT,
stores fixed experimental Site 0.4 and composes existing region projection.
Typed historical reading preserves captured query/context without molecular
queries; later projection does not reevaluate the predicate or infer binding.
Captured source counts and state must agree. Old records/fixtures/producers,
existing native file, source tag 0.1.0 and environment are unchanged.

846 complete selected cases pass per normal/pm-fs policy, plus actual saved
Site/region fresh-process Pint/unyt replay. MolSysMT #756 owns the confirmed
resource-error reclassification inside expression selection; end-to-end original
identity remains unqualified. Next receive that correction when available and
admit public C2 placement/assurance. Richer addressed/ensemble, T/H/P/shared/
consumer/full-suite/installed/public/platform/final-pair gates stay separate.

All cells remain serial CPU0/nice10/one worker with monitored 13 GiB reserve and
512 MiB owned-group threshold. No new resource interruption; old native498 and
evaluator holds remain unretried/unqualified. Initial setter/source-drift probe
failures stay recorded and are not folded into final counts. Retain exact
source/probe/XML/resource/saved-JSON/replay/workspace/committed-export/publication
receipts in `.molsyssuite/site-selection-111-20261114/`, owner #50, review
2026-11-21. Remove only retired owned exports. Direct `[skip ci]` push remains
authorized; no manual remote CI is dispatched and no remote pass is inferred.

### Earlier checkpoint: public native region projection — 2026-11-14

[The delivered C1 slice](binding_site_region.md) implements public
`BindingSite.resolve_region` on original native atom/group membership, optional
explicitly mapped target, group expansion policy and known selected state scope.
It preserves repetitions, omissions/generated identity and full original site.
`region_from_dict(..., experimental=True)` admits detached historical JSON with
no molecular queries; it does not reassess current source identity or binding.

765 complete selected tests pass per normal/pm-fs policy plus actual saved-result
fresh-process Pint/unyt replay. Runtime/provider/native/frozen-input bytes are
snapshotted before/after; existing 0.1.0 and scientific producers are unchanged.
The source closure remains the preceding #746 receiving, despite fetched remote
provider advances. All new cells terminate without a resource interruption under
CPU0/nice10/one worker and the monitored 13 GiB reserve/512 MiB group threshold.
Do not restart earlier native498 or evaluator holds. No new install/build occurs.

Next implement `from_selection` through the owner, distinguishing inventory from
spatial/state-dependent selection. Full C1, public C2/M2, T/H/P/shared/consumer,
full-suite/installed/public/platform/final-pair gates remain pending. #111 stays
active. Retain exact raw/source/XML/resource/replay and workspace/committed-export/
publication receipts under `.molsyssuite/site-region-111-20261114/`, owner #50,
review 2026-11-21; remove only owned retired exports. Direct `[skip ci]` push is
authorized, manual remote CI is not dispatched, and skipped CI is not a pass.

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

## Historical development checkpoint — 2026-11-08

Work is **active after the maintainer's resumption** of the complete objective.
Completion remains unproven. The installed binding checkpoint was published
as `daa6da9` before the pause, followed by native coverage receiving at `d71fd6b`.
Their source/evidence remains unchanged. The original
[interaction-view route](validation/pose_interaction_view.md) has passing source/
DOM qualification and [exact new-candidate receiving](validation/e4_pose_interaction_view_installed_2026-11-07.md)
normal/pm-fs, including the existing native widget regression. Actual canvas,
public delivery and the complete objective remain unproven.
The current editable route additionally passes the full original eight-cell
selection, as the new checkpoint below records; old installed bytes retain
their original scope.
Keep `devguide/` updated with every increment.
Read this checkpoint, the current operational roadmap and owning report before
resuming; earlier dated "next" statements below retain their historical scope.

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

Retain `.molsyssuite/ci-alignment-20261109` and
`.molsyssuite/record-wheel-inputs-20261109` under #100/#101/#47/#30/#50,
review 2026-11-14. The wheel file is 157,431 B, SHA-256
`0ed16b5a607a684be611b964b1996f56cc3273f7fcf012e6f86403551f3e91dd`;
producer 9a40e385d951b0521f6509de6b127083b78be61c remains fixed. Keep original
and changed qualification-input manifests/bytes, the actual private receiver,
all earlier failures, shared support/tool identities and the single actual wheel.
New code/evidence publication does not relabel it. All owned cells are terminal
without resource interruption, CPU0/nice10/one worker with 13 GiB available reserve,
1GiB group RSS/2GiB address space/45 CPU/60 wall bounds. Preserve human migration,
shared/sibling environments, old artifacts and the held native-build interruption.
Final local/fresh actual committed-source checks precede `[skip ci]` publication.

### Current declaration and file-I/O source checkpoint — 2026-11-09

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

Private task `.molsyssuite/plan-push-20261109`, owners #97/#98/#99/#47/#50,
review 2026-11-14, retains all baseline/initial/final code, test attempts, registry
JSON and independent readers. Both final profiles terminate without interruption,
CPU0/nice10/one worker and monitored13GiB reserve/1GiB RSS/2GiB address space/
45CPU/60wall bounds. Preserve original migration, shared/sibling environments,
old wheels/evidence, test-only verified prefixes and interrupted native build.
The held build is not restarted. Final resource/documentation checks and fresh
actual committed-source receiving precede direct `[skip ci]` publication.

### Current E3 receiving and provider handoff — 2026-11-09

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

Resume from the archived #79 contract and two new receiving prescriptions above.
Task `.molsyssuite/e3-h5msm06-20261109` retains initial/final reference selections,
corrected observer and independent readers. `.molsyssuite/e3-pose-study-20261109`
retains original fixed inputs, all failures, both complete selections and final
reader. Owners #79/#50, review 2026-11-14. Both tasks use CPU0/nice10/one worker,
13GiB monitored reserve/1GiB group RSS/2GiB address space/45 CPU/60 wall bounds.
All final cells terminate without interruption. Preserve human migration,
shared environment, old wheels/readers/producers and historical interruptions.
Final relevant local and fresh committed-source checks accompany publication;
remote CI remains unexecuted, not passed.

### Current private wheel and 67-path receiving — 2026-11-09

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

Original filename `bindingmt-0.0.0+342.g841a34d-py3-none-any.whl`, 157,177 bytes,
SHA-256 `a50b21c25e0e254af321836f404f54553611e9d299ee3fdcfe2abe539889ac11`.
Producer `841a34dd30e848adfb72087a27864253cbe2602d` remains the code/test source;
this later qualification changes only docs/evidence. Actual MolSysMT `fab8cbccf`,
Viewer `1187fc18` and native `5715bda2` are unchanged, with stale distribution
labels attributed separately. Full normal/pm-fs cells take 24.956/24.261 seconds,
below 230 MB sampled group RSS, CPU 0/nice 10/one worker and monitored 13 GiB reserve.
All owned groups terminate without interruption; no hypothetical speed claim.

Primary manifest `b8d5196095020e89144e8fdc1074a8a0a5c03719044445ad33311bb09c83fea6`;
reader `cfd7acfd7052a49e935e24bdcc9ced0136b4d86360989c9962986e62711f31c2`.
Retain `.molsyssuite/record-wheel-20261109` under #47/#30/#50, review 2026-11-14,
including the real original wheel, private receiver/harness, exact tool support
and all receipts. Preserve older wheels/receivers, all historical failures,
migration directory, shared environment and interrupted native build. Resume
remaining public/full scientific/platform/canvas work through its own original
criteria; #256's wait and #558's maps/history requirement remain. No automatic
CI, provider poll/build or held native-construction restart follows.

### Offline audit resource propagation #95 — 2026-11-09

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

Execution base `7271667b35f8d95a5c5097a8ee604a45376b97e7` plus frozen
six-line correction/new guard. Final cells take 13.501/13.602 s, below 140 MB
sampled RSS, with CPU 0/nice 10/one worker and monitored 13 GiB reserve. All
owned groups terminate without interruption. Final local and fresh-source
resource/publication checks retain missing hosted/installed evidence separately.

Primary manifest `fca556fe4ef4ecc777f7f74c3ad3683d740db1a1b9a80a96db418b5f0d304982`;
reader `e75d9bad49db15a4e2f93f31553cdeafd98bf24cbb9f741d63e79b6443c8ce76`.
Retain `.molsyssuite/audit-memory-20261109` under #95/#19/#28/#50, review
2026-11-14. Keep all failures, authenticated private test support, original
wheels/receivers, migration directory and interrupted native build unchanged.
Continue independent accepted work while respecting #256/#558, original
reference/preparation, browser/comm/canvas and public artifact/platform gates.

### Public exceptions and source-linked API #94 — 2026-11-09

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

Execution base `457eb090f0e36b6d2b34e1b7d90cbab4d43a4c00` plus frozen
additive namespace/root/test/descriptor changes. Existing catalog classes and
implementation paths stay exact; no exception framework or provider behavior
changes. The public guide maps source declarations, with 42 checked local links;
its examples read synthetic records unchanged and construct one-CPU parameters.
Final test cells take 4.092/4.706 s, below 200 MB sampled RSS, with CPU 0/nice 10/
one worker and monitored 13 GiB reserve. All groups terminate without interruption.

Primary manifest `b644b5719a4954cf942d0acd19bdd064554e58d2eb2da5a353ed76714994fdec`;
reader `cf5b0481b748a4790df109d20583a044b4873d311145ec655ccd862e0a7e8497`.
Retain private `.molsyssuite/public-api-map-20261108` under #94/#28/#19/#50,
review 2026-11-14. Preserve all failed attempts, published private test support,
previous wheel/receiver, migration directory and interrupted native-build records.
The original H5MSM/reference, generation-map/history, live canvas and public
artifact/platform requirements retain their existing owners. Resume accepted
independent work; no provider polling/build or automatic remote CI follows.

### Private installed record API and complete payload #93 — 2026-11-08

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

Original private wheel `0.0.0+339.g6310a97`, producer
`6310a97b7a900f31d37f84a476bc355a899282de`, SHA-256
`13169bd91cc90a16bd3b8f60329856ee2cb1921a0dd69ebb598230f543e6fa92`.
This checkpoint changes only its qualification descriptor (65→66 required paths)
and documentation. It does not rebuild or relabel original bytes. All runtime/
tests/support and actual MolSysMT `fab8cbccf`, Viewer `1187fc18`, native `5715bda2`
source identities remain; stale version labels retain their separate attribution.
The shared runner retires all 30 helpers/564 files in both profiles; no production
namespace remains in the exported test harness and all loaded runtime imports
belong to the real receiving venv. Both profiles have one unchanged real-native
test explicitly outside the offline scope, zero errors/failures/skips otherwise.

Primary manifest SHA-256:
`5400909a2cc3d47b19dcd9d0e33c6128651dcfdd75e074f131697af08779409d`.
Reader companion:
`7be71a6034471f59de23d6a7b74edc813292c1c2e67d66208d282ed4c7351172`.
Final cells take 52.982/46.420 s, sampled group peaks below 229 MB RSS, CPU 0/nice 10/
one worker and monitored 13GiB reserve, no resource interruption/live descendants.
Retain `.molsyssuite/record-wheel-20261108` under #47/#30/#93/#50, review 2026-11-14.
Preserve its private original wheel/receiver/harness/tools, initial failures,
migration, shared environment and historical interrupted native build. Resume the
remaining public/full scientific/platform/canvas plan only through their own
criteria; respect the #256 wait and #558 map/history requirement. No build restart,
provider poll/pull, scientific repeat or automatic CI follows this checkpoint.

### Public input resource failures #92 — 2026-11-08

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

Execution base `b195cf3ba27032ead16dd52086ea7e3631e18890`; source delta is
fourteen lines in molecular/box/argument/score admission, with no schema/default/
scientific changes. All initial failures remain: three corrected public-property
fixture mistakes, 34 resource defects and four missing-unyt cases. The full
old-runtime baseline and final profiles use identical final tests/tool bytes.
No parameter is skipped or deselected. Receptor 1.2.2 and unyt 3.2.0/SymPy 1.14.0/
mpmath 1.3.0 are authenticated private test support, separate from shared runtime.

Primary manifest SHA-256:
`f706008a18f436c45a94a4e90b70bed309ef97826f872f175beb659cb5e22410`.
Reader companion:
`ce7005b7c9992bfc9df2e9580cfb8e24ca68d9b39949a87d679e862f9eb8aac6`.
Final cells take 7.061/16.871 s with sampled group peaks below 193 MB RSS; all
owned groups terminate without resource interruption, CPU 0/nice 10/one worker,
monitored 13 GiB reserve. Retain private `.molsyssuite/problem-memory-20261108`
under #92/#19/#50, review 2026-11-14. Preserve its published wheels/prefix and
original records, migration directory, shared environment and historical build
interruption. No dependency/helper/data pin, molecular operation or remote CI.
Resume the remaining accepted plan while the original provider/visual/public gates
remain. Do not repeat completed molecular selections or restart held construction.

### Result restoration allocation profile #28 — 2026-11-08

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

Execution base `cadb16b146555faae0e0c87e1221e787797f2306` plus frozen reader
changes and nine new controls. Source/helper/data/pin ownership is unchanged;
only `DockingResult.from_dict` changes executable AST. Final reader restricts
optimization to ordinary acyclic JSON trees with known root fields; rich/custom/
aliased payloads retain the original whole-record route. Preserve the initial
570-case outcomes and the rejected candidate's one-failure/eight-pass control.

Primary manifest SHA-256:
`50ce2d23523be94cc758a44b7e43171dbcbb84173b5087e49d5675e5993c8df3`.
Reader companion:
`611b5e54dc1873cc512520965a2e1014ae7020bdeda6f890bac55304e51ac61d`.
Final source tests take 10.545/10.846 s, sampled peak RSS below 188 MB, serial
CPU 0/nice 10/one worker with monitored 13 GiB reserve; every group terminates
without interruption. Retain `.molsyssuite/result-restore-20261108` under #28/#50,
review 2026-11-14. Do not alter the migration directory, shared environment,
594 helper/data declarations or historical failed build. No remote CI,
provider pull/build, scientific replay or substitute #256 gate is authorized
by these performance observations. Resume from #28's explicit next-workload
criterion or other independent accepted work while respecting the provider wait.

### Offline pose identity/rank admission #91 — 2026-11-08

[The source correction](archive/audit_pose_identity_admission.md) uses existing
pose argument rules for current declarations and ranking observations before
comparison. Invalid ranks/IDs receive bounded field diagnostics; valid typed
declarations flow once into relational checks. Unknown values, NumPy integral
ranks, original order/ties/multiplicity, valid reports and resource-error identity
remain. No string-content rule, inferred identity or public schema is added.

Execution base `d3fc5dc2db8c858a5ad8df38980c0a338184784e` plus frozen changes.
The corrected red population remains FAIL: 70 failures/33 passes. Final normal
then pm/fs selections pass 562 cases each, no failures/errors/skips, one native
execution case explicitly deselected. All 103 new controls and original affected
model/record/audit/ranking guards remain; independent source/AST receiving proves
no assertion is removed. Initial red and pre-refinement PASS remain separate.

The 160-member primary manifest is SHA-256
`6a268c8f910abd829d36a7c828d01b7bdf32af2b088cd8e5b803247e9ceca3f7`.
Independent published Receptor/JUnit record receiving passes without replay.
Final cells take 11.152/10.741 s, each sampled peak 186,978,304 RSS bytes; every
owned group is terminal without interruption, CPU 0/nice 10/one worker, monitored
13 GiB reserve and unchanged limits. Retain the private identity-admission task
under #50/review 2026-11-14; preserve the migration, shared environment and old
build interruptions. No helper/data/pin change, molecular work or remote CI.

The maintainer reaffirms waiting for #256. Its last owner source `5ae3e476`
authorizes pre-1.0 persistence work and targets a qualified H5MSM 1.0 alongside
MolSysMT 1.0; P1–P6 remain pending in that snapshot. The separately qualified
trusted Python checkpoint does not satisfy E3's original H5MSM selection. No
provider polling/pull/build or alternate transport is introduced here. #558
maps/history, full scientific, actual canvas and public/installed/hosted gates
remain independently required.

### Offline coordinate audit admission #90 — 2026-11-08

[The source correction](archive/audit_coordinate_record_admission.md) shares
existing pose-record scalar/xyz shape validation between the reader and both
auditors. Boolean/complex coordinates no longer become silently numerical;
canonical zero-row `[]` with length units is valid. Missing evidence remains
incomplete and invalid units/shapes inconsistent. Reader schema priority,
resource-error identity, valid report digests and historical inputs remain.

Execution base `a6e636902af26fc624eb5ff60c782a75a95732b7` plus exact frozen changes.
The corrected original guard has 13 failures/28 passes. Final affected source
selection passes 409 cases normal then pm/fs, no failures/errors/skips, one
explicitly deselected native execution test. Its fixture import moves inside
that native test; independent AST comparison proves every test/assertion stays.
All 41 new guard cases, complete existing audits/records/serialization/snapshot
and scoring-reference guards pass with identical final runtime/test bytes.

The 148-member primary manifest is SHA-256
`fc210deb387b6323a3953b64c074b8a530e410fae71a8741021e9dfb5cfeddff`;
the nine-member reader companion is
`05ec7bfe41306b694df7d0ccae8a6363830a48b4bc1a538df8d808b96c85fd17`.
Initial probe setup, initial red fixture mistake, corrected red and first green
collection failure remain separate failures. Final supported Receptor/JUnit
reading passes without tests/molecular replay. The published 15-file Receptor
1.2.2 tool prefix is authenticated separately from the unchanged shared runtime.
Final cells take 7.263/10.860 s, peak 136,462,336/136,716,288 RSS bytes, CPU 0/
nice 10/one worker, monitored 13 GiB reserve; all owned groups terminate without
resource interruption. Retain the private audit-length-admission task under
#50/review 2026-11-14; preserve the untracked migration and old build holds.

#90 resolves the source defect only. MolSysMT #558 is still open and supplies
no received generation-map/history route; it still precedes panel preparation.
The maintainer reports #256 is being worked on, so wait for its supported
handoff without polling/building or replacing E3's lossless-reference gate.
Scientific/canvas/installed/public/platform and exact-head hosted acceptance
remain unproven; no search, detector, native build/install or remote CI occurs.

### Complete current editable E4 Python receiving — 2026-11-08

[Complete registration/outcomes/audit](validation/e4_view_editable_2026-11-08.md)
receives the original retained, five-record reordered, empty/unevaluated and
native two-frame widget cases under normal then pm/fs. All eight cells pass on
execution base `204f5f6c342368e1e2530bd663594b62018cb599`, clean editable
MolSysMT `fab8cbccf570a60205a3863aad19dd4b7cfb8d3a`, MolSysViewer
`1187fc187247aa2d20d01791856a541d50562bcb` and unchanged native SHA `5715bda2`.
No new detector/search, build/install, provider pull or shared-environment edit.
Actual runtime origins, full Python inventories and build labels are separate:
BindingMT's imported local stamp `0.0.0+297.g3b1853a` and distribution metadata
`0.0.0+295.g2fda623` do not identify mutable source `204f5f6c`.

Every original molecular/action assertion and native test stays byte-identical.
Real Python views/widgets, complete original result/typed/native witnesses,
pose/frame navigation, queries/export, four refusals, foreign ownership,
replacement invalidation and cleanup pass. Each native pytest cell collects/
passes exactly one unchanged regression; the separate published 15-file Pytest
Receptor 1.2.2 tool prefix remains authenticated. Original molecular producer
`5952053`, all scores/state/source identities and four unevaluated poses remain.

The 351-member primary archive is SHA-256
`87bf805d6dd1ba2f6ed9075043c1e09f655d1d7d10be9e10e8b0a594905e57ca`;
the 17-member reader companion is
`3436ee960ffcc0fe6665c8ad52503b1306272b2aa5f0d105f4178cd91096e58e`.
Two zero-operation setup failures and a first lazy-native reader assumption
failure stay failed. The final standard-library reader verifies the same
records in 13.908 s / 719,196,160 RSS bytes without scientific imports/replay.
All owned groups terminate, CPU 0/nice 10/one worker, with monitored 13 GiB
available reserve, 1 GiB group RSS and no resource interruption. Maximum measured
cell RSS is 720,089,088 bytes; no limit or assertion is raised to obtain a pass.
Retain all three private receiving tasks and reader/admin records under #50,
review 2026-11-14; preserve the untouched untracked migration and shared cohort.

The original five-criterion audit keeps #80/#60 partial: one-carrier Python
receiving is complete, actual browser/comm/canvas remains under the maintainer's
#52/#60 hold. The maintainer reports MolSysMT #256 is being worked on; wait for
its supported handoff, preserving E3's lossless reference and full workflow.
Do not poll, build, substitute a transport or repeat completed detectors/searches.
Independent accepted work can continue. Scientific panel, installed/public/
platform and #28 exact-head hosted evidence remain unreceived; no manual CI.

### Complete original E3 geometry receiving — 2026-11-08

[The new complete receiving](validation/e3_geometry_fix_receiving_2026-11-08.md)
passes normal and pm/fs on consumer execution base `d594fb66`, clean editable
MolSysMT `fab8cbccf570a60205a3863aad19dd4b7cfb8d3a` after six more commits.
#659 fix `68350e0b` avoids the cutoff-only output-policy round trip; no tolerance
or other cutoff consumer is changed. #657's bootstrap prefers the owning build
stamp: observed `0.23.0+687.g2325038e8` labels that build, not the current mutable
source. Exact source/loaded origins and inventories remain separate. Rust tree
`fb25b2ea` / native SHA-256 `5715bda2` are unchanged; no build/reinstall needed.

The original scientific worker SHA-256 remains
`65627af215163a9c012da536f4450df2892f04db2816d8c8fea6791fc2c49c5c`.
Both whole profiles pass 18 pairwise/23 cluster/four correspondence/one conversion/
append calls, all 22 typed refusals and final live source/caller/configuration/
custody assertions. All original fixtures, exact cutoff, scopes, tolerances and
adverse controls stay intact. The earlier failed campaign and diagnosis are not
rerun or relabeled; the new terminal PASS receives this profile only.

The 176-member primary/nine-member reader evidence authenticates 76 physical
fields through PyUnitWizard and refuses four bad receiver handshakes. Reading
imports no molecular provider and recomputes no geometry/clustering. Both cells
finish in 15.975/16.087 s, peak sampled group RSS 213,626,880/213,434,368 bytes,
minimum available RAM 59,765,501,952/60,219,920,384 bytes. CPU 0/nice 10/worker 1,
monitored 13 GiB reserve, all owned groups terminal without resource interruption.
Retain `.molsyssuite/e3-geometry-fix-receiving-20261108` under #50/review 2026-11-14.

#659's client hold is cleared for this original analytic/adverse profile. #79
stays blocked on #256's original reference persistence and retains saved-pose/
state/common-frame/full comparison/clustering criteria. #88 remains partial.
The new #256 owner inspection verifies no complete supported transport yet;
native restoration is a candidate for assessment, not a portable/H5MSM claim.
Keep the original gate, domains and failed records intact. Independent E4/panel
work may continue within its holds. Full E3/Core/Extended/science, actual canvas,
installed/public/minor/platform and exact-head hosted evidence remain unproven.
No runtime/helper/pin edit, search/detector, browser/kernel or remote CI occurs.

### Partial-carrier interaction admission #89 — 2026-11-08

[The source correction](archive/interaction_binding_partial_carrier_diagnostic.md)
checks absent successful atom/frame-count and coordinate returns before scalar
or unit extraction. Both public binding routes now raise BMT-E002 naming
`molecular_system` with an actionable reason. Real provider failures propagate;
no geometry, map, frame or analysis is inferred or repaired.

The original six source cases fail (four TypeError, two low-level form errors).
The final complete binding/view selection passes 78 cases per normal and pm/fs
policy, zero failures/errors/skips/deselections, retaining all existing valid/
negative/provider-error/coverage/detachment behavior. The preformat normal PASS
and two initial quality-scope/format observations remain separate. Final code
formatting changes no test AST/assertion. The untracked migration payload stays
untouched and is explicitly excluded from Ruff; repository checks pass.

The 60-member primary/nine-member reader archives authenticate original/final
source, raw logs, complete Receptor streams/native JUnit, registrations and
resource outcomes. The independent reader uses supported `read_artifact`; no
tests or molecules are replayed. Final cells take 3.374/3.474 s, peak sampled
group RSS 154,394,624/154,587,136 bytes, CPU 0/nice 10/one worker and monitored
13 GiB reserve. All owned groups terminate without resource interruption.
Retain `.molsyssuite/interaction-carrier-admission-20261108` under #50/review
2026-11-14. Runtime change is limited to the binding admission checks; unchanged
30-helper/564-data declaration, no install/build/search/browser or remote CI.

#89 closes this local source defect. #80's real scientific/installed/canvas and
complete workflow criteria stay partial. Resume #659's provider correction with
unchanged whole E3 controls and separately retain #256/reference persistence;
independent #80/panel work may continue within its current holds. Full Core/
Extended/scientific/public/minor/platform acceptance remains unproven.

### E3 geometry tools delivered; independent cutoff defect — 2026-11-08

Read [the complete geometry receiving record](validation/e3_geometry_provider_receiving_2026-11-08.md).
#604 is source-resolved at `b649d105`; clean editable MolSysMT is fast-forwarded
16 commits to `8af8628e61ac28b519827802c39cf2e3eaa48b7e`. Rust tree
`fb25b2ea` and native SHA-256 `5715bda2` are unchanged, so no rebuild/reinstall
is needed. Consumer execution base is `3c5145c`. Observed provider version remains
`0.23.0+687.g2325038e8`: #657 owns that metadata limitation; actual source,
Python inventories/imports and native origins are independently retained.

The whole analytic/adverse normal selection passes: 18 pairwise, 23 clustering,
four map, one conversion/append calls, 22 typed refusals and final live source/
caller/configuration/custody assertions. The identical pm/fs selection fails
after nine pairwise/two clustering calls: both linkage rules return three
singletons at the exact inclusive 1 nm chain cutoff. Final pm/fs checks and
remaining adverse controls are unreached. A separately registered 12-call
unit-path diagnosis corroborates the asymmetric cutoff standardization path:
1 nm becomes `0.9999999999999999 nm` through pm, while the nm-input matrix
retains 1.0. MolSysMT #659 owns the defect; do not add a fuzzy cutoff or relax
the original assertions. The terminal whole campaign remains FAIL.

The 136-member primary/nine-member reader archives authenticate all attempts,
original producers and source context. The independent reader receives 84
physical fields using PyUnitWizard, rejects two wrong receiver handshakes and
imports no MolSysMT/RDKit. The normal/pm-fs/diagnostic cells finish in
16.502/24.687/3.785 s; maximum sampled group RSS 228,356,096 bytes, minimum
available RAM 59,124,211,712 bytes. CPU 0/nice 10/one native worker, monitored
13 GiB reserve and all owned groups terminal without resource interruption.
Retain `.molsyssuite/e3-geometry-receiving-20261108` under #50/review 2026-11-14.

Next receive #659's provider correction with a fresh complete normal/pm-fs
selection, preserving the original failed campaign. #256 separately holds the
original reference's lossless mechanics storage; no analytic fixture replaces
that reference or admits the saved-pose/common receptor frame/full E3. #558,
independent science, actual canvas and installed/public/minor/platform scope
remain. Earlier complete workflow/115-provider/383-consumer receipts retain
their `2325038e8` source scope, not a full qualification of this newer Python
cohort. No runtime/helper/pin edit, native search, browser/kernel or CI dispatch.

### E3 H-policy and current-source control; storage hold — 2026-11-08

The [latest registered E3 receiving](validation/e3_source_control_receiving_2026-11-08.md)
uses consumer `dfff57a`, editable MolSysMT `2325038e8` and native SHA-256
`5715bda2`. The first normal selection passes both public H-policy operations
and two strict full39 maps, then fails its historical full-PDBQT checksum gate.
#88 prospectively replaces that invalid cross-producer replay criterion with an
independent unnormalized source preparation using the same current producer and
policy. Treatment/control bytes match exactly; the old authenticated artifact
remains different. Original saved engine inputs, poses and producers are intact.

The new normal selection also passes two strict prepared25 maps, R at atom 7,
H/heavy-coordinate and rigid/H-inventory controls. It then fails the third native
write because H5MSM 0.5 explicitly rejects nonempty mechanics. Both native reads,
final live nonmutation/support/caller checks and final custody are unreached;
pm/fs is unattempted. Both campaigns remain whole FAIL. One initial no-site
controller setup failure is retained with zero scientific calls; the unchanged
controller/worker require site-enabled editable discovery.

Two scientific cells finish in 16.992/27.747 s, peak sampled group RSS
215,064,576/223,641,600 bytes, under CPU 0/nice 10/worker 1, monitored 13 GiB
available reserve, 1 GiB group RSS, 2 GiB address space and 45 CPU/60 wall seconds.
No resource interruption or live owned group remains. The 156-member primary
and nine-member independent-reader archives preserve exact failures/producers;
the reader verifies records without molecular replay or invented final checks.
Retain `.molsyssuite/e3-reference-editable-20261108` and
`.molsyssuite/e3-source-control-20261108` under #50/review 2026-11-14.

Next ask MolSysMT #256 for an existing public lossless persistence composition,
or retain its documented post-1.0 mechanics-storage hold. Do not remove mechanics,
use private legacy codecs or reconstruct from diagnostic JSON. Register a fresh
whole normal/pm-fs selection only after the supported route is established.
#88 stays partial; #79 also retains #604, common-frame and complete E3 gates.
The earlier #645 artifact-first wait is historical: ordinary development uses
the refreshed editable cohort. No runtime/helper/pin change, build/install,
RMSD/clustering/search, canvas or remote CI occurs in this increment.

### Complete original panel-reference receiving — 2026-11-08

[#33/#49's original references](validation/panel_references_editable_2026-11-08.md)
now pass all four complete cells: six protein chains and the explicit ligand
reference, each under normal and pm/fs/coulomb. Consumer `c238513`, MolSysMT
`2325038e8`, rebuilt native SHA-256 `5715bda2`; actual sources/custody and original
assertion blocks are retained. All native/history/storage comparisons, typed
refusals and final observed source/caller checks pass. The 239-member primary
and nine-member independent-reader archives preserve exact evidence and limits;
the reader runs no molecular replay and does not manufacture missing protein-
source after-snapshots. Earlier failed runs/private artifacts stay unchanged.

All four cells finish in 6.8–21.2 s, maximum sampled group RSS 339,681,280 bytes,
CPU 0/nice 10/worker 1, monitored 13 GiB reserve, all owned groups terminal
without resource interruption. Preserve
`.molsyssuite/panel-references-editable-20261108` under #50/review 2026-11-14.

The #644/#646 reference holds are cleared for this editable profile. #33/#49
stay partial: these are coordinate-free references, not prepared receptors or
new independent docking cases. Next receive #79's original experimental
reference through MolSysMT #645's explicit policy tool. Fresh #558/#604 remain
open; source application/maps/history, environment/occupant decisions, original
independent panel, actual canvas and installed/public/minor/platform delivery
retain their separate scope. No build/install, runtime/helper/data/pin change,
new search or remote CI occurs.

### Complete editable interaction-catalog receiving — 2026-11-08

[#80's registered original carrier selection](validation/e4_evidence_catalog_editable_2026-11-08.md)
now passes completely under normal and pm/fs on consumer `542c5c5`, MolSysMT
`2325038e8` and rebuilt native SHA-256 `5715bda2`. The old failing carrier and
fresh invalidation/binding/full H5MSM roundtrip retain the complete original
catalog, native state, five result records and source nonmutation. There are
zero new detectors/searches/Views; four other original poses remain unevaluated.
The first obsolete `View` constructor guard fails before every molecular call;
normal-02 changes only that setup guard to the actual public `MolSysView` and
preserves the original assertion block. The failed attempt remains failed.

Both complete cells finish in approximately 24.2 s, peak sampled group RSS
580,562,944 bytes, all owned groups terminal without resource interruption under
CPU 0/nice 10/worker 1 and a monitored 13 GiB available reserve. The 86-member
primary and eight-member independent-reader archives retain exact inputs,
producers, outcomes and custody; the reader replays no molecular work.
Retain `.molsyssuite/e4-evidence-editable-20261108` under #50/review 2026-11-14.

The #642 consumer persistence hold is cleared for this editable one-carrier
profile. Keep #80 partial for remaining workflow/canvas criteria, and retain old
private installed artifact failures unchanged. Next receive the original
reference selections under #33/#49 and #79 using the refreshed development
composition. #604 clustering, #558 reconstruction evidence, independent panel,
actual canvas and full installed/public/minor/platform gates remain separate.
No build/install, runtime/helper/data/pin change or CI dispatch occurs here.

### Maintainer-directed editable provider refresh — 2026-11-08

**Reinstallation received:** after the maintainer's editable reinstall, actual
imports select the refreshed provider and new native SHA-256 `5715bda2` (full
identity in the [receiving record](validation/provider_fix_artifact_admission_2026-11-08.md#rebuilt-editable-provider-receiving--2026-11-08)).
`pip check` passes; 115 focused provider guards and 383 BindingMT source cases
pass without failures/errors/skips. These cover the four corrections and changed
native wrapping/unwrap paths; provider controls include nondefault unit policies.
The 383 consumer cases run once in this increment. Peak sampled group RSS is
225,312,768 bytes, all groups terminal, no resource interruption. The earlier
native mismatch below is now historical. Next register the original complete
client selections against this exact editable composition; no package wait or
automatic repetition of the old interrupted construction is needed. Full
scientific/installed/public/canvas acceptance remains unproven.

Initial pull observation, preserved separately from the subsequent reinstall:

The maintainer confirmed that routine work uses the participating development
checkouts. Waiting for a published or owner-built package is not a prerequisite
for this route. `git pull --ff-only origin main` updated clean `../molsysmt`
from `9e1f1b1ad8bf09446374ab6f04ca7208e2717936` to
`2325038e8c68157f5c730693ffbb8535f0b45540` (174 commits); it is clean and aligned
with the fetched upstream. Python 3.14.10 metadata confirms the existing editable
installation, and module resolution points to that checkout. No reinstall or
scientific execution was performed by this refresh.

The existing `_rust.abi3.so` retains SHA-256
`2a79b9a83b0fe0b00a54c9b80f04bf6c9ace2b3473c53269edbfe29904f8930b`.
The source Rust tree changed from `32cfb07b9c26ae9ad3ed379c1b76fab85669cf67`
to `fb25b2eac60b6e706c712e788119b3dad94329fe` (`mic.rs` and `pbc.rs`).
Pulling Python source does not rebuild this extension or establish its
compatibility with changed native calls. Next inspect those calls and determine
the required local development rebuild before affected runtime controls; use
the shared-resource limits and reassess the earlier #642 construction hold.
Do not automatically repeat that interrupted build or wait for Conda publication.

[The provider review correction](validation/provider_fix_artifact_admission_2026-11-08.md#maintainer-directed-editable-development-route--2026-11-08)
supersedes older artifact-first resumption instructions for routine development.
Original failed runs, private candidates and public-delivery requirements retain
their exact identities and outcomes. #604 clustering and #558 reconstruction
evidence remain separate provider needs. The migration directory is untouched;
no remote CI is dispatched.

### Result pose collection admission checkpoint — 2026-11-08

[#87's archived record](archive/result_pose_collection_admission.md) owns the
saved-result/live-axis correction and exact source evidence. Malformed saved
pose fields cannot become empty results; unordered live sets reject before
iteration. Invalid members name their position and nested schema admission
retains before-copy priority. Valid/legacy records, actual empty lists/tuples,
ordered live generators, pose order/multiplicity, detachment and resource-error
identity remain. No source/semantic sorting or deduplication is introduced.

Forty-seven new cases expose 31 failures/16 passes on the original reader.
Complete final source gates pass 383 cases per normal/pm-fs policy, no errors/
skips. The six watched molecular entry points and optional engine imports remain
uncalled. Seventy-five primary and seventeen independent-reader/publication
members retain diagnosis/red/green, registry attempts, raw JUnit, policies and
source/resource identities. Final selection 4.923 s, sampled group RSS
103,493,632 bytes, minimum available 56,338,014,208 bytes; CPU 0/nice 10/worker 1,
monitored 13 GiB reserve, all owned groups terminal without interruption.
Keep `.molsyssuite/result-collection-admission-20261108` under #50/review 2026-11-14.

The sandbox registry read failed DNS; a separate bounded network-authorized
read succeeds and independently verifies the same 107 advertised identities.
No new public file or compatible binary is received; this does not prove absence
of private artifacts or qualify package payloads. Next receive the whole
compatible provider artifact for original #33/#49/#79/#80 selections or advance
#19's remaining independent review. Preserve #645 source compatibility, #604
clustering, #558 generation/history, held #642 build, canvas and complete Core/
Extended/scientific/public/minor/platform scope. No build/install or remote CI;
#28 exact-head hosted evidence stays missing. Helper/data/provider pins and
historical producers remain unchanged; no installed artifact is relabelled.

### Pose coordinate record admission checkpoint — 2026-11-08

[#86's archived record](archive/pose_coordinate_record_admission.md) owns the
pose reader correction and exact source evidence. The serializer's empty list
now restores its schema-defined zero-row xyz axis, including result/outcome
roundtrips; other invalid shapes/scalars still refuse. Complete field/unit
diagnostics preserve provider causes and resource failures. Valid/legacy data,
scores/IDs/metadata, array detachment and caller policy remain. No atom or
coordinate generation or zero-atom scientific/native admission occurs.

Forty-six new cases expose 21 failures/25 passes on the old reader. The complete
final source selection passes 302 cases per normal/pm-fs unit policy, no errors/
skips, including earlier coordinate/protocol/box/schema guards. The six watched
molecular entry points and optional engine imports are uncalled. Fifty-seven
primary and seventeen independent-reader/publication members preserve original
diagnosis/red/green, raw JUnit/policies and source/resource identities.

Final selection 4.520 s, sampled group RSS 102,461,440 bytes, minimum available
58,175,627,264 bytes; CPU 0/nice 10/worker 1, monitored 13 GiB reserve, all groups
terminal without resource interruption. Per-profile pytest caches are task-owned.
Keep `.molsyssuite/pose-record-admission-20261108` under #50/review 2026-11-14.

Next receive the compatible whole provider artifact for original #33/#49/#79/
#80 selections or continue #19's remaining independent review. Provider request,
#645 source compatibility, #604 clustering, #558 generation/history, held #642
construction, canvas and full Core/Extended/scientific/public/minor/platform
gates remain. No build/install or remote CI occurs; #28 hosted exact-head
evidence remains missing. Helper/data/provider pins and historical producers
are unchanged; no installed or public artifact is relabelled by this source fix.

### Saved box vector admission checkpoint — 2026-11-08

[#85's archived record](archive/box_record_coerces_invalid_vectors.md) owns the
BoxRegion reader correction and exact evidence. Stored center/length vectors
are admitted before coercion, with local field/unit diagnostics and preserved
resource failures. Valid/legacy records, detached arrays, units, caller policy
and derivation refusal remain. The 78 new cases expose 38 failures/40 passes
on the old reader; the complete final selection passes 234 cases per normal/
pm-fs policy, no errors/skips. Molecular/optional-engine entry points watched
by the harness are uncalled; live molecular-domain and installed/public/science
qualification remain separate.

Fifty-two primary and seventeen independent-reader/publication members retain
original diagnosis, red/green producers, raw JUnit/policies/resources and bounded
artifact metadata/source triage. Final selection 10.567 s, sampled group RSS
101,928,960 bytes, minimum available 54,070,542,336 bytes; CPU 0/nice 10/worker 1,
monitored 13 GiB reserve, all groups terminal, no resource interruption. Keep
`.molsyssuite/box-record-admission-20261108` under #50/review 2026-11-14.

The observed old Rust-wheel/public-ArgDigest build source contexts both have
Rust tree 32cfb07b, mismatching the required fb25b2ea target. Three observed
release headers have no assets; bounded run lists are not an exhaustive artifact
inventory. No candidate download, native restart or workflow dispatch follows.
Next receive the compatible whole provider artifact for original #33/#49/#79/
#80 selections or continue the independently owned #19 review. Keep #645's
source compatibility separate, #604/#558/canvas/build holds, #28's missing
hosted evidence and all full Core/Extended/scientific/public requirements.
Provider/helper/data pins and historical producers remain unchanged.

### Saved protocol energy admission checkpoint — 2026-11-08

[#84's archived record](archive/protocol_energy_record_coerces_invalid_values.md)
owns the `VinaProtocol.from_dict` correction and exact red/green evidence.
Invalid saved magnitude coercion and raw unit/container exceptions no longer
change or obscure the recorded protocol. Valid scalar/unit conversion, legacy
defaults, caller dictionaries and active unit policies remain; MemoryError
propagates intact. The original 33-case selection retains 18 failures/15 passes.
The complete final source selection passes 156 cases per normal/pm-fs policy,
with no errors/skips or molecular/optional-engine attempts. No new wheel or
installed/public/scientific qualification is claimed.

Sixty-seven primary and seventeen independent-reader/publication members retain
original diagnosis, all attempts, frozen runtime/test inputs and raw JUnit/policy/
resource evidence. Final selection 3.798 s, sampled group RSS 101,306,368 bytes,
minimum available 58,434,666,496 bytes; CPU 0/nice 10/worker 1, monitored 13 GiB
reserve, all groups terminal without resource interruption. Preserve
`.molsyssuite/protocol-record-energy-20261108` under #50/review 2026-11-14.

Next receive the whole compatible MolSysMT artifact for original #33/#49/#79/#80
workflows or advance the independently owned remainder of #19. The provider
request, #604 clustering, #558 generation/history, canvas scheduling and held
#642 construction remain; no automatic build/search/CI follows this source fix.
Helper/data and provider pins are unchanged. #28 exact-head hosted evidence is
missing; the full Core/Extended/scientific/public/stabilization objective stays
incomplete under #73. Runtime/test/evidence and actual committed-export checks
retain separate receipts; no old producer or failed population is relabelled.

### Routine dependency audit and E3 provider notice — 2026-11-08

[Accepted DepDigest routine receiving](validation/support_library_review_2026-11-04.md#accepted-depdigest-correction-in-the-routine-environment--2026-11-08)
uses clean/current provider `032d345becf8f8f574c24ede61ee62fcf0321de7`, version
`0.15.2+2.g032d345`, which contains owner-accepted #47/#48. Both selected remotes
are refreshed, preserving the original migration directory. The original seven
audit controls and all 36 unchanged support/bootstrap cases pass without skips.
Raw addon audit still reports the real widget-base import; only the existing
exact-file exception passes, and a new leak still fails. Fresh blocked-engine
processes restore saved results/outcomes. No source/runtime/test/pin or shared
installation changes; hard MolSysMT import is allowed, no molecular operations.

The first harness attempt fails before all controls because `-I -S` hides
installed distribution metadata. Its complete retry reads metadata through a
fresh routine `-I` child and passes in 8.012 s, sampled group RSS 158,871,552
bytes, minimum available 55,911,809,024 bytes. CPU 0/nice 10/worker 1, monitored
13 GiB reserve; all owned groups terminal, no resource interruption. Forty
primary and seventeen independent-reader/publication members retain both
attempts and exact identities/JUnit. Keep
`.molsyssuite/depdigest47-routine-20261108` under #50/review 2026-11-14.
#19 is still partial for wider adoption/central handoff and public-provider
closure; #28 exact-head hosted evidence remains missing, no manual CI.

Separately, [E3 #79](archive/qualify_pose_comparison_and_clustering.md)
records owner-resolved MolSysMT #645 at `4f7c7e4c278a9995909c2f4d9bec917d03729a63`:
an explicit experimental indexed-H policy with conservative admission and typed
history. Its pinned public rules are inspected, not executed here. Next obtain
a whole compatible artifact covering the required operation, refresh actual
routine composition and register the complete original reference receiving.
Do not infer ancestry/binary compatibility with ad67e0e, rewrite the old zero-map
FAIL, loosen matching, restart the held #642 build or repeat completed searches.
#604 remains open; canvas and full scientific/public/platform/minor gates retain
their owners. The full Core/Extended/stabilization objective stays incomplete.

### Shared provider correction artifact checkpoint — 2026-11-08

[The actual source/registry inspection](validation/provider_fix_artifact_admission_2026-11-08.md)
verifies that published #646 source ad67e0e contains #644 source 64f8c955 and
#642 source 4d8af6c. All three retain Rust tree fb25b2eac60b6e706c712e788119b3dad94329fe
and identical source-declared build-system/setuptools-rust/distutils sections.
Old native 9e/Python faab has a different complete Rust tree 32cfb07b; do not borrow
that binary for the full target. No compiler/binary/profile equivalence is inferred.

The fresh Conda metadata observation returns 107 files/183,573 bytes, with every
basename/version/SHA-256/size/upload-time tuple unchanged from the prior inventory.
Summary latest_version is stale; no newly advertised file or covering artifact
is received. No scientific import, native build, package install, module overlay,
source backport or remote CI occurs. Source fixes remain resolved; the separate
installed-client workflows remain unreceived, with all old failures preserved.

Next obtain an owner-built complete artifact for ad67e0e, or an explicitly
supported matching-native composition. A qualified #642-native artifact may be
considered only with exact identity/provenance because the source-declared
native inputs match. Refresh actual routine composition, admit the whole
candidate, then preregister the original complete #33/#49/#80 selections.
Do not restart held #642 compilation. #558/#645/#604, environment/canvas and
complete scientific/public/minor acceptance remain open independently.

Retain `.molsyssuite/provider-fix-artifacts-20261108` and its approximately 464 MiB
bare object store, which shares preserved provider objects, under #50/review
2026-11-14. One CPU 0/nice 10/worker 1, monitored 13 GiB reserve; 11.183 s/630,546,432
sampled group-RSS bytes, no interruption and terminal group. Actual memory is
larger than the initial 256 MiB estimate but below the 1 GiB cap. No package payload
or scientific dependency closure is received by metadata/source inspection.

The source/registry record is sealed as 19 members in the linked report,
manifest SHA-256 `e3df5faaff6336e5b43f756c70ac0b2f8cbb92b7fac49afcfa6e0b1613dadc16`.
Independent stdlib reading passes in 0.103 s; its 17-member publication companion
has manifest SHA-256
`9e08153e3f69a417ddbeed2bd12d54273ca8ff2feabff2d5f269a4a845561f02`.
Publication checks authenticate these records and final documentation; actual
committed-export checks cover resources/indexes/publication separately. Current
routine metadata is only observed, not globally frozen or scientifically received.
No runtime/helper/input change calls for a molecular rerun; exact-head hosted
evidence remains missing under #28 and the authorized `[skip ci]` route.

### Protein reference/comparison checkpoint — 2026-11-08

[The full record](validation/scientific_panel_receptor_models_2026-11-08.md)
declares states/termini for the two original panel cases, preserving all source
assemblies, water/other-occupant questions, original search/evaluation criteria
and full Core/Extended objective. Three complete reference selections remain
FAIL on the first chain; no remaining chain/full pm-fs profile is promoted or
attempted. First the task wrongly expects numeric zero for an absent structural
domain; next strict text-dtype identity conflicts with documented native storage;
then valid public component-type comparison is rejected during digestion.

Separate native reading under both policies preserves all molecular values,
null masks/history, topology and absent structural domain, with exactly two
documented text dtype changes. A separate final synthetic diagnostic reproduces
the invalid flag rejection under both policies: two one-atom objects, six
comparisons, passing atom-count controls and preserved caller policy. Its first
namespace-only failure remains separate with zero calls. MolSysMT #646 owns
the actual argument boundary; no ArgDigest defect or persistence data-loss bug
is inferred, and no local comparator/table rewrite/digestion bypass is added.

Next receive #646's exact correction/artifact and register a new complete
six-chain/two-policy reference selection. Keep original strict failed outcomes,
canonical storage contract, both negative-factory controls and remaining live
checks. #644 anionic reference, #558 generation maps/history and environment
choices still precede bound-source preparation. E3 #604/#645, held #642 native
construction and actual canvas, and scientific/public/minor gates remain separate.

All six molecular/diagnostic groups are terminal with no resource interruption:
scientific reference attempts14.951/15.697/16.587s, maximum sampled group RSS
214,679,552 bytes; completed persistence/minimal diagnostics15.260/5.009s.
CPU 0/nice 10/worker 1, monitored 13 GiB reserve; zero native search or admitted case.
Retain task `.molsyssuite/panel-receptor-models-20261108` under #50/review 2026-11-14.
After its final successful diagnostic, routine metadata gains giflib/openjdk/libxt
records; no old record changes/removals or private payload changes. The first
seal fails that historical metadata check. Preserve it and the additions; fresh
administrative validation records the current state without scientific receiving.
No molecular execution follows this update. No installer/global cleanup is run.
The [later observation](validation/data/panel_receptor_models_environment_2026-11-08.json)
also records swig/tomlkit additions, with old metadata unchanged at observation.
The first final-check attempt retains its failure against a stale global set.
Administrative checks observe this shared prefix separately from task-owned
source/artifact custody; they do not reserve it or receive a scientific closure.
Refresh actual composition before the next molecular selection.

Evidence/index/resource/publication checks cover the final files and a fresh
actual committed export; exact source/public qualification keeps its own scope.
Primary evidence has156 members/root8111abe7233e7b21920959c53a8e8407273cbd5f35a822c3875c7bb8faf0d847;
the companion has24/root5c21f393735948bc4934962a39225b24753a01a3b4cf6068a91fc9a6620c3b0f.
Independent stdlib reading verifies all original/decoded bytes and actual failed/
unattempted versus diagnostic outcomes, without molecular calls. The earlier
failed seal and concurrent metadata additions are preserved. Local gates cover
indexes, Ruff lint/format, shared resources/publication, declared dependency
routes, whitespace, exact records/custody and maintained links; the committed
export repeats resources/index/publication. No pytest or stochastic rerun is
needed for unchanged runtime/helper/scientific-input files. #33's published
receipt carries the actual source commit and executed export result.
Runtime/helpers and original scientific inputs remain unchanged. Hosted exact-
head evidence stays missing under #28/[skip ci]; no manual CI is dispatched.

### E3 reference and stored-H policy checkpoint — 2026-11-08

[The actual reference selection](validation/e3_experimental_reference_2026-11-08.md)
advances #79's experimental-reference prerequisite using the unchanged faab
private whole provider and consumer 2ef82d2. It does not implement or accept E3.
The original normal attempt stops in SDK binding because the task allowlist
expects system Git while Conda Git is selected; all molecular counters are zero.
A separately registered corrected whole selection reaches both native SDF
interpretations, one fixed-state operation appending fifteen H, and the first
full39 witness.
Two candidate matches produce zero retained maps. Public snapshots show the
same stored R at atom7 and matching heavy atom fields, but different
allows_implicit_hydrogens on all fifteen indexed H. No relaxed graph/map follows.

Both whole selections remain FAIL; both pm/fs profiles are unattempted. Charges,
types, preparations, rigid25, H5, numerical RMSD/clustering and final live checks
are unreached. Administrative file-custody checks separately preserve exact
provider/consumer/Viewer payloads, original inputs and routine metadata. Original
P59 poses/scores/producers and every original E3 control stay intact.

MolSysMT [#645](https://github.com/uibcdf/molsysmt/issues/645) owns a supported
explicit stored-H normalization/composition, including history, inventory and
state/coordinate guarantees. Next receive that contract and preregister a fresh
whole reference selection; #604 remains the separate pairwise/clustering hold.
No local H-policy normalizer, matcher, native build/search or remote CI is added.
The prospective plan remains complete Core/Extended, scientific/public delivery
and later stabilization; #73 is active and unproven.

Resource outcomes: first 2.453 s / 63,275,008 sampled group-RSS bytes; corrected
16.907 s / 214,106,112 bytes. Both CPU 0/nice 10/worker 1, monitored 13 GiB available
reserve, no resource interruption and terminal owned groups. The bounded Slurm
query times out without an allocation/job; this finite low-memory receiving uses
the direct conservative route. Preserved task `.molsyssuite/e3-reference-20261108`
is terminal for molecular work; do not continue/retry either frozen selection.
The primary [59-member evidence](validation/data/e3_experimental_reference_2026-11-08/manifest.json)
has root SHA-256 000117998b96f611fb001df6f7f01da5fb7643507fcb286fb6582e2d749cf3d2;
the [companion evidence](validation/data/e3_experimental_reference_reader_2026-11-08/manifest.json)
retains the independent stdlib reader and publication producers. Reader outcome
PASS means all original/decoded bytes and failed/unattempted classifications
verify, with zero molecular work; it does not accept the reference. Local gates
cover indexes, Ruff lint/format, shared resources/publication, dependency routes,
whitespace, exact evidence/custody and maintained relative links. The actual
committed-export resource/index/publication receipt is cross-linked from #79
after publication. Runtime/helpers/scientific inputs are unchanged, so no new
pytest or stochastic campaign is required by this evidence increment. Hosted
exact-head evidence stays missing under #28/skip-ci; no skipped gate becomes PASS.

### Workflow-guide navigation correction — 2026-11-07

The root [starting routes](../README.md#start-here) and
[rescoring guide](validation/same_state_rescoring_workflow.md) now identify the
received rigid two-pose workflow separately from its earlier incomplete flexible
profile. Prepared-collection and independent-reconstruction evidence are visible
from the README. Current outcome summaries precede the E1/E2/E5 historical
registrations, preventing their original prospective status from being read as
an instruction to repeat completed work. #80's E5 link now targets its archived
record; the next receiving route retains #644/#558 and the original E4 holds.
This changes navigation/status prose only; Python examples, notebooks, runtime,
helpers, original archives/observations and producer identities are unchanged.
No scientific/kernel/native work or acceptance expansion occurs. Full #73 stays
active. The actual scientific resumption checkpoint remains immediately below.

### Ligand-model and failed receiving checkpoint — 2026-11-07

[The source/model record](validation/scientific_panel_ligand_models_2026-11-07.md)
now binds original metadata revisions, documents the shared-citation identity
boundary and selects nominal-pH ligand hypotheses plus the observed-core model.
These documentary/model decisions are distinct from prepared scientific cases.
All source bytes, assemblies, original panel/evaluation criteria remain intact.

The normal complete anionic-BTN reference attempt fails at formal_charge=1.5:
PyUnitWizard NotImplementedFormError leaks instead of public MolSysMT ArgumentError.
Two valid public setter calls and in-memory assignment assertions are reached;
native persistence, final in-process checks and the second policy are not.
Original reference01 stays FAIL (4.297 s / 212,295,680 sampled group-RSS bytes).
The first minimal diagnostic is a separate task audit failure during the stdlib
uname query, before any setter/getter (2.456 s / 120,209,408 bytes). A prospectively
corrected diagnostic02 allows only that read-only platform subprocess and
reproduces the wrong error in two fresh one-atom states normal/pm-fs-coulomb,
preserving [-1] e and caller units (3.888 s / 224,428,032 bytes). Its PASS means
bug reproduction only. There is no complete/accepted anionic reference cell or
native artifact and no docking case, preparation or search.

[MolSysMT #644](https://github.com/uibcdf/molsysmt/issues/644) owns the boundary;
no sibling patch, consumer catch, source-module overlay or relaxed control.
Exact provider composition stays faab727c Python / preserved 9e native, wheel
c603fbde; current upstream digester has the same Git blob 7c390df2, inspected
separately from executed runtime. Prior neutral occupancy/reference receiving
remains received for its original scope. Runtime/helpers/declarations unchanged.

The [44-member primary manifest](validation/data/panel_ligand_models_2026-11-07/manifest.json)
is f295848fe26015b31cd5a5bd9d61a53aa2dad6240370c6f2c127dfdd6dde7270;
[26-member reader companion](validation/data/panel_ligand_models_reader_2026-11-07/manifest.json)
is 6a1eb8911679c7e87cf26067a2f7b83e6fd24be08a605074e572a15712c250f2.
Fresh stdlib reading authenticates bytes, linked original inputs/candidate,
metadata witnesses, counters, current source blob and exact failure classes.
Every owned group is terminal; no resource interruption. All cells retain CPU0/
nice10/one worker, 8 GiB reserve, RSS1 GiB/AS2 GiB/CPU45/wall60 limits.
Task .molsyssuite/panel-model-receiving-20261107 is terminal and rejects further
reference/diagnostic work; preserve all attempts and caches under #50 review
2026-11-14. Shared environment, earlier provider/source/wheel/prefixes and the
original migration remain intact.

**Next:** receive #644's exact source/artifact correction, then register complete
fresh normal/pm-fs reference cells retaining fractional-charge and negative-H
controls. Do not silently switch the failing scalar to another container type.
Remaining receptor/state/environment/terminal decisions and provider #558 maps/
history still precede bound-source preparation. #33/#49 remain partial; full
#73 stays active. E3 #604, #642 changed-native construction and canvas holds
remain. No automatic rebuild or remote CI; #28 hosted and #30/#47 public/minor/
platform evidence remain unproven.

### Panel provider receiving checkpoint — 2026-11-07

[The bounded installed receiving](validation/scientific_panel_provider_receiving_2026-11-07.md)
passes original 1HSG/MK1 and 1STP/BTN PDB/CIF primary occupancy, coordinate-free
neutral CCD references, explicit label maps and compatible read-only assessments
normal and pm/fs/coulomb. Each preserves source coordinates/readiness, exact
input bytes, prefixes and caller unit authority. 1STP has 1,001 observations,
930 ones / 71 nonunit, minimum 0.42 in each format. Eight typed refusals pass;
no preparation, terminal generation, energy/search, RMSD or docking case occurs.

Private provider wheel is exact faab727c Python plus unchanged qualified 9e1f1b1
native bytes, after whole Rust/build-contract equality. Standard whole-wheel
assembly and corrected subprocess-pip admission pass; initial in-process-pip
admission stays failed. Native SHA is `2a79b9a8`, whole wheel `c603fbde`,
candidate manifest `c7061d40`. It is no public provider release or #642 receiving;
that source has changed Rust inputs and its build hold persists. Consumer wheel
remains `2ef82d2` / `6db76835`; no runtime/helper/dependency declaration changes.

The [126-member primary manifest](validation/data/panel_provider_receiving_2026-11-07/manifest.json)
is `0c5c9e8fe95f115f4ab37b627afc96a5e28706cfba9b5285ac31f6a8998663d1`;
[20-member reader companion](validation/data/panel_provider_reader_2026-11-07/manifest.json)
is `607af29018ecbd408f89ebbcd044294474fef4d99d95dbe4a3de143f49380b85`.
Fresh stdlib reading receives original linked inputs, exact archived bytes and
both whole cells without molecular imports. Normal/pm-fs cells take 7.781/7.672 s,
peak group RSS below 334 MB; CPU 0/nice 10/worker 1, 8 GiB reserve, RSS 1 GiB,
AS 2 GiB, CPU 45/wall 60. Every group is terminal, no interruption. The campaign
rejects further molecular calls. No speed or user-interface improvement is measured.

**Next:** record evidence-backed original candidate state/environment/terminal/
truncation and full-assembly decisions; receive MolSysMT #558 public generation
maps/history before preparing receptor atoms. Do not substitute easy candidates,
invent chemistry/maps or bypass #558 with caller-supplied coordinates. #33/#49
remain partial, complete #73 stays active. Original 24-search design remains
unregistered; E5 below stays resolved. E3 #604, #642 construction and canvas
holds remain; no automatic build or manual CI. #28 hosted and #30/#47 public/
minor/platform evidence remains missing. Task
`.molsyssuite/panel-receiving-20261107` retains complete source worktree,
223.6 MB private wheel, native files, prefixes, every attempt and caches under
#50 review 2026-11-14. Preserve the routine environment and original migration.

### E5 complete installed reconstruction checkpoint — 2026-11-07

[The registered timed selection](validation/e5_timed_replay_2026-11-07.md) completes
independent reconstruction of the stored 1IEP reference/control pair. Fresh
producer/normal/pm-fs cells pass with one reference and three control poses in
each; scores, coordinates and reference-RMSD deltas are zero under unchanged
strict source/map/software/protocol/input checks and physical tolerances.
Twelve pre-native refusals and six post-run version refusals per policy pass.
Actual prefix/native origins, all 594 support resources, captured inputs and
caller unit authority remain exact; owned support and producer paths retire.
Consumer `2ef82d2` / wheel `6db76835`, provider `9e1f1b1`, Viewer `78ede79e`, Vina 1.2.7,
helper `08324fe` and SDK `95f693be` keep their separate identities. The routine
postflight composition includes the previously recorded plantuml entry.

New cells take 122.008/54.751/52.957 wall seconds; peak group RSS stays below
874 MB, 8 GiB available reserve intact and all groups terminal. Zero-search phase
timing precedes CPU 90 / wall 360 registration; no whole-machine permission or
performance gain is inferred. Six new native entries/returns, ten cumulative
including four older interrupted entries. The failed prior cells remain failed.
The campaign is terminal and its controller rejects additional scientific stages.

The [175-member primary manifest](validation/data/e5_timed_replay_2026-11-07/manifest.json)
is `0b3bc2b5d0380dab064c49bb2e359a54c889017532076718e21b6844ca3286c0`;
[21-member reader companion](validation/data/e5_timed_replay_reader_2026-11-07/manifest.json)
is `6d53d4afc8941a66c92719804ffe218872d0703066cf478a3c4e6a6f7944c74b`.
Detached stdlib reading passes, without scientific imports/replay. The
[six-criterion and missing-information audit](validation/data/e5_timed_replay_acceptance_2026-11-07.json)
is `87bd3bad158a5dfaa4f6e1a84ef2156b645ff8ac4444314e321e24be91db362f`.
It receives all six original criteria; [#83 is resolved/archived](archive/qualify_independent_installed_reproduction.md).
Frozen per-cell nonacceptance flags precede this separate audit. This is one
existing case and zero additional independent complexes; external preparation,
universal replay, independent scientific-panel accuracy and public/minor/platform
claims remain unproven. Full #73 remains active.

The panel checkpoint above now receives the bounded #556/#557 consumer use.
**Next:** retain the original panel and decide states/environment/termini,
receiving #558 maps/history before any preparation. Reuse provider tools/maps;
no local fallback. E3 #604 is still open on refreshed GitHub;
#642 has no new artifact response and native construction stays held after its
memory stop. Actual browser/comm/canvas stays under the maintainer's hold.
Task `.molsyssuite/e5-timed-replay-20261107`, earlier interrupted attempts and
publication receipts remain under #50, review 2026-11-14; migration untouched.
No manual CI; #28 exact-head hosted evidence stays missing, not passing.

### E5 native admission and interrupted receiving checkpoint — 2026-11-07

This interrupted population keeps its original failure status; the complete
checkpoint above supersedes only its historical next action.

[The registered native recipe and terminal record](validation/e5_native_replay_2026-11-07.md)
receive three independent exact installations: unchanged consumer `2ef82d2` / wheel
`6db76835`, 3794 provider files/MolSysMT `9e1f1b1`, 641 Viewer `78ede79e` files, relocated
103-path Vina 1.2.7/Boost overlay and 594 support inputs from committed `08324fe`. Source
identity remains `2612b3e`; no editable/source fallback, Conda change or native build.
Admission02 passes in 9.219 s/142,012,416 sampled group-RSS bytes. Admission01's
symlink copy-order failure and producer01's wrong observer class fail before
any molecular/native call and remain preserved as task errors.

Producer02 completes two native returns (one reference/three control poses),
then exits SIGKILL at 45.139 s under hard CPU 45: whole qualification **FAIL**.
Its sidecar does verify 594 support files and retire resources/imports; final
custody/caller restoration remain unreceived. After prospective CPU 90 / wall 120
and total-eight-search registration, producer03 stops at wall 120.163 s: one
reference result returns, second search enters without returning. Peak group
RSS is 868,122,624/868,073,472 bytes; available reserve is preserved. All groups
are terminal. Four total native entries/three returns, **zero whole scientific
passes**. Neither partial pair is promoted. Adverse/normal/pm-fs selections and
complete-workflow reader drafts remain unexecuted.

The [86-member primary archive](validation/data/e5_native_replay_interrupted_2026-11-07/manifest.json)
is `7475a20f79d0372dfa59182a3808dcfcd39eda319587351c20e745d67ccd5d37`;
[21-member reader companion](validation/data/e5_native_replay_interrupted_reader_2026-11-07/manifest.json)
is `7a7b423e7c1fdac135862a176e9f3dd23902a6011a23031844206b24052cc8ab`.
Detached stdlib reading passes all byte/counter/input/custody classifications,
with zero scientific imports/operations. This is not scientific acceptance.

**Status/next:** #83 remains partial; full goal stays active. First diagnose
native versus administrative wall/CPU time with zero-search instrumentation;
then register a complete fresh campaign with measured limits and all four prior
native entries counted. Current four remaining entries cannot cover six fresh
producer/normal/pm-fs searches. No more native work follows this checkpoint.
Keep original source/input/map/software/protocol/tolerance comparisons; do not
manufacture September manifests or merge interrupted cells into a PASS.
Task `.molsyssuite/e5-native-replay-20261107` retains every layout/attempt/draft
under #50, review 2026-11-14; forced-stop temporary resources are preserved.
Original migration untouched. #642 build, E3 #604 and actual canvas holds remain;
no automatic rebuild, browser/kernel/server or remote CI. #28 hosted exact-head,
#30/#47 public/minor/platform, independent science and whole Core/Extended/
stabilization acceptance remain unproven.

Later administrative checks separately record one added routine Conda metadata
entry, `sphinxcontrib-plantuml-0.30-pyhd8ed1ab_0.json`, with all older entries
unchanged. This task does not install/remove it. The [postflight inventory](validation/data/e5_native_replay_postflight_2026-11-07.json)
keeps the original scientific composition distinct; no new scientific acceptance.

### E5 installed-attribution checkpoint — 2026-11-07

This earlier phase keeps its own measured scope; the native checkpoint above
supersedes its historical next action.

[The prospective recipe and completed first phase](validation/e5_installed_replay_2026-11-07.md)
fix the 1IEP helper's unconditional adjacent-checkout/Git assumption. Attribution
now reuses the already received imported-core/redocking-helper fingerprint and
includes both actual 1IEP helper bytes. Git/dirty fields are unknown outside a
shared checkout; the imported-code digest stays explicit. Strict source/protocol/
software/input/map/result comparisons are unchanged. This changes unshipped
qualification support, not runtime/core/addon behavior or a molecular operation.

Two new parameterized guards prove no Git access, stable identity across moved
runtime/support roots and changed identity for either 1IEP helper. The complete
three-module source selection passes 24 cases, no skips, native pytest/JUnit/
events/exit consistent:3.168 s/143,175,680 sampled group-RSS bytes, Python 3.14.10,
actual local Pytest Receptor1.2.0. Real molecular operations/Vina imports are
forbidden. Only the changed helper SHA in resources.toml changes; all 30 helper/
564 historical data targets remain declared and outside the runtime wheel.

Actual isolated installed attribution passes in 8.391 s/230,125,568 bytes. SDK
95f693be stages all 594 exact declared inputs twice in distinct managed directories.
The real imported consumer 2ef82d2/wheel 6db76835 and qualified 9e1f1b1 provider
prefixes are reused unchanged. Four actual attribution calls agree on code SHA
`2612b3e060b95a2e4a8f98ea2ddaad0eeac01057c10c34580f90b5a525e0bf46`,
with unknown Git/dirty, no Git calls, no editable/source fallback, no molecular
calls and no Vina import. Support resources/imports retire after both contexts;
all old prefix/routine metadata bytes stay unchanged. This receives installed
attribution, not the full scientific replay. All groups are terminal without
resource interruption; the six-search prospective budget is unspent.

The [133-member primary archive](validation/data/e5_installed_attribution_2026-11-07/manifest.json)
is `fda44ed80f2ff0a3316981ee8b55c24175b7274876753ccc8bbab03ecd3cd60c`; the
[19-member independent-reader companion](validation/data/e5_installed_attribution_reader_2026-11-07/manifest.json)
is `55c154fa4206c799c55281d1a480d323ec867e08166185f1ddca6d8874b7619e`.
Detached standard-library byte/pytest/support-witness checks pass without
scientific imports/replay. The [bounded admission inventory](validation/data/e5_replay_admission_2026-11-07.json)
is `a7b4e2c06a8cb12978ab95b131ca655d9b9f71315e5d7a21e375b8633c36ad15`.
It verifies the three original pinned input files and distinguishes the 58 tracked
1IEP paths/four later audits/migration index from the unlocated September pair.
Do not manufacture those old manifests from the narrative or substitute another
scientific population. Current complete manifests must first be newly produced
and sealed with their actual identity, leaving every old observation unchanged.

**Status/next:** partial; the whole scientific reconstruction is unexecuted.
Admit the exact artifact/support/native bytes and freeze the complete worker/
adverse matrix, then execute the separately identified current two-search
producer, two-search normal receiver and two-search pm/fs receiver in fresh
source-free processes/installations. Preserve the original strict tolerances and
all six criteria in the [owning report](archive/qualify_independent_installed_reproduction.md). No additional native work is implied by a source pass.
#642 construction remains held after memory interruption; no build restart.
#50 custody review 2026-11-14; migration untouched. No manual CI; #28 exact-head
hosted evidence remains missing. Whole #73/Core/Extended/public/scientific/visual
and independent molecular-panel acceptance remain unproven.

### Provider fix and independent continuation checkpoint — 2026-11-07

This preceding construction hold stays in force. The E5 source/installed
attribution above supersedes only its historical independent next action.

[MolSysMT #642](https://github.com/uibcdf/molsysmt/issues/642) is now source-resolved
at `4d8af6c34cb6b3f9e22833771b246d8767ef85e9`. The owner receives complete
catalog/code fidelity, including the original already-written failing carrier.
This does not qualify BindingMT's installed client. The new
[registered receiving/build record](validation/e4_evidence_catalog_fix_2026-11-07.md)
keeps the earlier eight View cells and historical persistence failures unchanged.

Actual full provider construction uses an exact sparse source checkout, private
Cargo registry/target copies, offline dev-profile builds and one logical CPU.
The new Rust source differs from the old extension: no borrowed binary/module
patch can identify this candidate. First two attempts stop at their registered
60 s wall bound (60.235/60.205 s, peak group RSS 533,749,760/794,234,880 bytes).
Verbose logs show cache relocation requires recompilation. A separately
registered construction-only budget 600 wall/300 CPU seconds preserves all
RAM/CPU-affinity/worker limits; scientific cells remain 45/60 seconds.

The third attempt stops while compiling `faer 0.24.4` when sampled group RSS
crosses 1 GiB (1,075,798,016 bytes), elapsed 202.384 s. Every group is terminal;
no owned descendant remains. **Construction is held after this memory stop;
no automatic rebuild.** No complete wheel/provider prefix/candidate or scientific
cell is accepted. Prepared receiving harnesses are unexecuted, not qualified.
Request an exact owner-built artifact/native identity or supported acquisition
route before fresh candidate admission. Provider #642 stays correctly closed;
consumer #80 stays partial for its unreceived correction.

All 75 consumer/3794 old-provider/641 Viewer files and routine Conda metadata
match the preceding verified receipt. Exact copied provider source is unchanged
and its sparse checkout clean. Main provider checkout remains 9e1f1b1, 111 behind
fetched main; no pull/pin/shared-environment change. Original migration untouched.
The [44-member construction archive](validation/data/e4_evidence_catalog_build_2026-11-07/manifest.json)
is `f2af7ec1e07cde5883ebd64a973a0ad7367a5ed8c810686008ff17263ed81e25`;
its [19-member reader companion](validation/data/e4_evidence_catalog_build_reader_2026-11-07/manifest.json)
is `187dd4042d270f8471932e1fc93fab3532e2ef88c01c18a7acd049989ff67164`.
The detached standard-library reader passes administrative byte/classification
checks only, with no scientific imports/calculation or construction acceptance.
Task `.molsyssuite/e4-evidence-fix-20261107` retains source/Cargo/build/output
custody under #50, review 2026-11-14. No purge or remote CI is performed.

**Next:** progress independent [E5 #83](archive/qualify_independent_installed_reproduction.md).
First inspect the retained 1IEP reference/displaced-box records, existing #16
replay, exact unshipped support inputs and original physical-unit tolerances;
then register source-free installed whole-workflow receiving before any native
search. Reuse the existing qualified composition separately from held 4d8af6c
construction. Preserve the full E5 criteria, original producer/chemistry limits,
Core/E1–E5 scope and public/minor/platform/independent-science gates. E3 #604 and
actual browser/comm/canvas #52/#60 remain held under their separate ownership.
The complete goal remains active and unproven; skipped hosted evidence is #28.

### Installed interaction-view checkpoint — 2026-11-07

This preceding passing population keeps its exact old-provider scope. The
provider-fix construction/independent next action above supersede its next step.

[The registered receiving](validation/e4_pose_interaction_view_installed_2026-11-07.md)
passes all eight cells: retained original, explicit nonfirst reordering,
empty/unevaluated control and the one existing real-provider widget/callback
regression, each normal then pm/fs. Exact consumer source is
`2ef82d25e34266d1b504464dc238e8863a9dade0`; wheel `0.0.0+310.g2ef82d2`,
SHA-256 `6db76835f4f3f9c41d06a163cb3a4fbc9e780597bfd89d2fc6a75d29cff31133`,
154,750 bytes/75 installed consumer files. The earlier `cfff386` wheel is not
used to qualify this route. Borrowed 3794-file providers/MolSysMT `9e1f1b1`,
641-file Viewer `78ede79e` overlay, SDK `95f693be` and original scientific producer
`5952053` keep separate identities. No runtime/helper/provider/shared-prefix change.

Each View cell renders twice in one real View, receives two actual public
widgets, provider visuals, live coverage and complete query/typed/export records,
and checks four refusals plus owned cleanup/re-enable and scene replacement.
Full original five-pose records remain exact; reordered retained pose is index3/
position4, local frame0, original scientific rank/ID. The derived empty control
is separately identified and is never a sixth original. Other original poses
remain unevaluated. Native regression passes exactly one case per policy with
setup/call/teardown/JUnit agreement. Its cached archive-verified published Pytest
Receptor 1.2.2 has a separate 15-file prefix; the routine Conda prefix is unchanged.

Two receiver setup failures and a pre-process label rejection remain preserved.
Normal elapsed times are 51.145/58.230/37.177/10.442 s; pm/fs are
20.075/20.074/22.228/9.826 s. Peak scientific group RSS stays below 664 MB;
all groups are terminal and the 8 GiB reserve is preserved, without resource
interruption. These timings are machine resource accounting, not benchmarks.

The [342-member primary archive](validation/data/e4_pose_interaction_view_installed_2026-11-07/manifest.json)
is `a6b92821b8c5af375fcadbb8e64f6e2cf01015283b95e33ea47af53a3e692606`.
Independent standard-library reading passes in 40.739 s/496,467,968 bytes, imports
no scientific packages and performs no molecular replay. It verifies original
inputs/results/analysis witnesses, declared numerical tolerances and UI/native
completion. The [17-member reader companion](validation/data/e4_pose_interaction_view_installed_reader_2026-11-07/manifest.json)
is `50a1acecae7b7ec418b17ed1bef439b49d6660d6c84edc36a75c1ed1c6a44f13`.
Task `.molsyssuite/e4-view-installed-20261107` preserves candidate worktree,
wheel/prefixes/frozen scripts/raw records under #50, review 2026-11-14. Original
migration files remain untouched/untracked. No manual CI; #28 exact-head hosted
evidence stays missing. Provider local checkouts were inspected and preserved,
not pulled or installed; current public availability remains unqualified.

**Next:** audit remaining #80/#60 criteria against this received one-carrier
route. Preserve the maintainer's browser/comm/canvas #52/#60 hold; no live kernel,
server or browser starts. Receive a #642 correction only in its separate
positive-source persistence population. Other-carrier projection, E3 #604,
broader Core/E5, independent scientific reproduction, public/minor/platform
receiving and full #73 remain open. The goal remains active.

### Interaction-view source checkpoint — 2026-11-07

This preceding source-only checkpoint retains its original observations; the
installed receiving above supersedes its historical next action.

`dmt.view(binding)` now opens an admitted `PoseInteractions` carrier through
public MolSysViewer loading/visual APIs. The addon keeps the complete detached
original result and maps local frame 0 only to `binding.pose_index`, even for a
nonfirst member. Explorer rows remain complete, with disabled navigation and a
reason for unavailable geometry. Live metadata distinguishes unevaluated,
evaluated-empty and unavailable analyses. Public loaded-system handle identity
invalidates the association after replacement; matching counts are insufficient.
Frame callbacks, Python/context/panel actions, summary and export share this
mapping. No molecular operation, codec or detector is implemented downstream.

Owned visual cleanup preserves foreign handles/scientific data, retains handles
on failures and releases the special mapping when normal result rendering
resumes. Interaction metadata failures disable its controls without breaking
unrelated Search Domain inspection. Conflicting source/result/pose options fail
before view creation/mutation. Provider failures propagate; scene loading is
not transactional. The existing multi-pose result renderer retains its route.

The [source/DOM contract and evidence](validation/pose_interaction_view.md) pass
186 Python cases (28 new view controls, seven frontend contracts, 151 other
regressions) and 23 exact shipped-ESM DOM cases. The initial accidental native
case selection remains failed; that real-provider test is explicitly excluded
from this source-only selection and remains a required receiving control.
Final source run: 4.299 s/201,863,168 sampled group-RSS bytes. DOM run:
2.689 s/314,146,816 bytes. All groups are terminal with no resource interruption.
No actual View loading, scientific calculation, browser, comm or canvas is run.

The [receipt](validation/data/pose_interaction_view_source_2026-11-07.json) is
SHA-256 `9c69f2468b35da2e26a83004809a6f47139d8d62f9ed12d3240b59f5550c217f`;
the [178-member immutable source archive](validation/data/e4_pose_interaction_view_source_2026-11-07/manifest.json)
is `9fbdb4081342dc80e117ff731837acc7be8a91edf690c157325a4e5173c4a04a`.
Tested worktree bytes are retained by hashes and bound to the publishing commit;
`d71fd6b` is their implementation base, not the new runtime producer. The resource
inventory adds one runtime adapter path; 30 helpers/564 historical inputs and
all old scientific producers stay unchanged. Task-isolated verified Node
26.3.1/npm11.16.0/jsdom30.1.3 supplies the declared DOM engine; Conda's Node24
and the scientific environment are unchanged. Private task/tool/dependency/raw
records stay under `.molsyssuite/e4-addon-binding-20261107`, #50 review 2026-11-14.
The original migration stays untouched/untracked; no manual CI is dispatched.

**Next:** build and identify the exact new consumer artifact, then receive the
actual route normal/pm-fs on original carriers and full results, including real
provider visuals/metadata, the declared frame map and excluded native regression.
The old `cfff386` wheel lacks this route. MolSysMT #642 has owner triage but no
delivered fix; receive it separately. #80/#60, #28 exact-head hosted evidence,
whole E4/#73, E3 #604, canvas #52/#60, independent science/reproduction and public/
minor/platform delivery remain open. The goal remains active.

### Native unevaluated-family checkpoint — 2026-11-07

This preceding receiving retains its population and historical next action; the
source view implementation and next installed qualification above supersede it.

The [new information-state receiving](validation/e4_native_unevaluated_2026-11-07.md)
passes its focused empty-source population normal/pm-fs and independent record
reading on the same `cfff386` consumer/wheel `bc6da61a`, MolSysMT `9e1f1b1`
and import-only Viewer `78ede79e`. No runtime, provider pin, shared environment,
original input or installed-test helper changes. Original scientific producer
`5952053` remains distinct. The full original five-pose result and original native/
analysis sources remain exact. The unchanged retained carrier has 3/2 positive
observations. Public invalidation on the translated control's already empty
`hbonds` produces zero evaluated frames, distinct from its evaluated-empty
`hydrophobic`. Both states survive copies, queries/pages and full H5MSM 0.5.

The positive-source invalidation population **fails**: H5MSM readback drops its
unused evidence-label catalog. Both failures and full diagnostic delta remain;
[MolSysMT #642](https://github.com/uibcdf/molsysmt/issues/642) owns correction or
an explicit normalization decision. No local codec patch or discarded labels.
The first expanded empty-source attempt also remains interrupted at the 60 s
wall limit; its partial completion is not accepted. A separately registered
focused selection avoids repeating unchanged general refusals, retains complete
preservation checks and passes in 36.733/37.048 s, sampled group RSS
723,906,560/725,893,120 bytes, with two bindings, two complete roundtrips and two
refusals per profile. The preceding fourteen-refusal installed qualification
and 190 source cases keep their own scopes. All groups are terminal.

The [210-member primary archive](validation/data/e4_native_unevaluated_2026-11-07/manifest.json)
is SHA-256 `b4a676022aa26f0508fadd87bb5f1dee21d9e7650edf4ebe085599c4313793ef`;
the [17-member reader companion](validation/data/e4_native_unevaluated_reader_2026-11-07/manifest.json)
is `3981244aeef9c31d8a08b8d4c00100718195bf8cdf449dbc19a3ddba635bffa0`.
The first reader passes in 9.112 s/325,423,104 bytes, verifies all primary
stored/decoded records and declared unit-bearing comparisons, and imports no
scientific package or restores molecular data. This does not authenticate producers.
Task `.molsyssuite/e4-native-unevaluated-20261107` remains under #50 custody,
review 2026-11-14; original migration files stay untouched/untracked. No manual
CI occurs; hosted exact-head evidence remains missing under #28 and `[skip ci]`.

**Next:** admit an actual addon/scene route for this one-frame binding, preserving
the complete result and known pose/frame axes. The existing result renderer
builds one frame per pose; do not substitute the one-frame carrier or broadcast
analyses onto the four unevaluated poses. Positive-source invalidation persistence
still needs #642 receiving. #80, whole E4/#73, E3 #604, canvas #52/#60,
independent science/reproduction and public/minor/platform gates remain open.

### Installed interaction binding checkpoint — 2026-11-07

This preceding population retains its historical next action; the native
information-state receiving and current limits above supersede it.

[Actual new-candidate receiving](validation/e4_pose_binding_installed_2026-11-07.md)
passes normal/pm-fs and separate standard-library record reading. Consumer source
is `cfff3866d511e7f1d202e3e03dd8c54a38963dc2`, private wheel
`0.0.0+307.gcfff386`, SHA-256
`bc6da61abcb51a6950b2c5ed388616a70dd7cd393056c2b98d3665f9a40d1c51`.
Its 74 installed files and 3794 transported provider files exclude the old
consumer. Borrowed MolSysMT `9e1f1b1`, Viewer import overlay `78ede79e` and original
scientific producer `5952053` retain their actual separate identities. No provider
checkout/pin or shared-prefix change occurs; the fresh exact source worktree and
candidate installation are task-owned, with no dependency solve/public release.

Each profile accepts two bindings: original retained zero-based index 0 and a
separate derived evaluated-empty control. The historical wire position 1 is
one-based and its atom correspondence has two columns; the corrected client
converts those declared axes explicitly, verifying IDs/state/keys before reads.
All five original result records survive exactly; the control never becomes a
sixth original pose, and four original poses remain unevaluated. Fourteen refusals,
native copies/filtering and two complete H5MSM 0.5 carrier roundtrips pass per
profile. The original mechanical fields stay absent. No new H, preparation,
typing/charge, detector, metric, energy, search or View is executed.

`normal-03` completes in 29.635 s/638,640,128 bytes sampled group RSS; fresh
`pm-fs-01` in 29.703 s/637,353,984 bytes. The independent `reader-03` completes in
18.526 s/272,764,928 bytes, imports no scientific package and performs no molecular
parsing/restoration. These are instrumented qualification observations, not API
throughput. Every owned group is terminal, CPU0/nice10/one-worker and the
registered RAM/time bounds hold, with no reserve interruption.

The [119-member primary archive](validation/data/e4_pose_binding_installed_2026-11-07/manifest.json)
is SHA-256 `0dc17c3dd7c6e2db8f03ca0756603a016694537195394dc758c6909b34592c45`;
the [34-member reader companion](validation/data/e4_pose_binding_installed_reader_2026-11-07/manifest.json)
is `ee54ee5e6d42e5e1e0b25584cc40544f07d57e79d80ae4a3a436fd7c2706685f`.
Two early client parameter stops and two overstrict reader comparisons remain
failed. Complete per-profile analysis payloads equal their own older immutable
witnesses; cross-profile roundoff and distinct derived source identities remain
preserved with explicit unit-bearing agreement checks. Full original-result JSON
equality and all stored/decoded hashes pass. No producer authentication is claimed.

Task source/receipts/private wheel/worktree/prefixes remain under
`.molsyssuite/e4-pose-binding-installed-20261107`, #50 custody review 2026-11-14.
The source/API tests at `cfff386` retain their 190-case scope; exact-head hosted
evidence remains missing under #28 and `[skip ci]`, without manual CI dispatch.
**Next:** register/receive a native named family with zero evaluated frames;
the False-coverage source double is not that native case. Then admit the
single-frame binding in the actual addon through supported scene axes, preserving
the complete result and refusing broadcasts to other poses/carriers. #80 stays
partial. E3 #604 is still open with no response at refresh; the current provider
clone remains clean/preserved behind fetched main. Canvas #52/#60, independent
science/reproduction, public/minor/platform and full #73 requirements remain.

### Pose interaction binding checkpoint — 2026-11-07

This preceding source qualification retains its source-specific scope; installed
receiving and the current next action are recorded above.

`bind_interactions` and `PoseInteractions` are implemented in
[`bindingmt/interactions.py`](../bindingmt/interactions.py). The
[public contract and source qualification](validation/pose_interaction_binding.md)
describe explicit zero-based pose selection, ordered atom maps, known state/frame
declarations, unit-bearing coordinate checks and detached complete result/carrier/
analysis access. Provider coverage retains evaluated-empty versus unevaluated
states; other poses are not labelled evaluated. Chemical equivalence, receptor
geometry outside mapped atoms and producer authenticity are not inferred.

The [source-test receipt](validation/data/pose_interaction_binding_source_2026-11-07.json)
passes 190 cases: 44 new protocol-double controls and 146 existing contract
regressions, with real molecular operations forbidden. Original collection and
synthetic-translation fixture failures remain recorded. The complete passing
selection takes 2.762 s/128,102,400 sampled group-RSS bytes under CPU0/nice10,
one worker, registered 45 CPU/60 wall-second and 1 GiB RSS/2 GiB address-space
limits. No reserve interruption or live owned descendant remains. These are
source tests, not installed/provider scientific or performance qualification.

Implementation base is `8c1e670`; the new publishing source retains its own
identity. No dependency/pin, provider worktree, scientific input or installed-test
helper/resource declaration changes. Raw attempts, exact source hashes, collected
reports, JUnit and guard sources remain under
`.molsyssuite/e4-pose-binding-20261107` with #50 custody, review 2026-11-14.
MolSysSuite #173 owns shared execution support; original guard functions are
reused by their frozen hash. No installation, new native/detector work or manual
CI occurs in this source increment. Exact-head hosted evidence remains missing
under #28 and the authorized `[skip ci]` route.

**Next:** register an actual isolated candidate artifact/source and qualify the
new API on the original carriers, normal first then pm/fs, including admitted
mapped geometry, empty/unevaluated distinctions, all refusals, source nonmutation
and real provider copies/persistence. The earlier `a7422df` consumer lacks the
new API and cannot count as its receiving. Then admit the addon/scene association
through supported provider axes; no analysis broadcasts to four other poses.
#80 stays partial and full #73, E3 #604, canvas and public delivery remain open.

### Receiving publication checkpoint — 2026-11-07

This preceding source-specific checkpoint retains its historical next action;
the implementation and next receiving above supersede it.

The 258 source files saved at the 06:50 pause match their recorded hashes on
resumption. The seven task launchers are preserved outside volatile `/tmp`.
The previous goal turn made progress by recording that exact source/evidence
custody and passing five light pause checks; it did not publish the increment.
Complete source checks and committed-export qualification retain separate
receipts under `.molsyssuite/e4-saved-carrier-20261107`. No scientific receiving
rerun is required after documentation-only changes. Qualification repository
base remains `f042244`; the publishing commit has its own source identity.

Next implement the smallest docking-specific binding between an explicitly
selected original pose and its admitted saved carrier. Retain the whole result,
four unevaluated poses, original producers and explicit refusals for unknown or
incompatible scene axes. #80 stays partial; MolSysSuite #173 owns reusable guard
support. Full #73, E3 provider work, canvas and public-delivery gates remain open.

### Pause checkpoint — 2026-11-07 06:50 UTC

This historical pause was followed by the maintainer's resumption. At the pause,
the saved-carrier receiving and independent reader had finished; their bounded
passing evidence is described below. No owned qualification process or background
agent remained running. No receiving rerun was needed merely to resume this work.

Latest published source at that pause was `f04224449fe5d9a5bb7b8e61a1b4e5435ceb2103`
(`[skip ci]`). The new notebook, two sealed archives, receiving report and seven
maintained guide/report edits were **local and uncommitted**. The final complete
documentation/resource/publication checks, exact staging, commit, fresh committed
export checks and push had not run for this increment. Neither the passing
receiving nor this pause certifies those outstanding checks. No CI was dispatched.

On resumption, review the source snapshot and pending files preserved in
`.molsyssuite/e4-saved-carrier-20261107/pause-0650/`, complete those final checks,
publish the reviewed increment with `[skip ci]`, then synchronize #80 and
MolSysSuite #173 with immutable source/evidence links. Keep #80 partial. Next
product work is the selected-pose binding described below; no binding API or
addon implementation has been added by this receiving. Preserve the original
migration directory, all failed attempts and the deferred heavy/live-visual work.

### Received E4 checkpoint after resumption — 2026-11-07

The [separate saved-carrier receiving](validation/e4_saved_carrier_receiving_2026-11-07.md)
passes normal/pm-fs and independent saved-record reading. Each profile loads two
original 3238-atom/one-frame carriers in real Python Viewers, closes both views,
receives full named analyses/filtering/attachment/persistence and eleven refusals.
Fifty typed exports preserve original payloads; no new detection, H, preparation,
metric, energy or search occurs. Original five-pose scores/producers remain and
only the actual retained geometry binds to its thirteen original atoms at
3220–3232. The translated control and four unevaluated poses stay distinct.

The initial diagnostic receiver fails before carrier reads and is preserved.
After correcting JSON diagnostic scalar handling, `normal-02` passes in
31.344 s/552.52 MiB sampled group RSS; `pm-fs-01` passes in 31.562 s/554.73 MiB.
The fresh standard-library reader passes in 2.856 s/206.85 MiB with no molecular
imports/replay. No resource interruption or live owned process remains. These
are receiving timings with instrumentation, not portable performance claims.

The [238-member archive](validation/data/e4_saved_carrier_receiving_2026-11-07/manifest.json)
is sealed at `73c8114368f0d7011d2e27d229662bf29be1f99bea27c0e0a24065f077e04b4d`;
the [nine-member reader companion](validation/data/e4_saved_carrier_reader_2026-11-07/manifest.json)
is `a3cf0e74acd65821a06aa57f859cf009d71f7851cd33f3fe95ee4b698f7fa3f3`.
Passing notebook is `a6a8561e4aa7d9d2b5967fd43b9c2fdf8793ba13bbbb3c3a5d524e3d53e7d113`.
Actual consumer remains `a7422df`/wheel `93d76f89`, borrowed MolSysMT `9e1f1b1`
and original Viewer `78ede79e`/wheel `3d31a4d9`; the original scientific producer
is `5952053`, while qualification repository base is `f042244`. Private payloads,
import/native origins, unit authority, input bytes and SDK/routine metadata pass.
No Conda/pip operation, provider pin or sibling worktree change occurs.

Next select the smallest docking-specific consumer binding from this admitted
same-carrier composition. Preserve the full result and refuse missing/incompatible
scene axes rather than copying analysis over other poses. #80 remains partial;
E3 #604, addon/canvas, public delivery and full #73 retain their missing gates.
The original heavy interruption and deferred live review remain separate.
[MolSysSuite #173](https://github.com/uibcdf/molsyssuite/issues/173) owns the
reusable execution-guard request. Task sources, all attempts and raw controls
remain under `.molsyssuite/e4-saved-carrier-20261107`; retain needed private
artifacts under #50 custody, review 2026-11-14. Hosted exact-head evidence remains
missing under #28/`[skip ci]`; no manual CI dispatch occurs.

### Pause checkpoint — 2026-11-07 06:20 UTC

This historical pause was followed by the maintainer's resumption. At the pause,
latest published source was `f04224449fe5d9a5bb7b8e61a1b4e5435ceb2103`
(`[skip ci]`). The following work is local and uncommitted:

- [Saved-carrier notebook](validation/e4_saved_carrier_receiving.ipynb): four
  code cells; static AST/lint/peer review passes. **No receiving cell has run.**
- [Prospective registration](validation/e4_saved_carrier_receiving_2026-11-07.md)
  and corrected [admission route](validation/e4_saved_analysis_admission_2026-11-07.md)
  distinguish a new light receiving from the suspended heavy selection. The
  resumed objective authorized that distinct selection; the recipe's additional
  human-confirmation requirement was an overbroad agent interpretation.
- `.molsyssuite/e4-saved-carrier-20261107` retains the verified 641-file Viewer
  overlay and its receipt. No Conda/pip operation or shared-prefix change occurred.
  `pause-checkpoint.json` and `pause-source/` preserve the current private
  launcher/worker sources and hashes outside volatile `/tmp` paths.
- Source review identified five launcher safeguards: qualify final receipts/cells
  beyond exit status; retire the entire owned group; match normal/pm-fs code and
  composition; freeze SDK helper identities; retain preflight/launch failures.
  Corrections are drafted. Their dedicated standard-library process controls and
  final review are **pending**, so do not launch receiving merely because the
  notebook is statically reviewed.

On resumption, review the saved final launchers, finish those guard controls and
the exact operation ledger, then seal registration before the first normal
attempt. Only a complete normal qualification permits pm/fs. Keep all original
failures/unknown counts, the no-auto-retry rule and deferred canvas evidence.
No new E4 molecular receiving, detection, docking, scoring or manual CI was
launched before this pause. No background agent or qualification job is left
running. The full plan and provider reporting obligations keep their scope.

### Retained pre-receiving overview — source f042244

This source-specific overview preserves prior evidence and limits. The received
E4 checkpoint above supersedes its old next-action statements.

- **E1:** [#78 bounded resolution](archive/qualify_same_state_rescoring.md#bounded-acceptance-and-resolution--2026-11-07)
  accepts complete-source rigid prepared13 original-result continuity and
  Vina/Vinardo 1.2.7 method-local `lig_inter` reports. Both actual original poses,
  eight old/32 new scalar values, native controls and fresh saved receiving pass.
  Original `generation-01` stays failed; its later live checks stay unreceived.
- **Versions:** [BMT-048](DECISIONS.md#bmt-048--let-pre-10-versions-follow-verified-progress)
  retains the complete pre-stable functional objective and permits the 0.x.0
  increments actually needed for stabilization. Neither 0.9.0 nor illustrative
  0.23.0 is a required or selected last pre-1.0 release. Fixed 0.1.0 stays fixed.
- **E2 source/preparation evidence:** [Source admission](validation/e2_source_admission_2026-11-07.md)
  retains P59(R)/P69(S), 39 atoms/42 bonds/15 indexed H each, raw SD properties
  and the initial native representations' partial fields.
  [Rigid preparation receiving](validation/e2_preparation_receiving_2026-11-07.md)
  retains both 25-atom/28-bond outputs, one indexed plus fourteen virtual H,
  total fifteen, R/S and zero torsions. Named Q/types, public maps/export/readback,
  derived MM lineage, four explicit CIP/four inventory calls and independent
  saved receiving pass. That source/preparation phase generated no H or energy.
- **E2 bounded resolution:** [#81 resolved](archive/qualify_small_ligand_collection.md#bounded-acceptance-and-resolution--2026-11-07)
  receives the rigid25 joint-domain study through its original five criteria.
  The [native selection](validation/e2_native_collection_2026-11-07.md) reproduces
  both sources with two new charge assignments, two type assignments and two
  rigid preparations, requiring PDBQT SHA-256
  `ae0e9d3beb4d14363ea6edb1bff591c56d53b02295082bae8c281d9284d84b9e`
  for P59 and
  `1cbe49d31e1859e34b7cc71af1a8514fef9314401401b2b76b6a7e07dfc7ebaa`
  for P69 before Vina import. One public iterator returns success/refusal/success,
  with 3+2 original poses, two native searches and two original-rank-1 representatives.
  BMT-E003 leaves native/writer counters unchanged. Native totals are
  -11.462/-10.787 kcal/mol under the frozen caller-owned empirical policy.
  All five native columns, each run's own reference and original four scores,
  ranks and histories survive; equal fifth-column zeros do not establish a
  shared unbound reference or affinity. Three public outcome reconstructions
  and fresh independent saved receiving pass. No new H, retry or fixed score.
  This accepts the bounded profile, not all E2 profiles, screening effectiveness,
  public delivery or the full #73 objective.
- **Evidence:** the original E1 checkpoint retains `d44cfa2`; consumer wheel
  remains `a7422df`, SHA-256
  `93d76f898575fb64b39520f33ceded25708270c8042c2a53c9a451acd834bcdd`.
  E2 source receiving is based on `250db02`; preparation qualification is
  `782fe9e5a3f3e2702d08e12b688acdcfcc817885`, with its
  [120-member archive](validation/data/e2_preparation_receiving_2026-11-07/manifest.json)
  sealed at `bd4f34c7c696efa1c864c9ea410630398b5ec164726eeaaf6462ea9d9b78d326`.
  Native qualification base is `78b0664a3863591235585c561200d40d140fb7f4`;
  notebook SHA-256 is
  `e34d6c12ce6d80679ad054d93bb9a1caeb491e5e885e0bdf256e91b31108d9be`.
  The [193-member native archive](validation/data/e2_native_collection_2026-11-07/manifest.json)
  is sealed at
  `4535ecab26c9fbe4d80bf50fabb48ec3a74ae067979f4e970f5523f703c98e46`,
  with 1,684,688 stored / 9,028,905 decoded bytes. Source/preparation/native
  producers and raw inputs remain distinct and unchanged; inspection JSON is
  comparison evidence, never MM restoration.
- **Checks and limits:** native receiving passes in 28.21 s/652.48 MiB sampled
  peak group RSS. The fresh standard-library reader passes in 3.804 s/51.78 MiB,
  receiving all 166 native plus 80 source/120 preparation members with zero
  molecular/native calls. Nondefault pm/fs/coulomb presentation/restoration,
  live source/prepared/problem/protocol/policy nonmutation, private payload,
  103-path Vina/Boost overlay, support, routine metadata and temporary cleanup
  pass. Eleven software guards pass after the original missing-Vina-path test
  collection failure; the corrected overlay path adds no preparation or search.
  Earlier source/preparation and E1 checks keep their original receipts.
  Applicable final documentation/source/export checks have their own evidence;
  exact-head hosted evidence stays missing under #28 and `[skip ci]`, with no
  manual CI dispatch. #30/#47, scientific-panel admission and E4/live-visual
  holds remain unchanged.
- **E3 static provider boundary:** [Admission review](validation/e3_provider_admission_2026-11-07.md)
  and [inventory](validation/data/e3_provider_admission_2026-11-07.json) inspect
  BindingMT `9bb313e`, with task-owned documentation changes and the original
  untracked migration snapshot preserved.
  MolSysMT local `9e1f1b1ad8bf` stays clean, 52 commits behind fetched
  `82bfa1c82f1d48035679fa4630e81a2506b67bd6`; no checkout/pin change occurs.
  MolSysMT #604 is open with zero comments at inspection. Existing per-reference
  RMSD does not supply an admitted N×N/clustering composition, so
  [#79](archive/qualify_pose_comparison_and_clustering.md) is blocked by
  the provider. Its complete reference, degeneracy, symmetry, threshold/unit,
  frame/map/budget and nonmutation contract stays intact; E3 is unaccepted.
  Three original P59 poses are a same-state population candidate. Their
  crystalline 24-heavy-atom reference is not admitted against rigid25 or its H
  representation; P69 remains separate. No RMSD or new calculation occurs.
- **Next independent work:** use E4's
  [source-reviewed public saved-analysis recipe](validation/e4_saved_analysis_admission_2026-11-07.md)
  to admit projection and atom/frame axes before selecting a consumer API.
  Saved analysis has five additional H; scene/source correspondence is not
  implied by shared labels. This static route does not resume the local E4 or
  live-visual holds, authorize new detector calculations or dispatch manual CI. The full
  objective remains active; bounded E1/E2 acceptance does not complete it.
- **Custody:** `.molsyssuite/e1-acceptance-20261107`,
  `.molsyssuite/e2-source-admission-20261107`,
  `.molsyssuite/e2-preparation-20261107` and
  `.molsyssuite/e2-native-collection-20261107` retain their original attempts,
  readers and software-guard receipts. Prior private targets/archives and the
  original untracked migration snapshot are preserved. #50 resource review
  is due 2026-11-14.

## Verified development checkpoint

| Boundary | Evidence / disposition |
| --- | --- |
| Pre-handoff source | `8e65091a0002023527ed7d3d6754a50695d2e1bd`, committed/pushed before documentation work. The handoff documentation has its own later source identity. |
| Exact-source CI | [42208588851](https://github.com/uibcdf/bindingmt/actions/runs/42208588851): terminal success, all seven jobs and one artifact, checked through published GH Run Receptor 1.4.0 and individual job facts. |
| Other source gates | [Policy](https://github.com/uibcdf/bindingmt/actions/runs/42208589332), [publication controls](https://github.com/uibcdf/bindingmt/actions/runs/42208589352) and [DOM](https://github.com/uibcdf/bindingmt/actions/runs/42208588821) succeed. They qualify their own scope. |
| E4 scientific producer | `5952053328aac6f737e22906e984c0f9eb938dd7`; [run 42206087852](https://github.com/uibcdf/bindingmt/actions/runs/42206087852) passes normal/pm-fs and two fresh saved readers. Its own CI 42205979421 passes 7/7. |
| E4 observation | One original pose of one 3PTB case: 3 named H-bond observations and 2 typed hydrophobic proximities under both unit policies; translated controls 0/0 and analytic H-bond controls 1/0. Twelve detector calls total, zero in fresh readers. This is not biological validation or whole E4 acceptance. |
| Earlier failures | Tooling absence, local RAM-reserve interruption and first hosted XYZ-getter refusal retain their own producers/diagnostics. The interrupted local final count is unknown; the first hosted final count is verified zero. |
| Automation | The previous autonomous implementation goal was paused and cleared. This documentation task does not reactivate it. The interrupted continuation made only source/contract inspections, with no runtime patch or new scientific execution. |
| Version/public status | Full Core+Extended completion targets prospective 0.5.0, then stabilization 0.9.0 and later 1.0.0. Fixed private 0.1.0 candidate 905abc9 stays fixed. Source/private receiving is not public Conda delivery. |

The [E4 interpretation](validation/installed_3ptb_interactions.md) and
[original success receipt](validation/data/interaction_hosted_success_2026-11-06.json)
retain actual methods, units, software, maps, scores, files and limits.
Original data are not relabelled with the handoff documentation commit.
A later head needs its own applicable gates; consult
[#82](https://github.com/uibcdf/bindingmt/issues/82) and
[#28](https://github.com/uibcdf/bindingmt/issues/28) for this handoff's
final source/CI rather than treating the pre-handoff result as its proof.

## Decisions to preserve

| Decision | Why it matters / where to recover context |
| --- | --- |
| Scientific model richer than Vina | Problems/domains/protocols remain scientific concepts; backend limitations are explicit. [Vision](VISION.md), [model](SCIENTIFIC_MODEL.md), [engines](ENGINES.md). |
| General molecular work belongs to MolSysMT | Writers, graph operations, correspondence, H/charge/type operations and geometry must be reused/requested there. [#49 migration record](pending_proposals/retire_general_molecular_operations.md). |
| Preparation choices and uncertainty are explicit | No fabricated charges/types or inferred missing chemistry. `unassessed` does not establish chemical validity. [Preparation profile](validation/preparation_profile.md), [assessment](validation/preparation_assessment.md). |
| Saved records do not synthesize missing molecular state | Detached results retain provenance; supplied sources/maps/bytes need admission. [Recovery](validation/saved_human_case_recovery.md), [prepared recovery](validation/prepared_recovery.md). |
| Named scores and comparison admission are conservative | Preserve original scores/history; equal labels do not establish comparability. [Score semantics](validation/score_semantics.md), [reference evidence](validation/scoring_reference.md). |
| Scientific observations keep their original populations | Poses/seeds/complexes, failed/evaluated-empty/unevaluated and software/scientific/visual proofs differ. [Audit](library_audit_2026-11-04.md), [validation strategy](VALIDATION_STRATEGY.md). |
| Core+Extended is accepted scope | BMT-045/046 select scope and pre-stabilization delivery; BMT-047 records score-reference evidence. [Decisions](DECISIONS.md), [release ladder](RELEASE_MILESTONES.md). |

The [roadmap](ROADMAP.md) preserves earlier checkpoint detail. Historical
“next” instructions are not the current queue. The former entry-page chronology
is also recoverable from the pre-handoff Git revision.

## Controlled sources, not public minima

The authoritative current declarations are
[dependency_routes.toml](../devtools/dependency_routes.toml) and actual workflows.

| Controlled input | Exact source |
| --- | --- |
| ArgDigest | `3d1ec53c374098016452abab74706e9d80df5462` |
| MolSysMT | `00abb958fb93649131d5ce5fe5e12e90cf4900e9` |
| MolSysViewer | `78ede79e2e345593db5bfe80d246d3f6c70bd005` |
| Dependency/source SDK | `738fe8dd731abb99dac421b0bb2acc8564110180` |
| Publication/resource/installed SDK | `95f693be10c9205ab9b912cb53453710a207bf45` |

Do not use whichever sibling checkout happens to be beside the new clone as
though it were the qualified source. Inspect its actual commit/dirty state.
Development editables, normal-source receiving and public Conda installation
are different contexts. The [developer controls](../devtools/README.md) explain
clean SDK acquisition; [Conda controls](../devtools/conda-build/README.md) own
actual candidate/publisher gates. Do not mechanically bump all pins together.

Public installation is through Conda `uibcdf`. The last recorded public-provider
receiving has uncovered gaps (#30/#47 and provider-owned dispositions); refresh
actual artifacts before a new public claim. Old registry snapshots and a new
dependency solve do not prove the required behavior is available.

## New-machine continuation — 2026-11-06

The continuation now has separate [E1 receiving](validation/e1_installed_receiving_2026-11-06.md)
and [public-workflow records](validation/e1_public_composition_2026-11-06.md).
Earlier receiving runtime source is BindingMT `2fda6238e6b1cb3742f5d30b8ed3af699f9ed748`
with the separately identified development MolSysMT; private snapshots/wheels
and Vina/Boost retain their exact identities and missing public-closure limits.
Original qualified pins and scientific producers above remain unchanged.

Finite five-pose source/native and private installed rescoring, external
interaction-component ordering and fresh saved readers have receiving evidence.
The maintained public reconstruction/scoring example additionally completes
continuity for one actual returned docking pose: four old scores/rank/history
survive with sixteen added components. The requested two-pose population remains
incomplete; later qualification failures and record-only adjudication remain
separate. Multi-pose continuity and positive user comparison are still #78 work.
Do not infer restoration of historical prepared H or whole E1/E5 acceptance.

The maintainer authorizes direct commit/push with `[skip ci]` for incremental
work, using focused local checks and separate explicit remote checkpoints.
Do not dispatch manual CI to bypass that instruction. The pre-handoff CI runs
above do not become evidence for a later head; skipped remote gates remain
missing under #28/#30 rather than passing. See the current root `AGENTS.md`.
The original local E4 computational hold and the cleared autonomous goal remain
unaffected by this individually authorized continuation.

## Public comparison checkpoint — 2026-11-07

The [bounded comparison receiving](validation/e1_public_comparison_2026-11-07.md)
now passes for consumer source `a7422dfb9f8c3b1c8ede3d852e202dc33e4beefe`.
A new clean 64-path private wheel receives five existing poses through public
`compare_scores`, four reports/two methods/two unit policies, eight informative
refusals and a fresh JSON reader. Five current named preparations reproduce the
old captured inputs exactly; zero new scores, searches or H-generation calls
occur. Provider/support runtime remains explicitly borrowed and identified.

The initial wheel contains migration-prefix snapshots and is rejected before
science. The package-discovery correction and nineteen distribution controls
are recorded under #30; keep the rejected artifact and administrative attempts.
The original untracked migration bundle and previous targets remain unchanged.
Source software checks pass 193 tests. This does not establish public package
closure, the supported platform matrix or new hosted CI evidence. Incremental
commits retain `[skip ci]`; E1 stays partial for complete multi-pose original
result reconstruction/additive continuity, and the separate E4 hold persists.

## Rigid multi-pose continuity checkpoint — 2026-11-07

The [registered rigid receiving](validation/e1_rigid_continuity_2026-11-07.md)
uses the same private consumer wheel and borrowed providers above. One new
rigid search requests at most three poses and returns two. Both saved original
poses complete the unchanged public example, preserving eight scores and the
original ranks/metadata/backend history while four fixed evaluations add 32
values. Two public method-local component comparisons, two pre-native state/
geometry refusals, two strict ranking refusals, nine graph witnesses, seven
charge audits and receiving-source/payload nonmutation pass. A separate
standard-library reader receives the sealed records without molecular work.

Keep `generation-01` failed: an overstrict Python tuple/list equality assertion
runs after the original result was saved. Its later original-live-source checks
were not reached and cannot be supplied by sidecars. The registered fresh
receiving passes its own complete controls; it is not a successful rerun of
that producer. No search is repeated. New private resources are owned under
`.molsyssuite/e1-rigid-continuity-20261107`, with #50 custody review 2026-11-14.
The remaining #78 action is bounded acceptance/disposition review of these
records. Whole E1, public delivery, hosted gates and the E4 hold stay separate.

## Next work, by owner

| Work | Next meaningful action | Owner / limits |
| --- | --- | --- |
| E4 structured consumer/addon admission | Next independent admission: follow the [source-reviewed public recipe](validation/e4_saved_analysis_admission_2026-11-07.md) to receive projection/atom/frame axes before a consumer API; preserve original coverage, methods, units and provenance. | [#80](pending_proposals/receive_docking_interaction_analysis.md). No hidden recalculation or automatic restart of the local hold; saved-analysis consumer receiving and whole E4 remain partial. |
| E1 representative rescoring | Preserve the resolved bounded same-state contract and its original successful/failed evidence; E3 remains provider-blocked while E4 saved-analysis admission can progress independently. | [#78 archived](archive/qualify_same_state_rescoring.md). Whole E1, provider-wide #599/#447 and public delivery remain separate; preserve strict ranking and original producers. |
| E2 distinct-ligand study | Preserve the accepted P59/P69 rigid25 joint-domain source/preparation/native/persistence records: success/refusal/success, 3+2 poses, five native columns, own references and the separate empirical decision. No repeat search or new runtime framework is needed. | [#81 resolved](archive/qualify_small_ligand_collection.md). Other E2 profiles, screening effectiveness, public delivery and #73 remain separate; strict same-state ranking is unchanged. |
| E3 comparison/clustering | Blocked: receive the supported provider N×N/clustering composition/tools without reducing the complete #79 contract. P59 population/reference candidates are not new analysis evidence. | [#79](archive/qualify_pose_comparison_and_clustering.md), MolSysMT [#604](https://github.com/uibcdf/molsysmt/issues/604); [static admission review](validation/e3_provider_admission_2026-11-07.md). No local matrix, clustering or matching. |
| Scientific panel | Resolve source/state/environment/template/reconstruction admission before searches. | [Panel admission](validation/scientific_panel_admission_2026-11-04.md) and [environment](validation/scientific_panel_environment_2026-11-04.md) retain #33/#49 and MolSysMT #555–#558. Proposed candidates are not admitted complexes. |
| E5 reproduction | Qualify a whole independent representative workflow to its documented degree. | Full plan #73; existing readers/captures are pieces, not whole E5. |
| Public/platform delivery | Refresh artifacts, qualify the actual compatible public combination and exact staged Conda file/cells. | #30/#47. No source fallback or private-wheel proof substitutes. |
| Live visualization | Schedule/observe actual controls, communication and canvas when the maintainer chooses. | #52/#60. Python/DOM success is separate; #291 notifications are already received in the qualified source/private combination. |

The maintainer's provider-issue authorization permits reporting uncovered
molecular needs in MolSysMT, not implementing them in BindingMT. Other deferred
cross-component work and live observation do not resume automatically.

### Last unfinished E4 investigation

**Correction — 2026-11-07:** the earlier 2,029-atom analysis / 2,024-atom scene
statement conflated the prepared PDBQT receptor with the analyzed carrier.
The original [normal association](validation/data/3ptb_interactions_hosted_5952053/normal/interactions/association.json.gz)
and [pm/fs association](validation/data/3ptb_interactions_hosted_5952053/pm_fs/interactions/association.json.gz)
record ligand indices 3220 through 3237 for both retained/translated analyses.
The [original notebook](validation/installed_3ptb_interactions.ipynb) selects
`preparation['receptor_h']` and merges that receptor with the complete ligand;
its protein/BEN selections are disjoint and exhaustive. The carrier has 3,238
atoms: the 3,220-atom hydrogenated receptor plus 18 ligand atoms. Its ligand
retains thirteen original pose atoms and adds five nonpolar H. The preparation receipt's 2,011-atom receptor is the prepared/PDBQT
representation, not this analysis carrier. The earlier 2,029/2,024 inference is
withdrawn; no atom count or mapping for a current docking/viewer scene is admitted
here. Original associations and provider files remain unchanged.

The saved analysis covers one structure; the original docking result has five
poses. Counts, labels or `assume_aligned=True` cannot authenticate or repair the
source/scene atom and frame axes. Admit the actual projection and coverage
through the [source-reviewed recipe](validation/e4_saved_analysis_admission_2026-11-07.md)
before consumer integration; that review does not execute or accept the mapping.

At the qualified Viewer source, public independent interaction loading
extracts/reorders source axes but does **not** embed a subsystem into a larger
target. See the [actual load contract](https://github.com/uibcdf/molsysviewer/blob/78ede79e2e345593db5bfe80d246d3f6c70bd005/molsysviewer/interactions.py).
MolSysMT already offers extraction/remapping and structure append with old
observation/coverage preservation; its [native controls](https://github.com/uibcdf/molsysmt/blob/00abb958fb93649131d5ce5fe5e12e90cf4900e9/tests/native/test_molsys_interactions.py)
are a source-inspected candidate composition. This particular addon composition
has **not** been executed/accepted. No new binding API was selected or implemented.
Confirm supported provider contracts and actual retained/lost participants and
unevaluated frames before any scene integration. Never duplicate one pose's
analysis across five different poses or add an index/geometry repair here.

## Evidence that does not arrive with Git

A fresh clone contains maintained guidance, source, frozen test support,
prescriptions and committed scientific records. E4 includes thirty exact exports
and eight provider H5MSM models with original/compressed digests. Those can be
transport-decompressed and read through the recorded compatible MolSysMT tools.

Git does **not** contain every scientific prefix, private wheel, original Actions
ZIP, ignored launcher/log or package cache. `.molsyssuite/`, `.molsyssuite-tools/`,
venvs and frontend `node_modules/` are ignored. Historical `/tmp` or old machine
paths in receipts identify past custody; they are not portable setup requirements.

Before retiring the original machine, review existing #50 custody and protect
unique required artifacts. The narrow recent set includes:

| Artifact | Identity / custody |
| --- | --- |
| First E4 hosted original ZIP | `bindingmt-e4-42203647830-1.zip`; SHA-256 `e4f12b46f1255141cefe621f9959c54c7432cb68ced49849ac35dddaed9a6700`. Failure and selected exports are in Git. |
| Successful E4 hosted original ZIP | `bindingmt-e4-42206087852-1.zip`; SHA-256 `67af4078fd942b6c7cef1aadd61f5c2318f2ba4cef4c9439b2e9c9447959c690`. Full pip inspection, preparation bulk outputs and private wheel remain in this ZIP. |
| Successful E4 consumer wheel | `bindingmt-0.0.0+293.g5952053-py3-none-any.whl`; SHA-256 `d5038470712a4c1203088b28f973be5466e95aca2781a4288bc02606c84ab88b`, also within that ZIP. |
| Fixed private 0.1.0 populations | Follow [the dossier](releases/0.1.0.md) and its manifests. There are separate archive populations: preserve actual files/hashes and their distinct closures, not one invented universal lock. |
| Older private qualification resources | Follow the existing [#50 inventory/dispositions](pending_proposals/review_temporary_resources.md) and linked manifests. They are not automatically included in the recent E4 set. |

Custody review: **2026-11-13**. Recent Actions artifacts expire **2026-11-20**.
Review/download and independently verify before expiry; after expiry, use
verified retained originals, not replacement bytes manufactured from a rebuild.
Copy the required archives/unique records to the new machine or an agreed retained
location and compare SHA-256 there before declaring transfer complete.
Do not publish local paths, credentials or unrelated project material.

Do not copy a Conda/venv prefix as the installation strategy. Recreate environments
from recipes/explicit records and install compatible artifacts for the destination
OS/Python/architecture. A source pin alone does not reproduce a native binary
byte-for-byte. An old native wheel may be incompatible with the new machine.
SDK/tool clones are reconstructible from their published revisions; unique
scientific artifacts/receipts require explicit custody.

No artifact transfer or destination installation is claimed by this document.
The original machine must retain the required originals until the receiver
verifies them. Do not purge shared environments or other projects.

## Resume checklist on the new machine

1. Clone/fetch the same repository, verify its full commit/status and read this
   guide. Distinguish the code/scientific producers above from later doc commits.
2. Verify required retained artifacts against their manifests; identify missing
   materials explicitly. Check for any still-live **specific** remote run before
   repeating it; expired observation time is not a stopped process.
3. Build/select the admitted 3.14 development environment and correct provider
   context using [DEVELOPMENT.md](DEVELOPMENT.md). Verify versions, origins,
   dependency closure and clean SDK provenance.
4. Run applicable lightweight checks. Do not replay old molecular notebooks,
   searches or the full native suite as a machine-change smoke test.
5. Choose an accepted task with its owner and refresh related issue/provider
   state. The table is a dated handoff, not a promise that providers remain blocked.
6. Before any scientific work, review the old local E4 hold and register fresh
   source/artifact/input identities, resources, population and failure policy.
   Moving machines does not itself authorize an automatic restart.
7. Keep public/visual/release claims within actual evidence. A new package/release
   eventually requires its version-specific MolSysSuite notice; none is created here.
