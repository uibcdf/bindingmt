# Static L99A controls on 181L and 187L

[BindingMT #67](https://git.uibcdf.org/MolI/bindingmt/issues/67) ·
[Registered comparison](../../../mm_gbsa_openmm_study.md#next-comparison-on-the-two-crystals) ·
[Terminal choices](../free_energy_tail_2026-12-14/README.md)

## Four all-atom relaxations

All four complexes reached the requested force criterion. The
two starting Val111 rotamers remained distinct. The 187L χ₁ change
was about 21° at both lengths. Keep starting geometry and sampling
separate when comparing these ligands. One endpoint per case cannot
establish an equilibrium preference, binding free energy or the
uncertainty of a ligand contrast.

| Crystal | Protein residues | Iterations | RMS force (kJ mol⁻¹ nm⁻¹) | Protein RMSD (Å) | Ligand RMSD (Å) | Pocket RMSD (Å) | Val111 χ₁ (degrees) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 181L, benzene | 164 | 206 | 5.704 | 0.352 | 0.405 | 0.260 | −173.44 → −175.89 |
| 187L, p-xylene | 164 | 202 | 5.412 | 0.371 | 0.408 | 0.319 | −35.01 → −55.88 |
| 181L, benzene | 162 | 237 | 5.524 | 0.402 | 0.562 | 0.301 | −173.44 → −178.06 |
| 187L, p-xylene | 162 | 189 | 5.713 | 0.368 | 0.403 | 0.320 | −35.01 → −56.52 |

No protein–ligand pair reached the overlap threshold before or after
relaxation. The Lys162 screen went from six to two hits in 181L and
from two to two in 187L for both lengths. The final pairs were
162 HZ2–159 OD1 and 162 H–158 O. Both modeled tails went from zero
to one hit, 163 H–159 O. All these final witnesses involve hydrogen.
This elemental-radius screen alone cannot classify a hydrogen bond
or assign an energetic penalty.

The initial pockets contain 37 and 42 heavy atoms for 181L and 187L
respectively at both lengths. The protein fit uses 1306 atoms at
164 residues and 1290 at 162. Ligand RMSD uses six carbons for
benzene and eight for p-xylene. Each RMSD compares a relaxed
structure with its own input. Differences between these RMSDs
do not give the distance between the two relaxed poses.

## Comparing the terminal choices directly

As an additional sensitivity check, fit the 162-residue variant to
the 164-residue variant on the 1280 heavy atoms of residues 1–161.
Exclude Lys162 from this fit because its terminal chemistry differs.
Require the same ordered group and atom labels on the common axes.
The initial ligand and pocket coordinates agree within 10⁻¹⁵ nm
after this fit. The two lengths give the following distances after
relaxation, evaluated on the unrounded H5MSM coordinates.

| Crystal | Common protein RMSD (Å) | Ligand RMSD (Å) | Pocket RMSD (Å) |
| --- | ---: | ---: | ---: |
| 181L | 0.0944 | 0.1850 | 0.0701 |
| 187L | 0.0494 | 0.0085 | 0.0110 |

The larger difference in this pair of benzene poses warrants keeping
the sensitivity control. The comparison cannot isolate a causal effect
of the two terminal residues from local relaxation or quantify sampling
error. The primary computational model remains the deposited sequence
with its final two residues modeled.

## Engine agreement

The 12 AMBER coordinate files had maximum absolute rounding below
5.0 × 10⁻⁹ nm. Both decoded partners matched the corresponding complex
particles exactly in every case. The table reports **sander minus
OpenMM Reference** in kJ/mol. The maxima are absolute differences
across the three roles. Each signed error is the difference between
engines on the same complex-minus-partners contrast.

| Crystal | Residues | Max MM | Max polar GB | Signed MM error | Signed polar GB error |
| --- | ---: | ---: | ---: | ---: | ---: |
| 181L | 164 | 0.83854 | 0.34365 | −0.000029 | −0.000756 |
| 187L | 164 | 0.83758 | 0.34677 | +0.000500 | −0.000834 |
| 181L | 162 | 0.83094 | 0.33544 | +0.000866 | −0.000681 |
| 187L | 162 | 0.82508 | 0.34140 | +0.001225 | −0.000768 |

All 24 role checks and eight signed checks passed. Cancellation
reduces the offsets in the signed quantities. The independent
engine check covers MM and polar OBC2 only. ACE remains a separate
OpenMM observable.

## Protocol and coverage

The starting coordinates come from the [H-only records](../free_energy_tail_2026-12-14/README.md).
The [parent preparations](../free_energy_parents_2026-12-14/README.md)
supply the observed chain parameters. Each case has a single chemical
state and one frame. The two lengths share a crystal and an assay.
Keep 164 residues as the primary computational choice and 162 for
sensitivity. The modeled Asn163 and Leu164 and the common HIP31 state
remain assumptions. The exact assay termini are unresolved.

1. [relax.py](relax.py) checks both pinned input directories, the
   H-only handoff and the three imported model reports. It calls
   MolSysMT's [direct minimization](https://git.uibcdf.org/MolI/molsysmt/issues/756)
   with the unmodified imported complex. All particles can move.
   The CPU preset uses OpenMM L-BFGS, one thread, OBC2/ACE,
   unconstrained, no cutoff, at most 1000 iterations, RMS force target
   10 kJ mol⁻¹ nm⁻¹. The starting energy must reproduce the H-only
   final energy within 10⁻⁵ kJ/mol. The saved H5MSM must preserve every
   returned position and admit the same mapped parameters. Retain
   unconverged outcomes separately, including the engine stop reason.
2. MolSysMT fits the entire complex to the initial protein heavy atoms
   by their original indices. Measure protein, ligand and pocket RMSD
   after that one fit, without ligand symmetry permutations. The pocket
   retains the protein heavy atoms within 5 Å of a ligand heavy atom
   at the start. Measure Val111 χ₁ on N–CA–CB–CG1. Repeat the Cartesian
   steric checks with H included, elemental vdW radii, overlap ≥0.04 nm
   and exclusion through three covalent bonds. Count the ligand interface,
   Lys162 against all and, if present, the added residues against all.
   The last two screens can share pairs.
3. [engines.py](engines.py) uses [MolSysMT's AMBER export](https://git.uibcdf.org/MolI/molsysmt/issues/757)
   and its independent readback. Limit ASCII rounding to 5.1 × 10⁻⁹ nm
   per coordinate. Require each decoded partner to equal its exact
   projection from the decoded complex. Both engines use the decoded
   geometry. The H5MSM and separate manifest in each engine directory
   track that rounding. No partner relaxation is allowed.
4. Run BindingMT's grouped experimental endpoint on OpenMM Reference.
   Recheck both parameter inheritances under each profile. Use MolSysMT's
   polar companion to isolate OBC2. Record ACE separately. Apply the
   [frozen prescription](../free_energy_lysozyme_2026-12-02/prescription.json)
   and [same input](../free_energy_lysozyme_2026-12-02/sander.in) to
   AmberTools 24.8 sander. For MM and polar GB individually require
   absolute differences ≤2 kJ/mol on each role and ≤0.03 kJ/mol on
   complex minus receptor minus ligand. The role test catches equal
   biases that cancel in the subtraction.

[controls.py](controls.py) translates each whole system by
(1, −0.5, 0.25) nm and then shifts the ligand alone by 1 Å.
The receptor fit should remove the first motion and retain the
second to within 10⁻¹⁰ nm. [reopen.py](reopen.py) re-reads the
endpoint, mapped positions and original sander logs, repeats the
subtractions and challenges the checks by swapping two ligand
coordinates, adding a common 3 kJ/mol MM offset to complex and
receptor, and adding 0.1 kJ/mol to ligand MM alone.

## Replay on Ixtlilton

Use the three named directories under [shared storage](../../../shared_development_data.md).
The files are retained for BindingMT development and independent checks.
Keep the shared copies read-only during use. Verify all three manifests.
The scripts check the two input manifests against their pinned hashes
before accessing a case.

```bash
root=/fast_data_2/MolI/bindingmt/local_data
case_dir=devguide/validation/data/free_energy_static_2026-12-15
receipt="$root/mmgbsa-static-181l-187l-20261215"
(
    cd "$receipt" &&
    echo 'f1e3f3f2b574b32f04e53def290944aa1f701e828c8e01b847a9256be2702041  SHA256SUMS' | sha256sum -c - &&
    sha256sum --quiet -c SHA256SUMS
) || exit 1
python "$case_dir/relax.py" "$root" "$receipt/static" --verify
python "$case_dir/reopen.py" "$root" "$receipt"
python "$case_dir/controls.py" "$root" "$receipt/static" | cmp - "$receipt/controls.json"
```

The first readback re-evaluates the geometry and the convergence
classification. The second verifies the engine files and repeats the
arithmetic on the saved terms. Neither reruns the minimizer or sander.
For a new run, use fresh output paths. Place the pinned sander on PATH
and make its libraries available. Keep a single CPU thread and the
[site budget](https://git.uibcdf.org/MolI/MolI-Infraestructura/issues/1).

```bash
mkdir -p .molsyssuite
scratch=$(mktemp -d "$PWD/.molsyssuite/bindingmt-static.XXXXXXXX")
python "$case_dir/relax.py" "$root" "$scratch/static" &&
python "$case_dir/engines.py" "$root" "$scratch/engines" --static "$scratch/static"
```

Preserve the directory layout. Under each stage, `full` contains
the two 164-residue cases and `observed` the two 162-residue cases.
The stage-specific `preparation.json` files point back to the original
parameter evidence under `mmgbsa-terminal-controls-20261214/parents`
and `mmgbsa-observed-181l-187l-20261214`, respectively. The input
H5MSM files come from `mmgbsa-terminal-controls-20261214/hydrogen`.
The `run.json` in the new receipt identifies scripts and software.

BindingMT `9d2a37c6bd6e5738270fff9d0bbb89feedfdb847` supplied the runtime.
MolSysMT [`26aa3071d`](https://git.uibcdf.org/MolI/molsysmt/commit/26aa3071db2f951760d29aa0d330b8405b2805f0)
supplied the molecular operations. Both Python sources used their
own version metadata. The prebuilt native MolSysMT extension matches
the previous SHA-256. Its original build revision remains unverified.
Linux, Python 3.14.10, OpenMM 8.6.1, ParmEd 4.3.1, Pint, nm and ps.

The 15 December 2026 run used a single logical CPU at low priority
with a 16 GiB reserve. The four minimizations and matched engine
comparisons took 6 min 39 s in the transient unit. The 67 shared
files passed checksum validation and the three readbacks above
passed on the shared mount. The paired controls reproduced byte
for byte. All four swapped ligand coordinate controls and all eight
biased MM controls failed as intended. Preliminary integration probes
on the provider's draft used deliberately short budgets and stay
outside this population.

The local command `python -m pytest --receptor=llm -p no:cacheprovider
tests/test_mm_gbsa.py tests/test_reporting_protocol.py` passed all
53 tests. No full suite, hosted CI, GPU run or production sampling
was performed in this increment. BindingMT's next step is the
[solvated starting model](../../../mm_gbsa_openmm_study.md#before-starting-solvent-dynamics)
with MolSysMT. Preserve these static controls separately.
