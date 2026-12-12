# Shape complementarity on 1YCR and 1TCD, 2026-12-12

[BindingMT #110](https://git.uibcdf.org/MolI/bindingmt/issues/110) ·
[First 1YCR study and proposed contract](../pending_proposals/interface_shape.md) ·
[1TCD mode and contact controls](2026-12-11_interface_ensemble.md)

## Question and decision

Can Sc distinguish two nearby geometries when both retain the original
interface? Keep this a development measurement. Both calculators can reverse
the order of the nearby 1YCR poses after rotating both proteins together.
A large displacement is distinguishable here. That example has steric
overlaps, so it cannot validate a ranking of plausible close alternatives.
Praxis owns interpretation and admission. No runtime engine, dependency,
public Sc API or acceptance rule was added.

**The two 1TCD proposals exchange rank in every profile after a common
quarter turn.** This direct endpoint comparison was added after inspecting
the paired reference changes. It is an exploratory diagnostic on the same
measurements. There is no new independent sample. Preserve both proposals
and the observed scores in [Praxis #21](https://git.uibcdf.org/MolI/praxis/issues/21).

| Sc of frame 2 minus Sc of frame 0 | Original | Common 90° z turn |
| --- | ---: | ---: |
| Python wrapper | −0.001002 | +0.002318 |
| Rosetta CPU, 5 dots/Å² | +0.001298 | −0.001394 |
| Rosetta CPU, 15 dots/Å² | −0.000717 | +0.002357 |
| Rosetta CPU, 30 dots/Å² | +0.001110 | −0.001492 |

## Differences from the reference

Each cell gives the minimum and maximum of the paired difference across
orientations. The two 1TCD endpoints are the −0.05 and +0.05 nm mode
coefficients. Negative values mean lower Sc than the original reference.

| Alternative | Python wrapper | C++ 5 | C++ 15 | C++ 30 |
| --- | ---: | ---: | ---: | ---: |
| 1YCR small | −0.002365 to +0.001252 | −0.004155 to +0.001161 | −0.002187 to +0.001095 | −0.001478 to +0.000171 |
| 1YCR large | −0.340703 to −0.332930 | −0.332376 to −0.323020 | −0.340832 to −0.332778 | −0.337343 to −0.333451 |
| 1TCD frame 0 | −0.003089 to −0.002491 | −0.002078 to −0.000974 | −0.002902 to −0.002444 | −0.002139 to −0.000494 |
| 1TCD frame 2 | −0.004091 to −0.000173 | −0.003472 to +0.000325 | −0.003620 to −0.000088 | −0.001986 to −0.001028 |

For 1TCD the frame 0 change keeps its sign in the tested panel. The
frame 2 difference in the original orientation goes from +0.000325 to
−0.003620 between 5 and 15 dots/Å². The original 1YCR reference scores
are 0.764353 for the wrapper and 0.764133 for C++ at 15. Small discrepancies
between implementations coexist with sensitivity to the sampling frame.

| Matched baseline and alternatives | Comparisons with C++ 15 | Maximum absolute ΔSc | Maximum absolute Δarea (Å²) | Maximum absolute Δdistance (Å) |
| --- | ---: | ---: | ---: | ---: |
| 1YCR, three poses × five orientations | 15 | 0.000909 | 0.068498 | 0.000774 |
| 1TCD, three frames × two orientations | 6 | 0.000243 | 0.013848 | 0.000537 |

## Adverse and symmetry controls

The study covers 21 panel entries plus four 1YCR controls, each through
the wrapper and three C++ densities. There were 96 numerical scores
from 24 of the 25 entries. The remaining entry was separated.

- Exchanging partners conserved the three aggregate values within 10⁻¹²
  and reversed the C++ side records. Translation by (1, −0.5, 0.25) nm
  changed Sc by at most 0.00001404 across profiles.
- With B moved 12 nm along x, MolSysMT found no interpartner pair within
  0.8 nm. All C++ radius assignments succeeded and neither side generated
  any dots at any density. The wrapper raised a ValueError about radii
  and missing dots. Keep the provider error and independent evidence
  of an empty patch separate. No score of zero is imputed.
- A forced contact at 0.01 nm gave 148 steric overlaps and wrapper Sc
  0.199639. Native, small and large 1YCR had 0, 0 and 27 overlaps.
  The 1TCD frames 0, 1 and 2 had 1, 1 and 2. MolSysMT measures these
  independently at a 0.04 nm overlap threshold without H. The counts
  stayed fixed across the common rotations.

## What was compared

The target is the dimensionless [Lawrence and Colman Sc](https://pubmed.ncbi.nlm.nih.gov/8263940/).
The first route uses the [shape-complementarity 0.2.0](https://pypi.org/project/shape-complementarity/0.2.0/)
array API, backed by sc-rs. The second runs the CPU calculation in the
Rosetta Commons source at `fc9354ee62a3fdf4d91a294e25b95203d791af83`.
[Rosetta describes its implementation](https://docs.rosettacommons.org/docs/latest/scripting_documentation/RosettaScripts/xsd/filter_ShapeComplementarity_type)
as a port of CCP4 SC. This provides a separate numerical implementation
for comparison. Shared algorithmic assumptions, possible common code
ancestry and similar sampling errors limit the independence of this test.
Neither output establishes ground truth.

- The [atom-only control](../validation/data/template_complex_tims_2026-12-11/sc_control/control.cc)
  calls the original `Init`, `AddAtom` and `Calc()` methods. The two
  calculator translation units, numeric headers and radius file are read
  unchanged from a local Rosetta checkout. [Support code](../validation/data/template_complex_tims_2026-12-11/sc_control/support.hh)
  provides streams, logging, timing and exception plumbing in isolation.
  Pose and Residue input paths abort on use. This is a restricted local
  numerical control. It does not qualify a Rosetta application, its
  preparation pathway, PyRosetta or a distributable engine. No Rosetta
  source, executable or radius library is vendored.
- Both calculators receive the same ordered coordinates in Å, atom names
  and group names from MolSysMT. The C++ reader carries group index + 1
  and the role ordinal. Its default vector type uses single precision.
  Each input digest covers the row count, ordered roles, groups, names
  and coordinates before internal rounding. The JSON keeps original
  zero-based atom, group and chain axes in the prepared systems. Exchanged
  inputs are ordered BA. Stored effective radii always follow AB.
- The C++ route records the radius for each submitted atom, solution on
  each side, dot counts, trimmed area and median distance. Settings are
  5, 15 and 30 dots/Å², 1.7 Å probe, 1.5 Å peripheral trim, 8 Å separator,
  weight 0.5, distance bin 0.02 Å and normal bin 0.02. It uses
  `sc_radii.lib`. Mean directional Sc and distance and summed area must
  reproduce the reported totals. The Rust wrapper reports counts, overall
  Sc, trimmed area and median distance. It leaves the effective radii,
  directional samples and density unknown. C++ at 15 is its default
  comparison point. This does not imply identical hidden settings.
- One state, index 0, no hydrogens, Cartesian coordinates and no sampling
  of side chains. The 1YCR reference has 705 and 113 heavy atoms on the two
  chains. The small and large moves of B are (0.01, −0.02, 0) and
  (0.1, −0.2, 0) nm. The 1TCD frames each have 1,925 atoms per side.
  The [archived reference A fits](2026-12-11_burial_sampling.md#four-orientations-per-density)
  move each whole dimer before common rotation. The middle frame is the
  reference. Both proposals retain all 116 original contact pairs.
- Use the identity and a 90° rotation about z for both systems. For 1YCR
  also use the x quarter turn, y tilt and oblique rotation of the area
  study. Apply each matrix to all partners and alternatives. Subtract
  each reference at the very same orientation and setting. The observed
  ranges describe these finite panels only. The sign flag ignores values
  within 10⁻¹² of zero. It gives no scientific resolution threshold.

## Original Rosetta test caveat

The pinned `source/test/core/scoring/sc.cxxtest.hh` expects 271 atoms
per partner. Its `sc_NNQQNY.pdb` supplied 270 per side in the MolSysMT
heavy-atom trial. Direct atom input at 15 dots/Å² gave 0.714775, 950.143 Å²
and 0.500803 Å. Quick mode gave 0.720340. All four scalar comparisons
were within the upstream test tolerances. The upstream
atom-count condition fails for this route. The difference in preparation
is unresolved. We excluded the fixture from the matched panels, without
guessing the identity or coordinates of the extra atoms.

## Replay the calculators

Use an authorized local Rosetta source checkout and the
[original 1TCD dependencies and native hashes](2026-12-11_interface_ensemble.md#source-and-test-scope).
The runtime here used BindingMT `93e93d49c8459d6e797be88dc3b2fdc4c359b1bb`,
MolSysMT `db49e9a3e`, ElastNetMT `fe78fcf` and Ackredit `7b4814d`,
with source and distribution metadata for those revisions.
Use the two Python scripts and C++ driver from this checkpoint with
that runtime. Keep the [pinned wheel](../pending_proposals/interface_shape.md#execution-record)
in a disposable import overlay. Neither the wheel nor Rosetta is needed
to inspect the JSON. The input SHA-256s are
`d8f23749da9ec22da2e17bb31c33803e3db6123233cd0404bdc005111196e7a3`
for the MolSysMT 1YCR PDB and
`5a5242496a16eb8a4ef33d7aa5531c3b1fb5400fd113747acfabbe97268502c1`
for the 1TCD series manifest. The latter pins the NPZ, signed basis
and the reports with input and aligned coordinate digests.

The [runner](../validation/data/template_complex_tims_2026-12-11/compare_shape.py)
requires Python assertions. Run each command serially under the local
resource controls with one logical CPU, one native thread and a monitored
memory reserve. Use a fresh task-owned scratch directory. The build only
creates an atom-level control executable and temporary include paths.

```bash
scripts=devguide/validation/data/template_complex_tims_2026-12-11
root="$HOME/repos@others/rosetta"
series=/fast_data_2/MolI/bindingmt/local_data/1tcd-interface-series-2026-12-11
work=$(mktemp -d)
mkdir "$work/data"
bash "$scripts/sc_control/compile.sh" "$root" "$work/build"
python -B "$scripts/check_sc_reference.py" "$root" "$work/build/control" "$work/data/upstream.json"
for rotation in original quarter_z quarter_x tilt_y oblique
do
    python -B "$scripts/compare_shape.py" 1ycr "$rotation" "$root" \
        "$work/build/control" "$series" "$work/data/1ycr-$rotation.json" || break
done
for rotation in original quarter_z
do
    for frame in 1 0 2
    do
        python -B "$scripts/compare_shape.py" 1tcd "$rotation" --frame "$frame" \
            "$root" "$work/build/control" "$series" "$work/data/1tcd-$rotation-$frame.json" || break 2
    done
done
python -B "$scripts/summarize_shape.py" "$work/data" > "$work/data/summary.json"
```

## Retained evidence and offline checks

The BindingMT maintainers retain the small JSON reports under
[shared development data](../shared_development_data.md) for #110.
Recheck at provider selection. The data directory is group-accessible
to `moli-users`. Keep the original sources outside this evidence set.

```bash
data=/fast_data_2/MolI/bindingmt/local_data/shape-controls-2026-12-12
printf '%s  %s\n' 9ac9a2e3810003333d96a82bf86a7672bda883a706fc21dc2782c11c98c6218e \
    "$data/SHA256SUMS" | sha256sum --check
(cd "$data" && sha256sum --check SHA256SUMS)
scripts=devguide/validation/data/template_complex_tims_2026-12-11
python -B -S "$scripts/summarize_shape.py" "$data" | cmp - "$data/summary.json"
```

The [standalone summary](../validation/data/template_complex_tims_2026-12-11/summarize_shape.py)
requires only the Python standard library. Inspect
`summary.json → 1tcd → frame_2_minus_frame_0_sc` for the paired endpoint
comparison. Each `delta_sc` vector follows `orientations`. Each
`density_delta_sc` vector follows 5, 15, 30 dots/Å².
The eleven orientation and frame files preserve submission digests, axes,
transformations, C++ effective radii and side records and the error on
separation. The defaults of the Rust wrapper remain unverified.
`upstream.json` records the separate fixture mismatch. `sources.json`
pins the scripts, runtime checkouts, libraries, compiler and cell resources.
The raw source of coordinates remains the pinned PDB and the 1TCD archive.

Local Linux x86-64 with Python 3.14.10, GCC 15.2.0 and an Intel Xeon
E5-2630 v4. Each cell ran serially on one logical CPU at nice 10 with
one native worker, a monitored 13 GiB reserve and peak RSS 440,000 KiB.
A second scratch build produced the same control executable SHA-256
`97fc24b70c486a11f3a0244057fd6a5df78b0785b6c6972d7f316e061a5b421e`.
The seven original-orientation 1YCR rows reproduced byte for byte.
Six temporary negative controls changed an atom axis, returned count,
aggregate score, frame ID, executable identity or rotation matrix. The
offline reduction rejected each. The following selection passed 37 tests
in 25.74 s without skips.

```bash
python -B -m pytest --receptor=llm tests/test_interface_reference.py \
    tests/test_interface_ensemble.py tests/test_interface_same_axis.py
```

## Next decision

BindingMT owns the measurement and the assessment of unresolved differences.
Review the response to [TopoMT #150](https://git.uibcdf.org/MolI/topomt/issues/150)
for exposed surface samples, normals, areas, ownership and trimming.
An engine proposal still needs reproducible provider settings, full
provenance and distribution review, qualified empty-patch behavior,
and independent calibration on additional non-overlapping poses before
ranking. The [planned receiving boundary](../pending_proposals/interface_shape.md#proposed-receiving-boundary)
remains experimental. The full suite, remote CI, release qualification
and independent protocol reception were outside this check.
