# Independent pose choices on 31 December 2026

[BindingMT #130](https://git.uibcdf.org/MolI/bindingmt/issues/130) ·
[PharmacophoreMT #214](https://git.uibcdf.org/MolI/pharmacophoremt/issues/214) ·
[Original dry searches](../independent_panel_2026-12-31/README.md) ·
[How to review choices](../../../../examples/binding_cases/pose_choices.md)

**Five first poses recovered the ligand among nine returned searches.
No later pose rescued a miss.** The [registration](../docking_workflows_2026-12-31/slots.json)
includes 18 slots. Three discontinuous backbones prevented nine runs.
The seven searches returning two poses gave three opportunities to
lose a correct first choice. No opportunity to gain was observed.
The two singletons were both correct. No executed search was empty,
failed during preparation or failed during docking.

| Target | Returned / planned | Rank 1 hits | Later only | At risk | No hit | Both filters |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| 3MQD | 3 / 3 | 0 | 0 | 0 | 3 | Three abstentions |
| 2Y71 | 0 / 3 | — | — | — | — | Unavailable |
| 4B78 | 0 / 3 | — | — | — | — | Unavailable |
| 4B35 | 0 / 3 | — | — | — | — | Unavailable |
| 5HKO | 3 / 3 | 3 | 0 | 3 | 0 | Retained three |
| 3SSJ | 3 / 3 | 2 | 0 | 0 | 1 | Retained two, chose one miss |

Both the center and directional rules kept rank one six times and
abstained on three misses. For each rule there were five retained
hits, one wrong choice, zero gains, zero losses and zero abstentions
on a hit. The first-pose control retained five hits and missed four.
All 16 poses had a positional RMSD on the registered ordered heavy
atoms in one frame without fitting or permutations. Recovery includes
2 Å. [Reconciliation](reconciliation.json) preserves all rows.

## What the commitment established

The receiver documented [access and overlap](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/b86f9988f8022064742bb3718e9d0d08756b2636/devguide/pending_proposals/fixed_pose_panel.md#consumer-review-before-selection--2026-12-31)
and [committed the choices](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/b86f9988f8022064742bb3718e9d0d08756b2636/devguide/evidence/blind_choices_20261231.json)
before release. BindingMT verified the remote commit and the three
digests below and ran that revision's `choose` command. Its output
matched the committed bytes before the producer consumed the private
archive. The [producer](outcomes.py) checked all 102 inputs, the ordered
IDs, native ranks and heavy axes. The receiver's `evaluate` command
reconciled both ledgers. A repeat reproduced the outcome and evaluation
files byte for byte. The common account cannot prove access history.

The subsequent [reference-free inspection](inspection.json) uses
`devtools.blind_handoff.inspect_choices`. It needs only the registration,
searches, choices and committed digest. The two poses differed by
2.157–5.239 Å over the seven pairs. All nine comparable decisions agreed,
including three joint abstentions. All 16 eligibility flags agreed.
Neither filter chose rank two. The inspection reports disagreement
on each pose, on the complete mask and on the chosen rank separately,
with counts and abstentions by target. The [receiver confirmation](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/161e942022657ec3bdaeea93b554e34d73a6b3ee/devguide/evidence/blind_outcomes_20261231.json)
verified every ID, heavy axis, threshold decision and rule. Both sides
obtained the same evaluator digest. The [final check](checks.json)
pins the updated producer and lists the 61 passing tests in the
follow-up selection. The receiver script ran with its optional
beartype checks disabled. The
check was added after this first disclosure and ran before the repeat.
For a new registration inspect diversity and agreement before disclosure.
Retain every slot even if all choices agree.

These cases do not demonstrate a benefit of directional selection.
Both middle-stratum targets were unavailable. Seeds within a pocket are
correlated. The receptor states, known pocket and rigid conformer limit
transfer. Sequence, skeleton and donor comparisons leave pocket and series
independence unresolved. Keep this dry panel separate from
[water interventions](../water_methods_2026-12-31/README.md).

## Receipt and replay

| File | SHA-256 |
| --- | --- |
| Registration | `cd41d3c42c9f4b3c699dc09f8a96a78dd5ed2fdde63d48785aa5dba0f25c07cf` |
| Searches | `691bd4ce32780634ef6212916f7176b41cec8003583a7e249ae3507a1f4bac90` |
| Choices | `249690775fa9ec31b439eb7ec620e7dc1c3e3cdc5f5f7a05c918d4c50ed1585a` |
| RMSD ledger | `d5d6d71f87a859496442b1fb0969f45503c9845e1d74df9842710b37ed147d61` |
| Receiver comparison | `08eeaf7a8831c09d4804a151575d062d96267d8217c5b00635418416ae91bdd3` |

BindingMT delivered only `blind-outcomes-20261231/outcomes.json` and its
manifest through the [shared store](../../../shared_development_data.md).
PharmacophoreMT owns its downstream analysis. Keep original captures
and private correspondence with the producer. Review both exchange
files and the producer archive on the next protocol or custody review.
Use the [same local environment](../water_methods_2026-12-31/README.md#local-replay)
and a fresh `scratch`. Run from BindingMT. Neither command starts Vina.

```bash
v=devguide/validation/data/panel_outcomes_2026-12-31
p="$v/../independent_panel_2026-12-31"
reg="$v/../docking_workflows_2026-12-31/slots.json"
data=/fast_data_2/MolI/bindingmt/local_data
searches="$data/blind-searches-20261231/searches.json"
ref="$data/blind-outcomes-20261231/outcomes.json"
rev=b86f9988f8022064742bb3718e9d0d08756b2636
digest=249690775fa9ec31b439eb7ec620e7dc1c3e3cdc5f5f7a05c918d4c50ed1585a
git -C ../pharmacophoremt show "$rev:devtools/blind_redocking.py" > "$scratch/reader.py"
git -C ../pharmacophoremt show "$rev:devguide/evidence/blind_choices_20261231.json" > "$scratch/choices.json"
python -I -B "$scratch/reader.py" choose "$reg" "$searches" "$scratch/recomputed.json"
cmp "$scratch/recomputed.json" "$scratch/choices.json"
python -I -B "$scratch/reader.py" evaluate "$reg" "$searches" "$scratch/check.json" \
    --choices "$scratch/choices.json" --digest "$digest" --outcomes "$ref"
cmp "$v/reconciliation.json" "$scratch/check.json"
```

Only a producer with the restricted original archive can repeat this step.

```bash
export PYTHONPATH="$PWD:$p:$v/../docking_followup_2026-12-31:${PYTHONPATH:-}"
python -B "$v/outcomes.py" "$data" "$scratch/choices.json" "$scratch/measured.json" "$scratch/inspection.json"
cmp "$scratch/measured.json" "$ref"
cmp "$scratch/inspection.json" "$v/inspection.json"
```
