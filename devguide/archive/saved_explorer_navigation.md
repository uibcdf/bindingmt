---
summary: Opening a saved study from Studio can request the explorer twice.
issue: https://git.uibcdf.org/MolI/bindingmt/issues/120
status: resolved
opened: 2026-12-26
closed: 2026-12-27
severity: medium
verification: measured
area: [viewer, results]
guard: tests/test_h5bdm.py
normative:
blocked_by: []
supersedes: []
---

# Opening the explorer from Studio

## What

Opening retained 3PTB in a live View after inspecting the reordered
study in Studio produced a correct table and the page error
`[anywidget] Failed to initialize model.` The [first-display fix](https://git.uibcdf.org/MolI/molsysviewer/issues/413)
was present. The first cell had one explorer request and one mount.
The second opening, from Studio, had two of each.

## How

With the `3611a93c` BindingMT wheel, MolSysViewer `8e7f336a` and
MolSysMT `942c8483c`, open the reordered file, select Studio and its
Interactions tab, then call `bmt.view(retained, view=view)`. Count
`panel_navigate` and `mount_addon_panel` on the Jupyter kernel.
The two requests were 2 ms apart. The first explorer model closed
52 ms after it opened. The page reported an initialization error
2,006 ms after that opening. These are browser observations.

Return to Studio before each of two controls. Calling
`set_panel_mode('addons')`, `set_workspace('bindingmt')` and
`set_workspace_panel('explorer', workspace='bindingmt')` together
reproduced two requests and two mounts without opening a file.
Calling the last method alone produced one of each. All three paths
ended at position 1, pose 1, frame 0.

## Why

Selecting a workspace already requests its entry panel. An explicit
panel request can then arrive before the pending widget is ready.
BindingMT can express the complete destination in one public call.
The saved-study path now does so.

## What was refuted

Counting visible tables misses the duplicate. The three-call control
produced no page error despite two mounts. The error alone cannot
identify which widget failed. The [camera readback](https://git.uibcdf.org/MolI/molsysviewer/issues/414)
that interrupted the original editor check was unnecessary to trigger
the failure from Studio.

## Scope and exclusions

Only saved-study navigation changes. Preserve the viewer APIs, user
selections, molecular inputs, stored results and original receipts.
Keep the private version decision with [BindingMT #7](https://git.uibcdf.org/MolI/bindingmt/issues/7).

## Acceptance criteria

`test_view_saved_docking_requests_one_explorer_from_studio` checks the
single explicit destination on a reused View. Repeat the direct Studio
transition with the installed fix, verify one mount, and compare the
six saved selections in Python, JupyterLab and Qt. Keep the first
failure separate from any successful replay.

## Resolution

[BindingMT b12b1c07](https://git.uibcdf.org/MolI/bindingmt/commit/b12b1c0721522bb9745be00e590eb2860dc2cd47)
uses only `set_workspace_panel('explorer', workspace='bindingmt')`.
The regression failed on the earlier wheel at `set_workspace` and
passed with the corrected checkout and wheel. The full Linux suite
passed 4,467 cases with 26 missing-input skips. The 207 focused
installed tests and 18 H5BDM checks passed.

In the fresh direct-transition notebook the initial display, the
saved open from Studio and the one-call control each recorded one
request and one mount. The latter two showed one table at position
1 and frame 0 with `pose_1` active. No page errors occurred. A
second notebook completed all six selections and editor reset.
Python and Sabueso Qt agreed. The offline reader rejected 16
mutations of the Studio record.

The [verification instructions](../validation/data/candidate_2026-12-26/README.md#verify-the-integrated-runs)
cover the original failure, successful retry, isolated transition and
corrected wheel. The earlier camera discrepancy remains with the
viewer. [BindingMT #70](https://git.uibcdf.org/MolI/bindingmt/issues/70)
and [#76](https://git.uibcdf.org/MolI/bindingmt/issues/76) retain the
broader explorer and interaction reviews.
