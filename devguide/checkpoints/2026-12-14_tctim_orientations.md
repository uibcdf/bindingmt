# TcTIM orientations against held-out 1TCD

[Shape complementarity](https://git.uibcdf.org/MolI/bindingmt/issues/110) ·
[Contact areas](https://git.uibcdf.org/MolI/bindingmt/issues/117) ·
[Energy receipt](2026-12-14_interface_energies.md#tims-reception) ·
[Praxis review](https://git.uibcdf.org/MolI/praxis/issues/20)

**A low interaction energy and a high shape score can each accompany poor
recovery of the experimental interface.** This retrospective comparison
uses the eight archived TIMs P52270 orientations and both preparation
seeds. Each seed repeats hydrogen placement and relaxation from a common
parent. There is one target. We knew the contact and energy results
before measuring areas and Sc.

- The asymmetric-unit control (`crystal`) has a more negative interaction
  energy than `fine` by 112.27 and 3.26 kJ/mol for seeds 732 and 1732.
  Neither control reproduces a single 1TCD contact or shares any positive
  pair area with it. Both have measurable interfaces of their own.
- For seed 1732 the Sc difference `small − fine` goes from +0.003498
  to −0.003407 after rotating both dimers by 90° about Z. They recover
  109 and 16 contacts respectively. For seed 732 the other reversal
  is `1TPD − fine`, from +0.008499 to −0.000580. These are the only
  two strict sign reversals in 42 within-seed comparisons among seven
  parents with matching chemistry and System. These comparisons reuse
  geometries and are dependent.
- With seed 1732, 1MO0 and 1TPD recover 103 contacts each under AB.
  Their area overlaps differ (0.77049 and 0.75068). The 109 contacts
  of `small` coexist with a lower overlap of 0.74721. Contact counts
  and the distribution of contact area answer different questions.

**Next control.** Compare a discordant orientation and a near-reference
orientation with similar total contact areas, chosen independently of the
scores. Here even the largest of the discordant interfaces covers only
706.42 Å², while the smallest of the three near-reference series covers
1432.08 Å². Size alone separates those sets in this panel. Mapped
overlap needs a known reference. Its usefulness for comparing models
without a known structure remains untested. Keep the observables separate
and leave scientific admission to Praxis.

## Observations

Contacts use heavy atoms at 5 Å. Recovery is out of **116** reference
pairs. AB maps 1TCD chains A and B to the corresponding model chains.
BA exchanges the copies. Area is the full interchain Voronota contact
area. Both overlap columns use the ratio of the summed pairwise minima
to the summed maxima. Sc and overlap are dimensionless. The holdout itself
has 127 positive area pairs, 1471.71 Å² and Sc 0.66461 before and 0.66342
after rotation. It did not undergo the same relaxation as the proposals.

| Parent | Seed | Contacts | Recovered AB / BA | U (kJ/mol) | Area (Å²) | Overlap AB / BA | Sc | Sc at 90° |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1MO0 | 732 | 118 | 105 / 106 | −2232.21 | 1543.29 | 0.78188 / 0.77644 | 0.74298 | 0.74528 |
| 1MO0 | 1732 | 115 | 103 / 104 | −2241.26 | 1542.64 | 0.77049 / 0.77506 | 0.73991 | 0.73828 |
| 1TPD | 732 | 113 | 104 / 104 | −1955.19 | 1433.59 | 0.76230 / 0.75839 | 0.74192 | 0.74046 |
| 1TPD | 1732 | 113 | 103 / 103 | −2076.07 | 1432.08 | 0.75068 / 0.74599 | 0.72468 | 0.72621 |
| small | 732 | 117 | 103 / 103 | −1975.33 | 1486.69 | 0.72259 / 0.72191 | 0.72841 | 0.72965 |
| small | 1732 | 122 | 109 / 109 | −2046.99 | 1507.70 | 0.74721 / 0.73504 | 0.73135 | 0.72903 |
| fine | 732 | 54 | 16 / 16 | −547.08 | 671.17 | 0.05859 / 0.05845 | 0.73342 | 0.74104 |
| fine | 1732 | 60 | 16 / 16 | −586.18 | 706.42 | 0.05567 / 0.05554 | 0.72785 | 0.73244 |
| offset | 732 | 45 | 15 / 15 | −434.08 | 559.06 | 0.05061 / 0.04995 | 0.59901 | 0.60313 |
| offset | 1732 | 53 | 17 / 17 | −509.46 | 636.44 | 0.06112 / 0.06112 | 0.68057 | 0.67783 |
| medium | 732 | 41 | 13 / 13 | −374.55 | 537.32 | 0.04386 / 0.04382 | 0.58386 | 0.58445 |
| medium | 1732 | 45 | 14 / 14 | −405.53 | 564.83 | 0.04762 / 0.04727 | 0.66065 | 0.65610 |
| crystal | 732 | 8 | 0 / 0 | −659.35 | 177.96 | 0.00000 / 0.00000 | 0.40635 | 0.39370 |
| crystal | 1732 | 7 | 0 / 0 | −589.44 | 168.11 | 0.00000 / 0.00000 | 0.49593 | 0.49903 |

The two `large` preparations have different chemistry and System hashes
from the 14 above. TIMs reports a change in hydrogen placement on His48.
Retain the observations in their own stratum. Both have high Sc and
recover only four contacts.

| Parent | Seed | Contacts | Recovered AB / BA | U (kJ/mol) | Area (Å²) | Overlap AB / BA | Sc | Sc at 90° |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| large | 732 | 33 | 4 / 4 | −264.44 | 391.16 | 0.01464 / 0.01402 | 0.76393 | 0.76821 |
| large | 1732 | 32 | 4 / 4 | −268.69 | 394.95 | 0.01471 / 0.01431 | 0.77917 | 0.78133 |

1MO0 and 1TPD are template placements. The `crystal` control uses
the A/B orientation in the 1TPD asymmetric unit. It is separate from
the 1TPD placement using the biological assembly. The alternatives
started from the 1MO0 placement. All observations use the TcTIM sequence.

## What the replay checks

The [receiver](../validation/data/template_complex_tims_2026-12-11/review_tctim.py)
pins the five TIMs files, checks each H5MSM and JSON digest, and joins
the verified [energy reports](https://git.uibcdf.org/MolI/bindingmt/issues/116)
to the source by coordinates in **both** source and particle order.
It checks the chemistry and System against the TIMs receipt, the
provider digests, frame and state zero, original group records and
the full 5 Å contact list. The archived interaction U is the whole
AMBER14 nonbonded cross term including H, with a 1 nm nonperiodic cutoff
and reaction-field dielectric 78.3. The maximum absolute difference from
the TIMs OpenMM Reference column is 6.24 × 10⁻⁹ kJ/mol. This check
reuses the reported energies. It measures neither binding free energy
nor affinity.

- MolSysMT supplies the same ordered 3,850 heavy atoms to both geometric
  controls. The [area recipe](2026-12-14_interface_contact_areas.md#inputs-and-recipe)
  uses the entire dimer for occlusion, element vdW radii and a 1.4 Å probe.
  Each assignment matches 251 original groups per side in sequence
  order, checking every group ID and name. All 63,001 cells have
  correspondence, including known zeros. Each JSON retains the two
  assignments, atomic witnesses, denominators and recovered pairs.
- The [isolated C++ calculator](2026-12-12_shape_controls.md#what-was-compared)
  uses its own radius table, a 1.7 Å probe, 15 dots/Å² and a 1.5 Å
  trimming band. Both original and rotated coordinates are checked
  on the same atom axes. Only Sc is repeated under rotation here.
  Its trimmed area is a different quantity from the area in the table.
  No Python wrapper, relaxation or new orientation search ran here.
## Offline replay

BindingMT retains the [shared evidence](../shared_development_data.md)
for #110 and #117. Review it at provider selection. The two original
TIMs archive sets remain under TIMs custody. `P52270.zip` contains
only the 16 selected H5MSM files and 16 energy JSONs with their original
bytes, plus `index.json` pairing each input CSV row with its receipt
entry. Its SHA-256 is
`d337b6e80448c09402f67242ce05f982fafaa358abd8b21d38a5bab85828a378`.
The shared copy was checked through both data mounts with group
`moli-users`, directories 2770 and files 0660.

The [offline reduction](../validation/data/template_complex_tims_2026-12-11/summarize_tctim.py)
uses only the Python standard library and the adjacent `contact_areas.py`.
It recomputes the 32 mapped comparisons, checks both side sums,
distinct coordinate identities and chemistry strata, and reopens the
paired Sc values. Check the manifest before consuming the records.

```bash
set -euo pipefail
base=/fast_data_2/MolI/bindingmt/local_data
data="$base/tctim-orientations-2026-12-14"
scripts=devguide/validation/data/template_complex_tims_2026-12-11
(cd "$data" && printf '%s  SHA256SUMS\n' \
    f210fe6c0f1c3e70ab33146eaa05c21f54da7c813fdbd447a907eca1aed60811 \
    | sha256sum -c - && sha256sum -c SHA256SUMS)
python -B -S "$scripts/summarize_tctim.py" "$data" | cmp - "$data/summary.csv"
```

For the molecular replay use a fresh `work` directory, the
[verified Ubuntu executable](2026-12-14_interface_contact_areas.md#inputs-and-recipe)
in `voronota` and an authorized Rosetta checkout in `root` at
`fc9354ee62a3fdf4d91a294e25b95203d791af83`. Use one logical CPU at low
priority with native threads limited to one and memory monitored per
cell. Commands below run serially. The first cell computes the reference.
Later cells check its digest before reuse. The original TIMs
`devguide/evidence` directory can replace the ZIP argument.

```bash
bash "$scripts/sc_control/compile.sh" "$root" "$work/build"
mkdir "$work/results"
replay_tctim_batch() {
    python -B "$scripts/review_tctim.py" "$data/P52270.zip" \
        "$base/tims-invariant-anchors-2026-12-11/P52270.h5msm" \
        "$voronota" "$root" "$work/build/control" "$work/results" "$@"
}
replay_tctim_batch 732 small fine crystal
replay_tctim_batch 1732 small fine medium offset large crystal
replay_tctim_batch 732 medium offset large 1MO0 1TPD
replay_tctim_batch 1732 1MO0 1TPD
python -B -S "$scripts/summarize_tctim.py" "$work/results" | cmp - "$data/summary.csv"
```

## Execution and scope

The controls ran on Ixtlilton, Linux x86-64, Python 3.14.10, NumPy 2.5.5,
Pint 0.26.2, one logical CPU at nice 10 with a monitored 13 GiB reserve.
The four original cells took 52.79, 57.18, 58.66 and 37.15 s.
`sources.json` records the scripts, native digests, batches and file sizes.
The validation scripts extend BindingMT `789f0d5a`. The installed BindingMT
metadata was stale. No installed version or package qualification is
inferred. The energy producers were BindingMT `88f0e090` and MolSysMT
`2611a71c6`. The new measurements used a detached MolSysMT checkout at
that same revision with its own editable metadata and the recorded
native extension. The shared shape helper imports ElastNetMT through
the earlier study. No mode calculation is involved.

All 16 input tuples matched between the original and subset readers.
The reference and the three seed-732 controls in the first cell matched
byte for byte on repeat. The subset reproduced 1TCD and seed-1732
`small` and `fine` byte for byte. Fifteen temporary adverse checks rejected
a duplicate map, altered overlap, changed residue, missing recovered pair,
two crossed geometry reports and, on three cases each, a reversed particle
map, omitted contact or unverified model. The following 39 tests passed.

```bash
python -B -m pytest --receptor=llm tests/test_interface_reference.py \
    tests/test_interface_energies.py tests/test_interface_same_axis.py \
    tests/test_reporting_protocol.py
```

These are development controls. The full suite, remote CI, distribution
review and independent reception of this combined panel remain outside
this check. The [shape](../pending_proposals/interface_shape.md) and
[area](../pending_proposals/interface_contact_areas.md) proposals remain
open pending provider qualification and additional controls.
