# Observed-chain controls for 181L and 187L

[BindingMT #67](https://git.uibcdf.org/MolI/bindingmt/issues/67) ·
[MolSysMT #752](https://git.uibcdf.org/MolI/molsysmt/issues/752) ·
[Ligand comparison design](../../../mm_gbsa_openmm_study.md#the-first-ligand-comparison)

The two original crystals now have dry AMBER parents, inherited partners
and BindingMT preparation 0.1 manifests. **Use these files to test preparation
and identity.** Neither complex has been relaxed. No endpoint, affinity
order or sampling result was computed here. Keep these cases separate from
the [four historical p-xylene frames](../free_energy_execution_2026-12-14/README.md).

| Quantity | [181L](https://www.rcsb.org/structure/181L) | [187L](https://www.rcsb.org/structure/187L) |
| --- | ---: | ---: |
| Ligand | [BNZ](https://www.rcsb.org/ligand/BNZ) | [PXY](https://www.rcsb.org/ligand/PXY) |
| Observed atoms retained / original | 1295 / 1441 | 1297 / 1433 |
| Bonds between retained atoms | 1315 | 1317 |
| Added protein H + OXT | 1314 + 1 | 1314 + 1 |
| Added ligand H | 6 | 10 |
| Complex / receptor / ligand particles | 2616 / 2604 / 12 | 2622 / 2604 / 18 |
| LEaP close contacts, all within protein | 4 | 2 |
| Shortest reported distance (Å) | 1.380 | 1.302 |
| Ligand partial charge sum (e) | 0 | −0.000002 |

## Decisions for this control

* [The pinned mmCIF files](../free_energy_lysozyme_2026-12-02/crystals.json)
  have identical observed residues 1–162, including Thr54, Ala97 and Ala99.
  Keep all observed protein atoms and the named ligand at group index 165,
  author ID 400. Omit CL, HED and waters. Reject an omitted covalent neighbor.
  Keep each deposited Val111 rotamer and ligand pose. Preserve
  crystallographic occupancy and B factors in the originals. They are
  discarded from the ligand during hydrogen addition.
* Model a charged Met1 N terminus and charged Lys162 C terminus. LEaP
  supplies OXT. Asn163 and Leu164 in the deposited sequence remain absent.
  Use the ff14SB ASP, GLU, ARG and LYS templates and HIP31 with both ring
  hydrogens. The [His31 measurements in T4 lysozyme](https://pmc.ncbi.nlm.nih.gov/articles/PMC6371219/)
  motivate this choice. Protonation and truncation here are assumptions
  for the control. They require review for the [calorimetry series](https://doi.org/10.1021/bi00027a006).
* Declare neutral singlet ligands. Normalize the six already aromatic
  bonds through MolSysMT. Use explicit template-to-observed pairs in
  SMILES order, then add H at fixed chemical state using the RDKit
  provider. For PXY the order is `C1' C1 C2 C3 C4 C4' C5 C6`.
  In the output MOL2 the two methyl carbons are C7 and C8.
  `chemistry.json` retains the assignments and H parent pairs.
* Use SDF V2000, AM1-BCC with SQM, GAFF2 and parmchk2. SQM converged for
  both charge calculations. Use the observed coordinates for the complex.
  Check all GAFF2 types, the ring edges, complete connectivity and both
  coordinate roundings. Allow 0.000003 e for net charge rounding. Keep the
  original charges. The nominal complex charge is +9 e. Use mbondi2.
  Both frcmod files use the general improper for ca-ca-ca-ha.
* **Avoid PDB as the Antechamber ligand input for this build.** An exploratory
  `-fi pdb` run on MolSysMT output with separate CONECT rows read only
  6 and 8 bonds, warned during bond typing and assigned c1 carbons.
  We rejected both products. The SDF route preserves 12 and 18 bonds
  with the six ring carbons typed ca. Keep the SDF, MOL2 and model checks
  even when the producer exits successfully.

## What the receipt verifies

[prepare.py](prepare.py) uses MolSysMT for molecular operations and its
TLeap driver for standalone and joint exports. It verifies the declared
protein group and atom labels, ligand order, elements, coordinates and
graph against the source. The maximum absolute coordinate change on
retained atoms was 8.88 × 10⁻¹⁶ nm (rounded). The crystal map records
original atom IDs and both index directions, using −1 for absent indices.
No hydrogen or new terminal oxygen receives a crystal atom index.

MolSysMT merges the two separate exports with occurrence maps. The joint
export and H5MSM readback match the merged names, elements, group order,
graph and coordinates. The identity map relates **only** this readback
axis to the complex prmtop. State 0 identifies the prepared coordinate
carrier. Keep `chemistry.json`, the ligand files and the parameter
reports alongside it to recover chemical choices. The AMBER topology
reader uses the name HIS for the group with HD1 and HE2.

MolSysMT's public AMBER imports gave identical per-particle GB charges,
radii and screening factors for the separate and joint exports. Ligand
charges matched the MOL2 within 10⁻⁸ e. Use only the partners derived
from the complex under `derived/` for the manifest. All four inheritance
reports passed, including 523 receptor and six ligand impropers per
complex. A second preparation reproduced the SDF, MOL2, frcmod and complex
inpcrd bytes, both merge reports and all six OpenMM System hashes. AMBER
file headers include run dates.

[verify.py](verify.py) verified the two relocated manifests with
`validate_mm_gbsa_preparation`, reimported all six models and reproduced
their reports and inheritance checks. It also imported the other
receptor on each carrier. Despite different serialized hashes, all
parameters checked by the inheritance operation agreed in both directions.
An invertible exchange of ring carbon labels C1 and C2 was rejected in
each complex. Expect two corresponding MolSysMT error messages during
this negative control.

## Replay on Ixtlilton

Run from a BindingMT checkout with the pinned software below, following
the [local resource policy](../../../local_development_resources.md).
The readback needs OpenMM and ParmEd. It ran without the AmberTools
executables in the environment.

```bash
root=/fast_data_2/MolI/bindingmt/local_data
receipt="$root/mmgbsa-observed-181l-187l-20261214"
case_dir=devguide/validation/data/free_energy_parents_2026-12-14
(
    set -e
    cd "$receipt"
    printf '%s  SHA256SUMS\n' 97a52eddaeec8c51d4018bb02503f4a27a770dc14116e017279a5a075dbae425 | sha256sum -c -
    sha256sum -c --quiet SHA256SUMS
) && python "$case_dir/verify.py" "$receipt"
```

To rebuild, point `AMBERHOME` and the front of `PATH` at a working
AmberTools 24.8 installation and its bin directory respectively. Leave
`TLEAP_BIN` unset. Use a fresh output path in task-owned scratch.

```bash
crystals="$root/validation-data-2026-12-04/retained-runs/bindingmt-release-040.zhFwb4/free-energy-study/lysozyme-reference/offline/crystals"
scratch=$(mktemp -d)
python "$case_dir/prepare.py" "$crystals" "$scratch/new" &&
    python "$case_dir/verify.py" "$scratch/new"
```

The shared `run.json` records both recipe hashes, the payload sizes
and the repeated model hashes. The full directory has 49 entries in
`SHA256SUMS`, including `run.json`. Both readbacks passed after the
move to the shared mount. The 0.1 preparation digests were
`9da9a6e3f9458b1575e56fe9d5e2f5cc236981ad40771537f4a177cdf129e0a1` (181L)
and `b87fa3458ef2778a537f13959a3a24c8f52b83c1089557c366e595e55c1b23e1` (187L).

BindingMT `f6904017e48c275e47f6bac83d7242408fbd8dfd` and MolSysMT
`f4aec301e15503da122b6077b148b4c5e8602df5` ran from clean source
exports with matching version metadata. Python 3.14.10, RDKit 2026.09.2,
OpenMM 8.6.1, ParmEd 4.3.1, Pint, nm and ps. The reused MolSysMT native
extension has a recorded digest and unverified original build revision.
The conda-forge AmberTools 24.8 CPU package supplied only external
executables and data. Its Python modules were unused. The temporary
native libraries and their archive hashes are listed in `run.json`.
Each `producer.json` includes executable, force field and file hashes.
No executable or environment is retained here.

Serial checks used one logical CPU at low priority and monitored a
16 GiB reserve. All 53 tests in `tests/test_mm_gbsa.py` and
`tests/test_reporting_protocol.py` passed. No full suite, hosted CI,
GPU or release qualification was run for this increment.

BindingMT owns the [shared receipt](../../../shared_development_data.md)
through the construct review. Before scoring, reconcile the experimental
construct with the missing tail. If needed, prepare a separate full-length
control through MolSysMT. Freeze the common relaxation and sampling
protocol and compare a matched relaxed geometry in Reference and Amber
before adding the other three ligands.
