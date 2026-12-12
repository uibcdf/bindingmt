# Mechanical response of the 1TCD interface, 2026-12-12

**Decision.** Keep [BindingMT #102](https://git.uibcdf.org/MolI/bindingmt/issues/102)
experimental. We can measure how a declared spring change affects a
defined motion in this network. In two other complexes the RMS rank gave
weaker correlations with measured binding changes than counting contacts
did in every setting. There is no basis here for proposing energetic
hotspots or a new acceptance rule in Praxis.

## What moves

The [declared question](../pending_proposals/interface_mechanical_response.md)
uses structure 1 of the [1TCD archive](2026-12-11_interface_ensemble.md).
Its 116 interchain residue pairs at 5 Å without H span 71 residues.
Keep that set fixed and call its mean Cα distance Q. An increase means
opening **on Q**. This definition leaves intact the
[inconclusive burial result](2026-12-11_burial_sampling.md) on the earlier mode.

MolSysMT mapped the 3,850 atoms and 502 Cα nodes. ElastNetMT built an
anisotropic network on the whole dimer with unit springs and no PBC.
The vectorized solver used NumPy LAPACK. Require one component, six rigid
modes and 1,500 positive modes. The two cutoffs produced 7,984 and 14,520
springs. All 116 reference pairs were springs at both cutoffs.

- For each reference pair e, apply opposite unit coefficients along its
  axis, directed outward. The resulting vector fₑ has zero total force
  and torque. Their mean g is the gradient of Q.
- With H⁺ restricted to the stated positive modes, φₑ = gᵀH⁺fₑ measures
  the signed first-order response. C = gᵀH⁺g is the compliance under this
  distributed load and equals the mean of φₑ. These are normalized model
  coefficients without physical force or energy units.
- Contract the three Cartesian trials per site from `directional_response`
  with g. Compare every result with fₑᵀH⁺g from `respond_to_force`.
  Maximum discrepancy was 1.22 × 10⁻¹⁷ or less. A joint quarter turn
  about z changed responses by at most 2.00 × 10⁻¹⁷. Reversing g reversed
  displacement. Zero force gave exactly zero. Mode boundaries passed the
  degeneracy check.
- For each residue keep the signed mean and rank the RMS of incident φₑ,
  largest first with mean ranks for ties. Count signs outside ±10⁻¹².
  Compare with the number of reference pairs and that group's loss of
  accessible area at 960 points and a 1.4 Å probe. Ackredit records are in
  the network, directional, spring and reconstructed series reports.

| Cutoff (Å) | Modes | C | Pairs closing / 116 | Negative means / 71 | ρ with contacts | ρ with area | ρ with full rank |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 12 | 20 | 0.000073 | 35 | 6 | −0.093 | 0.059 | 0.419 |
| 12 | 50 | 0.000152 | 24 | 6 | 0.118 | 0.265 | 0.409 |
| 12 | all | 0.002861 | 0 | 0 | 0.116 | 0.082 | 1 |
| 15 | 20 | 0.000031 | 34 | 7 | −0.310 | −0.231 | 0.606 |
| 15 | 50 | 0.000038 | 22 | 6 | −0.294 | −0.192 | 0.620 |
| 15 | all | 0.001430 | 2 | 0 | −0.015 | −0.074 | 1 |

No pair was null. Between cutoffs Spearman ρ for the RMS rank was
0.529, 0.335 and 0.895 for 20, 50 and all modes. Nine, eight and zero
signed site means reversed. Six of the first ten full-spectrum sites
remained in the first ten. The two closing pairs at 15 Å illustrate why
an aggregate sign alone can hide a local response.

## Finite changes in stiffness

For each residue separately, multiply only its incident reference springs
by the stated factor and solve again for the same g with all modes.
Report 100 × (C′/C − 1). The original load and the atom axis stay fixed.

| Cutoff (Å) | Factor | Range (%) | ρ with RMS | ρ with spring count | ρ with slope magnitude |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 12 | 0.5 | +0.0453 to +2.2297 | 0.677 | 0.755 | 0.998 |
| 12 | 1.5 | −1.4076 to −0.0396 | 0.648 | 0.782 | 0.997 |
| 15 | 0.5 | +0.0094 to +1.2969 | 0.572 | 0.757 | 0.999 |
| 15 | 1.5 | −1.0475 to −0.0087 | 0.559 | 0.771 | 0.999 |

All 284 responses had the expected direction. Higher C means easier
motion along this coordinate under the same load. Lower C means harder
motion. This monotonicity follows from positive spring contributions.
For effect magnitudes the ranks between cutoffs had ρ = 0.940 for weakening
and 0.937 for stiffening. Factor 1 recovered C. Removing all 528 or 1,193
cross-chain edges left two components. Both controls returned
`invalid_network` with no compliance.

**Additional internal check.** For a common multiplier k on the selected
unit springs, differentiate the inverse on the fixed nonrigid subspace.
At k = 1 the slope of C′/C is −Σ φₑ²/C over those springs. This explains
why the number of contacts matters even at equal per-contact RMS.
The stored slopes fell between the two finite secants for all 142
site and cutoff combinations. The close rank agreement shares the
underlying network and cannot establish experimental performance.

## Finite displacements

The intended negative extreme at 12 Å did not exist. We used the minimum
positive response and the maximum, then followed **the same two pairs** at
15 Å. Group indices are zero-based on the original heavy-atom axis.
ElastNetMT translated residues along the response at signed Cα RMS
amplitudes −0.005, 0 and +0.005 nm. BindingMT measured all three frames
with the original 5 Å heavy-atom rule. Both RMSD directions, contact maps
and areas at 240 points are in the reports.

| Pair | Å | Linear ΔQ at + (nm) | Measured ΔQ at − / + (nm) | Lost, gained at − / + | B RMSD after fitting A at + (nm) |
| --- | ---: | ---: | ---: | --- | ---: |
| 75, 265 | 12 | +0.000074 | +0.000278 / +0.000428 | 0, 1 / 1, 1 | 0.007446 |
| 75, 265 | 15 | −0.000803 | +0.001208 / −0.000390 | 0, 0 / 1, 1 | 0.006119 |
| 68, 353 | 12 | +0.001344 | −0.001324 / +0.001363 | 0, 0 / 0, 0 | 0.010804 |
| 68, 353 | 15 | +0.001531 | −0.001502 / +0.001559 | 0, 0 / 0, 0 | 0.010393 |

At zero all 116 contacts returned. For 75, 265 at 12 Å the average of
the two endpoint changes was +0.000353 nm, larger than their half
difference of +0.000075 nm. Distance is convex along the displacement.
Here its curvature changes the interpretation of the negative endpoint.
For 68, 353 the motion changes Q while preserving every contact. These
are geometric probes without relaxation or a claim of physical accessibility.

## Comparison to independent measurements

Before reading affinity values, we reserved [1A4Y](https://www.rcsb.org/structure/1A4Y)
and [1A22](https://www.rcsb.org/structure/1A22) based on available structures
and row counts. Keep heavy atoms of amino acids on A and B in the deposited
structures. Compute all scores before joining to [SKEMPI 2.0](https://life.bsc.es/pid/skempi2/database/index).
The panel covers 583 and 372 nodes, 94 and 86 contact pairs and 78 and
66 contacting groups respectively. Both cutoffs gave one connected
component with six rigid modes in each case.

Use the PDB mutation field and the original author chain, number and amino
acid. Require one change to alanine, a unique mapped residue in contact,
explicit temperature and two positive uncensored numeric affinities.
Sabueso `binding_ddg@1` computes RT ln(Kmut/Kwt) in kcal/mol. A positive
change denotes weaker binding. The target is the median per site.
Each retained site had one measurement at 298 K. Keep the methods,
citations, literal values, exclusions and the construct note for 1A22
(G120R) in `comparison.json`. The axes match at the measured sites.
Equivalence of all assay backgrounds remains unverified.

| PDB | Rows | Multiple changes | Other change | Outside contacts | Temperature missing or assumed | Affinity missing or bounded | Sites |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1A4Y | 45 | 13 | 4 | 5 | 2 | 0 | 21 |
| 1A22 | 251 | 39 | 11 | 89 | 69 | 1 | 42 |

Each excluded row has one reason, the first failed requirement. Spearman
correlations compare higher RMS, counts and burial with higher ΔΔG.

| PDB | 12 Å, 20 / 50 / all | 15 Å, 20 / 50 / all | Contacts | Burial |
| --- | --- | --- | ---: | ---: |
| 1A4Y | −0.062 / −0.036 / 0.027 | −0.149 / −0.157 / 0.139 | 0.376 | 0.465 |
| 1A22 | −0.007 / −0.093 / 0.166 | 0.029 / −0.266 / 0.046 | 0.260 | 0.153 |

At 12 Å with all modes 1A4Y had 111 concordant and 99 discordant site
pairs. 1A22 had 487 concordant, 364 discordant and 10 tied pairs. The
latter RMS score slightly exceeded burial in this setting. Contact count
outperformed RMS throughout. Pair counts share sites and provide no
independent sample size.

**Post hoc check.** Splitting by publication and method gives unstable
results. At 15 Å with all modes the three 1A4Y strata gave 0.791
(SFFL, 11), −0.464 (SFPF, 7) and 0.500 (IASP, 3). The two 1A22 strata
gave 0.221 (SPR, 26) and −0.235 (IARA, 16). Methods and chain assignments
are confounded in 1A22. No subgroup informed the score or membership.
The two complexes offer an exploratory comparison with measurements.
They do not establish performance on a new target.

## Offline replay

The 22 input and result files live under
`1tcd-mechanical-response-2026-12-12/` in the [shared area](../shared_development_data.md).
Both directories have mode 2770 and files have mode 0660 under
`moli-users`. The retained PDB files are the original downloads.
Reuse the shared SKEMPI snapshot through a scratch link. Its SHA-256 is
`76f8e60d09eaa4f05fb265063886859a86895c0b2fb225e31fe82928a883972d`.
The 1TCD series manifest has SHA-256
`5a5242496a16eb8a4ef33d7aa5531c3b1fb5400fd113747acfabbe97268502c1`.

Use the scripts from this report's revision and the following library
sources for the calculations. The pinned runtimes were separate from
the working copy of these developer scripts. Retain the source and
distribution version stamps. See `sources.json` for hashes of the replay
scripts and native modules, dependencies, URLs and monitored cells.

| Library | Commit | Version |
| --- | --- | --- |
| BindingMT | `65cc5caa34c602c9e8b58fa10d34a0f42b1ba3a6` | 0.4.0+76.g65cc5caa |
| MolSysMT | `db49e9a3ea3f8cf5289bdbd37b69147016319b93` | 0.24.0+94.gdb49e9a3e |
| ElastNetMT | `fe78fcf995776a97b733b0f68d2a8f25cb1f499e` | 0.3.0 |
| Ackredit | `7b4814d2811a1e8e084db0dcd43056cc933617d3` | 0.12.2+6.g7b4814d |
| Sabueso | `2e95325ba33e129bf230c82bf7de63a000429c44` | 0.17.0+64.g2e95325b |

From the repository root, in Python 3.14.10 with assertions enabled,
use the [local resource policy](../local_development_resources.md).
Run the following cells serially with one logical CPU at low priority
and monitor memory. The archived run used CPU 13, nice 10, a 13 GiB
reserve and a 119 s per-cell cap. The lowest available memory recorded
in the 20 retained cells was 44,211,420 KiB. No cell was interrupted.

```bash
set -eu
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
export NUMBA_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 RAYON_NUM_THREADS=1
export PYTHONDONTWRITEBYTECODE=1
study=devguide/validation/data/template_complex_tims_2026-12-11
shared=/fast_data_2/MolI/bindingmt/local_data
saved="$shared/1tcd-mechanical-response-2026-12-12"
series="$shared/1tcd-interface-series-2026-12-11"
work=$(mktemp -d)
mkdir -p "$work/fixtures/skempi"
ln -s /fast_data_2/MolI/peptidemt/local_data/mdm2-p4-d74-method-review-2026-11-29/skempi_v2.csv "$work/fixtures/skempi/skempi_v2.csv"
(cd "$saved" && echo 'be24c7cb434f4906aaca6fd4499fb92f1f0e35b0eb96d5a8cde547c5d559a97b  SHA256SUMS' | sha256sum -c - && sha256sum --quiet -c SHA256SUMS)
python "$study/check_mechanics.py" "$saved" "$work/fixtures"
```

This replay reads the original panel predictions and does not solve a
network. It checks the full 1TCD summary and both experimental joins
for equality, independently recomputes 16 rank correlations, rejects
eight damaged records and checks two swapped partner assignments.
It passed on the shared copy. To rerun the producers use the same
variables and fresh output files, one command at a time.

```bash
out="$work/replay"
mkdir -p "$out/inputs"
ln -s "$saved"/inputs/*.pdb "$out/inputs/"
for cutoff in 12 15
do
    python "$study/mechanical_response.py" "$series" "$cutoff" "$out/$cutoff.json"
    for block in 0 1 2 3
    do
        python "$study/mechanical_response.py" "$series" "$cutoff" "$out/$cutoff-$block.json" --block "$block"
    done
done
python "$study/response_examples.py" "$series" "$out" rotation
for case_name in minimum maximum
do
    for cutoff in 12 15
    do
        python "$study/response_examples.py" "$series" "$out" "$case_name" --cutoff "$cutoff"
    done
done
python "$study/summarize_mechanics.py" "$out" > "$out/summary.json"
python "$study/response_panel.py" "$out" 1a4y
python "$study/response_panel.py" "$out" 1a22
python "$study/compare_mechanical_panel.py" "$out" "$work/fixtures"
python "$study/check_mechanics.py" "$out" "$work/fixtures"
```

For fresh solves compare maps and counts exactly, floating values with
tolerance and the sign checks above. The replay of saved data is exact
on the pinned stack. Keep a different producer or BLAS build separate.
Release task-owned scratch after review.

## Local checks and next step

The four files below passed 37 tests with Pytest Receptor. No full suite
or remote qualification was run for this developer study.

```bash
python -m pytest --receptor=llm -p no:cacheprovider tests/test_interface_ensemble.py tests/test_interface_changes.py tests/test_interface_same_axis.py tests/test_reporting_protocol.py
```

BindingMT should next freeze a second dimer with independent observed
conformations, specify the mapped contacts and Q before comparing them,
and check whether the local derivative describes the finite displacement.
A larger study with matched assay backgrounds would be required before
drawing energetic conclusions. Praxis retains interpretation and admission.
