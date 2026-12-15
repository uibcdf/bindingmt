# Binding free energies and the first OpenMM profile

The experimental OBC2/ACE estimator is implemented. See [input verification
for evaluated AMBER results](archive/amber_evidence_integrity.md) and the
[Reference receipt](releases/0.5.0_candidate.md).
The [December 14 study](mm_gbsa_openmm_study.md) reviews alternative
implementations, surface models and sampling designs. The first
follow-up compared energy query costs on the frozen p-xylene inputs.

## Recommendation

Open a BindingMT section for binding free-energy calculation and inference.
Start with **MM/GBSA on supplied snapshots**, using OpenMM for molecular
mechanics and its native OBC2/ACE implicit-solvent force. Deliver one
auditable protein–small-molecule example from prepared inputs through
per-frame energies, a summary and independent readback. Treat that example
as an experimental extension of the 0.5.0 plan with its own acceptance
evidence. MolSysMT supplies molecular-system queries, parameterized
models and reusable energy evaluation with OpenMM. BindingMT specifies
the three participants, the endpoint settings, the subtraction and the
interpretation of the estimate. The binding-domain scope is defined in the
[scientific scope](SCIENTIFIC_SCOPE.md) and the
[scientific model](SCIENTIFIC_MODEL.md).
The [implementation plan](binding_free_energy_implementation_plan.md)
sets the first input contract, acceptance steps and method order.

| Question | Result to expose | Candidate route |
| --- | --- | --- |
| How favorable is a configuration or set of bound snapshots under a declared endpoint model? | An MM/GBSA endpoint estimate and its components. Differences between compatible estimates carry the endpoint method identity. | OpenMM OBC2/ACE first. A separately qualified MM/PBSA profile can use OpenMM and APBS. |
| What is the standard binding free energy of this state pair? | Absolute `ΔG°bind` with temperature, solution conditions, standard concentration, method and uncertainty. | An alchemical bound/solvent cycle with orientational restraints and their standard-state correction. |
| How does changing A to B change binding to the same receptor? | Relative `ΔΔG°bind(B−A)` with the transformation direction, applicable states and uncertainty. | Bound and solvent transformations with explicit atom correspondence, sampling and overlap evidence. |
| What free-energy endpoint does a trained model predict? | A prediction with its target quantity, model identity, applicability and calibrated uncertainty or abstention. | Receive a concrete model with a declared training and validation domain. |

## What the first number means

