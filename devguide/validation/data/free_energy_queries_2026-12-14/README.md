# Paired MM/GBSA energy queries on OpenMM Reference

[BindingMT #67](https://git.uibcdf.org/MolI/bindingmt/issues/67) ·
[Study and decisions](../../../mm_gbsa_openmm_study.md) ·
[Producer](compare_queries.py) · [Data locations](../../../shared_development_data.md)

On 2026-12-14 we timed two ways to read identical potential energies
through [MolSysMT #692](https://git.uibcdf.org/MolI/molsysmt/issues/692).
This measures one part of an existing estimator. It introduced no new
binding measurements or changes to the runtime.

## Prescription and outcome

Use the [matched dry AMBER triplet](../free_energy_lysozyme_positive_2026-12-02/positive.zip)
and [archived relaxation](../free_energy_lysozyme_relaxation_2026-12-02/relaxation.zip).
The producer verifies the two ZIP digests, reuses the candidate's
internal admission path including both inheritance checks, and loads
the requested state-0 frames in order 3, 0, 2, 1. One persistent context
per role processes all four frames before moving to the next role.
The complex and receptor have five force groups each. The ligand has six,
including a CustomNonbondedForce. The provider's `gbsa_group` identifies
the single solvation term independently of the force order.

* Decomposed follows the current estimator's energy queries. MolSysMT
  reads the complete potential and each force, then BindingMT independently
  queries the potential again. This costs 7, 7 and 8 energy states per frame.
* Grouped requests all mechanical groups together, then the GBSA group,
  then all forces independently. This costs 3, 3 and 3 states per frame.
  Both routes require a complete disjoint partition and check closure
  at absolute tolerance 1e-8 kJ/mol or relative tolerance 1e-12.

After one warm-up of each route on frame 3 per role, alternate which
route runs first by frame and reverse it on the second measurement at
that position. Each pass below sums one observation per role and frame.
The timer covers the queries, conversion to kJ/mol and term assembly.
It excludes model preparation, contexts, coordinate reads and writes,
subtraction across roles, serialization and sampling.

| Route | Pass 1 (s) | Pass 2 (s) | Mean (s) | Max role error (kJ/mol) | Max signed error (kJ/mol) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Decomposed | 22.07665 | 22.03696 | 22.05680 | 0 | 0 |
| Grouped | 14.72387 | 14.56487 | 14.64437 | 1.78 × 10⁻¹⁵ | 0 |

All 48 timed rows completed. Each pass per route checks 36 role values
and 12 complex − receptor − ligand values against `reference-frames.json`
at 1e-6 kJ/mol absolute tolerance. The measured time fell by 33.6%
(1.51× throughput). Rounding changed one or more raw terms. Preserve
the archived evaluation path for exact reproduction. Two repetitions on
one system give no population or GPU speed estimate.

## Replay and custody

Use the Python 3.14.10 `MolI_dev@3.14` environment with the
[verified candidate wheel](../../../checkpoints/2026-12-14_candidate_review.md#evidence-and-custody)
from BindingMT `7aecab7dabee6dd1477d1bb967d257a500930a68` unpacked
ahead of editables (wheel SHA-256
`c65a14f584ff21a6c6e235262c784f732925bbbbaba7d50f92d47cf0c67d0da8`).
MolSysMT `75bbb6a46ec2107912eb43dfd5981ac9fbf63b3e` and its generated
metadata precede that wheel on PYTHONPATH. The local MolSysMT native
extension SHA-256 was
`0a0d24ae5f1c15c47eae91b22a089ff2f2f5f25a66762825437786f6e3e4a78a`.
Its original build revision is unverified. OpenMM reported
`8.6.1.dev-b399af4`. Environment metadata included NumPy 2.5.5, Pint
0.25.3 and PyUnitWizard 0.29.5+5.g4b68ca4. The probe used default units.

On Ixtlilton, CPU 13 on an Intel Xeon E5-2630 v4, nice 10, one worker
per library, the guard saw 49,749,680 KiB minimum available memory
against a 16 GiB reserve. The complete probe took 90.42 s. Peak RSS was
unmeasured. No seed, GPU, network service or dynamics was involved.
Run under the local resource policy from the repository root using
a fresh destination and the matched imports above.

```bash
python -B -P devguide/validation/data/free_energy_queries_2026-12-14/compare_queries.py "$scratch/queries.json"
```

The output holds the individual timings, order, energies, versions and
force inventory. The following command verifies the preserved receipt
without running OpenMM. The guard and source setup in the directory
record the original host paths and limits. Copy those scripts to
disposable scratch if recreating the environment. Never execute setup
in the retained directory.

```bash
cd /fast_data_2/MolI/bindingmt/local_data/mmgbsa-queries-20261214
printf '%s  SHA256SUMS\n' 309a2fba29eb46fdae561cc5b6f6ff22f73170a6b0cbbfe701626f5569e8122a | sha256sum -c -
sha256sum -c SHA256SUMS
cat timing.log
```

The producer SHA-256 was
`f71d4d3b228794cfcbb2d113ffe358ea529ee80628af486383acb7567b7f85fc`.
BindingMT maintains the receipt under the shared data policy. Revisit
at the first production query change. No CI or installed-distribution
qualification is claimed by this probe.

## Local verification

The two source modules `tests/test_mm_gbsa.py` and
`tests/test_reporting_protocol.py` passed together on the pinned
provider (38 tests with `pytest --receptor=llm -p no:cacheprovider`).
A separate read of the preserved rows reproduced both timing sums,
the signed comparisons and the four archived MM, polar GB, ACE, GBSA
and total differences. The five experimental rows and contrasts were
checked against the [assay register](../free_energy_lysozyme_2026-12-02/assays.json).
