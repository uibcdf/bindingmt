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

## Next receiving

BindingMT's owner reviews the adapter and agrees the supported provider floor.
The [K/N Site exports](https://git.uibcdf.org/MolI/bindingmt/issues/43#issuecomment-11546)
and the [second Interface P1 export](https://git.uibcdf.org/MolI/bindingmt/issues/44#issuecomment-11583)
remain separate PeptideMT inputs. Existing T1, P2, P3 and first P1 dispositions
keep their original scope.
