# Where the first 7U2Z pose misses the reference

[BindingMT #100](https://git.uibcdf.org/MolI/bindingmt/issues/100) ·
[Original dry result](../openplbind_7u2z_2026-12-26/README.md#one-admitted-search) ·
[Analysis plan](protocol.md) · [Follow-up controls](water_screen.md)

**The first pose missed the 2 Å cutoff at 2.220 Å.** Seven of the 25 heavy
atoms contributed 78.1% of its squared displacement. They form the
fluorophenyl group. In the same pose, ligand atoms occupy space near
two deposited water oxygens. This warrants a controlled comparison of
water treatment. The original outcome remains zero recoveries in five
returned poses from one dry search.

## Position and shape

Distances below are in Å. BindingMT kept the deposited frame, the original
25-atom correspondence and rank order. The ligand was rigid. The center
column measures displacement of the unweighted center. Centered RMSD
removes translation only. Only the shape column uses a fitted ligand.
It measures how much the internal geometry changed.

| Rank | Positional RMSD | Center | Centered RMSD | Fitted shape RMSD | Fluorophenyl RMSD | Other 18 RMSD |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 2.220 | 1.574 | 1.566 | 0.000491 | 3.708 | 1.225 |
| 2 | 6.501 | 1.391 | 6.351 | 0.000492 | 7.616 | 6.012 |
| 3 | 6.815 | 2.988 | 6.125 | 0.000516 | 5.804 | 7.169 |
| 4 | 6.374 | 1.701 | 6.143 | 0.000495 | 5.395 | 6.716 |
| 5 | 7.685 | 5.479 | 5.389 | 0.000465 | 6.637 | 8.056 |

The first pose has both a center shift and a change in orientation.
Center motion accounts for 50.3% of the mean squared displacement.
The fitted shape differs by less than 0.001 Å in every pose.
C16 moved farthest in the first pose (4.507 Å). C1 moved 0.665 Å.

The last two columns are an exploratory partition using L7C F and C13–C18
versus the remaining atoms. Each uses the same unfitted coordinates.
The squared whole-ligand RMSD equals the average of the squared fragment
RMSDs weighted by 7 and 18. The fragment share and the center share
describe different partitions of the same error and cannot be added.

The authors report weaker definition of the fluorophenyl density
[around Figure 8](https://pmc.ncbi.nlm.nih.gov/articles/PMC8998611/).
All 25 observed ligand occupancies are 1.00. Mean deposited B factors
are 106.49 Å² for the seven atoms and 65.52 Å² for the other 18.
These measurements give context for the comparison. No atom was
excluded or downweighted and no density was refitted.

## Contacts in the deposited frame

The observed structure has 45 direct protein–ligand atom pairs within
4 Å, covering 11 residues. The first pose retains 20 pairs, loses 25
and gains 29. It still contacts 9 of the 11 residues. For example,
Tyr134 and Val135 each retain six exact pairs. Ile62 keeps a contact
but replaces all four observed pairs with one new pair. All five
poses lose Gly63 and Asn64 and gain Gln185. A residue match alone
can conceal a different contact geometry.

## What the fixed water positions show

The original dry receptor excludes all waters. As a separate control,
we overlaid the 67 deposited oxygen positions on each saved pose.
Each row covers 1,675 water–ligand pairs. The columns count pairs
reaching a van der Waals overlap of 0.04 nm, including equality within
10⁻¹² nm. Only four waters contributed any flagged pair. H/555 was
outside the original three-water shell.

| Geometry | H/501 | H/555 | H/556 | H/565 | Total | Maximum overlap (nm) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Observed | 0 | 0 | 0 | 0 | 0 | 0.022260 |
| Rank 1 | 0 | 0 | 4 | 3 | 7 | 0.221969 |
| Rank 2 | 0 | 0 | 3 | 1 | 4 | 0.123117 |
| Rank 3 | 3 | 0 | 4 | 1 | 8 | 0.207670 |
| Rank 4 | 4 | 4 | 5 | 8 | 21 | 0.261443 |
| Rank 5 | 4 | 1 | 4 | 6 | 15 | 0.278643 |

Every dry pose overlaps H/556 and H/565 in this overlay. The separate
protein-only screen reproduces zero flagged pairs in each geometry.
The observed water occupancies below are all 1.00. Distances are in Å.

| Water | B (Å²) | Observed nearest | Rank 1 nearest | Observed carboxamide O | Rank 1 carboxamide O | Gln185 backbone O |
| --- | ---: | --- | --- | ---: | ---: | ---: |
| H/501 | 42.41 | O1, 3.626 | O1, 2.763 | 6.453 | 6.365 | 4.720 |
| H/556 | 44.83 | F, 2.767 | F, 0.770 | 3.438 | 2.759 | 3.675 |
| H/565 | 45.78 | F, 2.992 | F, 1.809 | 5.032 | 4.420 | 4.943 |

[Figure 8c](https://pmc.ncbi.nlm.nih.gov/articles/PMC8998611/) describes
a water-mediated interaction. The [earlier geometric test](../../../pending_proposals/qualify_openplbind_references.md#7u2z-assembly-and-water-disposition)
requires a single oxygen within 3.5 Å of both the carboxamide O and Gln185
backbone O. No oxygen met both limits in the reference or any pose.
The test cannot assign the bridge, rule out a network or determine
whether waters move or exchange upon binding.

## Preparation decision

The [experimental study, section 4.1](https://pmc.ncbi.nlm.nih.gov/articles/PMC8998611/)
reports selection of phosphorylated Tyr216. The deposited chain B
model contains Tyr216 without a phosphate. Its nearest heavy atom is
17.135 Å from the observed ligand and 15.051 Å from pose 1. The
phenolic O is 20.802 and 19.666 Å away, respectively. Across the five
poses the shortest Tyr216–ligand distance is 10.566 Å. This excludes
a direct 4 Å contact on these coordinates. Indirect effects of
phosphorylation remain unassessed.

**Next decision for BindingMT.** The default
[`prepare_receptor` selection](../../../../bindingmt/preparation/receptor.py)
keeps protein and expects supplied hydrogen chemistry. First check
whether an explicit selection and export can retain the original H/501, H/556 and
H/565 waters with explicit chemical states, atom mapping, hydrogen
choices, charges and supported types. Keep the entire observed shell
to avoid choosing only the two waters implicated by the dry poses.
If that check passes, register a paired dry versus retained-water test
before searching. Keep ligand rigidity, Tyr216 state, search budget,
paired seeds, atom map and recovery threshold common. A change in ligand
flexibility or phosphorylation would need its own comparison. The
overlay alone supplies no causal, energetic or affinity conclusion.

## Reproduce the measurements

Use the local editable checkouts in `MolI_dev@3.14` on Ixtlilton.
The [reader](review.py) uses public MolSysMT operations and the original
contact calculation. It checks the two parent manifests, all inputs
used here and the independent readback. No Vina import, new preparation
or search is needed. Set `scratch` to an owned directory with a fresh
output path. Run the following from the repository root under the
[local limits](../../../local_development_resources.md).

```bash
set -eu
test -d "${scratch:?Set scratch to the task directory}"
data=/fast_data_2/MolI/bindingmt/local_data
saved="$data/openplbind-7u2z-review-20261227"
review=devguide/validation/data/openplbind_7u2z_review_2026-12-27
(
    cd "$saved"
    echo '6c1e025e5b337ebbc4590af9c97e2cb86dc5fc5cf6e252176843b2a48c124a67  SHA256SUMS' | sha256sum -c -
    sha256sum --quiet -c SHA256SUMS
)
python -I -B "$review/review.py" "$data" "$scratch/7u2z.json"
cmp "$scratch/7u2z.json" "$saved/evidence/fragment.json"
```

The 34 manifest entries include `run.json`, `evidence/software.json`, the
original measurement, the water screen and the final partition.
`evidence/fragment.json` has SHA-256
`26462e4b1a8b8aa388d0db6efa9f52825c585c195ba5d4e8cf7efc339c17ae83`.
The parent [controls and results](../../../checkpoints/2026-12-26_candidate_review.md#reopen-the-shared-results)
retain the failed producer, the independent receipt and all input hashes.

The local sources were BindingMT `9be7bd22` plus this analysis,
MolSysMT `942c8483c` and PyUnitWizard `e26492d6`. The measured script
digest is `cfba8918a550618c8b0bdc2bddb96cd1c7fdfd254cf2471e7df07e085f4cab78`.
The receipt distinguishes source commits from older editable version
labels and records the loaded native extension. The scientific runs used
Python 3.14.10, Pint, nm and ps, one low-priority CPU, no GPU and a 16 GiB
reserve. Available RAM stayed above 46 GiB during the recorded checks.

A fresh process reproduced the final file byte for byte and all earlier
measurements matched. Five one-byte alterations and an overwrite were
refused. A first launcher failed before executing the reader. An initial
index assumption failed because H41 has source index 40 on the 45-atom
hydrogenated axis. The corrected reader checks the writer map and uses
the 25 heavy atoms. The first translation test requested a missing PDB
fixture. All 12 focused tests passed after selecting frame zero of the
public H5MSM trajectory, including the [two unit policies](../../../../devtools/tests/test_7u2z_review.py).
No hosted or full suite ran. BindingMT retains the evidence with
`moli-users` access and will review it before another preparation or
replacement of the reference.
