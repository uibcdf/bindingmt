# Terminal chemistry and hydrogen relaxation in 181L and 187L

[BindingMT #67](https://git.uibcdf.org/MolI/bindingmt/issues/67) ·
[MolSysMT #752](https://git.uibcdf.org/MolI/molsysmt/issues/752) ·
[Observed controls](../free_energy_parents_2026-12-14/README.md) ·
[Comparison design](../../../mm_gbsa_openmm_study.md#the-first-ligand-comparison)

## Decision for the pilot

Use **the deposited 164-residue sequence** with modeled Asn163 and
Leu164 as the primary computational model. Retain the charged 1–162
variant as a paired sensitivity control. [181L](https://www.rcsb.org/structure/181L)
and [187L](https://www.rcsb.org/structure/187L) each have 164 deposited
and 162 modeled residues. Both mmCIF sequences give the same missing
pair. Terminating at Lys162 places a free carboxylate at a position
internal to that sequence. Extending the chain introduces uncertainty
in the geometry of the tail. The [calorimetry record](https://pubmed.ncbi.nlm.nih.gov/7612598/)
does not establish the exact termini of the assayed material for this
review. Revisit the choice if direct sample evidence becomes available.

Keep Met1 protonated, the terminal carboxylate deprotonated, Lys162
charged on its side chain and His31 doubly protonated in both variants.
The [His31 evidence](https://pmc.ncbi.nlm.nih.gov/articles/PMC6371219/)
supports a common working assumption. No pH titration or independent
assignment of that microstate in these two samples was performed.
Retain the original Val111 rotamer in each crystal. The two variants
per ligand share one experimental observation.

## Reconstruction and controls

[construct.py](construct.py) uses the pinned [crystal register](../free_energy_lysozyme_2026-12-02/crystals.json)
and previous charge products. MolSysMT agreed on the template region in
all six alignments against [4W52](https://www.rcsb.org/structure/4W52),
[4W53](https://www.rcsb.org/structure/4W53) and [4W54](https://www.rcsb.org/structure/4W54).
All six transfers were incomplete. Asn163 lacks CG, OD1 and ND2 in all
three donors and CB in 4W53. No donor coordinates were inserted. These
deposits also have Cys at 54 and 97 where the pilot has Thr and Ala.

MolSysMT modeled the two residues from the Lys162 N, CA and C flank
using Biopython, with one backbone proposal per crystal. Both passed
the 0.18 nm heavy-atom screen. New C–N bond lengths were 0.13308 to
0.13317 nm, with trans junctions and L-like alpha carbons. The positional
uncertainty is uncalibrated. The 17 new heavy atoms include OXT. The
source maps distinguish modeled atoms from the retained crystal atoms.

A second screen used MolSysMT elemental vdW radii, overlap at least
0.04 nm, Cartesian distances and exclusion through three covalent bonds.
The original Leu164 CD1 overlapped Arg148 CD by 0.07913 nm in 181L and
0.11282 nm in 187L. MolSysMT enumerated eight Leu164 rotamers in each
case. Only CG, CD1 and CD2 of modeled Leu164 could move. Three proposals
cleared the heavy-atom checks in 181L and two in 187L. Two were common.

| Common rotamer | 181L overlaps including H | 187L overlaps including H | Larger peak (nm) |
| --- | ---: | ---: | ---: |
| tp | 0 | 1 | 0.04771 |
| mm | 1 | 2 | 0.07866 |

The exploratory choice minimizes the combined count, then the larger
peak. It uses no binding score. Keep **tp** for both ligands. This is
one possible starting structure. Further rotamers and backbone states
remain untested outside this library and geometry.

LEaP used ff14SB, GAFF2, mbondi2 and the exact original AM1-BCC MOL2
and frcmod files. Both models have nominal charge +9 e. [The original
preparation](../free_energy_parents_2026-12-14/prepare.py) verifies
standalone and joint axes, charges, radii, graphs, coordinates and
inheritance. The full-length receptor has 2637 particles. All four
partners passed, including 529 protein and six ligand impropers per
complex. Both ligand System hashes and ligand coordinates matched the
observed controls. The maximum observed coordinate error was below
9 × 10⁻¹⁶ nm. Modeled coordinates changed by less than 0.00005 nm at
PDB precision. The first and repeated builds agreed on both chemistry
reports, merge records, complex inpcrd bytes and all six System hashes.
H5MSM file hashes differed between builds. The reopened coordinates,
elements, labels and graphs matched.

Biopython warned about a NumPy division with `where` and no `out`.
Both runs produced identical finite geometry. MolSysMT reported loss
of occupancy and B factors for the PDB intermediate. Keep these fields
in the original mmCIF. The [later provider PDB fix](https://git.uibcdf.org/MolI/molsysmt/commit/3cfd7ca4be629ade61329a30d72a4088a9831117)
addresses connectivity. This receipt retains the original SDF charge
route and MolSysMT revision.

## Hydrogen-only result

[hydrogens.py](hydrogens.py) uses the imported complex with the verified
particle axis, source labels and coordinates through MolSysMT. OpenMM CPU
used one thread, L-BFGS and a limit of 120 iterations. The requested RMS
force over mobile Cartesian components was 10 kJ mol⁻¹ nm⁻¹. All four
runs converged with the heavy coordinates bitwise unchanged. The two
observed chains and the two extended chains retain their initial files.

| Crystal | Residues | Fixed | Mobile H | Iterations | Final RMS force (kJ mol⁻¹ nm⁻¹) | Lys162 pairs before → after | New tail pairs before → after |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 181L | 162 | 1296 | 1320 | 45 | 5.348 | 8 → 6 | absent |
| 181L | 164 | 1312 | 1337 | 45 | 4.880 | 8 → 6 | 0 → 0 |
| 187L | 162 | 1298 | 1324 | 67 | 4.991 | 2 → 2 | absent |
| 187L | 164 | 1314 | 1341 | 68 | 4.928 | 2 → 2 | 1 → 0 |

Each count uses the stated overlap screen against the entire complex
including H and eligible pairs within the selection. The protein–ligand
screen had zero hits before and after in all four runs. The new tail's
minimum heavy-atom distance to the ligand was 2.025 nm and 1.963 nm
respectively. These distances do not establish energetic independence.
Short Lys162–Asp159 contacts remain. Treat these as geometric evidence
and check the interaction under the force field during relaxation.
No all-atom minimum, ensemble, endpoint score or affinity ranking was
produced. Comparing total potential energies of the different atom
inventories would not estimate the effect on binding.

## Replay on Ixtlilton

Use the [shared data policy](../../../shared_development_data.md) and
[serial resource controls](../../../local_development_resources.md).
Both retained directories are needed. The readback uses OpenMM and
ParmEd without AmberTools executables.

```bash
set -euo pipefail
root=/fast_data_2/MolI/bindingmt/local_data
old="$root/mmgbsa-observed-181l-187l-20261214"
receipt="$root/mmgbsa-terminal-controls-20261214"
case_dir=devguide/validation/data/free_energy_tail_2026-12-14
for pair in "$old 97a52eddaeec8c51d4018bb02503f4a27a770dc14116e017279a5a075dbae425" \
            "$receipt 7d1d25ece7eb0af2983eb5e086cfc001e545ded97b8716803a83bfabf87bf31a"; do
    (cd "${pair% *}" && printf '%s  SHA256SUMS\n' "${pair##* }" | sha256sum -c - && sha256sum -c --quiet SHA256SUMS)
done
python "$case_dir/../free_energy_parents_2026-12-14/verify.py" "$receipt/parents"
python "$case_dir/audit.py" "$old" "$receipt" | cmp - "$receipt/audit.json"
```

Both commands passed from the shared mount. The first includes two
expected C1/C2 map rejections and rechecks both crossed receptor models.
The second repeats the steric reports with identical witness bounds,
checks model and coordinate identity and reproduces the saved JSON.
`parents/<PDB>/preparation.json` describes the unrelaxed full-length
parent. `hydrogen/{observed,full}/<PDB>/relaxation.json` binds its
own output to its input manifest. Always verify the new H5MSM digest
before reuse. The original manifest remains bound to the original bytes.

To rebuild, use the verified LEaP prefix described in the previous
receipt. Supply its `AMBERHOME` and put its bin directory on `PATH`.
No new charge calculation is needed. Run each cell serially in fresh
scratch and retire the scratch after checking it.

```bash
crystals="$root/validation-data-2026-12-04/retained-runs/bindingmt-release-040.zhFwb4/free-energy-study/lysozyme-reference/offline/crystals"
scratch=$(mktemp -d)
python "$case_dir/construct.py" "$crystals" "$old" "$scratch/parents"
for pdb in 181L 187L; do
    python "$case_dir/hydrogens.py" "$old/$pdb" "$scratch/hydrogen/observed/$pdb"
    python "$case_dir/hydrogens.py" "$scratch/parents/$pdb" "$scratch/hydrogen/full/$pdb"
done
python "$case_dir/audit.py" "$old" "$scratch"
```

BindingMT `e9253240f11e463d0b5b3cdff908a1fb77803237` and MolSysMT
`f4aec301e15503da122b6077b148b4c5e8602df5` were pinned with matching
version metadata. Python 3.14.10, Biopython 1.88, AmberTools 24.8,
OpenMM 8.6.1, ParmEd 4.3.1, Pint, nm and ps. The original build revision
of the reused MolSysMT native extension remains unverified. See
`run.json` for source hashes, producer identity and repeat checks.
The retained build preceded a check on the LEaP executable path and
a readability edit to donor loading. The repeat used the committed
script. Both ran on one logical CPU at low priority with a 16 GiB
reserve. The 53 MM/GBSA and reporting tests passed locally. No full
suite, hosted CI, release or GPU qualification is implied.

BindingMT retains both receipts for the [next controlled comparison](../../../mm_gbsa_openmm_study.md#next-comparison-on-the-two-crystals).
