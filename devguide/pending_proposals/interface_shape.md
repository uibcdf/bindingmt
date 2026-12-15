---
summary: Scope a traceable shape complementarity measurement and test rigid-motion sensitivity.
issue: https://git.uibcdf.org/MolI/bindingmt/issues/110
status: partial
opened: 2026-12-11
closed:
verification: measured
area: [interoperability, scientific-validation, public-api]
guard: devguide/validation/data/template_complex_tims_2026-12-11/probe_shape.py
normative:
blocked_by: []
supersedes: []
---

# Shape complementarity on binary interfaces

[BindingMT #110](https://git.uibcdf.org/MolI/bindingmt/issues/110) asks
whether two proposed partners pack well together. This is a feasibility
study. **Defer a public Sc profile and any ranking.** A quarter turn of
both partners reverses the order of a close comparison in the first
provider trial. The binding question stays in BindingMT and admission in
[Praxis #19](https://git.uibcdf.org/MolI/praxis/issues/19).

## Comparable area on 2026-12-14

The [TIMs review](../checkpoints/2026-12-14_candidate_review.md#tims-review)
puts further Sc development on hold. Retain the measurements for diagnostics.

The [area matching study](../checkpoints/2026-12-14_tims_area_matching.md)
tested the archive before measuring new shape values. Interface size
already distinguishes the near and discordant groups there. Keep the
artificial opening test as a sensitivity check. An independent set with
comparable areas and preparations is still needed to evaluate Sc.

## Archived TcTIM orientations on 2026-12-14

The [paired study](../checkpoints/2026-12-14_tctim_orientations.md)
used the isolated C++ control at 15 dots/Å² on 16 relaxed geometries and
1TCD. Sc order changed under a common quarter turn in 2 of 42 within-seed
comparisons of like chemistry. One reversal involved recovery of 109
versus 16 reference contacts. Keep the paired measurements and sampling
settings available alongside any future provider comparison.

## Matched numerical control on 2026-12-12

The [two-calculator study](../checkpoints/2026-12-12_shape_controls.md)
sent identical ordered heavy atoms to the existing Python candidate and
an isolated atom-only driver using Rosetta's C++ calculators. This adds
a numerical cross-check and three C++ sampling densities. The original
Rust route still hides effective radii, density and trimming. The C++
driver is a development control with a separately supplied source tree.
Neither route is an adopted engine.

On 1YCR the small relative displacement can reverse sign across five
orientations even at 30 dots/Å². Agreement on the original score therefore
cannot justify a close ranking. Keep the steric observations separate.
For the distant pair the C++ control reports zero dots after all radii
were assigned. The Python candidate still raises a provider error.
The [control record](../checkpoints/2026-12-12_shape_controls.md)
includes the 1TCD signed mode. The two endpoints exchange rank after a
common quarter turn in all four profiles. No result supplies a universal
tolerance.

The next decision depends on a surface provider that exposes its settings
and original maps, the response in
[TopoMT #150](https://git.uibcdf.org/MolI/topomt/issues/150) and a
separate provenance and distribution review. Keep this proposal open.

## The 1YCR control

Run the [developer probe](../validation/data/template_complex_tims_2026-12-11/probe_shape.py)
on the pinned [1YCR input](../checkpoints/2026-12-11_reference_interface.md#what-was-held-out).
It selects the two whole chains without H in MolSysMT, one structure,
705 and 113 atoms. It passes coordinates in Å, residue names and atom
names to the provider's array API with parallelism disabled. Returned
counts agreed with submitted counts for every numeric case. Steric
counts are a separate MolSysMT #737 measurement with a 0.04 nm diagnostic
threshold. The values below describe the candidate backend only.

| Case | Provider Sc | Trimmed area (Å²) | Steric overlaps |
| --- | ---: | ---: | ---: |
| Original | 0.764353 | 957.48 | 0 |
| Exchanged roles | 0.764353 | 957.48 | 0 |
| Joint translation | 0.764353 | 957.48 | 0 |
| Joint rotation, 90° about z | 0.768582 | 951.12 | 0 |
| Joint rotation and translation | 0.768582 | 951.12 | 0 |
| B shifted by (0.01, −0.02, 0) nm | 0.765049 | 935.78 | 0 |
| Same shift followed by joint rotation | 0.766218 | 930.03 | 0 |
| B shifted by (0.1, −0.2, 0) nm | 0.423850 | 814.26 | 27 |
| One contact forced to 0.01 nm | 0.199639 | 683.58 | 148 |
| B separated by 12 nm along x | exception | unavailable | 0 |

For the combined rigid motion the [reference operation](../archive/reference_interface.md)
confirmed Fnat 1 and interface RMSD below 1e−10 nm. The provider's
unperturbed score changed by +0.004230 with rotation. The effect of the
small B displacement was +0.000697 in the original frame and −0.002365
after the same rotation. This falsifies a reliable ranking of this pair
from one sampling orientation. The calculation does not isolate the cause.
Translation alone changed the value by less than 1e−14.

For well-separated partners the provider raises a ValueError mentioning
both radii and missing surface dots. An arbitrary radius or parsing error
must remain a technical failure. Establish an empty patch independently
before reporting the measurement as undefined.

## Independent evidence and limits

The [Lawrence and Colman statistic](https://pubmed.ncbi.nlm.nih.gov/8263940/)
is the target. The [HDM2–p53 comparison accompanying Figure 5](https://onlinelibrary.wiley.com/doi/pdfdirect/10.1002/cbic.200500452#page=6)
reports 0.76 for the natural ligand. The original pose agrees at the
published two decimals. This is a coarse literature check. The paper does
not establish that our atom inventory, radii and sampling settings match.
Comparing the Python wrapper to its own Rust kernel cannot supply an
independent implementation. Neither a [CCP4 SC](https://www.ccp4.ac.uk/html/sc.html)
executable nor PyRosetta was available in the first test environment.
The later comparison above used a separate C++ atom input path.

The [PyPI release](https://pypi.org/project/shape-complementarity/0.2.0/)
declares MIT for the wrapper. The inspected source locks sc-rs tag v1.0.0
at `befcc6cf2d8d143ffd56219f9c92aff67485ad93`. The wrapper reports the
score, median distance, trimmed area and atom counts. This route does
not expose sampled points, normals, per-atom radius choices, patch
membership or convergence controls. Verify provenance and redistribution
terms for the complete implementation separately before adoption.

## Proposed receiving boundary

For a future `calculate_interface_shape` operation on a binary
`BindingInterface`, require explicit selections, source and frame, chemical
state, hydrogen policy, method, provider and a bounded sampling configuration.
First verify the complete ordered mapping to the original molecular system.
Return a versioned measurement with the following evidence.

- Keep the chain, group and atom axes, reference geometry digest, provider
  version and binary identity, original output, units and any transforms.
- Record the molecular surface definition, probe and atomic radii, fallback
  decisions, sampling density, trimming, sample counts and area on each side.
  Record direction-specific statistics where the method supplies them.
- Preserve the dimensionless statistic, median distance and surface area
  with explicit units. Keep steric overlap observations separate. Report
  incomplete coverage, undefined patches, unavailable providers, exhausted
  budgets and execution errors distinctly. Preserve saved evidence without
  requiring a live backend.
- Before exposing the operation, compare independent implementations across
  identical atom maps. Repeat rotations and refinements of the sampling on
  both members of each comparison. Establish an empirical uncertainty before
  interpreting differences. Avoid a universal threshold or binding probability.

Consult [TopoMT #150](https://git.uibcdf.org/MolI/topomt/issues/150) on
surface patches, normals, sampling and their source maps under
[MolSysSuite #126](https://git.uibcdf.org/MolI/MolSysSuite/issues/126).
MolSysMT confirmed that its accessible-area operations at `1d22aff13`
do not deliver these excluded-surface data. MolSysMT owns the molecular
axes, geometry, state and radius queries. No reusable surface kernel is
introduced in BindingMT or Praxis. An eventual optional provider needs
the [suite engine review](../../MOLSYSSUITE_GUIDE.md#optional-engines-and-external-methods).
The present script adds no runtime dependency.

## Execution record

The local Linux x86-64 probe used Python 3.14.10, BindingMT `2fd2a2eb`,
MolSysMT `3b7b8bcdf` with the [pinned native extension](../checkpoints/2026-12-11_praxis_interfaces.md#execution-and-limits),
NumPy 2.5.5, pandas 3.1.1 and Biopython 1.88.
Use the PyPI 0.2.0 cp310-abi3 manylinux2014 x86-64 wheel in disposable
scratch. SHA-256 of the wheel is
`ce7431b9fc9b06eb9f473d6a3f71906f6800d2f01b7e34fa17c8b2bd6c4d5541`.
The inspected source archive SHA-256 is
`3ec68d67d2c69957b3612153b86bebadb8be1bab1b74028a549f9f4721f62fe2`.
The extension SHA-256 is
`b65ef00221273f4f319c5473c08473d9d57a8ba3add7552524357d852e09354c`.

```bash
python -B devguide/validation/data/template_complex_tims_2026-12-11/probe_shape.py
```

The ten cases ran serially with one logical CPU, nice 10, one native
worker, a monitored 13 GiB available reserve and peak RSS 384552 KiB.
This first run lacked a same-input comparison. No remote run or release
qualification has been performed for this provider.
