# Docking follow-up on 31 December 2026

Use [the cookbook](../../../../examples/binding_cases/pose_choices.md) to
separate a chooser from an evaluator. For the previous inputs and search
protocols, see the [first checkpoint](../docking_workflows_2026-12-31/README.md).
BindingMT owns this receiver and the proposals linked below.

## Search handoff

[BindingMT #130](https://git.uibcdf.org/MolI/bindingmt/issues/130)
· [Receiver](receive_choices.py) · [Control results](replay.json)
· [Development tool](../../../../devtools/pose_choices.py)

The receiver verifies the historical manifest, each original capture,
the parent digest declared by each reference and both captured inputs.
It projects a search ledger without reference positions or scores and
reopens it. The control chooses native rank one in each search. Only
then does the receiver read the private reference coordinates and maps.
The replay matched all 91 IDs, ranks, recovery flags and positional
RMSDs to 10⁻¹² Å across 24 searches. It uses BindingMT's pose RMSD with
the supplied heavy-atom correspondence in a common frame, no fitting,
no permutations and a cutoff of at most 2 Å.

| Opportunity | Searches |
| --- | ---: |
| First recovered and all returned poses recovered | 5 |
| First recovered with a failing alternative | 12 |
| Only a later pose recovered | 0 |
| No pose recovered | 7 |

The first control kept 17 successes and seven misses. Only the
[synthetic tests](../../../../devtools/tests/test_pose_choices.py)
exercise a gain and a loss. This historical control cannot estimate the
performance of a new query. Keep it apart from the
[registered study](../../../pending_proposals/independent_redocking_panel.md).
A hash binds the chosen IDs to the ledger. Access restrictions and
a separate pre-disclosure commit remain necessary for blind use.

## Blind exchange control

[BindingMT #130](https://git.uibcdf.org/MolI/bindingmt/issues/130)
· [PharmacophoreMT #214](https://git.uibcdf.org/MolI/pharmacophoremt/issues/214)
· [Producer](../../../../devtools/blind_handoff.py)
· [Test driver](blind_example.py) · [Digests and counts](blind_summary.json)

The [receiver](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/e156e877fa3050bd6ddf00227170c34c9ec89213/devtools/blind_redocking.py)
pins the exact 18 identifiers. The round trip uses only those identifiers
and the registration settings. All coordinates, input strings, choices
and outcomes in this exercise are artificial. None is a new measurement
on a registered target. No actual choice or outcome table was sent.

BindingMT checks both prepared input hashes and the effective backend
box against the per-target inventory, projects only written heavy
atoms and uses reviewed N–H or O–H coordinates. It keeps a missing
inventory distinct from an empty one. After a separate receiver process
freezes choices, verify the digest, registration, search file, statuses
and ordered pose identities before opening the reference file. Reject
changes of reference or correspondence across seeds. The outcome
projection uses ordered heavy-atom RMSD in the original receptor frame.
The recipient checks its own rules against the original search file.

Both nm and Å exports produced identical outcome and comparison bytes.
The synthetic data exercise four searches with all poses successful,
two with a success at risk, one later-only opportunity, two misses and
nine unavailable outcomes. Both alternative rules had one gain and
one loss. The script also covers short returns, an empty search,
refusals, unavailable data and a missing private measurement. These
counts test the exchange. They provide no ranking estimate.

From the repository root, point `phrepo` to the private PharmacophoreMT
checkout, `scratch` to task scratch and use an interpreter where
`-I` can import PharmacophoreMT and the verified units. Stage the
reader under its original filename. The driver checks the exact file
digest and uses fresh output paths.

```bash
v=devguide/validation/data/docking_followup_2026-12-31
git -C "$phrepo" show e156e877fa3050bd6ddf00227170c34c9ec89213:devtools/blind_redocking.py > "$scratch/blind_redocking.py"
PYTHONPATH="$PWD:${PYTHONPATH:-}" python -B "$v/blind_example.py" "$scratch/blind_redocking.py" "$scratch/artificial"
```

For real work, keep the review and private reference files outside
the exchange. Verify a trusted receiver commitment independently.
Before any scientific use, review target overlap, chemical states,
donors and ordered maps. [The recipe](../../../../examples/binding_cases/pose_choices.md#exchange-the-two-tables-with-pharmacophoremt)
describes the two roles.

## Admission

[BindingMT #2](https://git.uibcdf.org/MolI/bindingmt/issues/2)
· [Inspection](admission.py) · [Results](admission.json)
· [Ligand checks](../docking_workflows_2026-12-31/components.json)

These are six distinct deposited coordinate sets. Each author chain
covers all atoms selected as protein by MolSysMT. With no periodic
wrapping, the 4 Å heavy-atom screen found no additional non-water
group outside the receptor and the selected ligand in the asymmetric
unit. That screen cannot rule out crystal mates or missing partners.
None has protein or water H coordinates. Formal charges are missing
in each protein selection.

| Entry | Protein atoms | Ligand evidence |
| --- | ---: | --- |
| 3MQD/A/3MQ | 3,012 | Constructed with both deposited descriptors |
| 2Y71/A/CB6 | 1,040 | Constructed with both deposited descriptors |
| 4B78/A/KGG | 2,928 | Constructed with both deposited descriptors |
| 4B35/A/4ME | 1,714 | Constructed with both deposited descriptors |
| 5HKO/A/62W | 2,308 | Two compatible mappings with conflicting assignments |
| 3SSJ/A/FNU | 1,622 | Two graph matches disagree at six aromaticity flags |

Construction does not establish the state in the binding site. Resolve
receptor termini, incomplete sites, protonation, hydrogens, charges and
ligand states through reviewed MolSysMT operations. [MolSysMT #802](https://git.uibcdf.org/MolI/molsysmt/issues/802)
delivered the diagnostic on XR7. BindingMT owns the state review for
these two new ligands. For FNU, the two matches are alternative graph
mappings. For both CACTVS and OpenEye, the same six atoms (N1, C2,
N2, C4, C5 and C6) have nonaromatic flags in the CCD table but aromatic
flags in the sanitized table and descriptor. For 62W both mappings
pass, but their assignments differ. Keep both entries in the denominator
when reporting coverage of the high-bridge stratum. Freeze maps, boxes and prepared digests
for each admitted entry. All 18 slots currently have `not_admitted`.
There are no new searches, choices, or evaluated misses.

## Galectin

[BindingMT #129](https://git.uibcdf.org/MolI/bindingmt/issues/129)
· [Original protocol](../docking_workflows_2026-12-31/README.md#galectin)
· [Contact check](contacts.py) · [40 observations](contacts.json)
· [Optimizer replay](isobutyl.py) · [Trace](isobutyl.json)

Use the [PharmacophoreMT identities](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/d7162ab16429af2ec6a32e97bed68238c2810569/devtools/galectin_ligand_extension.py)
for the intact parent and methyl, amide and isobutyl controls. For each
ligand and each inventory the five observations are the start, fixed,
free and restrained endpoints at the original budget and the extended
free endpoint. These are repeated observations of one source frame.
The 484-step amide success appears in both budgets.

MolSysMT supplies minimum distances including H and Baker–Hubbard
hydrogen bonds without periodic wrapping. In every evaluated structure
look for the exact donor, hydrogen and acceptor triples. The Trp181
path uses [8926,8927,2249], [8929,8930,8926] and [1104,1115,8929].
When the third water is present, check [19261,19262,2249] and both
Arg144 donors [496,507] and [497,509] to oxygen 19261. Check those
same donors directly to the proposed amide acceptor at ligand index
46. Source indices and ligand indices belong to distinct axes.

| Amide treatment | Waters | Trp181 path | Both Arg144 routes via 19261 | Direct donor indices to 46 |
| --- | ---: | --- | --- | --- |
| Fixed or restrained | 3 | complete | complete | none |
| Fixed or restrained | 2 | complete | absent water | 497 |
| Free at extended budget | 3 | incomplete | incomplete | none |
| Free at extended budget | 2 | incomplete | absent water | 496 and 497 |

The starting amide already has a 0.825 Å H–H separation with the third
water and 1.032 Å between N47 and H509 without it. Read the contact
flags with the motion and status. Keep donor roles, the two acceptor
directions and any pharmacophore conclusion with
[PharmacophoreMT #206](https://git.uibcdf.org/MolI/pharmacophoremt/issues/206).

Both free isobutyl repeats reproduced the step-500 and final coordinate
arrays exactly. The closest initial pair, ligand H49 to water H8927,
is 0.32419 Å in both. The largest initial gradient component belongs to
that ligand H in both runs. Finite differences agree with the largest
component at every sampled iterate (central step 10⁻⁵ Å). This identifies
a shared initial clash. It cannot by itself explain different stopping
behavior.

| Waters | Core RMSD at 500, Å | At 750, Å | Last step | Final RMSD, Å | Final maximum, Å | Status |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| 3 | 2.530 | 2.125 | 1,500 | 4.159 | 8.260 | iteration limit |
| 2 | 2.011 | 2.018 | 763 | 2.018 | 4.631 | converged |

With three waters RMSD rises to 4.148 Å by step 1,000. From 1,250
to 1,500 the objective still falls by 1.745 kcal/mol and the largest
absolute gradient component ends at 0.142 kcal/mol/Å. Source atom
2270 has the greatest final displacement. With two waters the objective
changes by less than 0.001 kcal/mol after step 500. Compare changes
within each trajectory only. Register another matched start after
reviewing this contact. Retain the stopped run and both original
starts. These measurements supply no free energy or preferred analogue.

## Native decisions

[BindingMT #127](https://git.uibcdf.org/MolI/bindingmt/issues/127)
· [Replay](recording.py) · [Selected fields](recording.json)

With Vina imports blocked, ordinary calls and native Recorda capture
reproduced the prior 44-pair core report and seven-pose comparison.
Reopening each operation in the caller journal excluded both neighboring
calls. There were four and 36 descendant operations respectively. The
comparison retains five poses with a reference and two without. Three
matches are occurrences. The core summary excludes coordinates and
retains a digest of the ordered axes. Full caller journals stay private.
The editable build string in the observation predates the source edits.
Use the source revision and the [Recorda review](../../../pending_proposals/recorda_review.md)
to identify coverage. Next review the single-run water evaluator.

## Reproduction

Use [the shared data](../../../shared_development_data.md) after
checking the manifests. Set `repo` to the BindingMT checkout. Run from
an empty scratch directory in the development environment, with
the verified 0.29.8 PyUnitWizard source and metadata on the import
path, Pint, nm and ps. Preserve the 31 December MolSysMT producer
`a76597dd3dd6fb8adf6b5a955085ed9ee2563097` for the comparisons.
The [original PDB control](../docking_workflows_2026-12-31/README.md#original-pdb-fragments)
uses its own pinned provider.

```bash
d=/fast_data_2/MolI/bindingmt/local_data
a="$d/docking-workflows-20261231/results"
v="$repo/devguide/validation/data/docking_followup_2026-12-31"
export PYTHONPATH="$repo:$PYTHONPATH"
python -B "$v/recording.py" "$d" recording.json
python -B "$v/receive_choices.py" "$d/redocking-panel-0.4.0-20261201" handoff
python -B "$v/admission.py" "$a" admission.json
```

Before running the next commands, stage the [PharmacophoreMT graph
helper and three inputs](../docking_workflows_2026-12-31/README.md#replay-on-ixtlilton)
in scratch, including `devtools/__init__.py`. Only this step needs
that helper ahead of the BindingMT development tools.

```bash
pg=/fast_data_2/MolI/pharmacophoremt/local_data
export PYTHONPATH="$PWD:$v/../docking_workflows_2026-12-31:$PYTHONPATH"
python -B "$v/contacts.py" "$pg" devguide/evidence "$a" contacts.json
python -B "$v/isobutyl.py" "$pg" devguide/evidence "$a" isobutyl.json
```

Compare with the adjacent reports and use `handoff/replay.json` for
the pose control. Check any change to provider versions, operation
order or molecular data before carrying over these conclusions.

## Source qualification

[PR 126](https://git.uibcdf.org/MolI/bindingmt/pulls/126) carried the
matching ArgDigest and DepDigest guides and an earlier PyUnitWizard
guide. The synchronized copies use the current three owners. The
[unit review](../../../pending_proposals/review_python_ecosystem_policy_adoption.md#pyunitwizard-minimum-on-31-december-2026)
keeps the qualification local.

The first full run on [the previous source](https://git.uibcdf.org/MolI/bindingmt/commit/a07a9c513d9c9c2fdd30699ceabc3f59a131d547)
with the exact [PR 128 guide](https://git.uibcdf.org/MolI/bindingmt/pulls/128)
had 4,817 passes, two failures and no skips. Its isolated quickstart
interpreter lost the Vina 1.2.7 import. The viewer compared the last
bits of converted box dimensions exactly. A task-only site directory
makes the same verified Vina and unit sources available in a child with
`-I`. The contract test allows relative error up to 10⁻¹⁴ only in the
supplied center, lengths and volume. No viewer output changed.
The 119-test selection passed. A 124-test run during the proposal
update detected its stale generated index. After regeneration all 124 tests passed
with zero skips. The four cookbook cells also reproduced the saved
18-slot ledger.

A full [clean source export](https://git.uibcdf.org/MolI/bindingmt/commit/e81d8d44091058ec03117056382b7038e51d5aae)
with the exact PR 128 guide and a generated version file passed all
4,822 tests in 1,388.5 seconds, with zero skips, errors or retries.
[The merge](https://git.uibcdf.org/MolI/bindingmt/commit/a2b84ecdaa4e8c35e5d7544d56c534be4c51d226)
changed only the same guide. Pytest Receptor and JUnit counts agree.
All event files were complete with zero dropped records. Both full
runs reported 43 warnings. The repeat had 22 structural attribute
drops, eight unused mechanical parameter warnings, seven pandas
warnings, four deprecations and two PDB bond inference warnings.

Linux Python 3.14.10 in `MolI_dev@3.14`, isolated Pint nm/ps policy,
Vina 1.2.7 and PyUnitWizard 0.29.8. The Python process and its isolated
child imported the exported BindingMT `0.5.0+37.ge81d8d44`. MolSysMT
was `a76597dd3`, MolSysViewer `8407a860` and Recorda `90017534`.
This is a development environment with live siblings including a
modified TopoMT checkout. Check the per-run environment files before
drawing conclusions about a particular provider revision. The local
tests carry no wheel, hosted CI, public delivery or cross-platform claim.

The confirmed heavy-work turn ended at 14:03 CDMX. The two full runs
used one logical CPU, no GPU, a 12 GiB memory ceiling and a 16 GiB
reserve. The lowest sampled available memory was 37.92 GiB. Sampled
peaks were 1,681.54 and 1,685.45 MiB. Neither run was interrupted.
The later interchange checks cover development tools and examples
outside the default `tests/` discovery scope.

## Local evidence and review

The [shared evidence](../../../shared_development_data.md) is
`docking-followup-20261231/`. BindingMT retains it until the next
provider or protocol review and independent readback. Verify both
the manifest and every file before using a receipt.

```bash
cd /fast_data_2/MolI/bindingmt/local_data/docking-followup-20261231
echo 'c94ab50df9fc0ee21c8e58dbc3169c2221c9e274532fdbc82649a50ab82e6023  SHA256SUMS' | sha256sum -c -
sha256sum --quiet -c SHA256SUMS
```

`run.json` records source and file identities, conditions, counts
and resource samples. Compare `evidence/full` with `evidence/full8`
(JSONL, XML, log, memory trace and environment). The original
`replay8` stopped on list conversion during admission. The corrected
`admit8` completed all six entries. The first interchange harness
`interop8` stopped on a scratch path collision. The complete
`interop9` repeated the stamped recording control, verified the
whole 3K97 report without a terminal END workaround, passed 50
focused tests, ran ten cookbook cells and completed the synthetic
two-process exchange in both units. A warning about missing optional
`beartype` during the exercise limits runtime type-check coverage.

`follow/handoff/` is a historical replay plus the separate unavailable
registration. `follow/interop9/blind/` is the artificial exercise.
Both are retained for internal review only. Keep the historical
reference data with the producer. The exact source of each reader is
identified in this report. No full Recorda journals are shared.
