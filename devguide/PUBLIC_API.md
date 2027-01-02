# Public API guide

Canonical import and distribution: `bindingmt`. Component base diagnostics are
`BindingMTException` and `BindingMTViewerError`; viewer imports use
`molsysviewer_bindingmt`. [Scientific scope](SCIENTIFIC_SCOPE.md) distinguishes
these implemented operations from accepted future complex prediction, refinement,
binding free-energy calculation/prediction and broader interface characterization.
The declaration/persistence and first native Cartesian contact profiles are
delivered under their own explicit scope. Future operations are not advertised
as implemented exports by the naming transition.

The current BindingSite selection/projection/application profile requires resident
MolSysMT MolSys inputs. Foreign formats are explicitly refused before their
discovery; general DockingProblem input normalization has its separate contract.

Native interface contact, burial and ionic participant selectors use the chosen
`structure_index` and that structure's associated chemical state. They require a
resolvable association and preserve owner refusals; source reference-state defaults
do not override the chosen frame. [Exact correction and scope](archive/interface_participant_selection_scope.md).

## Choose an operation

The experimental footprint-to-Site 0.5 route has completed its local
application, staged SDK, cold-reader and example checks in `MolI_dev@3.14`.
See the [validation checkpoint](checkpoints/2026-11-23_footprint_site.md) for the evidence and scope.

