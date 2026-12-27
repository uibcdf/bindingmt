---
summary: Opening a saved study from Studio can request the explorer twice.
issue: https://git.uibcdf.org/MolI/bindingmt/issues/120
status: partial
opened: 2026-12-26
closed:
severity: medium
verification: reproduced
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
