# OpenMM endpoint feasibility probes

These probes are companions to the [free-energy design](../../../binding_free_energy_design.md).
The [receipt](receipt.json) records the exact recipes, input digests,
OpenMM and PyUnitWizard identities, observed energies and resource use.

## Synthetic three-system check

The [synthetic probe](openmm_gbsa_probe.py) builds a two-particle complex
and its two one-particle subsets. At three separations it evaluates the
nonbonded mechanical and GBSA groups using the OpenMM Reference platform.
It compares the mechanical differences with the analytical Coulomb and
Lennard-Jones pair calculation and the isolated GBSA energies with the
single-particle OBC2/ACE expressions. The original System XML digests
are checked before and after evaluation.

```bash
OPENMM_CPU_THREADS=1 python -B openmm_gbsa_probe.py
```

## AMBER input check

The [AMBER probe](amber_input_probe.py) reads the two pentalanine fixture
files from MolSysMT, strips water in a new copy and applies the declared
`mbondi2` radii. It evaluates the 62-atom solute at one supplied frame
and checks the agreement of the two OpenMM charge arrays. Use the input
identities in the receipt to recover both fixture files. The output path
must be new. Run from this evidence directory.

```bash
bmt_fixture=/path/to/molsysmt/molsysmt/data
bmt_probe_output="$(mktemp -d)"
OPENMM_CPU_THREADS=1 python -B amber_input_probe.py \
  "$bmt_fixture/prmtop/pentalanine.prmtop" \
  "$bmt_fixture/inpcrd/pentalanine.inpcrd" \
  "$bmt_probe_output/dry.prmtop"
```

The original `mbondi` input gave an OBC2 parameter advisory in an
exploratory import. The final witness uses the attributed dry `mbondi2`
copy and retains the generated nonbonded forces. It is an input and
energy-evaluation control for a single solute.

## Force inspection on 2026-12-02

Rebuilding the same dry topology with the probe's OpenMM 8.6.1
`createSystem` arguments identified the force carrying the ordinary
12–6 pairs. All 62 `NonbondedForce.getParticleParameters` epsilons
were zero. The `CustomNonbondedForce` evaluated `(a/r⁶)² − b/r⁶` with
`a` and `b` from the `acoef` and `bcoef` tables. Its 310 excluded
atom pairs matched the exception pairs in `NonbondedForce`, which keeps
the explicit 1–4 parameters. The native
`GBSAOBCForce.getSurfaceAreaEnergy()` returned 2.25936 kJ mol⁻¹ nm⁻².

To reproduce, verify the generated `dry.prmtop` against the
[recorded SHA-256](receipt.json), then inspect the forces on the `system`
constructed in the AMBER probe above. Use `getEnergyFunction()` and
`getTabulatedFunctionName(i)` for the expression and tables. Compare the
unordered atom pairs from `getExclusionParticles(i)` and
`getExceptionParameters(i)[:2]`. This inspection required one logical
CPU and 0.41 s wall time with 120,064 KiB peak RSS. It evaluated
the parameter representation before creating a Context.

## MolSysMT provider operations on 2026-12-02

BindingMT checked the public operations needed for a single-trajectory
endpoint on Linux with Python 3.14.10 and OpenMM 8.6.1. The local MolSysMT
checkout at `84cc7e2c` had the same tracked runtime files as the
[published source](https://git.uibcdf.org/MolI/molsysmt/src/commit/4326f837d9d8d6cbd3643fc4a4e4b933e571b8d3/molsysmt).

| Operation | Input and measured result |
| --- | --- |
| Compose declared maps | Two `molsysmt.atom_map@1` reports had output-to-source axes `[2, 0, 3, 1]` and `[2, 1, 0]`. `msm.element.atom.compose_atom_maps` returned role-to-source `[3, 0, 2]` and source-to-role `[1, -1, 2, 0]`. |
| Read ordered positions and state | A four-atom H5MSM 1.0 held two structures with coordinates `np.arange(24).reshape(2, 4, 3) / 10` nm, each assigned to state 0. After `msm.h5msm.read`, `msm.get` with `element="atom"`, `selection=[3, 0, 2]`, `structure_indices=[1, 0]` and `coordinates=True` returned all 18 expected components in the requested order. Querying `structure_chemical_state_index=True` returned `[0, 0]`. |
| Evaluate a live model | Two particles shared a harmonic bond with equilibrium length 0.1 nm and spring constant 100 kJ mol⁻¹ nm⁻². A separate force added 1.25 kJ/mol. The two forces had distinct groups. After `msm.convert` to a Reference Context, `msm.set` applied separations of 0.2 and 0.3 nm. For each, the per-force terms from `msm.molecular_mechanics.get_potential_energy(..., decomposition=True)` summed to the separately queried total, 1.75 and 3.25 kJ/mol respectively. |

The AMBER check used the original 5207-atom `pentalanine.prmtop` identified
in the [input receipt](receipt.json). Selecting its first water (atoms
`[62, 63, 64]`) in the file-to-reader conversion still returned 5207 atoms.
Writing that selection through `msm.extract` raised `NotImplementedMethodError`.
Converting the full reader to `openmm.System` with defaults produced a
model without a GB force. Supplying `implicit_solvent="OBC2"` to that
conversion raised `TypeError`. The two provider issues contain the
reproduction and the requested first molecular case.
[AMBER selection defect](https://git.uibcdf.org/MolI/molsysmt/issues/710) ·
[Mapped AMBER model proposal](https://git.uibcdf.org/MolI/molsysmt/issues/711).

The coordinate, energy and AMBER checks took 2.32 s and 256,868 KiB
peak RSS. The map check took 0.86 s and 98,748 KiB. Both ran on one
logical CPU at low priority with a monitored 13 GiB host reserve.
These controls cover molecular operations. The three-model protein–ligand
endpoint still needs matched parameter files and an independent energy
reference. [BindingMT ownership record](https://git.uibcdf.org/MolI/bindingmt/issues/67).