| Need | Public route | Work performed |
| --- | --- | --- |
| Measure an existing two-chain series | `analyze_interface_ensemble` → `InterfaceEnsembleAnalysis` | Supply an explicit reference structure in a native single-state MolSys. Inspect per-proposal changes and contact fractions. [Contract](pending_proposals/mapped_interface_models.md#supplied-structure-series) · [TIM example](../examples/1tcd_interface_ensemble.ipynb) |
| Check burial sensitivity | `compare_burial_sampling` | Compare named series analyses at different point counts. Inspect paired ranges and sign reversals by proposal and original group. [Contract](pending_proposals/mapped_interface_models.md#comparing-burial-across-sampling-densities) · [Controls](checkpoints/2026-12-11_burial_sampling.md) |
| Attribute direct interaction energy | `measure_interface_energies`, `compare_interface_energies` | Inspect Coulomb and Lennard-Jones contributions between prepared partners, by group and by pair. Compare corresponding groups across compatible runs with explicit maps. [Contract](archive/interface_energies.md) · [TcTIM example](../examples/interface_energy_contributions.md) |
| Calculate native Cartesian contacts | `calculate_interface_contacts` -> `BindingInterface`; `project_footprint` -> `ContactFootprint` | Use public MolSysMT selection/inspection/maps/contact/distance operations; retain exact atom/group witnesses and independent positive/empty footprint persistence. Explicit cutoff/structure/source and a bounded dense profile are required. |
| Place explicit partners in a common template frame | `model_complex_from_template` | Rigidly place native single-chain partners on declared template chains. The optional report preserves occurrence maps, fitted anchors and transformations or the reason a candidate is unavailable. With [invariant anchors](archive/invariant_template_complex_placement.md#invariant-anchor-profile), it also records full-sequence proof, projection and coverage. [Public call and interface example](archive/rigid_template_complex_placement.md#public-call-and-result) |
| Check a saved native burial against its original MolSys | `BindingInterface.check_burial_context(molecular_system, source_id=...)` | Check the exact recorded label, original frame and atom axes, selected geometry, radii, group membership and state. Return detached observation identities, producer metadata and ordered native context facts. The caller supplies the live MolSys and its independent source binding. |
| Declare/preserve an interface question | `characterize_interface` → `BindingInterface` | Compose caller-declared participants/analysis outcomes; inspect/copy/revise and exclusively save/read experimental core JSON. No molecular or provider execution. |
| Preserve an original PISA analysis | `BindingInterface.from_topomt` | Explicit optional public-owner intake; preserve original completed/zero/failed/unknown evidence, attribution and typed measurements in experimental Interface 0.6. |
| Project reported contact atoms | `BindingInterface.project_reported_footprint` → `ContactFootprint`; `check_context` | Recover/check the unchanged complete original native source through TopoMT and MolSysMT; preserve exact participant/group contributors and historical correspondence in experimental Footprint 0.2. |
| Interpret observed contact members as a candidate site | `ContactFootprint.to_binding_site` → `BindingSite` | Explicit source/claim/reason; preserve complete nonempty Footprint 0.1/0.2 evidence and its source structure in new experimental Site 0.5, with unknown binding support/state transport and no molecular work. |
| Interpret an original pocket as a candidate site | `BindingSite.from_topomt` → `BindingSite` | Select the source-bound Pocketeer record and preserve its original views, correspondence and measurements in Site 0.6. Use the original bundle for fresh fixed-member placement. [Saved pocket workflow](binding_site_topomt_receiving.md) |
| Export an ensemble of mapped BindingSite occurrences | `export_site_ensemble`, `read_site_ensemble` | Save and reopen independent prepared H5MSM files and resolved regions. Preserve a reference occurrence ID, local state and ordered atom maps. [Experimental ensemble 0.1](pending_proposals/export_binding_site_ensembles.md#reusable-export-01) |
| Use a mapped prepared receptor with its original TopoMT box | `DockingProblem(..., prepared_receptor=..., receptor_preparation_map=...)` | Keep the original source for the box. Compose the MolSysMT map from the normalized original to the preparation input with the actual preparation and writer reports, then check fixed members at Vina staging. [Exact 2PK4 check](checkpoints/2026-11-24_topomt_source_frame.md#production-mapped-receptor-admission) |
| Read saved observations | `DockingPose.from_dict`, `DockingResult.from_dict`, `DockingOutcome.from_dict` | Validate and restore records without reconstructing a molecular problem or running an engine. |
| Save and inspect a portable study | `h5bdm.write_docking`, `h5bdm.write_site_interface`, `h5bdm.read` | Save original native records and H5MSM in one experimental H5BDM 0.1 file. Docking supports complete and explicit partial structure coverage. Check selected ligand bindings or original site/interface context separately from historical readback. [Quickstart](../QUICKSTART.md#save-and-open-an-h5bdm-study) · [Format and evidence](h5bdm_implementation_plan.md) |
| Save an existing pose association | `h5bdm.write_pose_interactions(path, pose_interactions)` | Take the original position and ordered map from `PoseInteractions`, save its full docking result and native analyses, and validate the staged H5BDM before publishing the new path. [Quickstart](../QUICKSTART.md#save-an-existing-pose-association) |
| Save an in-memory docking study | `h5bdm.write_docking_result(path, result, molecular_system, *, pose_to_structure, ligand_atom_indices)` | Store the full result and existing mapped complex. Use one common ordered ligand atom map and explicitly pair original pose positions with carrier structures. [Quickstart](../QUICKSTART.md#save-a-result-and-a-mapped-complex-in-memory) |
| Save and open named docking results together | `h5bdm.write_docking_study(path, *, snapshots, assets=None, expected_sha256=None)` and `h5bdm.read` | Package saved complete or partial docking snapshots. Use `study.entry_names` and `entry=` to read and verify each result with its own carrier. Keep the original payloads and optional study-level audit records. [Quickstart](../QUICKSTART.md#save-and-open-several-named-docking-results) |
| Inspect available evidence | `audit_pose`, `audit_result`, `verify_captured_inputs` | Cross-check supplied mappings/captured bytes offline. An internally consistent record is not authenticated provenance or chemical validation. |
| Change a result's order | `DockingResult.rank_by` | Stable ordering of existing scores, with ranking history; no new score or search. |
| Declare/preserve a binding-site hypothesis | `BindingSite.from_residues`, `from_definition`, `from_atoms`, `from_groups`, `from_sphere`, `from_box` | Detached declarations, explicit source/scope/frame and versioned persistence; no molecular resolution or domain placement. |
| Capture fixed selected membership | `BindingSite.from_selection` | MolSysMT-owned native inventory or one-structure atom/group selection; evaluated query/state history in experimental Site 0.4, with no live-rule or binding claim. |
| Apply native membership as a search box | `BindingSite.to_search_domain`, `BoxRegion.to_backend_box(problem=...)` | Complete fixed support, explicit padding, source/normalized checks and final mapped PDBQT containment; no current-finding or chemical-equivalence claim. |
| Project a native site region / admit saved output | `BindingSite.resolve_region`, `BindingSite.region_from_dict` | Source atom/group membership, explicit derived maps/state/occurrences and coverage; detached experimental 0.1 result, with no binding or placement claim. |
| Exchange a receptor, peptide sequence and optional site | `export_binding_request`, `BindingRequest.read`, `validate_carrier` | Sequence-first request 0.1. Record the exact H5MSM, selected structure and state, peptide declarations and supplied or absent site. [Quickstart](../QUICKSTART.md#export-a-binding-request) · [Request contract](binding_site_owner_receiving.md#public-sequence-first-request-01) |
| Associate and recover a saved regional hypothesis | `BindingSite.with_pharmacophore`, `pharmacophore_association`, `load_pharmacophore` | Exact historical region, recognition context, inventory and owner hypothesis. Core Site reading works independently of the optional owner and assets. [Regional association](binding_site_pharmacophore_association.md) |
| Describe a physical region | `BoxRegion` | Quantity-aware box construction. `from_selection` additionally reads a molecular system through MolSysMT. |
| Declare molecular inputs | `DockingProblem`, `DockingProblem.for_redocking` | Resolve supported inputs/selections/states through MolSysMT. This can read/convert molecular data. |
| Make explicit preparations | `prepare_receptor`, `prepare_ligand` | Request named MolSysMT stages and optionally [retain fixed waters](../examples/binding_cases/fixed_waters.md) as rigid receptor atoms. |
| Inspect preparation declarations/charges | `assess_preparation`, `audit_preparation_charges` | Inspect a prepared object; neither certifies general chemical validity. |
| Declare engine parameters | `VinaProtocol` | Construct/validate parameters; construction itself does not run Vina. |
| Search or evaluate a prepared pose | `dock`, `score`, `VinaBackend` | Invoke the selected engine; may prepare supported inputs, allocate maps and perform native work. Scoring is a distinct operation from search. |
| Run a prepared collection | `dock_many` → `DockingOutcome` | Execute serially as the caller advances the iterator; no hidden preparation phase, global ranking or parallel executor. |
| Compare two native docking results with different fixed waters | `compare_fixed_water_docking` | [Check the captured inputs](../examples/binding_cases/compare_fixed_waters.md), identify waters on the original axis and measure the change in top ligand pose. |
| Validate an external AutoGrid4 map set | `validate_autodock4_maps` | [Check required types, grid and hashes](../examples/binding_cases/autodock4_maps.md) and recover the box without starting Vina. |
| Run a dry or hydrated AD4 search | `VinaBackend.from_autodock4_maps`, `dock` | [Use external maps](../examples/binding_cases/ad4_docking.md) and retain the physical ligand and generated sites separately. |
| Classify generated water sites | `classify_water_sites` | [Process captured poses](../examples/binding_cases/water_sites.md) with a verified local AutoDock script and original W map. |
| Compare retained sites with observed oxygens | `evaluate_water_sites` | [Check matches and misses per pose](../examples/binding_cases/evaluate_water_sites.md) with the saved classification and one explicit reference selection. |
| Join decisions, geometry and optional recoveries | `compare_water_docking` | [Compare by seed and pose](../examples/binding_cases/compare_water_docking.md) |
| Measure ordered scaffold motion without a fit | `evaluate_core_motion` | [Supply both axes](../examples/binding_cases/core_motion.md) |
| Check retained sites against both partners | `screen_water_sites` | [Inspect conflicts and nearby N or O atoms](../examples/binding_cases/screen_water_sites.md) using a captured hydrated result and its saved classification. |
| Select one rigid water from repeated probes | `select_water_probe_site` | [Trace the complete pose](../examples/binding_cases/water_recovery.md#choose-one-complete-water-pose) or keep an abstention. |
| Compare dry and water-assisted ligand recovery | `compare_water_recovery` | [Measure first and best poses](../examples/binding_cases/water_recovery.md#compare-first-and-best-recovery) per case, intervention and seed. |
| Summarize repeated single-water docking | `summarize_water_probes` | [Reopen the captured searches](../examples/binding_cases/water_probe_sites.md) and inspect candidate positions, seeds and pose membership. |
| Compare existing fixed-score observations | `compare_scores` | Validate actual matching preparations/identity through MolSysMT; no new scoring/search. The accepted profile is Vina/Vinardo 1.2.7 `lig_inter`. |
| Measure recovery against a reference | `evaluate_redocking` | Molecular correspondence/geometry through MolSysMT with explicit reference, cutoff and frame/symmetry policy; no new search. |
| Combine compatible evaluation reports | `summarize_redocking` | Offline cohort/denominator checks; incompatible populations are refused. |
| Associate saved interaction analysis | `bind_interactions` → `PoseInteractions` | Validate an existing analysed carrier against one selected pose. Does not run a detector or infer atom matching. |
| Explore interactively | `view` (`show` is the same function) | Construct/use MolSysViewer and its BindingMT addon; rendering/communication has separate live acceptance. |
| Estimate an experimental MM/GBSA endpoint | `bindingmt.free_energy.estimate_mm_gbsa`, `validate_mm_gbsa_preparation`, `MMGBSAResult` | Combine declared role terms or evaluate the received matched AMBER models through MolSysMT and OpenMM OBC2/ACE. Preserve the role terms, frame selection, weights, preparation checks and omitted corrections. [Worked controls](../examples/README.md#samples-benchmarks-and-interoperability-checks) |
| Implement an extension | `SearchDomain`, `DockingProtocol`, `DockingBackend` | Existing abstract contracts. Only add a concrete implementation for an accepted workflow. |
| Inspect version or units | `__version__`, `__print_version__`, `pyunitwizard` | Version value/printing and the provider module. PyUnitWizard retains ownership of its API. |
| Handle a diagnosed local failure | `exceptions` | Public aliases to the existing BindingMT catalog classes; see below. |

### Read and audit a caller-owned file

This example reads an existing JSON result. It writes no file and performs no
molecular reconstruction, preparation, engine operation or visualization.
Replace `saved-result.json` with your own input path.

```python
import json
from pathlib import Path

import bindingmt as bmt

record = json.loads(Path('saved-result.json').read_text(encoding='utf-8'))
try:
    result = bmt.DockingResult.from_dict(record)
except bmt.exceptions.ArgumentError as error:
    print(error.code, error.extra.get('arg_name'))
    raise

report = bmt.audit_result(result.to_dict())
print('Poses:', len(result))
print('Evidence:', report['status'])
if result.top_pose is not None:
    print('Selected pose:', result.top_pose.pose_id)
```

Audit status is `consistent`, `incomplete` or `inconsistent`; contradictions
take precedence over missing evidence. A restored record can be usable while
its evidence is incomplete. Native memory failures during quantity/protocol/
reference checks propagate to the caller rather than becoming an audit verdict;
see [the source correction](validation/audit_resource_errors_2026-11-09.md).
`verify_captured_inputs` takes the **artifacts
mapping**, such as `record['provenance']['backend_artifacts']`, rather than the
whole result. Missing captures remain missing evidence.

`summarize_redocking` preserves original evaluator identity when receiving
historical schema-1.0 evidence. Exactly one version key is required: original
`dockingmt_version` or current `bindingmt_version`; both together, a missing
recognized version or an invalid value refuse. Cohorts compare the entire original mapping without translating producer
names. The current summarizer has its own identity and earns no originating
measurement credit. See the [#113 evidence](archive/redocking_summary_receiving_controls.md).

## BindingSite declarations and elementary geometry

The locally implemented `ContactFootprint.to_binding_site(source=..., claim=...,
reason=..., name=None)` interprets nonempty observed members as a new Site 0.5
hypothesis. It retains the complete original footprint as required
`footprint_origin`, original source indices/structure and explicit caller
interpretation; source chemical-state transport and binding support remain
unknown. Reading/interpreting performs no molecular lookup. Its
[finite contract](binding_site_footprint_interpretation.md) distinguishes the
historical source controls from the later application, SDK, reader and
example checks. Earlier Site profiles remain unchanged.

The [first site profile](binding_site_data_core.md) delivers
`BindingSite.from_residues(source=..., address_space="author_residue", residues=...)`
and `from_definition(source=..., claim=..., criterion=...)`. It requires no MolSys,
coordinates or selection. String residue IDs, chain/insertion unknown versus empty,
source revision and declared structural scope retain their own meanings.
`structure_indices` names source positions; optional `chemical_state_indices`
aligns declared states, including unknowns. No molecular check or detector is run.

`inspect()` and detached `definition`, `views`, `context`, `evidence` expose
not-supplied/declared-empty/unresolved membership and unknown binding support.
`with_evidence` adds an attributed source annotation with its exact original
claim reference. `with_definition` records a new immutable interpretation and
cites no previous observation unless `evidence_refs` explicitly asks for it.
The original observations and claim refs stay unchanged. Criterion/annotation
parameters are finite declared data; they gain no physical interpretation or
owner-method execution merely by being stored.

`record_id`/`site_id` identify the immutable declaration; copy/read preserve it,
while derivations create a new identity with an exact parent/reason. `definition_ref`
includes record ID, content SHA-256 and definition key. Experimental 0.1
`from_dict`/`read` need `experimental=True`; `save` exclusively creates. Version
0.1 is separate from the package/source tag 0.1.0. Optional namespaced data require
`required=False`; unavailable required semantics refuse. The subsequent
[membership profile](binding_site_membership.md) adds `from_atoms(source=...,
atom_indices=...)` and `from_groups(source=..., group_indices=...)` with ordered
nonnegative unique source indices. Lists, tuples and one-dimensional NumPy integer
arrays are admitted; no selection, source-bound check or group-to-atom expansion
occurs. These factories emit experimental 0.2 and report `declared` membership;
old 0.1 factories/records stay unchanged and readable.

The [geometry profile](binding_site_geometry.md) adds
`from_sphere(source=..., center=..., radius=..., frame=...)` and
`from_box(source=..., center=..., lengths=..., frame=..., axes=None)`. Supply
explicit finite lengths; radius/full box lengths must be positive. The explicit
Cartesian frame admits `pbc=False`; optional box axes retain right-handed local
row-basis orientation. One saved geometry is independent or refers to at most one
source-structure occurrence. The detached `geometry` property returns quantities
in nm using the active quantity form, plus frame/axes; it is None for the earlier
nongeneric views. These factories emit experimental 0.3; old factories retain
their own 0.1/0.2 profiles. Geometry membership stays not supplied, binding support
unknown and placement not assessed until the explicit operation below. Molecular
inclusion, transformed/ensemble operations and optional owner receiving retain
their separate profiles. Shared length
admission and saved-box reading preserve original OS/resource failures; see
[#115](archive/length_quantity_oserror.md).

The subsequent [C2 offline geometry substep](binding_site_domain_geometry.md)
is internal. Ordinary BoxRegion records can preserve its experimental 0.1 recipe
with the complete original site, request and quantities; unassessed placement
refuses numerical backend export. Plain boxes and selection recipes keep their
existing behavior. No public `BindingSite.to_search_domain` or successful molecular
placement is delivered by this substep; that route still requires its actual
input/assurance/check-use receiving.

The [declared-geometry application](binding_site_geometry_application.md) now
extends `to_search_domain` with explicit `frame_id` and methods `sphere_enclosure`
or `axis_aligned_box`. The caller associates that saved Cartesian frame with the
original native source; matching names are not alignment evidence. The operation
captures the whole selected source frame, checks the actual normalized input and
requires its actual problem at numerical export. It selects no geometric atom
membership and does not require receptor atoms inside the box. Original frame
changes require explicit recapture, while historical geometry remains readable.
Vina staging also checks directly retained original atoms, written coordinates
and effective rounded-box enclosure. The bounded first profile, prepared-frame
retention restriction and unsupported richer assurances are in the linked contract.

Molecular input normalization propagates the original `MemoryError` and
`OSError(errno.ENOMEM)` rather than calling them invalid input. Other OS/provider
failures keep their field-local diagnosis and original cause; see
[#116's source correction and qualification limits](archive/molecular_input_os_resource_error.md).
The [client-received MolSysMT #746 offer](binding_site_molecular_contract_receiving.md)
supplies the finite public molecular facts used by the subsequently delivered
[C1 region profile](binding_site_region.md). The actual public
`site.resolve_region(original_molsys, structure_index=...)` now returns a detached
experimental 0.1 Mapping for atom/group membership. Access
`region['projection']['exported_target_atom_indices']` and inspect entry-level
missing/generated members and coverage. Groups require explicit
`expansion='source_members'` or `'target_group_members'`. A separate `target`
requires `atom_map` and full target-to-source `structure_correspondence`;
`target_structure_index` disambiguates repeated occurrences. Known selected
structure/state associations are mandatory; no reference-state fallback occurs.
Complete coverage is the default; `coverage_policy='allow_partial'` preserves
omissions without weakening map/context admission. Caller asset association and
consistent inputs remain required; internally valid maps prove no common origin.

`BindingSite.region_from_dict(record, experimental=True)` checks this saved result
without molecular queries; ordinary JSON persistence suffices. It preserves the
complete original site and producer, checks digest/refs/ordered relationships and
delegates typed map validation to MolSysMT's data-only public route. It does not
reassess current source/frame/binding applicability. `inspect()` on a membership
declaration now reports projection capability, while its declaration's resolution
remains `not_performed`. Other views still report no molecular projection.
The subsequent [native selection profile](binding_site_selection.md) implements
`BindingSite.from_selection(original_molsys, selection='all', source=...,
element='atom', syntax='MolSysMT', structure_indices=None, chemical_state=None)`.
The required descriptor associates the original source. Default inventory
withholds Structures and uses the known reference state; one explicit occurrence
uses its known associated state by default. An explicit incompatible state refuses.
Ordinary strings and unique flat/scalar numeric indices are accepted; external
`@` bindings, nested/duplicate/boolean selection and trajectory aggregation refuse.
No local syntax parser or contact/geometry calculation is introduced.

The immutable Site 0.4 payload captures evaluated membership/query/provenance;
its existing saved-record lifecycle needs explicit experimental opt-in.
`inspect().selection_capture` exposes historical context. Subsequent region
projection checks captured source counts and state and uses fixed members without
rerunning the predicate. Typed reading does not establish current source or
predicate applicability. Existing explicit atom/group factories retain 0.2.
Expression resource-error identity is received at exact MolSysMT source 6deb0200;
[the public consumer controls](binding_site_selection.md#provider-resource-correction-received--2026-11-14)
retain original resource/process-control objects and ordinary parser causes.
The consumer neither unwraps causes nor implements a workaround selector. Richer addressed/ensemble
resolution and richer saved-geometry/current-finding placement remain pending.
The subsequently delivered [native C2 application](binding_site_application.md)
implements `site.to_search_domain(original_molsys, method='enclosing_box',
padding=...)` on complete nonempty atom/group support, with existing C1 structure/
state/expansion choices. It returns the existing BoxRegion with a separate
experimental application 0.1 recipe, full original Site/region, bounds, quantities
and exact position digest. No coordinates are copied into the Site or recipe.

`BoxRegion.to_backend_box(problem=...)` requires the actual problem for this
recipe and rechecks original and normalized support; plain boxes retain their
old export path. `problem.search_domain_application` is detached historical
construction evidence, preserved in normal problem/result records; reconstruction
with explicit sources checks it again. Original source structure 2 maps to local
normalized structure 0. Vina's final staging additionally composes native
preparation/writer maps and checks direct retention, full-precision positions,
actual submitted PDBQT and the actual rounded engine box before engine creation.
Missing support or inadequate explicit padding refuses. No current-finding,
chemical-equivalence or native-engine scientific qualification is inferred.
Historical BoxRegion reading needs no live source and never authorizes export.
Placed saved sphere/box and stronger or independently transformed applications
keep separate gates. Earlier wire versions,
record producers and 0.1.0 source tag are unchanged; no shared schema is frozen.

## Interface declarations and experimental persistence

The [implemented first data profile](binding_interface_data_core.md) documents
required question/participants/grouping, original analysis outcomes/authority,
immutable identity/parents and the exact versioned record. `summary()` resolves
no assets or molecular correspondence. `copy()` preserves identity;
`revise(question=..., reason=...)` creates an interpretation with a new identity
while retaining original analysis claims. `save(path)` exclusively creates;
`BindingInterface.read(path, experimental=True)` and `from_dict` require explicit
experimental opt-in and validate content integrity. Stronger assurances, typed
provider carriers and richer physical/projection profiles remain unsupported by that
declaration operation. The separate [native contact profile](binding_interface_contacts.md)
implements actual Cartesian calculation, sealed cutoff/distances and positive/empty
footprints. `contact_calculation` exposes detached expert evidence. Native result
records use experimental 0.2; `ContactFootprint` uses 0.1 and has its own copy/save/read.
Both readers preserve history without molecular operations or current-use reassessment.
The format version 0.1 is separate from the package's 0.1.0 tag.

[Local Foldseek-Interface retrieval](validation/data/interface_search_2026-12-27/README.md)
provides `run_foldseek_interface_search` for explicit single-state dimers
and `read_foldseek_interface_search` for offline replay. Both require
`experimental=True`. Only the local runner requires a Foldseek executable.
Scores and assignments use extracted interface axes. Full-chain
correspondence remains unresolved.

The optional [saved PISA profile](binding_interface_topomt_receiving.md) adds
`BindingInterface.from_topomt` for actual public `PisaOutput`/`ProviderRun` input,
detached `topomt_analyses` and explicit `recover_topomt`. Experimental Interface
0.6 preserves original analysis authority, quantities, attribution and outcomes.
`project_reported_footprint` admits `h-bonds`/`other-bonds`, one finding and a named
participant on the unchanged complete original MolSys; it returns independently
readable experimental Footprint 0.2. `check_context` explicitly produces a new
source-correspondence receipt without rewriting history. No original engine runs;
core read/copy/summary needs no optional owner or asset. Other versions retain
their meaning; a native footprint 0.1 is not a reported PISA footprint. See the
[saved-analysis example](../examples/preserved_interface/README.md).

The [native SASA/burial profile](binding_interface_burial.md) adds
`calculate_interface_burial` with explicit probe, sample density and supplied-H
policy. MolSysMT extracts/calculates A, B and A+B at fixed coordinates; BindingMT
composes both side losses and mapped atomic/group contributions. `burial_areas`
returns quantities under `sides`, `total` and `mean_side` (half the sum).
`surface_calculation` exposes detached expert evidence; summary reports numerical
usability and partial group coverage. Preserve signed values and inspect
`burial_usable`; this result infers no binding strength or positive-area footprint.
Its experimental 0.3 record has independent source/quantity/projection checks and
safe offline copy/save/read. One completed surface-result reference also represents
an evaluated zero; it is not a positive interface finding. A surface record has
no contact calculation; contact projection requires a separate contact result.

The [native ionic/H0/H1 profile](binding_interface_native_interactions.md) adds
`characterize_interface_interactions` over explicitly named full MolSysMT analyses
and a binary participant grouping, including composite sides. It delegates whole-
center checks and strict observation queries; `interaction_analyses` and summary
retain positive/empty coverage, original occurrences, criteria and producer data.
`build_interface_pharmacophore` explicitly rechecks the unchanged full source and
uses PharmacophoreMT for an observed participant with explicit radius/duplicate
policy. `with_pharmacophore(hypothesis=..., hypothesis_ref=..., participant=...)`
creates a new associated record with exact original context/site/contributor links.
New ionic records use experimental **0.5**, with explicit ordered
`context.analysis_names`; reading does no asset lookup. Full
molecular analyses and hypotheses retain their owner-native persistence. Optional
PharmacophoreMT is an optional dependency managed through DepDigest and the
uibcdf Conda route. Pint is the reference for the finite native profile. The
[quantity scope](checkpoints/2026-11-24_unit_policy_receiving.md#bindingmt-qualification-scope)
records alternate-session tests and the provider follow-up for unyt construction.

[Order/compatibility #114](archive/interface_json_object_order.md) keeps JSON
object order irrelevant to contact/surface orientation and native analysis identity.
`interaction_analysis_order` returns the saved explicit order, or `None` for an
old 0.4 collection without original ordering evidence. Original 0.4 records stay
readable without rewriting. `build_interface_pharmacophore(..., analysis_names=...)`
requires that explicit exact-cover order for new construction from such an old
collection and marks it caller supplied; saved known order cannot be overridden.
An actual old 0.4 reader refuses 0.5. Contact 0.2/surface 0.3/footprint 0.1 retain
their formats and recover orientation only from original ordered operation axes.

The [H-R2 annotation profile](binding_interface_characterization_annotation.md)
adds `with_characterizations(molecular_system, *, characterizations, participant,
query_ref=None)` to native ionic results. It returns a new immutable record with
its immediate parent, original contact/surface records and exact participant atomic
witnesses; `characterizations` exposes detached evidence. Current source/group/
state/radius/geometry checks precede composition, while saved checks stay historical.
An optional caller-declared saved query reference performs no native recovery or
context upgrade. The operation touches no query parameters/files, adds no feature
or binding interpretation and needs no PharmacophoreMT import. Core read validates
the optional namespaced annotation/embedded records offline without molecular work.
The first profile requires whole binary-side targets and identity source axes;
other mappings/partial composite-side annotation need separate admission.

## Units, positions and ownership

Pass physical quantities with their units, for example
`bmt.pyunitwizard.quantity([1, 2, 3], 'nm')`. Pose coordinates are normalized to
nanometres internally; records carry explicit units. Backend conversion names
its target unit (`BoxRegion.to_backend_box(unit='angstrom')`). Reading a record
must not reinterpret its values using the application's current unit policy.

`result[i]`, `PoseInteractions.pose_index` and `DockingOutcome.index` use
zero-based positions. `view(..., pose_rank=1)` uses a **one-based collection
position**, despite its historical parameter name. Neither is a scientific
rank or a stable pose identity. `DockingResult.top_pose` selects the first pose
with `rank == 1`, otherwise the first current pose, otherwise `None`; it does
not sort scores. Use explicit `pose_id` and partner/receptor state IDs when
associating observations. Optional unknown IDs do not establish identity.

`result.poses` returns a fresh list containing the live pose objects. Indexing,
iteration, `top_pose` and pose coordinate access also expose live objects/data.
Public pose attributes include `scores`, `rank`, `pose_id`, `partner_state_id`,
`receptor_state_id` and `metadata`. Constructors do not promise a recursively
detached copy of every supplied Python object. Keep borrowed molecular inputs
stable while an operation uses them.

`to_dict`/`from_dict` provide detached observation snapshots for pose/result/
outcome records. Prepared ligand/receptor `to_dict` and problem `to_dict` also
detach their declaration lists and nested metadata. Problem `from_dict` detaches
consumed declarations and selections; explicit live receptor/partner arguments
remain borrowed, and unused/replaced record payloads are not copied. `ranking_history` and score-definition access also detach their
evidence. A Python snapshot may contain caller-supplied NumPy values, tuples,
sets or other metadata: `to_dict` is **not a universal JSON encoder**. Select
JSON-compatible metadata before using `json.dumps`; never erase units or
scientific evidence merely to serialize it.

Prepared declaration exports retain their existing schema and omit coordinates
and `source_molsys`; they are not full molecular checkpoints. Keep native
molecular systems through the provider's supported persistence route. Copying a
Python declaration needs memory proportional to that declaration, while leaving
the live molecular source outside the copied payload.

When a source is identified as an existing file, an open/read failure propagates
its original filesystem exception. It is not recorded as literal text or
reclassified as changed scientific content. Successful hashes and explicit
literal/nonfile inputs retain their existing interpretation.

`rank_by(score_name, ascending=True)` returns a new ordered result with new pose
objects, stable ties and recorded ranking evidence. It validates score
descriptors and states; it does not prove chemical comparability. The explicit
direction controls ordering. Its attached problem remains borrowed/reused.

`compare_scores` additionally validates supplied preparations and correspondence
through MolSysMT. Its [54-case installed software controls](validation/installed_score_comparison_2026-11-10.md)
exercise method/reference compatibility, units, direction, grouping, ties and
refusals with explicitly synthetic molecular seams. Passing those controls is
separate from validating a real molecular comparison or its scientific meaning.

`result.reconstruct_problem(...)` is an explicit molecular operation; it can
read/convert supplied or retained source inputs and attaches the problem only
after validation. `DockingProblem.from_dict` also resolves molecular inputs.
Prepared objects export dictionaries but have no public `from_dict` codec;
their exported preparation record is not a lossless native molecular archive.
See [molecular inputs](archive/use_molsysmt_as_canonical_molecular_input_for_the_core_mvp.md) and
[record contracts](validation/result_export.md) for the detailed boundaries.

## Native docking quickstart receiving

The [docking quickstart](../QUICKSTART.md#dock-from-molsys-or-h5msm) starts
with a declared receptor and ligand as MolSys or H5MSM, prepares them
explicitly and saves `DockingResult` as JSON. Exporting a pose to H5MSM
uses its verified atom map and the matching prepared ligand. Keep the
original H5MSM inputs for their complete molecular states. Vina receives
PDBQT internally. Users can also supply existing prepared PDBQT or opt in
to retaining the submitted bytes inside the result for audit.

On 2026-11-26, one search with two synthetic methanol systems returned
two poses on BindingMT `c3ca332`, MolSysMT `be9aadc` and PyUnitWizard
`d9f7b23` in the `MolI_dev@3.14` environment (Python 3.14.10). Vina 1.2.7
ran from the isolated overlay already recorded in the
[OpenPLBind checkpoint](pending_proposals/qualify_openplbind_references.md).
The loaded MolSysMT and Vina extension SHA-256 values were respectively
`baf0ea84c0e5bfd9974f9edac54e307962b8772d3ea42e3f3e37270422c096ce` and
`d911feae47031bb4ea148ea6bdc74f24117449af25db49f4c8768e7b79673143`.
The initial harness expected `consistent`; the two uncaptured PDBQT payloads
correctly produced `incomplete`. Replay of the final guide
(`6ba8066b6eeef7f7f86e2f24b5042cef5d8186601f8bc37050d31055ebb0204c`)
reused the saved JSON with zero searches. The JSON round-tripped byte for
byte, the exported H5MSM coordinates matched the returned mapped pose
exactly, existing outputs and both inputs were preserved, and the alternate
PDBQT problem constructed successfully.

The local logs and hashes are under `.molsyssuite/t1-installed-20261125/`
in `native-docking-quickstart-01` and `native-docking-quickstart-replay-final`.
Both cells used one logical CPU and a 13 GiB available-memory reserve. The
source smoke check covers persistence and usability on the fixture. The
7U2Z search and the full regression retain their separate checkpoints.
BindingMT maintains the live example here and the installed 0.1.0 workflow
continues to use its two frozen quickstart fixtures. Three focused fixture and
reporting tests passed locally with Pytest Receptor. Remote CI was skipped.

## Declare resources and scientific choices

Choose engine CPU use explicitly, especially on a shared machine:

```python
import bindingmt as bmt

protocol = bmt.VinaProtocol(cpu=1, seed=17, capture_backend_inputs=True)
```

The current API default is `cpu=0`, passed to Vina's automatic CPU selection;
it does not impose a one-worker limit. This example constructs parameters only.
The declaration does not reserve memory or CPUs. Apply the execution host's
resource policy before running an engine.

Other defaults include `exhaustiveness=8`, `n_poses=9`, energy range 3 kcal/mol,
`seed=None`, `scoring='vina'`, `allow_provisional_preparation=False`,
`capture_backend_inputs=False` and `collect_timings=False`. Native capabilities
and supported adapter routes still govern which scoring method can run.
Construction accepting a method name alone is not backend qualification.

During automatic preparation, an empty `active_torsion_bonds` list keeps the
ligand rigid; supplied prepared/PDBQT inputs retain their own torsion trees.
For a fixed-water receptor, call `prepare_receptor` explicitly and pass
its return value as `DockingProblem(receptor=..., ...)`. Keep waters out
of the base `selection`. Use `fixed_waters` to select each modeled oxygen
or whole neutral O,H,H molecule on the same input. MolSysMT checks the
full graph before extraction. `None` skips this operation and keeps the
existing selection behavior. See [admission and atom numbering](validation/data/fixed_waters_2026-12-28/README.md).

`compare_fixed_water_docking(result, other_result)` accepts two native
`DockingResult` objects, including reopened records. Use one modeled
source and index order, one prepared ligand and a common `BoxRegion`.
Use the same Vina or Vinardo 1.2.7 protocol with a positive seed,
explicit CPU count and `capture_backend_inputs=True`. Inconsistent or
incomparable evidence raises `ArgumentError`. The [comparison report](validation/water_docking.md#what-the-comparison-checks)
describes the change from the first result to the second in input oxygen
indices. It preserves each native score and measures the top ligand pose
RMSD without alignment. It runs no new docking.

`validate_autodock4_maps(map_prefix, *, receptor_pdbqt, ligand_types,
hydrated=False, expected_sha256=None)` checks the files for a declared
Vina 1.2.7 AD4 experiment. Supply the prefix without `.TYPE.map` and a
nonempty list or tuple of physical AutoDock4 types. The procedure always
requires `e` and `d` and requires `W` when `hydrated=True`. It checks
all matching maps, including extras, against the same six header fields
and the declared point counts. It compares the receptor basename with
`MACROMOLECULE`. The report contains a SHA-256 inventory by basename
and PyUnitWizard records for center, size and spacing. With a trusted
`expected_sha256` the inventory must match exactly. Otherwise the hashes
describe the supplied files only. See the [1UW6 replay](validation/data/autodock4_maps_2026-12-28/README.md)
for file checks and the limits of the external workflow.

`classify_water_sites(result, *, dry_script, water_map, timeout_seconds=60, return_recorda=False)`
accepts a live or reopened [hydrated AD4 result](../examples/binding_cases/ad4_docking.md)
with `capture_backend_inputs=True`. It checks the supplied paths against
the reviewed script digest and original map inventory, rejects named
receptor waters and runs one local Python subprocess per pose. The
positive integer timeout applies separately to each invocation. The
detached JSON report follows original model order and keeps the current
rank, site serial, branch, row index, position in nm, label, status,
reason and sampled map affinity where available. Missing map samples
and overlap removals remain unresolved. See the [protocol and limitations](validation/data/water_sites_2026-12-29/README.md#protocol),
especially the WAT name rule. Results do not measure water occupancy.

This classifier, `compare_water_docking`, `evaluate_water_sites`,
`screen_water_sites`, `select_water_probe_site`,
`compare_water_recovery` and `evaluate_core_motion`
offer a native [Recorda view](pending_proposals/recorda_review.md).
Pass the boolean `return_recorda=True` for `(report, operation_record)`.
A caller session controls payloads and exclusions. Otherwise the explicit
request creates a private journal. An unsupported explicit request fails
before the calculation. The ordinary return stays a dictionary. The
comparison records unavailable references separately from zero matches.
The core record summarizes the paired axes and measured displacement.

`compare_water_docking(water_runs, *, overlap_cutoff='2.03 angstrom',
contact_cutoff='3.5 angstrom', return_recorda=False)` accepts a nonempty
name-to-run mapping.
Each run contains `result` and `classification`. Optional `screen`,
`evaluation` and `ligand_evaluation` supply saved geometry, oxygen matches
and positional redocking against a coordinate reference. The latter can
declare an ordered physical ligand subset via `context.problem_info.physical_indices`.
BindingMT checks each row against the capture, recomputes geometry,
oxygen matches and positional RMSD, and refuses duplicate seeded captures.
Distances allow rounding at 1e-12 absolute and relative tolerance in Å.
Each row keeps decisions, geometry and recovery separate. Unknown matches
remain null. Repeated sites count as occurrences. Inputs still require
trusted provenance and a common physical frame.

`evaluate_core_motion(pose, reference, *, pose_atom_indices,
reference_atom_indices, reference_id, core_treatment, reference_info=None,
return_recorda=False)`
accepts one named pose and one coordinate quantity. Supply two ordered,
nonempty, unique zero-based axes of equal length. The caller declares
chemical equivalence and the applied treatment (`fixed`, `restrained`,
`free`). MolSysMT measures the ordered pairs without fitting or wrapping.
The report includes angstrom quantity records, first maximum position,
source digests and any caller-declared reference information.
This operation neither samples a pose nor verifies a claimed restraint.

`evaluate_water_sites(result, classification, reference, *, selection,
site_cutoff='1.5 angstrom', reference_info=None, return_recorda=False)` accepts the same
captured result and its `classify_water_sites` report. It checks the
input and output projections, model identities, ranks, coordinates,
site decisions and totals. No engine or processor runs. The caller
is responsible for authentic input files and a shared receptor frame.
Use one structure and a MolSysMT selection of distinct oxygen atoms in
recognized water groups. Record extra declarations as a finite JSON
mapping in `reference_info`.

For each model a retained site and an observed oxygen match when each
is the other's nearest neighbor within the inclusive, nonnegative
length cutoff. MolSysMT resolves ties by first position on each local
axis. There is no fit, periodic wrapping or reassignment of second
choices. The returned JSON records the resolved zero-based oxygen
indices, W serials and unmatched members on both sides. PyUnitWizard
records under `bindingmt.water_sites.` hold `site_cutoff`,
`oxygen_coordinates` and `nearest_distances` in Å. The latter follows
`retained_serials` and is absent as a measurement when either axis is
empty. An empty reference yields `status="no_reference"` and null
unmatched populations. With reference oxygens and no retained sites,
all selected oxygens are missed. See the [1IEP transfer check](validation/data/iep_transfer_2026-12-29/README.md).

With `return_recorda=True`, receive the same report together with the
operation view. The `autodock4_water_site_evaluation` profile records
the cutoff in Å, method, tie policy, reference population, counts by status,
per-pose occurrence totals and digests of classification and evaluation.
Match, unmatched and missed totals remain null in the absence of compared
poses. A [replay with Recorda](validation/data/independent_panel_2026-12-31/README.md#water-evaluation)
checks the scalar parameters `site_cutoff_angstrom` for this operation and
`overlap_cutoff_angstrom` and `contact_cutoff_angstrom` for the comparator.
Scientific reports continue to use PyUnitWizard quantity records.

`screen_water_sites(result, classification, *, overlap_cutoff='2.03 angstrom',
contact_cutoff='3.5 angstrom', return_recorda=False)` checks the same hydrated result and
classification without a reference or another call to Vina or AutoDock.
Supply finite, nonnegative scalar lengths with the contact limit at
least as large as the overlap limit. As with `evaluate_water_sites`,
the caller owns the original evidence. The detached report records
the AD4 and classification digests, both limits and the current pose
identities and ranks in raw model order. A pose with no retained sites
has an empty `sites` list.

For each retained serial, including WAT, MolSysMT measures nearest
heavy atoms and nearest N or O atoms in the captured receptor and the
moving physical ligand without periodic wrapping. Ties use the first
local row. Each neighbor records zero-based `atom_index`, PDBQT
`atom_id`, `atom_type` and a PyUnitWizard `distance` in Å. A missing
N/O population gives a null neighbor. The length fields use the
`bindingmt.water_sites.` prefix.

`overlaps` lists ligand distances below the overlap limit, receptor
distances at or below it and other retained sites within the inclusive
limit in that model. `overlapping_serials` identifies the latter.
`near_both` requires N or O within the inclusive contact limit on
each partner. `bridge_candidate` also requires no overlaps. This
[geometry screen](validation/data/water_screen_2026-12-31/README.md)
leaves all original decisions and coordinates intact. It cannot
establish hydrogen bonds, occupancy, affinity or site recovery.

`summarize_water_probes(probe_results, *, overlap_cutoff='0.5 angstrom',
site_cutoff='1.6 angstrom', return_recorda=False)` groups all oxygen positions from at least
two original Vina 1.2.7 results with different positive seeds. Prepare
one neutral water as the only moving partner. Use ordinary Vina scoring,
capture inputs and keep receptor, probe, state IDs, box, CPU count and
remaining settings fixed. Label external receptor files in the problem
metadata. A comparison requires matching native records. Limits include
464 poses in total and nonnegative scalar lengths with the first cutoff
at most the second. Invalid arguments or evidence raise `ArgumentError`.

MolSysMT groups by single linkage twice in the common frame. Each first
center has equal weight in the second pass. The report returns PyUnitWizard
records `bindingmt.water_probe.centers` and `bindingmt.water_probe.cutoffs`
in Å. Each zero-based site index identifies the corresponding center.
`box_position` is `inside`, `boundary` or `outside` at the submitted
box precision. All sites remain available. Each member is a seed and
pose ID. [The measurements](validation/data/water_probes_2026-12-28/README.md)
show why counting distinct seeds cannot establish occupancy.
Set `return_recorda=True` to reopen a grouping decision with the per-search
counts, clustering limits and report digest. A recorded selection retains
the grouping as a separate child operation.

`select_water_probe_site` repeats the validated grouping. Require
`min_seeds` distinct seeds (integer ≥ 2). Both the site center and
candidate oxygen must be strictly inside the box. Prefer greater
support, then lower rank, seed and site index. `selected` holds the
member identity, original pose indices and `bindingmt.water_probe.coordinates`
in O,H,H order. Abstention gives `selected=None` and keeps the site
inventory. [Prepare an explicit rigid water](../examples/binding_cases/water_recovery.md)
with topology and compatible residue IDs supplied through MolSysMT.

Pass `selection_region=box` to restrict selection to a `BoxRegion` in
the same frame and contained in the submitted probe box. The report
preserves all original groups and records both the region and the
eligible seeds per site. A site's center and its supporting oxygen
positions must lie strictly inside that region. Only interior seed
support enters the threshold and ordering. See the [receptor-defined
region recipe](../examples/binding_cases/water_recovery.md#choose-a-region-from-the-receptor).

`compare_water_recovery` accepts one case as a mapping of positive
integer seeds to `dry` and `water` arms. Supply captured results, outcomes
or `None`. Use `water_method='fixed'` for explicit waters or `'predicted'`
for a single rigid probe pose. The latter replays `probe_options` and
checks dry receptor identity, box and the actual submitted triple.
For a narrower probe search, pass its exact box as `selection_region`
inside `probe_options`. That box must fit within the ligand box.
The paired ligand searches still share the same box.
For `'hydrated'` supply native AD4 results from one reviewed inventory
including W. The physical ligand bytes after W removal must match
the dry ligand. Keep scoring, settings and preparation consistent.

The caller declares the reference coordinate quantity and ordered
physical `pose_atom_indices` in the same frame. Recovery uses positional
RMSD ≤ `rmsd_cutoff` without fitting or symmetry. Each complete pair
contributes to one of four cells for native first and minimum RMSD.
Check the per-arm short, failed, empty and unavailable counts separately.
Incomplete pairs never enter these cells. Returned input and result
hashes allow rechecking the [saved evidence](validation/data/water_methods_2026-12-31/README.md).

Select molecular states, hydrogens, charges, waters/cofactors and active bonds
deliberately. `assess_preparation(...)` declarations, charge audits and
provisional admission have separate meanings, explained in the
[preparation walkthrough](validation/installed_3ptb_preparation.md).
An engine score is not experimental binding affinity.
MemoryError and OS ENOMEM from prepared-geometry conversion and reads propagate
unchanged; ordinary malformed geometry keeps its structured argument error and
provider cause. See [the source correction](validation/scoring_geometry_resource_errors_2026-11-10.md)
and [genuine installed receiving](validation/installed_allocation_fixes_2026-11-10.md).

`dock_many` admits options/resolves the backend at the call, then consumes and
executes one input at a time during iteration. It borrows the protocol/backend
and source iterator. Prepared inputs or PDBQT are required. With
`on_error='record'`, item failures become detached summaries in outcomes;
source-iterator failures, memory-allocation failures (`MemoryError` or
`OSError` with `errno.ENOMEM`) and process-control interruptions still propagate.
Ordinary file errors such as missing files or full disks remain recordable. Retain/write each outcome if needed: the iterator does not
retain completed results. See [the collection workflow](validation/e2_native_collection_2026-11-07.md#short-reviewed-public-route).

The [earlier installed batch/refusal controls](validation/installed_execution_boundaries_2026-11-10.md)
receive the full batch module under both caller unit policies: individual and
serial-batch runs agree for the same explicit seed, and an intervening file
failure leaves later results intact. Capability and staging-cleanup controls
pass separately without native construction. This synthetic software evidence
retains its exact inputs/providers and does not extend scientific/public scope.
The later [OS allocation correction](validation/batch_os_allocation_fix_2026-11-10.md)
is qualified in source; that earlier cached wheel has not received the fix.
The new genuine `0.0.0+359.g37a61e6` private wheel
[receives both #106 and #107](validation/installed_allocation_fixes_2026-11-10.md):
all 305 resource/backend/staging/audit/batch cases pass under each unit policy,
including the original tiny native score and search controls. This is bounded
private installed evidence; public distribution, full scientific coverage and
platform acceptance retain their separate gates.

The same actual wheel also passes the
[complete 26-module offline union](validation/installed_offline_union_2026-11-10.md):
1,287 cases per unit policy, retaining four explicitly excluded native cases.
Original case identities and selected ASTs remain intact, both installed roots
are actually imported/validated and all 606 support inputs retire. This software
gate performs no actual molecular, engine or Viewer operation; earlier live
controls retain their separate evidence and original producer identities.

The [complete installed pose audit on the updated development cohort](validation/installed_pose_audit_2026-11-10.md)
passes all 48 original cases per unit policy, including its two bounded fresh
score calls. Saved pose coordinates retain the explicit nm contract; the caller's
unit policy stays unchanged. Internal consistency is separate from authenticating
an old producer or validating physical scores. Unused addons stay unimported.

`evaluate_redocking` requires `rmsd_cutoff` and an explicit reference population;
its `top_n` windows follow current collection order, independently of recorded
rank. Selection/frame/symmetry choices affect the question being measured.
`summarize_redocking` retains compatible report denominators and explicit
failures; it does not turn repeated poses/seeds into independent complexes.
See [evaluation](validation/installed_3ptb_evaluation.md) and
[aggregation](../bindingmt/aggregation.py).

`bind_interactions` requires explicit `pose_index`, atom correspondence and both
state IDs, an existing analysed one-frame carrier, and the deliberate
`assume_aligned=True` declaration. The default `False` refuses an unasserted
frame. The binding retains its result/pose and provides detached carrier/
analysis access; it has no public persistence codec. See
[the binding contract](validation/pose_interaction_binding.md) and
[the explicit view route](validation/pose_interaction_view.md).

## Catch local diagnostics

Use `bmt.exceptions.ArgumentError` for a BindingMT-owned diagnosed argument
failure, or `bmt.exceptions.BindingMTException` for its local catalog family.
`ArgumentError` is not a subclass of native `ValueError`. The public namespace
exports the **same existing classes**, preserving identity, implementation
module paths, native multiple inheritance, catalog codes, `extra` and causes.
The `Viewer*` classes retain their existing ValueError/RuntimeError families.

For a caught local error, inspect `error.code`, field context in `error.extra`
and `error.__cause__` when present. For example, a normalized field failure
keeps its original provider cause rather than discarding it. Errors raised
directly by ArgDigest or another provider keep that provider's ownership and
are not all subclasses of the local family. File/JSON errors also retain their
own types. Memory/resource failures and `KeyboardInterrupt`/`SystemExit` must
not be treated as ordinary bad input or swallowed by a broad retry loop.

The source map below lists all 13 public exception aliases. No provider error
or warning category is re-exported as a local exception.

## Source map

The following signatures are source declarations; decorators may expose further
argument diagnostics. Properties are accessed without parentheses. The map
includes source-defined public class members and their useful collection
dunder methods. Inherited extension contracts retain the owning base class.
Private implementation names and arbitrary provider attributes are outside it.

<!-- SOURCE_MAP:START -->

### Root functions and values

| Name | Declaration / owner |
| --- | --- |
| [bind_interactions](../bindingmt/interactions.py) | `bind_interactions(result: DockingResult, molecular_system: Any, *, pose_index: int, pose_atom_indices: Any, partner_state_id: str, receptor_state_id: str, assume_aligned: bool=False, coordinate_tolerance: Any=None) -> PoseInteractions` |
| [compare_scores](../bindingmt/comparison.py) | `compare_scores(result, score_name, *, problems, ascending)` |
| [compare_fixed_water_docking](../bindingmt/water_docking.py) | `compare_fixed_water_docking(result: DockingResult, other_result: DockingResult) -> dict` |
| [validate_autodock4_maps](../bindingmt/engines/autodock4_maps.py) | `validate_autodock4_maps(map_prefix: str \| Path, *, receptor_pdbqt: str \| Path, ligand_types: list[str] \| tuple[str, ...], hydrated: bool=False, expected_sha256=None) -> dict` |
| [compare_water_recovery](../bindingmt/water_recovery.py) | `compare_water_recovery(water_pairs, reference, *, water_method, pose_atom_indices, rmsd_cutoff, probe_options=None, return_recorda=False)` |
| [select_water_probe_site](../bindingmt/water_probes.py) | `select_water_probe_site(probe_results, *, min_seeds=2, overlap_cutoff='0.5 angstrom', site_cutoff='1.6 angstrom', selection_region=None, return_recorda=False)` |
| [summarize_water_probes](../bindingmt/water_probes.py) | `summarize_water_probes(probe_results: list[DockingResult] \| tuple[DockingResult, ...], *, overlap_cutoff='0.5 angstrom', site_cutoff='1.6 angstrom', return_recorda=False) -> dict \| tuple` |
| [summarize_redocking](../bindingmt/aggregation.py) | `summarize_redocking(evaluations: Mapping, *, failures: Mapping \| None=None) -> dict` |
| [evaluate_redocking](../bindingmt/evaluation.py) | `evaluate_redocking(result: DockingResult, reference: Any, *, rmsd_cutoff: Any, top_n: tuple[int, ...]=(1, 5), selection: Any='all', reference_info: Mapping \| None=None, symmetry_options: Mapping \| None=None) -> dict[str, Any]` |
| [dock_many](../bindingmt/batch.py) | `dock_many(problems, protocol=None, backend=None, on_error='raise')` |
| [audit_pose](../bindingmt/core/pose_audit.py) | `audit_pose(record)` |
| [assess_preparation](../bindingmt/preparation/assessment.py) | `assess_preparation(prepared)` |
| [audit_preparation_charges](../bindingmt/preparation/charges.py) | `audit_preparation_charges(prepared)` |
| [audit_result](../bindingmt/core/audit.py) | `audit_result(record)` |
| [verify_captured_inputs](../bindingmt/core/audit.py) | `verify_captured_inputs(artifacts)` |
| `__version__` | Generated version value; created by the build/version machinery. |
| [__print_version__](../bindingmt/__init__.py) | `__print_version__()` |
| [pyunitwizard](../bindingmt/_pyunitwizard.py) | Provider module; follow PyUnitWizard documentation. |
| [prepare_receptor](../bindingmt/preparation/receptor.py) | `prepare_receptor(molecular_system: Any, selection: Any="molecule_type=='protein'", state_id: str \| None=None, *, fixed_waters: Any=None, charge_options: dict[str, Any] \| None=None, typing_options: dict[str, Any] \| None=None) -> PreparedReceptor` |
| [prepare_ligand](../bindingmt/preparation/ligand.py) | `prepare_ligand(molecular_system: Any, selection: str="molecule_type=='small molecule'", state_id: str \| None=None, torsion_dof: int \| None=None, active_torsion_bonds: list[tuple[int, int]] \| None=None, *, hydrogen_options: dict[str, Any] \| None=None, charge_options: dict[str, Any] \| None=None, typing_options: dict[str, Any] \| None=None) -> PreparedLigand` |
| [dock](../bindingmt/dock.py) | `dock(problem: DockingProblem, protocol: DockingProtocol \| None=None, backend: DockingBackend \| str \| None=None) -> DockingResult` |
| [score](../bindingmt/score.py) | `score(problem: DockingProblem, protocol: DockingProtocol \| None=None, backend: DockingBackend \| str \| None=None, pose: DockingPose \| None=None, score_name: str='score') -> DockingPose` |
| [show](../bindingmt/view.py) | Exact alias of `view`. |
| [view](../bindingmt/view.py) | `view(item: Any=None, *, result: DockingResult \| None=None, problem: DockingProblem \| None=None, search_domain: SearchDomain \| None=None, reference: Any=None, receptor: Any=None, partner: Any=None, pose_rank: int \| None=None, entry: str \| None=None, view: Any=None, **kwargs: Any) -> Any` |

### Model and extension classes

#### PoseInteractions

Source: [bindingmt/interactions.py](../bindingmt/interactions.py).

| Member | Declaration |
| --- | --- |
| `__init__` | `__init__(result: DockingResult, molecular_system: Any, *, pose_index: int, pose_atom_indices: Any, partner_state_id: str, receptor_state_id: str, assume_aligned: bool=False, coordinate_tolerance: Any=None)` |
| `pose_index` | Property `int` |
| `result` | Property `DockingResult` |
| `pose` | Property `DockingPose` |
| `association` | Property `dict[str, Any]` |
| `analysis_names` | Property `tuple[str, ...]` |
| `get_analysis` | `get_analysis(name: str) -> Any` |
| `to_molecular_system` | `to_molecular_system() -> Any` |

#### DockingOutcome

Source: [bindingmt/core/outcome.py](../bindingmt/core/outcome.py).

| Member | Declaration |
| --- | --- |
| `__init__` | `__init__(index, *, backend=None, problem_info=None, protocol_info=None, result=None, error=None)` |
| `index` | Property |
| `status` | Property |
| `backend` | Property |
| `result` | Property |
| `error` | Property |
| `problem_info` | Property |
| `protocol_info` | Property |
| `to_dict` | `to_dict()` |
| `from_dict` | `from_dict(record)` |

#### SearchDomain

Source: [bindingmt/core/search_domain.py](../bindingmt/core/search_domain.py). Bases: `ABC`.

| Member | Declaration |
| --- | --- |
| `center` | Property `Any` |
| `volume` | Property `Any` |
| `as_box_approximation` | `as_box_approximation() -> BoxRegion` |

#### BoxRegion

Source: [bindingmt/core/search_domain.py](../bindingmt/core/search_domain.py). Bases: `SearchDomain`.

| Member | Declaration |
| --- | --- |
| `__init__` | `__init__(center: Any, lengths: Any \| None=None, size: Any \| None=None, name: str \| None=None)` |
| `derivation` | Property `dict[str, Any] \| None` |
| `center` | Property `Any` |
| `lengths` | Property `Any` |
| `size` | Property `Any` |
| `bounds` | Property `tuple[Any, Any]` |
| `volume` | Property `Any` |
| `as_box_approximation` | `as_box_approximation() -> BoxRegion` |
| `to_backend_box` | `to_backend_box(unit: Any='angstrom') -> dict[str, Any]` |
| `contains` | `contains(point: Any) -> bool` |
| `from_bounds` | `from_bounds(min_coords: Any, max_coords: Any, padding: Any \| None=None, name: str \| None=None) -> BoxRegion` |
| `from_points` | `from_points(points: Any, padding: Any \| None=None, name: str \| None=None) -> BoxRegion` |
| `from_selection` | `from_selection(molecular_system: Any, selection: str='all', structure_indices: int \| list[int]=0, padding: Any \| None=None, name: str \| None=None, chemical_state: Any='reference') -> BoxRegion` |
| `to_dict` | `to_dict() -> dict[str, Any]` |
| `from_dict` | `from_dict(data: dict[str, Any]) -> BoxRegion` |

#### DockingPose

Source: [bindingmt/core/results.py](../bindingmt/core/results.py).

| Member | Declaration |
| --- | --- |
| `__init__` | `__init__(coordinates: Any, scores: dict[str, float] \| None=None, rank: int \| None=None, pose_id: str \| None=None, partner_state_id: str \| None=None, receptor_state_id: str \| None=None, metadata: dict[str, Any] \| None=None, score_definitions: dict[str, dict[str, Any]] \| None=None)` |
| `score_definitions` | Property `dict[str, dict[str, Any]]` |
| `coordinates` | Property `Any` |
| `n_atoms` | Property `int` |
| `with_scores` | `with_scores(scores: dict[str, float], score_definitions: dict[str, dict[str, Any]] \| None=None) -> DockingPose` |
| `to_dict` | `to_dict() -> dict[str, Any]` |
| `from_dict` | `from_dict(data: dict[str, Any]) -> DockingPose` |
| `get_rmsd` | `get_rmsd(reference: Any, selection: str='all') -> Any` |
| `to_molecular_system` | `to_molecular_system(partner: Any) -> Any` |

#### DockingResult

Source: [bindingmt/core/results.py](../bindingmt/core/results.py).

| Member | Declaration |
| --- | --- |
| `__init__` | `__init__(poses: list[DockingPose], problem_info: dict[str, Any] \| None=None, protocol_info: dict[str, Any] \| None=None, provenance: dict[str, Any] \| None=None, problem: Any=None)` |
| `ranking_history` | Property `list[dict[str, Any]]` |
| `__len__` | `__len__() -> int` |
| `__getitem__` | `__getitem__(index: int) -> DockingPose` |
| `__iter__` | `__iter__() -> Iterator[DockingPose]` |
| `poses` | Property `list[DockingPose]` |
| `top_pose` | Property `DockingPose \| None` |
| `rank_by` | `rank_by(score_name: str, ascending: bool=True) -> DockingResult` |
| `to_dict` | `to_dict() -> dict[str, Any]` |
| `from_dict` | `from_dict(data: dict[str, Any]) -> DockingResult` |
| `reconstruct_problem` | `reconstruct_problem(receptor: Any=None, partner: Any=None) -> DockingProblem` |
| `get_rmsds` | `get_rmsds(reference: Any, selection: str='all') -> list[Any]` |

#### DockingProblem

Source: [bindingmt/core/problem.py](../bindingmt/core/problem.py).

| Member | Declaration |
| --- | --- |
| `__init__` | `__init__(receptor: Any, partner: Any, search_domain: SearchDomain, constraints: list[Any] \| dict[str, Any] \| None=None, search_guidance: list[Any] \| dict[str, Any] \| None=None, metadata: dict[str, Any] \| None=None, receptor_selection: Any='all', partner_selection: Any='all', receptor_structure_index: int \| None=None, partner_structure_index: int \| None=None)` |
| `for_redocking` | `for_redocking(complex_system: Any, receptor_selection: Any, partner_selection: Any, padding: Any, structure_index: int \| None=None, metadata: dict[str, Any] \| None=None) -> DockingProblem` |
| `receptor` | Property `Any` |
| `partner` | Property `Any` |
| `receptor_molsys` | Property `Any \| None` |
| `partner_molsys` | Property `Any \| None` |
| `receptor_atom_indices` | Property `list[int] \| None` |
| `partner_atom_indices` | Property `list[int] \| None` |
| `receptor_structure_index` | Property `int \| None` |
| `partner_structure_index` | Property `int \| None` |
| `receptor_chemical_state_index` | Property `int \| None` |
| `partner_chemical_state_index` | Property `int \| None` |
| `receptor_selection` | Property `Any` |
| `partner_selection` | Property `Any` |
| `search_domain` | Property `SearchDomain` |
| `constraints` | Property `list[Any] \| dict[str, Any]` |
| `search_guidance` | Property `list[Any] \| dict[str, Any]` |
| `metadata` | Property `dict[str, Any]` |
| `to_dict` | `to_dict() -> dict[str, Any]` |
| `from_dict` | `from_dict(data: dict[str, Any], receptor: Any \| None=None, partner: Any \| None=None) -> DockingProblem` |

#### DockingProtocol

Source: [bindingmt/core/protocol.py](../bindingmt/core/protocol.py). Bases: `ABC`.

| Member | Declaration |
| --- | --- |
| `name` | Property `str` |
| `required_capabilities` | Property `set[str]` |
| `parameters` | Property `dict[str, Any]` |
| `validate_problem` | `validate_problem(problem: DockingProblem) -> None` |
| `to_dict` | `to_dict() -> dict[str, Any]` |

#### VinaProtocol

Source: [bindingmt/core/protocol.py](../bindingmt/core/protocol.py). Bases: `DockingProtocol`.

| Member | Declaration |
| --- | --- |
| `__init__` | `__init__(exhaustiveness: int=8, n_poses: int=9, energy_range: Any=None, seed: int \| None=None, scoring: str='vina', cpu: int=0, allow_provisional_preparation: bool=False, capture_backend_inputs: bool=False, active_torsion_bonds: list[tuple[int, int]] \| None=None, collect_timings: bool=False)` |
| `name` | Property `str` |
| `exhaustiveness` | Property `int` |
| `n_poses` | Property `int` |
| `energy_range` | Property `Any` |
| `seed` | Property `int \| None` |
| `scoring` | Property `str` |
| `cpu` | Property `int` |
| `allow_provisional_preparation` | Property `bool` |
| `capture_backend_inputs` | Property `bool` |
| `active_torsion_bonds` | Property `list[tuple[int, int]]` |
| `collect_timings` | Property `bool` |
| `required_capabilities` | Property `set[str]` |
| `parameters` | Property `dict[str, Any]` |
| `validate_problem` | `validate_problem(problem: DockingProblem) -> None` |
| `to_dict` | `to_dict() -> dict[str, Any]` |
| `from_dict` | `from_dict(data: dict[str, Any]) -> VinaProtocol` |

#### DockingBackend

Source: [bindingmt/engines/base.py](../bindingmt/engines/base.py). Bases: `ABC`.

| Member | Declaration |
| --- | --- |
| `name` | Property `str` |
| `capabilities` | Property `set[str]` |
| `is_available` | Property `bool` |
| `validate_capabilities` | `validate_capabilities(protocol: DockingProtocol) -> None` |
| `dock` | `dock(problem: DockingProblem, protocol: DockingProtocol \| None=None) -> DockingResult` |
| `score` | `score(problem: DockingProblem, protocol: DockingProtocol \| None=None, pose: DockingPose \| None=None, score_name: str='score') -> DockingPose` |

#### VinaBackend

Source: [bindingmt/engines/vina.py](../bindingmt/engines/vina.py). Bases: `DockingBackend`.

| Member | Declaration |
| --- | --- |
| `__init__` | `__init__() -> None` |
| `name` | Property `str` |
| `capabilities` | Property `set[str]` |
| `is_available` | Property `bool` |
| `dock` | `dock(problem: DockingProblem, protocol: DockingProtocol \| None=None) -> DockingResult` |
| `score` | `score(problem: DockingProblem, protocol: DockingProtocol \| None=None, pose: DockingPose \| None=None, score_name: str='score') -> DockingPose` |

For a native molecular source, rendering an unchanged prepared view preserves
the source without copying unrelated caller resources, including when caller
length units differ from preparation units. Explicit coordinate, charge or type
edits require an independent provider copy; provider failures retain their
original exception. Rendering preserves the caller's unit policy.

`to_molecular_system()` returns an independent provider copy when a native
source is available. It preserves unchanged canonical geometry exactly and
applies actual coordinate edits through the public provider setter. Available
native chemistry and mechanics remain with that source. Source-free conversion
retains its partial-chemistry and declared-axis contracts.

#### PreparedReceptor

Source: [bindingmt/preparation/receptor.py](../bindingmt/preparation/receptor.py).

| Member | Declaration |
| --- | --- |
| `__init__` | `__init__(state_id: str, atom_names: list[str], group_names: list[str], group_ids: list[int], coordinates: Any, atom_types: list[str], charges: list[float], metadata: dict[str, Any] \| None=None, source_molsys: Any=None)` |
| `n_atoms` | Property `int` |
| `to_pdbqt` | `to_pdbqt() -> str` |
| `to_dict` | `to_dict() -> dict[str, Any]` |
| `to_molecular_system` | `to_molecular_system() -> Any` |

#### PreparedLigand

Source: [bindingmt/preparation/ligand.py](../bindingmt/preparation/ligand.py).

| Member | Declaration |
| --- | --- |
| `__init__` | `__init__(state_id: str, atom_names: list[str], group_name: str, coordinates: Any, atom_types: list[str], charges: list[float], torsion_dof: int=0, group_names: list[str] \| None=None, group_ids: list[int] \| None=None, metadata: dict[str, Any] \| None=None, source_molsys: Any=None, _torsion_tree: TorsionTree \| None=None)` |
| `n_atoms` | Property `int` |
| `pdbqt_atom_indices` | Property `list[int]` |
| `to_pdbqt` | `to_pdbqt() -> str` |
| `to_dict` | `to_dict() -> dict[str, Any]` |
| `to_molecular_system` | `to_molecular_system() -> Any` |

### exceptions

Source: [bindingmt/exceptions.py](../bindingmt/exceptions.py). Each name aliases its existing implementation class.

| Public alias | Existing bases |
| --- | --- |
| `BindingMTException` | `CatalogException` |
| `LibraryNotFoundError` | `BindingMTException` |
| `ArgumentError` | `BindingMTException` |
| `CapabilityMismatchError` | `BindingMTException` |
| `BindingMTViewerError` | `BindingMTException` |
| `ViewerPoseCountError` | `BindingMTViewerError`, `ValueError` |
| `ViewerStructureCountError` | `BindingMTViewerError`, `ValueError` |
| `ViewerInputMissingError` | `BindingMTViewerError`, `ValueError` |
| `ViewerPosePositionError` | `BindingMTViewerError`, `ValueError` |
| `ViewerShapeOwnershipError` | `BindingMTViewerError`, `ValueError` |
| `ViewerStateError` | `BindingMTViewerError`, `RuntimeError` |
| `ViewerCapabilityError` | `BindingMTViewerError`, `RuntimeError` |
| `ViewerActionError` | `BindingMTViewerError`, `ValueError` |

<!-- SOURCE_MAP:END -->
