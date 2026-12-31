# Engine Strategy

## Initial reference engine: AutoDock Vina

AutoDock Vina is the preferred first backend because it is established, familiar and appropriate for canonical protein–small-molecule docking workflows.

The first implementation should use the cleanest stable programmatic integration available and avoid coupling BindingMT's public scientific API to Vina-specific command-line concepts.

## What Vina is for

Vina should let us validate:

- the scientific data model;
- preparation boundaries;
- search-domain handling;
- backend adapters;
- docking execution;
- sampling/scoring separation;
- result normalization;
- provenance;
- visualization;
- redocking validation.

## What Vina is not

Vina is not:

- the definition of a search domain;
- the definition of a ligand/docking partner;
- the universal scoring model;
- the permanent limit on receptor flexibility;
- the architecture of BindingMT.

## One protocol, multiple backends

Future protocols may compose:

```text
Vina sampling
    ↓
OpenMM-like physical refinement
    ↓
GNINA-like rescoring
    ↓
BindingMT ranking/analysis
```

Therefore the architecture must not require exactly one engine per protocol.

## Future engines — DESIGNED FOR

Candidates worth keeping architecturally possible include:

- GNINA or related CNN-scoring engines;
- ML pose-generation engines such as diffusion-based approaches;
- specialized macrocycle/peptide docking backends;
- other classical docking engines where licensing/distribution permits;
- a future native BindingMT engine.

No future backend is committed by this document.

The [HADDOCK3 saved-pose receiving example](validation/haddock3_saved_pose_receiving.md)
reads two original protein–peptide poses from an archived tutorial. It
qualifies H5BDM transport and whole-complex readback for that sample.
The optional execution adapter remains a proposal in
[BindingMT #54](https://git.uibcdf.org/MolI/bindingmt/issues/54).

## OpenMM for endpoint energy evaluation

The [binding free-energy study](binding_free_energy_design.md) defines the
MolSysMT-backed MM/GBSA endpoint with prepared AMBER inputs. MolSysMT
owns model preparation, coordinate queries, optional OpenMM activation
and per-force energy queries. BindingMT requests the physical profile
and combines the returned terms. The experimental implementation evaluates
the verified AMBER inputs on OpenMM Reference or one explicitly selected
CUDA device in double precision. MolSysMT has delivered
[force-group queries](https://git.uibcdf.org/MolI/molsysmt/issues/692)
and [per-context CUDA properties](https://git.uibcdf.org/MolI/molsysmt/issues/715).
The [execution record](validation/data/free_energy_execution_2026-12-14/README.md)
documents the two query modes and effective properties. Alternative
solvation models still require their own mapped provider contracts.

## Rust question

Do not rewrite Vina in Rust for the MVP.

A Rust component may make sense later if BindingMT develops a native algorithm or a clearly identified performance-critical kernel. Implementation language should follow scientific and performance requirements.

## Capability contract

A backend must declare what it can actually do. Unsupported requests should:

1. fail clearly; or
2. use an explicit documented approximation accepted by the protocol/user.

BindingMT should never silently imply scientific equivalence across engines.

The default `VinaBackend` implements `vina` and `vinardo` scoring and retains
the [early refusal for AD4 without maps](archive/vina_adapter_advertises_unsupported_ad4_scoring.md).
Only [`VinaBackend.from_autodock4_maps`](../examples/binding_cases/ad4_docking.md)
advertises `scoring_ad4`. This explicit configuration is docking-only.
It uses the existing DepDigest-guarded Python Vina 1.2.7 route with external
AutoGrid4 files, a prepared receptor PDBQT file and a prepared ligand.
No external executable, generation of maps or fallback engine is involved.
The [measured profile](validation/data/ad4_adapter_2026-12-29/README.md)
records provider versions, the physical coordinate axis, original scores,
staged files, failure controls and separate offline receiving.

The optional [water-site analysis](../examples/binding_cases/water_sites.md)
operates on a captured hydrated result. The caller selects the local
AutoDock `dry.py` and original W map explicitly. The [protocol and probe](validation/data/water_sites_2026-12-29/README.md#protocol)
document the verified bytes, Python subprocess, timeout and output checks.
The adapter uses the existing NumPy and MolSysMT dependencies. It neither
imports Vina for analysis nor needs a new engine installer. Saved-result
loading alone never launches the script. No independent engine release
or general compatibility claim follows from this source check.
The [comparison with observed water positions](../examples/binding_cases/evaluate_water_sites.md)
uses the saved classification and matching result. It invokes MolSysMT
for both projections, the oxygen selection and nearest distances.
It needs neither the upstream script nor map files at evaluation time.
The [independent geometry screen](../examples/binding_cases/screen_water_sites.md)
uses those same captures. MolSysMT selects atoms on a temporary
projection and measures distances in the original pose frame. The
audited torsion tree and the processor decisions remain intact.

[`validate_autodock4_maps`](../examples/binding_cases/autodock4_maps.md)
checks files independently of the backend. It validates the declared
map inventory and returns box dimensions and hashes. The configured
backend repeats the check with the actual ligand types and verifies
each staged map before loading. The [external AD4 replay](validation/data/autodock4_maps_2026-12-28/README.md)
uses the upstream Python API. The [single-water probe](../examples/binding_cases/water_probe.md)
uses the existing `vina` scoring path.
[`summarize_water_probes`](../examples/binding_cases/water_probe_sites.md)
accepts saved results without importing Vina. It reports the location of
each site relative to the submitted box at six decimals in Å.
In the [paired external AD4 control](validation/data/water_probes_2026-12-28/README.md#external-ad4-control),
both dry poses had different ordering in the Vina numeric array and
PDBQT. The adapter's multiset comparison verifies the numbers. Use
MolSysMT's written identities for atom correspondence.
For hydrated ligand inputs and raw output, use the [explicit MolSysMT
reader](validation/data/water_probes_2026-12-28/README.md#receiving-the-hydrated-reader)
on the reviewed provider revision. Its prepared-row maps exclude
generated W sites from the ligand RMSD.
For [nicotine redocking](validation/data/nct_2026-12-28/README.md),
the SDF and PDB checks establish a common 12-atom axis. Use
[`compare_redocking`](../examples/binding_cases/paired_redocking.md)
on the saved evaluations to separate first-pose and returned-set recovery.
For [fixed scoring on those poses](validation/data/nct_2026-12-28/ranking.md),
MolSysMT projects 13 physical rows onto the same prepared PDBQT template.
BindingMT scores each conformation with Vina and Vinardo separately.
[`evaluate_reranking`](../examples/binding_cases/reranking.md) compares
each proposed order with the saved AD4 order offline. The existing
prepared-input requirements for `compare_scores` remain in force.


## Licensing and distribution

Supporting a backend does not imply redistributing it.

For every backend/provider integration, distinguish:

- supported by BindingMT;
- detected/used when separately installed;
- installed as an optional dependency;
- bundled or redistributed by BindingMT.

Licensing, packaging and redistribution constraints must be reviewed per provider.
Architecture must not assume that every supported engine can legally or practically
be bundled with BindingMT.
