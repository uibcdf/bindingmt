# BindingMT contributor instructions

## Mandatory MolSysSuite instructions

Read and follow `MOLSYSSUITE_GUIDE.md` before working in this repository.

Within their stated scope, its common rules take precedence over this file
and any nested `AGENTS.md`. Local instructions may refine them; deviations
require the documented policy exception process.

The synchronized guide is owned by `uibcdf/molsyssuite`. It includes the
[reusable-tool ownership rules](MOLSYSSUITE_GUIDE.md#modular-reusable-tools)
and [working-instruction rules](MOLSYSSUITE_GUIDE.md#durable-working-instructions).
For work under `devguide/`, also read `devguide/AGENTS.md` and its local
reporting protocol. Keep repository-specific instructions below.

## MolSysSuite membership

BindingMT is a native MolSysSuite scientific component for molecular binding
modelling and characterization: docking, fixed-identity complex prediction,
refinement, binding free-energy calculation/prediction and interface studies.
Current received profiles and future scope remain explicitly distinguished.

Keep BindingMT-specific implementation, tests, releases and product issues here. Report
suite-wide rules, shared tooling problems and cross-repository proposals in
`uibcdf/molsyssuite`. When work here exposes a limitation in a sibling component, file the
evidence in that provider component and cross-link it, as
[`cross_component_feedback.md`](https://github.com/uibcdf/molsyssuite/blob/main/devguide/cross_component_feedback.md)
requires.

`devguide/` contains BindingMT's maintained architectural/scientific design and
the preserved BindingMT seed. Treat
those documents as the living design authority.

When a public scientific operation family, provider or recording capability
changes, follow the [Recorda review](devguide/pending_proposals/recorda_review.md).
Keep BindingMT's decisions and optional capture distinct from provider records.

Use MolSysMT's public operations for molecular-system management, queries and
manipulation, including chemical states, atom correspondence, coordinates and
parameterized models. When a binding workflow needs a missing molecular
operation, reproduce the need, open or update its MolSysMT issue and link it
from the BindingMT plan. BindingMT owns the binding question, protocol and result.

`GH_RUN_RECEPTOR_GUIDE.md` is the synchronized copy of the guide governing
GitHub Actions inspection. Propose changes at its canonical source repository.

Before filing or closing durable local work, read `devguide/reporting_protocol.md`.
Open the owning issue first, regenerate report indexes, synchronize GitHub state and
archive resolved records instead of deleting them.

## Language and scope

Do not overdesign: the existence of a concept in `devguide/` does not authorize code
until a concrete accepted workflow requires it.

Start CI and maintenance workflows from the current MolSysSuite starter-kit patterns.
Keep a local variation only when BindingMT has a measured need, document that reason and
link its removal condition. If the variation could help sibling components, propose it
in `uibcdf/molsyssuite` instead of letting repositories drift independently. The current
Conda test job is such a dependency-driven variation: it installs exact compatible
ArgDigest, MolSysMT and MolSysViewer source commits because the channel lacks Python 3.13
builds for the integrated set and the published ArgDigest/MolSysMT generations are not
mutually compatible. Replacing that fallback with a common sibling-dependency mechanism
is tracked by `uibcdf/molsyssuite#31`.

## Local gates

Keep agent-run local qualification light on the shared workstation. Run scientific
cells serially, with one logical CPU and low process priority. Limit native
libraries and build tools to one worker. Apply the CPU limit to heavy descendants
as well. Check available RAM before launching a cell, record a task-local reserve
and monitor it during execution; stop only owned work if that reserve is threatened.
Preserve interrupted attempts as resource interruptions and rerun the complete
selection when capacity permits. Do not automatically restart heavy work after a
headroom interruption. Do not infer permission to use the whole
machine from its available processor count. Hosted CI matrices keep their own
declared execution policy.

Use the shared MolSysSuite default PyUnitWizard policy for routine local
checks, with Pint, nm for length and ps for time. Use PyUnitWizard for
quantity handling at each boundary. Exercise a non-default policy in a
focused regression for an affected quantity boundary or a unit-specific
defect. Keep the rest of the routine selection on the shared baseline.

Scientific test helpers live in the unshipped `bmt_test_support` namespace;
`devtools` keeps compatible source entry points. Keep installed-test helper
imports in that namespace and update the exact helper/data SHA-256 declaration
in `devtools/conda-build/resources.toml` when an input changes. Use MolSysSuite's
declared installed-test support mechanism; keep support outside the runtime
payload and preserve historical scientific inputs and producer identities.
Snapshot live guides used as frozen fixtures at immutable test-data paths,
preserving their staged targets. Run shared resource validation after final
documentation edits, including on a fresh export of the committed source.

Available commands (select applicable checks and test scope):

```bash
ruff check .
ruff format --check .
pytest --receptor=llm
python devtools/devguide_index.py --check
```

Use `pytest-receptor` (`--receptor=llm` locally) for compact test reports, and
`gh-run-receptor` (`gh run-receptor inspect RUN_ID --receptor=llm`) to inspect
remote workflow runs.

Routine development uses the maintainer-selected Conda environment `MolI_dev@3.14`
(Python 3.14); the required source range is Python 3.11 to 3.14.
Install this checkout in that environment with `python -m pip install --no-deps
--editable .`, and run the local gates with its interpreter and tools.

## Internal Git hosting and recovered workspace

Use private Forgejo at `https://git.uibcdf.org/MolI/bindingmt` for current
internal Git, issues and pull requests. Follow the canonical
[MolI-git operations guide](https://git.uibcdf.org/MolI/MolI-git/src/branch/main/MOLI_GIT_GUIDE.md),
available locally at `../MolI-git/MOLI_GIT_GUIDE.md`. Check the actual push URL
before publishing. GitHub operations remain prohibited while the maintainer's
account suspension persists; earlier GitHub push authority does not permit them.
Use `fj -H git.uibcdf.org` for daily work and the Forgejo API for automation.

During ongoing BindingMT development, periodically [review open Forgejo
issues and recent comments](devguide/ISSUE_TRACKING.md#review-during-development).
Flag new requests that need a BindingMT decision or change the current plan.

Read `devguide/ISSUE_TRACKING.md` for imported issue correspondence. Keep
historical GitHub numbers/producer records unchanged; new internal references
use complete Forgejo URLs. The continuity checkpoint at
`devguide/checkpoints/2026-11-19_forgejo_continuity.md` supersedes the old
all-origin pause for internal work. The maintainer subsequently authorized
retirement of the old checkout and accepted its legacy editable installation
becoming unusable. For the historical data and Git database in Liliana's
recovery checkout, follow the
[retirement checkpoint](devguide/checkpoints/2026-11-20_retired_checkout.md#custody-scope-review-2026-12-04).
Keep that custody in place until the recorded borrowers and local evidence
have been independently preserved or retired. Current development uses
`MolI_dev@3.14`; existing Conda prefixes need no automatic reinstall or removal.

## Repository files and shared development data

Keep source, documentation, recipes, manifests and declared Git fixtures in
the checkout as changes intended for `main` or a named working branch in
private Forgejo.

Use `/fast_data_2/MolI/bindingmt/local_data/` for reusable development
inputs and results managed outside Git. Reuse verified shared copies.
Publish new data in a named directory with a SHA-256 manifest and check
access for the intended consumers through `moli-users`. Keep the
installed-test fixture route for its declared
resources. See [the data locations and verification steps](devguide/shared_development_data.md).

## Task environments and caches

Use `MolI_dev@3.14` for routine source development. When a task needs
isolation, put its environment, caches and intermediate outputs in
task-owned scratch. On Ixtlilton, keep untracked development material,
including persistent caches and isolated environments, under
`/fast_data_2/MolI/bindingmt/`. Use owner-controlled directories.
Keep compatibility links only where the active environment or
historical borrowers require the original path.
Review them at closeout, including after failure.
Remove disposable resources after their last use and record the owner
and next review for anything retained. Follow the
[local development resource lifecycle](devguide/local_development_resources.md).

## Maintainer-directed development checkpoints

The maintainer authorized direct commits and pushes for this development work;
a pull request is not required for that authorized route. Routine incremental
commits must include `[skip ci]`. Run the applicable local checks and batch
remote validation at explicit checkpoints instead of dispatching CI for each
small change. Do not automatically launch manual remote CI to bypass that
instruction. Record missing remote evidence honestly; skipped CI is not a pass.
Required admission, release and publication evidence keeps its separate scope.

Update `devguide/` with every implementation or qualification increment so it
remains a usable development checkpoint. Record the delivered behavior, exact
evidence and limits, current owner/status, and the next actionable step. Follow
`devguide/AGENTS.md` for the maintained checkpoint locations.

## Current package routes

Public installation guidance for our MolSysSuite packages currently uses the
`uibcdf` Conda channel. Keep their DepDigest PyPI routes explicitly disabled
until an owning publisher supplies a reviewed alternative. Local editable
source installation remains the development route described above.
Pytest Receptor retains its documented additional PyPI route, the current
exception recorded in MolI #81 and MolSysSuite #167.

## External tooling guides

The synchronized root guides are read-only copies owned by their named repositories.
Read the guide for every shared tool touched by a change:

- `SMONITOR_GUIDE.md`
- `DEPDIGEST_GUIDE.md`
- `ARGDIGEST_GUIDE.md`
- `PYUNITWIZARD_GUIDE.md`
- `PYTEST_RECEPTOR_GUIDE.md`
- `GH_RUN_RECEPTOR_GUIDE.md`

## Component qualification

Track this member's source qualification and public-delivery evidence in
`uibcdf/bindingmt#30`. The common Python/support
requirements and actual component metadata retain their separate authority.
