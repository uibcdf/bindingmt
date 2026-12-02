# 0.4.0 panel preparation checkpoint

[BindingMT #8](https://git.uibcdf.org/MolI/bindingmt/issues/8) owns the
[0.4.0 qualification plan](scientific_panel_plan_0.4.0.md).
The two assembly and chemistry checks use fresh derivatives from the
archived sources. See the [execution receipt](data/panel_0.4.0/checkpoint_2026-11-30.json)
for exact source, producer, artifact and resource identities.

## Observed references

The imported MolSysMT checkout was `cf88578e1243bef72d46e4ab0e3043994dbd8437`,
a descendant of the [#667 occupancy fix](https://git.uibcdf.org/MolI/molsysmt/issues/667).
The loaded native extension SHA-256 was
`c567789636c5b9d38baf445a05eeb6f41a26575ba26995331efcce001e610ed4`.

| Assembly 1, structure 0 | Occupancy checked atom by atom | Selected target |
| --- | --- | --- |
| 1HSG | All 1,686 values passed through one operator and H5MSM 1.0 readback. | Group 198, MK1 author group 902, 45 heavy atoms. |
| 1STP | All 4,004 values matched the 1,001 source values in each of four ordered operator blocks after readback. The source has 71 non-unit values and a minimum of 0.42. | Group 121, BTN author group 300, 16 heavy atoms. Other BTN groups 327, 533 and 739 remain in the observed reference. |

The [assembly producer](data/panel_0.4.0/recover_assembly.py) verifies labels
and operator-transformed coordinates for every atom. It checks exact
coordinates and occupancies across the serialization boundary, with the
operator comparison at an absolute tolerance of `1e-12 nm`.
The observed assemblies preserve all their waters.

## Models and preparation

The [model producer](data/panel_0.4.0/apply_models.py) regenerated two 1HSG
and four 1STP terminal `OXT` atoms. Each is bonded to the mapped observed
terminal carbon, with an absent source index for the new oxygen. Strict
completion refused the missing new-atom attributes. Under intersection,
MolSysMT reported dropping `b_factor` and `occupancy` on the derived receptor.
The exact original coordinates and the observed assembly records survive.

All six archived peptide templates and both ligand hypotheses were applied
after explicit map and graph assessment. Retained coordinates, labels,
out-of-scope chemical assignments and the native history passed the
correspondence and H5MSM checks. Case chemistry remains a declared model
hypothesis. The source model digests and application reports are in the
receipt.

The whole receptor H-placement attempts refused `incomplete_connectivity`
after the selected-chain transfers. MolSysMT independently certified each
isolated chain through its complete template application. Merging those
components retained their original labels, coordinates, graph and chemical
field values. A second whole-receptor placement attempt refused because
fixed-state placement requires a single isolated connected component.
The [preparation producer](data/panel_0.4.0/prepare_inputs.py) therefore
places declared H per chemically complete connected chain and merges those
generated structures in verified order. It retains the native reports for
the mapped component route and the raw logs preserve the original refusals.

Two combined 1STP attempts reached the two-minute local cell limit with
memory headroom. Using the detached post-terminal carriers for the separate
template applications reduced repeated preparation histories. The verified
receptor assembly retained the same coordinates, labels, bond pairs and
chemical field values, and the 1STP preparation completed. The first
registration also detected an intervening change in the shared MolSysMT
checkout. Both cases were replayed against a private detached checkout
of the observed source revision and its matching native extension.

Both ligand arms share the same expanded fixed-state coordinates and
chemical field values. The flexible arm selects the provider's complete
`conjugation_restricted` set of eligible bonds. It records their observed
atom pairs and verifies the actual written PDBQT branches on readback.
The two receptors and four ligands retain all original heavy atoms.
Ligand generation explicitly drops `b_factor` and `occupancy` from the
expanded working copies. The strict receptor H stage reports no additional
structural-attribute loss. PDBQT readback agrees with the full-precision
native axes within `5.0001e-5 nm` for coordinates and `0.00050001 e`
for partial charges. The BindingMT charge audit is consistent for all
exports. Scientific readiness beyond the declared workflow remains open.

| Case | Receptor H added | Receptor PDBQT atoms | Ligand H added | Ligand PDBQT atoms per arm | Active bonds in flexible arm |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1HSG/MK1 | 1,613 | 1,849 | 47 | 49 | 12 |
| 1STP/BTN | 3,368 | 4,460 | 15 | 18 | 5 |

## Search domain review

The two boxes derive from their mapped observed heavy-atom bounds with a
fixed 8 Å padding on every side. The 1HSG X dimension reaches 30.854 Å.
Its full box is 30.854 × 26.214 × 24.635 Å, about 19,925 Å³.
The 1STP box is 22.545 × 22.004 × 23.519 Å. Keep the original bounds
and apply the registered 600 s limit to the first eligible 1HSG row.
Update subsequent timing estimates from measured rows.

## Registered execution and replay controls

Vina 1.2.7 accepted the exact receptor and ligand PDBQT inputs for all four
arms during native input parsing. The
[immutable registration](data/panel_0.4.0/registration_2026-11-30.json)
binds those files, the native extension and linked libraries, both boxes,
the producer, the protocol and 24 ordered eligible rows. All 24 rows
were unattempted at registration. The same bytes are registered across seeds and effort
levels within each arm.

The [row producer and evaluator](data/panel_0.4.0/registered_search.py) verify
that a reconstructed prepared problem reproduces the registered PDBQT bytes
before dispatch. The evaluator first audits saved capture integrity and uses
the native export and pose axes to construct the mapped heavy-atom
comparison. Two synthetic controls on the registered flexible-arm axes
reproduced a first-pose miss at 2.001 Å and a later recovery at 0 Å.
The separate empty-result controls reported zero poses, and the capture
mismatch controls refused substitution. The synthetic controls recorded zero
panel searches.

Local molecular work ran serially on Ixtlilton, logical CPU 6, nice 10,
one worker and a monitored 13 GiB memory reserve. The
[execution receipt](data/panel_0.4.0/checkpoint_2026-11-30.json) binds accepted
outputs, diagnostics and interrupted attempts within
`.molsyssuite/bindingmt-panel-040.xVerSV/`. The isolated MolSysMT checkout and
pinned Vina environment are retained there or referenced by absolute path
from the registration. The derived files remain in local checkout storage.
Relocation and long-term custody are part of the scientific closeout.

The row 0 dry check reconstructed the prepared inputs from the registered
H5MSM files, reproduced both PDBQT byte strings and validated the restored
`VinaProtocol`. The focused native export, mapped-pose, redocking and
reporting selection passed 188 tests under the pinned provider. Its first
collection attempted to import Vina before the optional module path was
supplied. The corrected selection supplied the registered Vina distribution.
Ruff, developer-guide indexes and shared resource validation also passed.
This increment carries local evidence. Remote CI is skipped for the source
checkpoint and the full release suite remains a later gate.

Start each search in an operator-confirmed heavy-work turn with enough
time for the 600 s row and artifact verification. Use the registered interpreter and isolated MolSysMT
source on `PYTHONPATH`, with the Vina shared-library paths in the registration.
The `execute` subcommand takes the frozen registration, zero-based row
index and a fresh result directory. The `evaluate` subcommand reopens a
retained result. Keep the untouched result and the separate evaluation.
Study relocation and matrix interpretation start from actual saved rows.
[Ixtlilton scheduling procedure](https://git.uibcdf.org/MolI/MolI-Infraestructura/src/branch/main/operations/ixtlilton-local-ci.md#interim-manual-work-on-ixtlilton).

## First registered search and relocated readback

The first row completed on 2026-11-30 in the operator-approved window
21:58:17 to 22:13:17 (UTC−06:00). BindingMT source
`95e2e73abf7061b235a574e6bb16abc9f9080b09`, MolSysMT source
`cf88578e1243bef72d46e4ab0e3043994dbd8437` and Vina 1.2.7 matched the
registered runtime tree, providers and binaries. The receipt preserves
the separate editable version strings reported by the runtime.
[Execution receipt and current ledger](data/panel_0.4.0/execution_row_000_2026-11-30.json).

| Row | Returned and evaluated | First and minimum positional RMSD | Recovered at ≤2 Å |
| --- | ---: | ---: | --- |
| 0 · 1HSG/MK1 rigid · seed 7 · exhaustiveness 1 | 1 | 10.649651396485552 Å | No at position 1, within the top five, or anywhere in the returned set |

The sole pose scored −11.653 kcal/mol on the Vina scale. Its RMSD used
45 mapped observed heavy atoms in the original receptor frame with
alignment and symmetry correction disabled. The row records observed
nonrecovery. Sampling, preparation, scoring and output filtering remain
undistinguished by this one returned pose. The ledger accounts for all
24 eligible rows, with one attempted, completed and evaluated.

The saved-result audit returned `consistent`. The capture contains the
registered receptor and ligand byte strings, and the MolSysMT native pose
reader verified the written ligand axis. A separate packing process saved
the canonical JSON and its mapped complex in H5BDM. The first packing attempt
used the wrong receptor accessor and stopped before producing a carrier.
The corrected route used the prepared receptor supplied in the original
problem. When composing the two native participants, MolSysMT reported
discarding the separate partial-charge and atom-type assignment reports
from the combined carrier. The registered inputs retain their original
assignments and the saved result retains its exact capture. A fresh
process verified pose `pose_1` in frame 0, recovered the original result
bytes and reproduced the evaluation byte for byte from a relocated copy.
[Snapshot producer and reader](data/panel_0.4.0/verify_saved_row.py).

Vina's search took 3.57 s, the BindingMT call took 6.97 s and the bounded
row workflow took 19.80 s. The search unit used logical CPU 6, one native
worker, nice 10 and a 16 GiB monitored host memory reserve. It reached
927.8 MiB peak cgroup memory with zero swap and no memory events. The
search unit was collected and the turn released at 22:02:29 (UTC−06:00)
after verifying the snapshot. The canonical result, logs, H5MSM and
relocated H5BDM are in local checkout storage under
`.molsyssuite/bindingmt-panel-040.xVerSV/row-000-turn-20261130T215817/`.
The receipt records their individual hashes. Durable custody beyond this
checkout remains part of the panel closeout.

The focused reporting and H5BDM tests passed 13 checks. Ruff, the developer
guide indexes and shared source resource validation passed. This increment
records local execution evidence with remote CI skipped.

The registered successor was **row 1, 1HSG/MK1 rigid, seed 7,
exhaustiveness 8**. Its preflight and execution follow below.

### Row 1 preflight — 2026-12-01

The registered runtime and Vina extension, its eight linked libraries,
the provider composition and all 17 retained row 0 files match the
recorded digests. Reconstructing the rigid row 1 problem reproduced both
registered PDBQT inputs byte for byte and passed protocol validation.
The check took 13.274 s on logical CPU 6 with one worker and a monitored
13 GiB available-memory reserve. Zero docking calls were dispatched.
[Preflight receipt](data/panel_0.4.0/preflight_row_001_2026-12-01.json).

At preflight, row 1 was unattempted and one of 24 planned rows was complete.

## Second registered search and relocated readback — 2026-12-01

Row 1 executed once during the operator-confirmed window 11:56:19 to
12:11:19 UTC−06:00. It used the registered 1HSG/MK1 rigid inputs, seed 7,
Vina 1.2.7 and exhaustiveness 8. The captured receptor and ligand hashes
match those of row 0. Both returned poses were evaluated over the same
45 mapped observed heavy atoms with positional RMSD in the original
receptor frame.
[Execution receipt](data/panel_0.4.0/execution_row_001_2026-12-01.json).

| Pose | Positional RMSD (Å) | Vina score (kcal/mol) | Recovered at ≤2 Å |
| --- | ---: | ---: | --- |
| `pose_1` | 0.17134766477026245 | −19.650 | Yes |
| `pose_2` | 10.999686224817708 | −17.304 | No |

The returned set contains a recovery at native rank 1 and within the
first five available ranks. For this registered rigid arm and seed, row 0
at exhaustiveness 1 had one evaluated pose at 10.649651396485552 Å. These
two measurements form the first matched effort pair in the panel.

The saved-input audit returned `consistent`. The two structures were
bound to `pose_1` and `pose_2` in frames 0 and 1 and local chemical state 0.
An independent process opened the relocated H5BDM and reproduced the
saved result and evaluation byte for byte. The merged complex omitted
the separate `partial_charge_assignment` and `atom_type_assignment`
reports during concatenation. The original prepared inputs preserve
those reports, and the result preserves the exact submitted bytes.

Vina reported 31.92 s for its search, the BindingMT call took 35.39 s,
and the bounded row workflow took 49.62 s. The search unit's peak was
1,047.5 MiB with zero swap and no memory events. The packing and readback
service finished in 24.93 s. Both units were collected before the turn
release at 11:59:24 UTC−06:00. Eleven focused reporting and H5BDM tests,
Ruff, the developer-guide indexes and the shared source resource check
passed locally. Remote CI was skipped. The artifacts are retained under
`.molsyssuite/bindingmt-panel-040.xVerSV/row-001-turn-20261201T115619/`.

At this checkpoint the ledger had **2 of 24** completed rows and three
returned poses. The registered successor was row 2, the first seed-42 row.

## Seed 42 matched effort pair — 2026-12-01

Rows 2 and 3 completed sequentially in the operator-confirmed window
12:05:40 to 12:30:40 UTC−06:00. They used the registered 1HSG/MK1 rigid
case and seed 42. The receptor and ligand PDBQT bytes and the 45-atom
evaluation domain were the same as for the seed-7 pair. Each search was
attempted once with Vina 1.2.7.
[Execution and readback receipt](data/panel_0.4.0/execution_rows_002_003_2026-12-01.json).

| Row | Exhaustiveness | Returned and evaluated | Rank-1 positional RMSD (Å) | Recovered at ≤2 Å | Native search (s) |
| --- | ---: | ---: | ---: | --- | ---: |
| 2 | 1 | 1 | 10.646258848377991 | No | 3.82 |
| 3 | 8 | 2 | 0.20731377185319838 | Yes | 30.66 |

The second pose in row 3 was at 11.000191244802167 Å. The two completed
seeds each had a rank-1 recovery at exhaustiveness 8 and a miss at
exhaustiveness 1, within this registered case and arm. The positional
comparison uses the original receptor frame without alignment or symmetry
correction. The receipt preserves each pose and its original Vina score.

Both saved-result audits returned `consistent`. The two relocated H5BDMs
reproduced the original results and evaluations byte for byte. The
readbacks verified one pose binding for row 2 and two for row 3. The merged
molecular carriers omitted the separate charge and atom-type assignment
reports. The frozen original inputs retain them.

The search workflows took 22.30 s and 48.11 s. Their unit memory peaks
were 927.7 MiB and 928.9 MiB, with zero swap. Both archives were packed
and replayed in separate processes. All four units were collected before
turn release at 12:09:45 UTC−06:00. The receipt lists the local custody
paths and SHA-256 digests. This increment carries local qualification only.

At this checkpoint the panel had **4 of 24** completed rows and six
returned poses. The registered successor was row 4, the first seed-2026 row.

## Completed 1HSG rigid arm — 2026-12-01

Rows 4 and 5 completed the rigid 1HSG/MK1 arm with the frozen inputs and
seed 2026. The reserved window ran from 14:46:39 to 15:11:39 UTC−06:00.
Both rows used Vina 1.2.7 and the unchanged 45-heavy-atom positional RMSD
criterion in the original receptor frame.
[Execution receipt and rigid-arm summary](data/panel_0.4.0/execution_rows_004_005_2026-12-01.json).

| Row | Exhaustiveness | Returned and evaluated | Rank-1 positional RMSD (Å) | Recovered at ≤2 Å | Native search (s) |
| --- | ---: | ---: | ---: | --- | ---: |
| 4 | 1 | 1 | 0.20071881935793787 | Yes | 2.82 |
| 5 | 8 | 2 | 0.2065303313747828 | Yes | 30.59 |

The second pose in row 5 was at 10.99937094160894 Å. Across the three
registered seeds of the rigid arm, rank-1 recovery was 1 of 3 at
exhaustiveness 1 and 3 of 3 at exhaustiveness 8. Seed 2026 recovered at
both settings. These are results for this case, chemical model and arm.

Both archived results passed the saved-input audit. Independent readback
from each relocated H5BDM reproduced the original result and evaluation
bytes and checked all three pose bindings. The combined carriers omitted
the separate charge and atom-type assignment reports during merge. The
original prepared inputs retain those reports.

The row workflows took 18.79 s and 46.34 s. The four search and archive
units were collected before the turn release at 14:49:16 UTC−06:00. The
ledger has **6 of 24** eligible rows completed and evaluated, with nine
returned poses. The next eligible row is **6, 1HSG/MK1 with declared
torsions, seed 7, exhaustiveness 1**. The dry preflight for rows 6 and 7
reproduced the registered receptor and cut ligand PDBQT bytes and verified
the 12 declared cuts and the 45-atom observed correspondence. It made zero
new engine attempts. Resume in a confirmed turn under the same registration.

## First 1HSG declared-torsion pair — 2026-12-01

Rows 6 and 7 used the registered 1HSG/MK1 ligand model with 12 declared
torsion cuts, seed 7 and the receptor and box from the rigid arm. Each row
executed once with Vina 1.2.7. Positional RMSD uses the same 45 observed
heavy atoms, the original receptor frame and the inclusive 2 Å threshold.
[Execution receipt and comparison](data/panel_0.4.0/execution_rows_006_007_2026-12-01.json).

| Row | Exhaustiveness | Returned and evaluated | Rank-1 RMSD (Å) | Minimum RMSD (Å) | Recovered at ≤2 Å | Native search (s) |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| 6 | 1 | 6 | 10.323900351449867 | 8.37198599165362 | No | 37.23 |
| 7 | 8 | 9 | 0.452847435677845 | 0.452847435677845 | Yes, rank 1 | 307.57 |

At the same seed, the rigid arm's rank-1 RMSDs were 10.649651396485552 Å
and 0.17134766477026245 Å, respectively. For both search spaces, the lower
effort yielded an evaluated nonrecovery and the higher effort yielded a
rank-1 recovery. The first recovered pose was closer to the reference in
the rigid arm for this seed. Molecular plausibility and the other two
declared-torsion seeds remain unassessed in this increment.

Both saved-input audits returned `consistent`. Independent reads of the
relocated H5BDMs reproduced the original result and evaluation bytes and
verified 15 pose-to-frame bindings. The combined carriers omitted the
separate charge and atom-type assignment reports during concatenation.
The frozen prepared inputs retain both reports. All 18 canonical results,
evaluations and relocated archive files from the six earlier rows matched
their recorded SHA-256 digests. The receipt identifies the local archive
paths and digests. Shared custody remains part of the panel closeout.

The confirmed Ixtlilton window ran from 16:24:37 to 16:49:37 UTC−06:00.
BindingMT waited for the active job to finish before launching row 6.
The two bounded row workflows took 53.88 s and 323.95 s with one logical
CPU and one native worker. Peak unit memory was under 930 MiB, with zero
swap and no memory-limit events in either search. All four owned units
were collected before the turn release at 16:33:21 UTC−06:00.

The ledger now has **8 of 24** rows completed and evaluated, with 24
returned poses. Resume with **row 8, 1HSG/MK1 with declared torsions,
seed 42, exhaustiveness 1**, followed by row 9 at exhaustiveness 8 in a
confirmed turn. Ruff lint and format, the developer-guide indexes, the two
reporting tests and the local validation of 79 runtime paths and 709
installed-test files passed. Remote CI is skipped for this source checkpoint.

## Seed 42 1HSG declared-torsion pair — 2026-12-01

Rows 8 and 9 applied the same frozen 1HSG/MK1 preparation with 12 declared
torsion cuts, now with seed 42. The dry preflight reproduced both PDBQT
inputs and checked the 45-atom map with zero engine attempts. Each
registered row then ran once with Vina 1.2.7. Evaluation used positional
RMSD over those 45 observed heavy atoms in the original receptor frame.
[Execution receipt and comparison](data/panel_0.4.0/execution_rows_008_009_2026-12-01.json).

| Row | Exhaustiveness | Returned and evaluated | Rank-1 RMSD (Å) | Recovered at ≤2 Å | Native search (s) |
| --- | ---: | ---: | ---: | --- | ---: |
| 8 | 1 | 4 | 0.7799522350047395 | Yes, rank 1 | 44.67 |
| 9 | 8 | 9 | 0.4140225168326529 | Yes, rank 1 | 330.88 |

For seed 42, the rigid arm's rank-1 RMSDs were 10.646258848377991 Å and
0.20731377185319838 Å at exhaustiveness 1 and 8, respectively. The
declared-torsion arm recovered at both efforts for this seed. Across
the first two seeds in that arm, rank-1 recovery is 1 of 2 at
exhaustiveness 1 and 2 of 2 at exhaustiveness 8. Seed 2026 and
molecular plausibility checks remain pending for this arm.

Both saved-input audits returned `consistent`. Independent reads of the
relocated H5BDMs reproduced the original result and evaluation bytes
and checked all 13 pose-to-frame bindings. MolSysMT omitted the separate
charge and atom-type assignment reports when composing the complex.
The frozen inputs retain them. All 24 canonical results, evaluations
and relocated archives for the eight preceding rows matched their
recorded checksums. This receipt includes the local archive paths
and digests. Shared custody remains part of panel closeout.

The confirmed Ixtlilton window ran from 17:08:46 to 17:33:46 UTC−06:00.
The bounded row workflows took 61.64 s and 346.77 s on one logical CPU
with one native worker. Peak search unit memory was under 930 MiB with
zero swap and no memory-limit events. The four owned units had been
collected when the turn was released at 17:19:56 UTC−06:00.

The ledger now has **10 of 24** rows completed and evaluated, with 37
returned poses. Resume with **row 10, 1HSG/MK1 with declared torsions,
seed 2026, exhaustiveness 1**, followed by row 11 at exhaustiveness 8
in a confirmed turn. Those rows complete the 1HSG case. Ruff lint and
format, the developer-guide indexes, the two reporting tests and local
validation of 79 runtime paths and 709 installed-test files passed.
Remote CI is skipped for this source checkpoint.

## Completed 1HSG case — 2026-12-01

Rows 10 and 11 completed the declared-torsion arm for 1HSG/MK1 with seed
2026. The dry check reproduced both registered PDBQT files and verified
the 12 declared torsion cuts and the 45 observed heavy atoms. Each row
ran once with Vina 1.2.7. The evaluation uses positional RMSD in the
original receptor frame and the registered inclusive 2 Å threshold.
[Execution receipt and 1HSG summary](data/panel_0.4.0/execution_rows_010_011_2026-12-01.json).

| Row | Exhaustiveness | Returned and evaluated | Rank-1 RMSD (Å) | Recovered at ≤2 Å | Native search (s) |
| --- | ---: | ---: | ---: | --- | ---: |
| 10 | 1 | 4 | 4.755310995788463 | No | 42.85 |
| 11 | 8 | 9 | 0.4203702336433126 | Yes, rank 1 | 335.09 |

For seed 2026, the corresponding rigid first poses were
0.20071881935793787 Å and 0.2065303313747828 Å. All six matched pairs between
arms are evaluable. The three registered seeds give the following
first-pose recovery counts. The top-five and any-returned counts coincide
with the first-pose counts in each group.

| 1HSG/MK1 arm | Exhaustiveness 1 | Exhaustiveness 8 |
| --- | ---: | ---: |
| Rigid | 1/3 | 3/3 |
| Declared torsions | 1/3 | 3/3 |

At exhaustiveness 1, seed 7 missed in both arms, seed 42 recovered in the
declared-torsion arm, and seed 2026 recovered in the rigid arm. At
exhaustiveness 8 all six rows recovered in first position. These are
observations for the registered preparation and search spaces of 1HSG/MK1.
Molecular plausibility and the 1STP searches remain pending.

Both saved-input audits returned `consistent`. Independent reads of the
relocated H5BDMs reproduced the original results and evaluations
byte for byte and verified all 13 pose-to-frame bindings. The combined
carriers omitted the separate charge and atom-type assignment reports.
The original prepared inputs retain them. All 30 canonical results,
evaluations and relocated archives from the ten earlier rows matched
their recorded checksums. The receipt records local custody and digests.
Shared custody remains part of panel closeout.

The Ixtlilton turn was confirmed from 17:36:55 to 18:01:55 UTC−06:00.
The bounded row workflows took 58.89 s and 351.06 s on one logical CPU
with one native worker. Search unit memory peaks were under 930 MiB with
zero swap and no memory-limit events. The four owned units had been
collected at turn release, 17:45:59 UTC−06:00.

The ledger now has **12 of 24** rows completed and evaluated, with 50
returned poses. Resume with **row 12, 1STP/BTN rigid, seed 7,
exhaustiveness 1**, then row 13 at exhaustiveness 8 in a confirmed turn.
Ruff lint and format, the developer-guide indexes, the two reporting
tests and local validation of 79 runtime paths and 709 installed-test
files passed. Remote CI is skipped for this source checkpoint.

## First 1STP rigid pair — 2026-12-01

Rows 12 and 13 started the 1STP/BTN case with the registered receptor,
biotinate hypothesis, rigid ligand and seed 7. The dry check reproduced
the receptor and ligand PDBQT bytes, verified the ordered map of the 16
observed heavy atoms and made zero engine attempts. Each row ran once
with Vina 1.2.7 and used positional RMSD in the original receptor frame,
with the same inclusive 2 Å threshold as the 1HSG case.
[Execution receipt and first 1STP readbacks](data/panel_0.4.0/execution_rows_012_013_2026-12-01.json).

| Row | Exhaustiveness | Returned and evaluated | Rank-1 RMSD (Å) | Recovered at ≤2 Å | Native search (s) |
| --- | ---: | ---: | ---: | --- | ---: |
| 12 | 1 | 1 | 0.14706758650362067 | Yes, rank 1 | 0.86 |
| 13 | 8 | 1 | 0.22001306779371071 | Yes, rank 1 | 7.03 |

Both rows recovered the reference at their only returned pose. These
measurements apply to the rigid 1STP preparation and seed 7. The other
seeds, the declared-torsion arm and molecular plausibility remain pending.

Both saved-input audits returned `consistent`. Independent reads of the
relocated H5BDMs reproduced each result and evaluation byte for byte and
verified the ligand-to-frame bindings. MolSysMT omitted the separate
charge and atom-type assignment reports when composing the complexes.
The original prepared inputs retain both reports. All 36 canonical
results, evaluations and relocated archives for the twelve earlier
1HSG rows still matched their recorded checksums. The receipt records
the local 1STP archive paths and digests. Shared custody remains part of
panel closeout.

The Ixtlilton turn was confirmed from 17:48:40 to 18:13:40 UTC−06:00.
BindingMT waited for the active Sabueso workload to finish before its
dry check and searches. The bounded row workflows took 33.32 s and
39.08 s. Packing and re-reading each H5BDM took about 71 s in its own
unit. All ran serially on one logical CPU and one native worker with
zero swap and no search memory-limit events. The four owned units
had been collected when the turn was released at 17:54:19 UTC−06:00.

The ledger has **14 of 24** rows completed and evaluated, with 52
returned poses. Resume with **row 14, 1STP/BTN rigid, seed 42,
exhaustiveness 1**, followed by row 15 at exhaustiveness 8 in a
confirmed turn. Ruff lint and format, the developer-guide indexes,
the two reporting tests and local validation of 79 runtime paths
and 709 installed-test files passed. Remote CI is skipped for this
source checkpoint.

## 1STP rigid seed 42 at exhaustiveness 1 — 2026-12-01

Row 14 used the registered 1STP/BTN rigid inputs and seed 42 at
exhaustiveness 1. The dry control reproduced both PDBQT inputs and
verified the reference map of 16 observed heavy atoms. The row ran once
with Vina 1.2.7. All five returned poses had a positional RMSD above
2 Å in the original receptor frame. The first pose was the closest
at 8.404488034675284 Å.
[Execution and readback receipt](data/panel_0.4.0/execution_row_014_2026-12-01.json).

The native search took 0.81 s and the row workflow took 34.58 s.
The saved-input audit returned `consistent`. Independent reading
of the relocated H5BDM reproduced the result and evaluation bytes
and verified all five pose-to-frame bindings. The combined carrier
omitted the separate partial-charge and atom-type assignment reports.
The original prepared inputs retain them. All 42 canonical results,
evaluations and relocated archives for the preceding 14 rows still
matched their checksums. Shared custody remains part of panel closeout.

The Ixtlilton window was confirmed from 18:03:26 to 18:28:26 UTC−06:00.
The active PharmacophoreMT turn was released at 18:12:02 UTC−06:00.
BindingMT completed row 14 and its 78.90 s archive verification. The
remaining time was below the registered 720 s needed to start a row.
Row 15 stayed eligible and unattempted. Both owned units were collected
before the turn release at 18:17:05 UTC−06:00.

The ledger has **15 of 24** rows completed and evaluated, with 57
returned poses. Resume at **row 15, 1STP/BTN rigid, seed 42,
exhaustiveness 8** to complete the matched effort pair. Ruff lint and
format, the developer-guide indexes, the two reporting tests and local
validation of 79 runtime paths and 709 installed-test files passed.
Remote CI is skipped for this source checkpoint.

## Completed 1STP rigid seed-42 pair — 2026-12-01

Row 15 used the same frozen 1STP/BTN receptor and rigid ligand PDBQT,
reference, box and 16-heavy-atom correspondence as row 14. With seed 42
and exhaustiveness 8, Vina 1.2.7 returned one pose and recovered the
reference in first position at 0.16147852024340573 Å. At exhaustiveness
1, all five poses from row 14 exceeded 2 Å (minimum
8.404488034675284 Å). The two rows complete the effort comparison for
this seed and preparation.
[Execution receipt and matched pair](data/panel_0.4.0/execution_row_015_2026-12-01.json).

The saved-input audit returned `consistent`. An independent process
reopened the relocated H5BDM, verified its ligand-to-frame binding and
reproduced the original result and evaluation byte for byte. The merged
carrier omitted the separate charge and atom-type assignment reports.
The original inputs retain both reports. Before execution, all 45
canonical results, evaluations and relocated archives from the
preceding 15 rows matched their recorded digests. Shared custody and
molecular plausibility remain work for panel closeout.

The approved Ixtlilton window was 18:32:24–18:47:24 UTC−06:00.
The native search took 6.35 s. The row workflow took 36.32 s and
the archive check took 67.84 s. Both units used one logical CPU
and one native worker, with zero swap. The units were collected
before the turn was released at 18:35:12 UTC−06:00.

The ledger has **16 of 24** rows completed and evaluated, with 58 returned
poses. Resume with **row 16, 1STP/BTN rigid, seed 2026, exhaustiveness 1**,
then row 17 at exhaustiveness 8 to complete the rigid arm. Ruff lint and
format, the developer-guide indexes, the two reporting tests and local
validation of 79 runtime paths and 709 installed-test files passed.
Remote CI is skipped for this source checkpoint.

## Completed 1STP rigid arm — 2026-12-01

Rows 16 and 17 completed the registered rigid 1STP/BTN arm with seed
2026. The receptor, ligand, reference, box and 16-heavy-atom map match
the earlier rigid rows. Both searches used Vina 1.2.7 and the same
positional RMSD criterion in the original receptor frame.
[Execution receipt and rigid-arm summary](data/panel_0.4.0/execution_rows_016_017_2026-12-01.json).

| Row | Exhaustiveness | Returned and evaluated | Rank-1 RMSD (Å) | Minimum RMSD (Å) | Recovered at ≤2 Å | Native search (s) |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| 16 | 1 | 8 | 8.394546388132 | 8.332759863184586 | No | 0.85 |
| 17 | 8 | 1 | 0.15449635918040291 | 0.15449635918040291 | Yes, rank 1 | 6.83 |

The nearest pose in row 16 was in fifth position. In the six rigid
1STP rows, first-pose recovery was **1 of 3** seeds at exhaustiveness
1 and **3 of 3** at exhaustiveness 8. Top-five and any-returned counts
coincide with rank-1 counts. Seed 7 recovered at both efforts. Seeds
42 and 2026 recovered at exhaustiveness 8.

Both saved-input audits returned `consistent`. Independent reopens
of the relocated H5BDMs reproduced the result and evaluation bytes
and verified nine ligand-to-frame bindings. The merged carriers
omitted the separate partial-charge and atom-type assignment reports.
The original prepared inputs retain them. All 48 canonical results,
evaluations and relocated archives from preceding rows matched their
digests. Shared custody and molecular plausibility remain part of
panel closeout.

The approved window was 18:38:43–19:03:43 UTC−06:00. The two row
workflows took 33.32 s and 40.63 s. Archive checks took 81.36 s and
70.12 s in separate units. All four units used one logical CPU and
one native worker and had been collected when the turn was released
at 18:43:40 UTC−06:00.

The ledger has **18 of 24** rows completed and evaluated, with 67
returned poses. Resume with **row 18, 1STP/BTN with five declared
torsions, seed 7, exhaustiveness 1**, then row 19 at exhaustiveness 8
under a confirmed turn. Ruff lint and format, the developer-guide
indexes, the two reporting tests and local validation of 79 runtime
paths and 709 installed-test files passed. Remote CI is skipped for
this source checkpoint.

## First 1STP declared-torsion pair — 2026-12-01

Rows 18 and 19 started the 1STP/BTN arm with five declared ligand
torsions and seed 7. The dry control reproduced both registered PDBQT
inputs and verified the 16-heavy-atom correspondence before the two
Vina 1.2.7 searches. The receptor, reference, box and positional
RMSD criterion are the same as in the rigid arm.
[Execution receipt and comparison](data/panel_0.4.0/execution_rows_018_019_2026-12-01.json).

| Row | Exhaustiveness | Returned and evaluated | Rank-1 RMSD (Å) | Recovered at ≤2 Å | Native search (s) |
| --- | ---: | ---: | ---: | --- | ---: |
| 18 | 1 | 2 | 1.0191238884453644 | Yes, rank 1 | 2.58 |
| 19 | 8 | 6 | 1.0450311897259332 | Yes, rank 1 | 21.30 |

The first pose was the only recovery in each row. The corresponding
rigid first poses were 0.14706758650362067 Å and 0.22001306779371071 Å.
Both arms recovered at both efforts for seed 7. The remaining seeds
and molecular plausibility checks are pending.

Independent reopens of the relocated H5BDMs reproduced both results
and evaluations byte for byte and verified eight ligand-to-frame
bindings. Both input audits were `consistent`. MolSysMT omitted the
separate charge and atom-type assignment reports from the combined
carriers. The original prepared inputs retain them. All 54 canonical
results, evaluations and relocated archives from the preceding rows
matched their digests. Shared custody remains part of panel closeout.

The approved Ixtlilton window was 19:38:52–20:03:52 UTC−06:00.
The search workflows took 34.08 s and 54.87 s, and the archive checks
took 71.35 s and 86.49 s. The four owned units ran serially on one
logical CPU and one native worker and had been collected at turn
release, 19:44:39 UTC−06:00.

The ledger has **20 of 24** rows completed and evaluated, with 75
returned poses. Resume at **row 20, 1STP/BTN with declared torsions,
seed 42, exhaustiveness 1**. Row 21 is its matched effort, followed by
rows 22 and 23 with seed 2026. Ruff lint and format, the developer-guide
indexes, the two reporting tests and local validation of 79 runtime
paths and 709 installed-test files passed. Remote CI is skipped for this
source checkpoint.

## Final 1STP declared-torsion pairs — 2026-12-01

Rows 20 through 23 completed the 1STP/BTN arm with five declared
torsions. They reused the registered receptor, ligand, box and reference
from rows 18 and 19. The exact inputs and maps matched their registered
digests and all 60 preceding result, evaluation and relocated archive
files matched their recorded checksums before execution.
[Execution and readback receipt](data/panel_0.4.0/execution_rows_020_023_2026-12-01.json).

| Row | Seed | Exhaustiveness | Returned and evaluated | Rank-1 RMSD (Å) | Minimum RMSD (Å) | Recovered at ≤2 Å |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| 20 | 42 | 1 | 6 | 8.046452036456813 | 7.7802312345135345 | No |
| 21 | 42 | 8 | 4 | 1.0443078748625807 | 1.0443078748625807 | Yes, rank 1 |
| 22 | 2026 | 1 | 2 | 1.0353277258916613 | 1.0353277258916613 | Yes, rank 1 |
| 23 | 2026 | 8 | 4 | 1.0353277258916613 | 1.0353277258916613 | Yes, rank 1 |

Each executed row has a `consistent` saved-input audit. Independent
reopens of all four relocated H5BDMs reproduced the results and
evaluations byte for byte and verified 16 ligand-to-frame bindings.
The combined carriers omitted the separate charge and atom-type
assignment reports. The original prepared inputs retain them.

The confirmed window was 19:46:57–20:36:57 UTC−06:00. The prior
MolSysMT turn release was observed at 20:01:03 and confirmed by the
operator before launch. The source receipts preserve the timings and
resource readings for each search and archive unit. All eight units
ran in series on one logical CPU and one native worker and had been
collected at turn release, 20:10:11 UTC−06:00.

## Completed saved panel comparison — 2026-12-01

All **24 registered searches** completed and were evaluated. The two
complexes contributed 50 measured poses for 1HSG/MK1 and 41 for
1STP/BTN. Each case has six evaluable arm pairs at fixed seed and effort
and six effort pairs at fixed arm and seed. The
[saved comparison](data/panel_0.4.0/saved_panel_comparison_2026-12-01.json)
lists each pair, the exact rank-1 and minimum RMSD values and the
result, evaluation and relocated archive digests for every row.

| Complex | Ligand arm | First-pose recovery at exhaustiveness 1 | First-pose recovery at exhaustiveness 8 |
| --- | --- | ---: | ---: |
| 1HSG/MK1 | Rigid | 1/3 | 3/3 |
| 1HSG/MK1 | Declared torsions | 1/3 | 3/3 |
| 1STP/BTN | Rigid | 1/3 | 3/3 |
| 1STP/BTN | Declared torsions | 2/3 | 3/3 |

The first-pose, top-five and any-returned recovery counts coincide in
each group. At exhaustiveness 1, the two 1HSG arms recovered different
seeds. In 1STP, the declared-torsion arm also recovered seed 2026 at
that effort. At exhaustiveness 8 every first pose was within 2 Å, and
in each of the six matched arm pairs the rigid first pose had the lower
positional RMSD. These observations apply to the registered
preparations and search spaces of the two complexes.

The [saved-evidence reader](data/panel_0.4.0/summarize_saved_panel.py)
checks the registered preparations and maps, the original result and
evaluation digests, the exact relocated readbacks and the recovery
threshold on every saved pose. A deliberate check with the rigid ligand
digest and the declared-torsion payload was rejected. From the checkout
with the retained artifacts, the following command reproduces the
committed comparison byte for byte.

```bash
python -B devguide/validation/data/panel_0.4.0/summarize_saved_panel.py --check
```

The first evaluable rows were 0 and 12 for 1HSG and 1STP, respectively.
Their independent readbacks are linked in the manifest. The H5BDM
artifacts remain in local checkout storage. Shared custody, the
provider-scoped molecular plausibility review and qualification of the
exact private source candidate remain pending. Ruff lint and format,
the developer-guide indexes, the two reporting tests and local validation
of 79 runtime paths and 709 installed-test files passed. Remote CI is
skipped for this source checkpoint.

## Shared custody and provider review — 2026-12-01

The [0.4.0 private source record](../releases/0.4.0.md) gives the exact
shared archive and the completed limited molecular review. The relocated
readbacks from shared storage reproduced the first evaluable row of
each complex. The [closeout receipt](data/panel_0.4.0/shared_panel_closeout_2026-12-01.json)
binds that evidence, all 91 measurements, the provider identities and
unassessed checks to the completed search panel.
