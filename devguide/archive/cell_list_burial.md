---
summary: Receive CPU cell-list SASA for the isolated partners and their union with explicit work and grid limits.
issue: https://git.uibcdf.org/MolI/bindingmt/issues/108
status: resolved
opened: 2026-12-11
closed: 2026-12-11
verification: measured
area: [interoperability, scientific-validation, public-api]
guard: tests/test_interface_burial.py::test_cell_list_matches_all_three_contexts_and_reopens
normative: devguide/binding_interface_burial.md
blocked_by: []
supersedes: []
---

# Whole-partner surface route

[Praxis #19](https://git.uibcdf.org/MolI/praxis/issues/19) measured the cost of
three brute-force surfaces on 4,188 supplied atoms. BindingMT now accepts
`use_cell_list=True` on the [public burial route](../binding_interface_burial.md).
The original explicit CPU implementation remains the reference and default.
MolSysMT owns the radii, extractions and surface calculations. All three
contexts use the same route. An unavailable route fails without fallback.

[The receiving checkpoint](../checkpoints/2026-12-11_praxis_interfaces.md)
records the time and matched full numerical records on a TIMs dimer. Tests
check a small overlapping pair, separation, unit conversion, budgets,
provider failure, route tampering and rechecking a changed source. An early
cross-policy byte comparison failed at binary64 conversion roundoff.
The guard now checks exact per-atom equality within a policy and compares
side areas in nm² across policies at relative tolerance 2e-14.

TIMs confirmed independent receiving in
[BindingMT #108](https://git.uibcdf.org/MolI/bindingmt/issues/108) with
BindingMT 29d07625 and MolSysMT cafa97c5b. Both H5MSM inputs reproduced
the stored mean-side areas and JSON context checks. Praxis retains
responsibility for protocol integration and scientific review.
A single timing does not establish performance across sizes or hardware.
