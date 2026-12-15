# Requalify the 0.5.0 source after the interface pilot

[Candidate qualification](https://git.uibcdf.org/MolI/bindingmt/issues/7) ·
[Provider composition](https://git.uibcdf.org/MolI/bindingmt/issues/45) ·
[Earlier handoff](2026-12-05_pilot_handoff.md)

## Sequence of work

1. Qualify one clean source and its local wheel. The December 5 full
   pass predates placement, comparisons, ensembles and interface energies.
   Review all skips, the updated runtime inventory and the prior Core and
   Extended receipts. A private tag requires separate review. Conda stays
   deferred.
2. Conclude the current TIMs study with its limits. Keep the shape
   [rotation](2026-12-14_tctim_orientations.md) and
   [area controls](2026-12-14_tims_area_matching.md) as diagnostics.
   Defer further Sc development. Assess how to read favorable and
   unfavorable direct terms from the [existing pair reports](2026-12-14_interface_energies.md).
   Preserve experimental reference checks separately from model review.
3. Complete the series handoff for [BindingMT #101](https://git.uibcdf.org/MolI/bindingmt/issues/101)
   and [Praxis #21](https://git.uibcdf.org/MolI/praxis/issues/21).
   Praxis owns sampling design, review and admission.
4. Resume [binding free energies](../releases/0.5.0_plan.md#5-introduce-binding-free-energy-methods)
   with a declared experimental question. Keep the single-geometry
   nonbonded decomposition separate from the MM/GBSA checks.

## Source preflight

The original editable environment on Ixtlilton reported five blockers
on December 14. BindingMT and MolSysMT had stale versions. MolSysMT
had local changes. Vina and unyt were unavailable. Preserve those
checkouts. Use task-local metadata, a clean candidate and MolSysMT
`2611a71c68424a6326d7b58f444412ec600627d3` with the native hash recorded
in [the energy receipt](2026-12-14_interface_energies.md#committed-source-verification).
The hash identifies the reused binary without certifying its build origin.

Run `python -I -B devtools/check_pilot_sources.py` in the isolated
source environment. It now checks for OpenMM, peptide termini, steric
overlaps, parameterization, model verification and partition energies.
Older providers could pass the previous capability list while skipping
the interface energy tests. Import and signature checks precede actual
execution of the methods.

The 29 focused checks below passed before committing the candidate on
Python 3.14.10 with the pinned MolSysMT sources and the retained Vina,
unyt and Pytest Receptor inputs. Keep them separate from the suite count.

```bash
python -B -m pytest --receptor=llm -p no:cacheprovider \
    devtools/tests/test_check_pilot_sources.py devtools/tests/test_ci_source_composition.py \
    tests/test_reporting_protocol.py tests/test_interface_energies.py
```

## Local candidate receipt

[BindingMT 7aecab7d](https://git.uibcdf.org/MolI/bindingmt/commit/7aecab7dabee6dd1477d1bb967d257a500930a68)
passed the complete configured source selection on Ixtlilton, Linux
x86_64, Python 3.14.10. **4,423 passed, 26 skipped, zero failures and
zero errors.** Pytest Receptor 1.2.2 reported a complete intact artifact.
JUnit agrees on all 4,449 cases. The exact missing archives account for
11 [PharmacophoreMT #86](https://git.uibcdf.org/MolI/pharmacophoremt/issues/86)
and 15 [TopoMT #73](https://git.uibcdf.org/MolI/topomt/issues/73) skips.
Both counts and messages match December 5. All 11 interface energy, 16
interface ensemble, 34 template complex, 40 rigid body, 59 H5BDM and 36
MM/GBSA tests passed. The 35 warnings include discarded structural
attributes, legacy PDB bond inference and dependency deprecations.
Keep the warning details in `pytest.log`. Optional beartype was absent.

The runtime and add-on Git trees were `322b535840bf8706c349feb2915cfacb7d25194c`
and `f93d6b2b750eb541860ffae23f6efee1c7cae46e`.
Preflight matched before and after the suite, with all 15 capabilities.
BindingMT `0.4.0+93.g7aecab7d` and MolSysMT `0.24.0+136.g2611a71c6`
used clean separate checkouts and matching local build metadata over
`MolI_dev@3.14`. The baseline used Pint, nm and ps. The installation
included OpenMM 8.6.1, Vina 1.2.7 and unyt 3.1.0.
The wheel `bindingmt-0.4.0+93.g7aecab7d-py3-none-any.whl` has SHA-256
`c65a14f584ff21a6c6e235262c784f732925bbbbaba7d50f92d47cf0c67d0da8`.
All 115 installed runtime files matched the wheel. The 114 source files
also matched the checkout. The remaining file was the generated version.

### Installed checks and release boundaries

| Workflow | Evidence for this installation |
| --- | --- |
| [0.4.0 panel](../releases/0.4.0.md) | Verified all 285 manifest entries. Extracted the saved results from relocated rows 0 and 12, verified original pose maps and repeated the 2 Å positional evaluation. Exact results and matching evaluations apart from the BindingMT and MolSysMT evaluator versions. The 24-row, 91-pose ledger is unchanged. |
| [181L](../validation/data/site_ensemble_181l/docking_comparison_2026-12-03/README.md) | Vina blocked. All 28 native results, 70 original poses, four named entries and recomputed summary matched December 5 except for the reader version. |
| [1IEP](../validation/data/e5_candidate_replay_2026-12-04/README.md) | Verified both archived manifests, SDF and PDBQT bytes, 69 atoms, 73 bonds, the 40-position map with 37 heavy atoms, and 1 + 3 retained poses. The strict replay refused the changed code digest before search. The original native replay stays on its producer. |
| [MM/GBSA](../validation/data/free_energy_lysozyme_relaxation_2026-12-02/README.md#bindingmt-live-endpoint) | All 36 role terms matched Reference exactly. The maximum absolute signed difference against archived CUDA double was 0.000180731 kJ/mol rounded up, below 0.01. Both incorrect topologies failed before Context creation, with two improper differences each. Rehashed failed inheritance was rejected. A fresh process read the saved endpoint with OpenMM, ParmEd and Vina blocked. |
| [TcTIM](#signed-residue-contributions) | The complete pair matrix, two independent residue sums, contact projection, four independent crossed Reference cells and whole-chain total passed. |

Inherit the remaining [Core and Extended evidence](../releases/0.5.0_candidate.md)
at its original revisions, including the December 5 Qt run. This checkpoint
does not repeat the desktop walkthrough or claim fresh native E5 searches.
Before a private tag, review inherited evidence against the actual tag
target and record any required replay on that target. Hosted CI, exact-tag
installation and the release platform matrix remain open. No tag was
created and Conda stays deferred.

### Evidence and custody

Use the shared [data directory](../shared_development_data.md). The wheel,
measurements and receipts are retained outside Git. Verify them before use.

```bash
cd /fast_data_2/MolI/bindingmt/local_data/source-candidate-7aecab7d-20261214
printf '%s  SHA256SUMS\n' 608b83c1b1fe5d389325fe52d27c2a35108484b7df4c23ef7deb3797bbf7e4c3 | sha256sum -c -
sha256sum -c --quiet SHA256SUMS
```

Read `manifest.json`, `suite-results.json` and `review-results.json`.
The completed source run is `suite-20261214T192337/`. Use its
`pytest-events.jsonl` with `pytest_receptor.read_artifact`, its
`junit.xml`, `sources.json`, `installed.json` and `wheels/`.
The installed receipts are in `extra-20261214T194438/`. For the first five
example blocks and distinct 2 × 2 control use `continue-20261214T194643/`.
The first example selected the same A group twice because both extrema
share it. The repeat uses two distinct rows and preserves the original
report digest. Both runs are retained.

The scripts describe the original environment. Replace the historical
scratch paths and reacquire a local turn before any fresh heavy execution.
Use `pins.json` for the 3,387 checked provider and engine paths from
[December 5](2026-12-05_pilot_handoff.md#exact-evidence), `frozen.json`
for the Ackredit and Recorda source bytes, and the native hash above.
Dependency distribution versions alone cannot identify the provider
trees. The SDK for staging the 719 unshipped test resources was
`e0685579f48ba90cfea17d23f1df297fd62957cc`. The suite command was
`python -I -B -m pytest --receptor=llm` with the evidence and scratch
arguments in `run_all.sh`. Wheel build and installation were offline
with no dependency resolution. The temporary environments are disposable.

Diego authorized the [Ixtlilton turn](https://git.uibcdf.org/MolI/MolI-Infraestructura/issues/1)
from 19:20 to 20:10 CST. An unintended shell substitution started pytest
in scratch before registration, outside the unit. It was stopped at
19:20:44 and supplied no results. The first registered unit was stopped
after 83 seconds when editable SMonitor and MolSysViewer sources were
detected. Its partial evidence is isolated under `suite-20261214T192102/`.
The fresh complete unit took 20 min 47 s on CPU 13, nice 10, one native
worker per library. The units ran serially with a 16 GiB host reserve,
12 GiB limit, no swap and 128 tasks maximum. Peak use across units was
1.94 GiB. There was no memory interruption. All units exited before
release at 19:47:17 CST.

## TIMs review

Keep the 50 reviewed structures as **diagnostic controls**. The archived
Praxis review returned `needs_review` in every case. Both the templates and
the small rotations had high fractions of contacts shared with other
source structures. All 22 also triggered steric review. These fractions
measure agreement across sources. The experimental recovery calculation
has a separate denominator.

| TIMs class | Rows | Observed contacts | Fraction shared with other sources | Steric reviews |
| --- | ---: | ---: | ---: | ---: |
| Template | 16 | 113–143 | 92.4–100% | 16 |
| Small rotation | 6 | 116–129 | 87.9–94.6% | 6 |
| Alternative orientation | 24 | 27–65 | 0–35.6% | 6 |
| Negative control | 4 | 2–8 | 0% | 4 |

The 50 identifiers, contact counts and reference recovery counts match
the six relaxed tables in the [area study](2026-12-14_tims_area_matching.md#offline-replay).
Use the TIMs-owned `devguide/evidence/revision_interfaces_2026-12-14.tar.gz`
on Ixtlilton, SHA-256
`ddafde3b56e3d434d38ae56d0d90e7bc864e3f711df9bfdd1ce04295ac062f3d`.
Join its `resumen.csv` rows to the tables by accession, pose and seed.
This is a cross-check of existing results. The archive includes repeated
measurements and related templates. The fractions supply no calibrated
probability of a correct dimer.

Suspend Sc ranking work in [#110](https://git.uibcdf.org/MolI/bindingmt/issues/110).
A common rigid rotation reversed 2 of 42 comparable within-seed orderings
in [TcTIM](2026-12-14_tctim_orientations.md). None of the 88 relaxed and
248 grid comparisons supplied a near and discordant pair within the
registered 5% area tolerance. Preserve the negative result. Keep
[#117](https://git.uibcdf.org/MolI/bindingmt/issues/117) separate for
exploratory area redistribution pending [TopoMT #195](https://git.uibcdf.org/MolI/topomt/issues/195).
Neither measure is an admission criterion.

### Signed residue contributions

Use [the worked example](../../examples/interface_energy_contributions.md)
and the existing [#116 contract](../archive/interface_energies.md). A user
can already ask which interchain terms are most negative or most positive,
which residues have a large net term against the other chain, and how
often the sign changes for corresponding pairs. Keep the components,
parent identity, prepared state, group indices, coverage and numerical
tolerance alongside the values. A pair and its parent residue can have
different signs. These terms do not establish thermodynamic stabilization,
the effect of removing a residue or the correctness of an orientation.
For example, P52270 fine 1732 recovers only 16 of 116 experimental contacts
in each assignment despite a negative whole-interface energy.

The [installed walkthrough](../../examples/interface_energy_contributions.md)
matched all three MolSysMT matrices on 251 × 251 ordered pairs. The
60 projected pairs reproduced the archived columns. Each partner's group
sums separately matched the full totals. The independent Reference
calculation on groups [75, 77] × [316, 328] differed by at most
2.69 × 10⁻¹³ kJ/mol. The full sum differed by 3.25 × 10⁻⁹ kJ/mol or
less. These are numerical checks under the same model.

### Optional cell coverage

The synthetic control in `cell_control.py` demonstrates three distinct
zero cells, one excluded, one evaluated and one outside the cutoff.
The fourth is a modified exception beyond the cutoff. The candidate's
provider returned global counts only. [MolSysMT #750](https://git.uibcdf.org/MolI/molsysmt/issues/750)
delivered optional matrices in [75bbb6a46](https://git.uibcdf.org/MolI/molsysmt/commit/75bbb6a46ec2107912eb43dfd5981ac9fbf63b3e).
Use its `return_cell_coverage=True` on the partition function directly.
BindingMT's installed API and default reports remain unchanged.

Separately from the completed suite, the same BindingMT wheel passed
all six [example blocks](../../examples/interface_energy_contributions.md)
with MolSysMT `0.24.0+145.g75bbb6a46` and the same pinned native file.
The first five blocks were identical to those above. All four count
matrices reproduced the four singleton calls on the synthetic control.
On TcTIM their cell budgets and global totals closed. Removing
`cell_coverage` recovered the provider's default response exactly.
The 62,548 exact zeros all had every atom pair outside the cutoff.
Of 453 cells with evaluated atoms, two had nonzero absolute values
below 10⁻⁵ kJ/mol. For [75, 316] and [75, 328] the evaluated atom
counts were 238/238 and 168/210. All 11 BindingMT interface energy
regressions passed with this provider. These focused checks used CPU 13
at nice 10 with one native worker and a monitored 16 GiB reserve.

In [shared data](../shared_development_data.md), verify
`interface-cell-coverage-75bbb6a46-20261214/SHA256SUMS`
against `45a6a8f051665fea8c7e8b4838942104847111b0966e92f70da3e002269885d2`
and run `sha256sum -c SHA256SUMS` in that directory. Read
`provider750.json` for counts, example digest, original indices and the
two small nonzero terms. The archived scripts reference the initial
candidate's `cell_control.py`, wheel installation and scratch layout.
Use the example itself for a fresh calculation.

## Series handoff

TIMs confirmed on December 14 that [Praxis #21](https://git.uibcdf.org/MolI/praxis/issues/21)
still owns implementation of the proposed `prx.explore_interface` protocol.
There is no reported BindingMT gap for initial receipt of the supplied series.
Keep the [1TCD control](2026-12-11_interface_ensemble.md#independent-receiving)
with 116 retained pairs and support 1/2 for [19, 336]. Keep the
[burial sensitivity control](2026-12-11_burial_sampling.md) with sign
reversals for 14/71 and 15/71 original groups. The direction of opening
remains unresolved. Supplied-structure fractions are not populations.
Praxis retains occurrence links, sampling, exclusions and the review.
The [capped multi-frame case](2026-12-14_terminal_caps.md) still needs
separate consumer verification.

## Next experimental question

For [BindingMT #67](https://git.uibcdf.org/MolI/bindingmt/issues/67),
ask whether a common MM/GBSA protocol preserves the direction of the
resolved experimental differences in the [five-ligand L99A series](../validation/data/free_energy_lysozyme_2026-12-02/README.md#affinity-series-anchored-at-181l)
and whether the result changes relative to a single-frame estimate.
Keep 181L as the reference, use 187L, 188L, 1NHB and 186L on the same
construct, and leave the xylene ordering unresolved. Count each assay
once. Keep the 4W52–4W54 construct separate.

Before comparing any new estimates, register preparation and state maps,
independent replicate identities, the 302 K equilibrium sampling protocol,
frame selection, exclusions, uncertainty estimates and comparison rule
under the [implementation plan](../binding_free_energy_implementation_plan.md#3-qualify-the-first-delivery).
The four minimization frames test numerical reproducibility only.
This is the next study design, with no affinity result or new sampling yet.
