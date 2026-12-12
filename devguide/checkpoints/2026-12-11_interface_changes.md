# Following the same interface on 2026-12-11

[BindingMT #101](https://git.uibcdf.org/MolI/bindingmt/issues/101) ·
[API and fields](../pending_proposals/mapped_interface_models.md#fixed-reference-region) ·
[Offline replay](../validation/data/template_complex_tims_2026-12-11/review_interface_changes.py)

The first question is whether apparent changes belong to the interface or
to the observer's coordinate frame. The second is what remains measurable
when some original contacts disappear. BindingMT now answers both for
same-axis protein copies. Admission and interpretation remain with Praxis.

## Original and controlled displacement

Use `tims-invariant-anchors-2026-12-11/P52270.h5msm` in the
[shared area](../shared_development_data.md), SHA-256
`40af13f83cd32034e99d52219513ae8def863a03fc7e82621c3d9edba79be9dd`.
The script reads the prepared 1TCD template with MolSysMT, removes hydrogen
and verifies the 3,850-atom A/B system. This control starts from the
template itself. The separately placed TcTIM candidates have other coordinates.

At 5 Å the reference has 116 contacting residue pairs covering 36 groups
on A and 35 on B. Each group's exposure includes all its heavy atoms in
the complete heavy-atom complex. Burial uses MolSysMT's native
[Shrake–Rupley method](https://doi.org/10.1016/0022-2836%2873%2990011-9)
with element vdW radii, a 1.4 Å probe, 240 points per sphere and no PBC.

| Motion | Retained / lost / gained | Mean change in minimum distance (nm) | Mean burial per side (nm²) | Exposed region A / B (nm²) |
| --- | ---: | ---: | ---: | ---: |
| Original | 116 / 0 / 0 | 0 | 14.948644 | 10.187996 / 8.728330 |
| Joint rotation and translation | 116 / 0 / 0 | 0 within 1e-10 | 14.948644 | 10.187996 / 8.728330 |
| B displaced by 0.1 nm | 92 / 24 / 3 | +0.046549 | 13.582580 | 11.449257 / 10.113165 |

The joint control rotates 90° around z and translates by (0.3, −0.4, 0.5)
nm. A single backbone fit on A returns both chains to the input reference
frame for surface sampling. All reported area deltas vanish within 1e-10 nm².
The reference frame matters because the finite sphere grid has a preferred
orientation. Changing the reference or sampling density may change an estimate.

The relative control translates only B along the A to B heavy-atom centroid
direction by (−0.028860385, 0.060847999, −0.073922928) nm. The measured
B RMSD after fitting A is 0.1 nm. All 116 original pairs contribute to the
mean change, including 24 whose closest atoms now exceed 0.5 nm. No minimum
distance changes by more than the displacement. The exposed areas increase
on both sides. The 3 gained pairs leave the original region unchanged.
These controlled observations supply no evidence of equilibrium weights,
a physical opening pathway, a channel bottleneck or binding affinity.

## Reproduction

Use Python 3.14.10 and source-matched build stamps and package metadata.
MolSysMT was `db49e9a3ea3f8cf5289bdbd37b69147016319b93`, with existing
native extension SHA-256
`0a0d24ae5f1c15c47eae91b22a089ff2f2f5f25a66762825437786f6e3e4a78a`.
The optional provider was Ackredit `7b4814d2811a1e8e084db0dcd43056cc933617d3`.
The two commands run serially with the workstation limits. Use a new
output path in task-owned scratch for the first command.

```bash
script=devguide/validation/data/template_complex_tims_2026-12-11/review_interface_changes.py
input=/fast_data_2/MolI/bindingmt/local_data/tims-invariant-anchors-2026-12-11/P52270.h5msm
python -B "$script" "$input" --track-attribution --save "$scratch/1tcd.json"
python -B "$script" "$input" --track-attribution --check "$scratch/1tcd.json"
```

Omit `--track-attribution` from both commands for a scientific replay
without Ackredit. Exact JSON includes producer versions. Changing source
versions requires a separate report. The portable capture uses the Ackredit
0.9 API or later. It credits the method and executed software once per
completed comparison. The test exercises two results in one enclosing
capture, an empty region, detached references and a fresh reader without
new credit. An isolated interpreter with no importable Ackredit returned
the same measurements. Injected provider failure retained them with
`BMT-W004`, including with promoted warnings.

## Local checks and scope

The first metadata check exposed a stale editable distribution missing
the current h5py requirement. Temporary source-specific metadata reconciled
the source, build and distribution without altering the shared installation.
The focused candidate passed 187 tests using one logical CPU, nice 10,
one native worker and a monitored 13 GiB host reserve. The
[small control](../../tests/test_interface_changes.py) checks the analytic
minimum distances, complete separation and joint motion, missing inputs,
undefined fits, unusable surfaces and a single alternative unit policy.
Remote CI, the full suite and package qualification remain separate.

BindingMT owns the method and this local control. Independent receiving of
these changes is pending. The next ensemble step needs identified proposals
and sampling evidence from
[ElastNetMT #12](https://git.uibcdf.org/MolI/elastnetmt/issues/12).
Keep each measurement associated with its generator record before adding
any cross-proposal statistic. Pocket geometry belongs to
[TopoMT #154](https://git.uibcdf.org/MolI/topomt/issues/154).
