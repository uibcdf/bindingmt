# Shared unit policy receiving — 2026-11-24

MolI defines configuration authority and quantity integrity across projects.
MolSysSuite adopts the MolSysMT baseline for its molecular components. The
existing policies cover BindingMT's bootstrap and API boundaries, so this
review identified no policy issue to file.
[MolI configuration authority](https://git.uibcdf.org/MolI/MolI/src/commit/93b2c552ca666d4925620e1ecf00f8311726b8d6/devguide/policies/python_support_libraries_policy.md#pyunitwizard-configuration-authority)
· [MolI quantity integrity](https://git.uibcdf.org/MolI/MolI/src/commit/93b2c552ca666d4925620e1ecf00f8311726b8d6/devguide/policies/quantity_integrity_policy.md)
· [MolSysSuite quantity boundaries](https://git.uibcdf.org/MolI/MolSysSuite/src/commit/b23caf00d17fa6afb6bd4babfce3d9121be3db90/devguide/quantity_boundaries.md#session-authority)

An explicit operation target takes precedence over a PyUnitWizard context,
the application's policy and factory defaults, in that order. BindingMT and
MolSysMT use the same Pint form, Pint parser and complete baseline when the
session lacks an active policy. They preserve a live Pint registry. Scientific
operations and persistence specify their fixed unit targets at the boundary.
Use the suite's existing support-library roles for subsequent work. SMonitor
owns structured diagnostics, ArgDigest handles public argument normalization
and validation, and DepDigest handles dependency availability and lazy optional
capabilities. [MolSysSuite Python ecosystem policy](https://git.uibcdf.org/MolI/MolSysSuite/src/commit/b23caf00d17fa6afb6bd4babfce3d9121be3db90/devguide/python_ecosystem_policy.md)

## Source verification

`tests/test_unit_bootstrap.py` now starts a separate process for each import
order and each of four session states. These are a fresh session, an initialized
Pint registry without a policy, an application Pint policy and an application
unyt policy. Both application policies use pm/fs and the Pint parser. The guard
checks standards, form, parser, provenance and the 1 nm to 1000 pm round trip.
In a fresh session the first component supplies the shared policy. BindingMT's
import also loads MolSysMT, with BindingMT retaining bootstrap provenance.
When the application has already selected a policy, both orders preserve it.
The late-cache warning assertion covers the BindingMT import boundary. The
older MolSysMT source pinned by hosted CI still attempts its own late cache
configuration when imported first. The provider corrected it in `41286e3b4`.

The source selection `tests/test_unit_bootstrap.py tests/test_bootstrap.py`
passed all 14 cases with `--receptor=llm` in `MolI_dev@3.14`. It used BindingMT
parent `26740c78c8d339dc2b49f5cb3f985427712f1dd1` with the updated test, MolSysMT
`be9aadc06bdb6e5ad2da3dcf35736a24d6ac0b44` and PyUnitWizard
`4b68ca4e2ed2457903f9f8f78fe73694b262f2bd`. Pint was `0.26.2`. The unyt cases
used `3.2.0` from the [existing isolated overlay](2026-11-23_footprint_site.md).
The mapped MolSysMT extension SHA-256 was
`baf0ea84c0e5bfd9974f9edac54e307962b8772d3ea42e3f3e37270422c096ce`.
The run preserved its source inputs, used one logical CPU with one native
worker and peaked at 219 MiB sampled group RSS with a 13 GiB available-memory
reserve. The local run receipt is under
`.molsyssuite/unit-policy-20261124/bootstrap-02/`. Packaged and hosted validation
remain separate gates.

## Next receiving step

Continue BindingSite and BindingInterface qualification with Pint as the shared
default. The verified unyt import and distance behavior has a narrower scope
than native ionic construction. Rerun that latter control when PyUnitWizard
provides a supported elementary-charge fix. Receive the next exact sibling
case through its existing BindingMT issue when the owner supplies it.
[PyUnitWizard #85](https://git.uibcdf.org/MolI/pyunitwizard/issues/85#issuecomment-11063)
· [BindingSite #43](https://git.uibcdf.org/MolI/bindingmt/issues/43)
· [BindingInterface #44](https://git.uibcdf.org/MolI/bindingmt/issues/44)
