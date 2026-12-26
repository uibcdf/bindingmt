# BindingMT 0.5.0 integration review, 26 December 2026

[BindingMT #7](https://git.uibcdf.org/MolI/bindingmt/issues/7) ·
[Dependency composition](https://git.uibcdf.org/MolI/bindingmt/issues/45) ·
[Plan](../releases/0.5.0_plan.md) · [Previous qualification](2026-12-14_candidate_review.md)

## What to resume

| Question | Owner and evidence | Next decision |
| --- | --- | --- |
| Can a second installation reopen the studies? | BindingMT [candidate checks](../validation/data/candidate_2026-12-26/README.md) | Review the exact target and inherited evidence before any private tag. |
| Can we release the solute? | BindingMT [L99A test](../validation/data/free_energy_solvent_2026-12-26/README.md#bounded-convergence-and-restoration-test) | Review termination and the projection of the original constraints before budgeting dynamics. |
| Can reordering rescue missed poses? | BindingMT [panel review](../validation/data/panel_diagnostics_2026-12-26/README.md) | Use the saved-set and ordering outcomes to choose the next independent control. |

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
redundant conversion preserved the original selection. Repeat the
complete source run and verify the new wheel on the corrected commit.

## Release boundary

A private tag, hosted CI, the release platform and Python matrix and
public installation are separate decisions. Conda publication remains
[deferred](https://git.uibcdf.org/MolI/bindingmt/issues/66). Retain
the earlier Qt and Chromium walkthroughs at their original viewer and
host versions. Do not promote the minimum viewer dependency from the
development pair alone.
