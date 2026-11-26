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

## Next receiving

Check the installed candidate and retire the fallback when the minimum
supported MolSysMT version includes the new entry. PeptideMT's exchange still
uses the earlier entry and needs separate migration and receiving. The
[sequence-first K/N export proposal](../binding_site_owner_receiving.md#proposed-sequence-first-kn-export)
and the [verified second P1](../binding_interface_peptide_receiving.md#independent-receiving-of-the-second-p1-export)
retain their own owner reviews. The saved scientific producer records keep
their original scope.
