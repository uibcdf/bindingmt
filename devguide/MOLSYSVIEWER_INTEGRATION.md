# MolSysViewer Integration

## Goal

Docking should be explorable as a scientific result, not merely exported as coordinates.

BindingMT ships `molsysviewer_bindingmt`, a dedicated MolSysViewer addon that
understands `DockingResult` and `DockingPose`. Its bounded interactive
qualification is tracked in [#60](https://github.com/uibcdf/bindingmt/issues/60)
and the [current proposal](pending_proposals/qualify_saved_result_addon.md).

Following the MolSysViewer ownership model, the addon belongs to the BindingMT repository
and package distribution. MolSysViewer provides the host API; BindingMT owns the docking
integration.

## Studio style and usability

The 0.5.0 review compared BindingMT with **OpenCASTp → Cavities**,
**ElastNetMT → Model**, and Studio's native **System**, **Regions** and
**Interactions**. The reviews used local source and the visible panels
in Chromium/JupyterLab. The provider workflow documentation covers the
result actions and scientific scope.
[Initial browser evidence](validation/data/studio_addon_review_2026-12-03/README.md) ·
[System follow-up](validation/data/studio_system_review_2026-12-03/README.md).

The live notebook recipe uses MolSysViewer's height-only
`view.set_dimensions(height="720px")` starting with the verified
provider revision `6f85283a`. It preserves width in the 3PTB and 181L
notebooks.
[Updated notebooks and browser captures](validation/data/studio_notebook_dimensions_2026-12-04/README.md).

| Reference | Convention to apply to BindingMT |
| --- | --- |
| [MolSysViewer add-on contract](https://git.uibcdf.org/MolI/molsysviewer/src/branch/main/docs/content/developer/addons.md#aesthetics-and-css-guidelines) | Inherit Studio typography, use its dark surface and document-scoped panel styles, and leave navigation and widget lifetime to the host. |
| [Native Studio interaction contract](https://git.uibcdf.org/MolI/molsysviewer/src/branch/main/devguide/studio_interaction_contract.md) | Keep the main actions reachable in narrow panels, use named controls with visible keyboard focus, and preserve focus and drafts when readback updates the panel. Interactions separates saved analyses, inspection, display filters and creation. |
| [Native System](https://git.uibcdf.org/MolI/molsysviewer/src/commit/acf2edd211def5e3c9180a6c6849566694f3a894/molsysviewer/js/src/ui/panels/system-panel.ts) | Use a compact identity card and keep read-only inspection separate from selection. Preserve the mounted list while the active selection changes. Give empty panels a distinct message. |
| [OpenCASTp cavities](https://git.uibcdf.org/MolI/opencastp/src/branch/main/docs/molsysviewer_addon.md) | Bring row selection and action feedback close to the result. Use native buttons, retain the selection across its readback, and put detailed scientific metadata under a disclosure when the panel has an inspector. |
| [ElastNetMT Studio](https://git.uibcdf.org/MolI/elastnetmt/src/branch/main/devguide/elastnetmt_addon_plan.md) | Use task-oriented panels with a clear primary action, compact fields and progressive disclosure. Keep scientific results and the visual presentation separately inspectable. |

Docking Explorer shows the active position, pose ID, recorded rank and
saved interaction coverage next to pose navigation. Zero observations and
unevaluated analyses remain explicit. The table keeps the original order
and identifies poses with unavailable geometry in text. The score column
shows the recorded ranking score when present, a sole named score, or the
number of named scores. Its button opens a full-width inspector for that
pose, including poses without geometry. Each score exposes its original
value, unit and declared method, preferred direction and comparison
context. Inspection leaves the active pose in place. Acknowledgements
with the same poses preserve the open details, row and focus. A labeled
position field retains an in-progress edit during unrelated updates and
reports invalid submissions. A loaded result with no poses has its own
empty message. Coverage clears when the next result has only a saved
geometry map.

Search Domain uses the same panel styling and show/hide vocabulary. It
displays center, size and volume with their recorded units. A box derived
from a different domain is labeled as an approximation. Empty, malformed
and unavailable states expose their relevant action, explanation or
disabled control. Both panels show provider errors as text.

The Chromium/JupyterLab comparison established the 363 px layout and
keyboard behavior on the development source. The candidate review
exercises the full saved-result journey, including native Studio
interaction filters, the contrasting coverage states and retiring the
previous overlays on scene replacement. Record the desktop review in
Sabueso Qt against the same short usability route. The release plan
specifies the fixtures, expected states and evidence by host.
[Candidate walkthrough](releases/0.5.0_plan.md#run-the-candidate-walkthrough) ·
[BindingMT #76](https://git.uibcdf.org/MolI/bindingmt/issues/76).

## Core MVP visualization

Display together:

- receptor;
- search domain;
- selected ligand pose;
- optionally native/reference ligand;
- pose rank and named scores.

With an admitted result and its explicit molecular inputs, the existing public
entry is:

```python
import bindingmt as dmt

viewer = dmt.view(
    result,
    receptor=receptor,
    partner=partner,
    reference=reference,
    search_domain=domain,
)
```

`dmt.show` is an alias. This is an API composition example, not an instruction to
launch the deferred visual review. A detached saved result does not restore its
molecular inputs; use the declared [workflow prerequisites](human_workflow_review.md)
and [saved-result addon contract](pending_proposals/qualify_saved_result_addon.md).

## Docking Explorer — current bounded iteration

The existing Explorer and Search Domain panels are the first interface. Pose
selection uses collection/frame index, displayed separately from optional
scientific rank and identity. Named scores retain their existing descriptors
and units; absent meaning is explicit. Mounting and navigation perform no
implicit RMSD calculation. The [3PTB live notebook review](pending_proposals/qualify_saved_result_addon.md#3ptb-notebook-review--2026-11-29)
and the [0.5.0 Studio review](#studio-style-and-usability) record the
bounded live and panel behaviour.

Mounted panels refresh after docking adapter/context actions and subscribe to
public frame callbacks with per-widget teardown. They publish separate state
records in the addon namespace and offer explicit Refresh for public scene
readback. MolSysViewer #291 has delivered synchronous notifications for public
Python player navigation. [Controlled source/private receiving](validation/player_notifications_receiving.md)
at Viewer `78ede79e2e345593db5bfe80d246d3f6c70bd005` verifies immediate addon
panel state after those calls; it is no longer a missing source capability.
The [reviewed public Viewer 0.24.0 build 1](validation/public_viewer_receiving.md)
does not provide that qualified handle/callback behavior. Its public-artifact
disposition remains MolSysViewer #294 and BindingMT #30/#47; do not infer a
compatible public pair or new minimum from source/private success.

Search-domain handles, rather than tag names alone, determine
cleanup ownership. Missing visuals are prerequisites; provider failures remain
errors. Clear/disable releases the docking binding and its owned shape outputs,
leaving molecular scene data with the Viewer.

The bounded Core C4/C6 review received the 3PTB box, reference and saved
navigation in Chromium and on a private wheel. Apply that evidence to its
declared profile. E4 adds saved interaction association, native filters and
overlay cleanup to the live candidate workflow. Record corresponding
Python, host control and rendered scene observations.
[Core candidate review](CORE_MVP_STATUS.md#candidate-review-for-the-rigid-vina-profile) ·
[E4 review](releases/0.5.0_plan.md#1-close-the-live-interaction-view-review).

## Structured interactions — partial receiving

[E4/#80](pending_proposals/receive_docking_interaction_analysis.md) now receives
one bounded 3PTB workflow with normal/pm-fs profiles, typed/H5MSM
persistence, filtering, original-pose association and independent saved readers
from producer `5952053`. The [interaction guide](validation/installed_3ptb_interactions.md)
preserves original files, failed attempts, named definitions and scientific limits.

The addon opens standalone analysed H5BDMs through `bmt.view(path)` and
analysed study entries through `bmt.view(path, entry=...)`. Readback checks
the exact saved pose binding, metadata and coverage before replacing the
scene. An explicit reference ligand uses the geometry view because adding
it changes the carrier atom axis. The original one-carrier
`PoseInteractions` route also remains available. The analysis carrier
includes five H added by MolSysMT beyond the original thirteen-atom docking
pose, so verify its atom and frame indices against the bound carrier. Use
supported MolSysMT correspondence, projection and query operations and
MolSysViewer's generic interaction contracts. Report uncovered reusable
needs in those providers. Preserve evaluated-empty and unevaluated data,
methods, units, producers and the original result. Loading, navigation
and display receive existing analyses with zero preparation or detection
calls.

## Richer Docking Explorer — DESIGNED FOR

A richer viewer could provide:

```text
Pose   Rank   Vina score   Other scores
----------------------------------------
1      1      ...
2      2      ...
3      3      ...
```

Selecting a pose should update the scene.

Potential layers:

- pocket/topographic surface;
- search domain;
- search guidance;
- constraints;
- ligand pose(s);
- molecular/preparation state information;
- hydrogen bonds;
- contacts;
- interacting residues;
- pharmacophore matches;
- flexibility field;
- pose clusters;
- receptor states.

A particularly expressive future scene could combine:

```text
pocket geometry
+
pharmacophore guidance
+
flexibility field
+
pose
```

## Separation of responsibilities

BindingMT owns docking-specific result, score/ranking and analysis-association
semantics. General molecular detection, characterization, geometry, identity,
editing and serialization must remain in MolSysMT; missing reusable tools are
requested there. Topographic, pharmacophore and elastic-network models retain
TopoMT, PharmacophoreMT and ElastNetMT ownership.

BindingMT owns the docking-specific interaction in its addon. MolSysViewer owns
generic presentation, rendering, panel hosting and transport. General molecular
operations remain MolSysMT-owned.

Do not place essential scientific information only inside viewer state.

## Future MolSys-AI interaction

Structured result/viewer integration can later support requests such as:

```text
Show the three best poses interacting with Asp25.
Compare the top two pose clusters.
Show only poses satisfying this pharmacophore.
Display the pocket and residues contacting pose 4.
Show how this pose changes across receptor states.
```

This should emerge from structured BindingMT data, not from parsing rendered scenes.
