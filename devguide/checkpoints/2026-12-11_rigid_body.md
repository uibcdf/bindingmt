# Reopening local rigid proposals on 2026-12-11

[Contract and commands](../archive/rigid_body_sampling.md) ·
[BindingMT #113](https://git.uibcdf.org/MolI/bindingmt/issues/113) ·
[Praxis #20](https://git.uibcdf.org/MolI/praxis/issues/20) ·
[Praxis #19](https://git.uibcdf.org/MolI/praxis/issues/19)

## Producer and originals

The [producer](https://git.uibcdf.org/MolI/bindingmt/commit/edd72a7c33175dde24cd05f440b37f67e9217c76)
used a fresh source clone, Python 3.14.10 and
[MolSysMT](https://git.uibcdf.org/MolI/molsysmt/commit/1d22aff131ad4a0fad9a8269ebabf3ec378c435b).
The provider's local Rust extension SHA-256 is
`0a0d24ae5f1c15c47eae91b22a089ff2f2f5f25a66762825437786f6e3e4a78a`.
The [recipe](../validation/data/template_complex_tims_2026-12-11/review_rigid_body.py)
verified the TIMs archive `revision_homodimeros_2026-12-11.tar.gz` at
`4a10cc1a945da759aa70ea1028b59d0c33c8cc2cc750b6c46847f8bd9e268845`
and read the supplied H5MSM files directly. The 1YCR heavy-atom control uses
the same input and chain B translation of (0.1, −0.2, 0) nm as the
[reference experiment](2026-12-11_reference_interface.md#what-was-held-out).
Retention here uses contacts of the displaced starting pose.
The independent reference has its own denominator.

## Geometry checks

The fixed chain was index 0. The mobile chain was index 1. Each case
tested 12 of 24 moves with a 0.05 nm translation bound, 2° rotation
bound, mobile heavy-atom centroid and 0.8 minimum retention. Signed peak
overlap is the largest sum of the two vdW radii minus their distance.
The first row in each case is the first-ranked proposal.

| Input | Attempt | Overlap count | Peak in nm | Original pairs retained at 0.5 nm |
| --- | ---: | ---: | ---: | ---: |
| E0SA87-2JK2 | 8 | 33 → 21 | 0.139914 → 0.132727 | 96/103 |
| E0SA87-2JK2 | 1 | 33 → 30 | 0.139914 → 0.137336 | 97/103 |
| A0A1I7VC25-1TPD | 2 | 28 → 22 | 0.128600 → 0.107725 | 82/86 |
| A0A1I7VC25-1TPD | 9 | 28 → 26 | 0.128600 → 0.118026 | 86/86 |
| 1YCR-B-translated | 2 | 27 → 19 | 0.164969 → 0.129027 | 42/46 |
| 1YCR-B-translated | 5 | 27 → 20 | 0.164969 → 0.131085 | 45/46 |
| 1YCR-B-translated | 10 | 27 → 21 | 0.164969 → 0.135403 | 42/46 |

All seven independent H5MSM 1.0 copies reopened with exact coordinates.
On each reopened system the recipe checked the original occurrence axes,
verified the fixed chain exactly and checked every mobile position against
the proper rotation and translation in the JSON report. Maximum absolute
replay error was 2.22 × 10⁻¹⁶ nm. MolSysMT recomputed both scores using chain
selectors and thresholds in angstroms. Every returned pose still contains
overlaps at the 0.04 nm threshold. The finite prefix exhausted its budget
in all three cases. Praxis owns independent review and admission.

## Retained files

Read `manifest.json` in the [shared area](../shared_development_data.md)
for producer IDs, input hashes, ranked filenames and resources. For a
case, join `report.json` rows to `attempt-<attempt>.h5msm` by attempt
number. File order does not encode rank. For example, after verification
use `msm.h5msm.read("E0SA87/attempt-8.h5msm")`.

```bash
cd /fast_data_2/MolI/bindingmt/local_data/rigid-body-poses-2026-12-11
printf '%s  SHA256SUMS\n' a886d9692bea6c38b2e39504bebf296144cf6a96a745691ca88fbea9c8c104dc | sha256sum -c -
sha256sum -c SHA256SUMS
```

## Qualification scope

In a fresh source clone, 126 tests passed with
`python -m pytest --receptor=llm tests/test_rigid_body.py tests/test_interface_reference.py tests/test_template_complex.py tests/test_argument_contracts.py tests/test_public_exceptions.py tests/test_reporting_protocol.py`.
All scientific checks ran serially with one logical CPU, nice 10,
one thread per native library and a monitored 13 GiB host reserve.
No resource interruption occurred. Ruff checks and formatting, generated
report indexes and resource validation covered this increment. The
resource inventory matched 87 runtime paths and 719 installed-test
support files in the checkout and a fresh Git export. Full-suite, CI,
binary distribution and release checks remain outside this receipt.

## Praxis receipt

TIMs confirmed both budgets through `prx.refine_homodimer` on
[BindingMT #113](https://git.uibcdf.org/MolI/bindingmt/issues/113).
The consumer reported 170 passing Praxis tests and identified BindingMT
`edd72a7c`, MolSysMT `db49e9a3e` and a Praxis working tree based on
`34f6c23`. The archived software strings `0.4.0+50.gbde2939e` and
`0+unknown` alone cannot identify these revisions.

TIMs retained `devguide/evidence/reorientacion_2026-12-11.tar.gz` at
SHA-256 `06440c297e781c9864b48d3ed4783abfa3917a42d152721569189316db28dbca`.
BindingMT verified all 123 archive manifest entries and 74 runtime entries
under manifest `816484da6c35e4fda65f14d3a5fead6d2edb0cb1fc28203b3dc75873719edd8e`,
the provider digests and the Recorda summaries. Both archived 12-attempt
reports matched the original BindingMT reports apart from `source_id` and
`software`. The first 12 trials of each 24-attempt run were identical to
the short run. The long runs exhausted the finite grid.

| Input | Ranked attempts after 12 trials | Ranked attempts after 24 trials |
| --- | --- | --- |
| A0A1I7VC25 | 2, 9 | 2, 20, 14 |
| E0SA87 | 8, 1 | 8, 20, 16 |

For A0A1I7VC25 attempts 2 and 20 both yielded 22 overlaps. Attempt 20
kept 86/86 contacts but ranked second because its maximum overlap was
0.122073 nm versus 0.107725 nm for attempt 2. Fixed conflicts remain.
No proposed pose was admitted. For the consumer replay use TIMs
`verificar_reorientacion_2026_12_11.py OUTPUT ACCESSION ATTEMPTS` with
either accession above and 12 or 24 attempts.
