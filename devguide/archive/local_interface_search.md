---
summary: Run and replay bounded local Foldseek-Interface searches over supplied dimers.
issue: https://git.uibcdf.org/MolI/bindingmt/issues/119
status: resolved
opened: 2026-12-15
closed: 2026-12-27
severity: medium
verification: measured
area: [interoperability, scientific-validation]
guard: tests/test_interface_search_local.py
normative:
blocked_by: []
supersedes: []
---

# Local search over supplied dimers

## What

[BindingMT #119](https://git.uibcdf.org/MolI/bindingmt/issues/119)
owns the experimental Foldseek-Interface runner and reader. It keeps explicit complex
labels, both chain assignments, directional measurements and unreported
comparisons. Use [the replay instructions](../validation/data/interface_search_2026-12-15/README.md)
for the supported local inputs. [Sabueso #183](https://git.uibcdf.org/MolI/sabueso/issues/183)
owns external catalogs. Praxis owns reference selection and interpretation.

## Why separate extraction matters

On 15 December the separated 1TCD control and the two short TcTIM
interfaces produced identical empty output files. Independent extraction
returned zero sides for the first control and two sides of lengths 5/9
and 5/10 for the others. A successful command with no hits cannot
distinguish these outcomes. Keep separate evidence for each supplied
input, including an explicit empty observation.

## Earlier offline increment on 27 December

The [optional extraction report](../validation/data/interface_search_2026-12-15/README.md#check-extraction-evidence)
binds the completed extraction to its binary, parameters, role, input
labels and PDB digests. A supplied role covers its entire inventory.
The reader checks both assigned chain axes where evidence is available.
Original two-file calls retain their 0.1 result. With a report, a 0.2
result keeps the extraction and can identify an empty extraction on a
completed search. Missing rows for truncated searches stay indeterminate.

The [panel check](../validation/data/interface_search_2026-12-15/check_extraction.py)
used the checksummed shared CSV and transport inventory. Every one of
the 31 queries had two extracted sides, including the ten queries with
zero reported assignments. The 310 comparisons and 210 assignments
matched the original replay. A separate 1TCD identity control checked
both roles on the subset with that reference. The original TIMs source
archive was unavailable to this account. No new extraction was run.

The three initial regressions failed on the old signature. An additional
negative case exposed a misspelled role being ignored. The reader now
rejects unexpected report and row fields. The [64 reader tests](../../tests/test_interface_search.py)
cover the paired files, input identity, explicit empty cases, malformed
evidence, reversed assignment and incompatible spans. A local selection
of 263 tests passed on Linux x86_64 with Conda Python 3.14.10, Pytest
Receptor 1.2.2 and Pint nm/ps. It included the shared JSON decoder's
H5BDM consumers. The editable metadata still reported
`0.4.0+106.gdca11bff`. Identify the tested source by the commit recorded
in the issue. No full suite, build, remote CI or new release qualification.

The final source selection ran serially on CPU 13 at nice 10 with one
native worker, a 16 GiB reserve, 10/12 GiB memory thresholds and no GPU.
Available memory stayed above 45 GiB. Peak sampled usage was 575 MiB.
JUnit and the 1,011 Pytest Receptor event records agreed on 263 passes
with no skips or failures. The event integrity digest was
`020f050543ebca680f0f7da83d132616d72297bc101f67f24ccdd5a684f076ee`.
Ruff lint and formatting passed on 484 files, the report indexes were
current and MolSysSuite checked 95 paths and 719 installed support files.

```bash
python -B -m pytest --receptor=llm -p no:cacheprovider \
    tests/test_interface_search.py tests/test_interface_reference.py \
    tests/test_interface_same_axis.py tests/test_template_complex.py \
    tests/test_h5bdm.py tests/test_argument_contracts.py \
    tests/test_public_exceptions.py tests/test_support_contracts.py \
    tests/test_reporting_protocol.py
```

## Local execution and resolution on 27 December

BindingMT delivered [the opt-in POSIX adapter and its verification procedure](../validation/data/interface_search_2026-12-27/README.md).
It accepts two explicit inventories of one-state MolSys dimers, constructs
primary-site transports through MolSysMT, checks each chain lookup and
captures both independent extractions. The same checked reader verifies
the native pair before the new run is saved. No provider download,
submission, reference selection or threshold policy is part of the API.

The [live gate](../validation/data/interface_search_2026-12-27/verify.py)
rebuilt the ten reference inputs from eight public RCSB files. Initial
direct serialization emitted 3,800 rows for 3,790 atoms in 1MO0 and
3,913 for 3,803 in 3KRS. Restricting the transport copy to primary
coordinates with finite observations recovered both original digests.
All ten transports matched. The real 30-comparison run distinguished ten
hits from ten empty extractions and ten unreported matches. The 1TCD
control rows matched the historical rows byte for byte. The 31 original
query extractions and ten new reference extractions bounded every one
of the 420 historical alignments on its assigned chain. The original
30 model queries were replayed from saved reports.

Keep `foldseek-interface-local-20261227/` in shared data with the
December 15 panel and the query-only derivative. Its `SHA256SUMS` digest
is `833dd527c1f69e60223464380fe7c4f159621769fe728c9673827c9444645742`.
Both mounts and group permissions were verified. BindingMT owns these
inputs and results. Review them together before changing provider profile
or archive storage. The verified Bioconda package and extracted command
were task scratch. No permanent tool installation was made.

### Optional engine review

The [support library review](../pending_proposals/review_python_ecosystem_policy_adoption.md)
covers the wider integration. This boundary uses DepDigest's executable
guard for `foldseek` on PATH with Bioconda enabled and PyPI disabled.
Both package manifests now require DepDigest 0.12.0 or newer. The
SMonitor catalog identifies incoherent outputs with BMT-E015.
[Controlled regressions](../../tests/test_interface_search_local.py)
cover missing tools, timeouts, execution failures, missing or malformed
extraction and search files, changing inputs and executable identity,
existing destinations and engine-free replay. The two tested version
representations are accepted individually. Extraction and search must
agree on the version, executable digest and parameters.

The declared dependency audit also failed on the unmodified parent
`48aa084d` because the live E4 environment omitted the existing h5py
3.11.0 minimum. After aligning that declaration, two recorded workflow
digests needed review. Relative to `fda469f0` and `662d4cb1`, the callers
now use policy 1.6.0 and the policy workflow includes nested tags.
Their package routes are unchanged. Refreshed the inventory, leaving
the workflows, historical manifests and sibling pins untouched.
The pinned SDK accepted nine declared contexts. The 14 source
composition tests passed.

On Ixtlilton, Conda Python 3.14.10, Pytest Receptor 1.2.2 and Pint nm/ps,
the preceding nine-module selection plus the new local tests and
`tests/test_bootstrap.py` passed all 298 cases. JUnit agreed with
the 1,147-event stream, integrity digest
`8b00768c451a1414396e205322de1e05ff72a85bea0df1ce461aaada9e96dc8c`.
The live gate took 47.6 seconds and peaked at 256.1 MiB. The source
selection peaked at 575.8 MiB. Both ran on CPU 13 at nice 10 with one
worker, no GPU and a monitored 16 GiB reserve. The shared manifest
pins the actual source hashes and stale editable metadata separately.
Ruff checked 487 files. The installed resource inventory now checks
97 paths and 719 support files.

This resolves local retrieval and replay. The next packaging checkpoint
should test the installed BindingMT artifact with the CLI absent and
then with the pinned provider present. Full-suite, package build,
remote CI, public release and compatibility outside this profile are
unmeasured for this increment. Keep 0.5.0 on hold. Full-chain mapping
needs independent evidence before use in
[reference assessment](https://git.uibcdf.org/MolI/bindingmt/issues/109).

## Installed follow-up on 27 December 2026

The later [private 0.5.0 qualification](../releases/0.5.0.md) ran the
complete source suite and checked the installed wheel at `e4bba9a4`.
The [receipt](../validation/data/source_0_5_0_2026-12-27/README.md) covers
136 tests with Foldseek absent and a separate live run with all 23
native files matching. The full-chain mapping limit still applies.
