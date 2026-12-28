# 7U2Z dry redocking control, 26 December 2026

[BindingMT #100](https://git.uibcdf.org/MolI/bindingmt/issues/100) ·
[Original chemistry and interruption](../../../pending_proposals/qualify_openplbind_references.md#7u2z-dry-preparation-and-interrupted-redocking) ·
[Inputs and registration](../openplbind_7u2z_preparation_2026-11-26.json)

**One search completed, five poses evaluated, zero within 2 Å.**
Use the [saved result](#saved-result-replay) for further checks. The
original producer failed a Python equality assertion after writing the
result. A separate reader verified the saved data. No second search ran.

## Reference evidence

The observed chain B versus L7C comparison recovered all **45 original
atom pairs and 11 group pairs** within 4 Å. The public MolSysMT heavy
atom overlap screen assessed all 2,785 × 25 pairs without exclusions or
missing radii. Its maximum overlap was 0.0196994 nm. Zero pairs reached
0.04 nm. This screen uses deposited heavy atoms. The dry preparation
adds one receptor terminal oxygen before hydrogenation. The observed
shell remains separate. The deposited Tyr216 and the experimentally
selected phosphorylated sample have different provenance.

The November attempt stopped at 537,210,880 bytes of family RSS
against a 536,870,912-byte task cap with more than 38 GiB available.
It produced no poses. The later checks verified the exact original
PDBQT bytes, maps, preparation receipts, box, Vina 1.2.7 extension and
two mapped Boost libraries. These preflight checks made zero searches.
Keep this known-site, rigid, bound-geometry control separate from the
[24-search panel](../panel_diagnostics_2026-12-26/README.md).

### Chemical correspondence

The [27 December follow-up](../openplbind_chemical_references_2026-12-27/README.md#l7c-comparison)
verified the direct MolSysMT route on `95e83a3a` and two later revisions.
The original producer and comparison below retain their earlier revision.

The original CCD CACTVS template and applied H5MSM ligand agree.
Both declare C6 R at index 15 and leave 24 atom labels null.
MolSysMT `942c8483c` requires explicit metadata at every context atom
for strict matching. [MolSysMT #777](https://git.uibcdf.org/MolI/molsysmt/issues/777)
owns the transition. Replace the comparison-only conversion when a
direct provider route gives the same checks and complete correspondence.

[redock.py](redock.py) verifies the original 25-atom name map and
chemical assessment. It uses MolSysMT to convert a detached copy through
`rdkit.Mol` and back. Declared and coordinate-based CIP agree on C6 R.
The copy matches charges, elements, aromaticity, hydrogen policy, radicals
and coordinates. A direct integer-order comparison first failed on the
12 declared aromatic bonds. MolSysMT's aromatic order normalization on
another copy confirmed the same edges, types and orders including
fractional 1.5. The comparison uses the exact archived coordinates.
The prepared files and original graph remain unchanged.

Strict enumeration returned only the identity. Self RMSD was zero.
A translation of 3 Å produced 3 Å positional RMSD, outside the registered
2 Å cutoff. There is no superposition or periodic imaging. The initial
audit of a PDBQT-only input echo reported missing state IDs. The
receiver now supplies both state IDs from the verified preparation
declarations as problem metadata. The echo audit passed. Five altered inputs and an
attempted output overwrite were refused. A separate JSON readback
caught tuple versus list differences in the two reference pair lists.
The receiver now writes each pair as a two-element list and reproduces
the complete reference result after transfer.

## Reopen without searching

Use the [follow-up setup](../../../checkpoints/2026-12-26_candidate_review.md#follow-up-controls)
and its variables. The shared receipt supplies 27 files plus three
verified byte matches. These are the L7C CCD, ligand PDBQT and the empty
generated-label list. The latter uses an identical three-byte empty list
from the 0.4.0 panel. The 7U2Z declaration remains the authority for
its digest and meaning. Treat the scratch links as read-only inputs.
The expected reference SHA-256 is
`5d03e713f1847f2baed2eda70d62d9e10ea27866d5fe341a43485cd24faaa6d9`.

```bash
case_dir="$data/openplbind_7u2z_2026-12-26"
py="$target/wheel-env/bin/python"
inputs="$scratch/inputs"
python -I -B "$controls/reopen.py" "$inputs"
"$py" -I -B "$case_dir/redock.py" "$inputs" "$scratch/reference.json"
cmp "$scratch/reference.json" "$controls/reference.json"
"$py" -I -B "$case_dir/check_harness.py" "$case_dir/redock.py" "$inputs" "$scratch/reference.json"
```

[check_harness.py](check_harness.py) replaces Vina with an in-memory
echo of the ligand coordinates and dummy zeros. It tests input handling
and saved-result consistency. The echo contributes no pose or score to
the scientific record. The original case files retain their custody.

## One admitted search

On 26 December the registered Vina 1.2.7 search used one CPU,
the original dry rigid inputs and the observed L7C bounds plus 8 Å
per side. Seed 7126, exhaustiveness 2, five requested poses and a
3 kcal/mol window stayed fixed. The process took 10.02 s of its 180 s
budget and reached 620.4 MiB of sampled cgroup memory. November's limit
applied to family RSS, a different measure. The plan SHA-256 remains
`73de2fee58bde2d50c7ce51256e13e0b1f4d6302e96391231b75e51f510a847f`.

**The first pose was also the closest.** All five poses retained C6 R.
The 25 heavy atoms had one admissible mapping, so raw and
symmetry-corrected RMSDs agree without fitting or imaging. Counts
below give all direct contacts within 4 Å followed by the number
also present among the 45 observed atom pairs or 11 group pairs.

| Rank | Vina (kcal/mol) | Both RMSDs (Å) | Atom pairs, total / retained | Group pairs, total / retained | Maximum overlap (nm) |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | −9.453 | 2.22006 | 49 / 20 | 13 / 9 | 0.024824 |
| 2 | −9.354 | 6.50127 | 38 / 1 | 10 / 8 | 0.005379 |
| 3 | −7.860 | 6.81475 | 21 / 5 | 9 / 5 | 0.009789 |
| 4 | −7.720 | 6.37422 | 26 / 0 | 11 / 7 | 0.022177 |
| 5 | −7.282 | 7.68479 | 24 / 0 | 10 / 1 | −0.000386 |

The screen for each pose covered 69,625 cross-partner pairs and
found zero overlaps at 0.04 nm. Neither first-pose nor any-returned
recovery passed. Changing the order cannot recover this geometry.
Keep this one bound-geometry experiment separate from the frozen
panel. It cannot distinguish search limitations from the dry model
or support an affinity claim. Review the three proximal waters and
Tyr216 state before proposing an independent sensitivity test.

## Saved result replay

The original `redock.py --search` wrote the reference, request and
five-pose result, then exited 1 at the comparison of the in-memory
and restored dictionaries. There is **no producer receipt**.
BindingMT saves the native [engine information](../../../../bindingmt/engines/vina.py)
from `v.info()`. The `metadata_check.py` probe confirmed it returns a tuple
for the weights and JSON stores a list. Those containers compare
unequal in Python. All seven values agree with the recorded engine
weights and each pose's score definition. The probe reproduced this
type difference independently. It cannot enumerate every in-memory
difference in the terminated producer.

[receive_saved.py](receive_saved.py) pins the three file hashes,
rechecks the recipe, protocol, seed, box, PDBQT bytes, pose order,
state IDs, energy columns and result audit, then reproduces the
entire saved JSON byte for byte. It writes a separate receipt marked
`independent_readback_after_producer_assertion`. With Vina imports
blocked, a fresh process rejected a one-byte change to each input
in turn and reproduced the full evaluation. The documented readback
also refused to overwrite an existing output or to accept an unexpected
producer receipt.

| File in the [shared results](../../../checkpoints/2026-12-26_candidate_review.md#reopen-the-shared-results) | SHA-256 |
| --- | --- |
| `search/result.json` | `783a861cb5be60a777635585d9dfa74d3998db433b6892ebc090700563ac1795` |
| `readback/receipt.json` | `1e5754d457db770080d57d98fb4339724155c690ea250c34fac8d0d026ed2925` |
| `evaluation.json` | `5cfdc1b3b5a8362bd6f2205df1bd7ae28f003eb9155acdc86399fa3a0979f014` |

After the [reference setup](#reopen-without-searching), verify the
shared results and keep its `results` variable. Reassemble the three
original files in fresh scratch. The reference written by the producer
matched the control byte for byte. Keep the shared files read-only.

```bash
original="$scratch/original"
mkdir "$original"
ln -s "$results/search/result.json" "$results/search/requested.json" "$controls/reference.json" "$original/"
"$py" -I -B "$case_dir/receive_saved.py" "$inputs" "$original" "$scratch/readback"
cmp "$scratch/readback/receipt.json" "$results/readback/receipt.json"
"$py" -I -B "$case_dir/redock.py" "$inputs" "$scratch/evaluation.json" --evaluate "$scratch/readback"
cmp "$scratch/evaluation.json" "$results/evaluation.json"
```
