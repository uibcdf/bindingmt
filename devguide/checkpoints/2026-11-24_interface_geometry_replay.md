# Reuse native Interface evidence across unit policies — 2026-11-24

[BindingInterface #44](https://git.uibcdf.org/MolI/bindingmt/issues/44) tracks
native and consumer receiving. The public annotation reused saved geometry
evidence only when the current query produced the same floating-point bytes.
A rigidly translated four-ion control includes a coordinate that rounds by one
binary64 step when converted from nm to pm and back. The two new public replay
cases failed on `25933682ac07da91163e02df12d20f430e20eaeb` because the native
ionic recheck reported different geometry for the same source.

## Delivered behavior

New native ionic, contact and burial records fingerprint ordered positions from
the public MolSysMT Structures reader in its stored nm units. They declare
`geometry_digest_source: native_coordinates`. Annotation and ionic source
rechecks use that convention, with exact coordinate comparison. Shape, group,
state and saved radii checks keep their existing meaning. The saved TopoMT
Interface source-context convention remains distinct.

Records emitted before this change retain the previous session query when used
live. The independent replay consumed the six actual earlier JSON files from
the failing run under their original creation policies and preserved every
file's hash. The new capture convention grants cross-policy reuse to new records.
See the [annotation contract](../binding_interface_characterization_annotation.md).

## Verification and next input

The durable regression is
`tests/test_interface_characterization_annotation.py::test_saved_characterizations_can_be_reused_under_another_unit_policy`.
Both directions read the three emitted records from disk, annotate the same
native source and preserve the exact embedded evidence. The selected source
checks cover contact and burial calculations, ionic scope, existing historical
record versions, the native walkthrough, and the saved provider path.

The first annotation selection used distance and time standards alone. Its ten
evaluation failures reproduce the known missing-angle configuration under
[PharmacophoreMT #87](https://git.uibcdf.org/MolI/pharmacophoremt/issues/87).
The complete policies add K, mole, dalton, e, kJ/mol and radians to each
distance/time pair. The scientific selectors and assertions remain identical.

The two full-policy annotation cells each passed 144 tests with one expected
failure for the existing [PyUnitWizard #85](https://git.uibcdf.org/MolI/pyunitwizard/issues/85)
elementary-charge conversion. They covered `test_interface_characterization_annotation.py`,
`test_interface_json_object_order.py`, `test_interface_selection_context.py`
and `test_interface_ionic.py` with `pytest --receptor=llm`.

The length/time-only native selections each passed 253 tests with
`pytest --receptor=llm`: `test_interface_contacts.py`, `test_interface_burial.py`,
`test_interface_topomt.py`, `test_interface_topomt_core.py` and
`test_site_interface_walkthrough.py`. The serial cells used one logical CPU and
one worker. The largest observed group RSS was 428 MiB with a monitored 13 GiB
available-memory reserve. All owned groups terminated.

The development runs used `MolI_dev@3.14`, MolSysMT `be9aadc06`, PyUnitWizard
`4b68ca4e` and TopoMT `04e71ad`. PharmacophoreMT advanced from `3ff7e0c` to
`d16d9a5` during this work. The imported package tree was identical at both
revisions (`39e25e9dd4326a01d6725eba731a0a29c5900745`) and the dependency
metadata was unchanged. The mapped MolSysMT extension SHA-256 was
`baf0ea84c0e5bfd9974f9edac54e307962b8772d3ea42e3f3e37270422c096ce`.
The coordinate implementation SHA-256 was
`fca999c896356391de4138e50c9aa07ee94a1b23c45fe4d0a08d254dbee2d72f`.
The regression module SHA-256 was
`0472a8bd3964ddb3a04ada34ad09c81a1892305bf63596268f0f82425d652620`.
This qualifies the selected source paths. Installed and hosted receiving retain
their own evidence.

Raw receipts, including the original failed selection, preserved historical
records and resource outcomes, are under
`.molsyssuite/interface-unit-replay-20261124/`. The exact regional and peptide
owner cases remain the next steps for both plans.
[BindingSite #43](https://git.uibcdf.org/MolI/bindingmt/issues/43)
· [BindingInterface #44](https://git.uibcdf.org/MolI/bindingmt/issues/44)
