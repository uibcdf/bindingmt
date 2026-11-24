# Source-bound TopoMT BindingSite application — 2026-11-24

[TopoMT #73](https://git.uibcdf.org/MolI/topomt/issues/73) supplied all four
owner decisions. BindingMT now imports the admitted Pocketeer library
observation with `BindingSite.from_topomt` and saves it as experimental Site
0.6. The fixed molecular declaration retains source frame 1 and reference
state 0. Separate historical views retain the 84 member points, 32 lining
points and 44 alpha spheres with their four defining-atom maps. The record
retains the original reported measurements with units and definitions, run
and artifact identities, and explicit absent attribution.
[Owning BindingSite #43](https://git.uibcdf.org/MolI/bindingmt/issues/43)
· [Public workflow](../binding_site_topomt_receiving.md#admitted-source-and-consumer-contract--2026-11-24)

`BindingSite.to_search_domain(..., bundle_file=...)` uses the public TopoMT
reader to check the full native source after validating the native region
request and its limits. It checks the original observation again after
enclosing the fixed member positions. Both checks reuse the original run
receivable from the provider bundle. The ordinary C2 path preserves geometry,
`placed_geometry` assurance and original-to-normalized correspondence, including
source frame 1 to local frame 0 in the constructed problem. The box and Site
read back in a fresh process with owner/engine imports and molecular queries
blocked. The result storage check uses an authored history carrier.

## Verification

The complete selected source run passed **160 cases under each of nm/ps and
pm/fs** with `pytest --receptor=llm`. It included `tests/test_site_topomt.py`,
`tests/test_binding_site.py`, `tests/test_site_footprint.py`, and
`tests/test_site_application.py::test_problem_roundtrip_keeps_application_and_rechecks_actual_inputs`
and `tests/test_site_application.py::test_support_changes_refuse_on_source_and_normalized_input`.
The tests exercise actual owner recovery, round trips, box bounds and problem
transport, missing or incompatible source evidence, unsupported stronger
assurance, unavailable versus empty membership, and resealed contradictions.
Altering a detector-input atom outside the 84 members refuses application.
The official SDK staged the declared unshipped support for the editable
runtime. All nine adapter cases passed under nm/ps with the exact owner
archive supplied from its checkout. The SDK retired temporary resources and
import entries. This keeps the archived provider input at its owner.

The final source snapshot used BindingMT parent
`c862a6941d05e9342f33ad9a7d675df3e9aa44d4` with the adapter changes,
TopoMT `04e71ad0a09f8352d8d3b2e051146a2481477a82`, MolSysMT `be9aadc06`,
and PyUnitWizard `4b68ca4e` from `MolI_dev@3.14`. The unchanged frozen archive
SHA-256 was `a795eb8778f861ddff39e1cfc86284b87c6c819b1b53b788ffb33865a413f1cb`.
The mapped native extension SHA-256 was
`baf0ea84c0e5bfd9974f9edac54e307962b8772d3ea42e3f3e37270422c096ce`.
Both source runs preserved the provider and input hashes, used one logical
CPU and one worker, and peaked below 357 MiB sampled group RSS. The 13 GiB
available-memory stop threshold was monitored. Raw attempts and source receipts
are under `.molsyssuite/site-topomt-t0-t1-20261124/`. The initial adapter
trials exposed a tuple-to-JSON representation in residue rows and an incorrect
test-side name for the normalized-frame field. The final runs guard the
corrected contracts.

This receives the source-bound native placement and problem/result persistence
slice. The specific final prepared payload receiving remains separate from the
ordinary problem check. Other provider profiles, broader shared/consumer
adoption and installed/public/hosted qualification keep their existing gates.
Regional PharmacophoreMT H and PeptideMT P remain independent owner cases.
