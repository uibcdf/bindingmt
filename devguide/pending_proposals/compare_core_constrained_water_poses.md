---
summary: Compare mapped analogue poses across fixed, restrained and free cores with named source waters.
issue: https://git.uibcdf.org/MolI/bindingmt/issues/129
status: partial
opened: 2026-12-29
closed:
verification: measured
area: [docking, scientific-validation, interoperability]
guard: tests/test_core_motion.py
normative:
blocked_by: []
supersedes: []
---

# Paired ligand poses with a mapped core and retained source waters

## What

[PharmacophoreMT #206](https://git.uibcdf.org/MolI/pharmacophoremt/issues/206)
needs sampled or refined poses to interpret its
[fixed-scaffold comparison](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/d7162ab16429af2ec6a32e97bed68238c2810569/devguide/archive/galectin_ligand_extension.md).
The [source observations](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/2e7115490f0f48be07db72682befb5e7f484596e/docs/content/validation/galectin_contact_series.md)
identify a shared water at oxygen index 19261 in frame 29. Two other
waters, 8926 and 8929, participate in the path to Trp181. Preserve those
identities even when the first water is removed.

## How

The [portable records](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/d7162ab16429af2ec6a32e97bed68238c2810569/devguide/archive/galectin_ligand_extension.md#evidence-and-replay)
make the first check possible without the trajectory. On 29 December
we verified the SDF, NPZ and JSON SHA-256 values against that record
using `git show` at `d7162ab`. Keep explicit H and distinguish SDF
coordinates in Å from frame coordinates in nm. Use the JSON map for
the first 44 atoms. For the illustrated amide combine `core` with
`amide_arm[215]`. Require the supplied reference to recover the
reported contact of atom 47 with Arg144 NH2 (source 497) at 1.58 Å
to the reported precision. Local 46 is the intended acceptor.
This intake checked file identities only.

First check a mapped, supplied parent and an analogue in a shared
receptor frame with known core displacements. Require source identities,
ordered correspondence, units, explicit modeled O,H,H groups and
the declared core treatment. Use MolSysMT for all molecular selections,
mappings and geometry. Check both a zero-motion control and a moved core
without superposition. Record RMS and maximum atom displacement. A
measurement of motion can be tested independently of a sampling engine.

The [existing fixed-water route](../../examples/binding_cases/fixed_waters.md)
keeps each source triple. [Comparison of paired results](../../examples/binding_cases/compare_fixed_waters.md)
requires the same prepared ligand on both sides. Pair retained versus
removed **within** a ligand. Keep the parent, proposed analogue and
analogue lacking the proposed acceptor as separate conditions.

## Why

A candidate can approach a donor by moving the entire scaffold. A change
in another water path is a separate outcome. PharmacophoreMT needs
coordinates and atom identities to distinguish these possibilities.

## What was refuted

The current [Vina protocol](../../bindingmt/core/protocol.py) refuses
nonempty constraints and search guidance before execution, covered by
[the backend guards](../../tests/test_backend_contracts.py). Freezing
torsions still allows a rigid translation or rotation. Selecting a
low-displacement pose after sampling leaves the search unrestrained.
Generated AD4 W sites have no source water triples.

## Scope and exclusions

No current BindingMT recipe executes the complete requested protocol.
The [1IEP transfer check](../validation/data/iep_transfer_2026-12-29/README.md)
measures a different question. Keep the existing refusal until a provider
can honor a declared constraint. Do not infer displacement benefit from
scores across different receptor water inventories.

## Measured receiver on 31 December 2026

[The paired receiver](../validation/data/docking_workflows_2026-12-31/README.md#galectin) reproduces the 47 to 497
distance, checks the protein and the three complete water axes and
measures mapped motion with [the public operation](../../examples/binding_cases/core_motion.md).
The external study keeps protein and included waters immobile. It uses
RDKit MMFF94s and SciPy L-BFGS-B with separate fixed, position-restrained
and free core choices. A 500-iteration stop keeps its coordinates and
failure status. No constraint was sent to Vina.

PharmacophoreMT can now check the 46 acceptor and the two paths in
each saved endpoint. BindingMT retains the convergence review and
the decision on a broader refinement route. [Repeating all eight free arms](../validation/data/docking_workflows_2026-12-31/extended.json)
from the original geometries under the registered 1,500-iteration
budget reproduced every earlier checkpoint exactly. Seven converged.
Isobutyl with all three waters reached the new limit with 4.159 Å
core RMS displacement. Keep this pair flagged. [The trajectory and contacts](../validation/data/docking_followup_2026-12-31/README.md#galectin)
show a 0.324 Å initial separation between H49 and H8927 in both
inventories and persistent drift only in the three-water run. [The registered paired start](../validation/data/independent_panel_2026-12-31/README.md#paired-start)
uses index 364. Both arms converged under the original 1,500 limit.
Their 4.733 and 4.484 Å core movements show sensitivity to the initial
arm. BindingMT should next define a start panel independent of water
selection before interpreting any inventory effect. PharmacophoreMT owns the independent role
and direction checks for the amide. Retain both original inventories.

## Acceptance criteria

- Check mappings and core motion on supplied poses before adopting a
  sampler. Keep the source frame, intact parent and negative control.
- For each supported treatment, document the constraint actually applied,
  paired budgets, water identities, failures and empty returns. Preserve
  unsupported treatments explicitly.
- Provide a worked comparison with independently readable pose identities,
  coordinates and maps for PharmacophoreMT. Its contact checks remain
  downstream. No new engine or automatic analogue design is requested.
