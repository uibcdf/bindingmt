# Dry redocking and water evaluation on 31 December 2026

**Nine registered searches returned 16 poses. Nine slots remain unavailable.**
The [search inventory](summary.json) counts returned poses only.
[PharmacophoreMT #214](https://git.uibcdf.org/MolI/pharmacophoremt/issues/214)
owned independent review and choice of poses. BindingMT withheld every
reference measurement at this stage. [The later reconciliation](../panel_outcomes_2026-12-31/README.md)
records the receiver commitment and release of the RMSD ledger. Keep the [registration](../docking_workflows_2026-12-31/slots.json)
and the [decision sequence](../../../archive/independent_redocking_panel.md).

## States

[BindingMT #2](https://git.uibcdf.org/MolI/bindingmt/issues/2) ·
[Hypotheses](states.py) · [Input review](states.json) ·
[Assembly check](reviewed.json) · [Method comparison](../../water_docking.md)

| Entry | Ligand heavy atoms | Consecutive C–N gap (Å) | Written receptor atoms | N–H and O–H pairs | Poses for seeds 123, 124, 125 |
| --- | ---: | --- | ---: | ---: | --- |
| 3MQD/A/3MQ | 12 | none | 7,434 | 1,360 | 2, 2, 2 |
| 2Y71/A/CB6 | 24 | 17 to 21, 4.838 | — | — | unavailable |
| 4B78/A/KGG | 28 | 157 to 170, 6.841 | — | — | unavailable |
| 4B35/A/4ME | 13 | 285 to 308, 17.663 | — | — | unavailable |
| 5HKO/A/62W | 12 | none | 2,817 | 507 | 2, 2, 2 |
| 3SSJ/A/FNU | 23 | none | 3,962 | 708 | 1, 2, 1 |

### Scope and independence

The [first registration](../docking_workflows_2026-12-31/README.md#independent-panel)
sampled a published panel in three strata. Its source membership and
crystal geometry were already known. The controls use a known pocket
and one rigid deposited ligand conformation. They test positional
redocking and the opportunity to choose another native pose. They
cannot establish flexible search performance, prediction of a new pocket,
or the effect of retaining water. Both entries from the middle stratum
are unavailable. Seeds on the same target are correlated.

The six entries have six distinct UniProt accessions. The PDB IDs differ
from the [24 historical searches](../panel_0.4.0/registration_2026-11-30.json)
on 1HSG and 1STP and from the earlier exclusions in
[panel.py](../docking_workflows_2026-12-31/panel.py). We checked the six
PDB and six accession strings against the readable control material in
PharmacophoreMT's [frozen development guide](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/cd425d1a59e4a2e0778d28e85bd6bc2d7b422b4c/devguide/fkbp_transfer_sequence.md#application-controls)
and devtools, including the 181L, 5X72, 2PPP and 3KZ7 controls. No
direct match was identified. A compressed file that matched as binary
had no identifier match after decompression. This is an identifier
screen. Sequence or pocket independence and the receiver's full history
remain unverified. Record exposure before any interpretation.

### Historical overlap check

The [recipient audit](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/3b18b8c1ae51b11fc691f64aa1d8370bb759c83a/docs/content/validation/blind_admission.md)
examined the two synthetic controls and asked about protein overlap,
series and empty returns. After the searches and before disclosure,
[the additional check](overlap.py) used only structure files. It never
accesses any pose or score. This review has no effect on admission.
The [30 chain pairs](overlap.json) compare the six observed chains
with 1HSG A and B, 1STP A, 181L A and 5X72 A.
Use MolSysMT `topology.get_sequence_identity` with Biopython 1.88,
BLOSUM62 and penalized ends. MolSysMT warns that the Biopython
sequence form has best-effort support. Normalize by the query length
and repeat in the reverse direction.

| Population | Highest identity with panel chain as query | Highest identity with older chain as query |
| --- | ---: | ---: |
| Six registered targets | 26.09% | 39.39% |
| Three admitted targets | 20.56% | 35.54% |

No chain pair is identical. None of the six ligand heavy-element counts
matches a whole inventory of MK1, BTN, BNZ, P59 or P69. Different
element counts do not rule out common scaffolds or chemical series.
Global identity alone cannot rule out shared pockets. No independence
threshold was used. The receiver still owns review of its training
history. There are zero empty searches, zero preparation or engine
failures, nine returns and nine unavailable searches in this real table.
Keep those categories separate when comparing the artificial controls.

To reproduce from the source tree, run `overlap.py` with the verified
`docking-workflows-20261231/results` directory and a fresh output path.
Compare the output with `overlap.json`. The receipt includes paths and
SHA-256 values for the four historical inputs.

### What the ligand model asserts

The [original CCD conflicts](../docking_workflows_2026-12-31/components.json)
and [MolSysMT #802](https://git.uibcdf.org/MolI/molsysmt/issues/802)
remain valid. We used a separate copy of each CCD table with its own
stored H counts. MolSysMT mapped each heavy atom by name to the deposited
coordinates and converted the copy through RDKit. The new model has
explicitly known zero unpaired electrons. Require the same name and
element bijection, coordinates, formal charges and H totals, and check
declared CIP against CIP from coordinates. On separate copies of the
two canonical descriptors, store their known H totals as virtual explicit
counts with implicit H disabled. Require a complete MolSysMT chemical
correspondence search with at least one match for each descriptor.
Fixed-state H placement, charge, typing and the written ligand passed for
all six. The neutral states are hypotheses, including the FNU phosphate.
We made no pH or population prediction.

- 62W has four stereocenters. Both descriptors have a single compatible
  map to this copy after the H representation check. The direct template
  still has two assignments.
- For FNU the model changes the aromatic flags on N1, C2, N2, C4, C5
  and C6. Both descriptors allow two correspondences. Deposited names
  fix positional identity even for equivalent atoms. We never choose
  a mapping by RMSD.
- For 3MQD the title and ligand description differ. We used the registered
  3MQ coordinate rows, deposited component and CCD identity. This is
  a coordinate control without an assertion about the compound named
  in the title.

### What the receptor model asserts

Select protein chain A and alternate A. Inspect a unique C and N in
each group and require every adjacent backbone distance in 1.1–1.7 Å.
The [earlier intake](../docking_followup_2026-12-31/admission.json)
alone could not establish continuity. No unobserved loop or new internal
terminus was introduced. The closest flank of the 2Y71 gap is 5.377 Å
from the ligand. The same admission rule excludes the two more distant
gaps. Keep all three cases in any report of coverage.

MolSysMT supplied the peptide template, HIE histidines, ordinary charged
acid and base residues, ammonium N terminus and carboxylate where OXT
was present. For 5HKO and 3SSJ, use NME on the observed fragment. The
isolated last residue supplies cap geometry only. The complete template
defines connectivity. The nearest cap is 20.151 Å from the ligand.
For 3MQD MolSysMT rotamers complete groups 45, 57, 208 and 376.
The nearest repaired residue in either copy is 17.233 Å away.
The original mmCIF files preserve occupancies and B factors dropped
during modeling. Keep the reported attribute warnings with the run.

Use assembly 1 on the explicit protein. The second copy lies as close
as 2.483 Å to 3MQ in 3MQD and 2.636 Å to FNU in 3SSJ. 5HKO is a
monomer. Omit all nonprotein species in the dry receptor. 5HKO reports
zinc acetate in the crystallization reservoir and 15 Zn atoms, some
coordinated to protein. The nearest Zn is 10.267 Å from 62W. In 3MQD
the nearest sodium is 14.163 Å from 3MQ. These omissions limit the
physical interpretation of this protein-only control.

## Blind handoff

[BindingMT #130](https://git.uibcdf.org/MolI/bindingmt/issues/130) ·
[Producer](deliver.py) · [Cookbook](../../../../examples/binding_cases/pose_choices.md)
· [Receiver](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/e156e877fa3050bd6ddf00227170c34c9ec89213/devtools/blind_redocking.py)

The [input freeze](freeze.py) covers named Gasteiger–Marsili charges,
chemical-environment AutoDock4 types and fixed-state H placement via
MolSysMT. Short per-residue H labels serve PDBQT writing. Atom indices
and parent maps retain identity. BindingMT checks charge evidence,
exact heavy coverage and the order, elements and coordinates of the
reopened PDBQT, within 0.000501 Å of the source. The preparation
assessment has no provisional refusal and remains unassessed for wider
scientific use. Use the actual written coordinates for N–H and O–H pairs.
The [additional check](review.py) covers every assembly copy.
The pre-search hashes recorded on #130 are

- `9480f900e65efccca6e8fb426f4056b08902affc575ca49b7ac8ab40661d1e05` for the 44-file receipt
- `ef97c0ed1984f9110624080e6e263f8edef5a6ac98b3730f37cfc194cdd477a9` for the assembly review.

[Each launch](search.py) reopens the frozen H5MSM files, checks exact
PDBQT bytes and writer maps and refuses to overwrite a request.
The heavy ligand bounds have 8 Å padding per side. Vina 1.2.7 used
Vina scoring, one CPU, exhaustiveness 8, a two-pose limit and a 3 kcal/mol
window. The [search adapter](../../../../devtools/blind_handoff.py)
checks captured bytes, box, native order, ordered inventories, donor
roles and lengths. The three targets use the same maps across seeds.

Only `blind-searches-20261231/searches.json` and its SHA256SUMS are for the
recipient. Verify the file from the repository root with standard Python.
The expected search SHA-256 is `691bd4ce32780634ef6212916f7176b41cec8003583a7e249ae3507a1f4bac90`.

```bash
v=devguide/validation/data/independent_panel_2026-12-31
data=/fast_data_2/MolI/bindingmt/local_data
python -I -B "$v/check_transfer.py" "$data/blind-searches-20261231/searches.json"
```

The [format check](check_transfer.py) uses only this file and the public
summary. Keep the producer archive and private correspondence files
outside the receiving process. A shared operating-system identity
cannot independently establish blinding. The receiver must confirm
access history and provide the choice file and an independently committed
digest. After that commitment, use `deliver.inputs` on the producer
archive, then `write_outcomes` with the original registration, captures,
inventories, search bytes, choices and committed digest. Its `references`
argument accepts a map from each returned target key to
`producer/inputs/<PDB>/private.json`. The adapter verifies the commitment
before parsing those records. Use ordered positional heavy-atom RMSD at
most 2 Å in the common frame without fitting or permutations. Report
both gains and losses, abstentions, short returns and the full denominator.
No real choice or outcome file was generated here.

## Paired start

[BindingMT #129](https://git.uibcdf.org/MolI/bindingmt/issues/129) ·
[Protocol](paired_start.py) · [Results](isobutyl.json) ·
[Four endpoints](../../../../examples/binding_cases/core_motion.md#check-sensitivity-to-the-starting-pose)

Use the same [frame, core, 432 starts and two water inventories](../docking_workflows_2026-12-31/galectin.py).
Exclude index 129 and maximize the minimum all-atom separation of the
13 added atoms from the fixed protein and all three waters. Break ties
by first index. The first invocation saves all distances. The second
recomputes the selection, requires the registered file and starts both
free arms from index 364. H49 to H8927 changes from 0.324 to 3.427 Å.
The new closest arm contact is 1.926 Å.

MMFF94s with L-BFGS-B and the original 1,500-iteration limit converged
at 1,038 steps with three waters and 1,131 with two. The 44-atom core
RMS displacements were 4.733 and 4.484 Å. Atom 2270 moved most in both
arms. The original pair remains at 4.159 Å with an iteration stop and
2.018 Å at convergence. These four endpoints demonstrate sensitivity to
the start. The selection used the three-water environment. A study of
water preference needs independently selected starts. Preserve the existing
[PharmacophoreMT role check](https://git.uibcdf.org/MolI/pharmacophoremt/issues/206).

## Water evaluation

[BindingMT #127](https://git.uibcdf.org/MolI/bindingmt/issues/127) ·
[Replay](trace_water.py) · [Receipts](trace.json) ·
[Example](../../../../examples/binding_cases/evaluate_water_sites.md#keep-a-decision-record)

`evaluate_water_sites` now offers an optional Recorda view. All three
1IEP reports matched their saved values with Vina disabled. Each caller
reopened a parent with eight child operations, including two MolSysMT
hydrated readers. Parent summaries omit coordinates and reference
metadata. A missing reference yields null match, missed and unmatched
counts. A comparison can have zero matches.

| Seed | Poses | Retained | Matches | Unmatched | Missed |
| --- | ---: | ---: | ---: | ---: | ---: |
| 123 | 2 | 13 | 1 | 12 | 29 |
| 124 | 1 | 6 | 1 | 5 | 14 |
| 125 | 2 | 14 | 1 | 13 | 29 |

The denominator for missed oxygens is 15 per pose. An initial recording
test found an omitted parameter for a structured cutoff. The older
[comparison receipt](../docking_followup_2026-12-31/recording.json)
shows the same omission. Scalar parameters now preserve the evaluation
cutoff of 1.5 Å and comparison limits of 2.03 and 3.5 Å. Scientific
reports retain their original PyUnitWizard quantities. The saved
seven-pose comparator also replayed exactly. Geometry screening remains
the next recording decision.

## Producer replay

Use [shared development data](../../../shared_development_data.md) and
check each manifest before reuse. The producer needs `independent-panel-20261231`
and its 102 files. Its SHA256SUMS digest is
`cd15a10949ba9ad0c72a615edfb5f85555f5303653d8466e9f22aecd59cc4da5`.
Before disclosure BindingMT restricts these files to the producer account.
The independently reusable galectin pair has its own directory
`isobutyl-start-20261231`. The two shared manifests are in the data guide.
Review custody after the independent choices and again at reconciliation.

Use a fresh scratch directory and the same local provider versions.
Set `v` and `data` as above and `scratch` to the new directory.
Keep both the interpreter and its isolated children on the same versions.
These commands only replay saved files.

```bash
export PYTHONPATH="$PWD:$v/../docking_followup_2026-12-31:${PYTHONPATH:-}"
src="$data/independent-panel-20261231/producer"
python -B "$v/review.py" "$src/inputs" 9480f900e65efccca6e8fb426f4056b08902affc575ca49b7ac8ab40661d1e05 "$scratch/review.json"
cmp "$src/reviewed.json" "$scratch/review.json"
python -B "$v/deliver.py" "$src" "$scratch/table" "$scratch/summary.json"
cmp "$v/summary.json" "$scratch/summary.json"
cmp "$data/blind-searches-20261231/searches.json" "$scratch/table/searches.json"
python -B "$v/trace_water.py" "$data" "$scratch/trace.json"
```

For the original preparation, `freeze.py` took
`docking-workflows-20261231/results` and an empty destination path
`producer/inputs`. Keep generated models separate on repetition.
`search.py` requires the registered receipt and is unnecessary for replay.
For the galectin check use the pinned [input route](../docking_workflows_2026-12-31/README.md)
and place that checkpoint's directory on `PYTHONPATH` with the staged
PharmacophoreMT reader. `paired_start.py` takes the PharmacophoreMT data
root, directory of pinned evidence and a fresh selection path. Pass that
same path and a fourth fresh output path to run the paired control.

Linux Python 3.14.10 used `MolI_dev@3.14`, the editable suite, verified
PyUnitWizard 0.29.8 (Pint, nm, ps), MolSysMT `a76597dd3`, RDKit 2026.09.2
and Recorda 0.3.3 at `90017534`. The working source was based on
`497239f803b2f3d382e2ad88f391dd1e3293090c`. The installed metadata still
reports `0.5.0+33.g69d88cc5.dirty`. Use the accompanying source revision
and manifests for identity. Single-CPU runs on logical CPU 13 used nice
10, one native worker, no GPU, a 12 GiB ceiling and 16 GiB reserve.
The retained samples show at least 32.56 GiB available. The highest sampled
task memory was below 674 MiB. No resource stop occurred.

The [focused tests](../../../../devtools/tests/test_independent_panel.py)
and related selections passed 209 and 63 cases with 229 distinct node IDs.
The four cookbook examples executed 13 cells. `run.json` and the two
event streams preserve those selections and counts. A subsequent check
of the reports, export resources and panel receipts passed 11 tests,
adding seven distinct cases. The 71-test repeat with the historical
overlap guard added one further case for **237 distinct passing tests**
across the four selections. The previous full [4,822-test
qualification](../docking_followup_2026-12-31/README.md#source-qualification)
predates these changes. The clean export of
[11ecbf5b](https://git.uibcdf.org/MolI/bindingmt/commit/11ecbf5b8f204f56993afe9ae1d961aac7f6027d)
passed the published suite policy, Ruff, indexes, 128 resource paths
and 719 installed-test inputs. Regenerating the version file in
scratch gave `0.5.0+41.g11ecbf5b`. The exported receiver reproduced
the assembly review, projected search file and summary byte for byte.
The three evaluation decisions and the comparison matched after
separating their recorded implementation versions. The later overlap
review adds no search or reference measurement. No new full suite,
wheel, remote CI or release qualification is claimed.
