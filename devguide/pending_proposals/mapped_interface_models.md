---
summary: Compare heavy-atom contact sets and partner orientations on the original two query axes.
issue: https://git.uibcdf.org/MolI/bindingmt/issues/101
status: partial
opened: 2026-12-11
closed:
verification: measured
area: [interoperability, scientific-validation, public-api]
guard: tests/test_template_complex.py::test_compare_models_fixed_swapped_subset_and_joint_motion
normative:
blocked_by: []
supersedes: []
---

# Cross-model interface comparison

[Praxis #19](https://git.uibcdf.org/MolI/praxis/issues/19) needs coverage across
models generated from the same two query partners. [BindingMT #101](https://git.uibcdf.org/MolI/bindingmt/issues/101)
also covers later ensemble work. This first increment compares individual
Cartesian models. Praxis retains the decision and the membership of each subset.

## Supplied copies with unchanged axes

Use the 0.2 profile for [Praxis #20](https://git.uibcdf.org/MolI/praxis/issues/20)
when only coordinates change. It accepts native two-chain protein poses
independently of how the original or the proposals were obtained.
TIMs confirmed this mode for rotamers, rigid proposals and dry minimization
in [the Praxis receipt](../checkpoints/2026-12-11_same_axis.md#praxis-receipt).
Compare a minimized copy with its input in the same prepared state. If
protonation added atoms, the earlier heavy-only pose has a different axis.

```python
import bindingmt as bmt

r = bmt.compare_interface_models(
    {"start": {"molecular_system": original}, "trial": {"molecular_system": copy}},
    reference_id="start", same_axis_chain_ids=("A", "B"),
    cutoff="5 angstrom", max_dense_pairs=5_000_000,
)
trial = r["models"]["trial"]
if trial["status"] == "evaluated":
    delta = trial["vs_reference"]
    print(delta["retention"], delta["gained"], delta["lost"])
    print(trial["orientation"]["B_after_fit_A"]["rmsd_nm"])
    print(trial["orientation"]["A_after_fit_B"]["rmsd_nm"])
else:
    print(trial["reason"])
```

The two distinct IDs must match chain indices 0 and 1 respectively on
every input. They define roles A and B even when the actual IDs differ
from those letters. Supply only `molecular_system` per entry and leave
`swap_ids` empty. Use one structure in a common Cartesian image with
one associated chemical state and no interpartner covalent bonds.
Each role records `chain_id`, `chain_index` and identity maps in
`maps.atom` and `maps.group`. Pairs use original **complex-wide**
indices, including the original offset of chain 1.

The comparison checks ordered MolSysMT atom and group indices, IDs, names,
types and membership, including hydrogens. IDs must be present and atom
names unique within each group. It compares molecule assignments and
formal charges as supplied, and uses `msm.compare` for bonded pairs, types
and orders. Two absent charge annotations do not establish protonation.
The caller owns copy provenance. Relabelling a permutation to impersonate
the original cannot be detected from coordinates alone.

An invalid baseline raises an argument error. A missing or mismatched
proposal is `unavailable` with `reason.code`, for example
`chain_order_mismatch`, `axis_mismatch`, `missing_identity` or
`missing_geometry`. Its contacts, differences and orientation are null.
Check `all_models.unavailable_ids` before interpreting an intersection.
The per-pair denominators, subsets and bidirectional backbone fits follow
the rules below. A defined contact comparison can have an undefined fit.

For evaluated copies, `vs_reference.shared` is the pairwise intersection.
`retention` gives its size as `numerator`, the original contact count as
`denominator` and the ratio as `value`. Zero shared pairs out of four gives
0.0. An empty baseline gives a null ratio. `all_models.intersection` and
`union` operate across the evaluated series. This profile supplies no
template evidence. [Controls and replay](../checkpoints/2026-12-11_same_axis.md).

## Placement receiving contract

```python
series = {
    "one": {"molecular_system": candidate1, "placement": report1, "template": template1},
    "two": {"molecular_system": candidate2, "placement": report2},
}
r = bmt.compare_interface_models(
    series, reference_id="one", cutoff="5 angstrom",
    subset_ids=["one"], swap_ids=(), max_dense_pairs=4_400_000,
)
print(r["all_models"]["intersection"], r["subset"]["union"])
print(r["models"]["two"]["vs_reference"])
print(r["models"]["two"]["orientation"]["B_after_fit_A"]["rmsd_nm"])
```

Each entry supplies the one-frame native complex and the corresponding
[0.1 or 0.2 report](../archive/invariant_template_complex_placement.md).
Preserve the same original partner group and atom axes and chemical inventory
throughout the series. The caller owns this identity assertion. Output chains,
maps and matched residue and backbone labels are checked. Keys identify models
independently of the original hypothesis IDs. Order assigns roles A and B.
List IDs in `swap_ids` only for explicitly equivalent partners. Reversal applies
once to both contact and orientation calculations, including the template.
To inspect another assignment, run it explicitly. There is no optimizing exchange.

The detached JSON 0.1 report retains method settings, placement digest, roles,
maps, assigned chain IDs, state, geometry fingerprint and the heavy-atom axes.
Each contact child uses [the bounded Cartesian profile](../binding_interface_contacts.md).
The pair limit applies separately to each model and optional template. A pair
`[i,j]` uses zero-based original group i of A and j of B. All lists are ordered.
The original query labels may coincide across the two sides.

- `vs_reference` gives shared, gained, lost and unassessable observed pairs.
  A missing group map makes its pairs unassessable. The complete and partial
  coverage axes and unmapped contacts stay available on each contact record.
  For each comparison the assessable baseline count is
  `len(shared) + len(lost)`. The assessable model count is
  `len(shared) + len(gained)`. Leave fractions undefined for zero denominators.
  Resolve each side's copy assignment through `roles` on the model and on
  `models[reference_id]`, including any explicit `swapped` assignment.
- `orientation` gives B after fitting A and A after fitting B. MolSysMT fits
  common original N/CA/C/O atom pairs, moves the complete complex once per
  direction and measures the other side without refitting. Each result gives
  the actual `fit_atom_pairs` and `measured_atom_pairs` as ordered
  `[model atom, baseline atom]` rows, the transform and RMSD in nm, or an
  undefined reason.
- `template` projects contacts using only the fitted group correspondence.
  Unmapped template contacts remain explicit. `model_vs_template` is oriented
  from projected template to model. An absent template contributes no support.
- `all_models` and optional `subset` separately list model IDs, evaluated and
  unavailable IDs, intersection, union, partial maps and per-pair support.
  The intersection requires observation in every evaluated model. Support
  records include the assessed denominator and the lists of templates that
  could assess the pair and that observed it. Rejected placements retain
  their reason. Missing geometry is unavailable. No evaluated model yields
  null sets. A completed empty measurement yields empty sets.
  Use `support[].n_present` and `support[].n_assessable` for the per-pair
  counts. `unassessable_ids` identifies incomplete maps for this pair.
  `unavailable_ids` identifies models without an evaluation.

These are dependent geometric proposals. The baseline is a declared member.
[A held-out reference](https://git.uibcdf.org/MolI/bindingmt/issues/109) and
[shape complementarity](https://git.uibcdf.org/MolI/bindingmt/issues/110) have
independent acceptance criteria. Future #101 work includes mapped burial and
distance changes, provenance of samples and optional attribution. Fit pairs
alone cannot establish scientific admission or populations.

[Offline evidence and commands](../checkpoints/2026-12-11_praxis_interfaces.md).

## Independent receiving

TIMs confirmed the first comparison stage in
[BindingMT #101](https://git.uibcdf.org/MolI/bindingmt/issues/101) using
BindingMT 29d07625 and MolSysMT cafa97c5b. Six restored contact counts, both
intersections and unions, retained subsets, maps, fit pairs and diagnostic
partner RMSDs agreed. A one-member subset supplies no independent
corroboration. Protocol integration belongs to Praxis #19. The broader
ensemble work remains open.
