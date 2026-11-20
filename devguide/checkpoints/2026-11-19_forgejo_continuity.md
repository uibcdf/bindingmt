# Forgejo development continuity — 2026-11-19

Current execution is controlled by the [20 November maintainer pause](2026-11-20_pause.md).
The recovery facts below retain their original date and scope; the later approved
cache cleanup is recorded separately.

Owner: [MolI/bindingmt#40](https://git.uibcdf.org/MolI/bindingmt/issues/40).
State: internal work resumed by the maintainer; GitHub access remains prohibited.
The [machine-readable recovery receipt](2026-11-19_forgejo_continuity.json)
records the completed operations and actual qualification scope.

## Current work authority and destinations

The maintainer instructs the project to continue from this Forgejo checkout,
recovering pending work and local development files from the old clone. This
explicit instruction lifts the all-origin pause for internal Forgejo work. The
[2026-11-15 pause](2026-11-15_github_suspension.md), its immutable archives and
original machine ledger remain historical observations, not today's work order.

- Working checkout: `/fast_data/home/liliana/repos@MolI/bindingmt`.
- Preserved source: `/fast_data/home/liliana/repos@uibcdf/bindingmt`.
- Internal repository/tracker: `https://git.uibcdf.org/MolI/bindingmt`.
- Origin fetch/push: `ssh://git@192.168.0.100:2222/MolI/bindingmt.git`, the
  same Forgejo instance whose canonical SSH hostname is `git.uibcdf.org`.
- Daily client: `fj -H git.uibcdf.org`; automation uses the Forgejo API.
- Canonical procedure: `../MolI-git/MOLI_GIT_GUIDE.md`, read at the recorded
  local MolI-git commit. Do not copy or fork its infrastructure tooling.

Do not fetch, pull, push, browse or query GitHub, retry LMMV credentials or
publish through another account/transport. Forgejo is a private ordinary
repository, not a pull mirror; its observed push-mirror list is empty. Required
scientific/public/hosted CI, release and publication gates remain separate.
No new package, tag, native build or manual CI belongs to this recovery.

## Histories combined without rewriting producers

The old clone is clean for tracked work and has one unpublished local commit:

- `916e3c5ec16f84a2f0886bdd8d2da0e66ec492ed` — paused Site/Interface source,
  tests, original emitted records and evidence checkpoint.

Both histories share `a17e6f35d8e3112a01a86f0a4b436de2f0e3665a`. Live Forgejo
main at the start of recovery is `b2bf853ce63d5112787de8839e5bafba8da391d1`,
with three independent later commits:

- `4074c9e` — current synchronized MolSysSuite guidance.
- `0dd6ff6` — policy 1.6.0 in both actual callers, administrative controls and
  the archived source review.
- `b2bf853` — accessible issue migration and `ISSUE_TRACKING.md`.

Therefore Forgejo is **three commits beyond the old cached GitHub main**, not
an independently verified copy of today's GitHub. No current GitHub comparison
was attempted. Recovery fetches the missing objects directly from the old local
clone and merges both histories; there is no rebase, reset or force push.
The five documentation-only conflicts retain both dated contributions. Current
navigation and this checkpoint supersede obsolete next actions. The pending
source's runtime and original scientific inputs are unchanged by the merge.

Local references `recovery/forgejo-before-local-20261119` and
`local-recovery/main` preserve both pre-merge heads. The old checkout, its
GitHub remote, source state and human files remain untouched. Existing 0.1.0
and all original scientific producers retain their exact identities.

## Development files recovered outside Git

The copy is serial and additive, preserves links/modes/timestamps and existing
destination files, and never uses `--delete` or links new files to the old
checkout's inodes. The machine receipt records exact counts and verification.

The three main recovered trees contain **285,181 regular files**, 15,728,574,675
logical bytes and **1,037 symlinks**, with no size/time/link mismatch. Independent
SHA-256 checks pass for **2,842 critical files** (290,467,440 bytes); all **73
runtime Python files** compared match the recovered pending source. The 69 old
build/dist files also match independently. The generated version stamp remains
deliberately distinct.

| Input | Destination / meaning |
| --- | --- |
| Old `.molsyssuite/` | Same relative path: original source receipts, observations, failed/interrupted attempts, artifacts, fixtures, owner handoffs and the qualified SDK checkouts. |
| `dockingmt-migration-2026-11-06/` | Same relative path, including original payload and historical snapshots; human-owned, untracked, never committed. |
| Frontend `node_modules/` | Same development-only path; original dependency tree and symlinks retained. |
| Old root `build/` and `dist/` | `.molsyssuite/forgejo-continuity-20261119/legacy-generated/`; historical material only, not the active installation/build. |
| Existing new `_version.py` / egg-info | Preserved; never overwritten by the old generated labels or installed metadata. |

Only regenerable bytecode/pytest/Ruff caches and the exact old Cargo compilation/
registry-cache paths listed in the receipt are excluded. None of the old files
is deleted. Historical isolated prefixes, source clones and their absolute paths
are evidence of their original executions; merely copying them does not make
them portable or authorize running them as current environments. Do not globally
rewrite original scripts, receipts, generated versions, UUIDs or producer hashes.

Verification checks all transferred regular-file sizes/timestamps and original
symlink targets. SHA-256 checks independently cover the complete active footprint
task, both qualified SDK checkouts and the historical migration payload; runtime
Python files match the original pending source, except that the distinct ignored
generated version stamp is deliberately outside that equality claim. Transfer
verification and current source qualification are different evidence.

## Actual development environment

The maintainer selects the existing **`MolI_dev@3.14`** workspace. Its interpreter
is `/fast_data/home/liliana/miniconda3/envs/MolI_dev@3.14/bin/python`, Python
3.14.10. Neutral-directory source discovery locates BindingMT, MolSysMT,
PyUnitWizard, ArgDigest, SMonitor, DepDigest and Pytest Receptor in `repos@MolI`.
The receipt separately records actual imports, dependency closure and executed
checks; source discovery alone is not a native/scientific run.

No Conda solve, dependency change, editable reinstall, shared-prefix mutation or
native rebuild is needed. Preserve `molsyssuite@uibcdf_3.14` and its original
historical scope. The new workspace name/origins do not transfer old qualification
or certify a published package, every sibling feature or a new platform.

Actual imports of all seven named components pass in the new workspace, and
`pip check` reports no broken requirements. The existing BindingMT generated
module version still names pre-merge `b2bf853`; it was not regenerated or used as
the live merged-source identity. The receipt records actual Git/source origins
separately. A non-writable pip cache warning is retained; no cache is changed.

## Checks and resource custody

Selected gates cover Ruff, formatting, generated report indexes, documentation
syntax/local links, frozen input/archive digests, shared SDK resources/release
contract and existing administrative tests. After the final documentation edits,
run the applicable checks on a fresh local committed-source export as well.
The machine receipt retains actual results; missing tests are never inferred.
No preparation, docking, minimization, benchmark or pending scientific
application/SDK receiving is rerun by this workspace task.

All **nine existing administrative tests pass**. The six Ruff/format/index/
resource/contract/documentation-custody checks pass on the workspace. Final
workspace and committed-export results are retained at
`.molsyssuite/forgejo-continuity-20261119/workspace-final/` and
`committed-export/`; the latter records the exact local commit and retirement
of its `/tmp` export. The [57-member evidence archive](../validation/data/forgejo_continuity_2026-11-19/manifest.json)
preserves exact copy, import, verification, administrative and initial static
receipts plus tooling. Prepared export tooling is not itself passing evidence.
The first verification setup attempt failed before comparison because its
helper selected the attempt directory as root; the corrected distinct attempt
passes. Both outcomes remain retained.

Bulk recovery uses one CPU (6), nice 10, idle I/O priority and one worker, with
13 GiB available-memory reserve, 15 GiB free-storage reserve and a 512 MiB owned
RSS ceiling. No Slurm allocation or reserved hardware is claimed. Copy and
verification cells run serially; free capacity is not reserved capacity.
Keep raw `.molsyssuite/forgejo-continuity-20261119/` until review on **2026-11-26**;
that date triggers review, never automatic deletion. Earlier retained task
custody and interrupted attempts retain their own ownership. Do not clean human
or sibling work.

The bulk copy completes with the declared RAM/storage margins and every rsync
operation exiting zero. Global I/O pressure and subsequent free-space decline
were observed; no further bulk copy is selected. An attempted stop finds no
matching remaining worker and sends no signal. The initial nested-Git-size
hypothesis is corrected in the receipt: the measured nested histories are only
about 22 MB and cannot explain the global decline. No original or recovered
data is deleted. Final scratch uses `/tmp`; reassess storage before future
data-producing work. These observations are no claim of exclusive capacity or
an attribution of other users' activity.

## Issues and the next development step

[ISSUE_TRACKING.md](../ISSUE_TRACKING.md) preserves the existing 39-issue,
105-comment accessible import and original number correspondence. Its missing
issues/PR/comments remain pending LMMV recovery; this task performs no new GitHub
export and no guessed renumbering. New internal work uses full Forgejo URLs.
Recovery #40 does not replace the inaccessible scientific parent issues.

Both [BindingSite](../binding_site_implementation_plan.md) and
[BindingInterface](../binding_interface_implementation_plan.md) remain incomplete.
The merged footprint-to-Site 0.5 bridge already has original 347-case core
receiving per normal/pm-fs policy and 447 ordinary native-application passes.
These remain evidence at their original source/environment, not new runs here.
Next admit and run serially in the current workspace:

1. The complete pm/fs native application selection.
2. The final 63-case official SDK-staged module under both policies.
3. The final independent cold reader after the last inspection/identity guards.
4. Both literal draft example snippets under the agreed policies.
5. Exact new source/provider/native identities and relevant current checks
   before feature completion or new owner receiving claims.

The source/input hash checks and preserved old SDKs enable that restart; they do
not close owner T/H/P, shared, consumer, installed/public, platform, native-engine
or final-pair gates. Preserve earlier 62-case staged/18-read receipts as earlier
results, not current final receiving. Continue with the first ready finite owner
input only after its actual admission. No new provider fix is part of recovery.