For each saved complex frame, evaluate the complex `C` and the receptor
and ligand subsets `R` and `L`. Use the bound coordinates for all three
evaluations. Write `G_model(X) = E_MM(X) + G_GB(X) + G_SA(X)` for one
participant system. Report `G_model(C) − G_model(R) − G_model(L)` for
each frame and average the paired frame differences. OpenMM evaluates the
combined GB and surface-area term. The first result keeps `ΔE_MM`,
`ΔG_GBSA` and their sum. The shared bound coordinates allow inherited
intramolecular energy terms to cancel. A later profile with independently
sampled unbound states can examine conformational reorganization with its
own sampling and uncertainty analysis.
[OBC model paper](https://doi.org/10.1002/prot.20033) ·
[OpenMM GBSA force theory](https://docs.openmm.org/latest/userguide/theory/02_standard_forces.html#gbsaobcforce).

The snapshot subtraction defines an endpoint estimate with the bound
conformations, a continuum solvent model and omitted solute entropy. Its
usefulness for ranking depends on the chemical series, preparation,
dielectrics and sampling. Standard-state `ΔG°bind` requires a method that
accounts for the bound and unbound ensembles and its concentration
convention. For a reversible association described by a molar dissociation
constant, `ΔG°bind = RT ln(Kd / C°)` with `C° = 1 mol/L` when reporting
the 1 M standard state.
[Independent MM/PBSA and MM/GBSA comparison](https://pmc.ncbi.nlm.nih.gov/articles/PMC3029230/).

## First implementation

1. **Admit a jointly parameterized AMBER triplet.** Receive dry complex,
   receptor and ligand `.prmtop` files, the complete complex coordinates
   with explicit hydrogens, a known fixed chemical state, a map from each
   complex particle to its H5MSM atom and one map from each partner's own
   particle axis into the complex axis. Bind source identities,
   coordinate/frame IDs, parameter and coordinate digests,
   force fields, charge assignment and GB radius and scale provenance.
   The first profile covers one receptor, one noncovalent small-molecule
   ligand and a nonperiodic Cartesian snapshot population.
2. **Verify that subtraction compares the same model.** Require disjoint,
   complete atom coverage of the declared dry complex. Consume MolSysMT's
   checked atom maps and evidence for inherited bonded and nonbonded parameters,
   including charges, GB radii and scale factors, Lennard-Jones data,
   exclusions and 1–4 exceptions. Cross-participant covalent terms,
   missing parameters, inconsistent states and extra forces outside the
   qualified composition produce typed refusals. Include tabulated
   nonbonded terms in the provider's model report.
3. **Evaluate three mapped systems through MolSysMT.** Request the
   parameterized AMBER route with `NoCutoff`, OBC2/ACE and explicit solute
   and solvent dielectrics of 1.0 and 78.5. Start with zero added ionic
   screening and the documented ACE term. Require the provider's recorded
   model settings and matching mechanical/GB charges. Use its coordinate
   and live per-force energy queries for the three Contexts with
   independently addressable forces. Each population gets its own solvent
   cavity and effective Born radii. BindingMT sums the identified terms
   and persists molar energies in `kJ/mol` through PyUnitWizard.
   [MolSysMT AMBER proposal](https://git.uibcdf.org/MolI/molsysmt/issues/711) ·
   [OpenMM implicit solvent](https://docs.openmm.org/latest/userguide/application/02_running_sims.html#implicit-solvent) ·
   [AMBER input API](https://docs.openmm.org/latest/api-python/generated/openmm.app.amberprmtopfile.AmberPrmtopFile.html) ·
   [GBSAOBCForce API](https://docs.openmm.org/latest/api-python/generated/openmm.openmm.GBSAOBCForce.html).
4. **Return an auditable endpoint result.** The entry point is
   `bindingmt.free_energy.estimate_mm_gbsa`. Its record identifies the
   endpoint, all three prepared populations, preserved mapping, frame
   selection, evaluator version and platform, effective model settings,
   original units, per-system energies and per-frame differences. Store
   the summary in a detached, versioned record readable without OpenMM.
   A single frame yields a single observation. Report variation across
   frames separately from uncertainty of the mean and use an explicit
   correlation-aware estimator only when the sampling supports one.

This profile deliberately starts from prepared parameters. A saved H5MSM
or H5BDM can supply geometry and molecular lineage once a force-field
preparation and complete map support that geometry. Check that state
after any H placement or coordinate transformation and link the endpoint
record to the original pose and its digest. Use MolSysMT's explicit numeric
coordinate queries and `element.atom.compose_atom_maps` on its preparation
reports. The original file-to-AMBER-reader probe returned the whole
topology for a three-atom selection. MolSysMT subsequently closed that
issue and supplied [mapped OBC2/ACE import and parameter inheritance](https://git.uibcdf.org/MolI/molsysmt/issues/711)
for the three supplied files. Generating the two partner files can follow
independently.
[MolSysMT selection defect](https://git.uibcdf.org/MolI/molsysmt/issues/710) ·
[H5BDM contracts](h5bdm_implementation_plan.md) ·
[MolSysSuite responsibility map](../MOLSYSSUITE_GUIDE.md#component-responsibility-map).

## Executed feasibility checks

On Linux x86_64 with Python 3.14.10 and OpenMM 8.6.1, the Reference
platform evaluated a two-particle fixture with three separate contexts
and an explicit OpenMM/PyUnitWizard unit bridge. Each context used the
prescribed coordinates without an integration step. At 0.4 nm, the
mechanical difference was −31.553082 kJ/mol, the GBSA difference was
+30.699872 kJ/mol and the sum was −0.853211 kJ/mol. The mechanical term
matched a separate analytical Coulomb plus Lennard-Jones calculation at
all three distances. The isolated GBSA terms also matched their analytical
single-particle expressions. At 20 nm the total difference was −0.007964 kJ/mol.
The fixture checks arithmetic and API behavior.

A second probe opened the dry 62-atom pentalanine population from
MolSysMT's AMBER fixture. ParmEd 4.3.1 generated the stripped, nonperiodic
copy and explicitly assigned `mbondi2` after the original `mbondi`
parameters triggered OpenMM's OBC2 advisory. The final import verified all
62 charge pairs and retained 310 nonbonded exceptions. It evaluated a
single solute frame, including a generated `CustomNonbondedForce`. This
witness informs the AMBER admission checks for a future three-system
molecular example. Both final probes used a single logical CPU and
finished in under a second each with less than 200 MiB peak RSS.
[Native probes and receipts](validation/data/free_energy_openmm_2026-12-01/README.md).

The AMBER reader in the OpenMM 8.6.1 source at `b399af47` takes the
OBC2 radii and scale factors from the topology's `RADII` and `SCREEN`
tables. This is why the MolSysMT model report must identify both on
each particle. BindingMT also exercised ordered coordinates, composed
atom maps and live per-force energies through MolSysMT. MolSysMT's
OpenMMTools review covers force queries, restraints and thermodynamic
states for later methods.
[OpenMM AMBER reader](https://github.com/openmm/openmm/blob/b399af4725573963b46d6c1083fdcf7a37615857/wrappers/python/openmm/app/internal/amber_file_parser.py#L1150-L1177) ·
[MolSysMT review of OpenMM and OpenMMTools](https://git.uibcdf.org/MolI/molsysmt/src/commit/4326f837d9d8d6cbd3643fc4a4e4b933e571b8d3/devguide/pending_proposals/openmm_openmmtools_capability_review_20261117.md) ·
[BindingMT provider checks](validation/data/free_energy_openmm_2026-12-01/README.md#molsysmt-provider-operations-on-2026-12-02).

## Acceptance order

| Stage | Evidence to deliver |
| --- | --- |
| Numerical and input checks | Preserve the synthetic subtraction and a long-separation witness. Admit a permuted but correctly mapped triplet. Refuse a crossed map, incomplete H or particles, differing charges or GB radii, unsupported force terms, nonfinite coordinates and an inconsistent frame. Check the energy-unit bridge at the affected boundary. |
| First real example | Register a dry 3PTB AMBER triplet or prepare the documented OpenMMTools lysozyme–p-xylene candidate. Compare components against an independent evaluation using the same OBC2, radii, ACE and mechanical conventions. Record cross-implementation coverage per term and fix tolerances before execution. Reopen the detached result on a fresh installation and reproduce every frame row. |
| Scientific use | Evaluate a preregistered chemical series with comparable experimental conditions and held-out ligands. Compare endpoint rankings or matched differences with an appropriate baseline, including Vina if available under the same case definitions. Retain preparation failures, population coverage and sensitivity to model and frame selection. Use this evidence to decide the claimed application range. |

The first usable delivery is the BindingMT result, the real molecular
example and its validation, with MolSysMT selecting OpenMM through its
optional dependency route. Numerical fidelity to the declared
energy function and predictive performance for a chemical series have
separate evidence. The local runtime discovery fixes an observed
composition. Platform minima and the distribution route require the
actual installed-artifact review.
[Optional engine contract](../MOLSYSSUITE_GUIDE.md#optional-engines-and-external-methods).

## Follow-on methods

**MM/PBSA.** Reuse the same MolSysMT-mapped inputs and mechanical energy
queries. Obtain the declared radii, charges and coordinates through
MolSysMT for an optional APBS calculation in
the order and units of each participant. Compute the polar solvation
energy as the solvent charging energy minus the homogeneous-reference
charging energy, paired on identical grid center, dimensions and
spacing for each particle population. Match the homogeneous reference
dielectric to the mechanical Coulomb convention. Fix salt, temperature,
boundary and surface definitions. Add one explicit nonpolar model and
record its coefficients and any offset. Qualify an analytical ion
example, the APBS binding example, and grid refinement before comparing
to GBSA on the same snapshots. APBS was absent from the inspected local
environment.
[APBS solvation examples](https://apbs.readthedocs.io/en/stable/using/examples/solvation-energies.html) ·
[APBS binding cycle](https://apbs.readthedocs.io/en/stable/using/examples/binding-energies.html).

**Standard-state calculations.** Evaluate an existing optional protocol
such as OpenFE with OpenMM. BindingMT would supply the binding states,
study setup and provenance. Start absolute binding with one small neutral
ligand and an explicit bound/solvent cycle, restraint energies,
standard-state correction and sampled-state overlap. For relative
binding, use a pair of related ligands with the same net charge and
declare `ΔΔG°bind(B−A) = ΔG(A→B, bound) − ΔG(A→B, solvent)`.
Record per-leg estimates, replica agreement, estimator configuration
and convergence. A future network can also test cycle closure.
[Boresch et al.](https://doi.org/10.1021/jp0217839) ·
[OpenFE absolute protocol](https://docs.openfree.energy/en/v1.13.0/guide/protocols/absolutebinding.html) ·
[OpenFE relative protocol](https://docs.openfree.energy/en/stable/guide/protocols/relativehybridtopology.html) ·
[MBAR estimator](https://pmc.ncbi.nlm.nih.gov/articles/PMC2671659/).

**Model inference.** Admit the first actual endpoint and model together.
Keep weights and featurization revisions, the original assay quantity,
solution conditions, transformation to an energy scale and calibrated
uncertainty. Validate on target and chemical-series splits matched to
the proposed use. A standard-state prediction requires labels and a
conversion appropriate to those conditions. A model trained to predict
an endpoint score carries that score identity.
