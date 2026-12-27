# Reopen the private 0.5.0 qualification

[Source record](../../../releases/0.5.0.md) ·
[BindingMT #7](https://git.uibcdf.org/MolI/bindingmt/issues/7) ·
[Shared data](../../../shared_development_data.md)

## Verify offline

Use `MolI_dev@3.14`, Pytest Receptor 1.2.2 and Node on Ixtlilton.
Run from the BindingMT repository root on the documentation revision
or its export. The verifier reads the private wheel as a ZIP, resolves
shared content in temporary storage and compares the recorded results.
It needs no package installation, network, engine, browser or Qt process.

```bash
data=/fast_data_2/MolI/bindingmt/local_data
python -I -B devguide/validation/data/source_0_5_0_2026-12-27/verify.py "$data"
```

The directory `source-0.5.0-e4bba9a4/` contains 136 files listed in
`SHA256SUMS`, whose SHA-256 is
`dc7506ecefa80fa77ce9486810a6b8568540e08c7c376b5904b41f2397c3be33`.
`run.json` pins 11 parent manifests and resolves 88 additional paths
to identical bytes held by their original owners. Keep that data and the
[MolSysViewer receipt](https://git.uibcdf.org/MolI/molsysviewer/issues/413)
together. The two Ixtlilton mount paths have the same contents, with
`moli-users` access. BindingMT reviews custody before replacing the
private baseline or publishing a package. Scratch paths in logs identify
the producer and are disposable.

## What to inspect

The test reports and logs below are relative to `evidence/` unless
another directory is shown.

| Paths in the resolved receipt | Check |
| --- | --- |
| `run.json`, `changes`, `evidence/plan.json`, `evidence/pins.json` | Exact Git tree, changes since `b12b1c07`, source and provider revisions, native extension, controls and sizes of the two wheels in bytes. |
| `evidence/before.json`, `after.json`, `solvent-profile.json`, `sources.json` | Clean preflights before and after pytest, package origins and PyUnitWizard policy. Generated module versions can differ from the underlying source pins. |
| `evidence/junit.xml`, `pytest-events.jsonl`, `results.json` | 4,559 distinct successful calls, 43 warnings, 15,326 records in the integrity check. All 4,493 earlier test identities remain present. |
| `evidence/site-inputs.sha256`, `source.xml`, `wheel.xml`, `h5.xml` | The exact 11 PharmacophoreMT and 15 TopoMT tests and the 18 H5BDM controls. The isolated wheel tests used 719 staged support files from MolSysSuite `c4ce9c80`. |
| `evidence/changed.xml`, `installed-search.xml`, `check.xml` | 190 focused source tests, 136 isolated wheel tests without Foldseek and 207 viewer and related checks. JUnit and Pytest Receptor streams are paired. |
| `evidence/control.log`, `native050.log`, `apps050.log` | The two [live controls](../interface_search_2026-12-27/README.md#repeat-the-controls) and the earlier [offline report](../interface_search_2026-12-15/README.md). |
| `evidence/received/`, `evidence/extended.json`, `evidence/1iep.json`, `evidence/source-gb/` | Panel rows, 181L, 1IEP, E1–E3 and independent Reference evaluations on source and wheel. Preserve original producer revisions when comparing records. |
| `switch/`, `records/`, `qt-*/`, `inspection/`, `evidence/desktop.json` | Studio navigation traces, notebook camera readings, images, desktop reopenings and display controls. |
| `resources.json`, `evidence/*.tsv` | Per-stage exit status and samples every half second. The highest sampled cgroup memory was 2,403.6 MiB. Minimum available memory was 45.14 GiB. |

## Reconstruct the local check

Use the [26 December installation](../candidate_2026-12-26/README.md#rebuild-the-local-installation)
as the base with the [integrated viewer](../candidate_2026-12-26/README.md#integrated-viewer-and-studio).
Compare the site libraries with `evidence/source-distributions.json` and
`evidence/wheel-distributions.json`. All 257 entries matched by distribution
version and metadata digest. The Linux x86_64 receiver used CPython 3.14.10,
Pint nm/ps, Vina 1.2.7, MolSysMT `942c8483c`, OpenMM 8.6.1 and the existing
MolSysViewer `8e7f336a` wheel with SHA-256
`53c2ed0338f5273c9c77ecfb5b6d9e36fa071980597480ad949dca6aa42c5355`.
TopoMT was exported at `5aa8407e`. Its inherited distribution string
`0.5.0+581.gf36d4bc.dirty` differs from the module's `0.5.0+590.g8567b85.dirty`.
These are observations about this composition. Preserve both values.

1. Verify the retained material first. For a new run, obtain a workstation
   turn and use fresh scratch. `composition.py` and `prepare.sh` record
   how the two isolated environments were assembled from pinned inputs.
   The detached source clone had a local `0.5.0` tag on `e4bba9a4`.
   Verify that identity before using the shared tag.
2. Follow `site_inputs.sh` and `set-fixtures.sh` for the [nine checked inputs](../candidate_2026-12-27/README.md#previously-skipped-tests).
   `full.sh` captures both reports from `python -I -B -m pytest --receptor=llm`.
   Compare the preflights and site digests before accepting the complete run.
3. `build-installed.sh` used `pip wheel --no-index --no-deps --no-build-isolation`
   and installed the pair into a fresh target. `identity.py` compared all
   shipped files against the two source trees. `installed-run.sh` records
   the order of the installed checks. Keep the CLI off PATH for `wheeltests.sh`.
   `native.sh` exposes only the checked Foldseek executable for its live run.
4. The [notebook walkthrough](../candidate_2026-12-26/README.md#jupyterlab-walkthrough)
   ran with software rendering. `switch.sh` checked the public saved-file
   route and the explicit navigation control. `observed.sh` collected the
   six selections. `stage-host.sh` pinned Sabueso `c75be3c1` and Qt WebEngine
   6.11.2 for the offscreen comparison. Keep earlier failed attempts with
   their original receipts.

The default suite selects `tests/`. The 190-test selection also included
14 CI composition cases from `devtools/tests/`. The 207-test selection
included five preflight and four panel diagnostics cases from that tree.
The two focused counts otherwise overlap the full run. The 23 altered
notebook controls in `evidence/negative050.log` were all rejected.

The exact source passed Ruff, formatting of 487 files, report indexes and
the resource check on the checkout and a fresh export (97 required paths,
719 support files). Nine declared dependency contexts were checked locally.
The optional beartype and OpenCASTP add-on warnings remained. The isolated
136-test run reported two assertion-rewrite warnings. The full suite retains
its own warnings in the event stream.

The runs used CPU 13, nice 10, one worker, no GPU, a 16 GiB reserve,
a 17 GiB memory stop threshold, 10/12 GiB memory limits, no swap and at most
128 tasks. All 25 recorded stages exited successfully without an
interruption. The suite service took 21 min 21 s. Building and testing
the installed pair took 12 min 22 s. These checks cover the pinned development
composition only. The wider support matrix and public package remain open.
