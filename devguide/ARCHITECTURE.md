# Architecture

This document distinguishes the existing implementation from the richer
scientific design. Use [development setup](DEVELOPMENT.md) to work in the code
and [the full requirement/evidence plan](PRE_STABILIZATION_PLAN.md) to assess
acceptance. A source module or conceptual diagram does not establish a completed
Core/Extended gate.

## Domain operations and compatibility

BindingMT owns molecular docking, fixed-identity complex prediction, complex
refinement, binding free-energy calculation and prediction, and binding-interface
characterization. [Scientific scope](SCIENTIFIC_SCOPE.md) distinguishes these
promises and their current implementation states. The class names below remain
docking-specific; this transition creates no universal request/result classes
or implementations of future operations.

Operation-specific inputs/results share molecular identities/maps, quantities,
resolved protocol/provider choices, actual artifacts and explicit failures.
Predictions may accept coordinate-free identities and move all partners.
Free-energy methods need defined states, thermodynamic conventions, conditions
and uncertainty/convergence evidence. Predictions and interface descriptors keep
their own endpoints/applicability. A technical receipt does not erase these
scientific differences.

Canonical source is `bindingmt` and `molsysviewer_bindingmt`; the addon/workspace
identity and development namespace follow the same early-development clean cut.
See [the identity/scope decision](archive/rename_bindingmt.md). New
integrations remain reviewed independently under #109/#110. Generic chemistry,
numerical methods, recording and scheduling keep their suite/platform owners.

## Binding-site contract and implementation

