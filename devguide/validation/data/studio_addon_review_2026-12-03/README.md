# Studio add-on style and usability review

BindingMT compared two sibling add-ons and two native Studio subpanels
in JupyterLab 4.6.6 with Chromium 158 on Ixtlilton. The reference panels
were opened from the same loaded 3PTB carrier. The review inspected the
current local source, the provider guides and the visible panel states.
It used the providers' existing result workflows as references for
result inspection and scientific metadata.

| Reference | Browser observation |
| --- | --- |
| [OpenCASTp Cavities](opencastp-cavities.png) | The method and input fields form one group. **Calculate** has a distinct accent and remains near its prerequisites. The source puts display and focus controls beside the cavity and exposes measurements and source atoms in the inspector. |
| [ElastNetMT Model](elastnetmt-model.png) | The host tabs correspond to user tasks. The active structure, node selection and cutoff precede the primary calculation action. Advanced settings and examples open on demand. |
| [Studio Interactions](studio-interactions.png) | Saved interaction sets and their visible state are accessible alongside a separate creation form. The native inspector and filters belong to this panel. |
| [Studio Regions](studio-regions.png) | The panel uses compact controls with actions next to their result or prerequisite. An inactive selection explains why the new-region action is unavailable. |

[BindingMT before](bindingmt-before.png) · [BindingMT after](bindingmt-after.png).

The revised Docking Explorer places the saved coverage next to pose
selection. The reordered 3PTB carrier retained five result rows, with
geometry at position 4 and two analysis counts above the table. The
unmapped rows displayed their geometry status directly. The companion
Search Domain uses the same styling and distinguishes a supplied domain
from the state of its visual box.

The 181L sample exposes two mapped poses through the ordinary saved-study
route. In Chromium, **Enter** selected position 2 and preserved visible
focus on its row button after the state update. **Space** selected
position 1. A Search Domain action updated the button and the corresponding
Python-owned layer's visibility. A DOM regression also checks that
opening an ordinary partial geometry result clears the previous
interaction counts. With a 363 px panel body, both BindingMT panels stayed
within their width, and switching to Search Domain and back retained
pose position 2. The validation passed 24 DOM cases and 65 focused Python
tests. [Execution and evidence receipt](receipt.json).

The workflow used saved carriers throughout. The reference screenshots
capture installed-host navigation and appearance. The next E4 review
still covers direct reopening of the saved interaction binding,
inspection and filtering through Studio, contrasting coverage states,
and cleanup of overlays when changing studies.
[BindingMT #76](https://git.uibcdf.org/MolI/bindingmt/issues/76) ·
[Integration criteria](../../../MOLSYSVIEWER_INTEGRATION.md#studio-style-and-usability).
