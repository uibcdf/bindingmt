# Does the hydrated search recover nicotine in 1UW6?

28 December 2026 · [BindingMT #2](https://git.uibcdf.org/MolI/bindingmt/issues/2)
· [Offline recipe](../../../../examples/binding_cases/paired_redocking.md)
· [Reference check](check.py) · [Search driver](sample.py)

**The first pose missed the 2 Å cutoff in every search.** With
`exhaustiveness=1`, each protocol produced one qualifying second
pose on a different seed. Raising only `exhaustiveness` to 8 gave
a qualifying second pose on the same seed for both protocols.
We observed a difference in returned and ranked poses in one
pocket. The experiment cannot choose a general solvent treatment.

## Measured results

All entries are positional RMSDs in Å against NCT A/1208. Within each
cell, read the original returned order from left to right. Bold entries
meet the inclusive 2 Å criterion used in the
[earlier saved-pose evaluation](../../installed_3ptb_evaluation.md).
No fit, symmetry correction or score sorting was applied.

| Effort | Seed | Dry | With generated sites |
| ---: | ---: | --- | --- |
| 1 | 123 | 2.165260, **1.509072** | 2.087998, 2.024276 |
| 1 | 124 | 2.166246, 4.533338 | 2.089129, **0.333758** |
| 1 | 125 | 2.165176, 4.832311 | 2.094653 |
| 8 | 123 | 2.167826, 4.828595 | 2.092457, 2.380066 |
| 8 | 124 | 2.166246, **1.511023** | 2.089129, **0.360863** |
| 8 | 125 | 2.167035, 4.832311 | 2.087486, 2.828110 |

- [Effort 1](effort-1.json) contains 11 poses from six completed searches.
  The dry arm recovered seed 123 only. The hydrated arm recovered
  seed 124 only. Its seed 125 returned one pose. No missing pose was
  added to the denominator.
- [Effort 8](effort-8.json) contains 12 poses from six completed
  searches. Both recovered only seed 124. Raising the effort was
  an exploratory follow-up after observing the shorter output.
- In all six pairs the hydrated first pose is closer to the crystal
  by about 0.07–0.08 Å. This small shift does not change the
  2 Å cutoff outcome. In the original seed 123 pair the
  [0.161 Å inter-pose distance](../water_probes_2026-12-28/README.md#receiving-the-hydrated-reader)
  answers a separate question. The two poses have crystal RMSDs
  of 2.165260 and 2.087998 Å.

The unit of comparison is a matched search at one seed and budget.
All use the same site, ligand and receptor. These repetitions cannot
establish general accuracy, water occupancy or binding free energy.
A failure to return a qualifying pose leaves internal engine samples
unknown. All four qualifying poses were second, so ranking matters
even in this small returned set.

## Which atoms count

The [Vina example](https://autodock-vina.readthedocs.io/en/latest/docking_hydrated.html)
supplies the ligand SDF, prepared SDF, hydrated PDBQT, receptor and
maps. The reference comes from the deposited
[1UW6 coordinates](https://www.rcsb.org/structure/1UW6). Every report
contains the reference snapshot, named source indices, hashes and
the comparison policy. Establish the map before reading any poses.

1. Check the 24 previously selected [A/B pocket Cα identities](../water_probes_2026-12-28/crystals.json)
   and their coordinates against the actual receptor, without applying
   a transform. Check all 12 deposited NCT atoms against the original
   SDF. Both comparisons agree within 0.000001 Å per component.
2. Read both SDF records through MolSysMT with `stereo_engine="rdkit"`.
   Retain the original files and exclude SD property blocks from
   the native systems. The original has formal charge zero. The
   prepared ligand has a protonated nitrogen and total charge +1.
   These are file declarations. The shared carbon is S by both CIP
   checks. The prepared nitrogen has an R assignment only in the
   prepared model. The original file is tagged 2D despite nonzero Z,
   which RDKit warns about and treats as 3D.
3. Ask MolSysMT for a SMARTS match of the heavy skeleton in each
   graph, explicitly assuming complete connectivity. A separate
   MolSysMT round trip through RDKit supplies aromatic flags for
   the Kekulé input. Check elements, charges and coordinates before
   using the matches. Each graph returns one 12-atom tuple. Read its
   columns in the reviewed `REMARK SMILES IDX` order. This matches
   the scaffold across protonation states without claiming an exact
   chemical-state isomorphism.
4. Independently check the entire retained input against the prepared
   SDF using MolSysMT distances below 0.001 Å. Every physical row,
   including H serial 14, has exactly the expected partner. The
   following table uses **one-based PDBQT serials** and **zero-based
   SDF indices**.

| PDBQT | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Prepared SDF | 0 | 1 | 2 | 3 | 5 | 8 | 4 | 6 | 7 | 9 | 10 | 11 |
| Original SDF | 7 | 6 | 10 | 11 | 8 | 9 | 2 | 1 | 3 | 0 | 4 | 5 |
| NCT A/1208 | C6 | N2 | C9 | C10 | C7 | C8 | C2 | C1 | C3 | N1 | C4 | C5 |

Use [MolSysMT's explicit reader](https://git.uibcdf.org/MolI/molsysmt/issues/807)
for generated W serials 13 and 15. Compare the projected physical rows,
identities, force-field types, charges, branch edges and model order.
After checking the torsion tree, explicitly discard it in a separate
copy for heavy-atom selection. Measure written coordinates only, without
H or W. Create coordinate-only `DockingPose` objects and use
`evaluate_redocking` with the ordered experimental coordinates and
`top_n=(1, 2)`. The position map is a checked caller declaration.
No source key or native BindingMT preparation record is fabricated.

## Conditions and scope

The [dry control](../water_probes_2026-12-28/control.json) pins common
inputs and the original two raw outputs. Use Vina 1.2.7 with AD4 maps,
one CPU, seeds 123–125, a two-pose maximum and a 3 kcal/mol window.
The dry ligand is the exact physical projection of the hydrated input.
Include the W map only with the two generated sites. Validate every
common map against [its digest](../autodock4_maps_2026-12-28/maps.json).
The two effort-1 outputs for seed 123 match the previous hashes.
The reader checks original engine output before any `dry.py` processing.
This experiment used external AD4. Water selection and comparisons
of native scores across preparations remain outside its scope.

The [subsequent fixed scoring check](ranking.md) reopened these
same poses and measured changes in ordering and first-pose RMSD.
For an independent pocket, fix the atom map, cutoff, primary effort,
pose limit, seeds and ordering policy before measuring recovery. Keep
[rotatable waters and placement during search](../../water_docking.md#comparing-the-approaches)
as separate mechanisms.

## Replay on Ixtlilton

The [cookbook](../../../../examples/binding_cases/paired_redocking.md)
requires only the two Git evaluations. The original numerical
evaluator ran from [BindingMT bad67eb7](https://git.uibcdf.org/MolI/bindingmt/commit/bad67eb7e7b4094264e5cfd499d81dbefcaa447e)
with its Git version in scratch. MolSysMT was an isolated
[1e838a157 export](https://git.uibcdf.org/MolI/molsysmt/commit/1e838a157f6e836517a00f7f5cd8987281cd4eb1)
and the verified local Rust extension from the
[reader check](../water_probes_2026-12-28/README.md#repeat-the-provider-check).
Its unstamped string is `0+unknown`. The editable BindingMT stamp in
the regression log predates this work. Use `run.json` for source
identities. No installation was modified.

The shared archive contains all raw searches, the pm/fs evaluations,
drivers, original logs, resource traces and Pytest Receptor evidence.
The [source checks](../../../../devtools/tests/test_nct_redocking.py)
pin both Git evaluations and execute all three cookbook cells.
[verify.py](verify.py) checks reference coordinates and RMSDs to
1e-10 Å, exact matched outcomes and the input declarations in
separate runs. Each run has its own version and coordinate hashes.

The initial inventory probed the strict SDF and chemistry paths.
Explicit stereo interpretation and the aromatic copy above resolved
those input requirements. The first pose selection encountered
implicit loss of the torsion tree. After the explicit tree check and
conversion, both complete measurements passed under nm/ps and pm/fs.
All **752 focused tests passed** with three attribute-drop warnings
during terminal atom addition. The earlier 170 tests overlap.
Full-suite, installed and hosted checks remain pending.

Use the [shared data root](../../../shared_development_data.md) and
`MolI_dev@3.14` on Ixtlilton. Retain the previous water, map, probe
and hydrated-reader archives. The staging script checks their
manifests and uses the pinned 1.2.7 engine, the existing MolSysMT
Git object and the shared resource SDK. Set `scratch` to a fresh
directory immediately below the checkout's `.molsyssuite/`.

```bash
saved=/fast_data_2/MolI/bindingmt/local_data/nct-20261228
(
    cd "$saved"
    echo '3dbfbd230d5311741fa13851abf2897a99de84d4f85025f49898b87679985280  SHA256SUMS' | sha256sum -c -
    sha256sum --quiet -c SHA256SUMS
)
test -d "${scratch:?Set the task directory}"
cp "$saved"/*.sh "$saved"/guard.py "$saved"/*-pm.json "$scratch/"
cp -R "$saved"/raw "$saved"/raw8 "$scratch/"
cd "$scratch"
mkdir tmp cache mpl journals evidence
```

Run these commands serially in that directory under the
[local resource limits](../../../local_development_resources.md).
The original jobs used one logical CPU at nice 10, one native worker,
12 GiB maximum, 16 GiB reserve, no GPU and bounded runtime. The
recorded guard requires the corresponding transient unit. The search
cells including map checks took 20 and 106 seconds, respectively.

```bash
bash stage.sh
bash qualify.sh replay ../..
bash recheck.sh reread ../..
```

`qualify.sh` compares the saved pm/fs measurements with the Git
evaluations and runs the regression selection. `recheck.sh` repeats
the six effort-1 searches in fresh scratch, compares the output
bytes, then evaluates **both** archived sets and runs the focused
reader tests. To regenerate the larger search separately, use the
same environment and a fresh destination.

```bash
(
    source nct-env.sh expanded ../..
    python -B -u "$NCT/sample.py" "$REF" rebuilt8 --effort 8
    diff -qr raw8 rebuilt8
)
```

For fresh pm/fs results, pass `--pm` to `check.py` with the
appropriate `--effort` and the same input paths as `recheck.sh`.
The original exports and producer scripts stay under BindingMT custody
through the next independent pocket or adapter review. The
[ranking follow-up](ranking.md) reused and verified the same raw inputs.
