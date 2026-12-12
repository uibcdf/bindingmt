# Sensitivity of 1TCD burial on 2026-12-11

[BindingMT #101](https://git.uibcdf.org/MolI/bindingmt/issues/101) ·
[Comparison contract](../pending_proposals/mapped_interface_models.md#comparing-burial-across-sampling-densities) ·
[Worked notebook](../../examples/1tcd_interface_ensemble.ipynb) ·
[Original three frames](2026-12-11_interface_ensemble.md)

## What can we resolve?

The two proposed geometries retain all 116 original contacts. The small
changes in mean buried area depend on numerical sampling. The positive
endpoint still changes sign under a common rotation at 3,840 points per
sphere. The negative endpoint has positive changes in those four high-density
measurements, with sign reversals at both lower densities. These observations
leave a physical opening or closing unresolved. More points alone do not
establish convergence. Keep the contact and area observations separate.

The [notebook](../../examples/1tcd_interface_ensemble.ipynb) compares
two densities in the original orientation. For structure 0, the changes
are +0.003276 and +0.018638 nm². For structure 2 they are −0.010087 and
+0.005685 nm². Across those densities, the signed burial change reverses
for 14 and 15 of the original 71 groups respectively. Use
`bmt.compare_burial_sampling` on paired analyses of identical inputs.
The measurements below vary orientation in a separate experiment.

## Four orientations per density

Use the archived 3,850 heavy atoms of 1TCD, A then B. Structures 0 and 2
have coefficients −0.05 and +0.05 nm along the same signed mode. Structure 1
is the reference. Apply each archived A fit to its entire dimer and check
the aligned coordinate digests. Then rotate **all three frames together**
by the identity, a quarter turn about x, a 3–4–5 rotation about y or
an oblique rotation. Each matrix is in the corresponding report. No
further fit follows the rotation.

Compute atom SASA for A alone, B alone and AB in MolSysMT with cell lists,
a 0.14 nm probe, one CPU thread and no periodic boundaries. Burial is the
isolated area minus the corresponding area in AB. Use half the sum across
the two partners for mean burial per side. Subtract the reference within
each orientation and density before comparing the resulting changes.

| Points | Δ0 range (nm²) | Δ2 range (nm²) | Groups reversing sign, 0 / 2 | Median SASA time (s) |
| ---: | ---: | ---: | ---: | ---: |
| 240 | −0.021001 to +0.067301 | −0.010087 to +0.068106 | 43 / 39 | 3.90 |
| 960 | −0.036252 to +0.022836 | −0.026126 to +0.015142 | 30 / 30 | 10.62 |
| 3,840 | +0.009473 to +0.026563 | −0.011907 to +0.015832 | 12 / 11 | 37.28 |

Count a reversal only when the same group's signed change goes below
−10⁻¹² and above +10⁻¹² nm². This guard removes cancellation artifacts
from the flag. It has no effect on the stored areas. The fixed region
has 36 groups on A and 35 on B. The separate `combined_area` in the
summary tracks solvent exposure in AB. Its reversal counts are 36 / 40,
24 / 24 and 13 / 19. Timing covers the three SASA calls on the full
three-frame series per orientation, excluding setup and reduction.
These are four deterministic orientations on one system. The observed
ranges give neither confidence intervals nor error bounds.

## Independent area control

Two equal carbon spheres have expanded radius R = 0.31 nm using the
provider radius and the same probe. At separation d, each partner loses
a spherical cap of area 2πR max(R − d/2, 0). At 0.36, 0.37 and 0.70 nm
the exact losses are 0.25321237, 0.24347343 and 0 nm². The last case
retained zero within 10⁻¹² nm² throughout.

| Points | Largest absolute area error (nm²) | Largest absolute error in the 0.37 minus 0.36 nm change (nm²) |
| ---: | ---: | ---: |
| 240 | 0.005925 | 0.004707 |
| 960 | 0.002881 | 0.002191 |
| 3,840 | 0.001364 | 0.002212 |

The absolute area improved here. The paired change error increased
slightly at the final step. This simple geometry tests the definition
and numerical procedure. Its errors cannot calibrate a protein interface.

## Replay

Use the [original series and pinned environment](2026-12-11_interface_ensemble.md#retained-evidence).
The offline controls used BindingMT `bf4c04a9` with the following two
scripts from this increment. They verify the original manifest, atom
order, input and aligned digests and the reference region. In the original
orientation all 240- and 960-point mean and regional areas matched the
archived values within 10⁻¹² nm². Keep the pinned producer on the import
path when running the scripts. Use a fresh output directory and run
each orientation serially under the workstation limits.

```bash
series=/fast_data_2/MolI/bindingmt/local_data/1tcd-interface-series-2026-12-11
scripts=devguide/validation/data/template_complex_tims_2026-12-11
out=$(mktemp -d)
for orientation in original quarter_x tilt_y oblique
do
    python -B "$scripts/review_burial_sampling.py" "$series" "$orientation" "$out/$orientation.json" || break
done
python -B "$scripts/summarize_burial_sampling.py" "$out"
```

## Verification and next step

The candidate passed the [series selection](2026-12-11_interface_ensemble.md#source-and-test-scope)
with four added tests, 203 passed in 53.54 s. The new tests cover axes,
roundoff, an empty region, partial results and mismatched inputs. Every
scientific cell used one logical CPU, nice 10, a single native thread
and a monitored 13 GiB reserve. Full qualification and remote CI remain open.

TIMs independently reproduced the two original reports at `bf4c04a9`
and [the full comparison at `0ce915fd`](#independent-comparison-receipt).
[Praxis #21](https://git.uibcdf.org/MolI/praxis/issues/21) owns the proposed
protocol, selection and interpretation. Next, verify that its receiving
path preserves occurrence links, the proposal-only denominator, unresolved
area changes and the independent controls. BindingMT supplies measurements.

## Retained evidence

Use the [clean comparison producer](https://git.uibcdf.org/MolI/bindingmt/commit/0ce915fd8aad61c746e70814262938233ac3255b)
with its source and distribution version `0.4.0+73.g0ce915fd` and the
three sibling revisions and native hashes in the original series'
`sources.json`. This revision passed 203 tests in 50.14 s with zero skips and
ran all six code cells in validated notebook order in IPython in 43.83 s.
At each of the two densities both mean changes and all 71 group changes
for each proposal matched the original numbers exactly. A second process
repeated all six cells and matched the entire shared `sensitivity.json`
object, including the two analysis digests, in 41.82 s. Ruff and the
resource checks passed, including a fresh export with 91 runtime paths
and 719 installed-test files.

The [shared data](../shared_development_data.md) contain four orientation
files, `summary.json` with the independent two-sphere control,
`sensitivity.json` from the notebook and `sources.json` with execution
details. The four orientation files use the original runtime and the
scripts from the comparison producer. Elapsed times are observations
on this workstation. All seven files and the manifest were verified
under the shared `moli-users` group.

```bash
study=/fast_data_2/MolI/bindingmt/local_data/1tcd-burial-sensitivity-2026-12-11
printf '%s  %s\n' ad8c16977183df4892880a49b02589bf985a010390f0a3aaff08bd5e6ac5e89b \
    "$study/SHA256SUMS" | sha256sum --check
(cd "$study" && sha256sum --check SHA256SUMS)
```

After running the notebook at the comparison revision, inspect the
independent rotation summary and check the full paired report.

```python
import json

study = folder.parent / "1tcd-burial-sensitivity-2026-12-11"
assert sensitivity == json.loads((study / "sensitivity.json").read_text())
for entry in json.loads((study / "summary.json").read_text())["summary"]:
    print(entry["n_sphere_points"], [p["mean_side"] for p in entry["proposals"]])
```

## Independent comparison receipt

TIMs [confirmed in BindingMT #101](https://git.uibcdf.org/MolI/bindingmt/issues/101)
that all six notebook cells ran from the pinned NPZ at `0ce915fd`, with
MolSysMT `db49e9a3e`, ElastNetMT `fe78fcf` and Ackredit `7b4814d`.
Comparing the live 240- and 960-point analyses reproduced the entire
`sensitivity.json` object. The shared file has SHA-256
`d84434009eb7ce8411983027d2a27f6b9f3f47ef5f5e942981255ddef8793e7f`.

Both proposals retained 116 contacts. TIMs confirmed 14/71 and 15/71
group reversals and the reversal of mean change for structure 2.
They read the rotation summary without repeating those calculations.
Opening versus closing remains unresolved. TIMs found the current
measurement API sufficient for this check. The Praxis protocol still
requires its own implementation and tests.
