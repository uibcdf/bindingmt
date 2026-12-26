# Coverage, ordering and heavy-atom overlaps in the 0.4.0 panel

[BindingMT #8](https://git.uibcdf.org/MolI/bindingmt/issues/8) ·
[Original panel](../../../releases/0.4.0.md) · [Reader](review.py)

## Question and prescription

When a first-ranked pose misses the reference, does another retained pose
recover it? Do heavy-atom overlaps occur in recovered and missed poses,
and in the observed geometry on the same prepared receptor?

Use all 24 completed searches and all 91 archived poses. Preserve the two
cases, two arms, three seeds and both effort levels. Keep the original
result order and the registered positional RMSD ≤ 2 Å, without alignment
or symmetry correction. Classify each search as first, later only or
absent from the returned set. An absence cannot tell us what the engine
visited and discarded. Keep per-pose geometry counts separate from the
search denominator.

Check the shared manifest, evaluator, pose IDs, ranks, saved ligand
bindings and atom maps before measuring. The ligand axis is the exact
45 or 16 heavy atoms in the original RMSD order. Derive the receptor
boundary from the writer map and verified carrier indices. Screen only
cross-partner heavy-atom pairs in the saved nonperiodic frame. Use
MolSysMT elemental van der Waals radii and an inclusive sum of radii
minus distance of 0.04 nm, as in the [earlier geometric controls](../free_energy_tail_2026-12-14/hydrogens.py).
Use no exclusions between these distinct partners. Retain the raw
counts and peak, up to five witnesses and the provider's tolerance.

For each row, transfer the registered observed coordinates onto the
corresponding heavy atoms of a detached copy of frame zero. Recheck
the transfer and repeat the same screen. Hydrogen positions in these
copies are outside the screen. Require the reference results to agree
within each case. These are repeated checks of two references.
Fail the review on missing or changed inputs, an incomplete pair
domain or unresolved correspondence. Do not drop rows or alter ranks.
The threshold is a diagnostic, with no claim about affinity, valence,
stereochemistry, planarity, hydrogen geometry or physical admission.

## Reproduction

Use the [candidate installation](../candidate_2026-12-26/README.md#rebuild-the-local-installation)
and its verified MolSysMT provider `942c8483c`. Select
`$target/wheel-env/bin/python` from that installation.
Run one CPU with a fresh output path in task scratch. The reader
uses the existing molecular carriers and does not call Vina.

```bash
base=/fast_data_2/MolI/bindingmt/local_data/redocking-panel-0.4.0-20261201
python -I -B devguide/validation/data/panel_diagnostics_2026-12-26/review.py \
    "$base" "${scratch:?}/review.json"
```

The first attempt reached a six-minute wall limit before writing the
full report. It retained no scored subset. The monitor recorded at
least 56,603,188 KiB available and no memory pressure. The second attempt
restarted the complete selection with a longer time limit, saving each
row for comparison against the final report. See `panel.tsv`,
`panel_progress.py`, `review.tsv` and `review.log` in the candidate
receipt. The measurement function and acceptance checks were unchanged.

For **offline inspection** read the new shared receipt. The `summary`
groups searches and poses separately by case. Each item of `rows`
retains its original search identifiers, observed control, positional
RMSDs and per-pose steric reports. The final report matched all the
individually saved rows. BindingMT owns this evidence for review before
extending the panel or changing the screen.

```bash
set -eu
(
    cd /fast_data_2/MolI/bindingmt/local_data/panel-diagnostics-20261226
    echo '6f947220e935539e54810642e01086fabb8822aba49181ba84d5949e816ec824  SHA256SUMS' | sha256sum -c -
    sha256sum -c --quiet SHA256SUMS
    python -I -B - <<'PY'
import json
from pathlib import Path

print(json.loads(Path("review.json").read_bytes())["summary"])
PY
)
```

## Results on the frozen panel

All **24 searches and 91 poses** passed the correspondence checks.
The complete review took 386.20 seconds on one logical CPU on
Ixtlilton. No new search, rescoring or pose alignment was performed.
Each row below covers the `rigid` and `cut` arms and three seeds. The arms and
seeds are repeated measurements within one molecular case.

| Case | Exhaustiveness | First | Later only | Absent |
| --- | ---: | ---: | ---: | ---: |
| 1HSG | 1 | 2 | 0 | 4 |
| 1HSG | 8 | 6 | 0 | 0 |
| 1STP | 1 | 3 | 0 | 3 |
| 1STP | 8 | 6 | 0 | 0 |

Reordering could not recover any of the seven missed searches. The
archived poses cannot distinguish sampling from internal pruning.
Every retained recovery was already first. The effort comparison
describes these two cases under their original protocols.

| Case | Pose group | Poses | Poses with overlap | Largest overlap (nm) |
| --- | --- | ---: | ---: | ---: |
| 1HSG | RMSD ≤ 2 Å | 8 | 0 | 0.032176 |
| 1HSG | RMSD > 2 Å | 42 | 10 | 0.063395 |
| 1STP | RMSD ≤ 2 Å | 9 | 0 | 0.038064 |
| 1STP | RMSD > 2 Å | 32 | 0 | 0.032905 |

No unassessed pairs or exclusions were reported. The screen flagged
10 missed 1HSG poses. Another 32 missed poses in that case and every
missed 1STP pose were below threshold. A clean screen cannot establish
recovery. Before changing ranking, test returned-set coverage on an
independent case. Review the [interrupted 7U2Z control](../../../pending_proposals/qualify_openplbind_references.md#7u2z-dry-preparation-and-interrupted-redocking)
and its resource needs first. Keep its symmetry-corrected metric separate
from the positional comparisons here.

## Reading the overlap control

Each 1HSG screen evaluates 68,220 cross-partner heavy-atom pairs.
Each 1STP screen evaluates 57,728. The comparison tolerance is
10⁻¹² nm. Both observed controls already have a pair over the threshold.
The table reports examples from rows 0 and 12 on their own carriers.
The two oxygen radii used in each pair are 0.152 nm apiece.

| Case | Receptor and ligand names | Carrier atom indices | Distance (nm) | Overlap (nm) |
| --- | --- | --- | ---: | ---: |
| 1HSG | OD1 and O2 | 1122 and 1864 | 0.262645 | 0.041355 |
| 1STP | OH and O3 | 218 and 4473 | 0.258491 | 0.045509 |

Using any flagged pair as a rejection rule would discard both observed
controls. Interpreting an oxygen contact would require chemical state
and directional geometry. This calculation does not assign hydrogen bonds.
