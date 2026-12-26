# Development closeout before the first pilot

The next development phase will start from a real case and a question agreed
with the maintainer. The [worked cases](../../examples/README.md) show which
workflows can already run and where to find reusable inputs, outputs and
scientific limits.

## Checkout and original producer commits

Resume from Forgejo `main` in `MolI_dev@3.14`. On 2026-12-10, Diego's
Ixtlilton checkout was aligned to the published closeout at `bde2939e`.
The editable installation was refreshed from that checkout. BindingMT and
the viewer add-on imported from it, and `pip check` passed.

On 26 December 2026, the [shared incremental Git bundle](../shared_development_data.md#recovering-the-040-panel-producers)
replaced the local branch `archive/local-main-20261210` at `be8858c6`.
It preserves the 16 original commits, including the source revisions
cited by 11 records in the 0.4.0 panel. Resume development on Forgejo
`main`. Only historical producer audits need the bundle.
[Example producer receipt](../validation/data/panel_0.4.0/execution_rows_020_023_2026-12-01.json).

## Completed handoff work

| Work | Evidence and closeout |
| --- | --- |
| Consumer receipt for OpenPLBind v2 | Complete for the three selected entries. BindingMT verified exact structural addresses, source assertions and four refusal cases with the pinned Sabueso reader. [Offline replay](../pending_proposals/qualify_openplbind_references.md#bindingmt-offline-receiving) · [BindingMT #100](https://git.uibcdf.org/MolI/bindingmt/issues/100) |
| Docking Explorer and E4 desktop receiving | The handoff wheel opened and reopened both original 3PTB inputs and all four named 181L entries. The 3PTB keyboard inspector and filter passed, and four negative controls produced their expected refusal. [Qt walkthrough](../validation/e4_qt_final_walkthrough.md#handoff-wheel-replay) · [BindingMT #70](https://git.uibcdf.org/MolI/bindingmt/issues/70) · [BindingMT #76](https://git.uibcdf.org/MolI/bindingmt/issues/76) |
| Integrated source qualification | Source `800f4d21517d0e9ed87e4681c665f50ea308adc9` passed 4,274 tests, with 26 expected skips and zero failures, on Linux x86_64 and Python 3.14.10. All 59 H5BDM tests passed. The local wheel's 103 runtime paths were verified against the installation and source. [Candidate record](../releases/0.5.0_candidate.md) · [BindingMT #7](https://git.uibcdf.org/MolI/bindingmt/issues/7) |
| Reader-facing documentation and data | [Worked cases](../../examples/README.md) distinguish runnable recipes, native benchmarks and software controls. [Shared data](../shared_development_data.md) gives paths and manifests for retained artifacts. |

The 181L ensemble and accessibility handoffs, 1IEP native replay, historical
redocking panel, and received experimental MM/GBSA controls retain their
original checks and limitations. OpenPLBind chemical preparation and reruns,
extensions to MM/GBSA, additional provider workflows, and public delivery
have independent work records. Review those against the pilot's question
before scheduling them. [0.5.0 plan](../releases/0.5.0_plan.md) ·
[Public delivery](https://git.uibcdf.org/MolI/bindingmt/issues/66).

## Exact evidence

The pause uses Forgejo `main`. The closeout documentation follows the
qualified source revision with the same runtime code, tests and package
configuration. The qualification receipts identify the composition for
each test. The 26 suite skips reflect the 11 PharmacophoreMT #86 owner
fixtures and 15 TopoMT #73 owner fixtures.

The wheel is `bindingmt-0.4.0+49.g800f4d21-py3-none-any.whl` with SHA-256
`d970d9aa0c05e17dacc1e5fbb0649d74d64654c293b29cce9ad22d6b7b61597f`.
The installed reader verified all 28 native runs, 70 original poses and
four named entries of the 181L study, then recomputed its comparison.
The source suite used the previously frozen provider profile. The Qt
run used Sabueso `19d9ce72`, Viewer `843b802f` and MolSysMT `0853f211`
with its native extension verified. The first Qt controller reached 128
tasks while keeping three windows alive. A continuation closed each
negative-control window before starting the next. It passed in 2 min 46 s,
with 83 peak tasks and zero swap. Both units exited and their cgroups
were removed.

The archive is `pilot-handoff-800f4d21-20261205T152020/` under BindingMT's
shared `local_data/`. Run `sha256sum --check SHA256SUMS` there. The
`SHA256SUMS` digest is
`422a03c27fb27da1592c4a22a550458ff47ef96f68ad722ab43448407587977f`.
The manifest connects the source, wheel, JUnit/Receptor data, per-case
receipts, captures and initial resource stop. [Shared data guide](../shared_development_data.md#data-locations) ·
[Ixtlilton turn and continuation](https://git.uibcdf.org/MolI/MolI-Infraestructura/issues/1).

## Resume from a real case

1. Agree on a system with a concrete question and the evidence needed to
   answer it. Identify the observed structure and any independent reference
   or assay data.
2. Run the existing public workflow with explicit inputs, states, maps and
   settings. Save the original observations, results and a reviewable H5BDM
   where supported. Use the browser or Qt to inspect the results.
3. Record the conclusion, failures and unassessed aspects. Use the actual
   preparation, interpretation and replay problems to prioritize changes.