[#111](pending_proposals/binding_site_public_contract.md) owns the maintainer-requested
[revision-2 design](binding_site_design.md), reviewed before implementation. It proposes
a declaration independent of SearchDomain, with structural scope, per-structure
realizations and ensemble associations. Ordinary coordinates remain MolSys-owned;
direct region/domain applications keep context checks, scientific evidence and
effective inputs explicit. The delivered source profiles below are narrower than
the complete proposal; sibling review, shared adoption and wider implementation
retain separate gates.

The [contribution audit and receiving sketches](binding_site_review.md) make
the proposed source/view/claim references, native consumer associations and
effective-input boundaries concrete. Its synthetic JSON specimens are design
material, not runtime schema/adapter qualification or new installed resources.
The [implementation/work plan](binding_site_implementation_plan.md) records the
authorized increments, admission/receiving dependencies and dated actual evidence.
The source map below identifies the implemented BindingSite runtime.

## Binding-interface characterization

[#112](pending_proposals/binding_interface_public_contract.md) now has both the
[first data profile](binding_interface_data_core.md) and the
[native Cartesian contact profile](binding_interface_contacts.md). `contacts.py`
uses public MolSysMT tools for all molecular selection/inspection/map validation
and contact/distance computation. BindingMT owns the binding question, selected
profile, contextual result/attribution and atomic-to-group witness aggregation.
No generic molecular representation, parser, matcher or geometry kernel is copied.

`BindingInterface` preserves declared evidence and typed native calculation.
`ContactFootprint` independently preserves source-ordered members/aligned local
maps and all contributors. Both share private offline I/O, immutable copy/read
identity and experimental admission; contacts use 0.2, surfaces use 0.3 while declarations
retain 0.1. Known physical fields use PyUnitWizard sealed records. Saved checks
remain historical and a revised interpretation preserves original calculation scope.

The [second scientific design](binding_interface_design.md),
[work-plan revision 4](binding_interface_implementation_plan.md) and
[collaborator dispositions/readiness](binding_interface_plan_review.md) retain
typed-provider and consumer obligations. The [N2 contract](binding_interface_burial.md)
now binds `burial.py` to public MolSysMT extraction/comparison/radii/SASA. It owns
no molecular kernel; experimental 0.3 retains typed signed contributions and
separate numerical usability. Shared `interface_context` performs only binding
admission/delegated queries and original-axis metadata for contacts and surfaces.
Full chemical correspondence, PISA/H and #111 keep separate gates.
TopoMT #198 regional enrichment remains optional. Source receiving is distinct
from installed/public/native-build qualification and cross-owner adoption.

The [native ionic integration](binding_interface_native_interactions.md) delegates
strict grouped observation views and whole-charge-center checks to MolSysMT, and
observed-participant hypotheses to optional PharmacophoreMT. `chemical_interfaces.py`
composes their scientific outputs and qualified site/contributor references;
`interface_ionic.py` validates only the portable binding view, not a new molecular
codec. Complete observations stay in the full MolSys and H5MSM. Experimental
ionic 0.5 saves explicit analysis order; original 0.4 stays readable. Reading
is independent of native recovery and optional scientific imports. PISA is now
explicitly deferred interoperability, not the next automatic native increment.

The [H-R2 annotation profile](binding_interface_characterization_annotation.md)
composes existing complete core records in an optional BindingMT namespace.
`interface_annotations.py` validates identity axes/criterion/contributor references
offline and delegates current molecular checks through existing public MolSysMT
admission. `with_characterizations` creates a new record and accesses no native
query object/file; observed construction and caller-declared curated references
retain separate authority. Query semantics and original native assets stay with
their owners. No generic molecular matcher or persistence schema is duplicated.

The [#114 persistence correction](archive/interface_json_object_order.md) treats
label mappings as unordered. Contact/surface orientation comes from persisted
public-operation axes, resolved bijectively against participant local axes.
Ionic analysis order is an explicit list in new 0.5 records or actual older
construction evidence; unknown historical order remains unknown. The optional
new-construction choice is attributed to the caller. This is persisted reference
bookkeeping, without molecular correspondence inference or a new numerical kernel.

Offline aggregation admits the original schema-1.0 evaluator's single explicit
historical or current version key, preserves its complete mapping/digest and
keeps exact policy equality. It adds no producer alias to current evaluator
output and performs no molecular operation; [#113](archive/redocking_summary_receiving_controls.md)
records the original frozen evidence and bounded receiving.

The [first BindingSite profile](binding_site_data_core.md) separates undevaluated
criteria, source-addressed annotations and attributed observations without a MolSys
handle or coordinate copy. `site_records.py` validates only the owned declarative
wire profile; `core/site.py` provides immutable public construction/inspection/
revision. Existing local record IO and finite-JSON helpers are reused. New claim
interpretations cite old observations explicitly and preserve their original exact
claim refs; no self-referential digest or new observation credit is introduced.
MolSysMT continues to own all later source resolution/manipulation and geometry.

The [source-index membership profile](binding_site_membership.md) extends the
same site validation/lifecycle with explicit atom/group axis semantics. Local
normalization transports ordered declared integers, without selecting, expanding
groups, matching molecular identity or deriving coordinates. New wire 0.2 is
admitted separately from the actual old 0.1 profile. C1 owner facts are received
under MolSysMT #746; native source identity is never fabricated from labels.

The [bounded public C1 projection](binding_site_region.md) composes public
MolSysMT get/select/atom-map routes from `core/site.py` through
`_private/site_region.py`. BindingMT arranges its owned declared entries,
correspondence/coverage and historical record checks; MolSysMT performs source
queries, group expansion and typed map admission. Original source, optional
target and explicit group/structure maps retain distinct axes. The detached
result is an experimental Mapping, not another molecular class, source snapshot
or general identity framework. Its typed reader queries no molecular source.
The initial profile does not calculate coordinates, geometry, contacts or
binding; subsequent selection and native C2 increments compose with it below.

The subsequent [native selection snapshot](binding_site_selection.md) implements
C1's `from_selection` in `core/site.py`/`_private/site_selection.py`, with explicit
separate Site 0.4 admission in `site_records.py`. A resident Topology/ChemicalStates
composition omits Structures for inventory selection; an explicit single
occurrence supplies the full MolSys for structure-dependent selection. Public
MolSysMT alone parses/evaluates the expression. BindingMT checks owned captured
query/state/count/member relationships, freezes membership and preserves the
existing immutable lifecycle; no source snapshot or new molecular class appears.
Region projection enforces captured source counts/state and never reruns the
predicate. Historical readers perform no molecular queries. The subsequent
[MolSysMT #756 client receiving](binding_site_selection.md#provider-resource-correction-received--2026-11-14)
qualifies original expression resource-error identity at source 6deb0200 with
unchanged actual native bytes; no consumer workaround is needed. Stronger finding
and richer C1/C2 work retain separate gates.

The [elementary geometry profile](binding_site_geometry.md) adds explicit sealed
length quantities and an owned dimensionless orientation kind through the same
public site lifecycle. `_private/site_geometry.py` validates only declared
sphere/box data and reuses existing length admission plus PyUnitWizard's public
QuantityRecord codec. It implements no molecular transform, selector, frame
alignment or numerical geometry kernel. Geometry 0.3 and earlier profiles retain
separate admission; molecular resolution and actual placement remain C1/C2 work.

The [internal C2 geometry slice](binding_site_domain_geometry.md) lives in
`_private/site_domain_geometry.py`. It derives only declared sphere/axis-aligned
box data and retains the whole original site in a separate experimental local
recipe. BoxRegion dispatches that exact discriminator to its independent reader,
recomputes retained quantities/output and refuses backend export while placement
is unassessed. Strict old selection recipes are unchanged. This is an implemented
private substep, not a public application stub, new molecular kernel or source
identity/placement framework.

The [#116 normalization correction](archive/molecular_input_os_resource_error.md)
uses the same narrow ENOMEM passthrough as the existing scoring input boundary.
It changes no molecular algorithm, general exception framework or input identity.
The [reviewed C1 provider offer](binding_site_molecular_contract_receiving.md)
identifies owner-supplied public facts versus caller preconditions; atom maps,
group-entry correspondence and structure-occurrence relations remain distinct.
The finite owner modules now pass in the client source/native context; that
receiving precedes the bounded public BindingSite projection above and remains
separate from broader build/installed/platform qualification.

## Current source map

The [native declared-geometry application](binding_site_geometry_application.md)
adds `_private/site_geometry_application.py` to the existing dispatch. It wraps
unchanged offline geometry with explicit caller frame association, whole native
selected-frame capture, actual normalization/use checks and separate typed
historical receipts. The shared `site_application.py` owns actual preparation/
writer-map/byte checks for both profiles. Native input uses the public MolSys
class gate, avoiding generic adapter discovery for an unsupported object. No
molecular inclusion/alignment kernel or source observer is introduced; a named
frame is an explicit caller association, not an inferred coordinate registration.

The [bounded native C2 application](binding_site_application.md) now composes
public C1/coordinate queries with existing BoxRegion point/bounds construction.
`_private/site_application.py` owns application record checks and actual
source/normalized/staged-payload admission. The factored bounds code remains in
`core/search_domain.py`; it is the existing search-box kernel. DockingProblem
retains a historical construction receipt and original/local correspondence;
numeric export and Vina staging recheck actual inputs. The owner writer supplies
one receptor payload/map, and public PDBQTFileHandler reads the actual submitted
positions. No local molecular serializer, parser, matcher or source mutation
framework appears. Representation containment and numerical source agreement
are distinct from chemistry/current-finding/engine scientific guarantees.
Old unplaced geometry, legacy boxes and experimental new native applications
have independent discriminators/readers and retain their original meanings.

The following paths are implemented entry points, reviewed for the
[2026-11-06 handoff](MACHINE_HANDOFF.md). Public exports in
[`bindingmt/__init__.py`](../bindingmt/__init__.py) and the actual source remain
authoritative when this navigation map changes.

| Area | Current source | Responsibility |
| --- | --- | --- |
| Scientific declarations and records | [`core/problem.py`](../bindingmt/core/problem.py), [`protocol.py`](../bindingmt/core/protocol.py), [`search_domain.py`](../bindingmt/core/search_domain.py), [`results.py`](../bindingmt/core/results.py), [`outcome.py`](../bindingmt/core/outcome.py) | Problems, resolved Vina protocol, physical search domains, poses/results and per-item batch outcomes. |
| Native binding contacts | [`contacts.py`](../bindingmt/contacts.py), [`core/contact_footprint.py`](../bindingmt/core/contact_footprint.py) | Compose actual public MolSysMT contacts/distances and inspect/save/read independent participant footprints. |
| BindingSite declarations | [`core/site.py`](../bindingmt/core/site.py), [`_private/site_records.py`](../bindingmt/_private/site_records.py), [`_private/site_geometry.py`](../bindingmt/_private/site_geometry.py) | Coordinate-free membership/criteria, explicit elementary geometry and immutable offline versioned records; later molecular work remains MolSysMT-owned. |
| Interface data core | [`core/interface.py`](../bindingmt/core/interface.py) | Declared/native analysis records, immutable identity/reinterpretation and offline core JSON persistence; explicit native work is in contacts.py and burial.py. |
| Record admission and provenance | [`core/audit.py`](../bindingmt/core/audit.py), [`pose_audit.py`](../bindingmt/core/pose_audit.py), [`_scores.py`](../bindingmt/core/_scores.py), [`_private/artifacts.py`](../bindingmt/_private/artifacts.py) | Internal consistency, named score/ranking evidence and captured backend-input identity. These do not certify chemistry or reconstruct missing molecular sources. |
| Public orchestration | [`dock.py`](../bindingmt/dock.py), [`score.py`](../bindingmt/score.py), [`batch.py`](../bindingmt/batch.py), [`evaluation.py`](../bindingmt/evaluation.py), [`aggregation.py`](../bindingmt/aggregation.py) | Docking/fixed scoring, serial prepared-problem execution and explicitly delimited reference-recovery evaluation/aggregation. |
| Existing interaction association | [`interactions.py`](../bindingmt/interactions.py) | `bind_interactions`/`PoseInteractions` bind one explicitly selected pose to an admitted one-frame carrier. Source controls and [bounded installed normal/pm-fs receiving](validation/e4_pose_binding_installed_2026-11-07.md) pass, preserving full original results/provider analyses and full-carrier persistence. [Empty-source native unevaluated coverage](validation/e4_native_unevaluated_2026-11-07.md) also passes. Positive-source persistence awaits [client receiving of the published #642 source fix](validation/e4_evidence_catalog_fix_2026-11-07.md); exact native construction is held after an owned-memory stop. The [view route](validation/pose_interaction_view.md) has separate source/DOM controls and [passing exact-candidate receiving](validation/e4_pose_interaction_view_installed_2026-11-07.md): eight real-provider View/native cells normal/pm-fs plus independent record checks. Actual canvas/public delivery remain unproven. |
| Docking preparation | [`preparation/`](../bindingmt/preparation/) | Docking intent, named preparation choices, assessments, provider orchestration and source/prepared/backend maps. General molecular operations belong to MolSysMT; remaining migration boundaries stay in #49. |
| Backend adapter | [`engines/base.py`](../bindingmt/engines/base.py), [`vina.py`](../bindingmt/engines/vina.py), [`_vina_scoring.py`](../bindingmt/engines/_vina_scoring.py) | Capability negotiation, native Vina execution and interpretation of backend outputs. |
| Viewer entry and addon | [`view.py`](../bindingmt/view.py), [`molsysviewer_bindingmt/`](../molsysviewer_bindingmt/), [`viewer/__init__.py`](../bindingmt/viewer/__init__.py) | Public view entry, BindingMT-owned runtime/panels/adapters and compatibility exports. [`adapters/interactions.py`](../molsysviewer_bindingmt/adapters/interactions.py) displays an admitted one-frame binding with full result preservation and explicit pose/frame mapping. MolSysViewer owns generic host/rendering behavior. |
| Shared support integration | [`_argdigest.py`](../bindingmt/_argdigest.py), [`_depdigest.py`](../bindingmt/_depdigest.py), [`_smonitor.py`](../bindingmt/_smonitor.py), [`_pyunitwizard.py`](../bindingmt/_pyunitwizard.py), [`_private/`](../bindingmt/_private/) | Owned argument contracts, dependency declarations, structured diagnostics and quantity policy. Follow the synchronized root tool guides. |
| User-facing example | [`examples/inspect_saved_scoring.py`](../examples/inspect_saved_scoring.py) | Explicit saved-pose/result inspection; it is not a molecular recovery tool or a new scoring study. |
| Tests and qualification tools | [`tests/`](../tests/), [`devtools/`](../devtools/), [`bmt_test_support/`](../bmt_test_support/) | Software guards, administrative controls and unshipped scientific helpers. The exact installed helper/data selection is declared in `devtools/conda-build/resources.toml`. |
| Engineering and scientific evidence | [`.github/workflows/`](../.github/workflows/), [`devguide/`](README.md) | Source/installed/administrative gates, accepted design, owning work records and original scientific receipts. |

There are no standalone public `DockingRun`, `DockingCampaign`, general executor
or stage-plugin implementations implied by this map. Current run information is
recorded through problem/protocol/result provenance and `DockingOutcome`.
`dock_many` is incremental serial execution, not a campaign framework. Existing
score/evaluation APIs and the bounded provider-backed interaction notebook are
pieces of Extended workflows, not whole-E1–E5 acceptance.

## Architectural objective

The original design objective is a backend-independent scientific core surrounded
by adapters. The following diagrams describe that scientific model, including
concepts that remain `DESIGNED FOR` or `HORIZON`; they are not the current class
or import graph.

```text
                    DockingProblem
                         |
        +----------------+----------------+
        |                |                |
  Molecular states   Search domain   Constraints /
                                    Search guidance
        |                |                |
        +----------------+----------------+
                         |
                  DockingProtocol
                         |
       +---------+-------+-------+---------+
       |         |       |       |         |
 Preparation  Sampling Scoring Refinement Ranking
       |         |       |       |         |
       +---------+-------+-------+---------+
                         |
                    Backend(s)
                         |
                    DockingRun
                         |
                   DockingResult
                         |
                       Poses
```

Above individual runs:

```text
DockingCampaign
      |
      +-- Run/Result
      +-- Run/Result
      +-- Run/Result
      |
      +-- aggregate analysis
```

## Original proposed package boundaries

This original conceptual layout is retained to explain separation of concerns.
It differs from the implemented tree above; it does not authorize creating the
absent packages:

```text
bindingmt/
├── core/          # scientific concepts and stable data model
├── protocols/     # canonical/composed workflows
├── preparation/   # docking intent/orchestration over provider tools
├── regions/       # search-domain representations/conversions
├── guidance/      # future search-guidance abstractions
├── constraints/   # future constraint abstractions
├── scoring/       # scoring/rescoring abstractions
├── engines/       # docking-engine/backend adapters
├── analysis/      # docking associations/interpretation of provider analyses
├── campaigns/     # higher-level execution/aggregation when needed
├── integrations/  # optional MolSysSuite bridges
└── io/            # serialization/interchange
```

Do not create empty architecture for speculative completeness. Add modules when responsibilities become real.

## Protocol composition

A protocol must not require one monolithic engine in the scientific model.
The following multi-provider composition is a design direction; the current
Vina protocol/adapter does not implement a generic stage-resolution framework:

```text
Preparation provider
      ↓
Sampling backend A
      ↓
Refinement backend B
      ↓
Scoring backend C
      ↓
Ranking policy
```

The MVP may use Vina for several stages, but the public model must not encode this as a permanent 1:1 relationship.

## Capability-driven backends

The current `DockingBackend`/`VinaBackend` contracts advertise and validate actual
adapter capabilities. Inspect their `capabilities` and the protocol's
`required_capabilities` rather than assuming every upstream Vina feature is
exposed. The following vocabulary is illustrative design space, not the
current adapter's capability set:

```text
small_molecule
macrocycle
peptide
rigid_receptor
flexible_sidechains
global_search
multiple_ligands
custom_scoring
rescoring
gpu
constraints
water_aware
metal_aware
covalent
```

Protocols should validate requested capabilities before execution.

## Adapters

```text
BindingMT scientific model
          ↓
backend-specific model/files/parameters
          ↓
execution
          ↓
backend output
          ↓
BindingMT result model
```

Lossy conversions must be explicit. Example:

```text
TopoMT-rich pocket
      ↓
BoxRegion approximation
      ↓
Vina search box
```

The original rich pocket information should remain attached to provenance/context rather than being discarded.

## Preparation boundary

Backend file generation is not equivalent to scientific preparation.

Keep separable:

```text
molecular preparation
        ↓
prepared molecular state
        ↓
backend conversion
        ↓
backend input
```

This permits future alternative preparation methods without redefining docking.

General molecular inspection, chemical-state/identity work, repair, hydrogen
handling, coordinate transformations and molecular format serialization must
use MolSysMT's supported operations. Missing reusable capabilities are requested
in MolSysMT, not filled by a BindingMT molecular helper. Other specialized
capabilities retain TopoMT, PharmacophoreMT and ElastNetMT ownership. BindingMT
owns the docking-specific policy, association and interpretation around them.

## Provenance

The conceptual `DockingRun` should eventually capture at least the fields below.
Today inspect the actual problem/protocol/result declarations and provenance;
do not infer that a standalone run object or every listed field is implemented:

- BindingMT version;
- backend(s) and versions;
- protocol and resolved parameters;
- preparation methods and versions;
- molecular-state identities;
- random seed(s);
- receptor/partner identity;
- search-domain definition and conversions;
- constraints/guidance and approximations;
- unit conversions;
- execution metadata relevant to reproducibility.

## Identity preservation

Backend conversion must preserve a mapping between source atoms/entities and backend atoms/entities wherever possible. If an engine changes ordering, typing or representation, BindingMT should retain the mapping required to reconstruct scientifically meaningful results.

## H5BDM storage direction

The maintainer selected H5BDM as the working format for BindingMT data.
BindingMT owns its results, definitions, evaluated scopes and provenance.
Use MolSysMT's existing H5MSM contract for molecular systems. The first
design question is how a user's H5BDM should give them access to the molecular
systems needed to inspect or recover those results.

The [implementation plan](h5bdm_implementation_plan.md) specifies the
candidate file layout, workflow, ownership and acceptance checks.

### First transport profile

Start with a portable snapshot that packages existing native records and
byte-preserved H5MSM files. It links each artifact by role, format, location
within the file and digest. A result binds its poses to the actual stored
structure positions, state associations and ordered atom maps. Keep the
original score definitions, ranks, evaluation context and experimental
schema versions with the result. Preserve the native source for the
site/interface records and their parent references. Keep submitted engine
artifacts as audit evidence where they were captured.

A directory with the same native files provides a baseline for inspecting
the same records with their owner readers and checking the associations.
The container can reuse those readers for the first profile. The original
`DockingResult` JSON includes its own pose coordinates. Exact retention of
those bytes deliberately carries a second representation in this transport
probe. A future BindingMT codec that shares arrays with the molecular
carrier would need to prove equivalent recovery and retain the original
evaluation and its mappings.

For a routine, self-contained exchange, the probe embeds each required
molecular file as a byte dataset in the HDF5 container. The current public
`msm.h5msm.read` accepts a path, so the probe recovers each inner file in an
owned temporary directory for MolSysMT. This establishes a route using
current readers. Extraction work and temporary space can grow with the
embedded carrier size. For a large or reused molecular source, an H5BDM
profile with explicit references to separate H5MSM files is a candidate.
It would need to report which dependencies are external, verify the actual
files and scopes, and test relocation with the declared dependencies.
Use measured access and sharing needs to decide whether to support that
profile or a directly queryable numeric representation.

### Executed transport probe

On 2026-11-26 the local probe wrote two HDF5 files using the private type
label `bindingmt.h5bdm-transport-probe`. A byte inventory and links
accompanied the stored payloads. Each file was copied by itself to a
fresh location. Its matching native artifacts were recovered there and
checked with the current BindingMT and MolSysMT readers. The original
input digests still matched afterwards.

| Probe | Evidence |
| --- | --- |
| Saved docking | 876,269 bytes. Recovered the original `DockingResult` plus both original H5MSM inputs and the prepared ligand and complex pose carriers. Verified exact ligand coordinates on both carriers and the explicit pose and state associations. Selection `[1, 0, 1]` returned `pose_2`, `pose_1`, `pose_2` and their recorded Vina values. The audit reports `incomplete` for the original uncaptured engine inputs. |
| Saved site and interface | 181,418 bytes. Recovered the H5MSM source and the five records for the site, region, contacts, burial and footprint. The [existing walkthrough reader](../examples/site_interface/README.md#saved-files-and-reading-without-molecular-input) verified the original record references. The recovered molecular source and region both identified structure 1 and chemical state 1. |

The probe used BindingMT `c25e01e`, MolSysMT `be9aadc06` and PyUnitWizard
`d9f7b23e` in `MolI_dev@3.14`. It took 2.6 seconds with one worker
and a peak RSS of 162 MiB under a monitored 13 GiB reserve. All results
came from saved records and Vina stayed unloaded. The program, input
and output hashes, resource receipt and both prototype files are at
`.molsyssuite/t1-installed-20261125/h5bdm-transport-01/`. This is
transport evidence for two small fixtures and a private probe layout.

### Decisions for the first supported profile

1. Start with opening and saving a recorded docking result with its checked
   native complex carrier. Define required artifact roles, content and
   schema versions, the public pose mapping and explicit inspection and
   replay guarantees. Qualify relocation, crossed scope or mismatched
   content refusal, and safe creation of a new destination.
2. Carry the saved site/interface records using the same profile. Use both
   fixtures to check the candidate reader against the originals, including
   structure and state associations, exact scores and coverage. If the
   candidate serializes quantities directly, qualify that boundary under
   both Pint unit policies with PyUnitWizard.
3. Evaluate larger carriers against actual access patterns before deciding
   on external references or selective array I/O.
   [MolSysMT #676](https://git.uibcdf.org/MolI/molsysmt/issues/676) tracks
   optional custom structure columns as a separate proposal for consumers
   that need direct H5MSM queries. The source of the recorded docking score
   is the BindingMT result. The radius of gyration is normally calculated
   on demand.

## Study of binding data in MolSys and H5MSM

This earlier design explores a possible MolSysMT extension. The
[H5BDM storage direction](#h5bdm-storage-direction) is the current
BindingMT route. The design below retains its two-pose source evidence
from 2026-11-26 and the alternative's acceptance checks. Its proposed unit
of exchange is an H5MSM molecular system together with its observations
and records. The ordinary use case is
opening one file, selecting a pose, reading its scores and inspecting the site,
interface or preparation evidence that was saved with it. The first profile
uses a single molecular snapshot with `Structures` and explicitly mapped
observations.

### What the current model can carry

The [H5MSM 1.0 contract](https://git.uibcdf.org/MolI/molsysmt/src/commit/be9aadc06bdb6e5ad2da3dcf35736a24d6ac0b44/devguide/h5msm_format.md)
already has independently versioned topology, chemical states, structures,
mechanics and named interaction analyses with explicit associations. The
[published development example](PUBLIC_API.md#native-docking-quickstart-receiving)
exports one pose through its verified map. The
[saved E4 carrier](validation/e4_saved_carrier_receiving_2026-11-07.md)
shows how a complex can carry its native contacts and analysis coverage,
with the original docking result associated explicitly.

The new check recovered both poses from the saved quickstart with public
BindingMT and MolSysMT operations. It wrote one H5MSM with the ligand poses
`(2, 3, 3)` and one with the two complex structures on the prepared receptor
and ligand atom axes `(2, 6, 3)`. It used `merge` and
`concatenate_structures`. Both round trips preserved exact coordinates in nm,
the two labels, their chemical-state associations, bond counts, charges and
atom types. Time was absent. Selecting
`[1, 0, 1]` from each file reproduced the coordinates, labels and states in
that order. The four scores per pose were read from the original result JSON.

The ligand file also retained its original charge and atom-type assignment
reports. Both inputs to the complex merge had those reports. The merge
warned and cleared them in each complex as documented by
[MolSysMT's merge contract](https://git.uibcdf.org/MolI/molsysmt/src/commit/be9aadc06bdb6e5ad2da3dcf35736a24d6ac0b44/molsysmt/basic/merge.py).
Each report describes its own prepared participant. Preserving those reports
with their original scope is a concrete requirement for a self-contained
complex. The warning suggests a keyword that the public merge does not accept.
[MolSysMT #674](https://git.uibcdf.org/MolI/molsysmt/issues/674) tracks that
diagnostic separately.

`ChemicalStates` already preserves preparation history in the original
operation's index scope, including through merge. Use that route for its
supported chemistry reports. It is also a precedent for keeping source
evidence distinct from a current assignment. The charge and atom-type
reports identified in the new check are separate mechanical records.
[Preparation history contract](https://git.uibcdf.org/MolI/molsysmt/src/commit/be9aadc06bdb6e5ad2da3dcf35736a24d6ac0b44/devguide/h5msm_format.md#version-05-preparation-history).

The check used BindingMT `e6cb0f4`, MolSysMT `be9aadc06`, PyUnitWizard
`d9f7b23e` and Python 3.14.10 in `MolI_dev@3.14`. The loaded MolSysMT
extension SHA-256 was
`baf0ea84c0e5bfd9974f9edac54e307962b8772d3ea42e3f3e37270422c096ce`.
It used the original synthetic quickstart inputs and saved result, ran one
worker with a peak of 213 MiB RSS, and used zero Vina calls or imports. The
harness, input and output hashes, warnings and resource receipt are under
`.molsyssuite/t1-installed-20261125/h5msm-binding-carriers-01/`. This is a
receiving check for the existing geometry and mechanics columns.

### Proposed changes to the native model

| Native domain | BindingMT requirement and proposed owner change |
| --- | --- |
| `Structures` | Assemble poses with a verified common atom axis using the existing coordinate and structure-label series. Time is optional. Use local structure positions plus an occurrence map to bind a pose, a selected copy or a repeated selection to its source. Keep temperature and energies as their defined structural series. |
| `MolSys` | Add optional named scalar observables keyed to the structure axis. Let the system own their association and lifecycle because a value may depend on geometry, atom or group selection, chemical state, mechanics or a documented reference. Give in-memory and file queries the same result semantics. Use native edits and staged writes for the first profile. |
| `Topology` | Use the existing atom and group hierarchy and explicit maps. Record a receptor, partner, site membership or interface side as a selection in the owning observation. The same topology can participate in several questions and use different roles. |
| `ChemicalStates` | Use the native structure-to-state association. Bind each producer's state identity to the relevant participant and state in the carrier with an explicit mapping. Keep projected or generated atoms and their origin in the existing map contract. |
| `MolecularMechanics` | Use the native parameter columns for the prepared molecular carrier. Keep the receptor and ligand assignment reports as separate source records with the preparation revision, original scope and maps into the complex. Ask MolSysMT to assess an owner-defined history or scoped report extension before choosing their payload schema. |
| `Interactions` | Keep named MolSysMT contacts and other native relations with their defined scope, method and coverage. An attached interface refers to the exact analysis and participants it used. BindingMT owns the higher-level interface interpretation. |
| Owner records | Attach optional, versioned records to a molecular source or selection. Bind the generic envelope to native axes and leave the payload interpretation to its owner. BindingMT uses it for a site definition and its realizations, an interface and its evidence, docking provenance, or a ranking scoped to a specific result. Other components can use the same envelope. |

An observable series has a name and stable identity within the snapshot, a
definition and version, a declared unit or dimensionless kind, and a producer
and evaluation context. Store one finite scalar for each evaluated occurrence.
The coverage declares which occurrences were evaluated, and the applicability
check identifies which still describe the current system. A measured zero,
an unevaluated occurrence and a historical value made unavailable by an edit
have distinct meanings. Keep the original value with its source evidence when
its current applicability changes. Reuse PyUnitWizard's quantity record contract
for units and kinds. The existing
[BindingMT score definition](../bindingmt/core/_scores.py) distinguishes an
empirical score and its comparison context even when the unit is an energy
per mole. Where a definition is shared, store it once and bind each evaluated
structure to its exact evaluation context. Preserve distinct evaluations
when their display names or units coincide. The series carries enough context
to identify its meaning and coverage on its own. An owner record can add
detail when the record layer becomes available.

The first generic uses are the saved Vina score and its components and the
[MolSysMT radius of gyration](https://git.uibcdf.org/MolI/molsysmt/src/commit/be9aadc06bdb6e5ad2da3dcf35736a24d6ac0b44/molsysmt/structure/get_radius_of_gyration.py)
for a selected group of atoms over a short trajectory. RMSD with an identified
reference and per-structure interface burial summaries are further uses.
An observation may need a reference receptor even when its values are aligned
to ligand structures. Its recorded dependencies must identify that receptor
and the coordinate frame, chemical states and model actually used.

### Proposed changes to H5MSM

Add a registered optional layer for the typed scalar series. Bind it explicitly
to the stored structure axis. A reader should list available series from
metadata, then read the chosen series with its values, coverage and definition
independently of coordinates and other series. Select rows in the requested
order after verification. PyUnitWizard's provisional HDF5 codec verifies the
whole quantity array and uses CF-unit validation. Confirm the binding and
its dependency requirements before choosing the wire representation. The
first performance target is paying for the selected series alone. Review
verified reads of individual blocks with PyUnitWizard if measured
whole-series costs justify them.
[PyUnitWizard HDF5 codec](https://git.uibcdf.org/MolI/pyunitwizard/src/commit/d9f7b23e834a8aa07a8443502126753ee3882c1f/pyunitwizard/storage/hdf5.py).

Add an optional common record layer with namespaces. A BindingMT record
would live under its namespace in that layer. The envelope identifies the
owner, record kind and schema version, payload integrity, and explicit
references to the molecular scope or other records. MolSysMT can copy and
inspect an admitted opaque record as data and validate the references in its
envelope. The producing component validates the payload and its applicability,
using its reader on explicit request. The generic read can report that a
payload's version is opaque. This supports BindingMT alongside TopoMT,
PharmacophoreMT and PeptideMT through one MolSysMT contract.

One layout for review is `observables/<series>` for general numeric queries
and `records/<namespace>/<record-id>` for payloads such as
`bindingmt.binding_site` and `bindingmt.binding_interface`. Names in the
envelopes identify the producer and schema independently of their storage path.

Inside a file, references identify the stored native entities, axes and
scoped records. Record the original source and ordered scope separately
from the association to the current snapshot. Require explicit correspondence
to use a record with a derivative. A payload digest verifies payload bytes
and a source-file digest identifies original file bytes. The applicability
check validates the required molecular scope and evidence independently.
Internal references can be resolved from the file. Detached dependencies
use exact descriptors and material supplied explicitly by the caller.
For inspection of the tested rigid complex, the carrier contains the two
participants and pose geometry, the observable layer contains their values,
and the BindingMT records hold the evaluated input identities, protocol,
pose-to-structure map and original ranking. The current `DockingResult` JSON
format contains coordinates and scores in each pose. A new H5MSM binding can
reference the native coordinates and observable values through a
BindingMT-owned codec. Exact producer JSON bytes can travel as optional audit
evidence alongside any captured engine artifacts. A selected file with only
the ligand presents the receptor dependency as external. Studies with
independent atom axes can associate several molecular systems through their
study records.

Record what the exported file can recover. A file is self-contained for
inspection when its required molecular structures and records resolve
internally after relocation. Exact replay has its own requirements, including
the evaluated preparations, maps and available engine input evidence. Keep
that status visible when only a selected view of the source is present.

H5MSM 1.0's root reader rejects undeclared members. MolSysMT should choose an
explicit supported format revision and define separate versions for each new
layer and owner payload. Exercise the current 1.0 inputs with the new reader,
and require a clear refusal when an older reader receives an unsupported
revision. Reject an ordinary save or conversion if its destination schema
would discard an admitted layer. An explicit molecular-only export reports
omitted observations or records. A new file uses the existing staged
publication and existing-destination rules. The first profile covers
`MolSys` edits followed by a write to a new destination. H5MSM in-place
append currently has a narrower contract for topology-free files. Admit
in-place operations for the new layers only with defined coverage, failure
behavior and validated publication. The same rule applies to other formats
that expose the extended native object through conversion.

### Selection, editing and scope

| Operation | Expected behavior |
| --- | --- |
| Select or reorder structures | Use the resulting occurrence map for values, coverage and dependent references. A repeated row retains its original observation identity. Keep the original ranking tied to its original population. An empty selection yields empty coverage. |
| Permute or extract atoms | Check the native correspondence and the observation's effective selection. Carry a current observation only if the mapped scope and required dependencies are still present. A detached source record can document the original calculation as historical evidence. |
| Edit coordinates, periodic box or structure state | Mark affected dependent values unavailable as current data. Preserve unaffected coverage and the original evidence. Check chemistry, mechanics and reference dependencies independently. Label edits preserve an association when labels are display only. Use the native interaction lifecycle as precedent for controlled MolSys operations. Direct array or table edits require explicit invalidation or a renewed snapshot check. |
| Append structures or merge systems | New native structures begin unevaluated until supplied with compatible observations. Combining evaluated data requires the declared method and context and an explicit map and scope decision. Source preparation reports keep their own authority and scope. An unsupported operation that would lose data refuses before publishing. |
| Copy or derive a system with an opaque record | Full copying preserves the exact payload and its original context. A derived system can keep it as historical evidence. Current use needs a checked owner association if its dependencies change. Missing required references, malformed scope and unsupported typed semantics fail the affected operation. |

Site definitions, observed geometry and applications have independent scopes.
For example, an observed open pocket on structure 1 can travel with the
ensemble while the site definition still applies to the system and other
structures remain unevaluated. The [BindingSite design](binding_site_design.md)
and [BindingInterface design](binding_interface_design.md) already retain
these distinctions. The generic extension should use them in tests without
reimplementing their semantics inside MolSysMT.

### Implementation order and acceptance

These are the prospective checks for the H5MSM extension alternative.

1. **Scalar observables.** MolSysMT and BindingMT agree the public query and
   write contract using the two saved complex poses and a radius-of-gyration
   series from a small MolSysMT case. Use the saved scores, including a real
   zero component, and add a deliberately incomplete series as a software
   control. Read one named series from memory and from H5MSM with the same
   values and definitions. Verify lookup without loading coordinates, order
   and repeat selection `[1, 0, 1]`, empty selection, a checked atom
   permutation, and selective invalidation after editing one structure.
   Test separate refusals for a same-sized but mismatched scope, a bad unit
   and a bad shape. Exercise Pint under the usual and pm/fs policies for this
   interchange boundary. Verify legacy 1.0 read and explicit downgrade
   behavior using the admitted native fixtures.
2. **Records and scope.** Agree the generic envelope and the attachment
   lifecycle with MolSysMT. Use the two retained source preparation reports
   from the rigid complex and the
   [existing site and interface example](../examples/site_interface/README.md#saved-files-and-reading-without-molecular-input)
   as two separate fixtures. Verify that MolSysMT can read and copy a file
   with an unknown optional owner payload intact. Verify, with the relevant
   owner readers, both correct linked use and refusal for an unsupported
   schema, missing reference or changed required scope. Resolve a site and
   interface on the saved molecular source after relocating the file. A
   new derived association keeps the original record and its source scope
   available for inspection.
3. **BindingMT workflow.** Qualify public save and read from a fresh process
   using the provider's supported API. Open the resulting file in MolSysMT
   to list and select poses and scores independently of the Vina backend.
   Open the same file in BindingMT to recover the mapped result and inspect
   the scope of its rankings and preparation records. Verify explicit
   coverage and source associations against the original saved data. Check
   that a carrier with only the ligand records its unavailable receptor
   context. Publish and reload a new destination with the original
   evidence intact. This closes the finite single-system workflow.

MolSysMT owns the native domains, persistence, mappings and generic operation
rules. BindingMT supplies fixtures, scientific interpretation, owner readers
and independent receiving. PyUnitWizard owns quantity interoperability and
any change to its verified HDF5 binding. Within this alternative, owner review
would start with the scalar layer. Assess richer observation shapes,
multi-system studies and free-energy results against actual consumer cases
after a finite workflow is received.

## Physical-quantity infrastructure

The core follows the current MolSysSuite PyUnitWizard contract. BindingMT does not own a
separate unit subsystem.

Adapters own conversion to/from backend-native numerical conventions.

Scores must carry semantic metadata sufficient to distinguish:

- physical quantities with units;
- empirical scores expressed conventionally in energy-like units;
- dimensionless model scores;
- ranks/probabilities/confidences.

## Shared MolSysSuite infrastructure

BindingMT should inherit the suite infrastructure contracts:

```text
physical quantities       -> PyUnitWizard
public argument boundary  -> ArgDigest
optional dependencies     -> DepDigest
structured diagnostics    -> SMonitor
molecular-system model    -> MolSysMT
visualization host        -> MolSysViewer
```

These are architectural responsibilities, not convenience libraries.

## Optional dependencies

The core should remain importable without every docking engine or optional chemistry
provider installed. Optional provider availability and lazy loading should use DepDigest
rather than ad hoc import guards.

Missing providers and capability failures should surface through actionable,
catalog-driven SMonitor diagnostics.

## Native high-performance code

No implementation language is prescribed. Rust, C++, CUDA or other approaches should be selected only when a concrete algorithmic or performance requirement exists.

A native engine must implement BindingMT contracts rather than redefine them.

## Scientific defaults

Defaults with scientific consequences belong to the resolved protocol/run, not hidden
implementation constants.

Examples include search padding, exhaustiveness, pose count, seed policy and preparation
choices. They must be inspectable and version-aware.


## Execution model

Backend and execution environment are orthogonal:

```text
DockingProtocol
      |
      v
Backend / Engine
      |
      v
Execution request
      |
      v
Executor
      |
      v
DockingRun
```

The backend answers **what scientific implementation performs the operation**.
The executor answers **where and how the resolved operation is executed**.

Possible future executors include local serial execution, local multiprocessing,
Slurm/HPC submission, GPU-node execution and distributed campaign execution.

The Core MVP does not need a generalized executor framework. A local execution path
may remain implicit until a second real execution environment creates a concrete need
for the abstraction.


## Serialization boundary

Serialization belongs to the scientific-object boundary, not to backend artifacts.
Backend files such as PDBQT may be retained for provenance/debugging, but they are not
the canonical persistent representation of a `DockingResult`.

Stable scientific objects should use versioned schemas so saved results can be read,
inspected and migrated independently of the backend process that produced them.

BindingMT's own record admission and backend-artifact hashes remain separate from
molecular persistence and authentication. MolSysMT owns molecular codecs and
typed interaction persistence. A detached `DockingResult` or captured PDBQT file
does not by itself restore a complete molecular state. Preserve source/index
maps and explicit missing evidence rather than inventing a local codec or
reconstruction route.
