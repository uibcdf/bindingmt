# Receiving the integrated development candidate

[Review and scope](../../../checkpoints/2026-12-26_candidate_review.md) ·
[BindingMT #7](https://git.uibcdf.org/MolI/bindingmt/issues/7) ·
[View adoption](https://git.uibcdf.org/MolI/bindingmt/issues/70) ·
[Integrated viewer and Studio](#integrated-viewer-and-studio)

## Before a new run

Use the [site turn and scratch procedure](../../../local_development_resources.md)
for the full suite, builds and substantial scientific jobs. Use the
[shared data root](../../../shared_development_data.md) for verified
inputs. Leave active editable environments and old producer records
intact. The local source preflight needs clean editable BindingMT and
MolSysMT trees and matching source, module and distribution versions.

```bash
python -I -B devtools/check_pilot_sources.py
python -I -B devtools/check_pilot_sources.py --profile solvent
```

The default candidate profile retains the earlier operations, Vina
and unyt. It checks ParmEd and constructs a headless `new_view()`,
requires a `View` and verifies MolSysMT's molecular form. The solvent
profile checks the AMBER import and inheritance operations, periodic
builder and verifier, local minimization signature, OpenMM, ParmEd
and Recorda. Missing optional providers block the relevant profile.
An import or signature check cannot verify a particular model, dynamics
or a rendered desktop. Both commands keep the native extension digest.

## Source composition

The initial local environment had Vina and unyt unavailable. Its
MolSysMT metadata and generated version identified a different source.
For this check use the clean [MolSysMT revision](https://git.uibcdf.org/MolI/molsysmt/commit/942c8483cfcd63ad5dc864c6caf76323359f27c1)
and [MolSysViewer revision](https://git.uibcdf.org/MolI/molsysviewer/commit/a35d909f16cb42950cb1a9e5321ede67f3b203b0)
over Linux x86_64, Conda Python 3.14.10, Pint, nm and ps.

The [MolSysMT development wheel](https://git.uibcdf.org/MolI/molsysmt/src/commit/942c8483cfcd63ad5dc864c6caf76323359f27c1/devguide/shared_development_data.md)
at `qualification/chemical-interactions-42-43-20261222-6b3d4bc76/producer`
supplies the native extension only. Its wheel SHA-256 is
`ce04d4d272330b82c7b239644468e523a752c3d272575ccb6fb38e995ace13b6`.
The extension SHA-256 is
`ccc6c90705b87ffd1a0d453fcbbbc0ad92e3221216a751e582ede35831b81fdf`.
The Rust tree, toolchain file and build configuration match the original
`3cf36e507` native producer. The Python receiver keeps its own revision.
Use Vina 1.2.7, Boost 1.86.0, unyt 3.2.0, SymPy 1.14.0, mpmath 1.3.0,
OpenMM 8.6.1 and Pytest Receptor 1.2.2.

The source pins and hashes identify the support libraries. Their
inherited version strings can differ from the checked-out trees.
In particular TopoMT's generated version and distribution metadata
disagree. Preserve the exact frozen inputs for auditing. A development
composition does not establish a mutually published dependency set.

## Rebuild the local installation

Start from a BindingMT checkout with the sibling repositories listed in
`pins.json` and the MolSysSuite SDK next to it. Use the site Python
and the native wheel above. Compare the Conda packages with
`baseline.json` before repeating the run. The receipt supplies the
additional local inputs and both built wheels. It depends on the
recorded Git objects, tags and site libraries. A different platform
or Conda base needs separate qualification.

From the repository root, verify the receipt first. Reading the saved
files requires no installation. `results.json` reconciles Pytest Receptor
with JUnit for both complete source runs. The original run is in
`attempt-dca11bff/`. Inspect `before.json`, `after.json`, `sources.json`,
`wheel.json` and `received/` for the second run and the installed checks.

```bash
set -eu
root=/fast_data_2/MolI/bindingmt/local_data
saved="$root/source-candidate-3611a93c-20261226"
(
    cd "$saved"
    echo '6a43a1708980825306caa9bf2e44f62f3a1b39b2a0ea94bd9bef09e576ae7011  SHA256SUMS' | sha256sum -c -
    sha256sum -c --quiet SHA256SUMS
)
```

In an admitted session with temporary storage, caches, Recorda and
thread limits set as in `guard.py`, choose a fresh destination. Run
the two preflight commands from the isolated source tree. The second
environment loads installed BindingMT and MolSysViewer without their
source paths. Its MolSysMT provider remains the verified source and
native extension pair.

The later MolSysMT `0.25.0` tag changes the computed version at the
same `942c8483c` commit. The original script then stops at the version
assertion. Use the [retest receipt](#viewer-panel-retest) to restrict
each disposable clone to its recorded base tag. This reproduces
`0.24.0+369.g942c8483c` without changing tags in any working repository.
Verify the original receipt above and the adapter below before executing it.

```bash
set -eu
mkdir -p .molsyssuite
work=$(mktemp -d "$PWD/.molsyssuite/reopen-3611a93c.XXXXXXXX")
target="$work/receiver"
retest="$root/viewer-panels-7f5339cf-20261226"
(
    cd "$retest"
    echo '74b9809396cefe9a4bf915235f5279c2e1381fc79c672b2f551aa076a6a72d78  SHA256SUMS' | sha256sum -c -
    sha256sum -c --quiet SHA256SUMS
)
python -I -B "$retest/reproduce.py" "$saved/recreate.py" "$target"
(
    cd "$target/source"
    "$target/env/bin/python" -I -B devtools/check_pilot_sources.py
    "$target/env/bin/python" -I -B devtools/check_pilot_sources.py --profile solvent
)
(
    cd "$target"
    bash receive.sh panel 181l 1iep gb gb-read foldseek views h5bdm
)
```

The last command writes new reports below `$target/evidence/received`.
It runs a Reference endpoint and reads saved docking and interface
results. The `gb-read` cell consumes the preceding `gb` output. Use the
wheel interpreter for the [panel](../panel_diagnostics_2026-12-26/README.md).
The [solvent recipe](../free_energy_solvent_2026-12-26/README.md#receiving-the-convergence-test)
has an additional step to recover the December 16 MolSysMT source.
Keep the task directory only until comparison and review.

For a new complete source run use a separate budget and output paths.
The original command, cache location and XML and event flags are in
`complete.sh`. That script also sets up the original attempt. Use
`recreate.py` for the new installation. The earlier bootstrap missed
the separate PharmacophoreMT feature namespace. A second metadata
step changed the process arguments while building editable metadata
and wrote `dist_info` into two scratch revision fields. The original
files, `reconcile_pins.py` and the corrected fields are retained.
The revision came from the clean checkout and three matching preflights.

## Reading the evidence

| Question | Files in the shared receipt |
| --- | --- |
| Which checks ran? | `results.json`, `retry.log`, `pytest-events.jsonl` and `junit.xml`. The first full failure and bootstrap belong to `attempt-dca11bff/`. The two preliminary selections have their own `focus*` records. |
| Which sources were imported? | `pins.json`, `sources.json`, `providers.json`, `engine.json`, `quantities.json` and `reporter.json`. The offline extras are in `inputs/`. The reconstruction verifies file digests except the pip-generated script with an interpreter-specific first line, install records and local URLs. |
| Did another installation agree? | `recreate.log`, `recreated.json` and `check_public_inputs.sh`. The second source preflight matched after excluding paths. The second wheel pair opened the reordered 3PTB at position 4 and frame 0. See the [post-transfer readback](../../../checkpoints/2026-12-26_candidate_review.md#what-this-candidate-verifies) for the other entries and rejection tests. |
| Which installed checks passed? | `post.log` records the builds, all eight steps and expected negative diagnostics. `received/` contains the panel, 181L and 1IEP audits, MM/GBSA endpoint and comparison, six viewer results and the negative-test XML. The installed tests had one SMonitor assertion-rewrite warning. |
| How was the session constrained? | `plan.json`, `guard.py`, `resources.json` and the individual monitor files record the settings and samples. The guard belongs to the original site turn and deadline. Use a newly admitted session for any substantial repeat. |

The H5BDM selection used MolSysSuite
`c4ce9c80bb595d95607e7716bab35c0b53cdfd41` to stage 719 declared
resources. The 1IEP reader reused its earlier SDK
`e0685579f48ba90cfea17d23f1df297fd62957cc`. Each stage retired after
use. BindingMT owns these records until review at the tag decision or
when replacing this dependency composition.

## Desktop follow-up

Use the [View-compatible host](../../e4_qt_final_walkthrough.md#view-compatible-receiver)
with the verified [follow-up receipt](../../../checkpoints/2026-12-26_candidate_review.md#follow-up-controls).
All six Python selections also match the [new desktop observations](../../e4_qt_final_walkthrough.md#rendered-review-on-26-december)
on Sabueso `c75be3c1`. The [shared readback](../../../checkpoints/2026-12-26_candidate_review.md#reopen-the-shared-results)
compares those records without opening new windows.

## JupyterLab walkthrough

[Private source decision](../../../checkpoints/2026-12-26_candidate_review.md#private-source-selection) ·
[Interaction criteria](../../../pending_proposals/receive_docking_interaction_analysis.md#current-evidence-for-the-five-acceptance-criteria) ·
[Saved-result explorer](https://git.uibcdf.org/MolI/bindingmt/issues/70).

Use the installed BindingMT `3611a93c` and MolSysViewer `a35d909f`
wheels with MolSysMT `942c8483c` above. Open the three verified files
from a separate directory. The notebook used one View throughout.
Run the following in a fresh kernel with the copied studies.

```python
from pathlib import Path
import bindingmt as bmt

files = Path.cwd()
view = bmt.view(files / '3ptb-reordered.h5bdm', height='660px')
view.widget
```

**On the original viewer wheel**, select the workspace in the next cell
after the canvas appears.
The add-on was enabled. The five rows did not appear automatically in
the 23.5 s observation window. This selection opened Docking Explorer.
Skip this cell when testing the [proposed fix](#viewer-panel-retest)
for [MolSysViewer #410](https://git.uibcdf.org/MolI/molsysviewer/issues/410).

```python
view.set_workspace('bindingmt')
```

1. Inspect all five rows at panel widths 363 and 661 CSS px. Scroll
   vertically for the last row in the narrow layout. The
   viewports were 851 × 1040 and 1198 × 1040 at device scale 1.
   Rank and each pose ID fit on one line. Tab from the first score
   to the second. Enter opens the score for position 2, which has no
   geometry. Vina reads −4.104 kcal/mol in the detail view. Closing
   it restores focus. `pose_1` stays at position 4, rank 1, frame 0.
   A mismatched saved association raises `ArgumentError` and preserves
   the previous molecular system, pose and interaction layers.
2. Hide and show the 20 Å cube in Search Domain. Check its state in
   Python. Return to Explorer and open Studio → System → Interactions.
   Inspect the three Baker–Hubbard donor, hydrogen and acceptor triples
   and the two hydrophobic atom pairs. The original distance cutoffs
   are 0.25 and 0.45 nm. The hydrogen bond angle threshold is
   2.0943951023931953 radians. The five observations and producer
   metadata are in `records/receipt.json` under `details`.
3. Set the hydrophobic display type filter to `hydrogen_bond` and
   apply it. Compare `all-families.png` and `hydrophobic-filtered.png`
   with Studio minimized, using the [original camera](../e4_fixed_camera_2026-12-04/receipt.json).
   Check the native labels against `filter.json`. Three hydrogen bonds
   remain drawn and both hydrophobic observations remain stored. In the
   unobscured viewer area, 462 pixels changed by at least 10 in one
   RGB channel. All were within a 63 × 44 px region near the ligand.
4. Return to Docking Explorer. Open each result below separately, waiting
   for its table before changing the selection. The retained file shows
   the same five poses with `pose_1` at position 1 on frame 0.

```python
bmt.view(files / '3ptb-retained.h5bdm', view=view)
study = files / '181l-comparison.h5bdm'
bmt.view(study, entry='benzene_reference_only', view=view)
bmt.view(study, entry='benzene_ensemble', view=view)
bmt.view(study, entry='p-xylene_ensemble', view=view)
```

The two benzene jobs `benzene-r0-s229` and `benzene-r3-s53` each
have one mapped pose in three. Both show zero evaluated hydrogen
bonds and 15 hydrophobic observations. Their stored seeds, result
scores and job IDs distinguish them. Both use ligand indices 1615–1620.
Para-xylene uses 1615–1622. Select its fourth pose and return to the
first. The trajectory moves from frame 0 to 3 and back. Studio has
no interaction sets and the kernel has no stored or drawn layers.
The last entry has three mapped poses.

**The original viewer wheel can retain a previous edit target.** In
`records/xylene-studio.png`, Studio reports zero sets but still shows
`Edit bindingmt:interactions:1` and the old `hydrogen_bond` filter.
We did not submit the stale form. Treat the form as unreliable after
replacement until [MolSysViewer #411](https://git.uibcdf.org/MolI/molsysviewer/issues/411)
is resolved. Verify the current inventory and the new frame separately.

```python
bmt.view(study, entry='p-xylene_reference_only', view=view)
```

Use `kernel.py` in the shared receipt for the translated control.
Its original H5MSM and explicit binding preserve unevaluated hydrogen
bonds and evaluated hydrophobic interactions with zero observations.
The crossed carrier fails the coordinate check. The [original H5BDM
write refusal](../e4_browser_2026-12-03/README.md) retains its scope.
Clearing the result and loading a zero-pose result give distinct
messages with no rows. The kernel blocked Vina imports, docking and
both public interaction detectors. Close the View after the review.

### Verify the notebook evidence

From the repository root on Ixtlilton run the standard-library check.
It verifies the new receipt, the parent manifests and the parent files
used for comparison. It reads the original Qt, Python and notebook
records without opening a browser, installing packages or rerunning
the molecular workflows.

```bash
root=/fast_data_2/MolI/bindingmt/local_data
lab="$root/candidate-jupyter-3611a93c-20261226"
python -I -B devguide/validation/data/candidate_2026-12-26/verify_lab.py "$root"
python -I -B "$lab/controls.py" devguide/validation/data/candidate_2026-12-26/verify_lab.py "$root"
```

The first command verified 126 files, six matching selections and
the 18 installed tests. The second rejected nine isolated changes to
rank, frame, entry identity, labels, coverage, camera, stored count,
layer cleanup and the manifest. It leaves the shared inputs intact.

The [shared receipt](../../../shared_development_data.md#data-locations)
has `SHA256SUMS` digest `b2d69de653890a3c98cce22857557d86a0aac5a4c30cdbb6d65f931eec635b95`. BindingMT retains it for the
private tag decision and review of the next provider composition.
The shared mounts refer to the same files. Each path was checked for
size, SHA-256 and `moli-users` access.

| Where to look | What to check |
| --- | --- |
| `run.json`, `evidence/profile.json` | Source selection, dependency pins, parent manifests, environment, hardware limits and the 21 subsequent guide paths. |
| `evidence/replay.json`, `evidence/negative.xml` | Four byte comparisons, 18 installed H5BDM checks and the recorded negative diagnostics in `sourcecheck.log`. |
| `records/kernel.json`, `records/*-source.json` | Input hashes, loaded package versions, jobs, ligand indices, frame maps, ranks and original scores. |
| `records/*-table.json`, `records/receipt.json` | Rendered rows, keyboard, filter, coverage guidance, host errors and process checks. The matching kernel files carry the selection names. |
| `records/*.png`, `evidence/pixels.json` | Unmodified notebook captures and the comparison of the same viewport region. |
| `attempts.json`, `attempts/`, `evidence/*.tsv` | Failed controls, driver changes, monitor files and stopped units. The resource summary covers steps with completion footers. |

### Repeat the live check

The receiver used Linux x86_64, Python 3.14.10, JupyterLab 4.6.6,
ipykernel 7.4.0, ipywidgets 8.1.9 and anywidget 0.11.0. The browser
driver used Node 24.22.3 and Playwright 1.57.0 from the sibling
MolSysViewer installation. Chrome 159.0.8154.58 ran headless with the
`--single-process` option and Mesa Vulkan llvmpipe under ANGLE.
The browser reported helper tasks. The server accepted a temporary
token over loopback. No server files or authentication data are needed
for readback.

To reproduce the original setup, start from a separate checkout of
`15a1fcec` with the required sibling repositories, saved dependencies
and [site limits](../../../local_development_resources.md). The
`install.sh` check deliberately pins that checkout. Use the
[shared controls](../../../checkpoints/2026-12-26_candidate_review.md#follow-up-controls)
and verify the receipt before copying the scripts into a new directory
immediately below `.molsyssuite/`. The host expects that directory
depth. The independent installation pins the earlier source commit.
Run the following steps separately under the same resource controls
as the parent `guard.py`. Each step needs the same scratch directory.

```bash
mkdir -p evidence
cp "$lab"/{install.sh,portability.sh,host.mjs,review.mjs,actions.mjs,renderer.mjs,short.py,kernel.py,inspect_frame.py} .
bash install.sh
bash portability.sh
python -I -B short.py host.mjs fresh
python -I -B inspect_frame.py fresh/records evidence/pixels.json
```

The probe with SwiftShader found 16 rendering workers on CPU 0
despite task affinity on the caller. Earlier attempts also encountered
a long socket path, a separate browser scope, the task ceiling,
screen capture and navigation timeouts, a stale Studio selector,
a missing driver import and transient anywidget errors. These attempts
do not qualify the host. The final driver uses a temporary short socket
path, isolates the session bus, requests a single Mesa worker and
checks the thread affinities, browser process group and task events.
It waits for painting and selects the workspace after leaving Studio.
The profile covers local software rendering. Hardware acceleration,
other browsers and ordinary multi-process sessions remain untested.

The complete browser run took 219.21 s. It peaked at 109 sampled
tasks and 1,733.9 MiB, with at least 49.65 GiB available on the host.
All 22 thread checks found one llvmpipe worker and CPU 13 throughout
the sampled task group. No task limit events, page errors or failed
steps were recorded in this run. The optional beartype and OpenCASTP
messages and anywidget's direct-render deprecation remain visible.
The association diagnostic in the narrow screenshot is intentional.
The manual check of the edit form above is outside the automated
zero-set assertion.

## Viewer panel retest

[MolSysViewer PR 412](https://git.uibcdf.org/MolI/molsysviewer/pulls/412)
passed the [two notebook checks](../../../checkpoints/2026-12-26_candidate_review.md#viewer-panel-retest)
in one fresh JupyterLab 4.6.6 kernel. Use the walkthrough above without
the second activation cell. After the 3PTB filter, keep the editor open.
Return to the explorer, replace the study in the same View, and inspect
Studio after moving to para-xylene pose 4 and back.

| Observation | Evidence under `viewer-panels-7f5339cf-20261226/` |
| --- | --- |
| Five rows opened automatically at position 4, frame 0. Both widths and keyboard focus passed. | `review.mjs`, `records/receipt.json`, `records/narrow.png`, `records/normal.png` |
| The editor showed `bindingmt:interactions:1` and `hydrogen_bond` after applying the filter. Only the displayed count changed. With the camera fixed, 462 pixels changed by at least 10 channel levels. | `records/editing.png`, `records/filter.json`, `evidence/pixels.json` |
| Zero sets remained. The closed **New interaction set** form had empty tag, layer and types, all structures and no **Apply changes**. | `records/xylene-studio.png`, `records/xylene-back.json`, `afterReplacement` in `records/receipt.json` |
| Each Python selection was received twice with two panel mounts per open. The results agreed with the earlier Qt records and the new notebook. | `check_mixed.py`, `evidence/views.json`, `evidence/negative.xml`, `evidence/view-checks.log` |

The kernel checked the installed BindingMT wheel `3611a93c` and add-on,
MolSysMT `942c8483c`, and MolSysViewer source
[`7f5339cf`](https://git.uibcdf.org/MolI/molsysviewer/commit/7f5339cfd2dbedd4322cf3675940f705fd567748).
The runtime from `0f5448ad` had SHA-256
`6ab9a1e4e6f5e7185050df7d4f5edbc0ddcd0774d58d61ec5159d56505a933d2`.
The local JS development dependency semver was 7.7.3 against 7.8.6 in
the lockfile. The optional dependency and anywidget warnings above
remained visible. The 18 H5BDM checks emitted one SMonitor assertion
rewrite warning.

The browser used Chrome 159 and Mesa llvmpipe with one CPU and no hardware
GPU. The 237.24 s unit peaked at 108 sampled tasks and 1,809.6 MiB.
Available memory stayed above 48 GiB with a 16 GiB reserve. `run.json`
distinguishes the initial tag and adapter failures from the expected
pre-fix regression failures. `evidence/units.json` covers the attempts
through the consumer tests. No resource interruption occurred.

### Verify both notebook records

Run from BindingMT with the shared data available. The first command
verifies the 126 original files, 110 follow-up files, matching selections,
H5BDM test identities and editor states. The second rejects ten altered
panel observations in memory. The [nine original controls](#verify-the-notebook-evidence)
remain independent.

```bash
root=/fast_data_2/MolI/bindingmt/local_data
retest="$root/viewer-panels-7f5339cf-20261226"
check=devguide/validation/data/candidate_2026-12-26/verify_lab.py
python -I -B "$check" "$root" --viewer
python -I -B "$retest/falsify.py" "$check" "$retest/records/receipt.json"
```

BindingMT retains the [receipt](../../../shared_development_data.md#data-locations)
through the integrated provider review and private tag decision. Both mounts
passed SHA-256 and `moli-users` access checks. The manifest digest is
`74b9809396cefe9a4bf915235f5279c2e1381fc79c672b2f551aa076a6a72d78`.
The historical Qt and full Linux results apply to the original pair.
Retest the accepted viewer before choosing a packaged version.

## Private viewer wheels

Use the [private wheel checkpoint](../../../checkpoints/2026-12-26_candidate_review.md#private-viewer-wheels)
for the current decision. Both tests used the original BindingMT wheel
`3611a93c`, MolSysMT source `942c8483c` and the same three saved files.
The viewer wheels came from clean, offline builds on
[PR 412](https://git.uibcdf.org/MolI/molsysviewer/pulls/412).
The first wheel remains available under `initial/` to investigate an
intermittent initialization error.

| Wheel version | SHA-256 | Location |
| --- | --- | --- |
| BindingMT `0.4.0+107.g3611a93c` | `87e8b0ff5b766fbcec33863de650a4a59d28cfcb17eaedca07ec2937845a7bbd` | `source-candidate-3611a93c-20261226/wheels/` |
| MolSysViewer `0.26.0+293.g7f5339cf` | `df3e15ada63af9cf8d0ddf9936ebfa2396153835a5d80ac83989b69e8f91cc5c` | `initial/wheels/` |
| MolSysViewer `0.26.0+295.g3cd17c6d` | `164e0dc95219dd89dcd10bd523ae05afac8eec11233133be1cdba891c2a547f0` | `wheels/` |

The viewer paths start at `viewer-wheel-3cd17c6d-20261226/`.
The new runtime from [814280f6](https://git.uibcdf.org/MolI/molsysviewer/commit/814280f69fdbbcdba4a92c3558eaf293fc0b0ecb)
has SHA-256 `7ca7eb122688f8d8a0d832de48ef67706f9de2a6d311dd1bf255df518584fdf4`.
The installed payloads matched the wheel members and source files for
116 BindingMT files and 743 viewer files. The kernel verified package
origins and runtime bytes before opening the first study.

### What to inspect

1. In `initial/records/receipt.json` the first table has five rows and
   one active row, yet JupyterLab raised `[anywidget] Failed to initialize model.`
   during the first study. Keep this full run as a failure.
2. In a fresh first-cell replay, `initial/trace/receipt.json` recorded
   two `panel_navigate` messages and two `mount_addon_panel` replies for
   `bindingmt/explorer`. That replay had no page error. The trace shows
   the duplicate work, but cannot establish why initialization failed.
3. On `3cd17c6d`, `records/receipt.json` records one request and one
   reply. The passive observer in `review.mjs` listens to JupyterLab's
   kernel signal until the first screenshot. It retains direction,
   action, add-on and panel only. Check `records/first-display.png`
   for rank 1 at position 4. The five IDs appear in `initial.rows`.
   The first viewport shows four rows before scrolling.
4. Compare `records/editing.png`, `records/filter.json` and
   `records/xylene-studio.png`. Filtering changed 462 pixels by at
   least ten channel levels at the fixed camera. The three hydrogen
   bonds stayed visible. Both hidden contacts remained in storage.
   The final creation form was closed and contained no previous edit.
5. Inspect the [Qt receipt](../../e4_qt_final_walkthrough.md#private-viewer-wheel)
   for the same wheel pair. The host recorded the viewer runtime hash
   and checked the Python and native provider paths. All six entries
   matched the new notebook and Python observations.

The successful notebook ran for 233.75 seconds on Linux in JupyterLab
4.6.6 with anywidget 0.11.0, Chrome 159 and Mesa llvmpipe. All 21
thread samples had one llvmpipe worker. No page errors or failed steps
were recorded. The optional beartype and OpenCASTP warnings remained
visible. Both installed H5BDM selections emitted the SMonitor assertion
rewrite warning. The JS development tree used semver 7.7.3 with 7.8.6
in the lockfile. The package declarations did not change.

The 23 monitored steps through the frontend comparison peaked at
1,808.4 MiB and 113 sampled tasks. Available memory stayed above
44.3 GiB with a 16 GiB reserve, one CPU, no hardware GPU and no
resource interruptions. See `evidence/units.json` and `run.json` for
the unsuccessful notebook, the two failing controller tests and a
first preview export which omitted the parent protocol files.

The complete preview used `git merge-tree` on `978044ec` and
`3cd17c6d` in scratch. With the same `814280f6` build version, the
JavaScript from the combined sources matched Git object
`bc9e7e3ba2ce361e683cfb5262642efe45aed3d1`. The preview passed
56 selected Node tests and TypeScript. See `preview.sh` and
`evidence/pair412-preview2.log`. The [integrated package](#integrated-viewer-and-studio)
was checked separately after the provider merged the branch.

### Verify the private pair offline

Run from this checkout with the [shared mount](../../../shared_development_data.md#data-locations).
The Python reader includes the earlier notebook and source retest.
It checks the exact files, viewer bundles, test identities, initial
messages and final editor. Node reads the Qt receipts directly and
compares the six selections with the new Python results. The last
command tests 13 altered initial states in memory.

```bash
set -eu
root=/fast_data_2/MolI/bindingmt/local_data
pair="$root/viewer-wheel-3cd17c6d-20261226"
guide=devguide/validation/data/candidate_2026-12-26
python -I -B "$guide/verify_lab.py" "$root" --pair
node "$guide/compare.mjs" "$pair" "$pair/evidence/views.json"
python -I -B "$pair/falsify-pair.py" "$guide/verify_lab.py" "$pair/records/receipt.json"
```

The 211 entries in `SHA256SUMS` were checked on both site paths with
`moli-users` access. The SHA-256 of the file is
`6867c30b762e0fd3649c9d9af7a61d13a8ce661a7f96aa83c4378453714d090c`.
BindingMT retains these private development wheels, scripts and records
through the integrated viewer review and private tag decision. Keep
the original full Linux result with its original viewer.

## Integrated viewer and Studio

MolSysViewer merged [PR 412](https://git.uibcdf.org/MolI/molsysviewer/pulls/412)
at `d46fdabf`. Use the [provider receipt](https://git.uibcdf.org/MolI/molsysviewer/issues/413)
for [8e7f336a](https://git.uibcdf.org/MolI/molsysviewer/commit/8e7f336a7bb4768bcbdaa6d757ba9ba91a8ee020).
The private wheel reports `0.26.0+301.g8e7f336a`. The embedded JavaScript
reports its build at `d46fdabf`. All 746 installed package files matched
the wheel and the selected viewer checkout.

| Input | SHA-256 |
| --- | --- |
| `molsysviewer/local_data/qualification/pre-1.0/2026-12-26-bindingmt-413/SHA256SUMS` under the shared MolI root | `7d4a6b43ca36b566af8bec5f25bfd29938d1f7bdeaa7edf4a3c4cc58f6d04c66` |
| MolSysViewer wheel | `53c2ed0338f5273c9c77ecfb5b6d9e36fa071980597480ad949dca6aa42c5355` |
| `molsysviewer/viewer.js` | `82fa9bfa62f9ef5f3c5e0404920def48dd47c7163653bf21122801ff785b0be0` |
| MolSysMT native module | `ccc6c90705b87ffd1a0d453fcbbbc0ad92e3221216a751e582ede35831b81fdf` |
| `viewer-integrated-8e7f336a-20261226/SHA256SUMS` under BindingMT local data | `16e367b76d37340f3083e801e8767c76e1cbb0f9689baa025cb74ed964b6efbf` |

The provider kernel reported MolSysMT `0+unknown` from an archive.
Its provenance identifies `942c8483cfcd63ad5dc864c6caf76323359f27c1`.
BindingMT checked out that revision and verified the module and
distribution as `0.24.0+369.g942c8483c`. Keep the two reports separate.
Both kernels used the same three H5BDM files, JupyterLab 4.6.6 and
anywidget 0.11.0.

### Reproduction on the earlier BindingMT wheel

The original `3611a93c` wheel passed the 18 installed H5BDM checks
and the same 206 focused tests as the revised PR. The panel, 181L
and 1IEP reports were byte-identical to the original receipt. All six
Sabueso selections agreed with Python. No new full suite ran on this
combination. The three notebook records below used fresh kernels.

| Record | Observation |
| --- | --- |
| `initial/` | One request and one mount opened the five-row table in 12.686 s after the first canvas. The first camera read returned perspective at radius 28.787. The next returned the requested orthographic view at radius 14. This failed the comparison before editor inspection and the explicit return to the explorer. Opening retained 3PTB directly from Studio then produced an anywidget initialization error. |
| `records/` | With a passive listener recording widget lifetimes, the first table took 14.817 s. Both camera reads matched. The two captures matched their counterparts from the first run byte for byte. Filtering changed 462 pixels by at least ten channel levels. All six selections and editor replacement passed without page errors. |
| `switch/` | Opening retained 3PTB directly from Studio again produced an initialization error. Two panel requests came 2 ms apart. The first explorer model closed 52 ms after it opened. The three navigation calls alone duplicated the mount without a page error. The explicit destination alone mounted once. All three paths displayed a single table. |

The traces do not identify which widget failed to initialize.
[MolSysViewer #414](https://git.uibcdf.org/MolI/molsysviewer/issues/414)
tracks the camera observation. [BindingMT #120](https://git.uibcdf.org/MolI/bindingmt/issues/120)
tracks the redundant request. The installed regression failed on
`set_workspace` before the correction. The corrected checkout passed
253 focused tests. Keep both JUnit records under `evidence/`.

### Corrected source and wheel

Use [BindingMT b12b1c07](https://git.uibcdf.org/MolI/bindingmt/commit/b12b1c0721522bb9745be00e590eb2860dc2cd47)
with the integrated viewer and MolSysMT above. The only changes outside
`devguide/` since `3611a93c` are the saved-study branch in
`bindingmt/view.py` and the regression in `tests/test_h5bdm.py`.

| Artifact | Identity |
| --- | --- |
| BindingMT source | `b12b1c0721522bb9745be00e590eb2860dc2cd47` |
| Private wheel | `bindingmt-0.4.0+115.gb12b1c07-py3-none-any.whl`, 363,282 bytes |
| Wheel SHA-256 | `479aae4eed5d7861cb3828d89a96e596c4fdcb7876703007f88c84e056308b36` |
| Pytest Receptor integrity digest | `f62cdb62247e809318759f50712a502feeb6aa4ea48f27eb4a7fc4b54d9d7140` for 15,028 records |

On Ixtlilton the clean clones used the [earlier environment](#source-composition)
with only BindingMT and MolSysViewer replaced. `composition.py` uses
the original version bases in each isolated clone. Both preflight
profiles passed. The default report matched before and after the suite.
On Linux x86_64 with Conda Python 3.14.10, Pytest Receptor 1.2.2 and the
Pint nm/ps baseline, 4,467 tests passed in 1,319.68 s. The same 11
PharmacophoreMT and 15 TopoMT cases lacked their input archives.
The stream and JUnit agreed on all 4,493 cases. See `full.sh`,
`reconcile.py` and `evidence/results.json`.

The guarded source run used `python -I -B -m pytest --receptor=llm`
with separate events, JUnit, cache and temporary paths. The subsequent
`build-installed.sh` used `python -I -B -m pip wheel --no-index --no-deps
--no-build-isolation` on that commit and installed the pair without
dependencies. `identity.py` verified all 116 BindingMT files including
the add-on, all 746 MolSysViewer files, the JavaScript and the package
origins. The development wheels stay private.

### Verify the integrated runs

After this check, [verify the 27 December receipt](../candidate_2026-12-27/README.md#verify-the-receipts)
for the 26 previously skipped cases, H5BDM refusals, E1–E3, the 1IEP
pair and the two Reference results.

Use `MolI_dev@3.14` with Pytest Receptor and Node on Ixtlilton. The
reader checks both inventories and each reused file. It reconstructs
the original paths with temporary links, compares JUnit with the
previous selection, checks the event stream and opens the saved
Python, JupyterLab and Qt observations. It runs no molecular search,
browser or desktop.

```bash
set -eu
root=/fast_data_2/MolI/bindingmt/local_data
guide=devguide/validation/data/candidate_2026-12-26
python -I -B "$guide/verify_integrated.py" "$root"
candidate="$root/source-candidate-b12b1c07-20261226"
python -I -B "$candidate/altered.py" "$guide/verify_integrated.py" "$candidate/switch"
```

| BindingMT directory | New manifest entries | Reused files | SHA-256 of `SHA256SUMS` |
| --- | ---: | ---: | --- |
| `viewer-integrated-8e7f336a-20261226` | 62 | 111 | `16e367b76d37340f3083e801e8767c76e1cbb0f9689baa025cb74ed964b6efbf` |
| `source-candidate-b12b1c07-20261226` | 72 | 81 | `bb100195179ef298338a9315fe28755d2e9d6ef84c77f761d0bac6377313950a` |

Each `run.json` identifies the parents and maps identical files by
owner, relative path and SHA-256. Reused viewer files start at the
[MolSysViewer receipt](#integrated-viewer-and-studio). Other reused
files start at BindingMT local data. Both directories passed SHA-256,
size and `moli-users` access checks through both mount paths. BindingMT
retains them through the private tag review and will review retention
again before replacing the candidate, viewer or host.

For the direct transition, compare `switch/events.json` with
`switch/receipt.json` in each directory. The new kernel mounted once
on first display, once on opening retained 3PTB from Studio and once
in the single-call control. Neither return reported a page error.
The last command rejects 16 mutations, including a second mount even
when the final table remains correct.

In the other new kernel the table appeared in 12.672 s. Opening the
editor, filtering, switching studies and clearing the draft passed.
Both camera reads were orthographic with radius 14. Both captures
matched those of the earlier wheel. The filter changed 462 pixels by
at least ten levels in one channel. All 23 earlier display and editor
controls still failed as intended. Keep the [camera issue](https://git.uibcdf.org/MolI/molsysviewer/issues/414)
open for the earlier mismatch.

The 207 focused tests and 18 H5BDM cases passed on the new pair.
The reader checks rows 0 and 12 of the original panel by replacing
only the evaluator metadata and comparing the entire report digest.
It also checks the 181L summary and the refusal to replay 1IEP with a
different source fingerprint. The [six Qt selections](../../e4_qt_final_walkthrough.md#integrated-viewer-and-studio-correction)
matched both Python and JupyterLab. See the [decision table](../../../checkpoints/2026-12-26_candidate_review.md#what-to-resume)
for the release limits.
