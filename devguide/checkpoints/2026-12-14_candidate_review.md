# Requalify the 0.5.0 source after the interface pilot

[Candidate qualification](https://git.uibcdf.org/MolI/bindingmt/issues/7) ·
[Provider composition](https://git.uibcdf.org/MolI/bindingmt/issues/45) ·
[Earlier handoff](2026-12-05_pilot_handoff.md)

## Sequence of work

1. Qualify one clean source and its local wheel. The December 5 full
   pass predates placement, comparisons, ensembles and interface energies.
   Review all skips, the updated runtime inventory and the prior Core and
   Extended receipts. A private tag requires separate review. Conda stays
   deferred.
2. Conclude the current TIMs study with its limits. Keep the shape
   [rotation](2026-12-14_tctim_orientations.md) and
   [area controls](2026-12-14_tims_area_matching.md) as diagnostics.
   Defer further Sc development. Assess how to read favorable and
   unfavorable direct terms from the [existing pair reports](2026-12-14_interface_energies.md).
   Preserve experimental reference checks separately from model review.
3. Complete the series handoff for [BindingMT #101](https://git.uibcdf.org/MolI/bindingmt/issues/101)
   and [Praxis #21](https://git.uibcdf.org/MolI/praxis/issues/21).
   Praxis owns sampling design, review and admission.
4. Resume [binding free energies](../releases/0.5.0_plan.md#5-introduce-binding-free-energy-methods)
   with a declared experimental question. Keep the single-geometry
   nonbonded decomposition separate from the MM/GBSA checks.

## Source preflight

The original editable environment on Ixtlilton reported five blockers
on December 14. BindingMT and MolSysMT had stale versions. MolSysMT
had local changes. Vina and unyt were unavailable. Preserve those
checkouts. Use task-local metadata, a clean candidate and MolSysMT
`2611a71c68424a6326d7b58f444412ec600627d3` with the native hash recorded
in [the energy receipt](2026-12-14_interface_energies.md#committed-source-verification).
The hash identifies the reused binary without certifying its build origin.

Run `python -I -B devtools/check_pilot_sources.py` in the isolated
source environment. It now checks for OpenMM, peptide termini, steric
overlaps, parameterization, model verification and partition energies.
Older providers could pass the previous capability list while skipping
the interface energy tests. Import and signature checks precede actual
execution of the methods.

The 29 focused checks below passed on Python 3.14.10 with the pinned
MolSysMT sources and the retained Vina, unyt and Pytest Receptor inputs.
The provider preflight and the complete source run need the committed
candidate. No remote validation or release follows from this step.

```bash
python -B -m pytest --receptor=llm -p no:cacheprovider \
    devtools/tests/test_check_pilot_sources.py devtools/tests/test_ci_source_composition.py \
    tests/test_reporting_protocol.py tests/test_interface_energies.py
```
