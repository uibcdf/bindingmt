# MM/GBSA with OpenMM through MolSysMT

Study of 2026-12-14 for [BindingMT #67](https://git.uibcdf.org/MolI/bindingmt/issues/67).
[Current estimator](binding_free_energy_implementation_plan.md#available-on-the-050-development-branch)
· [Numerical experiment](validation/data/free_energy_queries_2026-12-14/README.md)
· [L99A pilot](#the-first-ligand-comparison)
· [Next cost decision](#paired-cost-pilot)

**Subsequent implementation.** The [execution record](validation/data/free_energy_execution_2026-12-14/README.md)
supersedes the implementation status at the time of this review. It
covers the grouped default, CUDA double and the five crystal inputs.

**Keep the present OBC2/ACE calculation as the reference.** First reduce
the cost of reading the same energies, qualify CUDA double and measure how
sensitive the ligand contrasts are to starting geometry and sampling.
Separate polar GB and the surface contribution before trying another
surface model. Preserve each variant's identity. The experiment below
uses existing structures. The ligand comparison remains a study proposal.

## What the number measures

For each supplied bound geometry x and term F, compute
ΔF(x) = F(complex, x) − F(receptor, xᵣ) − F(ligand, xₗ).
Both partners use their exact coordinates from x. The current score is
the mean of ΔE<sub>MM</sub> + ΔG<sub>GB</sub> + ΔG<sub>ACE</sub> over the
selected frames, with the last two terms reported together. No free
receptor or ligand ensemble, solute entropy or standard-state correction
enters this score. Use differences between compatible scores as hypotheses
about ligand preferences. Absolute standard binding free energies and
alchemical relative free energies require separately validated methods.
[Genheden and Ryde on endpoint approximations](https://pmc.ncbi.nlm.nih.gov/articles/PMC4487606/).

BindingMT's [experimental operation](../bindingmt/free_energy/_estimate.py)
consumes a fixed-state H5MSM, ordered structure indices, a preparation
manifest and three mapped dry AMBER topologies. MolSysMT provides selection,
state, maps, [import and parameter inheritance](https://git.uibcdf.org/MolI/molsysmt/issues/711),
positions, contexts and energy queries. Both inheritance checks precede
the first energy. BindingMT owns the comparison, units and checks of
the differences, sampling description and portable result. The live
0.2 reader checks the Reference evaluator. Existing 0.1 component records
and verified 0.2 records must remain readable.

The [matched p-xylene fixture](validation/data/free_energy_lysozyme_positive_2026-12-02/README.md)
uses ff96/GAFF, AM1-BCC, mbondi2, explicit hydrogens, no cutoff or
constraints, dielectric constants 1 and 78.5, zero screening and an ACE
coefficient of 2.25936 kJ mol⁻¹ nm⁻². Keep it as a numerical control.
Its original partner files have four reordered improper torsions and
must still fail. Its starting geometry and preparation cannot substitute
for the 187L sample in the ligand study.

### A useful cancellation in the existing records

The following reductions use the three roles in `reference-frames.json`
from the [four-frame archive](validation/data/free_energy_lysozyme_relaxation_2026-12-02/README.md).
Units are kJ/mol. These are successive minimization checkpoints from one
starting structure. The final force target was still unmet.

| Iterations | ΔMM | ΔGB polar | ΔACE | ΔGBSA | Score |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | +200.078 | +18.537 | −17.437 | +1.100 | +201.177 |
| 5 | +13.061 | +18.554 | −16.625 | +1.929 | +14.990 |
| 20 | −45.602 | +18.882 | −16.740 | +2.142 | −43.460 |
| 60 | −84.423 | +19.890 | −16.932 | +2.959 | −81.464 |

Two effects merit separate checks. Relaxing short contacts moves the
Lennard-Jones term from about +207 to −77 kJ/mol and reverses the score.
The small combined solvation difference conceals two larger opposing
terms. Test preparation sensitivity first. For a surface comparison keep
the coordinates, parameters and polar calculation fixed.

For this noncovalent inherited single-trajectory model, intrapartner
mechanical terms cancel. The direct Coulomb plus Lennard-Jones cross sum
therefore checks ΔMM. [Interface group energies](../examples/interface_energy_contributions.md)
can help locate large contacts in supported systems. Their current
prepared-model contract does not cover the entire AMBER triplet. The
fixture even contains a ligand CustomNonbondedForce. Never add a pair
sum on top of ΔMM. Each role needs its own Born radii. Solvent response
changes within each partner too. Per-residue GB attribution would need
an explicit convention for self terms, pair splitting and surface energy,
plus closure against all three systems. Direct pair rankings alone cannot
identify a residue's binding free energy.

## Implementation choices

| Approach | Useful evidence | Decision for BindingMT |
| --- | --- | --- |
| OpenMM through MolSysMT | [AMBER options](https://docs.openmm.org/latest/userguide/application/02_running_sims.html#amber-implicit-solvent) and [GBSAOBCForce](https://docs.openmm.org/latest/api-python/generated/openmm.openmm.GBSAOBCForce.html) support the current profile. | Retain a single engine path through the provider. Bind model, mapping and effective settings to each result. |
| AmberTools | [MMPBSA.py](https://pubmed.ncbi.nlm.nih.gov/26605738/) is an endpoint workflow. Our [separate sander evaluation](validation/data/free_energy_lysozyme_2026-12-02/README.md) checks MM and polar GB at igb=5. | Match radii, scale factors, exclusions, 1–4 parameters, dielectric, screening and distance treatment. Explicitly disable the unmatched nonpolar term for the polar check. ACE still lacks an independent implementation check. |
| OpenGBSA | [Version 0.0.15](https://zenodo.org/records/23465803) provides five GB models. The [energy guide](https://opengbsa.readthedocs.io/en/latest/user_guide/energy_function.html) describes a custom GB force and the [decomposition guide](https://opengbsa.readthedocs.io/en/latest/user_guide/decomposition.html) documents the allocation conventions. | A useful second workflow on OpenMM. Pin code and compare effective parameters and per-role terms before comparing totals. Shared kernels limit independence. No run here. |
| gmx_MMPBSA | The [GROMACS workflow](https://pubmed.ncbi.nlm.nih.gov/34586825/) uses the AMBER analysis stack. | Consider as an interchange check if a real GROMACS trajectory arrives. Avoid an extra conversion for these AMBER inputs. |
| OpenMMTools | The [provider review](https://git.uibcdf.org/MolI/molsysmt/src/commit/4326f837d9d8d6cbd3643fc4a4e4b933e571b8d3/devguide/pending_proposals/openmm_openmmtools_capability_review_20261117.md) and local source `a42cbdc8` cover test systems and context caching. | Reuse the licensed fixture. A bounded cache may benefit future state switching. The current role-local context already persists across frames. No new dependency is needed. |

## Execution improvements in order

1. **Aggregate force groups without changing the Hamiltonian.**
   On one logical CPU with OpenMM Reference and MolSysMT `75bbb6a46`,
   [two paired passes](validation/data/free_energy_queries_2026-12-14/README.md)
   took 22.06 s and 14.64 s on average for the current and grouped
   query sequences respectively. This saves 33.6% of query time. The
   largest absolute change in any role term was 1.78 × 10⁻¹⁵ kJ/mol.
   All signed terms matched the archive exactly. This result covers
   four frames of one model. It does not predict GPU throughput.

   The [provider query](https://git.uibcdf.org/MolI/molsysmt/issues/692)
   is already public. After validating the full inventory and setting
   the role coordinates, the measured sequence is

   ```python
   query = msm.molecular_mechanics.get_potential_energy
   mm = query(context, force_groups=report["mm_groups"])
   gbsa = query(context, force_groups=[report["gbsa_group"]])
   total = query(context)
   ```

   Keep the independent total and PyUnitWizard conversion. Before a
   runtime change, replay the disjoint group check, custom ligand,
   reordered frame and atom axes, bad inheritance, closure failures
   and detached readback. Preserve a way to reproduce the old reduction
   order. Compare cold setup, coordinate transfer, steady queries and
   full wall time separately. A force name collision or an unassigned
   group must fail before any reported estimate.

2. **Receive CUDA double.** [MolSysMT #715](https://git.uibcdf.org/MolI/molsysmt/issues/715)
   supplied per-context settings in `ad81c8568`. The following is a
   provider call for a future BindingMT receiver on an allocated device.

   ```python
   context = msm.convert(
       model["system"], to_form="openmm.Context", platform="CUDA",
       platform_properties={"Precision": "double", "DeviceIndex": "0"},
   )
   ```

   Record requested and effective properties, visible device and physical
   identity, driver, runtime, compiler, OpenMM and provider versions.
   Fail on a mismatch. Keep Reference as the default. Extend the
   evaluator evidence and its reader together. Do not label CUDA results
   as Reference. First match the old query sequence on all four frames,
   then test grouping on those same frames. Carry the [registered
   per-role and signed limits](validation/data/free_energy_lysozyme_relaxation_2026-12-02/README.md)
   of 0.03 kJ/mol per role and 0.01 kJ/mol after subtraction for CUDA
   double relative to Reference. Internal
   arithmetic checks and external implementation tolerances serve different
   purposes. Preserve failures under the original strict replay rules.

   [Previous RTX 2080 Ti results](validation/data/free_energy_lysozyme_cuda_2026-12-02/README.md)
   measured 1.708 s on OpenMM CPU, 0.0674 s on CUDA double and 0.0140 s
   on mixed, per warm evaluation of the same frame. CUDA double setup
   and first evaluation together took about 11.5 s. Its largest signed
   discrepancy on four geometries was 0.000181 kJ/mol. These are historical
   measurements with a different timing scope. Mixed precision evaluates
   forces in single precision according to the [OpenMM platform guide](https://docs.openmm.org/latest/userguide/library/04_platform_specifics.html).
   Require separate checks of cancellation and ligand ordering before use.

3. **Scale only after profiling a real series.** For longer trajectories
   measure H5MSM reads, coordinate conversion, model import, state transfer,
   query and output costs. If I/O dominates, use bounded chunks through
   MolSysMT with stable occurrence indices. Keep the complete model on
   each role and reuse only compatible contexts. Avoid per-frame rebuilds,
   cross-ligand caches keyed by particle count, silent cutoffs, receptor
   truncation and reusing complex Born radii for isolated roles. Any
   molecular projection, new force or engine cache belongs in MolSysMT.

## Which changes deserve their own profile

The [OpenMM AMBER interface](https://docs.openmm.org/latest/api-python/generated/openmm.app.amberprmtopfile.AmberPrmtopFile.html)
and its [implicit solvent guide](https://docs.openmm.org/latest/userguide/application/02_running_sims.html#amber-implicit-solvent)
describe engine capabilities. BindingMT currently admits the mapped
OBC2/ACE profile only. The source checks below refer to OpenMM
`b399af4725573963b46d6c1083fdcf7a37615857`, files
`wrappers/python/openmm/app/{amberprmtopfile.py,internal/amber_file_parser.py}`.
Pin the implementation as well as the model name.

| Priority | Variation | Test and interpretation |
| --- | --- | --- |
| First diagnostic | OBC2 with surface disabled | At zero screening one native force combines both terms. [MolSysMT #751](https://git.uibcdf.org/MolI/molsysmt/issues/751) requests a matched polar-only control. For each role recover ACE by subtraction on identical coordinates, check all 12 rows against the frozen polar and ACE values and verify the original models stay unchanged. |
| First physical alternative | OBC2 with LCPO | OpenMM supports `sasaMethod="LCPO"` via [LCPOForce](https://docs.openmm.org/latest/api-python/generated/openmm.openmm.LCPOForce.html). Replace ACE once. Hold the polar term fixed and compare atom typing, probe, coefficients, offset, hydrogen treatment, cost and signed surface terms. Check against matched Amber LCPO when possible. Better area estimates alone cannot demonstrate better ligand predictions. |
| Second alternative | GBn2 (igb=8) with a model-appropriate radius set | Test a declared mbondi3 preparation after verifying all ligand elements and effective parameters. [Nguyen et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC4361090/) developed the model for proteins. Treat its radii and screening factors as part of the comparison. Test surface-disabled polar terms before adding an equivalent surface definition. |
| Reproduction only | HCT, OBC1, OBC2 and GBn | OpenMM maps these to AMBER igb 1, 2, 5 and 7 respectively. On this AMBER reader all use topology RADII. HCT and OBC use topology SCREEN. GBn and GBn2 derive screening factors separately. Archive effective arrays and warnings. Reusing an OBC2 topology blindly confounds a model change with mismatched input parameters. |
| Controlled sensitivity | Screening and solute dielectric | Record effective κ in nm⁻¹, salt, temperature and both dielectrics. Positive κ selects a custom OBC2 force here, changing the execution path. Check explicitly how direct electrostatics and 1–4 terms scale. Changing the GB dielectric alone can implement a different convention from another package. [Hou et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC3029230/) found system-dependent effects. Never tune these on the five labels. |
| Different state model | One, two or three trajectories | Start with one bound trajectory per independent replica. A free ligand trajectory can probe ligand strain. Independent apo receptor and ligand ensembles can include reorganization but lose paired cancellation and usually cost more precision. Declare the state weights and estimate uncertainty separately. [ESMACS comparison](https://pmc.ncbi.nlm.nih.gov/articles/PMC6461631/). |
| Water-sensitive cases | A fixed number of explicit waters | [Nwat-MMGBSA](https://www.frontiersin.org/journals/chemistry/articles/10.3389/fchem.2018.00043/full) motivates a separate hydrated-site study. Fix the selection, ties and assignment to the receptor, retain per-frame identities and compare to the dry control. This requires explicit water maps and a new model contract. Defer for the apolar L99A pilot. |
| Exploratory | Entropy, PB and ML | [Interaction entropy and C2](https://pubmed.ncbi.nlm.nih.gov/34254810/) can be unstable under finite sampling. Normal modes and quasi-harmonic estimates have different assumptions. Keep them separate with convergence tests. A [PB control](https://apbs.readthedocs.io/en/latest/using/examples/binding-energies.html) needs a PB solver, matched boundaries and grid convergence. A [2026 OpenMM ML/MM study](https://doi.org/10.1021/acs.jcim.6c01539) reports target-dependent effects of changing the sampler. Keep sampling, scoring and fitted inference distinguishable. |

A change in the numerical platform needs new evaluator evidence. A
change in the physical model needs a new profile with a validated
provider report. A change in sampling needs new population provenance.
Keep the three dimensions separate in future comparison records.

## The first ligand comparison

**Does averaging bound geometries recover more of the four experimental
directions relative to benzene than a single prepared structure?**
This is a retrospective feasibility test. All five labels are known.
Do not select the best combination of radii, seeds and sampling lengths
on this set and report that performance as prospective validation.

The [registered assay and structure inventory](validation/data/free_energy_lysozyme_2026-12-02/README.md#affinity-series-anchored-at-181l)
records one [calorimetry](https://doi.org/10.1021/bi00027a006) observation
per ligand at 302 K. [Mobley et al., Table 1 and Figure 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC2104542/)
supply the experimental column and the Val111 control. Their alchemical
study motivates a sampling check and supplies no validation of this
MM/GBSA estimator.

| Crystal | Ligand | Experimental ΔG° (kcal/mol) | Ligand minus benzene (kcal/mol) |
| --- | --- | ---: | ---: |
| 181L | benzene | −5.19 ± 0.16 | reference |
| 187L | p-xylene | −4.67 ± 0.06 | +0.52 |
| 188L | o-xylene | −4.60 ± 0.06 | +0.59 |
| 1NHB | ethylbenzene | −5.76 ± 0.07 | −0.57 |
| 186L | n-butylbenzene | −6.70 ± 0.02 | −1.51 |

The two xylenes differ by 0.07 kcal/mol with overlapping reported
uncertainties. Leave that ordering unresolved. These five crystals
share the same 162 observed residue names and IDs. Keep the 164-residue
4W52–4W54 group separate. Extra structures or docking poses of one
ligand do not increase the experimental denominator.

### Proposed sequence and decision rule

1. **Prepare 181L and 187L first.** Resolve construct, termini, conformers,
   protonation, ligand chemistry and atom identity against the assay.
   Use the same protein force field and ligand parameter and charge
   protocol for all five, with one parent per complex and inherited
   partners. Record original files, model hashes, map permutations,
   selected chemical states, parameter sources and any repairs.
   The ff96 control does not dictate the series force field. Verify
   the preparation and compare a consistently relaxed structure in
   Reference and Amber before extending to the remaining three.
2. **Freeze the comparison before producing scores.** Prescribe one
   relaxed snapshot per ligand as the baseline and one matched bound
   ensemble as the alternative. Use explicit-solvent sampling at
   302 K followed by common-image reconstruction and mapped extraction
   of the dry, fixed-state triplet through MolSysMT. Register solvent,
   ions, ensemble, integrator, restraints and release, equilibration,
   production length, seeds, stride, exclusions and resource limits.
   The sampler and scoring model are distinct. Those choices and
   prepared files remain pending. This review used archived geometries.
3. **Make initialization a control.** Before expanding beyond the
   first two ligands, check ligand orientation, Val111 χ₁, cavity
   contacts and drift within each replica. The p-xylene and benzene
   crystals have different Val111 rotamers. Use the alternate observed
   rotamer as a separate starting-state sensitivity check where chemically
   admissible. Report occupancy and transitions by start. Flag trapping
   or opposite conclusions across starts. Arbitrary equal weights for
   two trapped basins do not establish equilibrium.
4. **Quantify precision.** A proposed cost pilot starts with three
   independent seeds per ligand. That is a budget estimate, with no
   convergence guarantee. Use drift, correlation time, effective sample
   size and the spread of replica means to set a common production
   budget before comparing to experiment. Preserve per-frame paired
   differences. Average within replica and weight independent replica
   means equally. Show each mean. Use contiguous blocks longer than the
   estimated correlation scale within replica and resample independent
   replicas for intervals when there is sufficient support. Reuse the
   same resampled benzene mean in all four contrasts. If the data cannot
   support an interval, label precision unresolved.
   [Independent simulations](https://doi.org/10.1002/jcc.21366) ·
   [Time-series diagnostics](https://pymbar.readthedocs.io/en/4.0.3/timeseries.html).
5. **Report all four contrasts.** Convert units explicitly with
   PyUnitWizard. Tabulate static and ensemble signs, differences,
   intervals and coverage. For the ensemble mark the direction unresolved
   if the prespecified 95% interval includes zero, if independent starts
   disagree materially or if diagnostics fail. A missing preparation
   counts as unavailable. Keep the denominator four. Report concordant,
   discordant, unresolved and unavailable separately. A static sign is
   descriptive only. Show the nine resolved pairwise signs as a secondary
   table with shared ligands. Report any gain and any lost direction
   individually. Compare signs of both point estimates on the same
   evaluable ligands, then report how many ensemble signs survive
   the uncertainty checks. Five observations cannot establish a general
   ranking advantage.
6. **Decide what to improve.** If initialization dominates, revisit
   the sampling protocol first. If the surface term drives reversals
   on identical frames, test LCPO under a separate receipt. If the pilot
   is stable, freeze one protocol and evaluate a held-out series before
   any claim about prediction. Keep charged-site transfer, including
   the calcium decision for 3PTB, as a separate question.

BindingMT owns these comparisons and records. MolSysMT owns the molecular
operations. The subsequent [execution record](validation/data/free_energy_execution_2026-12-14/README.md)
covers grouped-query regression and CUDA on the archived geometries.
The [181L/187L manifests](validation/data/free_energy_parents_2026-12-14/README.md) cover an
unrelaxed charged 1–162 variant with HIP31. The [terminal comparison](validation/data/free_energy_tail_2026-12-14/README.md)
adds two models of the full deposited sequence and four separate
hydrogen-only relaxations. It establishes no ligand scores.

## Next comparison on the two crystals

These are prospective choices for this pilot. The experimental labels
are already known. BindingMT owns the comparison and MolSysMT supplies
the molecular operations. Keep all four starting files and both source
manifests per crystal. Use 164 residues for the primary analysis and
162 for sensitivity. Keep HIP31, ligand axes, parameters and initial
Val111 rotamers fixed across length variants of a given crystal.
Reopen the choice if the assay construct is recovered.

1. **Static control.** Start from the checked H-only carriers. Verify
   their digests from the relaxation reports and reimport the parent
   on each new axis. Use MolSysMT L-BFGS on the unconstrained OBC2/ACE
   complex with all atoms mobile, OpenMM CPU, one thread, up to 1000
   iterations and 10 kJ mol⁻¹ nm⁻¹ RMS force tolerance. Record the
   stopping reason, fixed-state identity, ligand and pocket displacement
   after protein alignment, Val111 χ₁ and overlaps before and after.
   Report unconverged cases separately. Never minimize partners separately.
2. **Engine check.** Use the exact same mapped complex geometry for
   the three role evaluations. Round-trip AMBER coordinate files and
   verify the particle coordinates before comparing engines. Use the
   [existing polar prescription](validation/data/free_energy_lysozyme_2026-12-02/prescription.json)
   for OpenMM Reference and AmberTools sander with igb=5 and gbsa=0.
   Check MM and polar GB separately at 2 kJ/mol per role and 0.03 kJ/mol
   per signed difference. Keep the OpenMM ACE contribution separate.
   A failure requires diagnosis before expanding the ligand panel.
3. **Cost pilot for sampling.** Proposed primary arm only, three seeds
   (18101, 18102, 18103 for 181L and 18701, 18702, 18703 for 187L).
   Use the same dry parents after H relaxation, explicit TIP3P water,
   cubic padding 1.2 nm, nine chloride counterions, no added salt, PME
   with a 1.0 nm real-space cutoff, rigid water and constraints on covalent
   bonds involving hydrogen. Verify neutralization to charge-rounding precision.
   Use Langevin middle at 302 K, friction 1 ps⁻¹, 2 fs steps and 1 bar
   isotropic pressure control. Minimize solvent, equilibrate for 100 ps
   with 1000 kJ mol⁻¹ nm⁻² positional restraints on solute heavy atoms,
   then 100 ps at 100 and 300 ps unrestrained. Exclude all equilibration.
   Collect 1 ns per seed every 10 ps, starting at 10 ps. Record all
   actual random seeds and engine settings. Confirm whole-image recovery,
   dry maps, chemical state, ligand retention and coordinate readback
   before applying the same dry endpoint. Flag any loss and retain all
   attempted frames in the coverage report. This measures cost and
   diagnostics only. Freeze any production length and alternate Val111
   starts after reviewing the diagnostics above, before using affinities.

**15 December update.** The [static controls](validation/data/free_energy_static_2026-12-15/README.md)
complete steps 1 and 2 using MolSysMT `26aa3071d`. All four dry
complexes converged. The largest signed MM or polar GB discrepancy
between sander and Reference was 0.001225 kJ/mol (rounded). This check
does not qualify sampling or affinity prediction. Step 3 remains open.

## Before starting solvent dynamics

[MolSysMT #758](https://git.uibcdf.org/MolI/molsysmt/issues/758) owns
construction and verification of a periodic model with the original
solute parameters. `build.solvate` supplies solvent coordinates.
The dry importer requires a nonperiodic OBC2/ACE topology. Neither
operation alone certifies a PME System and its dry correspondence.

For the **construction test**, go back to the H-only 164-residue
inputs. Use `build_solvated_amber_model` with seed 732
for both, 1.2 nm cubic clearance, rigid TIP3P, nine Joung–Cheatham
chloride ions from OpenMM's `amber14/tip3p.xml`, no additional salt,
1 nm real-space PME cutoff and constraints on bonds involving H.
Retain the XML hash, PME tolerance, dispersion and switching settings.
Check `verify_solvated_amber_model` before any propagation. Recover the
original positions via the dry map and reported translation, account
for every added particle and check the ligand charges, exceptions and
solute bonded parameters. Preserve the original charge rounding within
3 × 10⁻⁶ e of neutrality. Keep this seed separate from dynamics seeds.
BindingMT owns the comparison. Start the cost pilot only after this
check, explicit sampling settings and a separate compute budget.

**Construction received on 15 December.** The [periodic controls](validation/data/free_energy_solvated_2026-12-15/README.md)
passed on MolSysMT `e2fbd869b`. Recovering either solute gave a
maximum absolute error of 8.88 × 10⁻¹⁶ nm. The two OpenMM System
hashes, original nonbonded parameters and all dry exceptions matched.
Both incomplete generated-particle lists were rejected.

**Solvent relaxation received on 26 December.** [MolSysMT #759](https://git.uibcdf.org/MolI/molsysmt/issues/759)
at `3685b7072` consumed both verified periodic models. The [one-iteration
checks](validation/data/free_energy_solvent_2026-12-26/README.md) preserved
the original Systems, both maps, solute positions and boxes. Water and
ions moved. Both runs stopped at the iteration budget with large residual
forces. The fixed solute constraints were omitted only in the working copy.

**First budget test.** The [longer runs](validation/data/free_energy_solvent_2026-12-26/README.md#results-and-decision)
used the same verified starting models and 2,048 callbacks per complex.
Both stopped at the limit. The final penalized gradient RMS values were
33.81 and 28.72 kJ mol⁻¹ nm⁻¹ against scaled tolerances near 9.65.
The final water errors passed after projection. During minimization
the solutes stayed fixed. Restoring the original constraints moved
solute atoms by up to 0.00287 nm in 181L and 0.00313 nm in 187L.

**Solvent convergence received.** The [paired extension](validation/data/free_energy_solvent_2026-12-26/README.md#extension-results)
started from each original periodic model. Both converged within
8,192 callbacks. The last penalized gradient RMS values were 4.3574
and 5.4489 kJ mol⁻¹ nm⁻¹ at iterations 2,295 and 2,282 respectively.
The 42 sampled callbacks shared with the shorter run matched exactly
in each system. Both zero-step projections reproduced the previous
displacement maxima.

**Starting convention received.** Both [projected starts](validation/data/free_energy_solvent_2026-12-26/README.md#projected-starts)
reproduce the full coordinate digests, ligand maps and original boxes.
All 74,000 distances satisfy the original constraints at 10⁻⁵ after
one projection. The maximum ligand shifts were 0.000574 nm for benzene
and 0.001297 nm for p-xylene. Use these projected coordinates at step
zero and as the fixed heavy-atom reference in each crystal. The two
carriers on disk precede this correction. Only detached restraint
parameters have been checked. No dynamics or new endpoint has run.

## Paired cost pilot

**Proposal for [BindingMT #67](https://git.uibcdf.org/MolI/bindingmt/issues/67).**
Review the settings below before requesting an Ixtlilton turn. The
first decision concerns the cost of **two discarded 2 ps trials**.
The six equilibration runs and any subsequent sampling require a
separate decision based on the measurements.

1. Reopen the 164-residue HIP31 pair with the [verified recipe](validation/data/free_energy_solvent_2026-12-26/README.md#verify-and-replay-the-starts).
   Keep each starting Val111 rotamer, dry map, ligand and parameter set.
   Preserve the original constrained System. On a fresh copy use
   one MolSysMT periodic point restraint over the mapped protein and
   ligand heavy atoms. Check the sites and the global parameter name
   before creating the Context. Use ½ k d² with OpenMM's
   [periodicdistance](https://docs.openmm.org/latest/api-python/generated/openmm.openmm.CustomExternalForce.html)
   to the projected site. Hold those reference coordinates fixed in nm
   through box changes. Exclude water, ions and hydrogens.
2. Use [Langevin middle](https://docs.openmm.org/latest/api-python/generated/openmm.openmm.LangevinMiddleIntegrator.html)
   at 302 K, 1 ps⁻¹, 2 fs, constraint tolerance 10⁻⁵, and an isotropic
   [Monte Carlo barostat](https://docs.openmm.org/latest/api-python/generated/openmm.openmm.MonteCarloBarostat.html)
   at 1 bar and 302 K with an attempt every 25 steps. Retain TIP3P,
   PME, cutoffs and all original constraints. Record the modified
   System identity separately. Verify positions and box at step zero.
3. Reserve base seeds 18100 and 18700 for the discarded trials. For
   later replicas keep 18101–18103 and 18701–18703. Use the base for
   the single 302 K velocity draw, base + 100,000 for the integrator
   and base + 200,000 for the barostat. Log all three, the software
   versions and platform settings. Apply the [velocity constraints](https://docs.openmm.org/latest/api-python/generated/openmm.openmm.Context.html)
   at 10⁻⁵ before stepping. Use MolSysMT `molecular_dynamics.run_steps`
   on that Context without drawing velocities again. Check the actual
   step and time increments after every call.

**Bounded measurement.** After operator confirmation with an end time,
allow up to 15 minutes including preparation and readback, at most
5 minutes per crystal. Use one CPU, low priority, one thread, 128
tasks maximum, 12 GiB maximum, no swap or GPU. Admit at 28 GiB available,
reserve 16 GiB and stop below 17 GiB. Run the two crystals serially.
Keep k at 1,000 kJ mol⁻¹ nm⁻² for both blocks of 500 steps per crystal.
Measure setup and each block separately. Check finite coordinates,
velocities, energies, temperature and density, positive volume, the
full constraint tolerance, recovered maps and intact molecular images
at step zero and each block end. Save the final state and reopen it
in a fresh process. Retain failures and interrupted attempts. Stop on
error or insufficient headroom without automatic restart.

Report seconds per block, resource peaks and readback costs per
crystal. Use the slower block of each crystal to estimate the cost of
500 such blocks per replica for equilibration, plus setup and output.
Report the separate estimate for 1,000 sampling blocks per replica.
These short timings cannot establish stability or long-run throughput.
Discard the two trial states before starting any replicas.

### Proposed equilibration and review

Start each of the six replicas afresh. Within a replica keep one
Context and change only k at the two boundaries. Retain positions,
velocities, box and random streams. Exclude all 250,000 steps per
replica from sampling, 1,500,000 steps across the pair.

| Elapsed time | Steps in block | k (kJ mol⁻¹ nm⁻²) |
| --- | ---: | ---: |
| 0–100 ps | 50,000 | 1,000 |
| 100–200 ps | 50,000 | 100 |
| 200–500 ps | 150,000 | 0 |

Repeat the integrity checks every 1 ps. Record box volume, density,
energy, temperature with the constrained degrees of freedom, Val111
χ₁ and ligand pose after making the complex whole and fitting the
protein backbone to its own start. Record the closest protein–ligand
heavy-atom distance and flag every frame with no contact within 0.5 nm.
Save a checkpoint at each boundary. Check state readback before use.

For each replica compare the two final 100 ps blocks, (300, 400] and
(400, 500] ps, with 100 reports each. Propose a mean temperature within
5 K of 302 K in each block and at most 2% change in mean density relative
to the first block. Treat these as screening thresholds. Require joint
review of both crystals for failed checks, loss of contact, pose drift
or a rotamer change. Keep all attempts visible and hold the pair until
review. Passing these screens alone cannot establish equilibration.

If admitted later, the separate 1 ns per replica would add 3,000,000
steps in total. Count frames every 10 ps from 10 through 1,000 ps after
equilibration, 100 per replica. Report coverage, including losses, before
any dry endpoint. Assay termini, sensitivity to the 162-residue model,
alternative Val111 starts and sampling precision remain unresolved.
