---
summary: Test mapped residue-pair area comparison independently of binary contacts and surface burial.
issue: https://git.uibcdf.org/MolI/bindingmt/issues/117
status: partial
opened: 2026-12-14
closed:
verification: measured
area: [interoperability, scientific-validation]
guard: devguide/validation/data/template_complex_tims_2026-12-11/review_contact_areas.py
normative:
blocked_by: []
supersedes: []
---

# Interfacial area redistribution

[Sabueso #23](https://git.uibcdf.org/MolI/sabueso/issues/23) separates a
published observation from a local calculation. The [1TCD study](../checkpoints/2026-12-14_interface_contact_areas.md)
tests whether pair weights change at fixed contact membership. Keep this
experimental receiver outside the installed library while
[TopoMT #195](https://git.uibcdf.org/MolI/topomt/issues/195) assesses the
reusable geometry and coverage contract.

## Receiver

The [December 14 review](../checkpoints/2026-12-14_candidate_review.md#tims-review)
retains this receiver for descriptive work while the provider contract is
open. The current TIMs panel cannot isolate discrimination at matched area.

The [development receiver](../validation/data/template_complex_tims_2026-12-11/contact_areas.py)
accepts a pinned, complete, nonperiodic calculation for one frame and state.
`bindingmt.study.contact_areas@1` retains the full occluding atom axis,
radii, occurrence and group indices, source and input digests, convention,
units and contributing atomic witnesses. The adapter maps output rows back
to the supplied original indices. It relies on the pinned command completing
successfully with unfiltered output. A digest and the atom inventory guard
against changes after capture. They cannot independently prove that an
arbitrary third-party table contains every face.

Each positive symmetric area contributes once to one ordered pair of groups.
A mirrored table requires both directions with equal values. Duplicate,
conflicting or missing mirrors are errors. A genuinely directed convention or
incomplete table yields no measurement. Self rows describe exposure in this
profile. Spectators can occlude without contributing to the two named roles.
Each partner's group sums independently recover the same total.

## Comparison

`bindingmt.study.area_overlap@1` takes explicit occurrence and one-to-one
group correspondence in left role order. For each comparable cell let
`x` and `y` be its two areas in Å². The numerator is the sum of pairwise
minima, the denominator the sum of pairwise maxima. Their ratio is
dimensionless. The sum of absolute differences retains the area scale.
A zero denominator leaves the ratio undefined. Absence in a complete table
is measured zero. The sparse output includes the union of positive pairs and
counts cells zero in both. It carries full and mapped totals, unmapped
positive pairs and cell counts on each side. Partial maps give only
`mapped_overlap`. Incompatible settings and unavailable inputs remain
separate outcomes. This local ratio carries no claim of equivalence to any
published score or biological threshold.

## TcTIM orientations, 2026-12-14

The [paired study](../checkpoints/2026-12-14_tctim_orientations.md)
reopened all 32 comparisons across two chain assignments. The crystal
control has a positive contact area and zero mapped area overlap with
1TCD for both seeds. Even among proposals recovering 103 contacts,
their mapped areas can differ. Compare the supplied maps and positive
pair witnesses before attributing a change to interface size or identity.

## Area matching, 2026-12-14

The [retrospective comparison](../checkpoints/2026-12-14_tims_area_matching.md)
found no match at a symmetric difference of 5% across the three TIMs.
The closest distinct grid comparison differed by 36.21%. In the relaxed
panel the minimum was 63.15%. This leaves the incremental value of pair
overlap at comparable area unresolved. Use the archived continuous data
and both assignment maps when reviewing a future provider.

## Next decision

TopoMT owns the pair calculation, its scope and its numerical validation.
Replace the isolated example invocation when a provider supplies the original
axes, directionality, conventions, occlusion context, method identity and
explicit completeness. Replay the controls before deciding on a public
BindingInterface operation. Sabueso retains the deposited observation.
