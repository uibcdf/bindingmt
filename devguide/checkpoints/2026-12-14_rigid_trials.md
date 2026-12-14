# Supplied 1MO0 trials for TIMs

[BindingMT #115](https://git.uibcdf.org/MolI/bindingmt/issues/115)
provides [screening and replay](../archive/rigid_body_trials.md)
for [Praxis #20](https://git.uibcdf.org/MolI/praxis/issues/20).
The [local refinement checks](2026-12-11_rigid_body.md) and their contact
retention requirement remain separate.

## Offline replay

Use the TIMs-owned archive `devguide/evidence/controles_homodimeros_2026-12-14.tar.gz`
with SHA-256 `941fc40019b51a6c2cd7504d309a0d4ec9c6550a0aff96a21a9ee2d68153ee71`.
The [script](../validation/data/template_complex_tims_2026-12-11/replay_rigid_trials.py)
checks the digest and reads only `./run/<accession>/1MO0.h5msm` in scratch.
Use Python assertions and run one accession at a time.

```bash
script=devguide/validation/data/template_complex_tims_2026-12-11/replay_rigid_trials.py
archive="$HOME/repos@Projects/TIMs/devguide/evidence/controles_homodimeros_2026-12-14.tar.gz"
for accession in P04789 P52270 P60174
do
    python "$script" "$archive" "$accession"
done
```

Use `--output` with a new scratch path to inspect the complete JSON.
The explicit fixed chain is A and the mobile chain is B. The input has
no H, D or T atoms. MolSysMT supplies the center of the unique atoms
in initial interchain contacts at 5 Å and the vector AB from the center
of A to the center of B. Each trial starts from the original structure.
The short heavy atom cutoff is 1.8 Å.

Each series uses 26 of the 2,100 TIMs grid points and two extra controls.
It includes the complete +40° sweep about AB with 21 offsets from 0 to
1 nm in 0.05 nm steps. Five more trials use X −10°, Y +25°, Z −75°,
AB −120° and X +180° at offsets 0, 0.20, 0.45, 0 and 1 nm along AB.
The two controls are the unchanged pose and separation by 10 nm along AB.
The script uses batches of four and a 20,000,000 pair limit across each batch.

## Observations

| Accession | Original residue pairs | Original short atom pairs | Trials with short pairs | Trials with zero contacts |
| --- | ---: | ---: | ---: | ---: |
| P04789 | 121 | 0 | 17 | 1 |
| P52270 | 131 | 0 | 19 | 1 |
| P60174 | 123 | 0 | 17 | 1 |

All 84 residue pair lists and short atom counts agreed with individual
MolSysMT operations. The 10 nm control removed every contact in each case.
After JSON round-trip the script replays the identity, the +40° trial at
0.40 nm and the complete separation by ID on each protein. P52270 at
+40° and 0.15 nm yielded 158 residue contacts and 92 short atom pairs.
At 0.75 nm the same rotation yielded 36 contacts and zero short pairs.
Neither observation establishes a correct orientation.

## Checks and next action

A focused unit regression reproduced a replay rejection when moving from
pm to nm due to rounding of the mobile centroid and coordinates. The
operation now evaluates those steps in nm and restores the session policy.
The P52270 reproduction then passed. The focused source selection passed
144 tests including the legacy sampler, trial limits, contact equality,
mixed batches, the unit change and altered replay records.

```bash
python -m pytest --receptor=llm -p no:cacheprovider tests/test_rigid_body.py tests/test_template_complex.py tests/test_interface_same_axis.py tests/test_interface_reference.py tests/test_argument_contracts.py tests/test_public_exceptions.py tests/test_reporting_protocol.py
```

## Committed source verification

The replay and 144 tests passed on clean checkouts of
[BindingMT 833d7e80](https://git.uibcdf.org/MolI/bindingmt/commit/833d7e8020cdabe716010c063ad8c7bc1113debd)
and [MolSysMT c4c0c08b9](https://git.uibcdf.org/MolI/molsysmt/commit/c4c0c08b927ba7a3b25afa3a0cf6781e3cb47a05).
The local Python 3.14.10 interpreter in `MolI_dev@3.14` on Ixtlilton
used temporary versioningit stamps and setuptools editable metadata
`0.4.0+83.g833d7e80` and `0.24.0+131.gc4c0c08b9`. Source and module
versions agreed. The reused MolSysMT native binary had SHA-256
`0a0d24ae5f1c15c47eae91b22a089ff2f2f5f25a66762825437786f6e3e4a78a`.
That checksum identifies the file, without attesting its build origin.
Runs used one logical CPU at nice 10 with one worker per native library,
a monitored 13 GiB reserve and the default nm and ps policy except
for focused unit tests. The ordinary editable environment was left
unchanged.

The 84 trial records matched the preliminary run. The report checksums
below are the `content_sha256` fields on the clean stack and depend on
software versions. The replay regenerates the reports in scratch.

| Accession | Original H5MSM SHA-256 | Report content SHA-256 |
| --- | --- | --- |
| P04789 | `f2cbeb8f62f5d6e8162af6c2ef1c2452d8f2a3dc4e101d5bbef2071d7ce92677` | `c9e82fa792f604998b7468ccf3e021602cdd1e995ca1cf5c454d3709b0dae14c` |
| P52270 | `dba3454ac91f3ee2a73c73599979331028bfd55eded45abdaa58d2314a23a4ae` | `6f9e8bc64a1a7b6cb6e6a1b4e0828025ee8f2638a7f652a0bf6e8bfd969f6747` |
| P60174 | `c44137a33058db0c39d6e02bf14143a0413313130e5d21116b785a60db61a75e` | `b86e184b63b3d08fe9e142fdb94303c7379ca914ae852f167f6981d464056a93` |

## TIMs reception

TIMs confirmed a separate local check with the same BindingMT revision
and [MolSysMT d3d93e8b7](https://git.uibcdf.org/MolI/molsysmt/commit/d3d93e8b7997248185f028e7ff62a4a43a06e073).
They saved and reopened three reports. Both counts matched in all 24
trials across identity, separation, collision and five orientations per
protein. The 15 orientation pair lists agreed, and replay recovered
the exact coordinates for all 15 orientations and the three identities.

TIMs published the [receipt for #115](https://git.uibcdf.org/MolI/bindingmt/issues/115)
on 2026-12-14. The local TIMs archive on Ixtlilton is
`$HOME/repos@Projects/TIMs/devguide/evidence/alternativas_controles_2026-12-14.tar.gz`,
SHA-256 `c0d9cf1a16cd9542ee6269fd48ade1e432bda47c3073648a3eb512ffdc645801`.
BindingMT verified that digest and all 927 member checksums in
`SHA256SUMS`. The archive includes `LEEME.md`, `fuentes.sha256`,
`scripts/recibir_barrido_2026_12_14.py`, `recepcion.txt` and three
`bindingmt/<accession>.json` reports. Use the original 1MO0 H5MSM
files from the first archive above. Match their SHA-256 to each report's
`source_id` before replaying the eight trial IDs in order.

On Linux with Python 3.14.10, BindingMT `26f7809a` (same runtime as
`833d7e80`) and [MolSysMT fb7d472e2](https://git.uibcdf.org/MolI/molsysmt/commit/fb7d472e212fb25b6509a9177b400d9035b0aebe),
BindingMT independently replayed the 24 archived IDs. All output geometry
digests passed. Direct MolSysMT contact queries on the reconstructed
systems reproduced every ordered residue pair list, residue count and
short heavy atom count. The deliberately clashing rows retained 1,622,
1,743 and 1,583 short pairs in accession order. Each separated row
retained zero contacts. The JSON software strings still reflect the
[stale editable stamps](2026-12-11_audit.md#check-the-actual-sources).
Use the producer revisions recorded in the issue and the source digests
above to identify this evidence.

The [Praxis #20 orientation study](https://git.uibcdf.org/MolI/praxis/issues/20)
used public MolSysMT operations for its full experimental sweeps before
this API was available. Its 30 minimized replicas form a separate study.
Of the 24 replicas discordant with the reference in both assignments,
18 had zero interchain heavy atom overlaps at 0.04 nm. Praxis retained
`needs_review`. Keep contact identities and orientation alongside the
counts. This result sets no universal admission threshold.

The BindingMT request is resolved. TIMs retains the archives and Praxis
owns scientific review. No complete suite, remote CI or release gate ran.
