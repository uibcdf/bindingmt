# Issue tracking

Use the [private Forgejo tracker](https://git.uibcdf.org/MolI/bindingmt/issues) for internal work.
GitHub continues to receive [public reports](https://github.com/uibcdf/bindingmt/issues) and holds
historical references. Cite internal work as `MolI/bindingmt#number` or use the
full Forgejo URL. Retain `uibcdf/bindingmt#number` in existing source records.
Numbers cited in the imported source text retain their GitHub meaning.

The [recovery continuations](checkpoints/2026-11-23_github_recovery_followups.md)
link the extended private text archive and six active Forgejo issues.
BindingMT's ongoing receiving uses [#43](https://git.uibcdf.org/MolI/bindingmt/issues/43)
for Site and [#44](https://git.uibcdf.org/MolI/bindingmt/issues/44) for Interface.
The [interim plan](github_partial_recovery_plan.md) covers eventual
reconciliation. The migration tables below retain the original import snapshot.

## Review during development

At the maintainer's request, revisit the private BindingMT queue from
the local checkout periodically, for example when choosing the next
work item. Recent comments on existing issues can contain a reproducible
defect even when the title and status have stayed the same.

```bash
fj -H git.uibcdf.org issue search --state open --all
fj -H git.uibcdf.org issue view "$number" comments
```

Set `number` to the issue under review. Compare the latest evidence
with the [current plan](ROADMAP.md#current-operational-plan) and active
reports. Highlight new work for BindingMT with its link and next step.
Distinguish outstanding provider decisions and deferred work. Use the
[reporting protocol](reporting_protocol.md) when taking up an issue.

## Current follow-ups

[Forgejo #42](https://git.uibcdf.org/MolI/bindingmt/issues/42) owns the Site 0.5
lineage correction. Its scope and results are in the
[local checkpoint](checkpoints/2026-11-23_site_origin_lineage.md).

[Forgejo #96](https://git.uibcdf.org/MolI/bindingmt/issues/96) tracks the native
saved Interface scope correction. The
[qualification checkpoint](checkpoints/2026-11-23_native_interface_scope.md)
records the affected record versions and observed results.

[Forgejo #97](https://git.uibcdf.org/MolI/bindingmt/issues/97) extends that
correction to [saved ionic records](checkpoints/2026-11-23_native_interface_scope.md#ionic-records-04-and-05).

## Local workspace recovery — 2026-11-19

[Forgejo #40](https://git.uibcdf.org/MolI/bindingmt/issues/40) tracks the later
recovery of unpublished local source and development files. The
[continuity checkpoint](checkpoints/2026-11-19_forgejo_continuity.md) records its
scope and actual environment. This is new internal work, not a recovered
GitHub issue or a replacement for inaccessible #111/#112/#50. The import counts
and historical mapping below retain their original 2026-11-19 snapshot. No
GitHub acquisition or guessed renumbering accompanies workspace recovery.

## GitHub to Forgejo

The 2026-11-19 export yielded **39 internal issues** (9
open and 30 closed) and **105 comments**
verified in Forgejo. The table records the state at import. Imported
threads include the original author, dates and links. The comment column
shows the number copied and the count reported by GitHub.

| GitHub | Forgejo | Imported state | Comments copied / reported |
| --- | --- | --- | ---: |
| [#3](https://github.com/uibcdf/bindingmt/issues/3) | [#1](https://git.uibcdf.org/MolI/bindingmt/issues/1) | open | 1 / 1 |
| [#4](https://github.com/uibcdf/bindingmt/issues/4) | [#2](https://git.uibcdf.org/MolI/bindingmt/issues/2) | open | 7 / 32 |
| [#5](https://github.com/uibcdf/bindingmt/issues/5) | [#10](https://git.uibcdf.org/MolI/bindingmt/issues/10) | closed | 11 / 45 |
| [#6](https://github.com/uibcdf/bindingmt/issues/6) | [#3](https://git.uibcdf.org/MolI/bindingmt/issues/3) | open | 6 / 47 |
| [#7](https://github.com/uibcdf/bindingmt/issues/7) | [#4](https://git.uibcdf.org/MolI/bindingmt/issues/4) | open | 0 / 0 |
| [#8](https://github.com/uibcdf/bindingmt/issues/8) | [#11](https://git.uibcdf.org/MolI/bindingmt/issues/11) | closed | 1 / 1 |
| [#9](https://github.com/uibcdf/bindingmt/issues/9) | [#12](https://git.uibcdf.org/MolI/bindingmt/issues/12) | closed | 1 / 1 |
| [#10](https://github.com/uibcdf/bindingmt/issues/10) | [#13](https://git.uibcdf.org/MolI/bindingmt/issues/13) | closed | 1 / 1 |
| [#12](https://github.com/uibcdf/bindingmt/issues/12) | [#14](https://git.uibcdf.org/MolI/bindingmt/issues/14) | closed | 1 / 1 |
| [#13](https://github.com/uibcdf/bindingmt/issues/13) | [#15](https://git.uibcdf.org/MolI/bindingmt/issues/15) | closed | 1 / 1 |
| [#14](https://github.com/uibcdf/bindingmt/issues/14) | [#16](https://git.uibcdf.org/MolI/bindingmt/issues/16) | closed | 1 / 1 |
| [#15](https://github.com/uibcdf/bindingmt/issues/15) | [#17](https://git.uibcdf.org/MolI/bindingmt/issues/17) | closed | 1 / 1 |
| [#16](https://github.com/uibcdf/bindingmt/issues/16) | [#18](https://git.uibcdf.org/MolI/bindingmt/issues/18) | closed | 1 / 1 |
| [#17](https://github.com/uibcdf/bindingmt/issues/17) | [#5](https://git.uibcdf.org/MolI/bindingmt/issues/5) | open | 3 / 43 |
| [#18](https://github.com/uibcdf/bindingmt/issues/18) | [#19](https://git.uibcdf.org/MolI/bindingmt/issues/19) | closed | 1 / 1 |
| [#23](https://github.com/uibcdf/bindingmt/issues/23) | [#20](https://git.uibcdf.org/MolI/bindingmt/issues/20) | closed | 3 / 3 |
| [#24](https://github.com/uibcdf/bindingmt/issues/24) | [#21](https://git.uibcdf.org/MolI/bindingmt/issues/21) | closed | 3 / 3 |
| [#25](https://github.com/uibcdf/bindingmt/issues/25) | [#22](https://git.uibcdf.org/MolI/bindingmt/issues/22) | closed | 3 / 3 |
| [#26](https://github.com/uibcdf/bindingmt/issues/26) | [#23](https://git.uibcdf.org/MolI/bindingmt/issues/23) | closed | 2 / 2 |
| [#27](https://github.com/uibcdf/bindingmt/issues/27) | [#24](https://git.uibcdf.org/MolI/bindingmt/issues/24) | closed | 2 / 2 |
| [#28](https://github.com/uibcdf/bindingmt/issues/28) | [#6](https://git.uibcdf.org/MolI/bindingmt/issues/6) | open | 13 / 81 |
| [#29](https://github.com/uibcdf/bindingmt/issues/29) | [#25](https://git.uibcdf.org/MolI/bindingmt/issues/25) | closed | 1 / 5 |
| [#30](https://github.com/uibcdf/bindingmt/issues/30) | [#7](https://git.uibcdf.org/MolI/bindingmt/issues/7) | open | 2 / 60 |
| [#31](https://github.com/uibcdf/bindingmt/issues/31) | [#26](https://git.uibcdf.org/MolI/bindingmt/issues/26) | closed | 1 / 1 |
| [#32](https://github.com/uibcdf/bindingmt/issues/32) | [#27](https://git.uibcdf.org/MolI/bindingmt/issues/27) | closed | 1 / 1 |
| [#33](https://github.com/uibcdf/bindingmt/issues/33) | [#8](https://git.uibcdf.org/MolI/bindingmt/issues/8) | open | 11 / 87 |
| [#34](https://github.com/uibcdf/bindingmt/issues/34) | [#28](https://git.uibcdf.org/MolI/bindingmt/issues/28) | closed | 1 / 1 |
| [#35](https://github.com/uibcdf/bindingmt/issues/35) | [#29](https://git.uibcdf.org/MolI/bindingmt/issues/29) | closed | 1 / 1 |
| [#36](https://github.com/uibcdf/bindingmt/issues/36) | [#30](https://git.uibcdf.org/MolI/bindingmt/issues/30) | closed | 1 / 1 |
| [#37](https://github.com/uibcdf/bindingmt/issues/37) | [#31](https://git.uibcdf.org/MolI/bindingmt/issues/31) | closed | 1 / 1 |
| [#38](https://github.com/uibcdf/bindingmt/issues/38) | [#32](https://git.uibcdf.org/MolI/bindingmt/issues/32) | closed | 3 / 3 |
| [#39](https://github.com/uibcdf/bindingmt/issues/39) | [#33](https://git.uibcdf.org/MolI/bindingmt/issues/33) | closed | 1 / 1 |
| [#40](https://github.com/uibcdf/bindingmt/issues/40) | [#34](https://git.uibcdf.org/MolI/bindingmt/issues/34) | closed | 2 / 2 |
| [#41](https://github.com/uibcdf/bindingmt/issues/41) | [#35](https://git.uibcdf.org/MolI/bindingmt/issues/35) | closed | 3 / 5 |
| [#42](https://github.com/uibcdf/bindingmt/issues/42) | [#36](https://git.uibcdf.org/MolI/bindingmt/issues/36) | closed | 0 / 4 |
| [#51](https://github.com/uibcdf/bindingmt/issues/51) | [#37](https://git.uibcdf.org/MolI/bindingmt/issues/37) | closed | 1 / 3 |
| [#56](https://github.com/uibcdf/bindingmt/issues/56) | [#9](https://git.uibcdf.org/MolI/bindingmt/issues/9) | open | 6 / 6 |
| [#119](https://github.com/uibcdf/bindingmt/issues/119) | [#38](https://git.uibcdf.org/MolI/bindingmt/issues/38) | closed | 2 / 3 |
| [#121](https://github.com/uibcdf/bindingmt/issues/121) | [#39](https://git.uibcdf.org/MolI/bindingmt/issues/39) | closed | 4 / 4 |

## Historical references awaiting recovery

These references occur in versioned documents or commits and were absent
from the authenticated GitHub listing. The evidence identifies the reference.
Verify authorship and availability when the source becomes accessible.

| GitHub | Type | Evidence |
| --- | --- | --- |
| [#1](https://github.com/uibcdf/bindingmt/issues/1) | Issue | [bindingmt, report.md:3](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/templates/report.md#L3) |
| [#11](https://github.com/uibcdf/bindingmt/issues/11) | Issue | [bindingmt, README.md:92](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/archive/README.md#L92) |
| [#19](https://github.com/uibcdf/bindingmt/issues/19) | Issue | [bindingmt, README.md:24](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/pending_proposals/README.md#L24) |
| [#21](https://github.com/uibcdf/bindingmt/issues/21) | Issue | [bindingmt, README.md:10](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/pending_bugs/README.md#L10) |
| [#22](https://github.com/uibcdf/bindingmt/issues/22) | Issue | [bindingmt, README.md:115](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/README.md#L115) |
| [#43](https://github.com/uibcdf/bindingmt/issues/43) | Issue | [bindingmt, named_autodock_types.md:11](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/validation/named_autodock_types.md#L11) |
| [#44](https://github.com/uibcdf/bindingmt/issues/44) | Issue | [bindingmt, 181l_receptor_workflow.md:79](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/validation/181l_receptor_workflow.md#L79) |
| [#45](https://github.com/uibcdf/bindingmt/issues/45) | Issue | [bindingmt, installed_integration_checkpoint_2026-10-07.md:6](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/validation/installed_integration_checkpoint_2026-10-07.md#L6) |
| [#46](https://github.com/uibcdf/bindingmt/issues/46) | Issue | [bindingmt, installed_integration_checkpoint_2026-10-07.md:7](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/validation/installed_integration_checkpoint_2026-10-07.md#L7) |
| [#47](https://github.com/uibcdf/bindingmt/issues/47) | Issue | [bindingmt, README.md:475](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/README.md#L475) |
| [#48](https://github.com/uibcdf/bindingmt/issues/48) | Issue | [bindingmt, README.md:84](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/archive/README.md#L84) |
| [#49](https://github.com/uibcdf/bindingmt/issues/49) | Issue | [bindingmt, ROADMAP.md:2582](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/ROADMAP.md#L2582) |
| [#50](https://github.com/uibcdf/bindingmt/issues/50) | Issue | [bindingmt, README.md:25](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/pending_proposals/README.md#L25) |
| [#52](https://github.com/uibcdf/bindingmt/issues/52) | Issue | [bindingmt, ROADMAP.md:2671](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/ROADMAP.md#L2671) |
| [#53](https://github.com/uibcdf/bindingmt/issues/53) | Issue | [molsyssuite, common_guide_150_20261027.json:882](https://git.uibcdf.org/MolI/molsyssuite/src/commit/76021d96a70cd9b3678e384b818cc6558c6be6a2/devguide/rollouts/common_guide_150_20261027.json#L882) |
| [#54](https://github.com/uibcdf/bindingmt/issues/54) | Issue | [molsyssuite, common_guide_120_121_20261027.json:902](https://git.uibcdf.org/MolI/molsyssuite/src/commit/76021d96a70cd9b3678e384b818cc6558c6be6a2/devguide/rollouts/common_guide_120_121_20261027.json#L902) |
| [#55](https://github.com/uibcdf/bindingmt/issues/55) | Issue | [bindingmt, core_mvp_audit_2026-10-28.md:58](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/validation/core_mvp_audit_2026-10-28.md#L58) |
| [#57](https://github.com/uibcdf/bindingmt/issues/57) | Issue | [bindingmt, prepared_recovery.md:3](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/validation/prepared_recovery.md#L3) |
| [#58](https://github.com/uibcdf/bindingmt/issues/58) | Issue | [bindingmt, saved_human_case_recovery.md:3](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/validation/saved_human_case_recovery.md#L3) |
| [#60](https://github.com/uibcdf/bindingmt/issues/60) | Issue | [bindingmt, CORE_MVP_STATUS.md:107](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/CORE_MVP_STATUS.md#L107) |
| [#61](https://github.com/uibcdf/bindingmt/issues/61) | Issue | [bindingmt, redocking_summary.md:138](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/validation/redocking_summary.md#L138) |
| [#62](https://github.com/uibcdf/bindingmt/issues/62) | Issue | [bindingmt, manifest.json:2](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/validation/data/adapter_fidelity_2026-11-04/manifest.json#L2) |
| [#63](https://github.com/uibcdf/bindingmt/issues/63) | Issue | [bindingmt, review_python_ecosystem_policy_adoption.md:331](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/pending_proposals/review_python_ecosystem_policy_adoption.md#L331) |
| [#64](https://github.com/uibcdf/bindingmt/issues/64) | Issue | [bindingmt, support_library_review_2026-11-04.md:5](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/validation/support_library_review_2026-11-04.md#L5) |
| [#65](https://github.com/uibcdf/bindingmt/issues/65) | Issue | [bindingmt, support_library_review_2026-11-04.md:711](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/validation/support_library_review_2026-11-04.md#L711) |
| [#66](https://github.com/uibcdf/bindingmt/issues/66) | Issue | [bindingmt, README.md:27](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/archive/README.md#L27) |
| [#67](https://github.com/uibcdf/bindingmt/issues/67) | Issue | [bindingmt, saved_search_variability_2026-11-05.md:3](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/validation/saved_search_variability_2026-11-05.md#L3) |
| [#68](https://github.com/uibcdf/bindingmt/issues/68) | Issue | [bindingmt, README.md:82](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/archive/README.md#L82) |
| [#69](https://github.com/uibcdf/bindingmt/issues/69) | Issue | [bindingmt, p59_score_diagnostic_2026-11-05.md:3](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/validation/p59_score_diagnostic_2026-11-05.md#L3) |
| [#70](https://github.com/uibcdf/bindingmt/issues/70) | Issue | [bindingmt, 5x72_control_synthesis_2026-11-05.md:3](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/validation/5x72_control_synthesis_2026-11-05.md#L3) |
| [#71](https://github.com/uibcdf/bindingmt/issues/71) | Issue | [bindingmt, README.md:101](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/archive/README.md#L101) |
| [#72](https://github.com/uibcdf/bindingmt/issues/72) | Issue | [bindingmt, README.md:83](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/archive/README.md#L83) |
| [#73](https://github.com/uibcdf/bindingmt/issues/73) | Issue | [bindingmt, CORE_EXTENDED_COMPARISON.md:4](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/CORE_EXTENDED_COMPARISON.md#L4) |
| [#74](https://github.com/uibcdf/bindingmt/issues/74) | Issue | [bindingmt, RELEASE_MILESTONES.md:151](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/RELEASE_MILESTONES.md#L151) |
| [#75](https://github.com/uibcdf/bindingmt/issues/75) | Issue | [bindingmt, installed_scoring_inspection.md:3](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/validation/installed_scoring_inspection.md#L3) |
| [#76](https://github.com/uibcdf/bindingmt/issues/76) | Issue | [bindingmt, result_audit.md:151](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/validation/result_audit.md#L151) |
| [#77](https://github.com/uibcdf/bindingmt/issues/77) | Issue | [bindingmt, installed_scoring_inspection.md:4](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/validation/installed_scoring_inspection.md#L4) |
| [#78](https://github.com/uibcdf/bindingmt/issues/78) | Issue | [bindingmt, DECISIONS.md:788](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/DECISIONS.md#L788) |
| [#79](https://github.com/uibcdf/bindingmt/issues/79) | Issue | [bindingmt, e3_experimental_reference_2026-11-08.md:3](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/validation/e3_experimental_reference_2026-11-08.md#L3) |
| [#80](https://github.com/uibcdf/bindingmt/issues/80) | Issue | [bindingmt, README.md:21](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/pending_proposals/README.md#L21) |
| [#81](https://github.com/uibcdf/bindingmt/issues/81) | Issue | [bindingmt, frozen-e2_ligand_collection_admission_2026-11-07.md:3](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/validation/data/e2_source_admission_2026-11-07/attempts/reader-01/frozen-e2_ligand_collection_admission_2026-11-07.md#L3) |
| [#82](https://github.com/uibcdf/bindingmt/issues/82) | Issue | [bindingmt, MACHINE_HANDOFF.md:242](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/MACHINE_HANDOFF.md#L242) |
| [#83](https://github.com/uibcdf/bindingmt/issues/83) | Issue | [bindingmt, README.md:68](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/archive/README.md#L68) |
| [#84](https://github.com/uibcdf/bindingmt/issues/84) | Issue | [bindingmt, README.md:65](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/archive/README.md#L65) |
| [#85](https://github.com/uibcdf/bindingmt/issues/85) | Issue | [bindingmt, README.md:18](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/archive/README.md#L18) |
| [#86](https://github.com/uibcdf/bindingmt/issues/86) | Issue | [bindingmt, README.md:59](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/archive/README.md#L59) |
| [#87](https://github.com/uibcdf/bindingmt/issues/87) | Issue | [bindingmt, README.md:85](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/archive/README.md#L85) |
| [#88](https://github.com/uibcdf/bindingmt/issues/88) | Issue | [bindingmt, e3_h5msm06_reference_receiving_2026-11-09.md:4](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/validation/e3_h5msm06_reference_receiving_2026-11-09.md#L4) |
| [#89](https://github.com/uibcdf/bindingmt/issues/89) | Issue | [bindingmt, README.md:43](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/archive/README.md#L43) |
| [#90](https://github.com/uibcdf/bindingmt/issues/90) | Issue | [bindingmt, README.md:10](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/archive/README.md#L10) |
| [#91](https://github.com/uibcdf/bindingmt/issues/91) | Issue | [bindingmt, README.md:11](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/archive/README.md#L11) |
| [#92](https://github.com/uibcdf/bindingmt/issues/92) | Issue | [bindingmt, README.md:39](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/archive/README.md#L39) |
| [#93](https://github.com/uibcdf/bindingmt/issues/93) | Issue | [bindingmt, README.md:44](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/archive/README.md#L44) |
| [#94](https://github.com/uibcdf/bindingmt/issues/94) | Issue | [bindingmt, public_api_namespace_2026-11-09.md:3](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/validation/public_api_namespace_2026-11-09.md#L3) |
| [#95](https://github.com/uibcdf/bindingmt/issues/95) | Issue | [bindingmt, audit_resource_errors_2026-11-09.md:3](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/validation/audit_resource_errors_2026-11-09.md#L3) |
| [#96](https://github.com/uibcdf/bindingmt/issues/96) | Issue | [bindingmt, README.md:32](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/archive/README.md#L32) |
| [#97](https://github.com/uibcdf/bindingmt/issues/97) | Issue | [bindingmt, declaration_and_io_receiving_2026-11-09.md:3](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/validation/declaration_and_io_receiving_2026-11-09.md#L3) |
| [#98](https://github.com/uibcdf/bindingmt/issues/98) | Issue | [bindingmt, declaration_and_io_receiving_2026-11-09.md:4](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/validation/declaration_and_io_receiving_2026-11-09.md#L4) |
| [#99](https://github.com/uibcdf/bindingmt/issues/99) | Issue | [bindingmt, README.md:16](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/archive/README.md#L16) |
| [#100](https://github.com/uibcdf/bindingmt/issues/100) | Issue | [bindingmt, README.md:9](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/pending_bugs/README.md#L9) |
| [#101](https://github.com/uibcdf/bindingmt/issues/101) | Issue | [bindingmt, README.md:42](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/archive/README.md#L42) |
| [#102](https://github.com/uibcdf/bindingmt/issues/102) | Issue | [bindingmt, installed_collection_2026-11-09.md:3](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/validation/installed_collection_2026-11-09.md#L3) |
| [#103](https://github.com/uibcdf/bindingmt/issues/103) | Issue | [bindingmt, installed_small_fixtures_2026-11-09.md:111](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/validation/installed_small_fixtures_2026-11-09.md#L111) |
| [#104](https://github.com/uibcdf/bindingmt/issues/104) | Issue | [bindingmt, README.md:64](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/archive/README.md#L64) |
| [#105](https://github.com/uibcdf/bindingmt/issues/105) | Issue | [bindingmt, README.md:58](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/archive/README.md#L58) |
| [#106](https://github.com/uibcdf/bindingmt/issues/106) | Issue | [bindingmt, batch_os_allocation_fix_2026-11-10.md:3](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/validation/batch_os_allocation_fix_2026-11-10.md#L3) |
| [#107](https://github.com/uibcdf/bindingmt/issues/107) | Issue | [bindingmt, scoring_geometry_resource_errors_2026-11-10.md:3](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/validation/scoring_geometry_resource_errors_2026-11-10.md#L3) |
| [#108](https://github.com/uibcdf/bindingmt/issues/108) | Issue | [bindingmt, SCIENTIFIC_SCOPE.md:7](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/SCIENTIFIC_SCOPE.md#L7) |
| [#109](https://github.com/uibcdf/bindingmt/issues/109) | Issue | [bindingmt, SCIENTIFIC_SCOPE.md:15](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/SCIENTIFIC_SCOPE.md#L15) |
| [#110](https://github.com/uibcdf/bindingmt/issues/110) | Issue | [bindingmt, SCIENTIFIC_SCOPE.md:14](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/SCIENTIFIC_SCOPE.md#L14) |
| [#111](https://github.com/uibcdf/bindingmt/issues/111) | Issue | [bindingmt, binding_site_application.md:3](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/binding_site_application.md#L3) |
| [#112](https://github.com/uibcdf/bindingmt/issues/112) | Issue | [bindingmt, binding_interface_data_core.md:3](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/binding_interface_data_core.md#L3) |
| [#113](https://github.com/uibcdf/bindingmt/issues/113) | Issue | [bindingmt, README.md:75](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/archive/README.md#L75) |
| [#114](https://github.com/uibcdf/bindingmt/issues/114) | Issue | [bindingmt, README.md:45](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/archive/README.md#L45) |
| [#115](https://github.com/uibcdf/bindingmt/issues/115) | Issue | [bindingmt, README.md:50](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/archive/README.md#L50) |
| [#116](https://github.com/uibcdf/bindingmt/issues/116) | Issue | [bindingmt, README.md:55](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/archive/README.md#L55) |
| [#117](https://github.com/uibcdf/bindingmt/issues/117) | Issue | [bindingmt, README.md:46](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/archive/README.md#L46) |
| [#118](https://github.com/uibcdf/bindingmt/issues/118) | Issue | [bindingmt, README.md:91](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/archive/README.md#L91) |
| [#120](https://github.com/uibcdf/bindingmt/issues/120) | Issue | [bindingmt, README.md:23](https://git.uibcdf.org/MolI/bindingmt/src/commit/0dd6ff61b6ec99619e92d3044f4bd7ad74ff1315/devguide/archive/README.md#L23) |
| #20 | Unclassified | [molsyssuite, define_python_ci_lane_profile.md:1788](https://git.uibcdf.org/MolI/molsyssuite/src/commit/76021d96a70cd9b3678e384b818cc6558c6be6a2/devguide/pending_proposals/define_python_ci_lane_profile.md#L1788) |
| #190 | Unclassified | [bindingmt@40ee1a9](https://git.uibcdf.org/MolI/bindingmt/commit/40ee1a98b7375b368c8aec0b775d925e3347b8cc) |

Numbering gaps without a documented reference (1)

#2.

355 comments remain pending across 12 imported threads.
Append recovered comments to the mapped thread using their original IDs and
provenance. Extend the table with the source ID and Forgejo number when a
missing issue is recovered.
