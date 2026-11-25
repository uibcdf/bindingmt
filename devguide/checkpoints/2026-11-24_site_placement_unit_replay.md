# Reuse placed BindingSite boxes across unit policies — 2026-11-24

[BindingSite #43](https://git.uibcdf.org/MolI/bindingmt/issues/43) tracks
the current work. The saved native membership and declared geometry recipes
could be read under a different session policy. Reconstructing a problem from
the same coordinates then failed when the session-standard coordinate query
rounded a position by one binary64 step. The four regression combinations
failed at `fdbd502ca35c621538473dd5b2376fb138629076` on the six-atom synthetic
control. They exercised the two placement profiles in both policy directions.

The new native membership application 0.3 and declared geometry application
0.2 use the public MolSysMT Structures reader at capture and actual use. The
stored nm positions now supply the original, normalized and final prepared
witnesses. Membership retains its ordered fixed support. Declared geometry
retains the selected whole-frame witness and normalized subset relation.
The source-bound TopoMT application 0.2 keeps its existing whole-frame
semantics. [Membership contract](../binding_site_application.md)
· [Declared geometry contract](../binding_site_geometry_application.md)

Earlier native 0.1 captures retain their original session-query comparison.
Read and use those captures under their creation policy. Explicit recapture
records the new policy-independent witness. The earlier TopoMT rule still
requires recapture from its original bundle for actual use of a 0.1 history.
An independent replay used the four actual 0.1 problems saved before the fix.
Each reconstructed and exported with its original policy, and its stored JSON
bytes retained their hash. The first replay launcher missed the source test
helper path. Its corrected invocation consumed all four original files.

## Exact verification

The single targeted source selection passed **265 tests** through
`pytest --receptor=llm` in `MolI_dev@3.14`. It covered `test_site_application.py`,
`test_site_topomt.py` and `test_site_footprint.py` with the complete Pint nm/ps
outer policy. The durable guard
`tests/test_site_application.py::test_saved_application_remains_usable_after_a_unit_policy_change`
captures the saved problem in one policy and reconstructs it in the other. It
checks the unchanged historical record, actual box export and preservation of
the active session policy in both directions. Existing source-change,
resource-error and final prepared-payload software controls also ran. The
selection retained the two existing NumPy shape deprecation warnings.

The replay used MolSysMT `be9aadc06`, PyUnitWizard `4b68ca4e` and TopoMT
`04e71ad`, with the mapped MolSysMT extension SHA-256
`baf0ea84c0e5bfd9974f9edac54e307962b8772d3ea42e3f3e37270422c096ce`.
The changed membership and geometry modules had SHA-256
`407660cd9fcc988d9953bc392c1d570beaffa25111e0d84ff159fb385440435c` and
`e2d424946a759e60ee5a759f5c8675ab81ccd99078ec7567816bc265750855a6`.
The serial resource guard used one CPU and one worker. Its highest sampled
group RSS was below 360 MiB, with a monitored 13 GiB available-memory reserve.
Raw local attempts are under `.molsyssuite/site-placement-unit-replay-20261124/`.
Installed and hosted evidence has its own scope.

The exact TopoMT prepared-payload case still awaits its admitted input and
correspondence. The existing synthetic tests qualify the software checks.
[Source-bound TopoMT checkpoint](2026-11-24_topomt_source_frame.md)
