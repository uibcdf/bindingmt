# Recovered inputs for the 3PTB interaction-view review

BindingMT reopened two H5BDM snapshots rebuilt from the saved 3PTB
interaction carriers. The retained snapshot binds the original pose
`pose_1` at collection position 0. The reordered snapshot binds the same
pose at position 3. Both refer to local structure 0 and preserve all
five original result rows. MolSysMT still finds three hydrogen-bond
occurrences and two hydrophobic occurrences in the bound structure.
[Source hashes, mapped pose indices and readback](receipt.json).
On Ixtlilton, open the exact `3ptb-retained.h5bdm` and
`3ptb-reordered.h5bdm` directly from the
[shared saved results](../../../shared_development_data.md#data-locations).

The translated coverage control retains an unevaluated hydrogen-bond
analysis and an evaluated-empty hydrophobic analysis. The in-memory
binding accepts the original translated geometry within its recorded
coordinate tolerance. The H5BDM writer refused that control at its exact
mapped-coordinate check. Review the translated control via its original
H5MSM and binding declaration. Crossing the retained result with that
translated carrier raises the expected coordinate diagnostic.

Run from the BindingMT checkout with the pinned molecular providers
installed. Choose a new output directory for the recovered inputs.

```bash
python devguide/validation/data/e4_browser_2026-12-03/assemble.py \
    devguide/validation/data /tmp/bindingmt-e4-browser
```

## Chromium review

JupyterLab 4.6.6 on Ixtlilton reopened the relocated reordered H5BDM in
Chrome 158. Docking Explorer displayed all five original results. It
selected `pose_1` at position 4 and the molecular controller reported
frame 0 with 3,238 elements. Docking Explorer reported three evaluated
hydrogen bonds and two evaluated hydrophobic interactions. The other
four rows reported unavailable geometry. Clicking the first left
position 4 active. The separate canvas capture shows the molecular
carrier. The interaction counts were verified in the panel DOM.
[Docking Explorer](3ptb-studio.png) · [Molecular canvas](3ptb-canvas.png) ·
[Run details](receipt.json).

In a notebook with the `anywidget` and `ipywidgets` JupyterLab extensions
enabled, run this cell beside the recovered H5BDM. If using an isolated
virtual environment, include the base environment's Jupyter data directory
on `JUPYTER_PATH` so JupyterLab can find its installed extensions.

```python
import json
from pathlib import Path

import bindingmt as bmt

with bmt.h5bdm.read("reordered.h5bdm") as saved:
    result = saved.read_docking_result()
    carrier = saved.read_molecular_system()
    saved.extract_asset("source_association", "association.json")
association = json.loads(Path("association.json").read_text())
fields = ("pose_index", "pose_atom_indices", "partner_state_id",
          "receptor_state_id", "assume_aligned")
binding = bmt.bind_interactions(result, carrier, **{key: association[key] for key in fields})
view = bmt.view(binding)
view.widget
```

Open Studio, then Add-ons, BindingMT and Docking Explorer. The remaining
review checks source atom indices and roles through the interaction
filters, distinguishes both empty states on the translated control,
and verifies the overlays and their cleanup when replacing the scene.
[BindingMT #76](https://git.uibcdf.org/MolI/bindingmt/issues/76).
