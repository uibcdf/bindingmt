# Initial periodic L99A models on 181L and 187L

[BindingMT #67](https://git.uibcdf.org/MolI/bindingmt/issues/67) ·
[MolSysMT #758](https://git.uibcdf.org/MolI/molsysmt/issues/758#issuecomment-15645) ·
[Sampling plan](../../../mm_gbsa_openmm_study.md#before-starting-solvent-dynamics)

## What passed on 15 December 2026

Both complexes retained their original solute parameters and pose in a
periodic water box. We used structure and chemical state 0 of the
[164-residue H-only inputs](../free_energy_tail_2026-12-14/README.md).
The [all-atom dry relaxations](../free_energy_static_2026-12-15/README.md)
remain separate numerical controls.

| Input | Dry atoms | Ligand particle indices, inclusive | Waters | Cl⁻ | All particles | Cube edge (nm) | Net charge (e) |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 181L, benzene | 2649 | 2637–2648 | 11902 | 9 | 38364 | 7.34973176 | −6.421 × 10⁻⁸ |
| 187L, p-xylene | 2655 | 2637–2654 | 11872 | 9 | 38280 | 7.34649488 | −2.064 × 10⁻⁶ |

[receive.py](receive.py) reuses the [dry admission check](../free_energy_static_2026-12-15/relax.py)
for both input manifests, the parent and both partners. MolSysMT builds the
periodic System, composes the maps and verifies the initial state. Save the
construction report separately before proceeding. The check covers the
ordered bonded terms, including impropers, and the conversion of bonds
involving hydrogen to constraints. The two reports identify 1337 and 1341
solute constraints and 11740 and 11752 ordered torsions, respectively.

The independent read-only comparison matched the two [published System
digests](https://git.uibcdf.org/MolI/molsysmt/src/commit/e2fbd869bfae0ea02559eae6ece92e599e82cc11/devguide/development_plan_0_24_0.md#verifying-the-periodic-amber-model).
Every original mass, charge, Lennard-Jones parameter and all 14410 and
14440 ordered solute exceptions matched the dry Systems exactly. The
initial positions in carrier order, after subtracting the reported
translation, differed by at most 8.88 × 10⁻¹⁶ nm in each complex and
4.44 × 10⁻¹⁶ nm on each ligand. Every addition mapped back to −1.
Removing the last chloride index from a detached copy of the generated
axis gave `mismatch/changed_atom_map` twice.

The boxes use a 1.2 nm margin, rigid TIP3P and Joung–Cheatham chloride
with no extra salt. The PME cutoff is 1 nm with error tolerance 0.0005,
dispersion correction on and switching off. The initial Systems have no
GB or ACE term. Seed 732 controls ion placement. The actual PME grid
and alpha depend on later Context creation. No solvent relaxation,
equilibration, ligand preference or free energy follows from this test.

## Replay on Ixtlilton

Use [shared storage](../../../shared_development_data.md) with both input
directories named in [the static replay](../free_energy_static_2026-12-15/README.md#replay-on-ixtlilton).
The static result directory itself is unnecessary. From the checkout, verify
the manifest before inspecting the two initial reports and four Recorda
journals. The readback checks the original inputs, operation IDs and complete
outputs. It leaves the OpenMM Systems unbuilt.

```bash
set -eu
root=/fast_data_2/MolI/bindingmt/local_data
receipt=$root/mmgbsa-solvated-181l-187l-20261215
case_dir=devguide/validation/data/free_energy_solvated_2026-12-15
(
    cd "$receipt"
    echo '49f8ee0c5b4866a7e93564552d4b017bc8eb24cac24c7c4fc71e657b23842eb0  SHA256SUMS' | sha256sum -c -
    sha256sum --quiet -c SHA256SUMS
)
for pdb in 181L 187L; do
    python "$case_dir/receive.py" "$root" "$receipt" "$pdb" --reopen
done
```

For a fresh construction, use a new output location under the
[local resource policy](../../../local_development_resources.md). Compare
the complete build and verification reports with the archived ones. The
operation IDs and timestamps in new journals will differ.

```bash
mkdir -p .molsyssuite
scratch=$(mktemp -d "$PWD/.molsyssuite/bindingmt-box.XXXXXXXX")
export RECORDA_JOURNAL_DIR="$scratch/journals"
for pdb in 181L 187L; do
    python "$case_dir/receive.py" "$root" "$scratch" "$pdb"
    cmp "$scratch/$pdb/build.json" "$receipt/$pdb/build.json"
    cmp "$scratch/$pdb/verify.json" "$receipt/$pdb/verify.json"
done
```

The shared receipt has 11 files plus its manifest. Each case holds
`build.json`, `verify.json`, both journals and `result.json` with the
source hash, ordered ligand axis, errors and negative control. Original
journal paths describe the producer. The input manifests and recipe
digests in `run.json` identify the sources needed to regenerate the
initial state. No serialized wet System or trajectory is required.

The runtime used BindingMT `6adac5755f153fa18f81b3d619276d5e357dfb32`
and MolSysMT `e2fbd869bfae0ea02559eae6ece92e599e82cc11`, each with
its own version metadata. The prebuilt native extension has the same
hash as in the static checks. Its original build revision is unknown.
The 17 Python files in the local flat Recorda layout matched the
`src/recorda` files at `90017534c0d4019111f143f5b25c0301a901bb5a`.
Linux, Python 3.14.10, OpenMM 8.6.1, ParmEd 4.3.1, Pint, nm and ps.
One low-priority logical CPU with a 16 GiB reserve took 37 and 35 s
for the two cases including readback. All shared checksums and both
relocated readbacks passed. The focused command
`python -m pytest --receptor=llm -p no:cacheprovider tests/test_mm_gbsa.py tests/test_reporting_protocol.py`
passed 53 tests. No full suite, hosted CI or GPU work ran here.

## Next control

[MolSysMT #759](https://git.uibcdf.org/MolI/molsysmt/issues/759) tracks
bounded solvent-only minimization. On a separate verified 181L build,
the local minimizer rejected `prepared_model=wet` with a missing report
map. Its fixed-particle helper also rejected constraints. Neither call
produced a minimized state. Keep both the dry-to-particle and wet-to-particle
maps. Require the original solute, including ligand, to remain fixed.
Keep mobile water constraints and report how constraints between fixed
atoms are handled on the working copy. Check initial distance deviations,
final solute displacement and the stop reason before any sampling.
