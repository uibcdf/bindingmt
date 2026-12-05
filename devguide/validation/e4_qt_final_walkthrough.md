# Final E4 walkthrough in Sabueso Qt

Pin BindingMT candidate `a127e0dbd6093691d5b00d4b976a26830c53624f` and
Sabueso `2bb4bcb5124b333b2c83db92a1d766192441832b` for the #390
walkthrough. Sabueso verified the maps when opening and reopening the
original 3PTB result and all four 181L entries on Linux Qt WebEngine
6.11.2. Its focused admission and lifecycle selection passed 22 checks.
Record the MolSysViewer source revision and `viewer.js` SHA-256 for the
embedded pose-table correction.
[Candidate qualification](../releases/0.5.0_candidate.md) ·
[Pinned Sabueso source](https://git.uibcdf.org/MolI/sabueso/src/commit/2bb4bcb5124b333b2c83db92a1d766192441832b) ·
[Sabueso receiving](https://git.uibcdf.org/MolI/sabueso/issues/154) ·
[MolSysViewer pose table](https://git.uibcdf.org/MolI/molsysviewer/issues/390).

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

On 2026-12-05 the installed BindingMT candidate verified all three
archive digests, reopened both 3PTB files and checked all four 181L
entries through the public H5BDM reader. The ordered maps, frame
positions and saved analysis counts matched the table above. This is
the input preflight. The desktop table and keyboard checks await
the corrected MolSysViewer build.
