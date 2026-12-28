---
summary: Current source CI declarations differ from the received development composition.
issue: uibcdf/bindingmt#100
status: partial
opened: 2026-11-09
closed:
severity: medium
verification: reproduced
area: [ci, dependencies, provenance]
guard: devtools/tests/test_ci_source_composition.py
normative: devguide/validation/ci_source_alignment_2026-11-09.md
blocked_by: [uibcdf/molsyssuite#178]
supersedes: []
---

# Current versus frozen source contexts

## What

The original ordinary CI revisions and current editable receiving select distinct
ArgDigest/MT/Viewer source generations. Original E4 and fixed0.1.0 candidate
receivers retain their independent source identities. New MT metadata declares
Jinja2 and stronger bootstrap floors absent from the original current environment.

## How

Follow [the prospective selection](../validation/ci_source_alignment_2026-11-09.md).
Align current declarations with exact already received sources, preserve frozen
contexts through separate source IDs, use shared context preflight and verify
source/declaration bindings with adverse guards and actual routine3.14 provenance.

## Why

CI must select a reviewed reproducible context. A local source PASS is not proof
of another source generation, solver closure, native build or hosted execution.

## What was refuted

No provider regression or new public dependency floor is established. No sibling
fix/build, new installer or generic source-workflow abstraction is required.

## Scope and acceptance

Receive the bounded configuration delivery and preserve old failures/contexts.
Keep hosted/native/public/platform qualification explicitly owned under the
broader existing issues; this correction cannot close their missing evidence.

## Delivered configuration; receiving limits

The new source/bootstrap/frozen-context declarations pass 101 administrative tests
and 26 subtests after the generated report index is refreshed. The original 13
adverse failures/one pass and one index-only failure are retained. Actual old
source-context receiving fails at the original revision mismatch; after alignment,
actual routine3.14 receiving remains refused by the SDK's documented HTTPS-only
origin profile because the installed development clones use SSH remotes.
MolSysSuite #178 owns an existing supported route or reviewed profile extension.
No source/native compatibility test runs after that refusal, and no Git remote,
shared metadata, verifier code or configuration is rewritten to fabricate a pass.
Keep this issue partial until its applicable source-context/hosted evidence is
actually supplied. Independent private consumer-wheel receiving remains its own
profile and does not clear this restriction. Broader #21/#28/#30/#47 stay open.

## Internal pilot preflight on 2026-12-11

[Forgejo #45](https://git.uibcdf.org/MolI/bindingmt/issues/45) tracks this
composition. The [pilot preflight](../checkpoints/2026-12-11_audit.md)
detects stale versions, absent dependencies and missing method capabilities
before manual qualification. The actual editable environment failed as
expected. Fifteen preflight and historical source-declaration tests passed.
The frozen CI composition predates these APIs on the
GitHub route. Private Linux evidence and hosted validation remain separate.

The [December 14 preflight](../checkpoints/2026-12-14_candidate_review.md#source-preflight)
adds the provider and OpenMM checks for the new interface cases.
The missing-verifier control leaves the partition method available.
All 29 targeted checks passed. Keep the older source profiles frozen.

## Isolated installation on 2026-12-27

[BindingMT #45](https://git.uibcdf.org/MolI/bindingmt/issues/45) remains
partial. The [comparison with the private tag](../validation/data/installation_2026-12-27/README.md)
matched all 28 bootstrap selectors and 64 direct requirements in both
Linux Python 3.14 inventories. Seven staged providers nevertheless had
stale versions. Recorda read matching metadata from another root.
The [new checks](../../devtools/tests/test_candidate_providers.py)
exercise stale pairs, mismatched roots, altered metadata, missing
providers and incomplete pins. They accepted both isolated receivers
and rejected the real mixed composition.

The wheel already carried all 117 files. Its Conda inventory omitted 20
Site and Interface paths. Requiring them and correcting the stale floor
assertions restored the [distribution tests](../../devtools/tests/test_distribution_contract.py).
All 152 administrative and reporting tests passed with the two pinned SDKs.

The maintainer deferred installation qualification on 27 December.
[Local development](../ROADMAP.md#current-operational-plan) continues
with editable checkouts. When this review resumes, verify that a normal
installation reproduces the tested `View` API and TopoMT identity. Keep
the original CI references until the selected sources are available on the
intended route. [BindingMT #7](https://git.uibcdf.org/MolI/bindingmt/issues/7)
owns the missing full isolated and platform checks.
