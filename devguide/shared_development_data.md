# Shared development data on Ixtlilton

Store reusable development artifacts managed outside Git here so another
authorized checkout can use the same verified files.

Use `/fast_data_2/MolI/bindingmt/local_data/` from any BindingMT checkout
on Ixtlilton. `/storage/ssd-work/MolI/bindingmt/local_data/` is a second
mount path to the same data. Access is through `moli-users`. Check that the
account and mount used by the consuming process can read the file.
[Laboratory site profile](https://git.uibcdf.org/MolI/MolI-git/src/branch/main/devguide/entornos/uibcdf/README.md#datos-de-desarrollo-compartidos) ·
[Mount and permissions](https://git.uibcdf.org/MolI/MolI-Infraestructura/issues/2).

## Data locations

Paths below start at `local_data/`.

| Data | Relative path |
| --- | --- |
| [Private clone custody](checkpoints/2027-01-01_clone_custody.md) preserves the historical task tree, migration archive, editable metadata and recoverable stash bundle. BindingMT reviews it at the next environment or borrower change. | `clone-custody-20270101/SHA256SUMS` (`148e5649b9507c7a44a0d81b60b0c067ef6dcdd279d45d8a692277f842db9fd3`) |
| [Paused water transfer](checkpoints/2027-01-01_water_transfer.md#evidence-and-custody) includes the broader 7U2Z box, native 1IEP inputs, preparation logs and parked drafts. BindingMT retains the 21 files through the next transfer run or provider review. | `water-transfer-checkpoint-20270101/SHA256SUMS` (`60628742b82714aaca8c2a3fe0d8a4827e771abe167e83582ac87b495b6138dc`) |
| [Receptor-defined water regions](validation/data/pocket_water_2027-01-01/README.md#reopen-and-verify) include six probe captures, three 7U2Z ligand captures, region declarations, replays and test traces. BindingMT retains the 51 files through the next water protocol or provider review. | `pocket-water-20270101/SHA256SUMS` (`9c69f6c4661dc70b3498d5dbe0cfa309bb29a302f92d0a068427638771f3b15a`) |
| [Paired water controls](validation/data/water_methods_2026-12-31/README.md#local-replay) include 12 captures, the chosen site, validated reports and execution records. BindingMT retains the 63 files through the next independent water protocol or provider change. | `water-methods-20261231/SHA256SUMS` (`a50c46f40e8ad9794ee43077d89e90120a28f0e85f362d41874c661189820a49`) |
| [RMSD exchange](validation/data/panel_outcomes_2026-12-31/README.md#receipt-and-replay) contains only `outcomes.json` with ranks, IDs, statuses and RMSDs. Retain with the search export and original maps through the next panel or custody review. | `blind-outcomes-20261231/SHA256SUMS` (`74e619dae3907240be0216db8e22a1402c2b7ab1036874a5d2b01cf2445b2c77`) |
| [Dry Vina handoff](validation/data/independent_panel_2026-12-31/README.md#blind-handoff) has only the search file and checksum for PharmacophoreMT. Retain with the reconciled RMSD exchange. | `blind-searches-20261231/SHA256SUMS` (`5f09db19ba9d7d4971613d7f994c4a85ca7f8351fb458866eba544cf84899a85`) |
| [Producer custody](validation/data/independent_panel_2026-12-31/README.md#producer-replay) covers 102 files including private maps, models, nine raw captures and local checks. BindingMT retains producer-only access after reconciliation. Review at the next panel or custody change. | `independent-panel-20261231/SHA256SUMS` (`cd15a10949ba9ad0c72a615edfb5f85555f5303653d8466e9f22aecd59cc4da5`) |
| [Paired galectin repeat](validation/data/independent_panel_2026-12-31/README.md#paired-start) has the index selection and both endpoints. BindingMT and PharmacophoreMT should review it before another start or inventory study. | `isobutyl-start-20261231/SHA256SUMS` (`b728e300020c7ef2153db569fd60f117fe6fddff954975c9bd99a8a0b2297623`) |
| [Follow-up and source validation](validation/data/docking_followup_2026-12-31/README.md#local-evidence-and-review) includes the two full runs, repeated 3K97 reader, historical choices, synthetic receiving control, chemistry inventory and galectin traces. BindingMT retains 119 files for the next provider or protocol review and independent readback. Keep the reference data with the producer. | `docking-followup-20261231/SHA256SUMS` (`c94ab50df9fc0ee21c8e58dbc3169c2221c9e274532fdbc82649a50ab82e6023`) |
| [Docking with water and mapped cores](validation/data/docking_workflows_2026-12-31/README.md#replay-on-ixtlilton) includes four probe settings, 24 local refinements, eight longer checks, the source panel, 7LA9 and 3PTB controls, and test records. BindingMT retains the 193 files through PharmacophoreMT readback and the next protocol or provider review. | `docking-workflows-20261231/SHA256SUMS` (`74a8e9acb4860fb87fe1a7ee63c488bc26b890fec5879c1079c25078872b1e6c`) |
| [Independent AD4 site geometry](validation/data/water_screen_2026-12-31/README.md#replay-on-ixtlilton) includes four reports, the seven-model summary, focused tests and replay scripts. BindingMT retains these and the three source archives through the next paired water comparison or processor change. | `water-screen-20261231/SHA256SUMS` (`7bfb582e64b247cc262e6e90586279a1734ba89f684fa6caacde923f520d6d0c`) |
| [Independent 1IEP transfer](validation/data/iep_transfer_2026-12-29/README.md#replay-on-ixtlilton) includes six captures, frozen inputs, verified native reader, water reports and focused checks. BindingMT retains this and the previous controls through the next independent panel or processor change. | `iep-transfer-20261229/SHA256SUMS` (`e8f89d12c32145423cc969fee4ea6423e3f3258242f331575854d6c0be4c738c`) |
| [AD4 water classifications](validation/data/water_sites_2026-12-29/README.md#replay-on-ixtlilton) include the detached 1UW6 report, scripts and 1,065-test regression. BindingMT retains these, the two captured AD4 results and upstream inputs through the first independent pocket test or processor change. | `water-sites-20261229/SHA256SUMS` (`d02e2e3c0585ca5019433675e1540c42942623fce4fa1c46e7f7fa0eed0e14a4`) |
| [BindingMT AD4 replay](validation/data/ad4_adapter_2026-12-29/README.md#replay-on-ixtlilton) holds both 1UW6 results with raw poses, site maps, captures and the 1,037-test regression. BindingMT retains the inputs and results through site classification or the next independent pocket. | `ad4-adapter-20261229/SHA256SUMS` (`b0f7fdd49c9b810b3c979b79bf1933963e6511459200efc9a98ce445a2a2ea2e`) |
| [NCT fixed scoring and reranking](validation/data/nct_2026-12-28/ranking.md#replay-on-ixtlilton) contains 46 evaluations, projection reports, inputs, replay scripts and the 937-test regression. BindingMT rechecked the archive during AD4 integration and retains the scores through the next independent pocket. | `ranking-20261228/SHA256SUMS` (`df163ecff9afc8ae5b0a841acf11f8212707163d1be5fe686c517dcf379e65d0`) |
| [NCT A/1208 paired redocking](validation/data/nct_2026-12-28/README.md#replay-on-ixtlilton) contains two search budgets, pm/fs remeasurements and the 752-test regression. BindingMT reused the raw files in the AD4 adapter and retains them through the site classification check. | `nct-20261228/SHA256SUMS` (`3dbfbd230d5311741fa13851abf2897a99de84d4f85025f49898b87679985280`) |
| [Independent reception of hydrated PDBQT](validation/data/water_probes_2026-12-28/README.md#repeat-the-provider-check) includes the isolated staging commands, Recorda journals and test evidence for MolSysMT `1e838a157`. BindingMT verified and reused these during integration and retains them through the site classification check. | `hydrated-reader-20261228/SHA256SUMS` (`f635fc55ec75e5bb9aae286631189ef185318a7949611f372e61ff0cc0e01c47`) |
| [Probe positions, crystal references and paired AD4 control](validation/data/water_probes_2026-12-28/README.md#replay-locally) includes the RCSB files, dry ligand and poses, expanded searches, scripts and local checks. BindingMT reviews all three water archives at the next independent site evaluation and external AD4 integration. | `water-probes-20261228/SHA256SUMS` (`b20553934f0bcf7007b4c7e3da3a5a186e37a77dc3f774d44ab1c17492fd8178`) |
| [External AD4 maps and the single-water probe](validation/data/autodock4_maps_2026-12-28/README.md#replay-locally) includes three audited searches, scripts, logs and Pytest Receptor records. Use `7c1524d0` for the original checks. The current replay also uses this archive. | `ad4-maps-20261228/SHA256SUMS` (`16839c6cab9626eecd84142c7d5320a335d905bc4cdb521dd253c8e16d5a0049`) |
| [Paired water comparisons and the external Vina AD4 check](validation/water_docking.md#replay-locally) with 1UW6 example files, license, scripts, original and processed results and Pytest Receptor records. Use `d5b9d4c9` for the original checks. BindingMT verified the maps and retains these files through site evaluation and generated-site integration. | `water-docking-20261228/SHA256SUMS` (`77623262129b95a66ae1b9b0ab18a40d7d20e761270a9016289a91afda7466a8`) |
| [Fixed waters in rigid receptors](validation/data/fixed_waters_2026-12-28/README.md#replay) includes the H/556 PDBQT, replay scripts and local checks. Use `147e5481` for the original source checks. Reviewed at the paired comparison. BindingMT retains this folder through the next 7U2Z water-selection test. | `fixed-waters-20261228/SHA256SUMS` (`404cb5515f4f092f658772fa20ba6c2442da8be6a11959d043f116fc8c7fd581`) |
| [7LA9 solvent oxygens and Tyr97](validation/data/openplbind_7la9_solvent_2026-12-28/README.md#replay-offline) with nine indexed and fifteen follow-up interface records. The two small summaries are in Git. Use the original 7LA9 mmCIF and records below. BindingMT reviews the evidence at the next solvent decision. | `openplbind-7la9-solvent-20261228/SHA256SUMS` (`61240fbd524276226519e05a1da0b688d2af4c3800c24fb898ea5fffe6334c71`) |
| [7LA9 Leu164 shifts](validation/data/openplbind_7la9_leu164_2026-12-27/README.md#replay-offline) with six derived assemblies, 30 single-axis trials and original E occupancies and B factors in `comparison.json`. Use the [resource correction](validation/data/openplbind_7la9_leu164_2026-12-27/README.md#resource-correction-on-27-december) for this and the next row. BindingMT reviews both at the next receptor decision. | `openplbind-7la9-leu164-20261227/SHA256SUMS` (`6db35b88bd8a108bc21bf97fda601d14b9f09dce69048c93abfa175a61ab1078`) |
| [Neutral XR7 model and 7LA9 receptor controls](validation/data/openplbind_xr7_model_2026-12-27/README.md#replay-offline) with database records, two ligand and six assembly H5MSM files, correspondence maps and steric witnesses. Keep through the next receptor decision. | `openplbind-xr7-model-20261227/SHA256SUMS` (`d014f98455ae89d5ebda0726fe3305a6ede43bf10a79641ae4a6e6dc954bbd53`) |
| [XR7 chemistry and L7C replay](validation/data/openplbind_chemical_references_2026-12-27/README.md#replay-offline) with XR7 CCD, 7LA9 receptor maps and L7C comparison results. Use the original 7LA9 and 7U2Z inputs alongside this receipt. The later [diagnostic rows](validation/data/openplbind_chemical_references_2026-12-27/aromaticity.json) are in Git. BindingMT reviews at the next chemical-state decision. | `openplbind-chemical-references-20261227/SHA256SUMS` (`a45387ec935b57243ecd92ce8812614abe5666d092e1364dcfe5cf9bfdd0d5d9`) |
| [7LA9 dimer](validation/data/openplbind_7la9_2026-12-27/README.md#replay-offline) with the mmCIF, atom correspondence, seven interfaces, footprint, site and solvent distances. Includes the [separate 7QC5 provider check](validation/data/openplbind_7qc5_2026-12-27/README.md#provider-confirmation). BindingMT reviews both before preparation or at the next reference review. | `openplbind-7la9-20261227/SHA256SUMS` (`0c2e93994a6ac2a979065d3167b8e29e3385a68ae05736521fb0b45a58e77887`) |
| [7QC5 tetramer](validation/data/openplbind_7qc5_2026-12-27/README.md#replay-offline) with the original mmCIF, November inventory, four placements, public records and provider reproduction. Keep `previous.json` available for 7LA9. BindingMT reviews both directories together. | `openplbind-7qc5-20261227/SHA256SUMS` (`c35decfec98c50efaf29ca8ecab236de09d022e97536a9bda00a3e7293ba9d41`) |
| [1SUX site rules](validation/data/site_1sux_rules_2026-12-27/README.md#repeat-locally) and [7U2Z first poses](validation/data/openplbind_7u2z_contacts_2026-12-27/README.md#reproduce-the-measurements) with all three reports, unit checks and input comparison. BindingMT retains these through the next independent reference review. | `site-contact-reviews-20261227/SHA256SUMS` (`17ffb49bee7973f984ef3a3ed53b37c6fb5755b76fae89bd186590a6c6dad5a6`) |
| [1SUX site comparison](validation/data/site_1sux_2026-12-27/README.md#replay-and-remeasure) with saved annotations, region projections and contact profiles. Reuse the Sabueso originals and the MolSysMT PDB. | `site-1sux-20261227/SHA256SUMS` |
| [7U2Z paired searches](validation/data/openplbind_7u2z_pairs_2026-12-27/README.md#replay-without-docking) with the echo, eight calls, 34 poses and detached reports. Keep with the shell and December 26 controls for the contact review. | `openplbind-7u2z-pairs-20261227/SHA256SUMS` |
| [7U2Z receptor and map controls](validation/data/openplbind_7u2z_shell_2026-12-27/README.md#repeat-locally), including the mapped three-water PDBQT, software origins, readback and grid comparisons. Retain both with the December 26 controls for the paired comparison. | `openplbind-7u2z-shell-20261227/SHA256SUMS` and `openplbind-7u2z-maps-20261227/SHA256SUMS` |
| [Saved 7U2Z pose analysis](validation/data/openplbind_7u2z_review_2026-12-27/README.md#reproduce-the-measurements) with per-atom displacements, water overlays and local software identities. Keep with the December 26 controls and results. | `openplbind-7u2z-review-20261227/SHA256SUMS` |
| [Isolated 0.5.0 installation](validation/data/installation_2026-12-27/README.md#verify-offline) with the Linux cache inventory, provider metadata, scripts, CI comparison and focused runs. | `installation-0.5.0-20261227/SHA256SUMS` |
| [Private source tag 0.5.0](validation/data/source_0_5_0_2026-12-27/README.md) with the installed wheel, full suite, provider pins, saved studies and viewer checks. | `source-0.5.0-e4bba9a4/SHA256SUMS` |
| [Foldseek local controls and reference extractions](validation/data/interface_search_2026-12-27/README.md#repeat-the-controls) with eight BCIFs, ten rebuilt assemblies, three queries and native outputs. | `foldseek-interface-local-20261227/SHA256SUMS` |
| [31 query extractions](validation/data/interface_search_2026-12-15/README.md#check-extraction-evidence) derived from the verified TIMs panel. | `foldseek-interface-extraction-20261227/SHA256SUMS` |
| [Private review follow-up](validation/data/candidate_2026-12-27/README.md#verify-the-receipts) with the previously skipped tests, H5BDM controls, saved studies, Reference endpoints and excluded attempts. | `candidate-review-b12b1c07-20261227/SHA256SUMS` |
| [Corrected candidate](validation/data/candidate_2026-12-26/README.md#verify-the-integrated-runs) with the BindingMT wheel, full suite, before and after source checks, Studio trace and installed comparisons. | `source-candidate-b12b1c07-20261226/SHA256SUMS` |
| [Integrated viewer and Studio](validation/data/candidate_2026-12-26/README.md#integrated-viewer-and-studio) with the earlier BindingMT wheel, both notebook attempts, direct Studio transition, Qt checks and regression. | `viewer-integrated-8e7f336a-20261226/SHA256SUMS` |
| [Projected L99A starts](validation/data/free_energy_solvent_2026-12-26/README.md#verify-and-replay-the-starts) with per-crystal reports, restraint checks, negative controls and measured resources. Reuse the December 26 solvent carriers. | `mmgbsa-starts-181l-187l-20261226/SHA256SUMS` |
| [Private viewer wheels](validation/data/candidate_2026-12-26/README.md#private-viewer-wheels), first-display traces, notebook records and the new Sabueso Qt comparison. | `viewer-wheel-3cd17c6d-20261226/SHA256SUMS` |
| [MolSysViewer PR 412 retest](validation/data/candidate_2026-12-26/README.md#viewer-panel-retest) with the source viewer, initial table, interaction form before and after replacement, and regression records. | `viewer-panels-7f5339cf-20261226/SHA256SUMS` |
| [Installed JupyterLab review](validation/data/candidate_2026-12-26/README.md#verify-the-notebook-evidence) including captures, browser and kernel reports, repeat installation checks and failed attempts. | `candidate-jupyter-3611a93c-20261226/SHA256SUMS` |
| [December 26 results and readback](checkpoints/2026-12-26_candidate_review.md#reopen-the-shared-results) with Qt captures, two converged solvent geometries and the original 7U2Z output and independent receipt. | `candidate-results-3611a93c-20261226/SHA256SUMS` |
| [December 26 follow-up controls](checkpoints/2026-12-26_candidate_review.md#follow-up-controls) with archived Qt comparisons, checked 7U2Z inputs and solvent replay diagnostics. | `candidate-controls-3611a93c-20261226/SHA256SUMS` |
| [Integrated 0.5.0 development candidate](validation/data/candidate_2026-12-26/README.md#rebuild-the-local-installation) with two wheels, offline extras, source and installed checks and environment recipes. | `source-candidate-3611a93c-20261226/SHA256SUMS` |
| [L99A convergence and constraint checks](validation/data/free_energy_solvent_2026-12-26/README.md#receiving-the-convergence-test) with two diagnostic geometries, maps, optimizer histories, journals and projections. | `mmgbsa-convergence-181l-187l-20261226/SHA256SUMS` |
| [Saved-panel diagnosis](validation/data/panel_diagnostics_2026-12-26/README.md#reproduction) with all 24 observed controls and 91 pose reports. Reuse the original 0.4.0 inputs. | `panel-diagnostics-20261226/SHA256SUMS` |
| [Original 0.4.0 panel producer commits](#recovering-the-040-panel-producers) with the commit list and receipt hashes. | `panel-0.4.0-producer-history-20261226/SHA256SUMS` |
| [One-iteration solvent checks](validation/data/free_energy_solvent_2026-12-26/README.md#replay-on-ixtlilton) with both reports, Recorda journals and run metadata. | `mmgbsa-solvent-181l-187l-20261226/SHA256SUMS` |
| [Initial periodic L99A controls](validation/data/free_energy_solvated_2026-12-15/README.md#replay-on-ixtlilton) with construction, verification, Recorda journals and negative map controls. Reuse the terminal and observed inputs below. | `mmgbsa-solvated-181l-187l-20261215/SHA256SUMS` |
| [Local Foldseek-Interface replay](validation/data/interface_search_2026-12-15/README.md#replay-on-ixtlilton) with paired native reports, input metadata, TIMs comparison table and provenance. | `foldseek-interface-replay-20261215/SHA256SUMS` |
| [L99A static controls](validation/data/free_energy_static_2026-12-15/README.md#replay-on-ixtlilton) with all-atom relaxations, AMBER coordinates and matched single-point reports. Use both input receipts below. | `mmgbsa-static-181l-187l-20261215/SHA256SUMS` |
| [Terminal controls](validation/data/free_energy_tail_2026-12-14/README.md#replay-on-ixtlilton) with modeled 164-residue parents and four H-only relaxations. Requires the observed controls below. | `mmgbsa-terminal-controls-20261214/SHA256SUMS` |
| [181L and 187L charged observed chains](validation/data/free_energy_parents_2026-12-14/README.md#replay-on-ixtlilton) with source maps, dry AMBER models, H5MSM carriers and preparation manifests | `mmgbsa-observed-181l-187l-20261214/SHA256SUMS` |
| [Derived AMBER partners and polar control](validation/data/free_energy_execution_2026-12-14/README.md#receiving-mapped-partners-and-polar-obc2) with the two carrier axes, endpoint and signed contributions | `mmgbsa-partners-f4aec301e-20261214/SHA256SUMS` |
| [MM/GBSA 0.3 replay](validation/data/free_energy_execution_2026-12-14/README.md#pinned-execution-on-ixtlilton) with four Reference/CUDA records, negative controls, five crystal identities and execution logs | `mmgbsa-execution-b4b69e3b-20261214/SHA256SUMS` |
| [MM/GBSA query comparison](validation/data/free_energy_queries_2026-12-14/README.md#replay-and-custody) with individual Reference timings, energies and execution scripts | `mmgbsa-queries-20261214/SHA256SUMS` |
| [MolSysMT per-cell energy coverage](checkpoints/2026-12-14_candidate_review.md#optional-cell-coverage) with the focused provider receipt, counts, scripts and test log | `interface-cell-coverage-75bbb6a46-20261214/SHA256SUMS` |
| [December 14 candidate](checkpoints/2026-12-14_candidate_review.md#evidence-and-custody) with wheel, complete source run, interrupted attempt, installed checks and TcTIM walkthrough | `source-candidate-7aecab7d-20261214/SHA256SUMS` |
| 0.4.0 redocking panel | `redocking-panel-0.4.0-20261201/manifest.json` |
| 0.4.0 redocking review | `redocking-panel-0.4.0-20261201-review/` |
| Retained validation artifacts and migration manifest | `validation-data-2026-12-04/manifest.json` |
| Development handoff suite, wheel, Qt receipts and captures | `pilot-handoff-800f4d21-20261205T152020/SHA256SUMS` |
| Docking Explorer narrow-table comparison in Sabueso Qt | `e4-table-layout-2026-12-05/SHA256SUMS` |
| Frozen 181L four-receptor input ZIP used by the docking recipes | `site-ensemble-181l-0.1/bindingmt-181l-site-ensemble-0.1.zip` |
| Original reordered 3PTB H5BDM used by Sabueso | `validation-data-2026-12-04/saved-results/3ptb-reordered.h5bdm` |
| Original retained-order 3PTB H5BDM | `validation-data-2026-12-04/saved-results/3ptb-retained.h5bdm` |
| Original four-entry 181L comparison H5BDM used by Sabueso | `validation-data-2026-12-04/saved-results/181l-comparison.h5bdm` |
| 181L paired H5BDM | `validation-data-2026-12-04/saved-results/181l-paired.h5bdm` |
| Original HADDOCK3 protein–peptide tutorial ZIP | `validation-data-2026-12-04/haddock3/protein-peptide-tutorial.zip` |
| TIMs monomers and prepared dimers for the invariant-anchor replay | `tims-invariant-anchors-2026-12-11/SHA256SUMS` |
| [TIMs area comparison](checkpoints/2026-12-14_tims_area_matching.md#offline-replay) with additional H5MSM inputs, archived trial tables, area records and separation controls | `tims-area-matching-2026-12-14/SHA256SUMS` |
| [TcTIM orientation study](checkpoints/2026-12-14_tctim_orientations.md#offline-replay) with 16 prepared models, verified energies, paired shape measurements, mapped areas and CSV | `tctim-orientations-2026-12-14/SHA256SUMS` |
| [MalK contraction control](checkpoints/2026-12-14_malk_motion.md#evidence-and-offline-replay) with open, semi-open and closed assemblies, two loads and both copy assignments | `malk-interface-motion-2026-12-14/SHA256SUMS` |
| [S100A6 experimental motion](checkpoints/2026-12-14_s100a6_motion.md#offline-replay) with three original assemblies, maps, modes and signed measurements | `s100a6-interface-motion-2026-12-14/SHA256SUMS` |
| [1TCD mechanical response, 1A4Y and 1A22](checkpoints/2026-12-12_interface_mechanics.md#offline-replay) with original PDB files, ranked observations, exclusions and producer versions | `1tcd-mechanical-response-2026-12-12/SHA256SUMS` |
| [1YCR and 1TCD paired shape controls](checkpoints/2026-12-12_shape_controls.md#retained-evidence-and-offline-checks) with offline comparison and source identities | `shape-controls-2026-12-12/SHA256SUMS` |
| [1TCD orientation, sampling and equal-sphere controls](checkpoints/2026-12-11_burial_sampling.md#retained-evidence) | `1tcd-burial-sensitivity-2026-12-11/SHA256SUMS` |
| [1TCD signed mode and mapped interface series](checkpoints/2026-12-11_interface_ensemble.md#retained-evidence) with the original NPZ and reports at 240 and 960 points | `1tcd-interface-series-2026-12-11/SHA256SUMS` |
| [Original 1TCD, joint motion and displaced partner](checkpoints/2026-12-11_interface_changes.md#retained-report) with full JSON and producer versions | `interface-changes-1tcd-2026-12-11/SHA256SUMS` |
| [TcTIM and 1YCR reference assessment](checkpoints/2026-12-11_reference_interface.md#retained-comparison) with candidate H5MSM, maps and exact DockQ inputs | `reference-interface-2026-12-11/SHA256SUMS` |
| [P52270 through Praxis and Recorda](checkpoints/2026-12-11_reference_interface.md#praxis-receipt) with pinned BindingMT and MolSysMT source versions | `reference-praxis-2026-12-11/SHA256SUMS` |
| [Rigid proposals for E0SA87, A0A1I7VC25 and 1YCR](checkpoints/2026-12-11_rigid_body.md#retained-files) with JSON reports and seven H5MSM copies | `rigid-body-poses-2026-12-11/SHA256SUMS` |

For the P52270 Praxis receipt, verify `SHA256SUMS` against
`3600f450d35c68e64c7175a1ac3d50885ec96b3af65e5b178d68fe5ff3d756f2`.
Run `sha256sum -c SHA256SUMS` in that directory. The full BindingMT report
is `P52270-reference.reference.json`. The sibling `P52270-reference.json`
is the Praxis summary with the digest of that report.

For the rigid proposals generated at `edd72a7c`, verify `SHA256SUMS` against
`a886d9692bea6c38b2e39504bebf296144cf6a96a745691ca88fbea9c8c104dc`
and run `sha256sum -c SHA256SUMS` inside that directory. The ordered
candidate paths for each report are in `manifest.json`.

For the saved HADDOCK3 H5BDM, look up `haddock3-protein-peptide.h5bdm`
in the validation manifest. The manifest also lists the other retained
files, their byte counts and SHA-256 sums, and the checkout-relative legacy
paths. The path under `local_data/` is the manifest key. The 0.4.0 panel
has its own manifest and replay instructions in the
[0.4.0 release record](releases/0.4.0.md).

The 181L ensemble input ZIP has its own `site-ensemble-181l-0.1/manifest.json`.
Its SHA-256 is
`2456d893ee28d083ecd4f9c8959a23e11db3d113a0e4ab078b0f75cc9679795c`.
The [181L preflight and reproduction steps](validation/data/site_ensemble_181l/docking_comparison_2026-12-03/README.md#input-preflight)
use this ZIP together with the versioned crystal inputs. The retained
validation manifest lists `native_runs.zip`, which contains the 28 completed
native job files.

The TIMs manifest SHA-256 is
`19427d7457845f50885fb2e4e379d6d933e869b7d3830b025330e355f69f4ce5`.
It covers the two original ModelCIF inputs received from Praxis and the
three H5MSM members from the TIMs template archive. The
[placement replay](archive/invariant_template_complex_placement.md#invariant-anchor-replay)
uses these five exact files.

From a fresh checkout, check the manifest and the exact original 3PTB file
from the account that will reopen it.

```bash
bindingmt_data=/fast_data_2/MolI/bindingmt/local_data
validation="$bindingmt_data/validation-data-2026-12-04"
printf '%s  %s\n' \
  c7b0de5a1d1c3bc808bad75cdc8f2005e3bfe799ac4d9c57789595507117f85e \
  "$validation/manifest.json" \
  586897f24800862e6a6cfc42b8f9713d25b493b13d0b2b937596be0c8eed257c \
  "$validation/saved-results/3ptb-reordered.h5bdm" | sha256sum --check
```

Pass the verified shared path to the reader or recipe. For example,
`bindingmt.h5bdm.read(path)` opens an original saved study directly.
[MolI-git verification from a clone](https://git.uibcdf.org/MolI/MolI-git/src/branch/main/MOLI_GIT_GUIDE.md#shared-development-data).

## Add reusable data

Check the existing manifests for a matching SHA-256 before publishing a
new copy. Use a named directory for a new study or revision, and record
the producer, relative file paths, sizes and SHA-256 sums. Keep retained
payloads frozen and give changes their own path. Before replacing a local
copy, read the shared file back and compare its size and SHA-256. If a
receipt or local tool still needs the old path, a symlink can preserve
that path in the originating checkout.

Use setgid directories with mode `2770` and group `moli-users`. Use
`umask 0007` when staging files so that collaborative data files can
use mode `0660`. Check permissions on the published paths and verify a
read from the account or mount that will use the data. Use the existing
Git fixtures and installed-test resource manifest for their declared
inputs. Use the [local resource lifecycle](local_development_resources.md)
for task environments, caches and disposable outputs.

## Migration on 2026-12-04

BindingMT verified 616 distinct payloads by size and SHA-256. The migration
reused 237 payloads from the existing 0.4.0 panel and added 379 files
(1,125,614,855 bytes) to the shared store. It replaced 1,160 regular-file
paths in the originating checkout with verified symlinks to the shared payloads.
Those paths represented 4,490,937,704 bytes of local file contents. The
0.4.0 manifest retains its original producer paths.

The installed BindingMT reader at `a127e0db` reopened reordered 3PTB
through both the shared location and a legacy link. It verified all four
named 181L entries from the shared archive. The 0.4.0 panel replay
matched both saved native results and the evaluation fields for rows
`000` and `012`, allowing for the recorded evaluator version.

## Recovering the 0.4.0 panel producers

The published history contains the code, tests and scientific files of
the former local branch. Of 33 paths changed since the common base,
28 matched [7824d2d0](https://git.uibcdf.org/MolI/bindingmt/commit/7824d2d004f8293acece7609937c8c009673bbb1)
byte for byte. The other five were guides with later updates.
Eleven execution records still identify their original `source_checkout`.
BindingMT retains those identities for audits without requiring a local
branch or another full clone.

On 26 December 2026 we restored the incremental bundle into a separate
bare repository populated only from Forgejo's `main` at `feaad50a`.
It had no alternate object store and initially lacked the old tip.
All 16 commit IDs, all 11 source references and the receipt bytes in
both histories matched. `git fsck --full` passed before branch removal.

To inspect a producer, run these commands at the root of a full BindingMT
checkout with current `origin/main`. They create a disposable repository
and read the original branch name from the bundle.

```bash
set -eu
a=/fast_data_2/MolI/bindingmt/local_data/panel-0.4.0-producer-history-20261226
(
    cd "$a"
    echo '421db57314074cb1928d8edf514e46a42a2d776dfe56b7ee6811ec90c95ee774  SHA256SUMS' | sha256sum -c -
    sha256sum -c SHA256SUMS
)
sha256sum --quiet -c "$a/receipts.sha256"
base=d23fea52d3f3622ee4b97a25c8944513a9d314d0
mkdir -p .molsyssuite
repo=$(mktemp -d "$PWD/.molsyssuite/panel-audit.XXXXXXXX")
git init --bare --quiet --initial-branch main "$repo"
git -C "$repo" fetch --no-tags "$PWD" refs/remotes/origin/main:refs/heads/main
git -C "$repo" bundle verify "$a/producers.bundle"
git -C "$repo" fetch --no-tags "$a/producers.bundle" refs/heads/archive/local-main-20261210:refs/heads/evidence
git -C "$repo" rev-list --reverse "$base..evidence" | cmp - "$a/commits.txt"
git -C "$repo" fsck --full --no-progress
git -C "$repo" log --oneline "$base..evidence"
```

Inspect individual files with `git -C "$repo" show <producer>:<path>`.
Remove the disposable repository when finished. BindingMT owns the
shared bundle while these records are retained. Review access and
recoverability at the next historical evidence migration.
