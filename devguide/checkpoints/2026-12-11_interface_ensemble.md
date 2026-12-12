# Receiving a supplied TIM series on 2026-12-11

[BindingMT #101](https://git.uibcdf.org/MolI/bindingmt/issues/101) ·
[Measurement contract](../pending_proposals/mapped_interface_models.md#supplied-structure-series) ·
[Worked notebook](../../examples/1tcd_interface_ensemble.ipynb)

## Protocol boundary

Praxis owns a future end-to-end protocol. It would choose the chemical
preparation, model, modes, amplitude, sampling design and controls. It
would also decide whether proposals are admissible and whether an observed
difference warrants interpretation. The following exercise is a local
BindingMT receiving check. TIMs reproduced the original two reports.
The [density and rotation follow-up](2026-12-11_burial_sampling.md)
uses the same input archive.

[ElastNetMT #12](https://git.uibcdf.org/MolI/elastnetmt/issues/12) supplies
the signed basis, reconstruction, mapped structures and provenance.
MolSysMT owns structure extraction and molecular operations. BindingMT
measures the same two partners on the supplied structures. It reports
observed contacts, partner orientation, distances and accessible areas.
The fixed-region rules follow the [rigid controls](2026-12-11_interface_changes.md).
A protocol can keep generated-but-rejected proposals and reasons in its
own ledger. BindingMT counts only structures actually supplied to this call.

## Reopen the pilot

Use the existing `tims-invariant-anchors-2026-12-11/P52270.h5msm` original
in [shared development data](../shared_development_data.md). Its SHA-256 is
`40af13f83cd32034e99d52219513ae8def863a03fc7e82621c3d9edba79be9dd`.
The input to the notebook is a separate, pinned ElastNetMT archive
`1tcd-interface-series-2026-12-11/1tcd.npz`, SHA-256
`f44297278bf2921a6f77f039a2e9ea4d31cd143c11dc6230a4116bce0ed5eb94`.
Run the cells in order. To use another working directory set
`BMT_1TCD_SERIES` to the folder containing that exact archive.

The following recipe documents generation of the receiving fixture.
A new eigensolve may reverse the sign of an eigenvector or rotate a
degenerate basis. Keep a new archive separate and use the pinned one
for exact comparisons.

```python
import molsysmt as msm
import elastnetmt as enm

source = msm.h5msm.read("P52270.h5msm")
dimer = msm.extract(source, selection='atom_type != "H"')
model = enm.AnisotropicNetworkModel(
    dimer, selection='atom_name == "CA"', cutoff="12 angstrom", pbc=False,
)
samples = enm.traverse_modes(
    model, modes=[0], amplitude="0.5 angstrom", steps_per_direction=1,
    output_selection="all", max_structures=3, reconstruction="residue",
)
samples.save("new-series.npz")
```

The original atom map was the identity on 3,850 heavy atoms. All three
frames had state 0. Frame 1 matched the heavy reference geometry digest
`3d839df63dd6d76cf69b4232007f3e500d6afb2efb8b0b2e787b9a396e22c3b1`
from the 1TCD control. The other two frames translate each residue with
its Cα node. There was no relaxation, energy evaluation or validation of
the resulting local chemistry.

## Observations

Heavy-atom cutoff 5 Å and probe 1.4 Å. Changes are relative to the
central frame. Area is the mean buried area per partner in nm².
Signed displacements are coefficients in the saved basis, in nm.

| Frame | Coefficient | Contacts | B RMSD after A fit (nm) | Area at 240 | Change at 240 | Change at 960 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | −0.05 | 117 | 0.102173 | 14.951921 | +0.003276 | +0.018638 |
| 1 | 0 | 116 | 0 | 14.948644 | 0 | 0 |
| 2 | +0.05 | 116 | 0.102197 | 14.938558 | −0.010087 | +0.005685 |

Both proposals retain the same 116 original pairs. Only frame 0 adds
the complex-wide group-index pair [19, 336]. Its support is 1/2. The
reference is outside that denominator. At 960 points per sphere the
estimated area change of frame 2 changes sign. This observation does
not resolve opening or closing. The two proposals are dependent samples
of one signed mode and provide no thermal or temporal probabilities.

## Source and test scope

Python 3.14.10 with source-specific metadata and isolated caches.
ElastNetMT `fe78fcf995776a97b733b0f68d2a8f25cb1f499e` (0.3.0),
MolSysMT `db49e9a3ea3f8cf5289bdbd37b69147016319b93` and optional
Ackredit `7b4814d2811a1e8e084db0dcd43056cc933617d3`.
Existing native libraries had SHA-256
`239331ab70f7ac84202a39e3cac33e216be2fdc68ea6f0225404f57a05fc7e87`
for ElastNetMT and
`0a0d24ae5f1c15c47eae91b22a089ff2f2f5f25a66762825437786f6e3e4a78a`
for MolSysMT. This records the exact binaries used. No new native build
or package qualification was undertaken.

Use the [previous focused selection](2026-12-11_interface_changes.md#retained-report)
plus `tests/test_interface_ensemble.py`. The candidate passed 199 focused tests. The added tests exercise a middle
reference, reversed ID declarations, identical coordinates with distinct
identities, a proposal with zero contacts, missing geometry, partial area
coverage, a single reference and invalid input budgets and memberships.
Run cells serially on one logical CPU, nice 10, one native thread and a
monitored 13 GiB reserve. Remote CI and the full suite remain separate.

## Independent receiving

TIMs reported byte-for-byte agreement on both original reports in
[Praxis #21](https://git.uibcdf.org/MolI/praxis/issues/21) and
[BindingMT #101](https://git.uibcdf.org/MolI/bindingmt/issues/101).
It verified 116 retained pairs and support 1/2 for [19, 336].
The burial interpretation remains inconclusive. Praxis still owns
implementation and controls for its proposed protocol.
Record the source archive, mappings, settings, decisions and failed proposals
in the protocol. The choice of further modes or grids belongs there.
BindingMT remains responsible for the observable definitions and coverage.

## Retained evidence

The [clean producer](https://git.uibcdf.org/MolI/bindingmt/commit/bf4c04a922643ecb3f21b059f89e3eadfc277a07)
executed the five code cells of the validated notebook in order in
IPython. Use the four pinned checkouts from `sources.json` for an exact
replay. Their source, build and distribution versions matched. The
ElastNetMT archive owns the coordinates and signed basis. Both JSON
reports refer to it by SHA-256 and carry the same occurrence links,
chemical state, contact records, input geometry digests and orientation
measurements. The two Ackredit measurement digests matched the respective
inner scientific reports. The new directory was checked for group access
through `moli-users`.

```bash
series=/fast_data_2/MolI/bindingmt/local_data/1tcd-interface-series-2026-12-11
printf '%s  %s\n' 5a5242496a16eb8a4ef33d7aa5531c3b1fb5400fd113747acfabbe97268502c1 \
    "$series/SHA256SUMS" | sha256sum --check
(cd "$series" && sha256sum --check SHA256SUMS)
```

Compare the complete objects after running the notebook at the pinned
revisions with Ackredit available.

```python
import json

for points, result in [(240, analysis), (960, fine)]:
    with (folder / f"1tcd-{points}.json").open() as stream:
        assert json.load(stream) == result.to_dict()
```

A second clean process loaded the shared NPZ and reproduced both
complete JSON objects, including the method captures. The two notebook
runs took 45.6 and 47.3 seconds. The clean producer passed 199 focused
tests in 46.13 seconds with zero skips. Ruff checks and formatting passed.
The local resource inventory covered 90 runtime paths and 719 installed
test resources. Use the notebook at that revision for the five-cell run.
The current notebook includes a sixth cell for the new comparison.
