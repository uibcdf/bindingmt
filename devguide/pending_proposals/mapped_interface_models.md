---
summary: Compare mapped contacts and orientation, then follow reference distances, burial and exposure on coordinate-only copies.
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

For all unordered pairs or specific directions, use the
[bounded companion](../archive/pairwise_interface_models.md) with the same assigned
models. The original reference-based reports remain available.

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

Terminal caps participate in heavy contacts, residue coverage, distances
and burial. The N/CA/C/O fit and RMSD axes contain only amino-acid groups.
When the input contains terminal caps, each evaluated role includes
`terminal_caps` with `group_index`, `group_name`, `attached_group_index`,
`end` (N or C) and `atom_pair` in cap-to-amino-acid order. An uncapped role
in such a system has an empty list. Uncapped systems retain their original
report layout.

MolSysMT `chemical_states.get_peptide_termini` must assess both chains
in the associated state. Each cap must have exactly one stored intergroup
bond to one recognized endpoint. Attachment and chain identity come from
the provider, independent of residue numbering. A missing recognizer yields
`terminal_recognition_unavailable`. Unaccounted caps, extra connections or
ambiguous termini yield `invalid_terminal_attachment`. Other partner
types remain outside this profile. The [lysozyme and series controls](../checkpoints/2026-12-14_terminal_caps.md)
exercise ACE and NME. They do not certify valence or chemical preparation.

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

## Fixed reference region

Use `measure_interface_changes` for the same supplied copies. It returns a
detached JSON 0.1 report. The `comparison` field holds the complete 0.2
comparison, including chain assignments, geometry and state, per-pair
denominators, contact changes and both backbone fits.

```python
import bindingmt as bmt

report = bmt.measure_interface_changes(
    {"start": {"molecular_system": original}, "trial": {"molecular_system": copy}},
    reference_id="start", same_axis_chain_ids=("A", "B"),
    cutoff="5 angstrom", probe_radius="1.4 angstrom", n_sphere_points=240,
    max_dense_pairs=5_000_000, max_surface_evaluations=6_400_000_000,
    track_attribution=True,
)
row = report["measurements"]["trial"]
print(row["status"], row["reason"])
if row["distances"] is not None:
    for pair, change in zip(report["reference_group_pairs"], row["distances"]["delta"]["values"]):
        print(pair, change, "nm")
if "trial" in report["coverage"]["surface_delta_ids"]:
    print(row["surface"]["delta"]["mean_side"]["values"], "nm² per side")
```

The example admits work up to the 1TCD pilot size. The three work limits
apply per model. The vacuum cell list also has a default limit of 8 million
grid cells. A required provider failure or an exceeded budget aborts the
call. The scientific report makes no automatic selection among alternatives.

- `reference_group_pairs` fixes the distance axis to the original contacts.
  Each row retains the nearest heavy-atom pair and distance, even after
  loss. Ties use the first pair in original atom order. New contacts are in
  `comparison.models[model_id].vs_reference.gained`. They cannot redefine
  the region during a comparison.
- `region.A` and `region.B` hold ordered `group_indices` and the heavy
  `atom_indices_by_group`. Each surface vector uses that side's group order.
  Every atom of a contacting group contributes, with H, D and T excluded.
  MolSysMT samples the entire isolated partner and the entire complex.
  `region_combined_area_A` measures exposure in the complex,
  `region_isolated_area_A` exposure on the isolated partner and
  `region_loss_A` their isolated-minus-combined difference. B follows
  the same rule. Whole-interface `side_loss_A`, `side_loss_B`, `total` and
  `mean_side` include residues outside the contact region.
- `surface.values` and `surface.delta` hold signed area records in nm².
  All deltas are model minus reference. Distances use nm. The reference
  stays in its input frame. The other systems move as a unit using the
  recorded `B_after_fit_A` transform before sphere sampling. The two
  partners always retain their relative pose. The surface digest identifies
  the heavy union in this frame. Contact distances use the input frame.
- `coverage` lists all model IDs and the IDs with measured distances and
  defined surface differences, including the internal baseline when defined.
  `unavailable` keeps its mapping or geometry reason. `partial` retains
  observed distances if the backbone fit is undefined or an inconsistent
  negative loss prevents a surface comparison. An unusable baseline surface
  prevents every area delta. An empty reference contact set has
  `region_status="empty"`, null distances and no regional area vectors.
  Whole-partner areas can still be evaluated.
- Optional `track_attribution=True` requests an Ackredit capture in the
  caller's session after measurement. Inspect `ackredit.status` for
  `tracked`, `unavailable` or `failed`. A tracked result carries
  `ackredit.attribution` in the portable `ackredit.attribution@1` format.
  Its context contains settings, original versions and the SHA-256 of the
  scientific report before adding `ackredit` (sorted compact JSON).
  Failure emits `BMT-W004` and retains the measurements. Host method and
  producer records remain present with tracking disabled or unavailable.

