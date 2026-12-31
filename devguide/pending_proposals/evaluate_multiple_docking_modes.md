---
summary: Evaluate reproducible ligand-level ranking across distinct docking modes against a best-pose baseline.
issue: https://git.uibcdf.org/MolI/bindingmt/issues/104
status: partial
opened: 2026-11-26
closed:
verification: measured
area: [scientific-validation, ranking, binding-free-energy]
guard: devguide/validation/data/docking_workflows_2026-12-31/modes.py
normative:
blocked_by: []
supersedes: []
---

# Multiple docking modes in ligand ranking

## What

Evaluate whether several reproducible pose clusters improve ligand-level
ranking relative to the best native pose score. An optional user workflow
would require a reproducible benefit and a stated applicability domain.

## Why

AutoDock Vina returns per-mode scores from an empirical affinity model
with interaction terms and a ligand rotatable-bond correction. The model
contains neither a measured enthalpy observable nor a partition sum over
the reported modes. The returned population depends on search and retention
settings. Counts and cluster sizes carry sampling provenance only.
[Original Vina paper](https://doi.org/10.1002/jcc.21334) · [Vina manual](https://vina.scripps.edu/manual/)

For mutually exclusive, non-overlapping bound basins with molar standard
binding free energies relative to the same unbound ensemble, association
contributions sum. The total is `−RT ln Σ exp(−ΔG°ᵢ/RT)`. At 298 K, four
equally favorable basins lower the total relative to a single such basin
by `RT ln 4`, about `0.82 kcal/mol`. Mode multiplicity is one equilibrium
contribution. Within-mode flexibility, the unbound ensemble and solvent
effects still matter. Work on multi-orientation free energies and
multi-mode rescoring already establishes the scientific precedent.
[Standard-state aggregation, Eq. 13](https://pmc.ncbi.nlm.nih.gov/articles/PMC7140983/) · [Mobley et al.](https://doi.org/10.1016/j.jmb.2007.06.002) · [Multi-mode LIE](https://pmc.ncbi.nlm.nih.gov/articles/PMC2877349/)

## How

- Reuse saved score semantics and pose provenance. Freeze the prepared
  receptor, ligand state, method, frame, search effort, seed set and
  retained energy window. Use the existing symmetry-aware comparison
  and grouping route. Preserve every original mode and name the rule for
  choosing one representative per cluster. [E1 rescoring](https://git.uibcdf.org/MolI/bindingmt/issues/74) · [E2 collections](https://git.uibcdf.org/MolI/bindingmt/issues/77) · [E3 clustering](https://git.uibcdf.org/MolI/bindingmt/issues/75)
- Compare best pose with a named experimental score aggregation. Stable
  log-sum-exp over representative scores is one candidate. An effective
  score scale would be a model parameter, with provenance and calibration
  independent of the test set. Keep engine scores and derived rank
  provenance. Expose sensitivity to clustering, repeat seeds and pose
  retention, including censored or failed searches.
- Treat later thermodynamic aggregation as a separate operation with
  validated basin free energies or converged equilibrium populations,
  declared standard state and conditions, symmetry/coverage treatment and
  uncertainty. Empirical ranking operates on a different data contract.

## 181L development check on 31 December 2026

[The mode study](../validation/data/docking_workflows_2026-12-31/README.md#mode-sensitivity) covers all 70 saved
poses in 14 seed and receptor pairs. The single, repeated, symmetry,
weak and distinct controls passed. At the full cap, the 1 Å rule
reversed two strict preferences. The 2 Å rule reversed none. Both
rules broke two native ties. This is a stability result. Keep the
native best-score baseline. BindingMT still needs held-out affinity
series or actives and negatives with independent endpoint provenance
before testing a predictive gain.

## Acceptance criteria

- Single-mode, duplicated and symmetry-equivalent modes, equally favorable
  distinct modes, a weak extra mode, and an artificial gain from changing
  saved-pose limits receive explicit controls.
- Compare rank stability, per-target ranking or early enrichment with the
  best-pose baseline on held-out data under predeclared metrics and sampling
  budgets. Use compatible experimental endpoints for affinity ranking and
  a positives/negatives benchmark for screening. [OpenPLBind intake](https://git.uibcdf.org/MolI/bindingmt/issues/100)
  can provide positive structural references.
- Public adoption requires evidence of repeatable added value and a user
  path that preserves the native backend baseline. This proposal currently
  records the design question and cited precedent.
