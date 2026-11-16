# Maintainer pause: local BindingSite/BindingInterface checkpoint

Recorded: 2026-11-15, America/Mexico_City (2026-11-16 UTC).
Owners: BindingMT #111/#112; retained evidence custody #50.
State: **paused by explicit maintainer request; local only, unpublished**.

## The instruction that controls resumption

The maintainer reports a GitHub account suspension and requests a pause until
resolution. Prepare this local checkpoint and **do not interact with origin**.
This instruction supersedes earlier routine push/remote-coordination authority
for the duration of the pause.

Until the maintainer explicitly resumes work, do not fetch, pull, push, query
`ls-remote`, call GitHub through `gh`/connectors/API/browser, post issues/PRs,
dispatch CI, retry credentials or use another transport/account. Do not run the
fetching `suite_status.py` route. Links below are existing references, not an
instruction to contact them during the pause. Cached references are not a fresh
remote observation. No development/scientific qualification automatically resumes.

Local documentation, inspection, commits, committed-source exports and offline
checks needed to preserve this checkpoint are allowed. No origin/GitHub access
has been attempted after the pause instruction. Existing required remote issue
synchronization is deferred under this explicit instruction; no issue is closed
or represented as remotely updated.

## Read these files first

1. This checkpoint and its [machine-readable ledger](2026-11-15_github_suspension.json).
2. [Footprint interpretation contract](../binding_site_footprint_interpretation.md)
   and [copyable draft example](../../examples/footprint_site/README.md).
