---
summary: Compare bounded pairs of assigned models using one contact measurement per observation and optional source labels.
issue: https://git.uibcdf.org/MolI/bindingmt/issues/114
status: resolved
opened: 2026-12-14
closed: 2026-12-14
verification: measured
area: [interoperability, scientific-validation, public-api]
guard: tests/test_template_complex.py::test_interface_model_pairs_reuse_and_match_each_baseline
normative:
blocked_by: []
supersedes: []
---

# Pairwise comparison of assigned interfaces

[Praxis #20](https://git.uibcdf.org/MolI/praxis/issues/20) needs all ten
comparisons of five OvTIM placements. A single baseline covers four of
them. Repeating the [single-reference calculation](../pending_proposals/mapped_interface_models.md)
would measure the same contacts repeatedly. The companion below accepts the
same inputs and leaves both existing report profiles unchanged.

## API

```python
report = bmt.compare_interface_model_pairs(
    models,
    reference_id="placement-3",
    cutoff="5 angstrom",
    max_comparisons=10,
    comparisons="all",
    subset_ids=["placement-3", "placement-4", "placement-5"],
    swap_ids=(),
    same_axis_chain_ids=None,
    max_dense_pairs=5_000_000,
    source_ids=source_ids,
)
```

Provide an ordered mapping of at least two IDs to native single-structure
models. Use `molecular_system`, a `placement` report and an optional
`template`. Placement order assigns roles A and B unless an ID appears in
`swap_ids`. For coordinate-only copies supply just `molecular_system` and set
`same_axis_chain_ids` to the two chain IDs in original order. This profile
checks the original axes and bonds against `reference_id` and forbids swaps.
The caller establishes biological equivalence. The reference must be usable.

The default `"all"` requests each unordered pair in input order. Alternatively,
`comparisons=[("placement-6", "placement-4"), ("placement-4", "placement-6")]`
requests two directed rows in that order. Self pairs, duplicate directions,
unknown IDs and empty requests are errors. The required positive integer
`max_comparisons` bounds requested rows including unavailable ones. The check
precedes molecular work. The contact memory limit `max_dense_pairs` defaults
to 65536 and applies separately to each contact calculation.

Every supplied valid observation contributes one contact measurement, even
when only a few rows are requested. Each optional template has its own
projection. An evaluated pair requires two rigid fits. The caller controls
the size of the input series and output. The optional `subset_ids` changes
only the separate summary. It leaves the pair plan and assignments intact.

## Reading schema 0.1

`method.name` is `mapped_interface_model_pairs`. Method fields include versions,
units, cutoff, mapping basis, comparison mode and both limits. `models` keeps
the per-observation status, reason, assigned roles, maps, contacts and any
template evidence. Placed inputs retain hypothesis ID and placement digest.
Each element of `comparisons` has the following fields.

| Field | Meaning |
| --- | --- |
| `base_id`, `candidate_id` | Contact changes run from base to candidate. The fit moves the candidate onto the base. |
| `contacts` | `shared`, `gained`, `lost` and `unassessable` are zero-based original group pairs in A,B order. Same-axis rows also include retention with a null value for an empty baseline. |
| `orientation` | `A_after_fit_B` and `B_after_fit_A` carry status, reason, exact fit and measured atom pairs in candidate,base order, the successful transform and `rmsd_nm`. |
| `coverage` | For A and B, prefix `groups` and `backbone_atoms` with `base_`, `candidate_` and `paired_`. Counts refer to supplied heavy-atom groups and N/CA/C/O atoms. The paired counts follow the common maps. |
| `status`, `reason` | `evaluated` includes measured zero. `partial` preserves available measurements with coverage or fit causes. `unavailable` identifies missing or rejected endpoints and leaves all three measurement fields null. |

With optional `source_ids`, label every model with one nonempty string.
Each support row of `all_models` and `subset` adds distinct
`present_source_ids` and `assessable_source_ids` in first contributing
observation order. One assessable copy suffices to include a source in the
denominator. One observed contact suffices to include it in the numerator.
The model lists, support counts and intersection retain individual
observations. The labels imply no statistical independence.

## Acceptance and ownership

The [OvTIM replay](../checkpoints/2026-12-14_ovtim_pairs.md) checks original
placements, both orientations and observation versus deposit support.
All ten rows matched four single-reference runs on BindingMT `5e6c15da`.
The guards also exercise label changes, explicit role reversal, sparse
maps, missing geometry, directed comparisons and preflight limits.
TIMs [confirmed all 30 comparisons](../checkpoints/2026-12-14_ovtim_pairs.md#tims-receipt) in
[#114](https://git.uibcdf.org/MolI/bindingmt/issues/114). Praxis owns
grouping choices, interpretation of preparations, thresholds and admission.
