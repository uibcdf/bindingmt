# Studio System comparison

BindingMT reviewed the native System panel beside the Docking Explorer
in the same Chromium/JupyterLab host. System puts the context target's
identity in a compact neutral card and inspects that target separately
from the molecular selection. Docking Explorer now pins the active
pose's position, ID, rank and saved coverage above the result table.
Its score inspector opens independently for each scored pose.
[Native System source](https://git.uibcdf.org/MolI/molsysviewer/src/commit/acf2edd211def5e3c9180a6c6849566694f3a894/molsysviewer/js/src/ui/panels/system-panel.ts) ·
[First add-on comparison](../studio_addon_review_2026-12-03/README.md).

## Reproduce the visual review

1. Open the saved 181L study with `bmt.view(path, entry="sampled")`.
   Open Studio's System section. Right-click a molecular group and
   choose **Inspect Target…** to see the native identity card.
2. Open **Add-ons → BindingMT → Docking Explorer**. Open a score cell on
   the other pose with Space. Expand a labeled score to inspect its
   value, unit, method and comparison context. Change the displayed
   pose and check the active card, the inspected position and the
   retained disclosure. Close the inspector to return to its button.
3. Open the reordered 3PTB interaction view with the documented
   binding procedure. Check **Active pose** above the five rows and
   open the score cell of an unmapped pose. The active card still
   shows position 4, rank 1 and both saved interaction counts.
   [181L saved study](../site_ensemble_181l/docking_pair_2026-12-03/README.md) ·
   [3PTB binding procedure](../e4_browser_2026-12-03/README.md#chromium-review).

## Observed behavior

The live acceptance check uses an 880 × 1120 Chromium viewport. At
363 px, each active-pose label fits on one line with its value below
it, and the result table and actions fit the panel. The score
column uses `kcal/mol` or `kJ/mol` for the corresponding common
units. The inspector includes the original unit and numerical value.

In 181L, System inspected MET 1 with 11 target atoms and kept the
selection count at zero. Opening position 2's scores left position
1 active in BindingMT. A frame update kept the focused score and
its expanded definition. Closing returned focus to its row action.
In reordered 3PTB, the score of unmapped position 1 was readable
while position 4, recorded rank 1, remained active. It retained
three hydrogen-bond and two hydrophobic observations.
The final screenshot requests timed out. The receipt contains the
layout measurements, observed state and keyboard results from both runs.
[Execution receipt](receipt.json).

The historical capture used a direct widget height assignment after the
omitted-width refusal in its original provider checkout. The replacement
notebooks use `view.set_dimensions(height="720px")` with MolSysViewer
`6f85283a`. Both preserved the rendered width at 448 px and increased
the height from 480 px to 720 px.
[Replacement notebooks and captures](../studio_notebook_dimensions_2026-12-04/README.md) ·
[MolSysViewer #388](https://git.uibcdf.org/MolI/molsysviewer/issues/388).

The focused Python selection covers panel state, addon lifecycle, saved
interaction binding and presentation. The production JavaScript guard
checks a result with zero poses, a declared ranking score, read-only
inspection of unmapped results, literal metadata, and disposal after a
result is cleared. The local selections passed 27 DOM cases and 95
Python tests. Hosted CI evidence awaits the integrated checkpoint.

This review uses saved data in a local Linux notebook host. The remaining
live E4 work covers direct opening of the saved interaction association,
the native interaction filters, coverage controls and overlay cleanup
when replacing the scene. [BindingMT #76](https://git.uibcdf.org/MolI/bindingmt/issues/76) ·
[Integration criteria](../../../MOLSYSVIEWER_INTEGRATION.md#studio-style-and-usability).
