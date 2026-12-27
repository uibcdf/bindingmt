# Receiving the integrated development candidate

[Review and scope](../../../checkpoints/2026-12-26_candidate_review.md) ·
[BindingMT #7](https://git.uibcdf.org/MolI/bindingmt/issues/7) ·
[View adoption](https://git.uibcdf.org/MolI/bindingmt/issues/70)

## Before a new run

Use the [site turn and scratch procedure](../../../local_development_resources.md)
for the full suite, builds and substantial scientific jobs. Use the
[shared data root](../../../shared_development_data.md) for verified
inputs. Leave active editable environments and old producer records
intact. The local source preflight needs clean editable BindingMT and
MolSysMT trees and matching source, module and distribution versions.

```bash
python -I -B devtools/check_pilot_sources.py
python -I -B devtools/check_pilot_sources.py --profile solvent
```

The default candidate profile retains the earlier operations, Vina
and unyt. It checks ParmEd and constructs a headless `new_view()`,
requires a `View` and verifies MolSysMT's molecular form. The solvent
profile checks the AMBER import and inheritance operations, periodic
builder and verifier, local minimization signature, OpenMM, ParmEd
and Recorda. Missing optional providers block the relevant profile.
An import or signature check cannot verify a particular model, dynamics
or a rendered desktop. Both commands keep the native extension digest.

## Source composition

The initial local environment had Vina and unyt unavailable. Its
MolSysMT metadata and generated version identified a different source.
For this check use the clean [MolSysMT revision](https://git.uibcdf.org/MolI/molsysmt/commit/942c8483cfcd63ad5dc864c6caf76323359f27c1)
and [MolSysViewer revision](https://git.uibcdf.org/MolI/molsysviewer/commit/a35d909f16cb42950cb1a9e5321ede67f3b203b0)
over Linux x86_64, Conda Python 3.14.10, Pint, nm and ps.

The [MolSysMT development wheel](https://git.uibcdf.org/MolI/molsysmt/src/commit/942c8483cfcd63ad5dc864c6caf76323359f27c1/devguide/shared_development_data.md)
at `qualification/chemical-interactions-42-43-20261222-6b3d4bc76/producer`
supplies the native extension only. Its wheel SHA-256 is
`ce04d4d272330b82c7b239644468e523a752c3d272575ccb6fb38e995ace13b6`.
The extension SHA-256 is
`ccc6c90705b87ffd1a0d453fcbbbc0ad92e3221216a751e582ede35831b81fdf`.
The Rust tree, toolchain file and build configuration match the original
`3cf36e507` native producer. The Python receiver keeps its own revision.
Use Vina 1.2.7, Boost 1.86.0, unyt 3.2.0, SymPy 1.14.0, mpmath 1.3.0,
OpenMM 8.6.1 and Pytest Receptor 1.2.2.

The source pins and hashes identify the support libraries. Their
inherited version strings can differ from the checked-out trees.
In particular TopoMT's generated version and distribution metadata
disagree. Preserve the exact frozen inputs for auditing. A development
composition does not establish a mutually published dependency set.

## Rebuild the local installation

Start from a BindingMT checkout with the sibling repositories listed in
`pins.json` and the MolSysSuite SDK next to it. Use the site Python
and the native wheel above. Compare the Conda packages with
`baseline.json` before repeating the run. The receipt supplies the
additional local inputs and both built wheels. It depends on the
recorded Git objects, tags and site libraries. A different platform
or Conda base needs separate qualification.

From the repository root, verify the receipt first. Reading the saved
files requires no installation. `results.json` reconciles Pytest Receptor
with JUnit for both complete source runs. The original run is in
`attempt-dca11bff/`. Inspect `before.json`, `after.json`, `sources.json`,
`wheel.json` and `received/` for the second run and the installed checks.

```bash
set -eu
root=/fast_data_2/MolI/bindingmt/local_data
saved="$root/source-candidate-3611a93c-20261226"
(
    cd "$saved"
    echo '6a43a1708980825306caa9bf2e44f62f3a1b39b2a0ea94bd9bef09e576ae7011  SHA256SUMS' | sha256sum -c -
    sha256sum -c --quiet SHA256SUMS
)
```

In an admitted session with temporary storage, caches, Recorda and
thread limits set as in `guard.py`, choose a fresh destination. Run
the two preflight commands from the isolated source tree. The second
environment loads installed BindingMT and MolSysViewer without their
source paths. Its MolSysMT provider remains the verified source and
native extension pair.

```bash
set -eu
mkdir -p .molsyssuite
work=$(mktemp -d "$PWD/.molsyssuite/reopen-3611a93c.XXXXXXXX")
target="$work/receiver"
python -I -B "$saved/recreate.py" "$target"
(
    cd "$target/source"
    "$target/env/bin/python" -I -B devtools/check_pilot_sources.py
    "$target/env/bin/python" -I -B devtools/check_pilot_sources.py --profile solvent
)
(
    cd "$target"
    bash receive.sh panel 181l 1iep gb gb-read foldseek views h5bdm
)
```

The last command writes new reports below `$target/evidence/received`.
It runs a Reference endpoint and reads saved docking and interface
results. The `gb-read` cell consumes the preceding `gb` output. Use the
wheel interpreter for the [panel](../panel_diagnostics_2026-12-26/README.md).
The [solvent recipe](../free_energy_solvent_2026-12-26/README.md#receiving-the-convergence-test)
has an additional step to recover the December 16 MolSysMT source.
Keep the task directory only until comparison and review.

For a new complete source run use a separate budget and output paths.
The original command, cache location and XML and event flags are in
`complete.sh`. That script also sets up the original attempt. Use
`recreate.py` for the new installation. The earlier bootstrap missed
the separate PharmacophoreMT feature namespace. A second metadata
step changed the process arguments while building editable metadata
and wrote `dist_info` into two scratch revision fields. The original
files, `reconcile_pins.py` and the corrected fields are retained.
The revision came from the clean checkout and three matching preflights.

## Reading the evidence

| Question | Files in the shared receipt |
| --- | --- |
| Which checks ran? | `results.json`, `retry.log`, `pytest-events.jsonl` and `junit.xml`. The first full failure and bootstrap belong to `attempt-dca11bff/`. The two preliminary selections have their own `focus*` records. |
| Which sources were imported? | `pins.json`, `sources.json`, `providers.json`, `engine.json`, `quantities.json` and `reporter.json`. The offline extras are in `inputs/`. The reconstruction verifies file digests except the pip-generated script with an interpreter-specific first line, install records and local URLs. |
| Did another installation agree? | `recreate.log`, `recreated.json` and `check_public_inputs.sh`. The second source preflight matched after excluding paths. The second wheel pair opened the reordered 3PTB at position 4 and frame 0. See the [post-transfer readback](../../../checkpoints/2026-12-26_candidate_review.md#what-this-candidate-verifies) for the other entries and rejection tests. |
| Which installed checks passed? | `post.log` records the builds, all eight steps and expected negative diagnostics. `received/` contains the panel, 181L and 1IEP audits, MM/GBSA endpoint and comparison, six viewer results and the negative-test XML. The installed tests had one SMonitor assertion-rewrite warning. |
| How was the session constrained? | `plan.json`, `guard.py`, `resources.json` and the individual monitor files record the settings and samples. The guard belongs to the original site turn and deadline. Use a newly admitted session for any substantial repeat. |

The H5BDM selection used MolSysSuite
`c4ce9c80bb595d95607e7716bab35c0b53cdfd41` to stage 719 declared
resources. The 1IEP reader reused its earlier SDK
`e0685579f48ba90cfea17d23f1df297fd62957cc`. Each stage retired after
use. BindingMT owns these records until review at the tag decision or
when replacing this dependency composition.

## Desktop follow-up

Use the [View-compatible host](../../e4_qt_final_walkthrough.md#view-compatible-receiver)
with the verified [follow-up receipt](../../../checkpoints/2026-12-26_candidate_review.md#follow-up-controls).
All six Python selections also match the [new desktop observations](../../e4_qt_final_walkthrough.md#rendered-review-on-26-december)
on Sabueso `c75be3c1`. The [shared readback](../../../checkpoints/2026-12-26_candidate_review.md#reopen-the-shared-results)
compares those records without opening new windows.
