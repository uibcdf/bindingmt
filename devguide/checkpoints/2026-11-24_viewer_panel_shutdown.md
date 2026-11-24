# Viewer panel shutdown — 2026-11-24

The saved-result add-on now limits the inherited widget finalizer to the live
interpreter. Explicit close still detaches the panel's frame subscription and
releases its widget. During interpreter finalization the add-on avoids calling
the live MolSysViewer API, whose argument wrapper imports the scene guard.
[Saved-result explorer report](../pending_proposals/qualify_saved_result_addon.md)

## Reproduction and qualification

`tests/test_viewer_state.py::test_open_panels_exit_without_a_shutdown_error`
opens both actual BindingMT panels in a fresh Python process. One case closes
the panels and view explicitly. The second exits with both panels mounted.
The explicit case verifies that both panels leave the runtime registry and
that the view closes. Both cases check stderr because a destructor exception
can occur even with exit code zero.

At BindingMT `4dc66a1487def3dcdb470ff944c8021a6997a01e` the explicit case passed.
The implicit case reported `sys.meta_path is None` from `Widget.__del__` through
BindingMT's `_detach` and MolSysViewer's public frame-callback removal. The
corrected test passed in both modes. The complete `tests/test_viewer_state.py`
and `tests/test_viewer_player_receiving.py` selection passed 35 cases under
nm/ps and 35 under pm/fs with `pytest --receptor=llm`. It includes actual
Python widget close, mount/unmount, synchronous frame updates and isolated
views. Both runs retained the 15 legacy H5MSM warnings from the Viewer demo.

Two preceding normal-policy attempts passed pytest and stopped at inherited
launcher assertions. MolSysViewer discovers registered add-ons, which loads
TopoMT and PharmacophoreMT and registers the `force_constant` converter. The
final launcher records the observed sources and checks the selected form,
parser, standards and provenance. All four active policy fields stayed stable.
A pm/fs attempt also passed pytest and then failed the source-stability check
while the optional add-on providers were being edited. Its logs and pre-run
snapshot are retained. The qualification uses the complete retry.

The runs used the editable `MolI_dev@3.14` composition, including MolSysViewer
`2a58c31d1eb6a190401d6b77f86d6e738992526e`, MolSysMT `be9aadc06`, PyUnitWizard
`4b68ca4e` and the [existing isolated unyt overlay](2026-11-24_unit_policy_receiving.md).
The mapped MolSysMT extension SHA-256 was
`baf0ea84c0e5bfd9974f9edac54e307962b8772d3ea42e3f3e37270422c096ce`.
The patched `_base.py` SHA-256 was
`c3f91166c5680ab67ce2005752f59e41faa3173327544c73a8e5d1547fb13965`.
The test file SHA-256 was
`51f9748d0111ca3a2d6d00fb0c712ace2300d0501149bf3d5780f588cfc5eb85`.
Sources and test inputs retained their fingerprints during the final cells.
The runs were serial on one logical CPU with one native worker, peaked below
550 MiB sampled group RSS, and monitored a 13 GiB available-memory stop
threshold. Raw attempts and receipts remain under
`.molsyssuite/viewer-lifecycle-20261124/`.

The local evidence covers the Python widget lifecycle. The saved-result report
still tracks the separate browser, notebook comm and canvas observation, and
the hosted and packaged gates keep their own evidence.
