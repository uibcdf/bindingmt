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

## Retained report

At [BindingMT 26841b73](https://git.uibcdf.org/MolI/bindingmt/commit/26841b73a7aa3189ed200835e63dfef22c225dd2),
the clean source replay produced `1tcd.json` and a second process matched
the entire JSON object, including the Ackredit capture. In the shared
`local_data/interface-changes-1tcd-2026-12-11/` directory,
`sources.json` records matching Git, distribution and build versions for
BindingMT, MolSysMT and Ackredit. The directory and both files were
verified for group access through `moli-users`.

```bash
receipt=/fast_data_2/MolI/bindingmt/local_data/interface-changes-1tcd-2026-12-11
printf '%s  %s\n' 7053581a54e0b66c24eb7d78152c6a1039bc25195bc2cf2453edb73556c9b865 \
    "$receipt/SHA256SUMS" | sha256sum --check
(cd "$receipt" && sha256sum --check SHA256SUMS)
python -B "$script" "$input" --track-attribution --check "$receipt/1tcd.json"
```

The report's SHA-256 is
`9c8daf7593bd58b550dff1a067d728220b61750418816d574860963cee948289`.
The capture records
`0709526128bd69ea858d97f6bf1f526fcd8358243d8ba2234e66065512409027`
for the compact scientific JSON before attribution. The two replays
took about 22 seconds each on one CPU. Loading the saved file with
`json.load` requires no provider and creates no new credit.

The clean implementation revision passed 187 tests in 43.35 s, zero
skips. Ruff checks and formatting passed. The current and exported
inventories matched 89 runtime paths and 719 installed-test resources.
For the same focused selection use the environment above and run

```bash
python -B -m pytest --receptor=llm -p no:cacheprovider \
    tests/test_interface_changes.py tests/test_interface_same_axis.py \
    tests/test_interface_reference.py tests/test_template_complex.py \
    tests/test_rigid_body.py tests/test_argument_contracts.py \
    tests/test_public_exceptions.py tests/test_reporting_protocol.py \
    tests/test_support_contracts.py tests/test_bootstrap.py \
    tests/test_interface_contacts.py::test_exact_contacts_distances_groups_and_actual_owner_calls \
    tests/test_interface_contacts.py::test_completed_zero_and_independent_empty_footprint \
    tests/test_interface_burial.py::test_cell_list_matches_all_three_contexts_and_reopens \
    tests/test_interface_burial.py::test_cell_list_explicit_limits_no_silent_fallback
```
