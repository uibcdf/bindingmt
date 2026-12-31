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
| 3SSJ/A/FNU | 1,622 | Two-atom aromaticity conflict |

Construction does not establish the state in the binding site. Resolve
receptor termini, incomplete sites, protonation, hydrogens, charges and
ligand states through reviewed MolSysMT operations. Resolve the two
[provider conflicts](https://git.uibcdf.org/MolI/molsysmt/issues/802)
before preparing those inputs. Freeze maps, boxes and prepared digests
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
18-slot ledger. Full confirmation of this revision remains pending. No installed qualification, release or hosted CI.
