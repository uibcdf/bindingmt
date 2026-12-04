# Height-only sizing in the BindingMT notebooks

The BindingMT candidate wheel from `a127e0db` opened the saved 3PTB and
181L notebooks with MolSysViewer built at `6f85283a`. In both notebooks,
the height-only call increased the widget and WebGL canvas from
448 × 480 px to 448 × 720 px in Chromium. The CSS width remained
`100%`. Opening Docking Explorer preserved both measured dimensions.
[MolSysViewer correction](https://git.uibcdf.org/MolI/molsysviewer/src/commit/6f85283a2c8d49edb7f3f594dc7f85366415cd5c) ·
[MolSysViewer #388](https://git.uibcdf.org/MolI/molsysviewer/issues/388).

```python
view.set_dimensions(height="720px")
```

The 3PTB notebook kept pose `pose_1` at position 4, with the three
hydrogen-bond observations and two hydrophobic observations. The 181L
notebook opened the saved `sampled` entry with its two poses and
position 1 active. Separate Python controls preserved the default
`100%` width and the existing `560px` and `80%` widths. The captures
show startup diagnostics for unrelated optional add-ons in the isolated
environment. Both BindingMT panels loaded and remained usable.
[Measurements, exact artifacts and resources](receipt.json).

| Case | Notebook using the public API | Screenshot |
| --- | --- | --- |
| Reordered 3PTB | [3ptb.ipynb](3ptb.ipynb) | [3PTB in JupyterLab](3ptb.png) |
| Paired 181L, sampled entry | [181l.ipynb](181l.ipynb) | [181L in JupyterLab](181l.png) |

Open each notebook with a kernel that has the validated BindingMT and
MolSysViewer wheels. Place the exact saved file beside the notebook
and run both cells. For 181L, use the archived paired study under the
name `181l-pair.h5bdm`. The receipt contains both input hashes.
[3PTB input recipe](../e4_browser_2026-12-03/README.md) ·
[181L paired study](../site_ensemble_181l/docking_pair_2026-12-03/README.md).
