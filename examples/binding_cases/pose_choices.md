# Can another pose improve the first choice?

Use a development checkout for this recipe. `devtools.pose_choices` is
a source tool for an evaluation with separate participants. The person
choosing poses sees only the approved inputs, the pose coordinates and
their original order. The person evaluating choices keeps the native
ligand positions and the correspondence. Use a separate directory and
access controls for each participant.

## First inspect a completed control

From the repository root, use the public summary of an already inspected
panel. This step needs only the standard library.

```python
import json
from pathlib import Path

folder = Path("devguide/validation/data/docking_followup_2026-12-31")
control = json.loads((folder / "replay.json").read_bytes())
print(control["submitted"], sum(len(r["poses"]) for r in control["rows"]))
print(control["opportunity"])
```

Across 24 searches and 91 poses the first pose recovered the reference
17 times. In 12 of those searches at least one alternative would lose
that recovery. In five, every returned pose recovered it, including
single returns. None of the seven misses had a successful alternative.
A new selector could only tie or lose on this control. Use an independent
panel to estimate its benefit.

## Prepare a search ledger

Run this coverage control from the root with the local suite available.
It replays the initial snapshot in which all six entries were waiting
for review. The [subsequent search inventory](../../devguide/validation/data/independent_panel_2026-12-31/summary.json)
uses the same 18 identifiers.

```python
from devtools.pose_choices import search_ledger, freeze_choices, evaluate_choices

base = folder.parent / "docking_workflows_2026-12-31"
plan = json.loads((base / "slots.json").read_bytes())
states = json.loads((folder / "admission.json").read_bytes())
assert all(not r["admitted"] for r in states.values())
slots = plan["slots"]
sources = {s["search_id"]: "not_admitted" for s in slots}
panel = search_ledger(slots, sources, protocol=plan["protocol"])
```

For a new Vina study, register the seed and settings, original frame,
atom correspondence, water policy, search box and target eligibility
before looking at the poses. After reviewing chemistry, extend each
admitted slot with `input_sha256`, a dictionary with the digests of
the prepared `receptor` and `partner` PDBQT files. Verify the water
policy and box against the frozen inputs yourself. The tool checks
the files' digests, seed, search settings, writer maps and native
order. It cannot infer the chemistry from a digest.

Replace each admitted entry in `sources` with the captured
`result.to_dict()`, using `capture_backend_inputs=True` in the
protocol. Supply `"failed"` for a failed run. Keep an actual empty
result and every short return. Send the serialized `panel` and approved
reference-free molecular inputs to the chooser. Review identifiers,
maps and input contents for information leaks first. Keep the source
captures, native positions, recovery labels and analysis private.

## Freeze the policy and choices

This example reproduces the native first-pose control. For a real
comparison, save the rule, tie handling and abstention policy before
the chooser sees any outcomes. Choose by pose ID within each search.
Use `None` for abstention and for rows without poses.

```python
choices = {
    r["search_id"]: r["poses"][0]["pose_id"] if r["poses"] else None
    for r in panel["searches"]
}
frozen = freeze_choices(panel, choices, "native-first")
```

Return `frozen` to the evaluator and commit the exact bytes privately
before disclosure. The digest detects a changed search ledger. It cannot
prove blinding or prevent a later edit to an uncommitted choice.

## Evaluate privately

Use one entry per search that returned poses. Each entry contains
`pose_indices` into the written coordinates, `reference_indices` into
the observed structure and `coordinates` with `value` and `unit` for
the selected reference atoms in that order. Use two equally long
zero-based heavy-atom maps. The evaluator owns chemical equivalence.
BindingMT uses positional RMSD in the receptor frame without fitting
or symmetry permutations. Recovery includes exactly 2 Å.

```python
references = {}  # This example has no returned poses.
outcome = evaluate_choices(panel, frozen, references)
assert outcome["opportunity"]["unavailable"] == 18
assert outcome["opportunity"]["no_recovery"] == 0
```

