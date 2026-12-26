# Binding Free Energies implementation plan

Introduce `bindingmt.free_energy` with an experimental MM/GBSA
operation. The first delivery is an executable protein–small-molecule
example with a matched AMBER parameter triplet, checked atom maps,
per-frame mechanical and solvation energies, and a result another
installation can reopen and reproduce. Keep this work in the
[0.5.0 plan](releases/0.5.0_plan.md#5-introduce-binding-free-energy-methods)
with its own acceptance evidence.

The [design study](binding_free_energy_design.md) records the scientific
distinctions and the executed OpenMM 8.6.1 probes. These measured
three-system arithmetic on two synthetic particles and loaded a dry
62-atom AMBER solute. BindingMT has since saved independently checked
lysozyme–p-xylene results for four bound geometries in one chemical state,
including a replay through the public MolSysMT AMBER importer. The result
is the single-trajectory endpoint estimate
`ΔE_MM + ΔG_GBSA` for the supplied bound snapshots. Record solute
entropy and the standard-state correction as omitted in this profile.
[Probe receipt](validation/data/free_energy_openmm_2026-12-01/receipt.json).

BindingMT chooses the binding states, endpoint model and sampling, combines
energies and saves the result. MolSysMT manages the molecular inputs,
maps, parameterized models, coordinates and queries to the OpenMM engine.
The live calculation uses MolSysMT's public import and inheritance check
for the three supplied AMBER inputs. The source revision used for both
operations is `0771b0d7c`. [Provider implementation](https://git.uibcdf.org/MolI/molsysmt/commit/0771b0d7c46bdaea7b096d0728f6d2be11c05515).
The [molecular reference](validation/data/free_energy_lysozyme_2026-12-02/README.md)
now reproduces the three raw p-xylene energies in OpenMM and cross-checks
MM and polar GB with AMBER. Four reordered improper torsions disqualify
the published partners from the inherited single-trajectory estimate.
AmberTools supplied a matched pair from the same complex. BindingMT recorded
ΔMM +200.077864 and ΔGBSA +1.099535 kJ/mol for structure 0. The
[matched reference and portable example](validation/data/free_energy_lysozyme_positive_2026-12-02/README.md)
give MolSysMT positive and negative inputs for its AMBER operation.
The [Ixtlilton platform comparison](validation/data/free_energy_lysozyme_cuda_2026-12-02/README.md)
established the CUDA double setup. Reusing three contexts for four
[bound-complex relaxation checkpoints](validation/data/free_energy_lysozyme_relaxation_2026-12-02/README.md)
gave endpoints from +201.18 to −81.46 kJ/mol. CPU Reference reproduced
each CUDA endpoint within 0.000173 kJ/mol, and AMBER corroborated the
mechanical and polar GB changes. A second GPU reproduced the archived
energies exactly. The public importer at MolSysMT `ab434ec69` then
reproduced all 36 archived Reference energies in order `[3, 0, 2, 1]`
and supplied the effective profile and force groups. BindingMT saved this
run through its reported-component result API. [Live importer replay](validation/data/free_energy_lysozyme_relaxation_2026-12-02/README.md#replay-through-the-public-amber-importer).
[BindingMT ownership record](https://git.uibcdf.org/MolI/bindingmt/issues/67) ·
[MolSysMT AMBER proposal](https://git.uibcdf.org/MolI/molsysmt/issues/711).

## Available on the 0.5.0 development branch

`bindingmt.free_energy.estimate_mm_gbsa` evaluates ordered fixed-state
H5MSM structures on OpenMM Reference or CUDA double. Before creating a Context, it requires
successful inheritance reports for both isolated AMBER models. It records
the three model reports, both inheritance reports and the endpoint energies
in result format 0.3. The detached reader also accepts the [0.2 Reference
results](validation/data/free_energy_lysozyme_relaxation_2026-12-02/README.md#bindingmt-live-endpoint)
and 0.1 results from `MMGBSAResult.from_components`.

The [execution guide](validation/data/free_energy_execution_2026-12-14/README.md)
uses grouped energy queries by default. `energy_query="decomposed"`
retains the per-force reduction. Reference remains the default platform.
Use `platform="CUDA"` with one explicit logical `device_index` to request
double precision through [per-context properties](https://git.uibcdf.org/MolI/molsysmt/issues/715).
Check the effective platform, device and precision for every role.

`bindingmt.free_energy.validate_mm_gbsa_preparation` verifies the four
input digests and the self-contained H5MSM 1.0 carrier. MolSysMT composes
the saved atom maps and supplies the selected coordinates and states.
BindingMT checks the receptor–ligand partition and returns each model's
ordered carrier indices. `MMGBSAResult.from_components` takes MM, GBSA
and total energies reported for those roles. It computes the paired
differences and the equal-weight summary. `save` and `read` exchange a
standalone JSON file. `verify_inputs` separately checks relocated files.
[Runnable example](../examples/mm_gbsa_components.py) ·
[Numerical and readback evidence](validation/data/free_energy_reported_2026-12-02/README.md).

The manifest explicitly selects `bindingmt.mm_gbsa.obc2_ace@1` and names
the model format, fixed chemical state, four input digests, three
MolSysMT maps and the chemical-state, parameterization and model evidence.
The result preserves those declarations, the BindingMT producing version,
the evaluator and its energy source ID and digest. Each supplied energy block has
an explicit molar energy unit. At receipt, per-system totals must agree
with MM plus GBSA within 10⁻⁸ kJ/mol or relative tolerance 10⁻¹².
The separately subtracted total must agree with the sum of the differences
within 3 × 10⁻⁸ kJ/mol or the same relative tolerance. These thresholds
check internal arithmetic. The detached reader verifies the original digest
and preserves the persisted numbers. It allows roundoff of 10⁻¹⁴ kJ/mol
or 10⁻¹⁵ relative when recomputing differences and statistics. The real-case
comparison uses the [preregistered absolute tolerances](validation/data/free_energy_lysozyme_positive_2026-12-02/prescription.json).
[Example manifest](validation/data/free_energy_reported_2026-12-02/inputs/preparation.json).

## 1. Register the first molecular example

Start with one dry, noncovalent protein–ligand complex in a verified
chemical state and Cartesian frame. Use the mapped 3PTB system if its
all-atom AMBER parameterization and independent numerical reference
meet the contract below. Its [current walkthrough](../examples/docking_3ptb/README.md)
supplies a named benzamidinium state and prepared geometry for docking.
The parameter triplet and reference energies are separate inputs to
prepare or receive.

Register the following package before the real energy comparison.

| Input | Required evidence |
| --- | --- |
| Bound coordinates | One H5MSM 1.0 carrier, the ordered structure selection and a trusted chemistry record. Use one frame for the first reference comparison and an ordered set of frames to exercise the same-state evaluation loop. |
| MM and GB parameters | Three dry AMBER `.prmtop` files derived from one force-field preparation. Record the receptor and ligand force fields, charge assignment, explicit hydrogen inventory, GB radii and scales, and tool versions. The initial radius policy is `mbondi2` on the admitted composition. |
| Atom axes | The preparation manifest binds the four expected input SHA-256 values (H5MSM and three topologies), stable atom identities, the fixed state and all three ordered maps. Verify the supplied files against this record before evaluating them. |
| Numerical reference | Freeze the expected MM and GBSA component values, the numerical recipe, units and tolerances before receiving the BindingMT output. An independent OpenMM script on the same files checks the energies returned through MolSysMT. Use another implementation to cross-check the terms with matching numerical conventions. |

Receive the supplied triplet with a MolSysMT report of its maps and
inherited parameters. Deriving partners from one parameterized complex
is a later MolSysMT operation. Keep the preparation recipe and independent
reference with the fixture. The 3PTB preparation excludes
crystallographic calcium and waters. Preserve that choice and register
the all-atom force-field charges for trypsin and benzamidinium. Trace
the selected frame back to its prepared or docked source.
[3PTB preparation](validation/installed_3ptb_preparation.md) ·
[Executed AMBER import probe](validation/data/free_energy_openmm_2026-12-01/README.md#amber-input-check).

The first numerical case uses the published OpenMMTools T4 lysozyme
L99A–p-xylene complex. Its original `mbondi2` partners have altered atom
order in two receptor and two ligand impropers. For the matched partners,
ΔMM recovers the independent cross-partner sum within 4.11 × 10⁻⁸ kJ/mol.
The ZIP contains both controls, state 0 in H5MSM 1.0, the role maps and
the saved result. Use it to receive the provider's parameter-inheritance
report and live AMBER energy query. 3PTB remains the charged-site alternative.
[Matched one-frame calculation and package](validation/data/free_energy_lysozyme_positive_2026-12-02/README.md) ·
[Preregistered inputs, six component energies and provider follow-up](validation/data/free_energy_lysozyme_2026-12-02/README.md#p-xylene-tests-parameter-inheritance).

## 2. Implement the first operation

Provide the three files by role and use `population` to describe the bound
structures. The source profile requires a MolSysMT installation that exposes
the mapped importer, parameter comparator and group query. MolSysMT owns the OpenMM and
ParmEd dependencies.

```python
import json
from pathlib import Path

from bindingmt.free_energy import MMGBSAResult, estimate_mm_gbsa

result = estimate_mm_gbsa(
    Path("complex.h5msm"),
    topologies={
        "complex": Path("complex.prmtop"),
        "receptor": Path("receptor.prmtop"),
        "ligand": Path("ligand.prmtop"),
    },
    structure_indices=[0],
    preparation=json.loads(Path("preparation.json").read_text(encoding="utf-8")),
    experimental=True,
)
result.save("endpoint.json")
reopened = MMGBSAResult.read("endpoint.json", experimental=True)
```

The implemented `bindingmt.mm_gbsa_preparation` 0.1 record binds the inputs
by role and SHA-256. It references MolSysMT's chemical-state, preparation
and model reports. Retain the provider's `molsysmt.atom_map@1` records for
carrier to complex, complex to receptor and complex to ligand. In each
map, `output_to_source_atom_indices[i]` identifies the source atom of
output particle `i`. Preserve the origin of added H and the provider's
charge, radius and force-field evidence. Every particle on the final
prepared axis must have coordinates in the fixed-state H5MSM.

### Admit the geometry and parameters

1. Read the carrier with `msm.h5msm.read` and query
   `structure_chemical_state_index=True` with `msm.get`. BindingMT selects
   a nonempty, ordered set of unique structures in one declared state.
   Ask MolSysMT for chemical-state evidence and any required image
   reconstruction. The estimate requires both partners in the same Cartesian
   image, with finite coordinates and a complete explicit H inventory.
2. Compose the supplied maps through `msm.element.atom.compose_atom_maps`.
   Check that the two named partners give a disjoint, complete partition
   of the complex. For each role pass its output-to-carrier atom indices
   directly to `msm.get(carrier, element="atom", selection=indices,
   structure_indices=[i], coordinates=True)`. This explicit, unmasked
   numeric query preserves the requested order. Whole-axis permutation, if
   preparation needs it, belongs to `msm.permute_atoms(..., return_report=True)`.
   [Provider receiving evidence](validation/data/free_energy_openmm_2026-12-01/README.md#molsysmt-provider-operations-on-2026-12-02).
3. Import each complete model with
   `msm.molecular_mechanics.import_amber_model(carrier, topology, atom_map, structure_indices=indices)`.
   Pass a map from the carrier to the requested role, composing the complex
   map with the partner map for each isolated model. The importer returns
   `system`, `atom_map` and `report` using
   `molsysmt.amber_obc2_ace_model@1`. Verify the scope and the effective
   settings against the endpoint request before evaluation. The fixed
   profile is `NoCutoff`, OBC2/ACE, dielectric constants 1.0 and 78.5,
   zero ionic screening, unconstrained bonds, `rigid_water=False` and
   `remove_center_of_mass_motion=False`. [Provider import](https://git.uibcdf.org/MolI/molsysmt/commit/ab434ec69df2d9a103ece089abf56dbeb5d9c96d).
4. Call `msm.molecular_mechanics.compare_amber_parameter_inheritance` on the
   complex import and each partner import with their original files readable.
   Require both successful reports before evaluation. The checks cover partial and net charges,
   GB radii and screening, bonds, angles, torsions, ordinary 12–6 pairs,
   exclusions and 1–4 exceptions. Require the resolved ACE coefficient of
   2.25936 kJ mol⁻¹ nm⁻² and matching MM and GBSA charges. Check the
   admissible profile reported by the provider, including any tabulated
   12–6 terms. A failed inheritance check, cross-partner bonded term or
   exception, virtual site or unsupported potential precludes this estimate.
   The analytical and modified-parameter fixtures verify this contract.
   [Checked AMBER representation](validation/data/free_energy_openmm_2026-12-01/README.md#force-inspection-on-2026-12-02).

### Evaluate and record

1. Reuse one MolSysMT-created OpenMM Context per admitted model. On the
   initial Reference platform, use `msm.convert(model["system"], to_form="openmm.Context",
   platform="Reference")`, then `msm.set(context, element="atom",
   coordinates=xyz)` for each structure. Query totals and individual terms
   with `msm.molecular_mechanics.get_potential_energy`. The default reads
   the combined MM groups, the GBSA group and the independent total.
   For the earlier per-force calculation, its
   `decomposition=True` route on a live Context requires a distinct group for
   each force. Receive the prepared model and its force identities with this
   grouping established by MolSysMT before Context creation. BindingMT
   collects each identified contribution once under MM or GBSA and checks
   their sum against the total. Each model recomputes its own Born radii.
   The [grouped-query probe](validation/data/free_energy_queries_2026-12-14/README.md)
   reproduced all signed terms with independent totals. MolSysMT owns
   optional OpenMM activation and availability diagnostics. Check detached
   result reading in a cold process with the engine unavailable.
   [Per-force evaluation](https://git.uibcdf.org/MolI/molsysmt/issues/629) ·
   [Grouped energies](https://git.uibcdf.org/MolI/molsysmt/issues/692).
2. Convert through PyUnitWizard. Compute `C − R − L` per frame for
   both terms and the total before rounding. Report the arithmetic
   mean of the paired differences with equal weight per supplied frame.
   Store the sample standard deviation of each paired difference for two
   or more frames (`ddof=1`), and `null` for one frame. Statistical
   uncertainty of the mean is unassessed in this profile.
   Preserve whether the inputs are trajectory frames, selected poses
   or another documented population.
3. Return a detached `MMGBSAResult` with `format="bindingmt.mm_gbsa_result"`,
   `format_version="0.3"` and `origin="evaluated_amber"`. Use the existing exclusive save, digest
   and strict JSON read conventions. Include the endpoint definition,
   preparation manifest digest, input roles and digests,
   atom maps, chemical-state and frame IDs, preparation, evaluator,
   resolved settings, all three systems' term energies and the
   per-frame differences and summary, with an explicit `kJ/mol` unit on
   each energy block. The embedded energy reference binds the ordered role
   energies and state. Reported-component records can also identify source
   poses. Save the result after complete
   validation and verify its readback in a fresh process. On read, verify
   the content digest, units, finite rows, frame order and summaries against the stored
   components. Reading uses the JSON alone. Replaying verifies the
   registered preparation and the four external inputs at their new
   locations against the saved digests. [Existing record I/O](../bindingmt/_private/interface_records.py).
4. Use existing typed diagnostics for missing input, invalid mapping,
   unsupported parameters and failed evaluation. A failed frame
   identifies its index and stage and preserves the original exception
   as its cause where applicable. Preserve filesystem errors and resource
   interruptions. The successful summary requires every requested frame
   to complete with finite energies.

BindingMT owns the endpoint calculation, including its role assignments,
subtractions, uncertainties when supported, and saved result. Direct OpenMM
and ParmEd use in the independent reference scripts stays in validation.
[Method design](binding_free_energy_design.md#first-implementation) ·
[Optional engine contract](../MOLSYSSUITE_GUIDE.md#optional-engines-and-external-methods).

## 3. Qualify the first delivery

The [next experimental question](checkpoints/2026-12-14_candidate_review.md#next-experimental-question)
separates the proposed five-ligand assay comparison from numerical checks
on the existing minimization frames.

The synthetic control exercises live MolSysMT energy queries. The four
real p-xylene geometries exercise the manifest, role checks, ordered endpoint
arithmetic and detached result on two installations using reported components.
`estimate_mm_gbsa` reproduced the 36 role energies in order `[3, 0, 2, 1]`
and independently rejected each altered partner before creating a Context
from both source and an independently installed Linux wheel. The wheel
also reopened the saved result with OpenMM and ParmEd disabled. Complete
the release matrix when selecting the 0.5.0 candidate. [Live molecular qualification](validation/data/free_energy_lysozyme_relaxation_2026-12-02/README.md#bindingmt-live-endpoint).

| Increment | Pass evidence |
| --- | --- |
| Input admission and import | Accept permuted particles with correct maps. Refuse a swapped H5MSM, missing H, overlapping map, unknown state, nonfinite coordinate, changed charge/radius or 1–4 term, and unsupported force. Regenerate expected file hashes in deliberately altered parameter fixtures so the parameter check itself is exercised. |
| Numerical operation | Reproduce the synthetic Coulomb/Lennard-Jones and isolated OBC2/ACE references and the long-separation control. Request distinct-energy frames in reverse order and verify their IDs, signed differences, mean and sample deviation. Check equivalent Å/nm and kJ/mol/kcal/mol only at the affected boundary. |
| Real molecular case | Compare `E_MM` and combined GBSA for each of C, R and L to the preregistered raw values. Compare their signed differences separately. Register absolute tolerances in kJ/mol for the per-system terms and for the smaller differences, using reference precision. |
| Independent use | Reopen the JSON alone in a cold process with OpenMM unavailable. Reject inconsistent arithmetic even in a rehashed record. From a separate installation, replay the relocated inputs and preparation, compare every row within tolerance, and record provider revisions, time and peak memory. |
| Experimental milestone | Deliver the public calculation and readback, one runnable example, the real reference comparison and receiving receipts. State the bounded chemistry, sampling and installed-platform evidence. Run the affected source and installed-optional-engine gates on the selected candidate. |

For the molecular reference, a direct OpenMM script reads the frozen
files independently of BindingMT and records all six component
energies. For the admitted noncovalent 12–6 profile, a separate sum of
receptor–ligand Coulomb and Lennard-Jones pairs from the AMBER parameters
must also reproduce `ΔE_MM`. The shared bound coordinates and inherited
parameters cancel the intrapartner mechanics. Compare polar GB with a
second implementation under matched radii, dielectric, screening and
distance treatment. AMBER `igb=5` is the candidate OBC2 reference.
For a reference using another nonpolar surface model,
isolate polar GB in a reference-only evaluation with the ACE coefficient set
to zero. Report the terms actually compared and the coverage of ACE.
The production result retains the combined OBC2/ACE energy.
[MolSysMT #751](https://git.uibcdf.org/MolI/molsysmt/issues/751) supplied
the mapped polar-only companion. The [consumer replay](validation/data/free_energy_execution_2026-12-14/README.md#receiving-mapped-partners-and-polar-obc2)
uses this and the partner derivation from [MolSysMT #752](https://git.uibcdf.org/MolI/molsysmt/issues/752)
on a prepared parent. It keeps the diagnostic separate from format 0.3.
[OpenMM GBSA force](https://docs.openmm.org/latest/api-python/generated/openmm.openmm.GBSAOBCForce.html) ·
[OpenMM AMBER implicit solvent](https://docs.openmm.org/latest/userguide/application/02_running_sims.html#amber-implicit-solvent).

Schedule the first molecular run on one logical CPU at low priority
with one native worker and the monitored host reserve. Measure the
cost of the three Contexts and a frame before sizing a longer study.
Select scientific tolerances for the actual observable and reference
precision before evaluation. The [existing probes](validation/data/free_energy_openmm_2026-12-01/README.md)
can run as early numerical controls while the real preparations are
being received.

The result is an endpoint estimate on supplied bound snapshots with
the declared continuum-solvent model. Evidence for prediction of
relative ligand preferences needs an independent chemical series
and appropriate experimental conditions.
Start with the five registered lysozyme structures with matching observed
protein sequences, anchored at 181L. Their experimental ΔG° values,
uncertainties and 302 K assay temperature are archived per ligand.
First review the 181L and 187L preparations together. Register the common
sampling protocol and independent replicate identities before extending
to all five. The [five verified crystal inputs](validation/data/free_energy_execution_2026-12-14/README.md#pilot-inputs-before-preparation)
share an unobserved C-terminal pair. The [observed-chain preparation](validation/data/free_energy_parents_2026-12-14/README.md)
exercises [mapped parameterization](https://git.uibcdf.org/MolI/molsysmt/issues/752)
on 181L and 187L. The original structures, ff14SB/GAFF2 inputs,
AM1-BCC charges, standalone exports, joint exports, carrier readback
and partner inheritance have been checked. The [terminal controls](validation/data/free_energy_tail_2026-12-14/README.md)
support the deposited sequence with modeled Asn163 and Leu164 as the
primary computational variant, the observed 1–162 chain as a sensitivity
control and HIP31 in both. The exact calorimetry construct is unverified.
All four H-only and all four [all-atom relaxations](validation/data/free_energy_static_2026-12-15/README.md)
converged. MolSysMT [minimizes imported complexes](https://git.uibcdf.org/MolI/molsysmt/issues/756)
and [exports mapped coordinates](https://git.uibcdf.org/MolI/molsysmt/issues/757).
BindingMT verified MM and polar GB against sander on the same decoded
frames. The [two periodic controls](validation/data/free_energy_solvated_2026-12-15/README.md)
recovered the H-only inputs and matched the published System digests.
The [bounded solvent minimizations](validation/data/free_energy_solvent_2026-12-26/README.md)
passed the fixed-solute and rigid-water checks using [MolSysMT #759](https://git.uibcdf.org/MolI/molsysmt/issues/759).
Both stopped at the iteration budget. Repeat from the initial models
with an explicit convergence budget. Check the final mobile forces and
the effect of restoring solute constraints before sampling.
Use the [pilot controls and contrast rules](mm_gbsa_openmm_study.md#the-first-ligand-comparison)
to distinguish starting-state sensitivity from a change of solvent model.
The 4W52–4W54 deposits introduce a second construct and are tracked separately.
[Registered affinity series and 3PTB assay](validation/data/free_energy_lysozyme_2026-12-02/README.md#affinity-series-anchored-at-181l) ·
[Endpoint definition](binding_free_energy_design.md#what-the-first-number-means).

## 4. Grow the section by qualified workflow

| Order | New user capability | Evidence for admission |
| --- | --- | --- |
| 1. Compare compatible MM/GBSA results | Compare named poses or ligand states under a matched protocol. Pair across calculations only when the observations have an explicit shared identity. Compare independent trajectory means with their own sampling uncertainties. | Preserve raw results, source pose IDs and sensitivity to frame selection. Register a chemical series and a baseline such as Vina or single-frame MM/GBSA. Report agreement on that population and use correlation-aware statistics when the sampling supports them. |
| 2. Add MM/PBSA | Evaluate the same mapped snapshots with OpenMM mechanical terms and APBS polar solvation. Define the nonpolar model and its coefficients. | Freeze radii, dielectric, ions, reference solvent calculation and grids. Match the Coulomb convention between MM and PB. Check the analytic ion and documented binding controls, grid refinement and the per-frame difference against the registered values. [PBSA design](binding_free_energy_design.md#follow-on-methods). |
| 3. Calculate relative standard free energies | Receive an OpenFE/OpenMM profile for one pair of related ligands with the same net charge. Transform A to B in the bound and solvent phases and report `ΔΔG°bind(B−A)`. | Save atom correspondence, phase inputs, lambda schedule, window and replicate evidence, overlap and estimator settings. Check the direction and sign, then grow to a three-edge cycle with qualified edges and report the closure residual with its uncertainty. |
| 4. Calculate absolute standard free energies | Receive a neutral ligand example with bound and solvent decoupling, orientational restraints and an explicit 1 M standard-state correction. Report `ΔG°bind` and its contributions. | Check restraint work and the correction against a reference. Verify overlap, replicate agreement and sensitivity to the initial pose. Record state, temperature, solution conditions, uncertainties and any relevant symmetry convention. |
| In parallel when model evidence is available | Infer a defined binding free-energy endpoint from a selected model. Qualify absolute or relative predictions according to its actual labels and applicable states. | Pin weights, features, endpoint and conditions. Use target and chemical-series splits appropriate to the intended use, compare to a declared baseline and evaluate calibration and abstention. Keep the predicted endpoint, method and uncertainty in the saved result. |

Each extension starts with a concrete input and a numerical or
experimental reference. Continue using MolSysMT for molecular selections,
mapping, geometry, preparation and reusable mechanics queries for PBSA,
alchemical protocols and model inference. The first portable result format
is a detached record. Extend H5BDM when a verified workflow needs a single archive
containing the result and its carriers. The same source references allow
later comparison in Docking Explorer with the pose and interaction
records that produced the binding question.
[H5BDM contracts](h5bdm_implementation_plan.md).
