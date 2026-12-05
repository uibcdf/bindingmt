# MolSysMT atom-map API receiving — 2026-11-25

[BindingMT #41](https://git.uibcdf.org/MolI/bindingmt/issues/41) tracks adoption
of `molsysmt.element.atom.compose_atom_maps`, published in MolSysMT
[`8d580c078`](https://git.uibcdf.org/MolI/molsysmt/commit/8d580c07830da9488f7a741435711695064f8553).
Against provider `928701104cc992d9d1e3b5cfcb57309bc3a7c32e`, BindingMT
`20578154d316ef2e6bd2427bb02e283231913e46` raises `AttributeError` when the
site projection or preparation path calls the retired root export.

The private provider adapter prefers the new public owner. It accepts the
old root export for supported provider revisions that predate the move. The
current hosted development recipe still pins a revision from that generation.
Remove the fallback once BindingMT's supported MolSysMT floor supplies the
`element.atom` entry point. The adapter forwards reports and provider errors
unchanged. Site region resolution, mapped receptor staging, interface context,
preparation and installed test helpers all use that adapter. Historical evidence
keeps its original source and API references.

## Source receiving

The same 461 tests passed against each MolSysMT revision:

- `928701104cc992d9d1e3b5cfcb57309bc3a7c32e` through `molsysmt.element.atom`;
- `be9aadc06bdb6e5ad2da3dcf35736a24d6ac0b44` through the former root export.

Both cells used Linux x86-64, Python 3.14.10 in `MolI_dev@3.14`, PyUnitWizard
source `d9f7b23e834a8aa07a8443502126753ee3882c1f`, cached unyt 3.1.0, SymPy
1.14.0 and mpmath 1.4.1 via the test import path, and the same local MolSysMT
ABI3 extension, SHA-256
`0f552399eaac88a56b5c4f5e1e7a8c9ccddb4623f282d9bb87ae77e867fea119`.
The two MolSysMT sources have the same Rust tree. The first two attempts at
the contemporary source stopped at the missing unyt dependency and then its
missing SymPy dependency. The complete runs used one logical CPU, one native
worker and at most 754 MiB peak RSS. Three existing warnings were observed per
cell, two about NumPy shape assignment and one about missing structural
attributes during a preparation test.

With the selected MolSysMT checkout on the import path, run from BindingMT:

```bash
python -m pytest --receptor=llm \
    tests/test_site_region.py tests/test_site_application.py \
    tests/test_interface_contacts.py tests/test_interface_burial.py \
    tests/test_preparation_map_consumption.py \
    tests/test_native_receptor_export_receiving.py \
    tests/test_pdbqt_presentation_receiving.py \
    tests/test_binding_site.py tests/test_binding_interface.py \
    devtools/tests/test_installed_support.py
```

Replaying the delivered atom maps through the same adapter preserved the
84 recorded written T1 indices and the exact PDBQT hash. The MDM2 map kept
705 original atoms and 12 generated endpoints, and the K-only C15 addendum
still identified 15 groups against the verified H5MSM digest. Both provider
revisions returned the same map fields. This replay reused saved artifacts.

Ruff, the developer-guide index and the shared SDK resource inspection cover
the changed source, the new runtime module and the updated staged-helper
hash. The source cells do not qualify an installed package or hosted CI.

## Direct integration

BindingMT integrated the reviewed patch `bf06ebb2c9f33758ec0d169db94600e6d329976e`
on top of `242d5e33f5bbb82f45a28460800f8d26d4b408f0` using the maintainer's
direct-push route. The [review record](https://git.uibcdf.org/MolI/bindingmt/pulls/99)
retains the original author and source evidence. The integrated runtime,
test support, selected tests and Conda resource manifest match the reviewed
bytes. Ruff reformatted one call in `tests/test_pdbqt_presentation_receiving.py`
and its reviewed Python AST is identical. The development provider floor
remains unchanged.

The integrated source passed **14 focused tests** with `pytest --receptor=llm`.
The selection covered preparation map consumption, site permutation,
generated atoms, map-budget refusal, owner-error propagation, mapped contact
context and saved offline contact readback. It used MolSysMT `be9aadc06`
through the old root entry, PyUnitWizard `d9f7b23` and the mapped MolSysMT
extension SHA-256
`baf0ea84c0e5bfd9974f9edac54e307962b8772d3ea42e3f3e37270422c096ce`.
The initial collection attempt stopped on the optional Vina import in a test
helper. The corrected run used the existing isolated Vina 1.2.7 overlay for
that import and did not execute docking. Its extension SHA-256 was
`d911feae47031bb4ea148ea6bdc74f24117449af25db49f4c8768e7b79673143`.
One logical CPU and one worker kept sampled group RSS below 314 MiB with
a monitored 13 GiB available-memory reserve. Both attempt records, selectors
and structured test output are in
`.molsyssuite/t1-installed-20261125/atom-map-direct-source*`.
BindingMT published the integration and K/N scope update for MolSysMT in
[BindingMT #41](https://git.uibcdf.org/MolI/bindingmt/issues/41#issuecomment-11651).

On 2026-12-05, verified both reviewed patches against the direct
integrations on Forgejo `main`. PR #98's three code and fixture files
match `9442a721`, and `main` still passes `in_place=True` at all three
call sites. PR #99's runtime, helper, test and resource files match
`d333e97f`, with one Ruff-formatted test retaining the same Python AST.
Seven focused structure and atom-map cases passed on the integration
branch using the existing Vina 1.2.7 overlay for test collection. Both
PRs closed as superseded by direct integration. BindingMT #41 retains
the provider-floor follow-up.
[PR #98](https://git.uibcdf.org/MolI/bindingmt/pulls/98) ·
[PR #99](https://git.uibcdf.org/MolI/bindingmt/pulls/99).

## Installed development wheel

The private development wheel
`bindingmt-0.1.0+130.gd7a921c-py3-none-any.whl` came from BindingMT
`d7a921c7a2582e33a555981970c00c9b29d602ec`. The build compared all 93
runtime file hashes and the package metadata with that source. The wheel
SHA-256 is `b394166271368b065e5e240ee32be2b07db3481e48bd2079b18f8bc57ad3af60`.

Separate disposable Linux/Python 3.14 environments installed that same wheel.
Each passed **six focused checks** with `pytest --receptor=llm`. The tests cover site
permutation and generated ancestry, map-budget refusal, owner-error
propagation, mapped contact context and saved offline contact readback.
The adapter, site region and interface modules imported from the wheel.

| MolSysMT source | Observed composer | Result |
| --- | --- | --- |
| `be9aadc06bdb6e5ad2da3dcf35736a24d6ac0b44` | `molsysmt.compose_atom_maps` | 6 passed |
| `928701104cc992d9d1e3b5cfcb57309bc3a7c32e` | `molsysmt.element.atom.compose_atom_maps` | 6 passed |

Both cells used PyUnitWizard `d9f7b23` and the same mapped development
extension with SHA-256
`baf0ea84c0e5bfd9974f9edac54e307962b8772d3ea42e3f3e37270422c096ce`.
The provider revisions share the Rust tree
`298cdaead60a5710551d575cb0e30eb04317b319` and toolchain file. The new
provider source was exported at the exact private Forgejo commit. That
source-only export reported `0+unknown` without a generated build stamp.
Its import used the existing isolated quantity overlay. The tested scopes
are BindingMT installed and these two MolSysMT development sources.

The cells ran serially on one CPU with a 13 GiB available-memory reserve.
The largest sampled group RSS was below 304 MiB. Both disposable
installations and the temporary provider export were retired. The exact
selectors, origins, wheel, source snapshot and receipts are under
`.molsyssuite/t1-installed-20261125/atom-map-wheel*` and
`.molsyssuite/t1-installed-20261125/atom-map-provider.git`.

## Next receiving

Carry the installed development evidence into candidate review and retire the
fallback when the minimum supported MolSysMT version includes the new entry.
The [migrated second P1 replay](../binding_interface_peptide_receiving.md#migrated-second-p1-replay-with-current-molsysmt)
passed with the published PeptideMT source and new MolSysMT entry. The
[independent K/N receiving](../binding_site_owner_receiving.md#independent-receiving-of-the-peptidemt-kn-packages)
records the separate sequence-first exchange. Saved scientific producer
records keep their original scope.
