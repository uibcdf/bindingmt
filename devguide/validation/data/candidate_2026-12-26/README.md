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
