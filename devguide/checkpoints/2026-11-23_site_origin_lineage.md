# Footprint-derived BindingSite 0.5 lineage — 2026-11-23

BindingMT owns the correction through [Forgejo #42](https://git.uibcdf.org/MolI/bindingmt/issues/42).
The public reader now requires distinct identities for the Site, its original
ContactFootprint and the source BindingInterface. A definition revision or
evidence addition must point to a Site parent. An annotation's original claim
must also reference a Site. The reader rejects either known non-Site ID in
those positions using the embedded footprint. Other external references keep
their existing offline validation. The initial interpretation still points to
the exact footprint and digest. The 0.5 format and frozen records are unchanged.
See the [footprint interpretation contract](../binding_site_footprint_interpretation.md).

The regression guard uses the frozen native and TopoMT-reported Site records
and the actual source interface references. Each case restores a valid record
before substituting the conflicting identity, parent or claim reference and
updating the digest. Both valid restoration and rejection run with asset,
optional-owner and molecular operations blocked. At base commit `984d920`,
the public reader accepted 18 of the 24 contradictions and rejected the other
six. The first regression attempt also exposed two test expectations for an
existing self-reference diagnostic. The guard now preserves that diagnostic.

| Check | Pint nm/ps | Pint pm/fs |
| --- | ---: | ---: |
| Site, Interface, TopoMT receiving and footprint interpretation source selection | 256 passed | 256 passed |
| Footprint interpretation module with SDK-staged support | 87 passed | 87 passed |

The [receipt](../validation/data/site_origin_lineage_2026-11-23/receipt.json)
identifies the exact selectors, source and fixture hashes, provider commits and
staged support. The runs used the editable BindingMT source in
`MolI_dev@3.14`, MolSysMT `be9aadc06` with its observed loaded native
binary and the previously verified [task-local unyt overlay](2026-11-23_footprint_site.md).
The SDK staged its support for the editable runtime and removed its temporary
files and import entries after each run. Execution used CPU 6, nice 10 and one
worker. The monitored reserve was 13 GiB and peak sampled group RSS stayed
below 247 MiB. Raw output remains under
`.molsyssuite/site-origin-lineage-20261123/` for review on 2026-11-30.

The correction completes the local defect. Hosted CI and packaged delivery
remain separate checks. The next cross-component increment is the first
available exact owner case after the relevant disposition can be verified.
See the [Site owner-input ledger](../binding_site_owner_receiving.md) and the
[Interface P receiving contract](../binding_interface_peptide_receiving.md).
