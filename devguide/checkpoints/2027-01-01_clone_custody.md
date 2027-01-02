# BindingMT local clone custody

1 January 2027 · BindingMT owns the checkpoint. The relocation begins
from [`662b2143`](https://git.uibcdf.org/MolI/bindingmt/commit/662b2143b3b83169dc8ee60807e335d29da36d12).
The archive is at
`/fast_data_2/MolI/bindingmt/local_data/clone-custody-20270101/`.
The same directory is visible under `/storage/ssd-work/MolI`.
Its top directory is owner-only.

All tracked content stays in private Forgejo. The six original tags
have the same object IDs on `origin`. Both recovery references are
reachable from Forgejo `main` and retain their local names. The checkout
has a clean index and working tree and has no local stash.

## Relocated material

The archive's `tree/` keeps the original relative paths. It includes
the complete historical `.molsyssuite/` tree, the human-owned DockingMT
migration archive, cached dependencies and local installation metadata.
The transfer covered 303,886 regular files and 1,807 symlinks, about
16.5 GB. The source and copy matched in the checksum comparison before
the originals were removed. The manifest also binds the transfer log,
scope and link audit. One historical symlink was already unresolved.
Transport introduced no newly unresolved target or changed resolution
on the audited links.

Four ignored compatibility links remain in the checkout. Their
targets hold the underlying files in the archive.

| Link | Purpose |
| --- | --- |
| `.molsyssuite` | Preserve historical reference paths and access to the five borrowers of the legacy Git database. |
| `bindingmt/_version.py` | Keep version resolution in the editable installation. |
| `bindingmt.egg-info` | Keep distribution metadata in the editable installation. |
| `devtools/frontend/node_modules` | Preserve the local frontend dependency installation. |

The editable import still resolves to the current checkout. Each of
the five [historical clients](2026-11-20_retired_checkout.md) still
resolves its original commit through its own Git configuration.
The original files are under the private archive. Should a future
checkout need them, prefer the archived files or the committed source
on Forgejo as appropriate for that use. Preserve borrower custody.
Review the archive before the next environment rebuild, dependency
change or independent retirement of those clients.

## Resume the paused draft

The local stash was exported as `paused-transfer.bundle` in the
private archive and then dropped. Its base is already in Forgejo.
The [water transfer checkpoint](2027-01-01_water_transfer.md)
also locates the portable source patch, runner and scientific inputs.
Either receipt can be used to recover the draft in a working branch.

The archive metadata manifest has SHA-256
`148e5649b9507c7a44a0d81b60b0c067ef6dcdd279d45d8a692277f842db9fd3`. To verify its receipts:

```bash
custody=/fast_data_2/MolI/bindingmt/local_data/clone-custody-20270101
(cd "$custody" && printf '%s  SHA256SUMS\n' '148e5649b9507c7a44a0d81b60b0c067ef6dcdd279d45d8a692277f842db9fd3' | sha256sum -c - && sha256sum --quiet -c SHA256SUMS)
git bundle verify "$custody/paused-transfer.bundle"
```

Rsync verified the payload during relocation. The manifest covers
the receipts and Git bundle. This checkpoint verifies local custody
and synchronization. It carries no new scientific or release claim.
