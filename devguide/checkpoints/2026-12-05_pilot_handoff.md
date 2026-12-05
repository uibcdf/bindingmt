# Development closeout before the first pilot

The next development phase will start from a real case and a question agreed
with the maintainer. The [worked cases](../../examples/README.md) show which
workflows can already run and where to find reusable inputs, outputs and
scientific limits.

## Work to close for the handoff

| Work | Evidence and closeout |
| --- | --- |
| Consumer receipt for OpenPLBind v2 | Complete for the three selected entries. BindingMT verified exact structural addresses, source assertions and four refusal cases with the pinned Sabueso reader. [Offline replay](../pending_proposals/qualify_openplbind_references.md#bindingmt-offline-receiving) · [BindingMT #100](https://git.uibcdf.org/MolI/bindingmt/issues/100) |
| Docking Explorer and E4 desktop receiving | Both 3PTB files and all four named 181L entries have a prior Qt receipt. Sabueso integrated its receiver and repeated five cases. BindingMT verified the narrow-table fix on 3PTB. Carry these receipts forward and rerun the saved-result route from the exact handoff wheel. [Qt walkthrough](../validation/e4_qt_final_walkthrough.md) · [BindingMT #70](https://git.uibcdf.org/MolI/bindingmt/issues/70) · [BindingMT #76](https://git.uibcdf.org/MolI/bindingmt/issues/76) |
| Integrated source qualification | Verify the selected commit with the Linux source suite, the installed wheel and the documented provider composition. The previously qualified commit was `a127e0db`. Record exact hashes, results and skips before publishing the handoff to Forgejo `main`. [Candidate record](../releases/0.5.0_candidate.md) · [BindingMT #7](https://git.uibcdf.org/MolI/bindingmt/issues/7) |
| Reader-facing documentation and data | [Worked cases](../../examples/README.md) distinguish runnable recipes, native benchmarks and software controls. [Shared data](../shared_development_data.md) gives paths and manifests for retained artifacts. |

The 181L ensemble and accessibility handoffs, 1IEP native replay, historical
redocking panel, and received experimental MM/GBSA controls retain their
original checks and limitations. OpenPLBind chemical preparation and reruns,
extensions to MM/GBSA, additional provider workflows, and public delivery
have independent work records. Review those against the pilot's question
before scheduling them. [0.5.0 plan](../releases/0.5.0_plan.md) ·
[Public delivery](https://git.uibcdf.org/MolI/bindingmt/issues/66).

## Resume from a real case

1. Agree on a system with a concrete question and the evidence needed to
   answer it. Identify the observed structure and any independent reference
   or assay data.
2. Run the existing public workflow with explicit inputs, states, maps and
   settings. Save the original observations, results and a reviewable H5BDM
   where supported. Use the browser or Qt to inspect the results.
3. Record the conclusion, failures and unassessed aspects. Use the actual
   preparation, interpretation and replay problems to prioritize changes.