See the [joint-motion and separation replay](../checkpoints/2026-12-11_interface_changes.md).
This profile covers fixed identity and ordered chains. It measures
solvent exposure. Pocket or channel access requires separate geometry.

## Supplied structure series

The [December 14 handoff](../checkpoints/2026-12-14_candidate_review.md#series-handoff)
keeps the 1TCD contact and numerical sensitivity controls together.
Praxis owns the remaining protocol integration.

Use `analyze_interface_ensemble` on a single native MolSys with two ordered
protein chains, one shared chemical state and an explicit reference frame.
The method measures a series already supplied by a caller. Praxis owns
the end-to-end workflow and decisions. Any producer can provide the native
system. For ElastNetMT, pass `samples.molecular_system` after verifying
the stored map. There is no sampling dependency in BindingMT.

```python
analysis = bmt.analyze_interface_ensemble(
    samples.molecular_system,
    source_id="1TCD-ANM-0", reference_structure_index=1,
    same_axis_chain_ids=("A", "B"),
    cutoff="5 angstrom", probe_radius="1.4 angstrom", n_sphere_points=240,
    max_dense_pairs=5_000_000, max_surface_evaluations=6_400_000_000,
)
print(analysis.summary())
print(analysis.rows)
proposal = analysis.get_observation("1TCD-ANM-0/0")
support = analysis.get_contact_persistence()
```

- The input structure axis defines row order. Optional `occurrences` bind
  distinct `occurrence_id` values to all original `structure_index` values
  with optional JSON `metadata` per frame. Omission generates IDs from
  `source_id/index`. Use explicit IDs across source reorderings. Keep
  caller-supplied series settings and immutable artifact identifiers in
  `provenance`. BindingMT preserves that JSON without certifying its origin.
- Each result is an `InterfaceEnsembleAnalysis`. The `rows` and optional
  pandas `to_dataframe()` views include the reference, both RMSD directions,
  contact retention and signed burial changes. Units are in the column
  names. `get_observation(id)` retrieves the maps, source links, contact
  changes and typed distance and surface measurements for that occurrence.
  Use `to_dict()` to retain the complete child report under `changes`,
  including optional Ackredit attribution if requested.
- `get_contact_persistence()` counts each evaluated proposal once and
  excludes the reference from every numerator and denominator. It includes
  pairs lost by every proposal. A missing measurement is unavailable.
  An evaluated empty footprint counts. A partial surface can still have
  evaluated contacts. With zero assessed proposals the fraction is null.
  The child comparison's `all_models` support still includes the reference.
  These are descriptive counts over supplied geometries.
- The default `max_structures=32` bounds materialization, including the
  reference. Other work limits are per frame. Use separate series for
  different preparations. Arbitrary atom reordering and changing topology
  remain outside this profile.

The [notebook](../../examples/1tcd_interface_ensemble.ipynb) demonstrates
the full provenance handoff, including requested and measured coefficients.
See the [1TCD result](../checkpoints/2026-12-11_interface_ensemble.md) for
the sampling sensitivity and the protocol boundary.

## Comparing burial across sampling densities

Use two or more live results from the same series. The [1TCD study](../checkpoints/2026-12-11_burial_sampling.md)
compares measurements made at 240 and 960 points per sphere. Use
`0ce915fd` for the [retained comparison](../checkpoints/2026-12-11_burial_sampling.md#retained-evidence).
TIMs [reproduced the full comparison](../checkpoints/2026-12-11_burial_sampling.md#independent-comparison-receipt)
using the two live results. Protocol integration remains in Praxis.

```python
sensitivity = bmt.compare_burial_sampling({"initial": analysis, "denser": fine})
for occurrence_id, row in sensitivity["observations"].items():
    if row["status"] == "evaluated":
        print(occurrence_id, row["mean_side"]["sign_reversal"])
    else:
        print(occurrence_id, row["missing"])
```

The detached JSON report uses schema 0.1. Each `sampling` entry records
the label, distinct point count and SHA-256 of the complete analysis
dictionary serialized as compact sorted JSON. Compare only matching
sources, occurrence axes, provenance, reference, contacts, fitted
geometries, surface producer and method. Only the point count and two
surface work ceilings may change. A common rotation is a separate control.

- Each proposal uses its own reference subtraction at each density.
  The `mean_side` area records contain `deltas` in increasing density order,
  `minimum`, `maximum` and `span`. Each role under `region_loss` has the
  same fields with columns on the original `group_indices`. An empty
  reference region gives null regional data.
- `sign_reversal` requires samples on both sides of the recorded roundoff
  guard, ±10⁻¹² nm². It leaves every numerical value intact. These
  observed ranges carry no uncertainty guarantee or convergence verdict.
- If any paired measurement is missing, the proposal is `unavailable`.
  Inspect its missing densities and reasons. Both area summaries are null.
  The comparison uses stored measurements and never reruns SASA.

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
independent acceptance criteria. Further work on [#101](https://git.uibcdf.org/MolI/bindingmt/issues/101)
includes independent protocol receiving and any future weighted observations. Fit pairs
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