3. Current work orders: [BindingSite](../binding_site_implementation_plan.md#16-next-actionable-checkpoint)
   and [BindingInterface](../binding_interface_implementation_plan.md).
4. [Finite owner handoffs](../binding_site_owner_receiving.md) and
   [PeptideMT receiving](../binding_interface_peptide_receiving.md).

The dated older sections in the general checkpoints preserve their original
claims/next actions. This pause and the table below are the current work order.

## Exact local source and delivered history

The working branch is `main`. The last known published baseline and cached
`origin/main` are `a17e6f35d8e3112a01a86f0a4b436de2f0e3665a`; the remote has **not**
been rechecked. This checkpoint is saved as a new **local-only** `[skip ci]`
commit containing this file, the unfinished implementation and its evidence.
Use local Git history to obtain that commit; never infer that it was pushed.

Earlier published work remains unchanged:

- `c09c6f90302e3b726371b1869afa33749235179c`: optional saved-PISA Interface 0.6 /
  Footprint 0.2 source receiving and its original records.
- `2b761a84d698c1bbe44adb947c8919f08c8d1c78`: the separate twelve-operation
  original H5MSM default-write/default-migration receiving; `a17e6f3` records
  publication and provider next action. That completed storage scope supplies
  none of the outstanding Site/Interface owner cases.
- Lightweight tag `0.1.0` still points to
  `1030a29025914e01dff09e5fc606ec73b90f4cd9`.

Neither complete implementation plan is finished. No new tag, package, release,
shared installation, native build or hosted/manual CI accompanies this checkpoint.

## Implementation held at the pause

The selected next increment is the real public
`ContactFootprint.to_binding_site(source=..., claim=..., reason=..., name=None)`.
It interprets nonempty native/reported contact members as a distinct Site
hypothesis with unknown binding support. Source indices and original source
structure are preserved; local state indices are not promoted into source-state
proof. The complete original footprint/quantities/contributors/context remain in
required `footprint_origin` data in experimental Site **0.5**.

The initial parent is the actual footprint, with no phantom intermediate Site.
Copy/revision/evidence addition preserve original observations/interpretation;
ordinary inspection counts the retained origin separately from annotations.
Reading/interpretation performs no molecular or optional-owner work. Existing
fresh native region/enclosing-box operations are separate applications of the
new declared hypothesis. Empty observations and contradictory identity/source/
scope/origin data refuse. Origins above 2 MiB remain outside this first profile.

Code and guard locations:

| Path | Responsibility |
| --- | --- |
| [contact_footprint.py](../../bindingmt/core/contact_footprint.py) | Public explicit interpretation entry point. |
| [site_footprint.py](../../bindingmt/_private/site_footprint.py) | Owned interpretation, required origin validation and historical summary; no molecular kernel. |
| [site_records.py](../../bindingmt/_private/site_records.py) | Experimental 0.5 admission while retaining 0.1–0.4; existing footprint codec validates the embedded record. |
| [site.py](../../bindingmt/core/site.py) | Detached origin property and truthful observation/annotation inspection. |
| [test_site_footprint.py](../../tests/test_site_footprint.py) | 63 new cases, including real native maps/use, historical reading and malformed/identity/resource controls. |
| [footprint_site_case.py](../../bmt_test_support/footprint_site_case.py) | Unshipped native source/owner-map controls, using public MolSysMT operations. |
| [frozen corpus](../../tests/data/site_footprint_compat/20261115/manifest.json) | Ten actual emitted Interface/Footprint/Site records with their original source/helper/runtime identities. |
| [resources.toml](../../devtools/conda-build/resources.toml) | New runtime path and exact 13 unshipped helper/data declarations. |

The corpus was produced before the final observation-count and revised-ID
receiving guards. Its writer fingerprints, UUIDs, timestamps and original
observations are intentionally untouched. A later receiver is not its producer.

## Qualification ledger: passed versus pending

The [machine ledger](2026-11-15_github_suspension.json) checks actual current
runtime/input file hashes against the final successful source attempts. Tests
ran on the editable working tree above `a17e6f3`, with exact bytes captured;
do not relabel them as a clean exact-commit hosted/installed run.

| Check | Exact disposition at pause |
| --- | --- |
| Core/new bridge, ordinary units | **347 passed**, including all 63 new cases; `final-source-normal`; current runtime/input hashes match. |
| Core/new bridge, pm/fs | **347 passed**, including all 63 new cases; `final-source-pmfs`; current runtime/input hashes match. |
| Native selection/region/application/domain/walkthrough, ordinary | **447 passed**, four original Pint/NumPy shape deprecation warnings; `final-application-normal`; current runtime/input hashes match. |
| Same complete native application selection, pm/fs | **Not run** on the final source; pending. |
| Official SDK-staged support | Earlier **62-case** normal/pm-fs selections pass and retire resources/import bindings. They precede the final identity guard/63rd case; the current **63-case pair is pending**. |
| Independent cold Site 0.5 reader | Earlier **18 reads** pass under Pint/nm-ps, Pint/pm-fs and unyt/pm-fs. This precedes final inspection/identity refinements; the final repeat is pending. |
| Actual previous Site reader | **Six refusals pass** on exported `a17e6f3` source against the unchanged six frozen Site 0.5 files. Its copied existing generated stamp is separately identified; no installed-compatibility claim. |
| Both literal user-example snippets | Prepared, **not executed**; pending. |
| Offline documentation/resource gates | **Six pass** for pause closeout: Ruff, formatting, indexes, syntax/links/catalogue/custody, SDK resources and release contract. The separate [offline receipt](2026-11-15_offline_closeout.json) preserves outputs and limits. Final workspace/committed-export checks are retained in raw custody; no scientific pass is inferred. |
| Hosted/installed/public/platform/final-pair evidence | Not performed by this increment; earlier scoped receipts retain their original identities. |

Original unsuccessful setup/production attempts remain failed, not passes:
missing unshipped namespace, missing output parent directory, and a producer
post-check that mistakenly classified its own new outputs as pre-existing
inputs. The third attempt's ten emitted records were moved byte-for-byte into
retained task custody; a distinct fourth producer produced the separately
qualified frozen corpus. No original scientific input was regenerated or lost.
There is no new resource interruption. All registered owned groups are terminal;
there are no active subagents. Scientific/development execution is stopped.

## Source environment, limits and retained tools

Routine prefix remains `molsyssuite@uibcdf_3.14`, Python 3.14.10. Pure Python
editable changes are already visible; this checkpoint requests no reinstall.

| Component | Last observed actual source |
| --- | --- |
| MolSysMT | `6deb0200cd7e384128eded46caaf751a57e65bc6` |
| PyUnitWizard | `cc51c8e600f78f108bc563edd3221bd8788ead86` |
| ArgDigest | `7be790b7334e16715fceebbfa8a2b400edf768bb` |
| SMonitor | `4a4cd1e415ea57e50c22925c36c2e727772fb3ab` |
| DepDigest | `5e93eaff314fe7cddf4eee89842977023b3a8b00` |

The observed loaded MolSysMT native SHA-256 remains
`2dbcf13d148cb3ae13a5908707fcdd61c75a2de5027e50c566ce07de81bdb038`;
builder/source authenticity remains unassessed. Existing generated build labels
are not live Git identities. The new bridge imports neither TopoMT nor
PharmacophoreMT. Previously fetched newer refs stay unmerged; sibling/human
changes and the shared prefix remain untouched.

All completed scientific cells are serial, CPU 6/nice 10/native workers one,
with monitored 13 GiB available reserve, group RSS 512 MiB, AS 2 GiB, CPU 45 s,
wall 180 s. No Slurm allocation is held; controller availability remains unknown
after the earlier sandbox-denied probe. Free memory is not a reservation.
Reassess resources after explicit resumption; do not automatically retry old
headroom-interrupted/heavy work.

Retain local `.molsyssuite/publication-sdk` at
`95f693be10c9205ab9b912cb53453710a207bf45` and dependency SDK
`.molsyssuite/sdk` at `738fe8dd731abb99dac421b0bb2acc8564110180` in their qualified
roles. No SDK/caller/environment migration is selected by the pause.

## Evidence that survives a conversation restart

The [local evidence manifest](../validation/data/footprint_site_pause_2026-11-15/manifest.json)
preserves 173 compressed attempt/tooling/custody members, including failed
attempts and original producer/source receipts. The
[resumption-tools companion](../validation/data/footprint_site_pause_tools_2026-11-15/manifest.json)
preserves the exact resource guard and two proposal baselines required by the
existing offline review tool. Their hashes and semantic labels are in the
machine ledger. Prepared but unexecuted scripts are not qualification evidence.

Raw private custody remains `.molsyssuite/footprint-site-20261115/`, including
pytest work directories and the failed third producer's original outputs. Its
review date is **2026-11-22**, a review trigger rather than automatic deletion.
Keep it throughout the pause. Preserve the human-owned untracked
`dockingmt-migration-2026-11-06/`; do not stage or clean it. Do not clean other
users' processes, environments, caches or source changes.

The offline closeout additionally verifies all 178 compressed members against
their stored and decoded SHA-256, current runtime/helper/corpus hashes, source
receiving counts, relative documentation links, Python/JSON fragment syntax and
native-catalogue transcription. Snippets are parsed, not executed. Its six checks
use the existing qualified SDKs, no dependency acquisition and one CPU/native
worker. After final documentation edits, the same checks run on the workspace
(`pause-workspace-closed`) and a fresh **local `git archive`** of the checkpoint
commit (`pause-committed-export`). The export's `receipt.json` records the exact
local commit, outcomes and retirement of its temporary source directory. These
offline checks neither access GitHub nor clear missing runtime/scientific/
installed/public/hosted gates. Their raw files remain with the retained task.

## Resume only after an explicit maintainer instruction

1. Read this checkpoint. Confirm the maintainer has lifted the pause/network
   restriction; elapsed time, a link becoming readable or an old `continue`
   instruction is not resumption authority.
2. Inspect the local-only commit and frozen manifests, actual editable origins,
   native digest and source/working-tree differences. Preserve unrelated work.
   Refresh relevant remote state only once permitted; existing cached owner
   statuses below are not current observations.
3. Reassess shared resources. Reuse the exact task resource guard or its archived
   source; its SHA-256 is
   `3663659769ae4cddabd4edc8e351558fe900b568f195496ffd0a07e6f0c65c2d`.
4. Complete, serially, the pending local qualification items in the table:
   pm/fs native application, both current SDK selections, final cold reader and
   both literal example snippets. Relevant prepared entry points are
   `software.py`, `support.py`, `cold.py`, `example.py` under the retained task.
   Use a new attempt name, preserve failures and verify before/after source/input
   hashes; never overwrite an existing attempt or frozen producer.
5. Update the owning contract and both maintained plans with actual results.
   Run relevant offline gates and a fresh committed-source export after final
   edits. The future publication commit must include `[skip ci]`; do not infer
   release/CI permission from resumption alone.
6. Only when allowed and the increment is ready, synchronize #111/#112/#30/#50
   and the narrowly relevant central #195 thread, then follow the maintainer's
   authorized publication route. No such update/push occurred at this pause.

Last-known external inputs before suspension remain: TopoMT #199's four finite
Site dispositions, PharmacophoreMT #226's regional H source/policy, PeptideMT
#60's real Site/Interface cases/export seams, and PyUnitWizard #156/#158's
separately owned limitations. Central #195 at
`8f76336c25f2974ae632fd486b65c9ddd10fd4bd` received the earlier bounded native/
optional source profiles; #204 recorded optional `runtime-integration` without
a package extra/floor. That is not this new bridge's shared acceptance, full
consumer adoption or closure of either complete plan. No provider fix/PR was
implemented or published in this increment.
