# 7U2Z dry redocking control, 26 December 2026

[BindingMT #100](https://git.uibcdf.org/MolI/bindingmt/issues/100) ·
[Original chemistry and interruption](../../../pending_proposals/qualify_openplbind_references.md#7u2z-dry-preparation-and-interrupted-redocking) ·
[Inputs and registration](../openplbind_7u2z_preparation_2026-11-26.json)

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
two mapped Boost libraries. They made **zero new native searches**.
Keep this known-site, rigid, bound-geometry control separate from the
[24-search panel](../panel_diagnostics_2026-12-26/README.md).

### Chemical correspondence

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

BindingMT will use one monitored CPU-only attempt, with a three-minute
wall limit, the site memory limits and a 16 GiB reserve. The more
permissive **resource** limit changes no scientific parameter. Use
the saved reference-derived box, seed 7126, exhaustiveness 2, up to
five poses and the 3 kcal/mol window. The plan SHA-256 remains
`73de2fee58bde2d50c7ce51256e13e0b1f4d6302e96391231b75e51f510a847f`.

Use the first command only in the new operator-confirmed turn.
Preserve every attempted output including interruption evidence.
If a result exists, examine it before considering any new attempt.
The second command opens the saved result in a new process and has
no search path.

```bash
"$py" -I -B "$case_dir/redock.py" "$inputs" "$scratch/search" --search
"$py" -I -B "$case_dir/redock.py" "$inputs" "$scratch/evaluation.json" --evaluate "$scratch/search"
```

Report first-pose and any-returned recovery, raw and symmetry-corrected
RMSD, retained observed contacts, steric overlaps and native scores
for each returned pose. Zero returned poses leave recovery undefined.
A single local case cannot establish prospective ranking or affinity.
