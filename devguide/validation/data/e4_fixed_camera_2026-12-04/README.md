# 3PTB interaction filter with a fixed camera

MolSysViewer's public PNG exporter reopened the relocated H5BDM 0.1
archive with the BindingMT wheel from candidate `a127e0db`. Both
images use Qt WebEngine 6.11.2, the same 720 by 620 canvas, camera,
carrier frame 0 and original pose at collection position 4. Changing
the hydrophobic display filter to `hydrogen_bond` removes both
hydrophobic segments. Three hydrogen bonds remain visible and the
saved hydrophobic analysis still has its two original observations.
Pixels with a channel difference of 10 or more lie within a 60-by-41
pixel region around the ligand. Running the archived recipe again
produced byte-identical PNGs. The receipt records the camera, viewport,
ordered atom map and checksums.
[Capture receipt](receipt.json) · [Chromium Studio receiving](../e4_direct_open_2026-12-03/README.md).

| Both interaction families | Hydrophobic segments filtered out |
| --- | --- |
| ![3PTB with the three hydrogen bonds and two hydrophobic segments](all-families.png) | ![The same 3PTB frame and camera with the three hydrogen bonds](hydrophobic-filtered.png) |

Use the relocated `reordered.h5bdm` from the linked 3PTB fixture recipe
and the exact BindingMT wheel in an environment with MolSysViewer,
MolSysMT, Qt WebEngine and Pillow.

```bash
python devguide/validation/data/e4_fixed_camera_2026-12-04/capture.py \
  /path/to/reordered.h5bdm /path/to/new-capture-directory
```

[Fixture recipe and digests](../e4_browser_2026-12-03/README.md).

The earlier Sabueso input capture refused the archive with a typed
format diagnostic. On `448a43c7`, Sabueso opened and reopened the original
archive and verified the same filter in its embedded viewer. The embedded
pose table remains pending.
[Sabueso #154](https://git.uibcdf.org/MolI/sabueso/issues/154) ·
[MolSysViewer #390](https://git.uibcdf.org/MolI/molsysviewer/issues/390) ·
[BindingMT #76](https://git.uibcdf.org/MolI/bindingmt/issues/76).
