---
summary: Complete and qualify the existing MolSysViewer saved-result explorer.
issue: uibcdf/bindingmt#60
status: partial
opened: 2026-11-03
closed:
severity: medium
verification: measured
area: [viewer, results]
guard: tests/test_viewer_player_receiving.py
normative:
blocked_by: []
supersedes: []
---

# Saved-result addon explorer

## Returning from Studio on the integrated viewer

[BindingMT #120](https://git.uibcdf.org/MolI/bindingmt/issues/120)
reproduced duplicate requests on a live View with MolSysViewer
`8e7f336a`. With the [corrected wheel](../validation/data/candidate_2026-12-26/README.md#corrected-source-and-wheel)
at `b12b1c07`, one public call specifies the explorer and workspace.
The initial cell, the direct saved open from Studio and the explicit
panel control each sent one request and received one mount. The table
returned to position 1 and frame 0 without a page error. All 16
altered transition records failed offline. Repeat the count on
any replacement for this private viewer.

## Initial mount count on the installed branch, 26 December 2026

The [private wheel review](../validation/data/candidate_2026-12-26/README.md#private-viewer-wheels)
found that a single visible table could hide two widget requests. The
`7f5339cf` notebook failed with an anywidget initialization error. A
separate first-cell trace recorded two requests and two replies without
the error. With `3cd17c6d`, the same first display recorded one request,
one reply and the correct active row. [BindingMT #70](https://git.uibcdf.org/MolI/bindingmt/issues/70)
received the [integrated provider](../validation/data/candidate_2026-12-26/README.md#integrated-viewer-and-studio)
after [MolSysViewer #410](https://git.uibcdf.org/MolI/molsysviewer/issues/410) closed.

## Automatic first display on the provider branch, 26 December 2026

With the same BindingMT wheel, [MolSysViewer PR 412](https://git.uibcdf.org/MolI/molsysviewer/pulls/412)
opened the five rows in a fresh kernel without a second cell. The
[automated retest](../validation/data/candidate_2026-12-26/README.md#viewer-panel-retest)
checked both widths, the active pose at position 4 and frame 0, and all six
saved selections. [BindingMT #70](https://git.uibcdf.org/MolI/bindingmt/issues/70)
should repeat this on the integrated provider. Retain the explicit step
below for the original wheel.

## First display on the installed View pair, 26 December 2026

BindingMT `3611a93c` and MolSysViewer `a35d909f` load the saved molecule,
pose association and interactions. On first JupyterLab display the
BindingMT add-on was enabled but the table did not appear within 23.5 s
of the canvas. In the next cell `view.set_workspace('bindingmt')` opened
all five rows. [MolSysViewer #410](https://git.uibcdf.org/MolI/molsysviewer/issues/410)
tracks this behavior. Verify the table, position 4 and frame 0 in a
fresh kernel before removing the instruction for an updated pair.

The [installed notebook record](../validation/data/candidate_2026-12-26/README.md#jupyterlab-walkthrough)
distinguishes activation from saved-state correctness and preserves
the failed widget attempts. It also shows an [obsolete edit target](https://git.uibcdf.org/MolI/molsysviewer/issues/411)
after replacement despite an empty interaction inventory. [BindingMT #70](https://git.uibcdf.org/MolI/bindingmt/issues/70)
owns the consumer checks.

## Direct H5BDM reopen

BindingMT opens a saved docking archive in Docking Explorer and selects
the verified saved frame for each available row. See the
[3PTB and 5X72 receiving](../h5bdm_implementation_plan.md#reopen-a-saved-docking-study-in-docking-explorer)
and the [3PTB walkthrough](../../examples/docking_3ptb/README.md#reopen-the-h5bdm-in-another-session).

### 3PTB notebook review — 2026-11-29

JupyterLab 4.6.6 in Chrome 158.0.8127.36 rendered the copied study with the
explicit nine-heavy-atom reference loaded. The initial browser run showed
the receptor, search box and trajectory indicator `1 / 5`. Studio started
collapsed. In the completed run the live Viewer add-on was enabled explicitly
after the first canvas rendered, using the
[documented second cell](../../QUICKSTART.md#open-a-saved-docking-study).

Clicking poses 5 and 1 selected Mol* frames 4 and 0 (zero-based), matching the
kernel's active pose and frame indices. The active rows showed `pose_5` and
`pose_1`, ranks 5 and 1 and Vina scores of −3.51 and −6.42 kcal/mol. The
browser buttons and the kernel agreed when
the box and reference were each hidden and shown again. The run observed
Mol* frame changes, control text and visibility state. The portable notebook
and two original input copies are under
`.molsyssuite/bindingmt-core-review.CnbNxq/review/`. The completed browser
receipt (`observations.json`, SHA-256
`90f7ec43c22fe271662e5c437fccaaea91382a7c1b931dd3558efd1f3d345054`) and
screenshot are in the sibling `live-panel/` directory. Earlier
attempts remain with their diagnostics. This is editable source receiving
on one notebook host.

### 3PTB visual framing on the private wheel — 2026-11-29

JupyterLab 4.6.6 and Chrome 158.0.8127.36 loaded the same copies in the
[isolated `a7ddbb3f` wheel](../h5bdm_implementation_plan.md#private-wheel-receiving-for-the-core-checkpoint).
The collapsed Studio left an unobstructed 1003 × 479 Mol* canvas. At the
initial pose, the receptor and wireframe fit in the viewport. At pose 2,
focusing on the reference region made the reference distinguishable alongside
the orange docking pose. The operator can repeat the camera action from the
[3PTB example](../../examples/docking_3ptb/README.md#reopen-the-h5bdm-in-another-session).

The Studio controls hid the box at frame 0 and hid and restored the reference
at frame 1. Camera snapshots and current frames agreed within each capture
pair. Decoding the PNGs independently and comparing pixels with a change of
more than 80 on any 8-bit channel located the box inside the overview and
the reference around the ligand. The reference masks before and after the
toggle overlapped by 98.2% (intersection over union). This measures the
rendered overlay under one camera and host. The separate positional RMSD
remains the numerical pose-to-reference measurement.

The [reference archive and ligand digests](../h5bdm_implementation_plan.md#reopen-a-saved-docking-study-in-docking-explorer)
and their original pose identities remained fixed. The 80.1 s private
wheel browser run kept one logical CPU, one native worker and a 13 GiB host
reserve. Raw captures and diagnostics are under `live-visual-wheel/` in the
review directory. The browser receipt SHA-256 is
`fd104b631f9a1970e9b52709b7e096b3b9420b59db9e6ccb90a78cb5a6260694` and the
pixel comparison SHA-256 is
`8db04885e8248d6e8f7c8356913ef275421ed2e206bc01911246f48800f91b96`.
Two earlier editable runs captured both overlays before reaching their
script timeout during an additional pose check. The installed visual scope
is received for 3PTB. The [full Linux gate](../RELEASE_MILESTONES.md#full-linux-qualification-of-the-030-source-candidate)
passed on selected source `f7e6df6b`.

## Studio addon title

MolSysViewer's Studio Addons menu shows **BindingMT** from the workspace
specification. Docking Explorer and Search Domain keep their panel titles.
The `MolI_dev@3.14` editable check used the local MolSysViewer checkout
based on `4aa8e3aa`. It passed all 15 addon and frontend contract tests,
including the title assertion. A fresh view's workspace registry reported
the expected title and both panel names. Hosted CI was deferred.
Reopen the view from the updated editable checkout for the live review.

## Python panel shutdown received — 2026-11-24

The [panel shutdown checkpoint](../checkpoints/2026-11-24_viewer_panel_shutdown.md)
verifies both normal widget cleanup and interpreter exit with mounted panels.
The earlier lifecycle diagnosis below is resolved for the qualified source
composition. Browser/comm/canvas acceptance retains its separate scope.

## Canonical BindingMT addon receiving — 2026-11-11

[#108](../archive/rename_bindingmt.md) receives `molsysviewer_bindingmt`, addon/workspace
`bindingmt`, canonical state/CSS identifiers and current public exceptions with
the existing Python result/frame/interaction controls and **23/23 DOM cases**
on exact Node 26.3.1 / jsdom 30.1.3. Production ESM input hashes remain recorded.
This does not receive the deferred real browser/comm/canvas workflow.

Some successful installed widget runs emit unraisable interpreter-shutdown
errors after pytest completes: `Widget.__del__` calls the addon's `close` /
`_detach`, then decorated provider `unobserve` attempts an import after
`sys.meta_path` becomes `None`. No failure/skip is hidden in the test outcomes.
Keep this lifecycle diagnosis open here; determine explicit test/widget cleanup
and provider responsibilities before attributing a provider defect. Do not
suppress the error or infer browser acceptance from a zero process exit.

## Current editable interaction-view receiving — 2026-11-08

[All eight original Python/native cells](../validation/e4_view_editable_2026-11-08.md)
pass normal then pm/fs on consumer `204f5f6c`, actual editable MolSysMT `fab8cbccf`
and Viewer `1187fc18`. Original molecular/action blocks and native widget test
are byte-identical; full result/typed/native equality, pose/frame association,
real widgets/visuals, navigation, export, refusals, source nonmutation and owned
cleanup pass. Exact source/native/import custody and final caller/provider
restoration pass. The 351-member primary/17-member reader archives preserve
two setup failures and one reader failure separately; final independent reading
passes without scientific imports or molecular replay. Published test-tool
1.2.2 custody is distinct from the editable runtime and stale build labels.

**Status remains partial:** actual browser/comm/canvas is unreceived under the
maintainer's #52/#60 scheduling hold; this receives the complete Python route.
The preceding editable catalog receiving clears #642 for the one-carrier
development profile, superseding the historical persistence hold below.
No package/installed/public/platform or full E4/Core/Extended acceptance follows.
Wait for the ongoing #256 provider handoff; preserve E3's lossless-reference
gate and continue only independent accepted work. No remote CI is dispatched.

## Exact installed interaction-view receiving — 2026-11-07

[The separately registered new-candidate receiving](../validation/e4_pose_interaction_view_installed_2026-11-07.md)
passes all eight real-provider cells normal/pm-fs on source `2ef82d2`, wheel
`0.0.0+310.g2ef82d2`, SHA-256
`6db76835f4f3f9c41d06a163cb3a4fbc9e780597bfd89d2fc6a75d29cff31133`.
Each profile covers the retained original, explicitly reorders its complete five
records to select index3/frame0, distinguishes native unevaluated/evaluated-empty
coverage and passes the one existing two-frame widget/callback regression.
The first three cells each render twice through public `dmt.view`, create real
provider visuals/widgets, receive live metadata/queries/summary/export, preserve
four refusals, owned cleanup and system-replacement invalidation. Complete original
results/native/typed data stay exact; no new science or runtime change occurs.

Two receiver setup failures and one pre-process label rejection are preserved.
The native retry uses archive-verified cached Conda Pytest Receptor1.2.2 in a
separate 15-file prefix; no source fallback or shared-prefix mutation. Every group
is terminal, within declared resource/call limits, without resource interruption.
The [342-member primary archive](../validation/data/e4_pose_interaction_view_installed_2026-11-07/manifest.json)
is `a6b92821b8c5af375fcadbb8e64f6e2cf01015283b95e33ea47af53a3e692606`;
the [17-member reader companion](../validation/data/e4_pose_interaction_view_installed_reader_2026-11-07/manifest.json)
is `50a1acecae7b7ec418b17ed1bef439b49d6660d6c84edc36a75c1ed1c6a44f13`.
Independent standard-library reading passes in 40.739 s without scientific
imports/replay. Source186/DOM23 retain their preceding exact-source scope.

**Status:** partial. Audit remaining #80/#60 workflow criteria against this
received one-carrier route. Actual browser/comm/canvas stays under the maintainer's
#52/#60 scheduling hold. Positive-source persistence remains failed under
MolSysMT #642, despite owner triage. Other-carrier projection, broader Core/E4/E5,
E3 #604, independent scientific reproduction and public/minor/platform delivery
remain open. No manual CI is dispatched; #28 exact-head hosted evidence stays
missing. #50 task custody review is 2026-11-14; original migration files stay
untouched/untracked. Full #73 and the active objective remain unproven.

## Interaction view source increment — 2026-11-07

[#80's explicit binding route](../validation/pose_interaction_view.md) extends
`dmt.view` to an admitted `PoseInteractions` without truncating the original
result or mapping frame 0 to the wrong collection member. It displays provider
interaction visuals, live evaluated/unevaluated/unavailable metadata and explicit
geometry availability. Callback/Python/context/panel navigation, summary/export,
foreign visual ownership and cleanup/retry boundaries have source controls.
Normal result rendering releases the restricted map; no analysis is broadcast.

The final complete selection passes 186 source/protocol Python cases, including
28 new view controls and seven frontend contracts. The locked exact served ESM
passes 23 DOM cases (two new). Original DOM examples remain unchanged; a fifth
binding example is tied to fresh production panel output. The initial accidental
native test selection remains failed; its guard prevents molecular execution.
That native test is explicitly excluded from the repeated source selection and
retains its actual provider gate. No existing installed/provider result is
relabelled as this new route's receiving, and no browser/comm/canvas runs.

The [receipt](../validation/data/pose_interaction_view_source_2026-11-07.json) and
[178-member archive](../validation/data/e4_pose_interaction_view_source_2026-11-07/manifest.json)
preserve exact source/tool identities and raw failures/completion. Runtime
resources add the new adapter only; task-isolated Node26 leaves Conda unchanged.
Next build/receive the new exact candidate normal/pm-fs on original carriers,
including real visuals, frame/pose mapping, lifecycle and the excluded native
regression. Public minima/artifacts, actual visual C6, #52/#60, broader E4/#80,
MolSysMT #642 and #28 hosted evidence retain separate ownership. Keep partial.

## Public artifact boundary — 2026-11-04

[Public Viewer 0.24.0 build-1 receiving](../validation/public_viewer_receiving.md)
fails independently of the successful development-source checkpoint below.
Payloads/origins/closure pass, but actual addon selection reports 119 passes,
7 failures and 36 errors. Fresh public-provider probes confirm missing handle
readback and synchronous frame callbacks; initialization errors are retained for
triage. MolSysViewer #294 owns the additive public-file handoff. No downstream
substitute, changed source pin or numerical minimum is introduced. The saved-case
notebook stops before kernel launch/preparation. This proposal remains partial
for live frontend observation, which this public-artifact test does not replace.

## Public player notification receiving — 2026-11-03

[Current receiving](../validation/player_notifications_receiving.md) adopts
MolSysViewer `78ede79e`, delivered for #291, while keeping molecular-provider
pins and BindingMT runtime unchanged. Thirteen actual player/widget guards
cover immediate Python navigation/playback notifications, duplicate suppression,
lifecycle and failure boundaries. The old provider fails informatively; the new
selection passes 98 tests. Explicit readback remains covered independently.

The complete source-free installed suite passes **1,449 tests**, zero skips,
in 848.90 s, with all consumer/provider payloads and loaded origins verified.
It reuses the original SPDX consumer wheel from `50d8e33` and a distinct
qualification harness `1c34392`. The new five-cell real-kernel 3PTB companion
also passes immediate navigation assertions, preserving original science and
33 original files; its kernel is shut down. The provider blocker is removed.

This proposal remains **partial** for real frontend comm/controls/canvas and
visual C6 acceptance. No maintainer interaction is required now. Public
dependency minima and artifact/platform admission remain #30/#47. Historical
entries below retain their original provider and artifact identities.

## Shipped JavaScript exercised in a DOM — 2026-11-03

[The DOM checkpoint](../validation/addon_dom.md) adds 21 passing JavaScript
cases and six backend/module contract cases. The complete local Python selection
passes 78 cases without skips. Exact production `_esm` modules execute in isolated
jsdom contexts; panel actions, display meaning, updates and subscription cleanup
are checked. Production runtime and the original wheel/notebooks remain unchanged.
The sandbox launch failure and 20-pass/one-expectation-failure run are retained
before the corrected 21-pass result; no provider defect is inferred.

A separate `Addon DOM` workflow keeps the original scientific jobs/source pins
unchanged. Its one new reviewed workflow brings the inventory to ten routes,
with four scientific contexts preserved. MolSysSuite #161 owns review of a
reusable optional starter pattern. This remains DOM/model-double evidence:
real comm transport, provider callback delivery, rendered pixels and C6 remain
unaccepted. No maintainer interaction or public release is required now.

## Private installed-addon checkpoint — 2026-11-03

[Installed receiving](../validation/addon_installed_receiving.md) qualifies the
private wheel produced at `376679c`, including its actual addon discovery,
installed resources, **1,430 passing installed tests** without skips and five-cell real-kernel
3PTB companion. Only installation/origin/provenance checks differ from the frozen
source notebook; all later scientific/widget cells are identical. The receiver
is independent, dependency closure passes and task kernels are shut down.

The maintainer review remains deferred. No browser/canvas acceptance, C6, public
package or other platform follows. #291 remains provider-owned, and this proposal
stays partial. The original source/kernel evidence below is not relabelled.

## What

Complete the existing `molsysviewer_bindingmt` workspace as a faithful explorer
of saved results, then qualify its actual controls in live Jupyter. The human
accepted this bounded plan after comparing the MolSysMT, ElastNetMT,
PharmacophoreMT and TopoMT addons. Source references and the complete acceptance
criteria are retained in [#60](https://github.com/uibcdf/bindingmt/issues/60).

## How

The first implementation separates collection/frame index, one-based display
position, optional scientific rank and optional pose identity. The panel sends
zero-based indices; the existing Python `set_active_pose(view, rank)` argument
and `runtime.active_pose_rank` retain their legacy one-based position meaning.
The new read-only `runtime.active_pose_index` exposes that mapping explicitly.
No result order or scientific rank is changed.

Explorer rows, selected-pose summaries and the addon export use the same detached
presentation records. Each score carries its name, scalar value, declared unit
and existing scientific descriptor. Undescribed scores remain unknown, including
scores named `vina`. The workbench distinguishes top-pose scores from the
selected pose; the compatibility scalar `top_score` contains only a real Vina
value, including zero, or `None`. Other metrics are available in `top_scores`.

Mounting, refreshing and navigating no longer compute RMSD. No recorded
comparison is currently bound to this presentation, so the panel states that
RMSD is unavailable. The public scientific evaluation API remains available
separately. A later comparison action needs explicit correspondence, reference,
frame, policy and unit attribution, with molecular operations in MolSysMT.

At first-slice source `1c96052`, the selection of presentation, existing
addon/reference, score and reporting tests passes **104 cases**, zero skips,
on routine Python 3.14.7
(11.89 s; 26 existing legacy-H5MSM warnings). It includes 28 presentation cases
and real provider-built frame coordinates for scientific ranks `[7, None, 1]`.
Ruff lint/format, generated indexes, whitespace checks and Explorer ESM syntax
validation pass. Exact-head hosted CI is tracked separately on the issue.
The initial new-test
run had 26 passes and two failures caused by calling the wrong PyUnitWizard
policy-inspection API in the test. The corrected test uses the documented
`puw.configure.report()`. No provider defect is inferred.

### Panel state and owned visuals — second slice

Mounted widgets now refresh together after completed BindingMT actions, including
Python adapter calls and context actions. Each widget publishes its own
`explorer` or `domain` subrecord through public `set_state`, retaining the
supported direct messages. Initial/reopened panels read current public state.
Subscriptions use `on_frame_change` / `off_frame_change`; unmount/close detaches
only that widget. Widget references in the per-view runtime are weak.

Manual **Refresh**, workbench summaries and addon exports read `player.index`,
owned shape metadata and reference-region visibility from public APIs. A datum
being supplied is distinct from its visual being available. Missing visuals
disable their controls with an explicit prerequisite; provider query/action
failures remain errors. Domain state declares angstrom and angstrom**3, and the
frontend refuses other display-unit records rather than interpreting them silently.

Search-domain rendering records actual returned handles, validates geometry
before replacement and refuses caller-owned tag collisions. Clear/disable
deletes only still-owned handles, including renamed/custom-tag shapes; reused
tags are preserved. Failed deletion retains outstanding handles for retry.
Cleanup releases the result/reference/domain binding while leaving molecular
scene data in the Viewer. Loading a new result requires receptor/partner inputs
before any scene loading and does not inherit an omitted reference or old domain.
Scene loading remains a series of public provider calls, not a transaction.

The headless integration guard uses the public widget resolver and the same addon
classes to check their reactive namespace, selection,
domain visibility and cleanup. This is Python contract evidence, not an observed
frontend/canvas session.

The addon specification reports `bindingmt.__version__` instead of the former
hardcoded `0.1.0`; the existing contract test checks that identity.

The final routine selection passes **148 tests**, zero skips, in 16.77 s with
28 legacy-H5MSM warnings. It includes source fidelity, 20 new state/ownership
cases, real reference/reload guards and the administrative distribution controls.
A separate **51-case** addon/state/reference selection passes in 12.44 s with
the ordinary-installed qualified provider composition (28 legacy warnings).
That selection imports this source addon with the retained providers; it does
not qualify a new ordinary-installed BindingMT artifact. Ruff lint/format,
both panel ESM syntax checks, whitespace and generated indexes pass. Exact-head
hosted results remain separately recorded on #60.

### Original provider and distribution follow-up — historical

The original ordinary-installed Viewer probe at qualified `ca7ebea6` loads two
frames and registers a public callback. After Python `go_to_structure(1)`, the
index is 1 and the callback list remains empty. Current Viewer main `d72f93f7`
retains that implementation by inspection. The request for consistent public
Python-navigation notifications is
[MolSysViewer #291](https://github.com/uibcdf/molsysviewer/issues/291).
At that checkpoint, immediate notification after unrelated Python player calls
awaits the provider. The later
[notification receiving](../validation/player_notifications_receiving.md) at
`78ede79e` delivers and qualifies that behavior, including the real-kernel
companion and private installed suite. Preserve the original failed probe as
historical evidence; #291 is not a remaining implementation prerequisite.
There is no polling, player replacement or private-field observer. Unrelated
direct visibility edits are still read on mount/Refresh.

The first implementation head `1c96052` has a failing distribution job in
[CI 41689015547](https://github.com/uibcdf/bindingmt/actions/runs/41689015547/job/126102325478):
23 controls pass and the full-inventory guard detects the omitted
`_presentation.py`. Its earlier 104-case selection did not cover that gate.
The declared resource inventory now includes that module, `_scene.py` and
`panels/_base.py`. The unchanged administrative guards pass 24 cases with the
accepted immutable SDK; current source/CI receipts are recorded separately on
#60/#47. No old artifact or qualification is relabelled.

## Why

The old table selected rows by scientific rank while the player selected frames
by collection position. Missing ranks were fabricated from position. The old
workbench also replaced a legitimate Vina zero through boolean fallback, and
arbitrary score values were labelled kcal/mol. The current guards exercise those
failure mechanisms, score-definition detachment, non-default pm/fs/kJ/mol policy,
invalid selections, provider refusal and independent view state.

## What was refuted

A new renderer or workspace scaffold is unnecessary: BindingMT already ships
the addon entry point, workspace, widgets and adapters. Other scientific addons
provide architectural examples, not new dependencies. Widget action tests and
JavaScript syntax validation establish no live frontend/canvas acceptance.
Captured backend files and detached results do not establish complete molecular
inputs. No molecular reconstruction belongs in the presentation layer.

## Scope and exclusions

All runtime changes are in the BindingMT-owned addon. MolSysViewer owns the
generic host, lifecycle, transport and rendering; MolSysMT owns molecular
conversion, selection, correspondence and coordinate work. No provider pins,
package metadata, scientific algorithms, result schemas, historical receipts,
preparation, energy calculations or searches are changed.

The shared development environment retains unrelated dependency-closure
conflicts; this source test selection is not an ordinary-installed artifact
qualification. CI uses the unchanged controlled provider composition. That source
slice built no new wheel and established no release, platform admission or visual
acceptance. The later private-wheel qualification is recorded separately above.

## Acceptance criteria

The [new notebook](../validation/addon_3ptb_workflow.md) completes all five code
cells in a real kernel, checking actual saved-case coordinates/identity and
resolved Python widgets without a maintainer interaction. Its new receipts
retain the failed assertion attempt and successful correction separately. Each
attempt explicitly recreates the declared inputs; no new searches or energy
calculations occur. The result stays detached and all 33 monitored original
files are unchanged. Current export bytes differ and are not substituted into
the original execution. The kernel is shut down after capture; no browser is
connected. Actual frontend observation and the maintainer review remain deferred.

Data fidelity, addon-origin synchronization, explicit readback and ownership
guards are implemented. Immediate Python player notifications arrived with
MolSysViewer #291. The live 3PTB notebook reviews exercise the table,
navigation and overlay controls and check the rendered framing and reference
comparison. Standalone HTML, Qt and popup-specific qualification retain
their own host scope. The private `0.3.0` source tag points to `f7e6df6b`, which
passed the full Linux run.

The historical scene review is tracked under #52. Public delivery stays with
#30/#47, and molecular recovery/reader limits with #4/#49/#33 and the providers.
