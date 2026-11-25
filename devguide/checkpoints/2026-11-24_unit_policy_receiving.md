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

## BindingMT qualification scope

Pint is the shared default and the reference backend for BindingMT development
and the `0.2.0` milestone. Preserve any active application policy. Pass quantity
construction and conversion through PyUnitWizard and use explicit units at
numerical and saved-record boundaries. The length and time policy changes
exercised in relevant BindingMT regressions can use the same Pint backend.

This follows MolSysMT `be9aadc06`. Its [bootstrap](https://git.uibcdf.org/MolI/molsysmt/src/commit/be9aadc06bdb6e5ad2da3dcf35736a24d6ac0b44/molsysmt/_pyunitwizard.py)
applies Pint only when a policy is absent. Its [public `get`](https://git.uibcdf.org/MolI/molsysmt/src/commit/be9aadc06bdb6e5ad2da3dcf35736a24d6ac0b44/molsysmt/basic/get.py#L554)
delegates standardization to PyUnitWizard, and its
[native Structures reader](https://git.uibcdf.org/MolI/molsysmt/src/commit/be9aadc06bdb6e5ad2da3dcf35736a24d6ac0b44/molsysmt/native/structures.py#L1409)
keeps explicit nm coordinates. MolSysMT uses
[focused backend tests](https://git.uibcdf.org/MolI/molsysmt/src/commit/be9aadc06bdb6e5ad2da3dcf35736a24d6ac0b44/tests/structure/test_get_least_squares_plane.py#L244)
where the operation specifically promises to follow the selected quantity form.

For optional backends, use PyUnitWizard's documented operation support. Add a
focused consumer regression for a concrete interoperability issue or an explicit
additional support claim. The optional [native unyt source check](#pyunitwizard-85-receiving--2026-11-24)
is outside the `0.2.0` acceptance scope. Resume the next exact Site or Interface
case through its existing receiving issue.
[PyUnitWizard #85](https://git.uibcdf.org/MolI/pyunitwizard/issues/85#issuecomment-11287)
· [BindingSite #43](https://git.uibcdf.org/MolI/bindingmt/issues/43)
· [BindingInterface #44](https://git.uibcdf.org/MolI/bindingmt/issues/44)

## PyUnitWizard #85 receiving — 2026-11-24

PyUnitWizard `1292038ec2c17a498ceeaa518c8f9eded613cb48` fixes elementary-charge
conversion with the Pint parser and unyt output. BindingMT used the editable
checkout at `1cdc88fd3ef7997e49904a8a0bd5c7bad95e93e3`, which contains the fix.
The installed version metadata still names the older editable install, so the
receipt identifies the imported source path and its Git commit.
[Owner delivery](https://git.uibcdf.org/MolI/pyunitwizard/issues/85#issuecomment-11287).

With `MolI_dev@3.14`, Pint 0.26.2 and unyt 3.2.0 from the existing isolated
overlay, the scalar probe returned `1.602176634e-19 C`. The original strict
BindingInterface control passed with `--runxfail`. The full
`tests/test_interface_ionic.py` module then passed **34 tests** with
`--receptor=llm` and ordinary expected-failure handling after updating its
optional-backend check. The check now runs when elementary-charge conversion
is available. A missing optional backend or the precise provider parse
failure in that preliminary probe skips the relevant control. Failures in
construction, save/read and session-policy preservation propagate normally.
With the archived pre-fix provider `4b68ca4e`, the two optional tests yielded
one passing reader and one skipped construction. Running the same selections
without the isolated overlay skipped both tests.

The source test cells used MolSysMT `be9aadc06bdb6e5ad2da3dcf35736a24d6ac0b44`
and PharmacophoreMT `23bfbae1ea8192a34ea7258eab30a9e456ed15b0`. The evidence
and receipts live in `.molsyssuite/owner-deliveries-20261124/`. The module ran
on one logical CPU and used a peak sampled group RSS of 315 MiB. This is an
optional development-source result. The minimum PyUnitWizard version and
Pint milestone policy remain as declared. Hosted CI is skipped for the
checkpoint commit. Installed/public artifact qualification remains separate.
