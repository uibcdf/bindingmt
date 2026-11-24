# Apply a saved Site from reported contacts — 2026-11-24

The [footprint interpretation](../binding_site_footprint_interpretation.md) now
has a regression for applying a saved Site 0.5 derived from a reported contact
footprint. It uses the three frozen A, B and mixed-group Sites and their
original native MolSysMT source on structure 0. `resolve_region` exports the
independently expected source members. `to_search_domain` encloses the same
fixed members with an explicit 0.1 nm padding. The two result records reread
from their serialized form with molecular work blocked, and the Site retains
its full original observation.
[BindingSite #43](https://git.uibcdf.org/MolI/bindingmt/issues/43)

| Frozen Site | Exported atoms | Expected center (nm) | Expected lengths (nm) |
| --- | ---: | --- | --- |
| `S-reported-A.json` | 16 | `(0.045, 0.045, 0.555)` | `(0.53, 0.29, 1.31)` |
| `S-reported-B.json` | 12 | `(0.070, 0.430, 0.555)` | `(0.34, 0.34, 1.31)` |
| `S-reported-mixed.json` | 16 | `(0.045, 0.045, 0.555)` | `(0.53, 0.29, 1.31)` |

The expected boxes come from the original PDB coordinates and the independent
reported membership arrays. The mixed footprint retains both original contact
groups, including the evaluated-empty group. During Site read, region resolution
and placement, the checks block optional owner imports, contact recalculation,
subprocesses and network access. Box assurance records `current_finding=not_assessed`.
[Frozen Site manifest](../../tests/data/site_footprint_compat/20261115/manifest.json)
· [Independent membership](../../tests/data/interface_topomt_records/20261115/manifest.json)
· [Native source manifest](../../tests/data/interface_topomt_pisa/native_6deb0200/manifest.json)

## Local receiving

The first focused attempt blocked Python's platform probe during HDF5 import.
The corrected test loads the supplied native MolSys before guarding the Site
workflow. The focused selector
`tests/test_site_footprint.py::test_saved_reported_site_applies_to_original_native_source`
passed all three cases. The complete `tests/test_site_footprint.py` module ran
with `pytest --receptor=llm` and passed 90 cases under each of nm/ps and pm/fs.
The same module passed 90 under each policy with the declared unshipped inputs
staged by MolSysSuite publication SDK `95f693be10c9205ab9b912cb53453710a207bf45`.
The SDK retired both temporary resources and import entries.

The cells used BindingMT parent `69202e376aacbeee86d66907f3ac1a51b9d4c459`
with the changed test file SHA-256
`2c492855aaa47ed727317ca1df706dcd489f82aa6d25e3c8be4f5daccc017580`,
MolSysMT `be9aadc06` and PyUnitWizard `4b68ca4e` in `MolI_dev@3.14` with the
[existing isolated unyt overlay](2026-11-24_unit_policy_receiving.md). The
mapped MolSysMT extension SHA-256 was
`baf0ea84c0e5bfd9974f9edac54e307962b8772d3ea42e3f3e37270422c096ce`.
The positive H5MSM input SHA-256 was
`fbb1156ea9d813cc4e2d022f34457c59f59b637724fead42049db1d9219d8a78`.
Cells used one logical CPU and one worker with a monitored 13 GiB
available-memory stop threshold. Peak sampled owned RSS stayed below 256 MiB.
Exact attempts, inputs and resource receipts remain under
`.molsyssuite/reported-site-application-20261124/`.

This covers the public Site application of an existing interpreted footprint
on its native source. The TopoMT pocket case, other exact provider cases and
packaged and hosted qualification remain tracked in the
[two-plan closeout](2026-11-24_site_interface_closeout.md).
