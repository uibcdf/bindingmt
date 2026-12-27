---
summary: Replay local Foldseek-Interface assignments and check separate extraction evidence before adding execution.
issue: https://git.uibcdf.org/MolI/bindingmt/issues/119
status: partial
opened: 2026-12-15
closed:
severity: medium
verification: measured
area: [interoperability, scientific-validation]
guard: tests/test_interface_search.py
normative:
blocked_by: []
supersedes: []
---

# Local search over supplied dimers

## What

[BindingMT #119](https://git.uibcdf.org/MolI/bindingmt/issues/119)
owns the experimental Foldseek-Interface reader. It keeps explicit complex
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

## Implemented on 27 December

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

## Next evidence

Obtain the independent extraction output for all ten reference dimers
from the original producer, including any explicit empty cases. Verify
the binary, settings, transport digests and chain IDs against the retained
inventory. Repeat the 310 comparisons with both roles. Avoid deriving
lengths from the hit spans. They have no entries for unreported pairs.

A live runner still needs bounded execution, provider availability,
timeout, failure and incomplete-output checks. Keep the original molecular
systems unchanged. Full-chain residue mapping needs a checked back-map
before any [reference assessment](https://git.uibcdf.org/MolI/bindingmt/issues/109).
There is no admission threshold in this reader.
