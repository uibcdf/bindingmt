# Saved TopoMT Interface scope — 2026-11-24

The saved BindingInterface 0.6 reader now requires the displayed participants,
group order and contexts to agree with the declaration retained alongside the
TopoMT observation. A question revision keeps that declaration. The comparison
preserves JSON scalar types and list order across the native and preserved
profiles. Object-key order is immaterial. The required agreement is between
BindingMT declarations. The reported finding and the live correspondence check
retain their own authorities. [BindingInterface receiving #44](https://git.uibcdf.org/MolI/bindingmt/issues/44)

## Evidence

The regression reads the four [original frozen Interface records](../../tests/data/interface_topomt_records/20261115/manifest.json)
for positive, zero, failed and unknown outcomes. For each record and its valid
question revision, it changes one displayed scope field, recomputes the digest
and checks refusal on public read. Two more cases replace an integer atom index
with the numerically equal boolean or float. At `e4a3519c244cb4365925cca4e8c6a3092c7565b4`
all 26 modified records reached admission. The corrected public reader names
the conflicting field. Valid original and revised records retain their analyses.

| Cell | Invocation under `pytest --receptor=llm` | Result |
| --- | --- | --- |
| Reproduction, nm/ps | `tests/test_interface_topomt_core.py -k saved_topomt_scope` | 26 accepted contradictions, 26 failed regression assertions |
| Source, nm/ps and pm/fs | Reader, declared Interface, ionic and native scope, and embedded Site origin checks listed below | 193 passed per policy |
| SDK-staged support, nm/ps and pm/fs | `tests/test_interface_topomt_core.py` with the declared unshipped fixtures | 86 passed per policy |

The source cells ran `tests/test_interface_topomt_core.py` and
`tests/test_binding_interface.py`, plus
`test_interface_json_object_order.py::{test_saved_ionic_scope_matches_original_observations,test_actual_original_04_records_remain_readable_without_rewriting_history}`,
`test_site_interface_walkthrough.py::test_native_interfaces_refuse_contradictory_saved_scope`,
and `test_site_footprint.py::{test_actual_owner_derived_corpus_stays_exact_without_optional_imports,test_frozen_actual_site_records_read_with_exact_original_origin}`
under `tests/`. The SDK staged and retired both fixture and import entries with
MolSysSuite publication SDK `95f693be10c9205ab9b912cb53453710a207bf45`.

The selection used `MolI_dev@3.14`, the [isolated unyt overlay](2026-11-24_unit_policy_receiving.md),
MolSysMT `be9aadc06` with mapped extension SHA-256
`baf0ea84c0e5bfd9974f9edac54e307962b8772d3ea42e3f3e37270422c096ce`,
PyUnitWizard `4b68ca4e`, ArgDigest `39e10ff1`, SMonitor `0319f653` and
DepDigest `60179c1f`. The runtime and regression files respectively had
SHA-256 `c10115801fd5ea9588c38cc8db55fdf10d5a30c7fb4db4176bbeef84644fde09`
and `f76899f7c1db70d72c9f82413d2ccb8f89182305489cf569625778c2d446de62`.
The checks preserved the frozen fixtures and used one logical CPU, one native
worker, and a monitored 13 GiB available-memory reserve. Peak sampled owned
RSS was 234 MiB. Exact commands, source snapshots and resource outcomes are
retained locally in `.molsyssuite/topomt-interface-scope-20261124/`.

This is local validation of the saved boundary with the editable runtime.
TopoMT and the original engine were outside this selection. Hosted and packaged
qualification retain their separate gates. The next owner case still goes
through [BindingSite #43](https://git.uibcdf.org/MolI/bindingmt/issues/43) or
[BindingInterface #44](https://git.uibcdf.org/MolI/bindingmt/issues/44) when
its exact inputs and provider decisions arrive.
