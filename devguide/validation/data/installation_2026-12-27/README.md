# Reproducing the private 0.5.0 installation on Linux

[BindingMT #45](https://git.uibcdf.org/MolI/bindingmt/issues/45) ·
[Source qualification #7](https://git.uibcdf.org/MolI/bindingmt/issues/7) ·
[Original tag and limits](../../../releases/0.5.0.md)

On 27 December 2026 we reproduced the original 257 visible Python
distributions on Ixtlilton, including their metadata digests. Seven
provider versions were stale. An eighth provider had the right version
but read its distribution metadata from the shared environment.

We kept BindingMT `e4bba9a4`, the two private wheels, native MolSysMT
extension and nine site inputs fixed. After preparing provider metadata
in disposable clones, we repeated the checks in an offline Python
3.14.10 installation with 174 visible distributions. Source and installed
inventories matched by version and metadata SHA-256. Both passed
`pip check` and the provider check.

| Isolated selection | Passed | Skipped |
| --- | ---: | ---: |
| Source, 11 PharmacophoreMT and 15 TopoMT site cases | 26 | 0 |
| Installed wheel, same site cases | 26 | 0 |
| Installed wheel, H5BDM controls | 18 | 0 |
| Installed wheel, interface search, support and public exceptions | 136 | 0 |

The 180 installed cases used an isolated import path. Site and H5BDM
runs used the original 719 support files. PyUnitWizard reported Pint,
nm and ps. Both candidate and solvent preflights matched their earlier
reports. Offline Foldseek replay covered 310 comparisons and 420 chain
alignments. No engine, GUI, full suite or hosted job ran in this review.
The original 4,559 passes belong to the [tag environment](../source_0_5_0_2026-12-27/README.md).
The reduced installation omitted optional `beartype` runtime checks.

## Verify offline

From the repository root or a clean export, use `MolI_dev@3.14` with
Pytest Receptor 1.2.2. The verifier reads receipts, checks hashes and
matches test identities and outcomes across JUnit and the event streams.

```bash
data=/fast_data_2/MolI/bindingmt/local_data
review=devguide/validation/data/installation_2026-12-27
python -I -B "$review/verify.py" "$data"
```

The [shared directory](../../../shared_development_data.md)
`installation-0.5.0-20261227/` has 103 files listed in `SHA256SUMS`.
Its manifest SHA-256 is
`f9e49ae6055c65140660c83a1df2a5e68fc3d4921e564f633553bd1c0e5d3e13`.
`run.json` references another 38 paths in earlier verified receipts.
Both mounts were checked with `moli-users` access. BindingMT retains
the record for [#45](https://git.uibcdf.org/MolI/bindingmt/issues/45)
and will review it before replacing the private Linux installation.
Task environments, local clones, package caches and generated files
are disposable. Machine paths in the logs identify the original run.

## Provider identity

[providers.json](providers.json) pins the eight staged packages, base
tags and tag targets, generated versions and two digests per package.
`metadata/<package>/result.json` also records the source subtree,
build requirements and tracked changes. We ran setuptools 84.2.1
metadata preparation in separate clean clones, with versioningit 3.3.0
or 2.3.0 for PharmacophoreMT and TopoMT. Recorda declares its version
in its initializer. Seven `_version.py` files changed and 30 distribution
metadata files were added. All main package trees matched their prepared
clones. The shared environment and provider checkouts stayed untouched.

| Package | Original distribution | Reconstructed distribution |
| --- | --- | --- |
| Ackredit | `0.12.2+6.g7b4814d` | `0.12.2+7.ga95a95b` |
| ArgDigest | `0.17.1+10.g39e10ff` | `0.17.1+20.g81f1c55` |
| DepDigest | `0.15.2+7.g60179c1` | `0.15.2+8.g5ef6b22` |
| PharmacophoreMT | `0.9.0+38.gfbbf1a8` | `0.9.0+39.g4dbe63c` |
| PyUnitWizard | `0.29.5+5.g4b68ca4` | `0.29.6+1.ge26492d` |
| Recorda | `0.3.3` | `0.3.3` |
| SMonitor | `0.23.0+7.g0319f65` | `0.27.0+3.g6ff940c` |
| TopoMT | `0.5.0+581.gf36d4bc.dirty` | `0.5.0+1179.g5aa8407e` |

At `5aa8407e` TopoMT tracks a file reporting `0.5.0+590.g8567b85.dirty`.
Generating metadata changed that tracked file in scratch. This remains
a [TopoMT provenance concern](https://git.uibcdf.org/MolI/topomt/issues/74).
The new [BindingMT check](../../../../devtools/check_candidate_providers.py)
compares the selected module and distribution roots, versions, version
file and metadata digests in each interpreter. It rejects all eight
original mixed roots, including Recorda. This check is specific to this
layout. It does not establish a Git commit or verify every package file.

## What the declarations cover

`evidence/alignment.json` compares the recorded versions with 64 direct
requirements from the 11 exact projects using MolSysSuite SDK `738fe8dd`.
Both inventories met those requirements and all 28 ordinary bootstrap
selectors on Python 3.14.10. These numeric checks alone missed the mixed
roots. The declared CI source selection is identical for Python 3.11–3.14.

| Source | Declared CI | Private run | Observed difference |
| --- | --- | --- | --- |
| ArgDigest | `07126411` | `81f1c55e` | Different revision. No defect inferred. |
| MolSysMT | `efbe67e1` | `942c8483c` | The earlier tree lacks the `molsysviewer_View` form. |
| MolSysViewer | `1187fc18` | `8e7f336a` | The earlier initializer exports `MolSysView`. The tested one exports `View` and `Viewer`. |

For the private combination, minimums absent or weaker in the ordinary
bootstrap include NumPy 1.26, aiohttp 3.10, anywidget 0.9.15, packaging 23,
traitlets 5 and, with the additional providers, pandas 2.3.3 and
SMonitor 0.22.1. The bootstrap leaves Ackredit, PharmacophoreMT, TopoMT,
Recorda, ParmEd, nglview, Numba, Pint and PyYAML implicit or outside its
selection. Some can arrive transitively. These are inputs to specific
checks and do not establish new public BindingMT requirements.

In the shared environment and both receivers using it, `pip check`
reported three OpenFF Toolkit 0.19.1 requirements. Conda supplies
`openff-forcefields` as data with Python metadata named `openforcefields`.
`openff-nagl` and `openff-nagl-models` were absent. The same finding is
tracked in [MolI #103](https://git.uibcdf.org/MolI/MolI/issues/103).
The isolated base omits the toolkit. Its successful check applies to
that smaller selection.

## Repeat the comparison

The verifier can copy the checked scripts, original JUnit reference,
wheel hashes, pins and Conda lock into a **new** directory. It refuses to
replace an existing directory. Run this from a checkout containing the
tag and the pinned sibling Git objects. Keep the two-level scratch
layout used below. Check the [local resource rules](../../../local_development_resources.md)
before launching the individual steps.

```bash
python -I -B "$review/verify.py" "$data" --copy-recipe .molsyssuite/repeat-045
cd .molsyssuite/repeat-045
python -I -B explicit.py "$CONDA_PREFIX/../../pkgs" conda-lock.json > tmp/explicit.txt
```

The copy and refusal paths were exercised. `explicit.py` matched all 280
local archives by SHA-256 and reproduced the explicit package list.
A missing archive stops the check. This lock describes one Linux cache
and 29 Conda roots. It excludes the private wheels, staged sources,
native extension, Vina, Pytest Receptor and quantity wheels supplied
by the original receipts. Preserve the local versioningit 2.3.0 package
used by `metadata.py`. An independent solve remains outstanding.

Run the following steps serially under the workstation limits. The
retained `guard.py` expects the original cgroup settings in `run.json`.
Use a fresh task directory for a repeat.

1. Run `bash initial.sh` to stage the verified inputs. Keep the original
   inventories by moving both `evidence/*-distributions.json` files into
   a new `evidence/baseline/` directory.
2. Run `python -I -B metadata.py`, then `python -I -B compose.py fresh`.
   Generate `tmp/providers.json` with `python -I -B pin.py tmp/providers.json`
   and compare with the tracked manifest before continuing.
3. Run `bash focused.sh` with the original shared base. The copied JUnit
   file supplies the case identities. `bash control.sh` checks that base
   and the two receivers separately. Preserve any failures.
4. `bash isolate.sh` derives the explicit list from the original installed
   Conda records, then creates and checks a task-only offline prefix.
   Compare `evidence/conda-lock.json` with the copied `conda-lock.json`.
   Stop on drift. Run `bash clean.sh` to move the first results into
   `shared-base/` and stage both receivers on the isolated prefix.
5. Run `bash replay.sh`, `bash guards.sh` and `bash adverse.sh`. The last
   requires the old profile to fail. `bash integrity.sh` reconciles the
   original distributions, pins, fixtures, case identities and test events.

This review used one logical CPU at low priority, a 12 GiB limit, no
GPU and a 16 GiB reserve. Sampled available RAM stayed above 46 GiB.
`run.json` and the logs preserve the early whole-tree versus subtree
error, missing JUnit reference, shared-base dependency failures and
administrative failures. All 152 tests passed across `devtools/tests`
and `tests/test_reporting_protocol.py` with the dependency SDK at
`738fe8dd` and the installed SDK at `95f693be`. The original 97 required
paths missed 20 Site and Interface modules already in the wheel. The corrected inventory
covers all 117 files. Two assertions now reflect the declared floors.

BindingMT next needs an installable private provider set with the
tested View API and reproducible TopoMT metadata, followed by a full
isolated Linux 3.14 run. Python 3.11–3.13 and macOS still need separate
evidence. The [ordinary CI issue](../../../pending_bugs/current_ci_source_composition.md)
stays partial. Public Conda delivery remains with
[BindingMT #66](https://git.uibcdf.org/MolI/bindingmt/issues/66).
