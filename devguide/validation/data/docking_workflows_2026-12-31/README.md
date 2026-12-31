# Docking with water and mapped ligand cores

31 December 2026 · BindingMT · Linux x86_64, local development sources

For a new study, start with [comparing hydrated searches](../../../../examples/binding_cases/compare_water_docking.md)
or [measuring a mapped core](../../../../examples/binding_cases/core_motion.md).
The operations take the caller's evidence. None chooses a water policy,
fits a ligand onto its reference or changes a docking score.

## What can be used now?

| Work | Evidence available | Next decision and owner |
| --- | --- | --- |
| 1. [Hydrated search comparison](#seven-hydrated-models) | Public API and two pockets | BindingMT can apply the same comparison to new captures. |
| 2. [Mapped core motion](#galectin) | Public API and 32 readbacks | PharmacophoreMT can check the acceptor and water paths. |
| 3. [7LA9 caps](#cap-assignment) | Four derived protein copies | BindingMT still needs whole-model chemistry. |
| 4. [3PTB display](#camera-and-filter) | Fresh-kernel regression passed | Repeat after viewer changes. |
| 5. [Fixed, restrained and free relaxation](#galectin) | A local protocol with paired controls | BindingMT must review the unconverged three-water isobutyl arm. |
| 6. [Probe effort and pose cap](#probe-sampling) | Twelve searches in a crossed design | BindingMT needs other targets before choosing a setting. |
| 7. [GOLD and PlaceWaters](#alternative-engines) | Protocols and 3K97 reference intake | Engine comparisons require executable providers. |
| 8. [Independent panel](#independent-panel) | Six deposited complexes and 18 registered dry slots | BindingMT owns preparation, missing chemistry and search generation. |
| 9. [Ligand ranking](#mode-sensitivity) | Fourteen paired orderings | Keep the native baseline until a held-out assessment. |
| 10. [Source checks](#local-checks-and-limits) | [Native classification receipt](#recorda), focused tests and resource checks | Keep release and hosted evidence separate. |

## Seven hydrated models

[BindingMT #2](https://git.uibcdf.org/MolI/bindingmt/issues/2) · [Replay](comparison.py) · [Report](comparison.json)

With the Vina import disabled, reopen each capture and verified classifier
report. Recompute site geometry and compare with the saved screen at
2.03 Å overlap and 3.5 Å two-sided N/O contact. Recompute the optional
mutual nearest matches from the saved oxygen coordinates. For 1IEP also
verify each projected ligand coordinate digest and positional RMSD
against the supplied reference. Join within a run by model, pose and W
serial. Reject repeated captures. Preserve seed, protocol and original
rank. The code checks consistency. Establish source authenticity, matched
design and a common reference frame separately.

| Search | Poses | Retained | Displaced | Unresolved | Overlap | Two-sided candidates | Matches |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1UW6 123 | 2 | 3 | 1 | 0 | 1 | 2 | absent |
| 1IEP 123 | 2 | 13 | 4 | 1 | 7 | 2 | 1 |
| 1IEP 124 | 1 | 6 | 3 | 0 | 3 | 1 | 1 |
| 1IEP 125 | 2 | 14 | 4 | 0 | 7 | 3 | 1 |

The counts describe occurrences. Of 36 retained occurrences, 18 overlap
and eight have both contacts without overlap. W21 matched oxygen 4582
once in each first-ranked 1IEP pose. None of these three met the
two-sided criterion. Each first ligand recovered within 2 Å.
The 1UW6 comparison intentionally omitted both optional references.
Absent observations remain null. An observed miss is false. Neither
geometric proximity nor a matched oxygen establishes hydrogen bonding.
See the [screen](../water_screen_2026-12-31/README.md) and
[paired 1IEP study](../iep_transfer_2026-12-29/README.md).

## Recorda

[BindingMT #127](https://git.uibcdf.org/MolI/bindingmt/issues/127) · [Check](recording.py) · [Bounded receipt](recording.json)

The classifier executed once per call. Recorda 0.3.3 at
`90017534c0d4019111f143f5b25c0301a901bb5a` reopened the successful
`bindingmt.classify_water_sites` operation, seven MolSysMT child
operations including two hydrated reads, and a second classification
that rejected a different W map. The successful digest matches the
ordinary 1UW6 classification. Each parent stores declared pins and
policy with either a verified summary or a bounded failure. Caller
sessions own finalization. Journals stay private. The default does
not require the optional dependency. [Review scope and next family](../../../pending_proposals/recorda_review.md).

## Galectin

[BindingMT #129](https://git.uibcdf.org/MolI/bindingmt/issues/129) ·
[PharmacophoreMT #206](https://git.uibcdf.org/MolI/pharmacophoremt/issues/206) ·
[Calculation](galectin.py) · [Independent readback](read_poses.py) ·
[Initial endpoints](galectin.json)

Use the mapped protein and thiolactose frame 29 at 2.45 ps from
[PharmacophoreMT](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/d7162ab16429af2ec6a32e97bed68238c2810569/devguide/archive/galectin_ligand_extension.md).
MolSysMT verified the three O,H,H groups and imaged each complete
molecule relative to atom 2249. The two inventories keep
`[8926,8927,8928]` and `[8929,8930,8931]`. Only the three-water
inventory includes `[19261,19262,19263]`. Keep the 2,230 protein
atoms and all included waters fixed in the reference frame.

Compare the same starting ligand with both inventories. Parent keeps
its hydroxyl hydrogen 2273. The common 44 atoms span 2230 through
2272 and 2274. Preserve explicit hydrogen atoms. Use methyl 0, amide
215 and isobutyl 129. The deposited core and selected reference
positions agree with the supplied geometry to 6 × 10⁻⁹ nm. In the
amide start, 47 approaches Arg144 NH2 (497) at 1.58 Å. Atom 46 is
the proposed acceptor.

This external local relaxation uses [RDKit MMFF94s](https://www.rdkit.org/docs/source/rdkit.Chem.rdForceFieldHelpers.html)
2026.09.2, `nonBondedThresh=10`, interfragment terms and no periodicity.
Use only mobile coordinates in SciPy 1.18.1 L-BFGS-B with `gtol=1e-4`
and `ftol=1e-12`. Check a centered finite difference of the largest
initial gradient component. For fixed cores remove all 44 mapped atoms
from the mobile axis. For free cores vary the whole ligand. For
restrained cores add one [position constraint](https://www.rdkit.org/docs/source/rdkit.ForceField.rdForceField.html)
per mapped atom with zero flat width and force constant 100 in RDKit
conventions. Each arm starts from the untouched coordinates. The
restraints are added last for each inventory. Five isolated amide
runs also reproduced the corresponding grouped outputs.

| Ligand | Fixed maximum, Å | Restrained RMS / maximum, Å | Free RMS / maximum, Å | Free at 500 |
| --- | ---: | --- | --- | --- |
| Parent | 0 | 0.059 / 0.099 · 0.058 / 0.099 | 0.954 / 3.244 · 1.208 / 3.389 | limit · limit |
| Methyl | < 10⁻⁶ | 0.066 / 0.211 · 0.066 / 0.207 | 0.983 / 3.301 · 1.087 / 3.244 | limit · limit |
| Amide | < 10⁻⁶ | 0.067 / 0.229 · 0.060 / 0.112 | 0.824 / 2.570 · 1.591 / 3.985 | converged · limit |
| Isobutyl | < 10⁻⁶ | 0.075 / 0.260 · 0.066 / 0.211 | 2.530 / 5.637 · 2.011 / 4.618 | limit · limit |

Within each cell, three waters precede two. Fixed displacement below
10⁻⁶ Å reflects precision of the supplied analogue core. All 16 fixed
or restrained endpoints met an optimizer criterion. Only one of eight
free endpoints did so within 500 iterations. Retain status 1 as a
stopped trajectory.

In a [second registered budget](extended.json), rebuild all eight free
arms from the same inputs with a 1,500-iteration limit. Each of the
seven prior stopped arms reproduced its coordinates exactly at step 500.
The earlier success reproduced its complete output. Independent readback
reconstructed all 32 movement reports from the saved coordinates.

| Ligand | Iterations, three / two waters | Three waters RMS / maximum, Å | Two waters RMS / maximum, Å |
| --- | --- | --- | --- |
| Parent | 534 / 557 | 0.954 / 3.244 | 1.208 / 3.389 |
| Methyl | 644 / 502 | 0.983 / 3.301 | 1.087 / 3.244 |
| Amide | 484 / 778 | 0.824 / 2.570 | 1.597 / 3.998 |
| Isobutyl | 1,500 limit / 763 | 4.159 / 8.260 | 2.018 / 4.631 |

Seven met a stopping criterion. The three-water isobutyl control is
still unconverged. Its growing displacement warrants inspecting the
actual trajectory and field before another budget change. The free
amide 47 to 497 distance is 2.99 Å with 19261 and 4.92 Å without it.
These are local endpoints from one frame and one start per ligand.

Convergence alone cannot establish a physical minimum. PharmacophoreMT
owns the two Trp181 paths and direct contacts including atom 46.
Compare coordinates within ligand before interpreting changes. Absolute
energies across water inventories have different baselines. No water
exchange, new Vina constraint, docking search, affinity prediction or
automatic analogue recommendation follows from this calculation.

## Cap assignment

[BindingMT #100](https://git.uibcdf.org/MolI/bindingmt/issues/100) ·
[MolSysMT #655](https://git.uibcdf.org/MolI/molsysmt/issues/655) · [Independent check](caps.py) · [Report](caps.json)

Both the provider procedure at `a2ed8803ef96691e185228e938305158efbb9255`
and a separate consumer check passed on the four 1,955-atom 7LA9 protein
models. Each derived copy has ACE and NME on C and E. Each cap has
six selected atoms, one explicit boundary link and 54 assignments.
Links are 0–6 and 889–895 on C, 901–907 and 1790–1796 on E.
The H5MSM readback retained the assigned fields, positions and
identities. Original file digests stayed fixed. Whole-model formal
charges, aromaticity and bond orders are still partial. Complete the
remaining chemistry and stereochemistry before receptor admission.

## Camera and filter

[BindingMT #76](https://git.uibcdf.org/MolI/bindingmt/issues/76) ·
[MolSysViewer #414](https://git.uibcdf.org/MolI/molsysviewer/issues/414) · [Driver preparation](viewer.py) · [Receipt](viewer.json)

One fresh JupyterLab 4.6.6 kernel opened the reordered 3PTB study on
the paired Python and JavaScript sources from
[MolSysViewer 35c35439](https://git.uibcdf.org/MolI/molsysviewer/commit/35c354399989ea1beee020cdcd6685f80da937fd).
The viewer.js SHA-256 was `5d9c42c60586c39aa547cda1851b8b70086fc20e7b7d1ed1cc01eb86db45c1d7`.
The table opened automatically. Position 4 kept frame 0, `pose_1`.
The camera read back the requested orthographic target, position, up
vector and radius 14 in both captures. The entire snapshot matched.
Hiding hydrophobic interactions changed the displayed counts from
3 hydrogen bonds and 2 hydrophobic contacts to 3 and 0. The stored
counts stayed at 3 and 2. Chrome 159 with software rendering and
Playwright 1.57 reported no errors. The two page images differ by
1,440 pixels at an absolute channel difference of at least 10.
This whole-page change cannot identify individual interactions.
This check covers one fresh local notebook session. Retain earlier
receipts at their original revisions.

## Probe sampling

[Crossed study](probe_grid.py) · [Four receipts](probe_grid.json) ·
[Original protocol](../water_probes_2026-12-28/README.md)

Repeat the ordinary 1UW6 Vina 1.2.7 WAT probe with one CPU, the same
box and receptor, 3 kcal/mol window and seeds 123, 124, 125. Check the
probe through the original example. Its only byte change is the MolSysMT
version remark. The accepted partner SHA-256 is
`f4c99e0855527d2f5b55ce8fd606c1bef204aa6292eb29343936f3ce613124ae`.
Use both clustering steps (0.5 and 1.6 Å) and a mutual match cutoff of
1.5 Å on transformed references. Preserve the earlier diagonal
observations separately. The saved grid reopened without the engine.

| Effort | Cap | Poses per seed | Sites | In all seeds | 1UW6 matches / 8 | 5BP0 matches / 2 |
| ---: | ---: | --- | ---: | ---: | ---: | ---: |
| 1 | 5 | 2, 5, 4 | 6 | 2 | 3 | 1 |
| 1 | 20 | 9, 10, 11 | 21 | 3 | 3 | 1 |
| 20 | 5 | 5, 5, 5 | 5 | 5 | 3 | 1 |
| 20 | 20 | 20, 20, 20 | 22 | 17 | 7 | 2 |

At effort 1, raising the cap added 15 sites without any extra
matches. At effort 20, the wider output recovered four more 1UW6
oxygens with 15 unmatched sites. No observed oxygen axis was
available for 1UV6. One pocket cannot calibrate an automatic choice.

## Alternative engines

[Method comparison](../../water_docking.md#comparing-the-approaches) · [Inventory](panel.py) · [Measured inputs](panel.json)

No `gold_auto`, `ccdc`, `rosetta_scripts`,
`rosetta_scripts.default.linuxgccrelease` or `pyrosetta` was available
on the tested executable and Python paths. No run, license or
performance comparison is claimed for either engine.

* With a working GOLD installation, use the [CCDC docking API](https://downloads.ccdc.cam.ac.uk/documentation/API/modules/docking_api.html)
  to supply one prepared complete water per entry. Pair a dry control
  with fixed, spin-only, toggle-only and spin plus toggle arms.
  Keep the same position allowance, inputs, budget and score settings.
  Record enablement and final orientation separately for each water.
* For [Rosetta PlaceWaters](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0269072),
  retain the same initial low-resolution poses, insert PlaceWaters or
  bypass it, then apply the same high-resolution protocol. Save sites
  before and after refinement. Archive the exact database, executable,
  XML, flags and pose identities. The [S1 supplement](https://journals.plos.org/plosone/article/file?id=10.1371%2Fjournal.pone.0269072.s001.tar&type=supplementary)
  was read as data only. The direct protocol and test flags agree on
  `res=0.15 cutoff=1.5 group=3.75 merge=3.0 nho=5.0 nhi=1.5`.

In the separate 3K97 example MolSysMT read 1,653 receptor atoms,
23 ligand atoms and 11 local waters. Only 237 and 238 were within
3.5 Å of an N or O on each partner. These are both published bridge
IDs. They check a reference reader, with no predicted water positions.
In the first receiver, [MolSysMT #831](https://git.uibcdf.org/MolI/molsysmt/issues/831)
prevented reading the last CONECT at end of file. Only disposable
copies received a terminal END. The [original producer](https://git.uibcdf.org/MolI/bindingmt/src/commit/a07a9c513d9c9c2fdd30699ceabc3f59a131d547/devguide/validation/data/docking_workflows_2026-12-31/panel.py)
retains that step for historical replay. The [current panel](panel.py)
passes the four original files to MolSysMT. Use the corrected provider
below for this step.

### Original PDB fragments

The [independent repeat](raw_fragments.py) with the
[corrected reader](https://git.uibcdf.org/MolI/molsysmt/commit/45447cd43890284332a67683d625b7b35d02f3b5)
read all four unmodified PDBs directly. [The results](raw_fragments.json)
show 1,653/23/11/2 atoms and 1,679/25/0/0 bonds. Ordered atom IDs,
coordinates and bond sets matched the terminated controls. The final
1694–1700 pair survived the ordinary 4CD read and the explicit
`get_missing_bonds=False` read.

For a controlled repeat export MolSysMT `a76597dd3` to scratch, verify
the previous reader is identical to the parent of `45447cd43`, then
use only that commit's `molsysmt/native/pdb_file_handler.py` on the
export. Its SHA-256 is `12e6bdcb0fa4641696e41334b1f4bc9d9d09e2caddf383d2c78b16be2650f026`.
Keep the original native extension SHA-256
`baf0ea84c0e5bfd9974f9edac54e307962b8772d3ea42e3f3e37270422c096ce`.
Prepend this private source and the pinned unit package to the import
path. Use the archive variables below and run
`python -B "$v/raw_fragments.py" "$a/inputs/placewaters.tar.gz" raw_fragments.json`.
This isolates the reader correction. A separate repeat on the
[MolSysMT source](https://git.uibcdf.org/MolI/molsysmt/commit/261ab493da0f809e68ba1f96a488272ee55a767e)
produced the same bytes. Use `git archive` to export that revision's
`molsysmt` directory and put it first on `PYTHONPATH` with the
0.29.8 unit source next. The direct PDB read worked without an extra
native module on that export. The follow-up leaves the shared editable
unchanged.

## Independent panel

[Water protocol](https://git.uibcdf.org/MolI/bindingmt/issues/2) ·
[Selection](panel.json) · [Deposits](intake.py) · [Readiness](intake.json) ·
[CCD check](components.py) · [Detailed reports](components.json)

The S1 test table has 219 unique PDB/chain/ligand keys across 218
PDBs. 4U21 occurs twice with different ligands. The published
bridge-count strata contain 26, 60 and 133 rows at zero, one and
two or more. In that order take the first two distinct PDBs by
ascending SHA-256 of each ASCII key. Retain any refusal without
replacement. Keep 3K97 and the earlier development examples out.
Six distinct UniProt accessions do not establish family independence.

| Registered key | UniProt | Published bridges | Ligand atoms | Canonical CCD outcome |
| --- | --- | ---: | ---: | --- |
| 3MQD/A/3MQ | Q2YQQ9 | 0 | 12 | compatible |
| 2Y71/A/CB6 | P0A4Z6 | 0 | 24 | compatible |
| 4B78/A/KGG | P56817 | 1 | 28 | compatible |
| 4B35/A/4ME | O74036 | 1 | 13 | compatible |
| 5HKO/A/62W | A0QYB3 | 4 | 12 | ambiguous assignment |
| 3SSJ/A/FNU | O26232 | 5 | 23 | chemistry conflict |

Use the [RCSB coordinate archive](https://files.rcsb.org/download/3MQD.cif)
and [chemical component definitions](https://files.rcsb.org/ligands/download/3MQ.cif)
with the IDs above. Preserve the exact downloaded bytes. Read author
chain A using `chain_name` with `get_missing_bonds=False`. Every
structure has one selected ligand, missing ligand formal charges and
no deposited water hydrogens. The CCD tables give complete name maps
and the same stored ligand graph, while leaving unpaired electrons
unspecified. Both CACTVS and OpenEye canonical interpretations give
the statuses above. For compatible copies verify unchanged coordinates,
no added bonds and no further assignments on reassessment.
For 62W both of two graph matches pass the chemistry check and their
assignments disagree. For FNU both matches fail on atom aromaticity.
The [MolSysMT #802 diagnostics](https://git.uibcdf.org/MolI/molsysmt/issues/802)
retain field-level witnesses. No conflicting assignment was applied.
Both unresolved entries belong to the high-bridge stratum. Dropping
them would remove that entire stratum. BindingMT must review their
source chemistry before making a comparison.

BindingMT still needs explicit receptor and ligand state choices,
frame, box and heavy-atom correspondence, complete source water triples,
independent predicted sites and checked AD4 maps for the corresponding
arms. Compare dry to fixed and to predicted waters within Vina, and dry
to hydrated within AD4. Use one CPU, seeds 123–125, effort 8, cap 2,
3 kcal/mol window, original rank 1 and best positional recovery within
2 Å. Evaluate oxygen matches separately at 1.5 Å. No docking has run
on these six inputs.

[BindingMT #130](https://git.uibcdf.org/MolI/bindingmt/issues/130)
reserves the same [18 dry Vina slots](slots.json) for a separate
[first versus later pose comparison](../../../pending_proposals/independent_redocking_panel.md).
Keep the reference ledger separate until PharmacophoreMT freezes its
choices. Include non-admissions, failures, short returns and abstentions.

For context, the existing development data give the following counts
within 2 Å. Different budgets and engines preclude pooling these rows.

| Development case | Dry first / best | Paired first / best | Searches per arm |
| --- | --- | --- | ---: |
| 1UW6 AD4, effort 8 | 0 / 1 | 0 / 1 hydrated | 3 |
| 1IEP AD4, effort 8 | 3 / 3 | 3 / 3 hydrated | 3 |
| 7U2Z Vina, effort 2 | 0 / 0 | 4 / 4 three fixed waters | 4 |

## Mode sensitivity

[BindingMT #104](https://git.uibcdf.org/MolI/bindingmt/issues/104) · [Study](modes.py) · [Individual pairs](modes.json)

All 28 saved 181L searches returned fewer than five poses. Use all
70 poses in their original order. Pair the same receptor occurrence
and seed for benzene and p-xylene in 14 comparisons. MolSysMT verified
heavy-atom names and respectively 12 and four symmetry correspondences.
Use complete linkage on symmetry-corrected positional RMSD. For each
cluster take the first lowest-scoring member. Compare the best score
to a negative log-sum-exp over those representatives at an arbitrary
scale of one score unit. Singletons, repeats, symmetry-equivalent
copies, weak and distinct modes and truncation were checked.

| Retain up to | Cluster cutoff, Å | Strict reversals | Native ties broken |
| ---: | ---: | ---: | ---: |
| 1 | 0.5, 1 or 2 | 0 | 0 |
| 2 | 0.5 | 3 | 2 |
| 2 | 1 | 1 | 2 |
| 2 | 2 | 1 | 1 |
| 5 | 0.5 or 1 | 2 | 2 |
| 5 | 2 | 0 | 2 |

At cap five and 1 Å the two reversals go in opposite directions.
Native preferences were eight p-xylene, three benzene and three ties.
This study measures sensitivity. Retain the native order. BindingMT
needs held-out affinity series or labeled actives and negatives before
evaluating benefit. Mode scores and counts supply no calibrated
thermodynamic weights.

## Replay on Ixtlilton

BindingMT owns `docking-workflows-20261231/` in the [shared data area](../../../shared_development_data.md).
Recheck provider revisions and manifest before reuse or on protocol
changes. The [committed source](https://git.uibcdf.org/MolI/bindingmt/commit/a07a9c513d9c9c2fdd30699ceabc3f59a131d547)
was based on `f93bba08f11ef0244d8eccf603804a219445211c`.
The local editable version string still pointed at `69d88cc5` with a
dirty suffix. Keep that string in the original observations. Use the
file hashes in `run.json` for the final source and report identities.

The development interpreter was Python 3.14.10 in `MolI_dev@3.14`.
Use MolSysMT `a76597dd3dd6fb8adf6b5a955085ed9ee2563097` and isolated
PyUnitWizard 0.29.7 at `9438a918b25ea453e5ccfd63a9b161aa2bf9f1c7`
with Pint, nm and ps. The [previous staging procedure](../water_screen_2026-12-31/README.md#replay-on-ixtlilton)
provides the verified PyUnitWizard import and metadata. Put only those
two entries ahead of the editable providers. Use the reviewed Vina
1.2.7 inputs from `source-candidate-3611a93c-20261226` for a new
probe search. Saved-pose analysis does not need Vina.

In a fresh, task-owned scratch directory, under the [workstation limits](../../../local_development_resources.md),
set `repo` to the clean BindingMT source. Check the archive before
opening data. Each invocation below runs serially with assertions on.

```bash
set -eu
d=/fast_data_2/MolI/bindingmt/local_data
a="$d/docking-workflows-20261231"
v="$repo/devguide/validation/data/docking_workflows_2026-12-31"
(cd "$a" && echo '74a8e9acb4860fb87fe1a7ee63c488bc26b890fec5879c1079c25078872b1e6c  SHA256SUMS' | sha256sum -c - && sha256sum --quiet -c SHA256SUMS)
r="$a/results"
python -B "$v/comparison.py" "$d" comparison.json
python -B "$v/recording.py" "$d" recording.json
python -B "$v/read_poses.py" "$r" galectin.json
python -B "$v/read_poses.py" "$r" extended.json --extended
python -B "$v/caps.py" "$d/openplbind-xr7-model-20261227" copies
receptor="$d/water-docking-20261228/reference/example/hydrated_docking/solution/1uw6_receptor.pdbqt"
python -B "$v/probe_grid.py" "$receptor" "$d/water-probes-20261228/pdb" "$r/probe-grid" probe_grid.json
# Set msm_pdb to the corrected source export described under Original PDB fragments.
PYTHONPATH="$msm_pdb:$PYTHONPATH" python -B "$v/panel.py" "$a/inputs/placewaters.tar.gz" "$d" panel.json
python -B "$v/intake.py" "$r/crystals" intake.json
python -B "$v/components.py" "$r" components.json
python -B "$v/modes.py" "$d/validation-data-2026-12-04/saved-results/181l-comparison.h5bdm" modes.json
```

Compare the reports with the files here. A new source version changes
the Recorda implementation field. Executable availability depends on
the environment. Preserve any new provider versions and review changed
rows before reusing a conclusion. Use an empty output path in place
of `"$r/probe-grid"` and add `--search` only for new engine calls.

For a new local relaxation set `phrepo` to PharmacophoreMT. From task
scratch, stage the exact graph helper and inputs under their original
paths. The supplied frame and topology remain in PharmacophoreMT's
shared data. The second loop rechecks every free arm independently.

```bash
ph=d7162ab16429af2ec6a32e97bed68238c2810569
git -C "$phrepo" archive "$ph" devtools/galectin_water_paths.py \
    devguide/evidence/galectin_ligand_extension_20261229.json \
    devguide/evidence/galectin_ligand_geometry_20261229.npz \
    devguide/evidence/galectin_ligand_seeds_20261229.sdf | tar xf -
touch devtools/__init__.py
export PYTHONPATH="$PWD:$PYTHONPATH"
pg=/fast_data_2/MolI/pharmacophoremt/local_data
mkdir -p rerun/extended
for name in parent methyl amide isobutyl
do
    python -B "$v/galectin.py" "$pg" devguide/evidence "rerun/gal-$name" --ligand-name "$name"
done
for name in parent methyl amide isobutyl
do
    python -B "$v/galectin.py" "$pg" devguide/evidence "rerun/extended/gal-$name" --ligand-name "$name" --extended
done
python -B "$v/read_poses.py" rerun start.json
python -B "$v/read_poses.py" rerun longer.json --extended
```

For the viewer use a new directory directly under the checkout's
`.molsyssuite`. Export `molsysviewer/` from the stated provider
revision into `viewer/` there. Use its derived `_version.py` with
`__version__ = '0.26.0+315.g35c35439'`. The driver uses the sibling
checkout's matching Playwright and an isolated loopback server.
Run `python -B "$v/viewer.py" "$d"`, prepend the exported `viewer`
directory and the same PyUnitWizard to the Python import path, then
run `python -I -B short.py host.mjs notebook1` in that directory.
Compare `notebook1/records` with `results/notebook` in the verified
archive. Keep temporary kernel credentials outside the record.

## Local checks and limits

All scientific cells ran serially at nice 10 on logical CPU 13 with
one native worker, no GPU and a 12 GiB cgroup ceiling. A 28 GiB
admission check preserved 16 GiB of RAM beyond the job limit. The
monitor sampled memory, pressure, disk and task counts every half
second. The native optimizer trial `relax1` and first combined test
selection `joinunit` hit wall timers, with no reserve loss. Keep
their traces as interruptions. The latter selection passed on a fresh
run with 61 tests. The field optimizer change and the second free-arm
budget were registered in [BindingMT #129](https://git.uibcdf.org/MolI/bindingmt/issues/129)
before their respective runs.

The first probe attempt stopped on the changed metadata pin. A second
input check stopped before docking. Only the complete `probes3` grid
enters the study. The first focused combined selection had 256 passes
and one stale dependency inventory expectation. The updated check
includes the optional Recorda route with PyPI disabled. The complete
focused selection passed **262 tests**, zero skips, in 151.57 seconds.
The Pytest Receptor stream passed integrity verification. The command
and test paths are in `driver/editable.sh` and `run.json`. The archive
manifest covers 193 files verified at both site paths with group
`moli-users`.
The [receipt checks](../../../../devtools/tests/test_docking_workflows.py)
read the small Git reports without scientific archives. Both new
two-cell cookbook examples executed against the saved results.
No installation, release tag, publication or hosted CI was requested
for this development checkpoint.