Keep gains and losses separate. Abstention on a returned search leaves
the opportunity observable. Failure to prepare a target leaves that
opportunity unknown. The [executable controls](../../devtools/tests/test_pose_choices.py)
include a gain, a loss, a short return, an empty search and an
abstention. [Replay the historical files](../../devguide/validation/data/docking_followup_2026-12-31/README.md)
to inspect the two ledgers and verify all 91 original measurements.

## Exchange the two tables with PharmacophoreMT

The [registered comparison](../../devguide/archive/independent_redocking_panel.md)
has a narrower [receiving format](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/e156e877fa3050bd6ddf00227170c34c9ec89213/devguide/pending_proposals/fixed_pose_panel.md#blind-receiving-contract--2026-12-31).
Use [the producer](../../devtools/blind_handoff.py) for this study.
Keep the general ledger above on the BindingMT side.

1. Supply the original registration file, the 18 source dispositions and
   a reviewed inventory for each admitted complex. Use one backend
   box and pair of prepared hashes for all seeds of a complex. Record
   each written ligand element by its input atom index. Map each eligible
   receptor donor and attached hydrogen in the same frame. Use an empty
   list for an inspected inventory with no eligible pair and `None` for
   unavailable evidence. Include `input_indices` with ordered `receptor`
   and `partner` lists from the frozen writer maps. Matching input bytes
   alone cannot detect a changed correspondence. Older inventories without
   these lists only check consistency across seeds.
2. Call `write_searches`. Send just its search file. It carries only
   eligible geometry, IDs and native ranks for the returned poses.
   Check the frame and confirm the recipient has no reference data.
3. Let the receiver commit its file of choices and independently record
   the returned SHA-256. Use `write_outcomes` with the original inputs,
   exact search and choice files, recorded digest and a private
   reference file. The producer checks the commitment before opening
   the reference path. Its outcome file contains positional RMSDs,
   matching keys and statuses. Keep the private maps and observed
   coordinates with BindingMT. When all seeds of a target share one
   reference, pass a dictionary mapping each returned target key to
   its private file path. Each file contains a single reference object.
   Files stay unopened until the commitment passes.
4. Use the [artificial exercise](../../devguide/validation/data/docking_followup_2026-12-31/blind_example.py)
   for a complete example. It uses the registered labels for format
   checks only. The artificial coordinates have no relationship to
   the six deposited complexes.

The [real search inventory](../../devguide/validation/data/independent_panel_2026-12-31/summary.json)
records every registered slot. Nine searches returned 16 poses. Two of
those searches have no second pose to choose. Nine slots remain unavailable
because the observed receptor backbones have gaps. Keep the unavailable
slots when reporting coverage. A short return is still an executed search.
See the [handoff procedure](../../devguide/validation/data/independent_panel_2026-12-31/README.md#blind-handoff)
before using these inputs.

## Check whether the choices differ

From a development checkout, use `devtools.blind_handoff.inspect_choices`
with the registration, the search export, the committed choices file and
its independently verified digest. It accepts no reference input.
See the [18-slot example](../../devguide/validation/data/panel_outcomes_2026-12-31/README.md).

```python
from devtools.blind_handoff import inspect_choices

def check_choices(registration, searches, choices, digest):
    receipt = inspect_choices(registration, searches, choices, digest)
    print(receipt["singletons"], receipt["two_poses"])
    print(receipt["comparable"], receipt["rank_disagreements"])
    print(receipt["comparable_masks"], receipt["mask_disagreements"])
    print(receipt["comparable_poses"], receipt["changed_poses"])
    print(receipt["targets"])
    print(receipt["switches"], receipt["abstentions"])
    return receipt["slots"]
```

Inspect `separation_angstrom` for the positional heavy-atom RMSD
between ranks 1 and 2 in the search frame. Two different positions
can still produce identical choices. A missing directional decision
is excluded from agreement. Two abstentions agree. Retain all slots
regardless of that review. Only after commitment use the separate
outcome file to ask whether any choice recovered the ligand.
