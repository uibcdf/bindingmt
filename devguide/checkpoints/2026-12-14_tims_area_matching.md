# Can an incorrect TIM orientation have a comparable interface area?

[Area comparison](https://git.uibcdf.org/MolI/bindingmt/issues/117) ·
[Shape controls](https://git.uibcdf.org/MolI/bindingmt/issues/110) ·
[Previous TcTIM panel](2026-12-14_tctim_orientations.md) ·
[Praxis review](https://git.uibcdf.org/MolI/praxis/issues/20)

**We found no comparable pair in the screened archive.** The near
and discordant groups already separate by total interface area. This
leaves open how much other measurements contribute when size cannot
distinguish them. Even a rigid opening can change the reference class.

![Area versus reference recovery for 63 distinct trials, 50 relaxed models and six separation controls](../validation/data/template_complex_tims_2026-12-11/tims_area_matches.svg)

The vertical axis shows the fixed assignment. Both assignments contribute
to the class. The six diamonds are openings of relaxed parents with
no further relaxation. The two later exploratory openings are omitted.

## Prescription and scope

The earlier TcTIM results were known. We recorded the matching rule in
[BindingMT #117](https://git.uibcdf.org/MolI/bindingmt/issues/117) before
calculating the new areas. The study is retrospective. It uses the same
reserved experimental references as TIMs. The three homodimers belong to
one family. Trials in the same grid share the starting placement. Counts
below describe a finite collection of dependent comparisons.

- For each reference, use the fraction of heavy-atom residue contacts at
  5 Å recovered in the model (Fnat) and the interface backbone RMSD on
  the reference patch at 10 Å. Evaluate AB and BA separately. The
  denominators are 120 for 1TPD (P04789), 116 for 1TCD (P52270) and
  136 for 2JK2 (P60174).
- Follow the TIMs definition of discordance. Both assignments require
  Fnat < 0.50 and RMSD ≥ 0.30 nm. A near control requires Fnat ≥ 0.50
  and RMSD < 0.30 nm in both. Keep all other observations intermediate.
- Compare each near control with each discordant case inside the same
  target and panel. Relaxed comparisons also require the same seed,
  chemistry digest and OpenMM System digest. The symmetric difference
  is `2 abs(A − B) / (A + B)` for positive sum. Use ≤ 0.05 as the
  matching convention for this study only.
- A and B are total interchain contact areas in Å². Apply the
  [classic Voronota recipe](2026-12-14_interface_contact_areas.md#inputs-and-recipe)
  to the full heavy dimer, 1.4 Å probe, element vdW radii and no PBC.
  Select cases without heavy-atom pairs at or below 1.8 Å. This distance
  screen can miss substantial steric overlaps. Surface burial, contact
  count, energy, shape and overlap of pair areas play no role in matching
  once the candidate populations and reference classes are fixed.

## Archived observations

The [receiver](../validation/data/template_complex_tims_2026-12-11/match_tims_areas.py)
checks the frozen TIMs source and receipt hashes. The relaxed panel uses
the archived TIMs reference diagnostics, verifies the original coordinates
by H5MSM digest, and recomputes the two distance counts. It reuses the
16 verified TcTIM areas and measures the other 34. The other panel replays
the archived trials from the 1MO0 placement with MolSysMT. The grid had
16,569 entries including possible repetitions. Of the 2,804 without short
pairs, 64 met the chosen minimum of 55 contacts. The largest TcTIM fine
trial has 59. The other entries have no area result in this analysis.

Within a rigid grid, MolSysMT verifies the original whole-chain mappings
and BindingMT supplies the two assignments and the exact interface atom
pairs through [#109](https://git.uibcdf.org/MolI/bindingmt/issues/109).
After rigid coordinate changes, the receiver can reuse those pairs for
MolSysMT least RMSD and project the measured contacts through the same
group maps. Each such block first checks both counts and RMSDs against
the full reference operation to 10⁻⁹ nm. TcTIM used the full operation
for every trial. An optional `--full` repeats the full checks on all rows.

| Panel | Reference | Near | Intermediate | Discordant | Comparisons | Minimum near (Å²) | Maximum discordant (Å²) | Closest difference |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Relaxed | 1TPD | 8 | 0 | 8 | 24 | 1474.17 | 724.78 | 68.16% |
| Relaxed | 1TCD | 6 | 0 | 10 | 24 | 1432.08 | 706.42 | 67.87% |
| Relaxed | 2JK2 | 8 | 0 | 10 | 40 | 1554.56 | 817.22 | 63.15% |
| Grid | 1TPD | 7 | 3 | 19 | 133 | 1170.24 | 701.14 | 50.14% |
| Grid | 1TCD | 5 | 1 | 5 | 25 | 1254.33 | 666.86 | 61.16% |
| Grid | 2JK2 | 6 | 2 | 16 | 96 | 1110.88 | 770.27 | 36.21% |

The table counts archived entries. The 2JK2 grid entries `offset-788`
and `fine-578` use the same transform. Their serialized heavy-atom
coordinates and radii, returned area tables and classifications match.
Counting this input once leaves 15 discordant entries and 90 comparisons
for that row. In total, **none of the 88 relaxed and 248 distinct grid
comparisons** meets the 5% convention. The closest pair is `small-256`
and `fine-545` in the 2JK2 grid. The test is conditional on the grid
prefilter. It cannot exclude an area match outside the screened inputs.

## Reduced-area control

The [separation study](../validation/data/template_complex_tims_2026-12-11/separate_tctim.py)
keeps the archived discordant TcTIM `fine` coordinates and compares each
of 1MO0, 1TPD and `small` with the same seed. It translates **all** B
atoms along the unit vector between the heavy-atom centers of A and B.
A remains fixed. Each of the 31 offsets from 0 to 300 pm in 10 pm steps
starts from the same relaxed parent. There is no further relaxation or
rotation. The observations keep the original H5MSM hash, displacement,
ball and area table digests, distance counts and total area.

Select the smallest relative area difference in each series, breaking ties
by the smaller displacement. Check the selected displacement on both
chains, its two reference assignments, the 1.8 Å exclusion and the original
area measurement. An area match alone cannot reclassify an intermediate
geometry as near.

All six series selected 300 pm. The `fine` targets measure 671.17 Å²
for seed 732 and 706.42 Å² for seed 1732. The table gives 5 Å contacts,
recovery out of 116 and interface RMSD in nm. All six selected openings
have zero short pairs. None meets the area window. All six are
intermediate in the reference comparison.

| Parent | Seed | Area (Å²) | Difference | Contacts | Recovered AB / BA | RMSD AB / BA (nm) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1MO0 | 732 | 878.89 | 26.80% | 50 | 41 / 41 | 0.15722 / 0.15746 |
| 1MO0 | 1732 | 873.07 | 21.10% | 50 | 42 / 42 | 0.15713 / 0.15795 |
| 1TPD | 732 | 799.60 | 17.46% | 47 | 38 / 38 | 0.19047 / 0.19011 |
| 1TPD | 1732 | 797.69 | 12.14% | 48 | 38 / 38 | 0.19052 / 0.19093 |
| small | 732 | 808.71 | 18.59% | 48 | 39 / 39 | 0.20770 / 0.20786 |
| small | 1732 | 833.40 | 16.49% | 50 | 40 / 40 | 0.20657 / 0.20740 |

## Exploratory extension

The first 1MO0 series ended at the search boundary. We recorded a
separate check in [#117](https://git.uibcdf.org/MolI/bindingmt/issues/117)
before measuring any extended offsets or scores. Keep the original
six selections. Use the two 1MO0 parents because `fine` came from the
same template. Check 450 pm and, if needed, 600 pm. Once the target is
bracketed, interpolate the area linearly, round to integer pm and stop
at the 5% window or after two interpolations. Repeat the reference
assessment before reopening any scores.

At 450 pm both areas fell below the target, to 595.50 and 591.82 Å²
in seed order. One interpolation per seed brought the area into the
window. The two openings each have zero short heavy pairs. The 410 pm
opening recovers 32 of 116 contacts in both orders with interface RMSDs
0.20511 and 0.20529 nm. At 389 pm the results are 35 of 116 and
0.19564 and 0.19633 nm. Both are **intermediate**, even though their
interface backbones remain within 0.30 nm. Neither comparison meets
the original question.

| Seed | Geometry | Area (Å²) | Difference | Contacts | Area overlap AB / BA | Sc / common 90° turn | Direct energy (kJ/mol) |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 732 | fine | 671.17 | — | 54 | 0.05859 / 0.05845 | 0.73342 / 0.74104 | −547.08 |
| 732 | 1MO0 + 410 pm | 649.22 | 3.33% | 41 | 0.25333 / 0.25333 | 0.40825 / 0.40940 | +13788.16 |
| 1732 | fine | 706.42 | — | 60 | 0.05567 / 0.05554 | 0.72785 / 0.73244 | −586.18 |
| 1732 | 1MO0 + 389 pm | 675.76 | 4.44% | 45 | 0.26526 / 0.26526 | 0.38196 / 0.36394 | +8040.87 |

The two `fine` observations come from the [earlier measurements](2026-12-14_tctim_orientations.md#observations).
Each recovers 16 of 116 contacts in either assignment. The dimensionless
area overlap with 1TCD uses all 63,001 mapped residue pairs per assignment,
summing pairwise minima and dividing by the sum of maxima. It remains
higher in the openings even as total area approaches that of `fine`.
It needs the experimental reference. Sc, sampled at 15 dots/Å², is
lower in both openings before and after the common rotation.

The direct interaction is the all-atom nonbonded energy across chains
at the given coordinates. The two new AMBER14 calculations use a
nonperiodic 1 nm cutoff and the same chemistry and System digests as
their parents. All 7,772 prepared atoms contribute to the pair domain.
No pairs were unassessed. The independent OpenMM Reference path agreed
within 10⁻⁵ kJ/mol on both totals. The large positive terms come from
Lennard-Jones (+13937.40 and +8207.47 kJ/mol) while Coulomb contributes
−149.24 and −166.60 kJ/mol. These values cannot establish binding free
energy or affinity.

### Why the short-pair screen is insufficient

After seeing the energy values we checked the three fixed geometries
of each seed using [MolSysMT #737](https://git.uibcdf.org/MolI/molsysmt/issues/737).
The screen uses elemental vdW radii and counts overlaps ≥0.04 nm.
The table reports count and maximum overlap in nm. It covers 3,705,625
heavy and 15,100,996 all-atom pairs per geometry, with zero unassessed
pairs. Only the first five witnesses per screen are retained.

| Seed | Geometry | Heavy count | Maximum (nm) | All atoms count | Maximum (nm) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 732 | 1MO0 | 4 | 0.04915 | 27 | 0.10622 |
| 732 | 1MO0 + 410 pm | 4 | 0.08835 | 17 | 0.13443 |
| 732 | fine | 0 | 0.02754 | 5 | 0.08055 |
| 1732 | 1MO0 | 4 | 0.04736 | 27 | 0.10472 |
| 1732 | 1MO0 + 389 pm | 4 | 0.08157 | 15 | 0.12484 |
| 1732 | fine | 0 | 0.03000 | 3 | 0.08211 |

Even as the all-atom count decreases from each parent, the maximum
increases on both atom populations. Separation of chain centers does
not imply separation of every atom pair. The 1.8 Å heavy-atom screen
misses these overlaps. Radii and force-field energies are different
observables. The rigid openings also differ in relaxation history from
`fine`. Keep them as checks on interpretation. They cannot establish
the comparative value of these scores on equally prepared interfaces.

**Next step.** BindingMT should seek an independent archived panel from
another family with full-sized discordant interfaces and matched
preparation. Check area coverage and both assignments before examining
scores. The provider reviews for [area](../pending_proposals/interface_contact_areas.md)
and [shape](../pending_proposals/interface_shape.md) remain open.
Praxis owns scientific admission.

## Offline replay

BindingMT retains the [shared observations](../shared_development_data.md)
under `tims-area-matching-2026-12-14/` for #117 and #110. Review them at
provider selection. TIMs retains the original archives. The 48 members
of `tims-area-inputs.zip` are the additional 34 relaxed H5MSM files, the
three starting 1MO0 H5MSM files, nine complete trial tables, the TIMs
comparison CSV and the identity receipt. Its SHA-256 is
`1549bd58c4cb1a9f11ae584104ae828386bba205a74aeba4597e2ce5cc14c519`.
Reuse the earlier `P52270.zip` for the other 16 models. Both data mounts
were checked with group `moli-users`, directory 2770 and files 0660.

The [reader](../validation/data/template_complex_tims_2026-12-11/summarize_area_matches.py)
needs only Python and its neighboring scripts. It verifies the prefilter
against all nine trial tables, checks both assignments, reselects the
opening controls, replays the mapped overlaps and checks the energy
receipts. The [plot](../validation/data/template_complex_tims_2026-12-11/plot_area_matches.py)
uses the same records. Run with assertions enabled.

```bash
set -euo pipefail
base=/fast_data_2/MolI/bindingmt/local_data
data="$base/tims-area-matching-2026-12-14"
prev="$base/tctim-orientations-2026-12-14"
refs="$base/tims-invariant-anchors-2026-12-11"
scripts=devguide/validation/data/template_complex_tims_2026-12-11
check_tims_archive() {
    (cd "$1" && printf '%s  SHA256SUMS\n' "$2" | sha256sum -c - && sha256sum -c --quiet SHA256SUMS)
}
check_tims_archive "$data" 4dc01cb67edc723ed46803d4eb21b22d18e98880e18d7b6222b0ed25e99be053
check_tims_archive "$prev" f210fe6c0f1c3e70ab33146eaa05c21f54da7c813fdbd447a907eca1aed60811
check_tims_archive "$refs" 19427d7457845f50885fb2e4e379d6d933e869b7d3830b025330e355f69f4ce5
python -B -S "$scripts/summarize_area_matches.py" "$data" | cmp - "$data/archive-summary.json"
python -B -S "$scripts/summarize_area_matches.py" "$data" \
    --inputs "$data/tims-area-inputs.zip" --separation --previous "$prev" | cmp - "$data/summary.json"
python -B -S "$scripts/plot_area_matches.py" "$data" | cmp - "$scripts/tims_area_matches.svg"
```

For new molecular measurements use the [same native tools and build
instructions](2026-12-14_tctim_orientations.md#offline-replay). Supply
`work` as a fresh directory, `voronota` as the pinned executable, `root`
as the authorized Rosetta checkout and `control` as the compiled
atom-only calculator. Run each Python invocation serially under the local
CPU and memory controls. A finished block consumes its own output path.
Only run separation if the archive has no match.

```bash
measure_tims_block() {
    python -B "$scripts/match_tims_areas.py" "$data/tims-area-inputs.zip" \
        "$refs" "$voronota" "$work" "$@"
}
for key in P04789 P52270 P60174; do
    for seed in 732 1732; do
        measure_tims_block relaxed "$key" "$seed" --previous "$prev"
    done
done
for i in 0 1 2 3 4; do measure_tims_block grid P04789 "$i"; done
for i in 0 1; do measure_tims_block grid P52270 "$i" --full; done
for i in 0 1 2 3; do measure_tims_block grid P60174 "$i"; done
python -B -S "$scripts/summarize_area_matches.py" "$work" | cmp - "$data/archive-summary.json"

check_tctim_opening() {
    python -B "$scripts/separate_tctim.py" "$prev" "$refs" "$voronota" "$work" "$@"
}
for pose in 1MO0 1TPD small; do
    for seed in 732 1732; do
        for i in 0 1 2; do check_tctim_opening "$pose" "$seed" --block "$i"; done
        check_tctim_opening "$pose" "$seed"
    done
done
for seed in 732 1732; do check_tctim_opening 1MO0 "$seed" --extend; done
for seed in 732 1732; do
    check_tctim_opening 1MO0 "$seed" --extend --root "$root" --control "$control"
done
for seed in 732 1732; do check_tctim_opening 1MO0 "$seed" --extend --overlaps; done
python -B -S "$scripts/summarize_area_matches.py" "$work" \
    --inputs "$data/tims-area-inputs.zip" --separation --previous "$prev" | cmp - "$data/summary.json"
```

## Execution and limits

The validation scripts extend BindingMT `44aa86d48dfd3b47f6a9e60ec730889202e4c849`.
The molecular provider was MolSysMT `2611a71c68424a6326d7b58f444412ec600627d3`.
The initial archive calculations used the source tree with stale editable
BindingMT metadata. The subsequent model identity checks used detached
checkouts and matching version metadata. No installed package qualification
follows from either. The shared `sources.json` retains script and native
digests, input sources and execution records.

On Ixtlilton each cell used Python 3.14.10, one logical CPU at nice 10,
one native thread per library and a monitored 13 GiB reserve. An early
11-row grid attempt on P52270 hit the 118 s wall limit after printing
ten rows. Both smaller blocks ran in full from the beginning. The
interrupted output contributed no observation.

The shared ZIP reproduced 22 observations byte for byte across three
blocks. These were seed 732 of P04789 and P52270 and grid block 1 of
P60174, including both members of the closest comparison. The temporary
adverse checks exercised the inclusive area threshold, both classification
boundaries, incompatible chemistry, System or seed and the interpolation
stop rule. Ten altered records were rejected, including missing and
duplicated trials, a changed denominator, changed input or offset,
missing separation row, incorrect match, identity mismatch, inconsistent
energy and altered overlap. The final offline reduction also checks both
steric populations. The following 39 focused tests passed.

```bash
python -B -m pytest --receptor=llm tests/test_interface_reference.py \
    tests/test_interface_energies.py tests/test_interface_same_axis.py \
    tests/test_reporting_protocol.py
```

These are local development checks. The complete suite, remote CI and
independent reception of this comparison remain outside this evidence.
