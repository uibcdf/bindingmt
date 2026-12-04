# Retirement of the old BindingMT checkout — 2026-11-20

Owner/context: [Forgejo continuity #40](https://git.uibcdf.org/MolI/bindingmt/issues/40).
The maintainer explicitly authorizes deleting `~/repos@uibcdf/bindingmt` and
accepts that its obsolete `molsyssuite@uibcdf_3.14` editable installation may
stop working. This supersedes the earlier instruction to retain that checkout.
**Development remains paused** under the [pause checkpoint](2026-11-20_pause.md).
Only this storage/continuity closeout is authorized; GitHub remains prohibited.

## Delivered storage state

The old directory is deleted. The observed filesystem free-space increase is
16,959,733,760 bytes (about **17 GB**, 15.8 GiB); concurrent filesystem activity
is not controlled. The old Conda prefix and all sibling repositories are
untouched. Current development uses the already installed `MolI_dev@3.14`.
No package installation, native build, scientific calculation, tag or manual CI
is selected by this operation.

Before deletion, the retained data is compared against the old source again:
283,337 regular custody/payload files and 1,035 symlinks match; all 2,842 critical
file hashes, 73 runtime source hashes and 69 archived build/dist hashes pass.
The recovered frontend dependency tree and human payload remain in the current
checkout. Its local ignore rule remains in `.git/info/exclude`.

## Historical Git objects that remain necessary

The current primary `.git` and both qualified SDK repositories are independent
of the removed checkout. Three retained historical harness clones and two
historical worktrees still need its object database. Those objects are therefore
not treated as disposable cache. The old `.git` is moved, on the same filesystem,
to:

`.molsyssuite/retire-old-clone-20261120/legacy-history.git`

All six old references, original objects/reflogs/index and worktree metadata
remain available. Original generated `_version.py` and egg-info bytes are kept
under the same task's `legacy-install-metadata/`; they are not installed into the
current environment. No arbitrary object pruning or primary-history rewriting
is performed. The two retained worktree gitfiles/backlinks and three harness
alternate-object files now address this retained database. Their original HEAD
identities remain unchanged; Git connectivity passes before and after deletion.

This is historical administration, not a development checkout or a source of
new publication authority. Never fetch/push its original GitHub remote. Keep the
database while these five historical contexts reference it. It may be reviewed
for removal only after they are independently preserved/dissociated or explicitly
retired. Do not delete individual `objects/` directories indiscriminately.
Other provider snapshots' existing legacy MolSysMT references are unchanged;
retiring those repositories is outside this authorization.

## Path transport and unchanged scientific records

684 pytest shortcut symlinks are changed from obsolete absolute BindingMT paths
to relative links addressing the already recovered local directories. This also
repairs 158 shortcuts that were already broken by the earlier rename. Original
and new link texts are retained in the preparation receipt. No original molecular
file, observation, UUID, producer, quantity, source identity or historical record
body is rewritten. Old paths inside dated receipts remain provenance.

After deletion, all 2,842 regular critical files, 73 runtime sources and 69
archived artifacts still match their original SHA-256s. The repaired links
resolve locally. Current BindingMT and its checked support providers import
from `repos@MolI`; the viewer addon resolves here and `pip check` passes.
This is environment/custody inspection, not feature/scientific qualification.

## Resumption and custody

The [standalone retirement ledger](2026-11-20_retired_checkout.json) and
[bounded evidence manifest](../validation/data/retired_checkout_2026-11-20/manifest.json)
record the actual checks, original references, metadata/link transport and
exact deletion scope. Raw custody is
`.molsyssuite/retire-old-clone-20261120/`, review **2026-11-27**, not automatic
deletion during the pause. The retained Git database remains required by its
borrowers beyond any routine task-cleanup date.

The old migration/pause comparison scripts intentionally refer to the now
removed source; retain them as original evidence and do not rerun them as a
current requirement. The task's `postcheck.py` validates recovery against the
stored SHA-256 baseline and retained Git contexts without the old directory.
Pending feature work and current-native admission remain exactly as described
in the pause checkpoint. Resume only on explicit maintainer instruction.

Final offline checks run on the workspace and a fresh `/tmp` export of the
containing commit. Exact export/publication receipts remain in this task and the
Forgejo follow-up. All versioned work is published only to private Forgejo;
raw development/history material remains local and ignored. The current clone
is left clean, with no owned scientific execution running.

## Custody scope review — 2026-12-04

The retirement ledger identifies Liliana's recovery checkout as the owner
of the legacy Git database and the five historical clients. A read-only
inspection of Diego's BindingMT checkout and its nested Git metadata found
zero references to that database. Liliana's home directory is owner-only,
so this review used the ledger for the private checkout's state.

Forgejo's published `main` contains the five recorded client commits and
the commits named by all six retained references. Forgejo also preserves
the original object ID of the `0.1.0` tag. A fresh Forgejo clone can
therefore recover the recorded source states independently of the legacy
database.

Complete retirement from Liliana's session. Inspect the current status
of all five clients and preserve any required local changes, untracked
evidence and administrative metadata under the existing custody rules.
Retire the clients with completed purposes or migrate the ones still in
use to Git storage independent of the old database. Verify their expected
commits, worktree state and Git connectivity with the legacy object
directory out of use. Review final removal of the old database once the
five dependency checks pass and the local payload has a verified home.
