# Direct opening of saved pose interactions

BindingMT verifies and restores the optional `source_association` for the
requested H5BDM entry before replacing the scene. It uses the original
result, carrier and ordered ligand map. The result rows and scientific
rank retain their original meaning, and MolSysViewer displays the saved
analyses through its native Interactions section. The typed failure for
a contradictory association leaves the open result in place.
[BindingMT #76](https://git.uibcdf.org/MolI/bindingmt/issues/76).

The ordinary geometry view remains available for H5BDM results. An
explicit `reference=` uses detached geometry without the analysis
catalogs because adding the reference changes the carrier atom axis.
The saved archive retains its catalog.

## Reproduce

Open the reordered or retained 3PTB file from the relocated controls and
switch to Studio → Interactions. In Docking Explorer an unmapped pose
offers score inspection and keeps the displayed pose in place. In Studio
inspect both families, then edit the hydrophobic display filter to
`hydrogen_bond`. It selects zero displayed contacts from the two saved
hydrophobic observations.

```python
import bindingmt as bmt

view = bmt.view("reordered.h5bdm")
view.widget
```

Reuse the view with the existing 181L comparison archive.

```python
bmt.view("study.h5bdm", entry="benzene_reference_only", view=view)
bmt.view("study.h5bdm", entry="benzene_ensemble", view=view)
bmt.view("study.h5bdm", entry="p-xylene_ensemble", view=view)
```

Run the translated coverage control from its original H5MSM and saved
binding declaration. Its H5BDM writer refusal at the exact coordinate
boundary retains its original outcome.
[3PTB inputs and control](../e4_browser_2026-12-03/README.md) ·
[181L comparison archive](../site_ensemble_181l/docking_comparison_2026-12-03/README.md).

## Observed on Chromium/JupyterLab

The retained and reordered archives displayed the same pose and
provider frame 0 at positions 1 and 4, respectively. Each displayed
three hydrogen bonds and two hydrophobic observations. The native
inspector returned their methods, cutoffs, units, producer and ordered
atom roles. The filter reported zero matching observations while the
provider retained two hydrophobic observations. The benzene entries
each displayed their own geometry and ordered map, with zero hydrogen
bonds in an evaluated frame and 15 hydrophobic observations. The
para-xylene entry cleared the earlier interaction rows and overlays
and retained four mapped poses. The translated control distinguished
unevaluated hydrogen bonds from evaluated-empty hydrophobic contacts.
The crossed carrier was refused.

Keyboard score inspection returned focus to its row. Search Domain,
System and Interactions were available in the same session. The panel
fit widths of 363 and 661 px. The run guarded against calls to docking
and both interaction detectors. Native Studio reported the drawn segments
and the updated display filter. The separate PNG attempts ended before
producing a paired capture.
[Exact input, renderer and kernel observations](receipt.json).

The focused Python selection passed 209 tests. The independent archive
reader ran from the development source with Vina imports blocked and
verified the 28 searches, 70 saved poses and aggregate summary. A separate
MM/GBSA source run reproduced all 36 OpenMM Reference role terms exactly
and rejected both altered AMBER partners before opening an energy Context.
The 0.4.0 baseline replays for rows 0 and 12 recovered the original result
bytes and the same evaluation fields. The evaluator's BindingMT version
stamp records the separate development run.

The Sabueso preview in this run admitted PDB, mmCIF and BinaryCIF.
The selected Linux source tests and the development browser receipt
cover their recorded compositions.

The subsequent MolSysViewer export produced the two fixed-camera PNGs in
Qt WebEngine and verified the typed input refusal in that Sabueso revision.
Sabueso `448a43c7` later opened and reopened the exact original 3PTB
archive and verified native filtering. The embedded pose table awaits
the MolSysViewer correction.
[Fixed-camera PNGs](../e4_fixed_camera_2026-12-04/README.md) ·
[Sabueso #154](https://git.uibcdf.org/MolI/sabueso/issues/154) ·
[MolSysViewer #390](https://git.uibcdf.org/MolI/molsysviewer/issues/390).
