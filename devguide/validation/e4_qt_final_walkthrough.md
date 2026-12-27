# Final E4 walkthrough in Sabueso Qt

For the December 26 candidate use the [View-compatible receiver](#view-compatible-receiver).
The [notebook readback](data/candidate_2026-12-26/README.md#verify-the-notebook-evidence)
compares its six saved selections with the same wheels in Python and JupyterLab.
For the proposed MolSysViewer fixes see the [private viewer wheel](#private-viewer-wheel).
The historical Sabueso host `19d9ce72295af09ea3708015efdb88f83c485d51`
includes the receiver
from `2bb4bcb5124b333b2c83db92a1d766192441832b`. Use BindingMT
candidate `a127e0dbd6093691d5b00d4b976a26830c53624f` to reproduce
the [integrated Sabueso replay](#integrated-sabueso-replay).
Use MolSysViewer `843b802f6523fd9422c1b83ac85888b2b0fc181b` and
MolSysMT `0853f211408c12ed1bbd59092fb4cd2f82e853af` to reproduce
the received desktop run. The verified `viewer.js` SHA-256 is
`61f681469f95eb51d5ad00ec47b51984a6b0ff00664f61a3fd4dec02e386aa2d`.
[Candidate qualification](../releases/0.5.0_candidate.md) ·
[Pinned Sabueso source](https://git.uibcdf.org/MolI/sabueso/src/commit/19d9ce72295af09ea3708015efdb88f83c485d51) ·
[Sabueso receiving](https://git.uibcdf.org/MolI/sabueso/issues/154) ·
[MolSysViewer pose table](https://git.uibcdf.org/MolI/molsysviewer/issues/390).

The [handoff wheel replay](#handoff-wheel-replay) verifies the later
BindingMT `800f4d21` with the same integrated Sabueso host pin.

## Verify and open the original files

Use the verified shared artifacts from any authorized checkout on
Ixtlilton. The 181L limit is 128 MiB encoded with an explicit entry.
The standalone route retains its 16 MiB encoded limit.
[Shared data paths](../shared_development_data.md#data-locations).

```bash
saved=/fast_data_2/MolI/bindingmt/local_data/validation-data-2026-12-04/saved-results
sha256sum --check <<EOF
c4045ce5e9abf51f1dda70307ed76b46efd6b93f62069b3109e7d58bb8d7ac16  $saved/3ptb-retained.h5bdm
586897f24800862e6a6cfc42b8f9713d25b493b13d0b2b937596be0c8eed257c  $saved/3ptb-reordered.h5bdm
44b295ff8915f9b89f3464017fb16a0decc2917b59be01cdd155db21a3bf50b2  $saved/181l-comparison.h5bdm
EOF
```

Run Explorer with the qualified development environment. Close each
Explorer session before launching the next case. Use a task-owned output
directory. Keep the final receipt and images before cleaning scratch.
[Resource lifecycle](../local_development_resources.md).

```bash
review_dir=$(mktemp -d "${TMPDIR:-/tmp}/bindingmt-qt-XXXXXXXX")
for order in reordered retained; do
    mkdir -p "$review_dir/3ptb-$order"
    python -m sabueso.explorer --experimental-model "$saved/3ptb-$order.h5bdm" \
        --output-directory "$review_dir/3ptb-$order"
done
for entry in benzene_reference_only benzene_ensemble p-xylene_ensemble p-xylene_reference_only; do
    mkdir -p "$review_dir/$entry"
    python -m sabueso.explorer --experimental-model "$saved/181l-comparison.h5bdm" \
        --experimental-model-entry "$entry" --output-directory "$review_dir/$entry"
done
```

## Desktop acceptance

1. Open Studio → Add-ons → BindingMT → Docking Explorer. In both 3PTB
   files, verify five rows with the original ranks and scores.
   `pose_1` is at position 4 in the reordered file and position 1 in the
   retained file. Both use saved rank 1, provider frame 0 and ordered
   ligand atom indices 3220 through 3232.
2. Use Tab and Enter or Space to inspect the score of an unmapped pose.
   Check visible focus and the geometry-unavailable label. Verify that
   `pose_1`, the active row and the rendered frame stay in place.
3. In native Studio → Interactions, verify three hydrogen bonds and
   two hydrophobic observations. Inspect method, producer, cutoff,
   units, and both roles and their source atom indices. Edit the
   hydrophobic display filter to `hydrogen_bond` so it matches zero rows.
   Capture a fixed-camera before/after pair. Both hydrophobic segments
   disappear, three hydrogen bonds stay visible, and the archive retains
   both hydrophobic observations.
4. Use **Close model** and **Reopen initial model**. Reopen keeps the
   captured file and the entry supplied at startup. Check the table,
   restored initial pose, frame, ordered atom map and original coverage.
   Repeat the table and reopen checks for each named 181L entry.

| 181L entry | Original native job | Table rows and mapped poses | Saved analyses |
| --- | --- | --- | --- |
| `benzene_reference_only` | `benzene-r0-s229` | 3 rows, 1 mapped | Frame 0 evaluated with 0 hydrogen bonds and 15 hydrophobic observations |
| `benzene_ensemble` | `benzene-r3-s53` | 3 rows, 1 mapped | Frame 0 evaluated with 0 hydrogen bonds and 15 hydrophobic observations |
| `p-xylene_ensemble` | `p-xylene-r1-s17` | 4 rows, 4 mapped | Geometry only |
| `p-xylene_reference_only` | `p-xylene-r0-s197` | 3 rows, 3 mapped | Geometry only |

The first mapped frame is 0 in each case. The ordered map is 1615 through
1620 for benzene and 1615 through 1622 for para-xylene. The two benzene
entries have the same numeric map and coverage. Verify their requested
entry names and their distinct native jobs. Start a separate Explorer
session with `--experimental-model-entry` for each entry. Same-view
replacement and clearing previous analysis overlays have their own
recorded Chromium control.
[Named archive readback](data/site_ensemble_181l/docking_comparison_2026-12-03/readback.json) ·
[Same-view control](data/e4_direct_open_2026-12-03/README.md).

## Record the result

Record BindingMT, Sabueso, MolSysViewer and MolSysMT revisions, the
bundle and input digests, Python and Qt WebEngine versions, host and
panel width. Per case, record rows, selected pose and frame, ordered
map, evaluated coverage, filter effect and reopen outcome. Include the
scene screenshots and panel or console evidence. Link the result to
E4 and the provider's embedding check.
[BindingMT #76](https://git.uibcdf.org/MolI/bindingmt/issues/76) ·
[MolSysViewer #390](https://git.uibcdf.org/MolI/molsysviewer/issues/390).

## Received in Qt on 2026-12-05

The installed BindingMT candidate verified all three
archive digests, reopened both 3PTB files and checked all four 181L
entries through the public H5BDM reader. The ordered maps, frame
positions and saved analysis counts matched the table above.

Sabueso's software-rendered, offscreen Linux run at `2bb4bcb5` with Python
3.14.10 and Qt WebEngine 6.11.2 passed all six opening and reopening cases.
Its focused admission and lifecycle selection passed 22 checks.
Both 3PTB tables restored their five rows, the saved `pose_1` and frame 0.
Enter opened the score of an unmapped pose with visible focus and kept
the active pose selected. The filter hid two hydrophobic segments,
kept three hydrogen bonds visible and retained both hydrophobic
observations in the inventory. The four 181L captures restored
their named result, rows, mapped pose and saved coverage.

BindingMT verified the receipt bundle's 17 members, the three original
archive digests and the recorded states. From
`/fast_data_2/MolI/sabueso/local_data/bindingmt/h5bdm-viewer-390-2026-12-05/`,
run `sha256sum --check SHA256SUMS`. The SHA-256 of `SHA256SUMS` is
`98f086e4b3729f18196f20e7fda9e37fdb2ddda2d72182929d6e3af2791a39e2`.
[Sabueso checkpoint](https://git.uibcdf.org/MolI/sabueso/src/commit/fc4a18bb7d6c3ab720fd619a7e95085362d1bf4d/devguide/CHECKPOINT.md) ·
[Closed Viewer issue](https://git.uibcdf.org/MolI/molsysviewer/issues/390).

At 1280 × 900, `3ptb-reordered/reopen.png` shows `Rank` and some pose
IDs breaking across lines.
[Saved-result explorer review](https://git.uibcdf.org/MolI/bindingmt/issues/70).

## Integrated Sabueso replay

Sabueso reported 36 passing offline checks on the integrated revision and
repeated opening and reopening the original reordered 3PTB archive and
all four original 181L entries in Qt WebEngine 6.11.2 with BindingMT
`a127e0db` and MolSysViewer `843b802f`. Sabueso #154 is closed.
[Integrated Sabueso checkpoint](https://git.uibcdf.org/MolI/sabueso/src/commit/19d9ce72295af09ea3708015efdb88f83c485d51/devguide/CHECKPOINT.md) ·
[Sabueso #154](https://git.uibcdf.org/MolI/sabueso/issues/154).

## Handoff wheel replay

BindingMT `800f4d21` opened and reopened both original 3PTB files and all
four named 181L entries from the isolated wheel in the pinned Sabueso
Qt WebEngine 6.11.2 host. The installed Python preflight independently
verified each ordered map, table size and analysis coverage. Qt verified
pose position and readback for all six cases, plus the keyboard score
inspector, native filter and retained observation counts on 3PTB.
Wrong versions, contradictory associations, a named file above the
standalone limit and unknown entry names gave the expected refusals.

The first controller reached the task limit on its third simultaneous Qt
window. The retry used the same wheel, saved inputs and resource limits,
with each negative-control window closed before the next opened.
[Archived replay and resource record](../checkpoints/2026-12-05_pilot_handoff.md#exact-evidence).

## Narrow table follow-up

Docking Explorer keeps column headings and pose IDs on one line.
Score summaries can still wrap within their cells, and the table
region remains scrollable.

On Ixtlilton, the reordered 3PTB archive was opened and reopened in
offscreen Sabueso Qt at the same 1280 × 900 window size with Sabueso
`2bb4bcb5` and the MolSysViewer and MolSysMT revisions above.
At a panel width of 337 px and table width of 325 px,
the baseline split `Rank` and all five IDs over two lines. The corrected
layout showed them on one line within the same table width. Pressing
Enter on the first unmapped pose opened its score, while `pose_1`
remained active at position 4. All 27 frontend DOM tests and 65 focused
Python tests passed.

The screenshots, per-cell measurements and pinned profile are in
`/fast_data_2/MolI/bindingmt/local_data/e4-table-layout-2026-12-05/`.
Verify `SHA256SUMS` with SHA-256
`030bc142157cd603fabf09386403d85a1e3ad047701da4ed7b93109c72a3aced`.
The profile pins the corrected panel source by SHA-256. The original
six-case Qt receipt above remains bound to `a127e0db`.

## View-compatible receiver

[BindingMT #70](https://git.uibcdf.org/MolI/bindingmt/issues/70) ·
[Follow-up controls and setup](../checkpoints/2026-12-26_candidate_review.md#follow-up-controls)

Use [Sabueso c75be3c1](https://git.uibcdf.org/MolI/sabueso/commit/c75be3c192bcb3e2682813fc16fe95f311549909)
with BindingMT `3611a93c`, MolSysViewer `a35d909f` and MolSysMT
`942c8483c`. Sabueso adopted `View` in `79e0f55f` after the earlier
desktop receipts. The staged host and distribution both report
`0.17.0+114.gc75be3c1`. Qt WebEngine reports 6.11.2. The installed
`viewer.js` SHA-256 is
`8c9ae5681e45056a9945e5d74326ca4296bdb9a73ed67fc98727ae64413e2b24`.

**Preflight against the prior run.** [compare.mjs](data/candidate_2026-12-26/compare.mjs)
matched both 3PTB cases and all four 181L entries from the December 5
Qt receipt against the installed Python observations. It checked the
active pose, row positions, rank and score presence, mapped counts,
frame 0, saved interaction counts and refusal inventory. The first
comparison incorrectly required two extra refusals for retained 3PTB.
The original controller exercises those two inputs on reordered 3PTB
only. The corrected comparison rejected seven altered records covering
a missing frame, missing score, changed rank, missing refusal, lost
keyboard focus, duplicate 181L entry and changed active pose.

All 27 production panel DOM tests passed on Node 26.3.1 with npm
11.16.0 and jsdom 30.1.3 from an offline installation of the existing
lockfile. The historical [Node receipt](data/pose_interaction_view_source_2026-11-07.json)
pins the verified archive and executable. The DOM tests cannot measure
browser layout. For a fresh comparison after the setup above, run the
Python receiver once in the new environment and verify its output.

```bash
prior="$root/pilot-handoff-800f4d21-20261205T152020"
(cd "$target" && bash receive.sh views)
views="$target/evidence/received/views.json"
cmp "$views" "$saved/received/views.json"
node "$scratch/controller/source/devtools/check_3ptb_receipt.mjs" \
    "$prior/qt-3ptb-reordered/receipt.json" "$prior/qt-3ptb-retained/receipt.json"
node "$data/candidate_2026-12-26/compare.mjs" "$prior" "$views"
```

### Private viewer wheel

The [installed PR retest](data/candidate_2026-12-26/README.md#private-viewer-wheels)
used Sabueso `c75be3c1` and Qt WebEngine 6.11.2 with BindingMT `3611a93c`
and MolSysViewer `3cd17c6d`. Both 3PTB opens and reopens preserved
`pose_1` at position 4 or 1. All four named 181L entries reopened in
fresh views. The six tables matched the measurements below, including
the one-line rank and IDs. Wrong version and association left the live
preview intact. The 181L controls rejected missing and unknown entries.
In retained 3PTB, keyboard inspection of position 2 kept position 1 active
and exposed the score of −6.258 kcal/mol.

The new receipt has 17 Qt captures in `qt-3ptb-reordered/`,
`qt-3ptb-retained/`, `qt-181l/` and `inspection/`. Check
`evidence/host-verified.json` for the package paths and runtime hash.
Use the [offline comparison](data/candidate_2026-12-26/README.md#verify-the-private-pair-offline)
to check these records against the notebook and Python. Keep the original
December 26 receiver below at its original viewer revision.

### Rendered review on 26 December

The [installed pair](data/candidate_2026-12-26/README.md#source-composition)
passed all six opens and reopens on the host above with Node 24.22.3,
Python 3.14.10 and software-rendered offscreen Linux Qt. The 1280 × 900
window had a 1280 × 643 canvas. The [observer](data/candidate_2026-12-26/observe.mjs)
measured frame 0, the Rank label and every pose ID. Each label occupied
one line, including the reordered table that wrapped on December 5.
The [Python reader](data/candidate_2026-12-26/views.py) verifies the
input digests and ordered maps. Qt checks the displayed rows, selected
entry, saved analyses and frame. The reopens create fresh Views.
Camera, scene and selection persistence remain outside this check.

| Entry | Panel / table width (px) | Mapped / rows | Position of `pose_1` | Ordered atoms | Hydrogen bonds / hydrophobic |
| --- | ---: | ---: | ---: | --- | --- |
| 3PTB reordered | 337 / 325 | 1 / 5 | 4 | 3220–3232 | 3 / 2 |
| 3PTB retained | 337 / 325 | 1 / 5 | 1 | 3220–3232 | 3 / 2 |
| `benzene_ensemble` | 347 / 345 | 1 / 3 | 1 | 1615–1620 | 0 / 15 |
| `benzene_reference_only` | 347 / 345 | 1 / 3 | 1 | 1615–1620 | 0 / 15 |
| `p-xylene_ensemble` | 347 / 345 | 4 / 4 | 1 | 1615–1622 | Geometry only |
| `p-xylene_reference_only` | 347 / 345 | 3 / 3 | 1 | 1615–1622 | Geometry only |

Both 3PTB tables kept rank 1 and the mapped frame when inspecting
an unavailable pose. On retained 3PTB, Tab from the first score
gave visible focus to position 2. Enter focused the details heading
and exposed the Vina score of −6.258 kcal/mol. Inspection showed
MolSysMT's Baker–Hubbard method (0.25 nm, 2.094395 rad) with ordered
donor, hydrogen and acceptor indices 3227→3229→1252, 3228→3231→1251
and 3228→3232→1415. The 0.45 nm hydrophobic atom-pair criterion
gave 1270→3224 and 1421→3225. Filtering the hydrophobic layer to
`hydrogen_bond` hid both segments. All three hydrogen bonds remained
visible and both hydrophobic observations remained stored.

An incompatible version and a contradictory association preserved the
active preview. The 181L archive above the automatic opening size limit
required a named entry. An unknown entry was also refused.

The [shared results](../checkpoints/2026-12-26_candidate_review.md#reopen-the-shared-results)
include 17 captures and four receipts. See `qt-3ptb-reordered/`,
`qt-3ptb-retained/`, `qt-181l/` and the additional `inspection/` run.
Compare `inspection/all-families.png` and `hydrophobic-filtered.png`
at the same camera position. `inspection/receipt.json` records keyboard
focus, the full scientific metadata and all five observations.
The controller additions are in `more-qt.py` and `qt-detail.mjs`.

For a fresh rendered run, use the setup above and separate monitored
units in a confirmed turn. Allow up to six minutes per invocation.
Omit transient session addresses and temporary input copies from shared
evidence.

```bash
(cd "$scratch" && bash "$controls/desktop.sh" 3ptb-reordered)
(cd "$scratch" && bash "$controls/desktop.sh" 3ptb-retained)
(cd "$scratch" && bash "$controls/desktop.sh" 181l-comparison)
```

### Integrated viewer and Studio correction

On 26 December Sabueso `c75be3c1` and Qt WebEngine 6.11.2 received
MolSysViewer `8e7f336a` with MolSysMT `942c8483c`. Both the earlier
BindingMT `3611a93c` wheel and the corrected `b12b1c07` wheel opened
and reopened the six selections in the table above. Each retained the
active pose, frame, mapped counts and single-line layout. The two
incompatible 3PTB files left the current preview intact. Tab and Enter
opened the score for unavailable position 2 without changing the active
pose. Filtering retained the five stored observations.

Use the [integrated checks](data/candidate_2026-12-26/README.md#verify-the-integrated-runs)
to compare each set of Qt receipts with its installed Python and
JupyterLab results. The direct transition from Studio was measured in
the live notebook. Qt validates the saved-file receiving path.
