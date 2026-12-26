# BindingMT 0.5.0 integration review, 26 December 2026

[BindingMT #7](https://git.uibcdf.org/MolI/bindingmt/issues/7) ·
[Dependency composition](https://git.uibcdf.org/MolI/bindingmt/issues/45) ·
[Plan](../releases/0.5.0_plan.md) · [Previous qualification](2026-12-14_candidate_review.md)

## What to resume

| Question | Owner and evidence | Next decision |
| --- | --- | --- |
| Can a second installation reopen the studies? | BindingMT [candidate checks](../validation/data/candidate_2026-12-26/README.md) passed, including reordered 3PTB in a second installation. | Review the exact tag target with the desktop host and decide which inherited evidence needs fresh receiving. |
| Can we release the solute? | [BindingMT #67](https://git.uibcdf.org/MolI/bindingmt/issues/67) found two [budget stops](../validation/data/free_energy_solvent_2026-12-26/README.md#results-and-decision). Neither converged. | Keep dynamics on hold. Budget a longer paired test with the original starting models. |
| Can reordering rescue missed poses? | [BindingMT #8](https://git.uibcdf.org/MolI/bindingmt/issues/8) found [seven absences and zero later-only recoveries](../validation/data/panel_diagnostics_2026-12-26/README.md#results-on-the-frozen-panel). | Review the interrupted [7U2Z control](https://git.uibcdf.org/MolI/bindingmt/issues/100) before a new search. Both observed references triggered the overlap screen. |

## Candidate boundary

The initial source is [dca11bff](https://git.uibcdf.org/MolI/bindingmt/commit/dca11bff9a6b4452d77019822ef36ea26c731f27)
on private `main`. Its runtime tree is `5f29584957ad9bd1cf8b1a2a93ea9446e4b5da33`
and the viewer add-on tree is `fcfb2ecec80069e1d9fa455f6069a82aa847ae8a`.
The changes since `7aecab7d` include the grouped MM/GBSA queries,
the [Foldseek-Interface reader](../validation/data/interface_search_2026-12-15/README.md)
and the [View migration](2026-12-25_view.md). The development version
`0.4.0+106.gdca11bff` follows the existing tag history.

Use the [Core map](../CORE_MVP_STATUS.md#all-35-core-criteria) and
[original acceptance record](../releases/0.5.0_candidate.md#core-evidence)
for the individual identifiers and first producers. This review keeps
each original experiment at its recorded revision. New development
checks and research recipes have their own source identities.

## 181L conversion evidence

The first run caught a stale expectation in
`tests/test_problem.py::test_selected_input_roundtrip_records_provenance`.
The 181L file declares both directions of the benzene edges. Since
[MolSysMT 3cfd7ca4b](https://git.uibcdf.org/MolI/molsysmt/commit/3cfd7ca4b)
an exact reverse alone produces no bond-order warning. The provider
reported `equivalent` and the test expected `lossy`. This says nothing
about whether the PDB establishes the ligand's chemical bond orders.

BindingMT now compares the full serialized conversion summary against
the public MolSysMT report, including issue reasons and audited scopes,
and checks it again after reconstruction. A separate two-carbon PDB
repeats the same target in one direction. The new
`test_repeated_pdb_neighbor_preserves_bond_order_warning` requires
a lossy outcome with the chemical-state adapter limitation for bond
order. The runtime, frozen 181L file and historical fixtures are unchanged.

The complete Linux source run at `dca11bff` returned **4,464 passed,
one failed and 26 skipped**. All 14 problem tests passed after the
correction. The preflight, CI composition, panel diagnostics and
reporting selection passed all 25 tests, including a two-carbon
distance control under an angstrom session. Its first run had one
test harness error from calling `tolist()` on a list. Removing the
redundant conversion preserved the original selection.

## Integrated source and wheels

[3611a93c](https://git.uibcdf.org/MolI/bindingmt/commit/3611a93c32a621d0b0f1f2c7cb34d516d4687be7)
keeps both runtime trees above and adds the provenance regression,
preflight profiles and receiving recipes. On Ixtlilton, Linux x86_64
and Python 3.14.10, the full source selection passed with **4,466
passed, 26 skipped, zero failures and zero errors**. JUnit and the
integrity-checked Pytest Receptor streams agree for all 4,492 cases
and for the earlier attempt. The 59 H5BDM, 51 MM/GBSA, 27 interface
search and 14 problem tests all passed. The missing [TopoMT #73](https://git.uibcdf.org/MolI/topomt/issues/73)
and [PharmacophoreMT #86](https://git.uibcdf.org/MolI/pharmacophoremt/issues/86)
inputs account for 15 and 11 skips respectively. The 43 warnings
cover dropped structural attributes, unused mechanical parameters,
legacy bond inference and deprecations. Optional beartype and the
OpenCASTP viewer add-on were unavailable in the isolated run.

The candidate preflight was identical before and after the suite.
Both profiles passed with the [specified dependencies](../validation/data/candidate_2026-12-26/README.md#source-composition).
The offline build and independent target installation verified the
following package files byte for byte against the wheels and sources.
BindingMT has 115 tracked runtime files and the generated version
module. Test support remains outside the runtime.

| Package and development version | Files | Wheel SHA-256 |
| --- | ---: | --- |
| BindingMT `0.4.0+107.g3611a93c` | 116 | `87e8b0ff5b766fbcec33863de650a4a59d28cfcb17eaedca07ec2937845a7bbd` |
| MolSysViewer `0.26.0+271.ga35d909f` | 741 | `7047e7148ce0ad9d57388ebfa7d90d35577cdf07314538fcac6540f4eb798bee` |

## What this candidate verifies

[BindingMT #7](https://git.uibcdf.org/MolI/bindingmt/issues/7) owns the
candidate. For each identifier, the [original record](../releases/0.5.0_candidate.md#core-evidence)
links the producer and case owner. Inherit the earlier tests and native
observations there. The table identifies the checks added on the installed
pair above. The [local receipt](../validation/data/candidate_2026-12-26/README.md#rebuild-the-local-installation)
keeps the machine-readable reports under `received/`.

| Criteria or case | Evidence on this pair and remaining scope |
| --- | --- |
| C0.1–11 and C5.1–6 | Import paths and package bytes matched. The installed H5BDM selection passed 18 checks including incompatible versions and profiles, incorrect pose mappings and contradictory saved associations. The 719 support files were staged outside the wheels. |
| C1.1–4, C2.1–5 and C3.1–3 | Verified the [0.4.0 panel](../releases/0.4.0.md) manifest with 285 entries. Relocated rows 0 and 12 preserved result bytes and maps. Repeating the registered 2 Å evaluation changed only the reader versions. Original search domains and native scores keep their producers. |
| C4.1–3 and C6.1–3 | Checked saved poses, interactions and frame restoration through Python. Inherit the domain rendering, fixed-camera and desktop evidence. |
| [E1, E2 and E3](../releases/0.5.0_candidate.md#extended-and-comparative-workflows) | Inherit the rigid13 scores, 5X72 collection including the refusal, and P59 geometry and clustering receipts. These installed experiments were not repeated. |
| [E4](../validation/e4_qt_final_walkthrough.md#integrated-sabueso-replay) | Both 3PTB files selected `pose_1` on frame 0 at positions 1 and 4. Filtering hid two hydrophobic segments and kept three hydrogen bonds. Stored observations survived cleanup. Each of six selections reopened in a fresh View with two panel mounts each time. Qt and Chromium remain on their original revisions. |
| [E5](../validation/data/e5_candidate_replay_2026-12-04/README.md) | Verified 1IEP reference and control bytes, maps, 40 positions including 37 heavy atoms, and 1 + 3 poses. Strict replay rejected a different source fingerprint before Vina. The independent native E5 replay stays with its producer. |
| [181L](../validation/data/site_ensemble_181l/docking_comparison_2026-12-03/README.md) | With Vina imports blocked, 28 jobs, 70 poses, four entries and the recomputed summary matched apart from reader version. The four entries have 1 + 1 + 3 + 4 mapped poses. The two benzene entries each retained 15 hydrophobic observations and zero hydrogen bonds on frame 0. |
| [Experimental MM/GBSA](../validation/data/free_energy_lysozyme_relaxation_2026-12-02/README.md#bindingmt-live-endpoint) | On frames 3, 0, 2 and 1 in state 0 the largest absolute error across 36 Reference terms was 1.78 × 10⁻¹⁵ kJ/mol against 10⁻⁶. Signed differences from archived CUDA double were within 0.000181 kJ/mol against 0.01. Both invalid partners failed before Context creation. Rehashing failed inheritance still failed. A new reader opened the result with OpenMM, ParmEd and Vina blocked. |
| [Experimental interface search](../validation/data/interface_search_2026-12-15/README.md) | Replayed 310 comparisons and 210 assignments from verified saved reports. No live Foldseek search. |

A second scratch installation recreated the default source preflight
apart from paths and opened reordered 3PTB from the installed wheels.
It selected the original first-ranked pose at position 4 and frame 0.
The full suite and receiving table above ran in the first installation.
After transfer the second installation repeated all six View selections
and the 18 H5BDM checks. Its `views.json` matched byte for byte
(`d549bd62081afaab27e7695d58d5d12d32cbb508cd07e054381fca99c1026a2e`).

## Evidence and custody

Use the three [shared receipts](../shared_development_data.md#data-locations).
Each guide gives the exact manifest hash and offline checks. All three
directories passed size, SHA-256 and group access checks on the two
Ixtlilton mount paths. Reopening them also verified both suite event
streams, recipe hashes, both solvent journals and the saved panel
summary. The shared records retain the initial failure, dry-report
admission stop and interrupted panel attempt. The frozen panel and
the original solvent models remain the inputs.

The [site turn](https://git.uibcdf.org/MolI/MolI-Infraestructura/issues/1)
used sequential transient units on CPU 13, nice 10, 100% CPU quota,
one native worker, 128 tasks, 10/12 GiB memory thresholds, zero
swap allowance and no GPU. The monitored reserve was 16 GiB.
The corrected full unit took 1,190.42 seconds. The highest sampled
unit usage through the scientific review was 2,058.1 MiB and minimum
system availability was 48.76 GiB. Only the initial panel wall timer
interrupted a running calculation. The full panel rerun completed.

Ruff lint and formatting passed for 473 files. The guide indexes and
resource checks passed. The workspace and a fresh export of
`3611a93c` agreed on 95 required paths and 719 installed-test support
files. BindingMT owns the three retained receipts. Review the candidate
at target selection, the two geometries before the next relaxation and
the panel before extending the comparison. The disposable environments
and caches are unnecessary for these readbacks.

## Release boundary

A private tag, hosted CI, the release platform and Python matrix and
public installation are separate decisions. Conda publication remains
[deferred](https://git.uibcdf.org/MolI/bindingmt/issues/66). Retain
the earlier Qt and Chromium walkthroughs at their original viewer and
host versions. Use the [planned Sabueso review](../releases/0.5.0_plan.md#6-verify-portability-and-finish-the-candidate)
on the chosen target to check visible restoration and filtering. The
development pair alone cannot establish the minimum viewer dependency.
