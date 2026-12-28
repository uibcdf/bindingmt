---
summary: Receive the DepDigest SMonitor tracing correction and separate development migration notes.
issue: https://git.uibcdf.org/MolI/bindingmt/issues/122
status: resolved
opened: 2026-12-27
closed: 2026-12-27
severity: medium
verification: measured
area: [support-libraries, documentation]
guard:
normative: DEPDIGEST_GUIDE.md
blocked_by: []
supersedes: []
---

# DepDigest tracing and migration guide receipt

## What

[MolSysSuite #150](https://git.uibcdf.org/MolI/MolSysSuite/issues/150)
and [DepDigest #25](https://git.uibcdf.org/MolI/depdigest/issues/25)
corrected how the synchronized guide describes SMonitor. The
[owner follow-up](https://git.uibcdf.org/MolI/bindingmt/issues/122#issuecomment-18440)
also separates published 0.15.2 from unreleased runtime `69511a4`.

## How

| Review | BindingMT main | Owner guide and verified SHA-256 |
| --- | --- | --- |
| [PR 123](https://git.uibcdf.org/MolI/bindingmt/pulls/123) | [20b6f686](https://git.uibcdf.org/MolI/bindingmt/commit/20b6f686491b0e50c3d2122f21dbcfd49316825e) | [1387ecbd](https://git.uibcdf.org/MolI/depdigest/src/commit/1387ecbd1394bcb044cb997e4215786ce79799e2/standards/DEPDIGEST_GUIDE.md) · `deb65a7d8c2f0e4715f92deebe60ac16e36d322dff51a793e746fca0b2480a2e` |
| [PR 124](https://git.uibcdf.org/MolI/bindingmt/pulls/124) | [de4d6cd7](https://git.uibcdf.org/MolI/bindingmt/commit/de4d6cd751b24158930fdc6e73f2ca3a523bb98a) | [4536f5b2](https://git.uibcdf.org/MolI/depdigest/src/commit/4536f5b21a1862e5b00db995c06e451c74c2c5d4/standards/DEPDIGEST_GUIDE.md) · `1b1cadebcbbf39662edf167fc15612436f84a1f8820af9273649c7b48fdfb2e2` |

Each merge changed only [DEPDIGEST_GUIDE.md](../../DEPDIGEST_GUIDE.md).
Both proposed files and both clean main exports matched the canonical
bytes. The second publication supersedes the first.

## Why

As the [provider regression](https://git.uibcdf.org/MolI/depdigest/src/commit/4536f5b21a1862e5b00db995c06e451c74c2c5d4/tests/test_smonitor_guide.py)
documents, `@dep_digest` and `check_dependency` add no SMonitor
frame. Trace the enclosing operation with `@signal` when needed.
`DEP-ERR-MISS-001` carries `extra.caller`, `library` and `install_hint`.

## What was refuted

Review found no BindingMT caller requiring the old description.
[The local inventory](../../bindingmt/_depdigest.py) already spells out
`pypi` for every declaration, including disabled suite routes.
Keep the current requirements. Before adopting the development
runtime, review dotted audit selectors, directory exclusions, handling
of incomplete scans (exit 2) and registry behavior under
[MolSysSuite #152](https://git.uibcdf.org/MolI/MolSysSuite/issues/152).

## Scope and exclusions

The independent [PR 121](https://git.uibcdf.org/MolI/bindingmt/pulls/121) changed only the
Python badge at [a3623276](https://git.uibcdf.org/MolI/bindingmt/commit/a3623276a497a951662235271c086d4c017d8a46).
The admitted range is 3.11–3.13. Source requirements through 3.14
and [platform qualification](https://git.uibcdf.org/MolI/bindingmt/issues/7) remain separate.
PRs 121 and 123 were closed with integration links after direct
merges preserved the reviewed commits as second parents. Forgejo
did not mark them merged automatically. PR 124 merged through Forgejo.

## Acceptance criteria

On Ixtlilton with Python 3.14.10, both clean exports passed the
frozen policy check (`698fbdfd`, guide content checked separately),
the live checker against published `policy-v1.6.0` (MolSysSuite
`df34b21f` and `3f69f216` respectively), instruction routes,
resource and example plan validation, report indexes and the two
reporting tests. The live checker required the central Git clone
to resolve the published target. A plain checker export lacked that
identity and was replaced by the central checkout for this check.
No dependency, runtime or policy change, full suite, package build
or hosted CI result accompanies these documentation merges.

## Client isolation follow-up on 27 December

[PR 125](https://git.uibcdf.org/MolI/bindingmt/pulls/125) delivered
[the next guide](https://git.uibcdf.org/MolI/bindingmt/src/commit/50bea82646686fd4cb2f80a10891b51fc2546508/DEPDIGEST_GUIDE.md)
on main at `50bea82646686fd4cb2f80a10891b51fc2546508`. Both
the proposed copy and the clean merge export matched [DepDigest
`321022d8`](https://git.uibcdf.org/MolI/depdigest/src/commit/321022d8a4cda58418f8c25c03f70e03c34ea14d/standards/DEPDIGEST_GUIDE.md)
byte for byte, SHA-256 `458fe495e78cbd82100a931e19cfd12a5e008c65084bb9c08c3ddaf85bf29820`.
The same frozen policy, live published-policy check (`3f69f216`),
instruction routes, resources, report indexes and two reporting tests
passed on both exports.

The additional notes cover unreleased `b27966a`. The application owns
logging and warning capture. A passive check can miss paths exposed
only by package initialization. Test actual execution independently
and avoid initialization cycles in lazy registries. Keep current
requirements and the separate [compatibility review](https://git.uibcdf.org/MolI/MolSysSuite/issues/152).
No runtime or environment change accompanied this guide.
