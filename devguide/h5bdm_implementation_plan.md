# H5BDM implementation plan

H5BDM is the working format for saving and exchanging BindingMT studies. The
first deliverable is one file that a user can move, open, inspect and use to
recover a saved docking result and its mapped complex poses. MolSysMT reads
the molecular systems through its current H5MSM API. BindingMT reads its
science records through the appropriate owner codecs.

BindingMT implements experimental H5BDM 0.1 for saved docking with complete
or partial pose coverage, collections of named docking results, and
site/interface studies. The maintainer selected independent BindingMT
snapshots containing existing H5MSM files. The
[quickstart](../QUICKSTART.md#save-and-open-an-h5bdm-study) shows the writers
and the readback route.

## Starting evidence and scope

The [transport probes](ARCHITECTURE.md#executed-transport-probe) recovered
original native files in a new location from one private HDF5 file per case.
Keep those producer bytes and receipts as the reference for receiving the
first H5BDM implementation. The probe used the same process for writing and
reading. The supported workflow requires a fresh reader with access to the
relocated snapshot and its installed libraries.

| Saved case | Reference and expected observations |
| --- | --- |
| Two rigid docking poses | The saved quickstart result, the prepared complex and ligand pose carriers and the original H5MSM inputs described in the [carrier study](ARCHITECTURE.md#what-the-current-model-can-carry). The relocated transport probe recovers exact mapped ligand coordinates and the original scores. The ordered selection `[1, 0, 1]` yields `pose_2`, `pose_1`, `pose_2`, with Vina values `[-0.331, -0.332, -0.331]` kcal/mol. The input audit reports the original missing engine bytes. |
| Site and interface | The four-ion source for the [saved walkthrough](../examples/site_interface/README.md#saved-files-and-reading-without-molecular-input) and its original site, region, contact, burial and footprint records. The probe recovers the five record identities and the source association to structure 1 and chemical state 1. |

The original probe files, exact input and output digests, producer identities
and scripts are at `.molsyssuite/t1-installed-20261125/h5bdm-transport-01/`.
Their header identifies a private probe. Before API qualification, admit
small reproducible fixtures and expected values through the repository's
installed-test support route. Use the original reference data or an explicitly
identified synthetic control with its own expected values.

The review also reopened the exact saved docking probe and checked the
ordered atom keys used by BindingMT. The first attempt reached the existing
nonunique-key refusal on the whole complex axis. The scoped check matched
the original pose keys on both the ligand and the receptor in this synthetic
case. Positions matched the ligand projection for each pose. The matching
keys on the receptor illustrate why the binding also needs the declared
atom scope and mapped coordinates. The two attempts and receipts are at
`.molsyssuite/t1-installed-20261125/h5bdm-review-identity-01/` and
`.molsyssuite/t1-installed-20261125/h5bdm-review-identity-02/`.
The successful read used source `9824f9a` and the MolSysMT extension
recorded in the transport baseline. It used one worker, peaked at 161 MiB
RSS and read the saved data without loading Vina.
The follow-up reads in nm/ps and pm/fs recovered exactly the same mapped
coordinates in nm and local state 0 for both poses. See the
`h5bdm-review-units-normal-01/` and `h5bdm-review-units-pmfs-01/`
receipts in the same directory.

The first profile requires one saved `DockingResult` with at least one
identified pose, one primary H5MSM 1.0 complex carrier and one binding per
pose. The roles `docking_result` and `complex` identify the two required
payloads. Each binding joins an existing pose to a distinct carrier
structure and an ordered ligand atom map. Admit pose IDs unique within the
result, verified pose atom keys and known state declarations. The writer
starts from the same saved result and carrier that it validates. Add a site
and interface profile with its own source H5MSM and required records once
the docking case passes.
Collections with different atom axes, external molecular references, large
campaign indexes and new scientific result families each need their own
admitted case.

## User workflow and public API

The ordinary exchange is one path. A user can open a snapshot, see the
contained results, choose an observation and recover its molecular system
using the recorded association. The owner APIs continue to handle scientific
comparison, selection, preparation, and analysis. The H5BDM API exposes the
saved scope and evidence needed for those operations.

The writer validates the staged payloads and their required correspondence
before publishing a new path. Scope checks remain explicit after opening.

| Operation | Contract |
| --- | --- |
| `bindingmt.h5bdm.write_docking(path, *, result_json, complex_h5msm, ligand_atom_indices, pose_bindings, pose_coverage='complete', assets=None, expected_sha256=None)` | Create a new file from the saved result JSON, an H5MSM complex carrier and the explicit pose bindings. Select `'partial'` for a proper subset of original positions. Admit optional original inputs and audit artifacts by role. Return the published path. |
| `bindingmt.h5bdm.write_docking_result(path, result, molecular_system, *, pose_to_structure, ligand_atom_indices)` | Save an in-memory result and an existing complex with a common ordered ligand axis. Resolve each mapped structure's state through MolSysMT. Set coverage from the explicit pose-to-structure map and retain the original complete result. |
| `bindingmt.h5bdm.write_pose_interactions(path, pose_interactions)` | Save the complete result, existing carrier, pose map and association evidence from a `PoseInteractions` object. The profile follows the number of poses and the writer returns the new archive path. |
| `bindingmt.h5bdm.write_docking_study(path, *, snapshots, assets=None, expected_sha256=None)` | Pack standalone docking snapshots in mapping order. Each named entry preserves its result, carrier, associations and optional assets. Keep study-level audit records with explicit roles and optional SHA-256 assertions. Return the new archive path. |
| `bindingmt.h5bdm.write_site_interface(path, *, source_h5msm, records, structure_index, chemical_state_index, experimental=True)` | Archive the exact original H5MSM and five native JSON records, with a verified original structure and state. Optional assets and expected digests follow the docking writer. The caller supplies the experimental opt-in. |
| `bindingmt.h5bdm.read(path)` | Open a read-only snapshot as a context manager. Validate the container header, manifest and profile. The study exposes `format_version`, `profile`, `entry_names` and a detached `manifest` without decoding molecular assets or initializing a computational backend. |
| `study.read_docking_result(*, entry=None)` | Read and verify the identified result payload, then reconstruct it with `DockingResult.from_dict`. Return its original scores, ranks, protocol and provenance. Select an entry by name for `docking_study`. |
| `study.read_molecular_system(role=None, *, entry=None)` | Verify the requested H5MSM 1.0, recover it through the public MolSysMT reader and return a detached system. The default is the primary complex of a standalone result or named entry, or the site/interface source. |
| `study.verify_pose_binding(pose_index, *, entry=None)` and `study.verify_pose_bindings(pose_indices=None, *, entry=None)` | Return checked structure/state positions, the ordered ligand map and the original pose and participant state identities. The bulk call checks all saved bindings by default and keeps explicit selection order and repetitions while reading the carrier once. Select an entry by name for `docking_study`. |
| `study.read_site_record(role, *, experimental=True)` and `study.verify_site_context(experimental=True)` | Read one historical native record independently or check all five records against their bundled original context. Both operations require explicit opt-in. |
| `study.extract_asset(role, destination, *, entry=None)` | Verify its digest and publish the original payload bytes to a new user-selected path. With `entry=`, resolve the role within that entry. The default resolves the role from the top-level inventory. |
| `bindingmt.view(path, *, entry=None, view=None)` | Open a standalone result or named entry in Docking Explorer. When the entry includes `source_association`, verify its declaration against the saved pose and carrier, and display the existing analyses. A geometry-only entry uses its saved mapped poses. |

Teach the first save operation with an existing recorded result and known
bindings. The example should show how the original pose and molecular
sources were mapped. An authoring convenience from a live result
can construct those bindings when the necessary source evidence is
available through the public APIs. Readers retain the experimental opt-in
that the existing record family requires. Use the saved score definitions
with BindingMT's existing inspection and ranking tools when a caller
explicitly requests a different order. Objects returned by the reader
are detached and usable outside the file context.

## Artifacts and molecular correspondence

Each artifact has a unique identity within the archive. Each relationship
states the artifact's role, the structure or record it refers to and its
dependency scope. Use file digests to identify exact bytes. Check molecular
correspondence and scientific applicability through the relevant owner
operation, including when the referenced bytes are present in the archive.

| Contents | First supported meaning |
| --- | --- |
| Result | Preserve the exact admitted `DockingResult` JSON. Reuse the existing typed reader and score definitions. The original comparison basis and ordering belong to this result. |
| Primary molecular carrier | Embed a complete H5MSM file for the admitted complex. Delegate all inspection, state lookup and coordinate queries to MolSysMT. |
| Pose binding | Record the exact result and carrier identities, the zero-based pose position and its pose ID, the local structure and chemical-state positions and the ordered indices of the pose atoms within the declared ligand selection. Retain the recorded receptor and ligand state identities and the declared relationship to the evaluated receptor. |
| Original inputs and engine evidence | Admit the original receptor or ligand assets, preparation reports and submitted engine artifacts when available. Record their roles and actual availability. Source reports retain their original participant scope. |
| BindingSite and BindingInterface | In the second profile, retain original native records and references to their source, selected structure and state. Include the associated region, contact, burial and footprint records required by the saved example. |

For docking, the writer and the reader's explicit association check must agree
on the pose record and carrier axes. Verify integer positions and bounds,
unique targets within each atom map, complete coverage of the admitted poses
and the recorded local structure and state associations. Establish the carrier's
participant selection from its input mapping. Check that the ordered atom map
targets that selection, then validate its atom keys and coordinates on the
bound structure and state. The complete complex can contain the same atom
labels in different participants. Use public MolSysMT operations and reuse
the relevant checks from [existing pose associations](../bindingmt/interactions.py).
Compare the coordinates on the same axes, using the units and precision
agreed for the profile. The reference fixtures support exact comparison of
their mapped coordinates in nm under both unit policies. State validation
checks the carrier's structure-to-state association and preserves the
original participant state declarations. Confirming chemical equivalence
between independent systems requires evidence at that scope.

Receptor correspondence has its own evidence. Preserve the original input
identity and any source map or preparation receipt that ties it to the
carrier. Report what was declared or checked about that relationship.
An atom match on the ligand establishes the ligand part of the binding.
Verification of the receptor requires its own mapped evidence. Omitted engine
inputs have the availability reported by the original result.

Retain a pose's record identity when it appears more than once in a selection.
A returned order is a view of the original result and its mappings. Reopening
or selecting poses leaves the original ranking and evidence population
intact. Editing geometry creates a different molecular context. A score
recovered from the original file remains a recorded observation of its
original context.

For sites and interfaces, opening the saved record and applying it to a
molecular system are separate owner operations. Check the original source
and documented scope before use. A derivative needs explicit correspondence
and validation through the owner API. Preserve the original record identity
and source references alongside any new association.

## File layout and compatibility

Use a distinct H5BDM type and explicit format version. Record the container
version, content profile, record schema versions and producer versions
separately. Use the H5MSM payload's native version and preserve the binding
data recorded by the original native writers.

The HDF5 layout uses one-dimensional byte datasets for the
UTF-8 JSON manifest and for each asset.

```text
root attributes  type = h5bdm, version = 0.1
/manifest         inventory, content profile, relationships and evidence
/assets/<id>      original JSON, H5MSM or admitted audit payload bytes
```

The manifest fields are `profile`, `producer`, `assets` and `bindings`.
Each inventory entry records `kind`, `schema_version`, `bytes` and `sha256`.
Standalone profiles use roles as asset identifiers. The `docking_study`
profile maps each entry's roles to distinct identifiers in the same inventory.
An asset identifier addresses an internal dataset. Use generated temporary
paths or explicit output paths when materializing it. Preserve the original
files so established readers can recover them directly. Admit resident
datasets of type `uint8` with a declared one-dimensional extent. Check the
link kind before following `/manifest`, `/assets` or an asset entry. The
self-contained profile requires local hard links and locally stored,
nonvirtual datasets. This guard covers external links as well as local
datasets with external or virtual backing.
[h5py group and link semantics](https://docs.h5py.org/en/stable/high/group.html#external-links) ·
[Dataset storage properties](https://docs.h5py.org/en/stable/high/dataset.html#h5py.Dataset.external).

The public reader applies the resident-storage check inside a materialized
H5MSM before giving it to MolSysMT. Opening bounds the manifest to 4 MiB.
Typed JSON reads admit up to 64 MiB per record. Asset copying and extraction
use 1 MiB buffers. The writer uses contiguous storage sized from the open
source and rejects changes observed in its size or modification metadata
during copying. Larger molecular payloads also require native decoding
memory and filesystem scratch.

Use the current JSON and H5MSM codecs. A saved docking result can contain
coordinates already present in the carrier. This first profile preserves the
original bytes. A later coordinate-referenced codec needs its own comparison
to those original observations. Use PyUnitWizard for any new quantity
encoding. Validate and decode the evidence for the requested operation
using the selected record and molecular readers.

An unsupported container revision or profile prevents opening. An optional
owner record with an unknown schema can be listed from its inventory entry
and recovered as bytes after checking its digest. Typed use requires its
owner's reader and the relevant scope checks. A declared optional asset with
an invalid payload fails the request for that asset. Other independent
reads keep their own checks. When a format migration becomes necessary,
write a separate validated destination and record original and new
versions and identities.

### Versioning, deprecation and migration

MolSysMT `be9aadc06bdb6e5ad2da3dcf35736a24d6ac0b44` distinguishes file
versions from library releases and lists implemented read and write
revisions. Public writes use H5MSM 1.0. The 0.5 and experimental 0.6 writers
remain explicitly selectable. Reads of 0.3 or 0.4 issue a legacy warning
with an actionable conversion command. Whole-file modular conversion
preserves independent layers, their maps and original metadata in
`migration_source`. Named legacy helpers retain their specified target.
[H5MSM format contract](https://git.uibcdf.org/MolI/molsysmt/src/commit/be9aadc06bdb6e5ad2da3dcf35736a24d6ac0b44/devguide/h5msm_format.md) ·
[Migration example](https://git.uibcdf.org/MolI/molsysmt/src/commit/be9aadc06bdb6e5ad2da3dcf35736a24d6ac0b44/docs/content/user/tools/form/file/h5msm_10.md#migrating-and-choosing-older-schemas).

The local check read the immutable MolSysMT 0.3 fixture with its warning,
migrated it through the named 0.5 route, and converted the intermediate
using the default 1.0 route. The 1.0 file retained the 0.5 header and its
0.3 migration marker. Both sources and an occupied destination retained
their digests. H5BDM recovered the exact optional 0.5 attachment from the
saved E4 archive. A test-owned copy labelled 9.0 was refused with the
message naming the expected H5BDM 0.1 version. The probe ran with the
shared nm/ps policy and retired its output files. Its receipt and program
are in `.molsyssuite/t1-installed-20261125/h5bdm-format-lifecycle-review/`.

#### Current H5BDM support

| Container revision | Read | Write | Profiles |
| --- | --- | --- | --- |
| `0.1` (experimental) | Supported | Default | `docking`, `docking_partial`, `site_interface`, `docking_study` |

The root `version` is a `major.minor` string. The reader selects the
manifest codec by that value and `Study.format_version` reports the value
from the file. The writer has its own explicit default. The container
revision, content profile, native asset schemas and producer version are
independent. Admit new revisions through their tested codecs. Reserve a new
major for an incompatible change in the stored contract, independently of
BindingMT's package tag.

The reader reports an invalid type or malformed revision before reading the
manifest. An unfamiliar revision reports the observed and supported revisions.
An unfamiliar profile in a supported manifest reports the observed and
supported profiles before opening the asset inventory. These refusals use
BindingMT's SMonitor-backed `ArgumentError`.

The source check in `MolI_dev@3.14` (Python 3.14.10) passed 51 H5BDM tests
with Pytest Receptor using Pint nm/ps, MolSysMT `be9aadc06` and PyUnitWizard
`d9f7b23e`. Replay the same selection on one logical CPU at low priority
with a monitored 13 GiB available-memory reserve. The test cell peaked at
350 MiB sampled group RSS.

```bash
python -m pytest --receptor=llm tests/test_h5bdm.py -k 'not native_coordinate_precision_after_policy_change'
```

It covers the 0.1 writer header, readback, malformed revisions, unsupported
revisions and profiles, and the existing checksum and extraction controls.
The receipt is under `.molsyssuite/t1-installed-20261125/h5bdm-version-dispatch-tests/`.
The same reader opened the two [existing relocated docking archives](#relocated-multi-structure-readback)
and the previously saved site/interface archive with SHA-256
`8203964c4ccfb8ddb63cc48c4e20ce1e746b74a146597adc4a0413a8dab654df`.
All three retained their hashes and passed their profile association checks.
Remote CI is deferred to the shared validation checkpoint.

#### Deprecation and recovery at a revision transition

1. Start deprecation once a successor format has a verified migration. Keep
   the older revision readable during the announced period and issue a named
   SMonitor warning with the migration route. Announce any removal against
   published reader releases. Keep frozen original fixtures for every
   supported legacy route. A formal notice period for removing a Python API
   is a separate policy decision.
2. Once there is a concrete revision transition, provide an explicit
   migration to a new destination with exclusive publication. Record the
   source digest, revision, profile and producer alongside the migration
   tool and destination revision. Reopen and validate the staged archive
   before publication. Verify the source digest, preserve existing
   destinations, and exercise cleanup on failure. Preserve scores, ranks,
   molecular maps, state positions, scope and analysis coverage.

An envelope-only migration copies verified native payloads byte for byte,
including opaque optional assets. Molecular payload migrations belong to
MolSysMT and need a separate, explicit operation. For example, the
BindingSite profile checks its source revision against the H5MSM digest.
A replacement native payload needs a separately validated association and
preserved historical references. The existing `extract_asset` operation
already recovers verified bytes from an admitted envelope. Unsupported
versions and checksum failures retain explicit refusal paths. A migration
implementation and deprecation schedule follow a genuine destination schema.

## File lifecycle and resource use

- **Write.** Stage a new file in an owned location on the destination
  filesystem. Stream source assets with bounded buffers using dataset slices.
  Compute digests from the bytes as written and compare declared expected
  source digests when available. Validate the actual staged archive through
  the public read path, including the required molecular associations,
  before publication. Use exclusive publication with an existing destination
  preserved, including under a concurrent attempt. A failed publication
  removes owned staging files. Exercise the supported filesystem operation
  before documenting its guarantee.
  [Dataset reads and writes](https://docs.h5py.org/en/stable/high/dataset.html#reading-writing-data).
- **Inspect.** Check the header, manifest schema, required roles and
  relationship structure. Check the manifest extent before allocating and
  validate declared lengths and dataset types through metadata. List
  records and declared evidence. Loading a selected asset checks its
  payload digest and uses its owner's decoder. Each operation reports the
  scope it verified.
- **Read molecular data.** The current public `msm.h5msm.read` takes a path.
  Materialize the selected asset in an owned temporary directory, then let
  MolSysMT read it. Close HDF5 handles and temporary resources on success
  and failure. Verify that a returned native system remains usable after
  the archive context and temporary directory have closed.
- **Report failures.** Distinguish an unsupported schema or mapping,
  unavailable optional audit evidence, damaged required data and a
  filesystem or dependency failure. Align public argument and error handling
  with ArgDigest and SMonitor. If the implementation imports `h5py` directly,
  declare and qualify its actual dependency route through DepDigest.

| Available check | What it establishes |
| --- | --- |
| Open and inspect the manifest | The file declares an admitted profile, its roles and references. Presence is checked through dataset metadata. |
| Read a native payload | Its bytes match the recorded digest and its requested owner codec admits it. A saved owner record can be inspected as historical evidence. |
| Verify a molecular binding | The required verified payloads, maps, states and coordinates support the checked relationship at the stated scope. |
| Assess replay evidence | The retained preparations, engine and input evidence can be inspected for a separate replay workflow. Carry the original `audit_result` state, including `incomplete` when engine inputs were absent. |

Treat H5BDM files as completed snapshots. An edit or a new analysis can
publish a new snapshot with its own associations and provenance.

The initial writer and reader should operate within the admission limits of
the fixtures. The selected H5MSM can require scratch space comparable to its
size. Existing native codecs can materialize the selected result or system,
so resource estimates must account for their decoded memory too. Measure
representative larger carriers after the basic profile passes. Compare
open and extraction time, temporary space and peak memory with the same
native files outside the container before choosing external references
or a different access layout.

## Milestones and acceptance

For the portability gate, give the writer native input copies in a
test-owned directory. Copy only the new H5BDM to a fresh location and retire
those source copies before launching the independent reader. The reader
receives the relocated archive, its installed libraries and independent
expected values or digests. Check that opening recovers the required
payloads through the archive and that temporary files and handles are
released after success and failure.

| Milestone | Work | Exit evidence |
| --- | --- | --- |
| Design admission | Confirm the first profile, manifest and mapping fields, candidate API and the two fixture inventories. Record the owner and accepted scope for implementation. | A reader and writer can be implemented from the contract and the fixtures have exact, independent expected results. The private probe remains separately identified. |
| Docking write and read | Implement the finite docking writer and reader. Verify native assets and mapped pose selection through the public APIs. | Copy only the H5BDM to another directory and reopen it in a fresh process. Recover the exact input payload and score definitions, poses and ranks. Check the mapped geometry and chemical state for each pose and the order `[1, 0, 1]`. Preserve the original audit disposition. |
| File and mapping refusals | Exercise the writer, reader and association check on deliberately invalid inputs. | Refuse an unknown revision, duplicate manifest identity, missing or corrupted required data, nonlocal payload storage, invalid index types or bounds, wrong structure or state, changed coordinates and a same-sized map onto the wrong participant. Exercise a crossed receptor source when its evidence identifies a required different source. Confirm that omitted optional evidence remains distinguishable from damage. |
| Site and interface records | Use the same container contract for the saved site, region, interface characterizations and footprint. | Recover the original record identities and counterpart references and verify source and state scope. A projection requiring a different or missing source refuses with its original saved evidence available. |
| Ordinary use and installed receiving | Write a short save and open example. Exercise it from source and from the applicable installed artifact with the declared dependencies. | Run a focused selection with Pytest Receptor. Read the relocated file in an independent consumer using the shared unit baseline. Confirm ordinary imports and saved readback with the original engine unavailable, and document the exact supported record/profile versions. |
| Larger studies | Investigate observed byte, access and sharing costs with a representative workload under the shared resource policy. Start from a small serial run and budget native memory and temporary space before scaling. | A measured workflow justifies further choices. Qualify new profiles such as reused external sources, larger arrays or multiple results on independent axes on their own evidence. |

Use the [routine local gates](../AGENTS.md#local-gates) for future readbacks.
The H5BDM test suite exercises the known coordinate-precision regression
under a non-default policy in a focused binding check. Use that check
when quantity handling at the binding boundary changes.

Verify cleanup on failure after staging, refusal to replace an existing
file and an exclusive-publish race with one successful writer and one
expected refusal. Check the final file and original inputs by digest.
An unavailable provider or damaged container must produce an actionable
error for the requested operation. Check lifecycle and byte preservation
with saved fixtures independently of any new scientific calculation. Run
the usual documentation and installed-test resource checks after adding
tracked fixtures. Full package qualification and distribution decisions
follow their own milestones.

## Ownership and future extensions

- **BindingMT** owns the manifest, H5BDM profiles, validation of result-to-
  structure bindings, writer and reader. The first revision is experimental
  H5BDM 0.1. A new profile needs a saved receiving case and documented scope.
- **MolSysMT** owns the H5MSM reader/writer, molecular operations and maps.
  Its [custom-columns proposal](https://git.uibcdf.org/MolI/molsysmt/issues/676)
  serves direct H5MSM queries on its own schedule.
- **PyUnitWizard** owns any new quantity interchange encoding. The first
  implementation preserves the owner-native scientific bytes and exercises the
  public readers under the two policies.
- **MolSysSuite** would own an eventual shared packaging contract if useful
  across components. The first H5BDM cases can supply evidence about asset
  identities, roles and portability.

## Implemented and received

Both profiles use the same exclusive writer and read-only container. The
docking writer preserves the original result and checks the selected ligand
using MolSysMT's native coordinate accessor. The site/interface writer checks
the saved source digest, site/region and contact/footprint relationships,
selected state, and the native contact and burial contexts. Validation uses
the existing owner checks and leaves the saved observations intact.

The [installed-test fixtures](validation/data/h5bdm_0_1/fixture.json) retain
the exact native complex and five site/interface records. The checked
docking fixture is a reduced derivative of the synthetic quickstart result.
It retains the original pose/protocol records and drops preparation and
local-log details. Independent expected scores, ranks, IDs and source
digests are declared in the fixture. The full original archives were
checked separately from the frozen local inputs.

The original cases passed fresh readback under Pint nm/ps and pm/fs after
the writer's test-owned copies were removed. The two poses retained their
exact mapped coordinates, the `[1, 0, 1]` ordering and original incomplete
audit. The site/interface preserved all five IDs and the source's structure
and chemical state 1. The first run exposed conversion rounding in the
generic MolSysMT coordinate query under pm/fs. The native ordered accessor
preserved the comparison exactly. Local receipts are in
`.molsyssuite/t1-installed-20261125/h5bdm-runtime-first/` and
`h5bdm-runtime-native-01/`. The successful run used MolSysMT
`be9aadc06bdb6e5ad2da3dcf35736a24d6ac0b44`, native extension SHA-256
`baf0ea84c0e5bfd9974f9edac54e307962b8772d3ea42e3f3e37270422c096ce`,
and PyUnitWizard `d9f7b23e834a8aa07a8443502126753ee3882c1f`.
The final repeat in `h5bdm-runtime-contiguous/` used one logical CPU and
a monitored 13 GiB memory reserve. It peaked at 326 MiB RSS across the
writer and independent reader and loaded no Vina. The resulting docking
and site/interface archives were 875,334 and 180,861 bytes, respectively.
Using contiguous storage reduced the small site/interface archive from
548,090 bytes when each record occupied one or more fixed-size chunks.

The final source selection passed 28 tests with Pytest Receptor. It covered
relocation, wrong frames and maps, corrupted or nonlocal payloads,
unsupported revisions, changes during copying, staging cleanup and exclusive
publication. An additional 167 regression tests passed for saved results,
pose identity, binding requests, source fingerprints and source dependency
composition. Source runs are in
`.molsyssuite/t1-installed-20261125/h5bdm-source-contiguous/` and
`h5bdm-native-regression/`.

The isolated Python 3.14 development wheel from
`a4886fd9ed2f2343d93b3b023761a260143d8737` passed all 26 H5BDM tests with
h5py 3.16.0 and the MolSysMT binary above. The wheel
`bindingmt-0.2.0+20.ga4886fd-py3-none-any.whl` has SHA-256
`be1300377d05103340c977470de83938335330efed004c7de29d64ad8de07044`.
The installed tests used staged, digest-checked support files and verified
imports from that wheel. The temporary checkout and environment were
retired. Local receipts are in
`.molsyssuite/t1-installed-20261125/h5bdm-contiguous-wheel/` and
`h5bdm-contiguous-installed/`. The evidence applies to this local Linux
development configuration. The public Conda matrix and remote CI remain
unexecuted for these commits.

## Partial pose coverage

The [saved E4 case](validation/e4_evidence_catalog_editable_2026-11-08.md)
preserves the original five-pose docking result and a 3,238-atom complex
with one structure. Its association maps the 13 pose atoms of original
position 0 to that structure. The original complete-coverage profile
refused the single association because it requires a binding for every pose.
It removed its staging files and left all three input digests unchanged.

The preflight checked the original result, association and
H5MSM 0.5 against the frozen inventory, SHA-256
`df0a0f0299d298e282d54c4d8cc62703cc2c69a970876438cb5d8972bb14953c`.
MolSysMT `be9aadc06` migrated the original carrier to a separate H5MSM 1.0
file. The migrated carrier was 3,148,755 bytes. On reopen, the coordinates,
structure-to-state index and both complete named analysis records matched
exactly. Hydrogen-bond analysis coverage remained unevaluated and the
hydrophobic analysis retained its evaluated coverage. This was one normal
Pint nm/ps preflight at BindingMT `c785992`, with the same native extension
as above. The migration cell used one logical CPU, a monitored 13 GiB
reserve and 275 MiB peak group RSS. It retired its temporary source and
migration copies. Local records are under
`.molsyssuite/t1-installed-20261125/h5bdm-partial-saved-preflight-01/` and
`h5bdm-partial-saved-migration-01/`.

`pose_coverage='partial'` writes the `docking_partial` profile in the
0.1 envelope. The original `docking` profile still denotes complete
coverage. The partial profile adds `bindings.result_pose_count`, derived
from the staged result JSON. `bindings.poses` contains a nonempty proper
subset in original result order. Each row keeps the original zero-based
position and pose ID. Typed verification checks the declared count and the
saved pose identities against the payload, then checks the requested
structures and ordered ligand maps. An explicit request for an uncovered
pose fails before reading the molecular carrier. The result remains
readable with its full population and original rankings.

Structure coverage describes the association between the result and the
complex. The H5MSM carrier retains evaluation coverage for each of its
native analyses. Original carrier bytes, source association and migration
provenance can travel as optional assets. Readers that know only the
original 0.1 profiles reject the new profile by name.

### Relocated E4 readback

BindingMT `968777e83f11bb491111315cafd0ccfcd076bd4b` wrote the exact
five-pose result with a fresh H5MSM 1.0 migration. The archived historical
assets include the original H5MSM 0.5 file and its pose association. The
migration receipt links the exact old and new files and their producers.
The 7,391,779-byte archive has SHA-256
`592704aa9ff91ac597235da9b630a9e6f44d532b198169b2ee12b960f21bdde4`.
The writer copies were retired before the separately started readers.

Both Pint policies recovered the five pose IDs, scores and ranks, verified
position 0, and refused structural verification of positions 1–4 before
opening the native carrier. Every embedded payload recovered its exact
digest. The migrated system kept its 3,238 atoms, one structure associated
with state 0, exact coordinates in nm and both complete typed analyses.
The saved hydrogen-bond analysis has no evaluated structure and the
hydrophobic analysis has evaluated structure 0. Each run checked the
session unit policy and retired its temporary files.

The comparison used three serial reads per path and unit policy, measured
after imports with ordinary filesystem caching. The inventory time includes
opening the file and retrieving its manifest. The H5BDM molecular read time
starts after opening and includes integrity checks, extraction and native
decoding. The direct reader used the same exact 3,148,755-byte H5MSM 1.0.

| Pint policy | Inventory median | Direct H5MSM median | Molecular read in H5BDM median | Sampled reader peak RSS, direct / H5BDM |
| --- | ---: | ---: | ---: | ---: |
| nm/ps | 3.5 ms | 0.589 s | 0.713 s | 237 / 243 MiB |
| pm/fs | 3.3 ms | 0.538 s | 0.711 s | 225 / 243 MiB |

The H5BDM reader materialized one temporary carrier of 3,148,755 bytes
per molecular read. The archive size includes the optional original
carrier and migration evidence. These local observations use one logical
CPU, one native worker, low process priority and a monitored 13 GiB reserve.
They support prioritizing simpler authoring from an existing pose
association. Reassess selective reads when a larger study or repeated
molecular reads show a material cost.

The local receipts and programs are in
`.molsyssuite/t1-installed-20261125/h5bdm-partial-e4-writer-final/` and
`h5bdm-partial-e4-{native-nm-02,archive-nm,native-pm,archive-pm}/`.
The first native nm/ps harness compared the provider's returned values with
a tuple directly and stopped before the recorded selection. The corrected
run normalized that sequence and repeated the complete selection. All
measurements in the table come from completed runs with MolSysMT
`be9aadc06`, the exact extension above and PyUnitWizard `d9f7b23e`.

The source run passed 35 selected tests with Pytest Receptor. The isolated
Python 3.14 development wheel passed all 33 H5BDM tests from the same code
commit. Its version was `0.2.0+23.g968777e` and wheel SHA-256 was
`30507b42d96e4c3c281fc19c0a2c4f0aef13dedcc83055add2efa09e9d24c958`.
See `h5bdm-partial-source-02/`, `h5bdm-partial-wheel/` and
`h5bdm-partial-installed/` in the same task directory. Local evidence
covers the recorded development composition. Remote CI and public
package qualification remain unexecuted for this increment.

### Authoring from a pose association

`bindingmt.h5bdm.write_pose_interactions(path, pose_interactions)` uses
the public `PoseInteractions.result`, `association` and
`to_molecular_system()` accessors. It serializes the complete result, the
ordered mapping and the native H5MSM 1.0 carrier with all its analyses.
MolSysMT supplies the structure's associated state. The association record
is stored as `source_association`. A one-pose result uses complete
coverage and a result with more poses uses partial coverage, with the
original zero-based position. The writer rejects an occupied destination
before serializing the system, then uses the staged validation and
exclusive publication of `write_docking`. The native carrier and
result JSON are new serializations of the object. The file-based writer
retains exact supplied bytes.

At `1b83b65`, a local rehearsal of these steps used the relocated E4
snapshot and its public association accessors. Writing under nm/ps and
reading under pm/fs preserved all five saved pose identities and ranks,
the verified position 0, the exact carrier coordinates and the complete
typed records of both native analyses. Re-encoding the result from the
object produced different JSON bytes with the same decoded result.

The accepted association carries a coordinate tolerance. A test-owned
copy of the result with one coordinate changed by `2e-14 nm` was still
accepted by `PoseInteractions` at its `1e-12 angstrom` absolute tolerance.
The H5BDM writer refused that copy before publication under the profile's
exact coordinate check. The convenience call uses that same check and
preserves the original evidence. Revisit a recorded tolerance upon
receiving a workflow that needs it.

The rehearsal used the recorded MolSysMT binary and one logical CPU. It
peaked at 264 MiB RSS and retired its temporary files. See
`.molsyssuite/t1-installed-20261125/h5bdm-pose-authoring-preflight-01/`
for the commands, frozen source identity and result digests.

#### Public writer receiving

BindingMT `e82cb7b35c58dc8dd4b0336befe22bc7b29d9490` saved the existing E4
association in one public call. The relocated archive contains the newly
serialized result, H5MSM 1.0 carrier and `source_association`. Its 4,381,613
bytes have SHA-256
`d8a8a8e8b7601718e0d6421928f69c873846010e5dc861be377cdd605f08104a`.
The original E4 archive remains the source identified in
[relocated E4 readback](#relocated-e4-readback).

The writer used Pint nm/ps. Independent readers under nm/ps and pm/fs
recovered the five original IDs, scores and ranks, verified the existing
binding, and found positions 1–4 had no stored structure binding. Both
retained the exact native coordinates and typed analyses from the E4
reference. The writer and readers retired their temporary files. They used
one logical CPU with a monitored 13 GiB reserve and the same MolSysMT
`be9aadc06` extension and PyUnitWizard `d9f7b23e` as earlier E4 receiving.
The writer peaked at 257 MiB group RSS. Receipts are under
`.molsyssuite/t1-installed-20261125/h5bdm-pose-authoring-{writer,reader-nm,reader-pm}/`.

The source selection passed 380 tests with Pytest Receptor. It included
the singleton and partial authoring cases, unchanged in-memory evidence,
coordinate refusal, unknown chemical state, occupied destination and
cleanup after an injected provider write failure. Receipt
`h5bdm-pose-authoring-source-01/` also covers the interaction bindings
and resource-error regressions.

The isolated Python 3.14 wheel `bindingmt-0.2.0+26.ge82cb7b-py3-none-any.whl`
passed all 38 H5BDM tests from the same implementation commit. Its SHA-256 is
`459748d70cf19d8ce10b6fe3f6030de5383de8525a22fe19b96a842dc1504433`.
The temporary build checkout and test environment were retired. See
`h5bdm-pose-authoring-{wheel,installed}/` in the same task directory.
This is development receiving on the recorded local Linux composition.
Remote CI and public package qualification remain separate.

### Authoring from a mapped multi-structure complex

The saved two-pose quickstart supplies an admitted case with one common
ordered ligand atom map and separate complex structures. The local rehearsal
at `e9b4daa` read the saved study with SHA-256
`b88687a722a68893ef5769f527fafc8513f2c37c037f0dbc45a38e4f2412d4bc`
and used MolSysMT to reverse its two structures. The bound positions were
`{0: 1, 1: 0}` on this derived complex and the ordered ligand map remained
`[3, 4, 5]`. The existing file writer accepted those mappings, recovered
the original full result in pm/fs, and refused the crossed map
`{0: 0, 1: 1}` on the coordinate check.

`write_docking_result` now takes the original `DockingResult`, the resident
`MolSys`, the positional map and the common ordered ligand atom indices.
It records bindings in original result order and derives each structure's
chemical-state index through MolSysMT. The staged verification checks the
specified frame and the exact mapped coordinates. Distinct mapped
structures and a nonempty set of original positions are required. A subset
is written as partial coverage with the full result retained. Both object
writers share native staging and the file writer's exclusive publication.

This route addresses an existing complex with a common atom axis. The
file writer permits different orders within the shared ligand selection
through its per-pose rows. Receiving a study with independent carriers
would establish the next authoring question.

#### Relocated multi-structure readback

BindingMT `60deee09fc5ba17e07d7db04941a53c9c5d3f395` wrote two archives
from the saved result and the reordered complex in Pint nm/ps. Both retain
the complete two-pose result in its original order. The native complex
still has the two structures in reverse order and an exact coordinate
match. Each test passed only the relocated archive to a fresh reader,
after retiring the writer's temporary files.

| Profile | Pose-to-structure map | Relocated nm/ps and pm/fs | Archive SHA-256 |
| --- | --- | --- | --- |
| Complete | `{0: 1, 1: 0}` | The requested order `[1, 0, 1]` maps to frames `[0, 1, 0]`. | `4bd61ae6a51b034cf71c7d32cdb4ee0be67c4be8fd1798df798e25e6e1aff827` |
| Partial | `{1: 0}` | The verified binding uses frame 0. The complete result remains available. | `dfd52b76ae5e977b9146a5e1cd33a8878f7de6a2f3bd6bc6a6598e4566ccee05` |

The writer and the independent readers used one logical CPU and the same
MolSysMT `be9aadc06` binary and PyUnitWizard `d9f7b23e` as the earlier
receiving. The writer peaked at 164 MiB RSS. The receipts and scripts are in
`.molsyssuite/t1-installed-20261125/h5bdm-docking-result-{writer,complete-nm,complete-pm,partial-nm,partial-pm}/`.

The source selection passed 99 tests with Pytest Receptor, including the
complete and partial object writers, refusal of crossed and invalid
maps, and the existing `PoseInteractions` regressions. E4 also passed
an independent repeat of the association writer after the staging
refactor. See `h5bdm-docking-result-{source,associated-regression}/`.

The isolated Python 3.14 wheel `bindingmt-0.2.0+28.g60deee0-py3-none-any.whl`
passed all 47 H5BDM tests from the same implementation commit. Its SHA-256 is
`585d24005e75d720eb831ee6d6258fdab5693f6a2f03faa7dcafe94ad8f1a182`.
The build checkout and the test environment were retired. Local receipts
are in `h5bdm-docking-result-{wheel,installed}/`. The recorded validation
covers this development composition. Remote CI and public package
qualification remain separate.

### Independent 5X72 docking archives

The 2026-11-28 local check reuses the [accepted E2 study](validation/e2_native_collection_2026-11-07.md#original-native-selection-received--2026-11-07).
The writer verified the stored and decoded digests of all 193 members of
its [frozen inventory](validation/data/e2_native_collection_2026-11-07/manifest.json)
before and after use. It recovered the 25 selected ligand atoms from each
original SDF with its saved correspondence and imported the exact submitted
receptor PDBQT. `DockingPose.to_molecular_system`, `msm.merge` and
`msm.concatenate_structures` supplied the geometry carriers. The original
SDF, submitted PDBQT bytes and original pose-read report travel with each
snapshot. The combined H5MSM carriers omit partial charges and force-field
types because the SDF-based ligand geometry has no such assignment. The
submitted PDBQT retains those fields on its original axis.

Each H5MSM 1.0 carrier has 1,506 atoms. Its ordered ligand indices are
1,481 through 1,505 and all mapped structures have local chemical-state
index 0. Both results contain `pose_1`. Their pose IDs, ranks, scores and
result bytes remain bound to the respective result and carrier. In a
partial-coverage control, the writer paired only P59 pose position 0 with
the P69 carrier. It refused the mismatched coordinates before publication.

| Result | Verified structures | H5BDM SHA-256 |
| --- | ---: | --- |
| P59 | 3 | `b60d4e52e27eb6beb6565befb1b30e7c15f04e7f3d4d96d9166205999d5deb4c` |
| P69 | 2 | `71e3f4642a9c7022094970862efedb77861ca15a7d9c5fd00b313c77660d5cb9` |

Two fresh readers received only the relocated snapshots and independently
expected result and submitted-input hashes. Pint nm/ps and pm/fs yielded
the same five verified bindings, exact mapped nanometer coordinates and
original scores and ranks. Repeated pose selections retained order and
all six assets in each snapshot passed extraction and checksum checks.

The editable sources were BindingMT `d0c1ddd7`, MolSysMT `b8208fe8` and
PyUnitWizard `3be57cec` in `MolI_dev@3.14`. The local receipt records the
editable version stamps, native extension digest and raw attempts. The
initial attempts stopped before full
publication while selecting the SDF read options and the archived pose
filename. The final writer and both readers ran serially on one logical
CPU at low priority with a monitored 13 GiB available-memory reserve. The
writer peaked at 201 MiB sampled RSS and the readers at 161 MiB. The local
scripts, resource records and relocated archives are under
`/tmp/bindingmt-h5bdm-e2.2aRkra/` for this development checkpoint. Installed
and remote verification remain deferred.

These snapshots supplied the reference for the
[named 5X72 docking study](#named-5x72-docking-study).

### Named 5X72 docking study

The `docking_study` profile uses the experimental 0.1 container layout.
Its `bindings.entries` is an ordered list. Each entry has a chosen `name`
and preserves the `profile`, `producer`, asset roles and `bindings` from a
complete or partial standalone docking snapshot. Names are distinct and
nonempty. The `assets`
map points from each local role to a distinct resident dataset in the root
inventory. Each entry keeps its original pose coverage and scope. Extra
root assets can carry the original study report and outcome records.
Readers predating the profile report an unsupported profile for these files.

The writer checks the original asset digests during staging, verifies every
entry's result and carrier through the new file, and publishes exclusively
to a new path. Repacking needs scratch for the original payload copies and
the staged archive. The reader can inspect just the selected result and
carrier. The [quickstart](../QUICKSTART.md#save-and-open-several-named-docking-results)
shows how to select an entry and recover original bytes.

The atomic write and independent Python readback passed for a relocated
`5x72-e2.h5bdm` with SHA-256
`6485f9e45beb107edecaa342603f22ca9aa3b5aa9cd4ad4c05c7d15eeaecdc4e`.
The read verified three poses in `p59-main` and two in `p69-main`, each
with its own carrier axis and `pose_1` at original position 0. It checked
the exact mapped coordinates and atom order, the respective participant
state declarations, and the original ranks and scores against the saved
records. All 12 entry payloads match their standalone inventories. A writer
control crossed the P59 first pose with the P69 carrier, with both input
digests verified, and failed the coordinate check before publication.

The four study-level assets preserve the E2 native study report and its
three outcome records byte for byte. `outcome_ledger` has SHA-256
`1a587f041de916e07a4af6c7251164f001bf43137d6bd2fba8c45d363a998953`.
The assets `outcome_p59_main`, `outcome_p59_unsupported_intent_control`,
and `outcome_p69_main` match the report's corresponding digests. The
saved sequence is success, expected refusal, success. The middle record
retains the producer's original `DMT-E003` and has no docking result.
The results in the success records match the two extracted result files.
The portable archive contains the original calculations. The check used
saved inputs throughout. [Frozen E2 inventory](validation/data/e2_native_collection_2026-11-07/manifest.json).

The checks used `MolI_dev@3.14` (Python 3.14.10), the BindingMT source
increment based on `d0c1ddd7`, MolSysMT `b8208fe8` with native SHA-256
`c567789636c5b9d38baf445a05eeb6f41a26575ba26995331efcce001e610ed4`
and PyUnitWizard `0be3c75a`. All checks used routine Pint nm/ps.
The H5BDM source selection passed 54 tests with published Pytest Receptor
1.2.2. One existing non-default unit regression was outside this selection.
The writer, relocated reader and tests ran on one logical CPU at low
priority with one native worker and a monitored 13 GiB available-memory
reserve. The three cells peaked at 161, 168 and 180 MiB sampled process RSS.
The archive, authoring reference and receipts are under
`/tmp/bindingmt-h5bdm-study.rBl39H/`.

#### Installed development check

The private Linux x86_64/Python 3.14.10 wheel
`bindingmt-0.2.0+33.g3147eaac-py3-none-any.whl` was built from BindingMT
`3147eaac983a463cbeaa9a2789a8da1f540083b1`, tree
`7eb948f2dfdbed489bd1198632f63eae9d82f11a`. Its SHA-256 is
`2aa3b9666f04d1c52330aa894c29eacd6b8b27c3efc4eda39e01e054f29bdb68`.
The build compared the packaged source with the commit. All 97 runtime files
matched the wheel in a disposable installation before and after the checks.
BindingMT imports resolved to that installation. The MolSysMT and
PyUnitWizard imports used the same development checkouts and native
binary as the source readback.

An independent reader opened a byte-identical copy of `5x72-e2.h5bdm`
from a directory containing only the archive. It checked the five poses,
the 12 entry assets, and all four E2 ledger and outcome assets. Three focused
installed tests passed with Pytest Receptor 1.2.2. They cover complete and
partial entries, refusal before publication for a crossed association, and
refusal when two entries reference the same carrier asset. The tests used 709
digest-checked support files staged and retired by the MolSysSuite SDK at
`95f693be10c9205ab9b912cb53453710a207bf45`.

The build, reader and tests ran serially on one logical CPU with one native
worker and a monitored 13 GiB available-memory reserve. The reader and tests
peaked at 175 and 187 MiB sampled process RSS. Both used routine Pint nm/ps.
The exact wheel and receipt are in `/tmp/bindingmt-h5bdm-installed.sWjPpf/`.

BindingMT owns the next checkpoint. Carry this archive and its receipt into
the next selected candidate validation.

#### Full source validation preflight

The next manual development validation pins `3147eaac983a463cbeaa9a2789a8da1f540083b1`
so the installed evidence applies to the exact candidate. An isolated
checkout on `/fast_data` passed Ruff lint and format, report indexes, and
the shared resource check for 77 runtime paths and 709 support files.
The complete source suite collected **4,254 tests** with Python 3.14.10,
published Pytest Receptor 1.2.2 and routine Pint nm/ps. This was collection
only. The first collection hit 41 import errors because the development
environment lacked Vina. The successful collection and a clean-directory
child import used the verified Vina 1.2.7 and Boost 1.86 files recorded in
the [OpenPLBind receiving receipt](validation/data/openplbind_7u2z_preparation_2026-11-26.json).
The candidate interpreter also receives `unyt` 3.1.0 with SymPy and mpmath
for the suite's existing backend controls. The overlays and interpreter
are local to the candidate scratch directory.

The current work area is `.molsyssuite/bindingmt-3147eaac.Qc4mpX/`. It retains
the collection receipts, the dependency hashes, and `suite_guard.py` for
the complete run. A short site user unit verified one-CPU affinity and the
documented 4-CPU quota, 10/12 GiB memory limits and 128-task limit. The
confirmed window and its release are recorded in the
[Ixtlilton turn register](https://git.uibcdf.org/MolI/MolI-Infraestructura/issues/1).

#### Manual source validation result

The complete source run on `3147eaac983a463cbeaa9a2789a8da1f540083b1`
finished on 2026-11-28 under Python 3.14.10 and the routine Pint nm/ps baseline.
The approved window was 23:12:08 to 23:42:08 CST. The unit
`bindingmt-3147eaac-231208.service` finished at 23:30:59 after 17 minutes
and 28 seconds, returned exit 1 and released the turn. Pytest Receptor and
JUnit agree on **4,254 items** with **4,117 passed, 39 failed, 16 setup
errors and 82 skipped**. All 55 H5BDM tests passed. The unit peaked at
1.40 GiB with zero swap and 24 tasks. The host retained at least 43.2 GiB
of available memory. [BindingMT qualification #7](https://git.uibcdf.org/MolI/bindingmt/issues/7).

| Observed area | Count | Follow-up |
| --- | ---: | --- |
| Several structures in the Viewer adapter and test fixtures | 31 | The current MolSysMT `append_structures` returns a new object by default. The three BindingMT call sites discard the return. A control with explicit `in_place=True` reached two frames with identical coordinates to the returned object. |
| Frozen 3PTB protocol and handoff documents | 18 | Recover the three exact originals from Git. Their bytes match the hashes in the registration and the harness. Keep their historical identities and stage them as immutable fixtures for both test routes. |
| BindingSite version diagnostics | 4 | The invalid records raise the general format-version refusal. Reconcile the version wording expected by the tests with the reader's contract. |
| Saved 5X72 contact schema | 1 | Compare the original `dockingmt.5x72_contact_audit@1` identifier with the archive's historical declaration. |
| Distribution dependency inventory | 1 | The source launcher exposed metadata from an older editable BindingMT without `h5py`. The same control passed with the exact candidate wheel after an isolated install. Use fresh exact-candidate editable metadata for the next source run. |

The 82 skips cover 71 optional TopoMT cases and 11 cases requiring the
exact PharmacophoreMT #86 packet. MolSysMT `b8208fe8` and PyUnitWizard
`e26492d6` supplied the molecular and quantity operations. The two preexisting
MolSysViewer edits had matching file digests around the run. The ArgDigest
change during the run was documentation-only. PharmacophoreMT's prepared
screening implementation advanced from `8a165bb9` to `bc172570`. The result
describes the observed development environment.

The receipt `manual-validation.json` and the JUnit, Pytest Receptor, resource
and targeted diagnostic records are retained in the preflight work area.

#### Repairs and targeted receiving

The Viewer adapter explicitly appends each pose to its owned complex. The
two source test factories also request in-place appends. This preserves the
intended frame order with the current MolSysMT default and with the earlier
provider that already accepted `in_place=True`.

The unshipped 3PTB helpers now read the three registered document snapshots
from `tests/data/installed_support/3ptb_2026-10-10/`. The original bytes come
from commits `a8129161` (protocol), `105dfc15` (admission handoff) and
`bb522d66` (execution handoff). The SDK stages them at their existing target
paths and both readers preserve the archived `dockingmt` registration URLs.
The saved 5X72 contact test reads the original archive schema. BindingSite's
format-version diagnostic names the admitted version for each kind of view.

The targeted evidence covers 48 items from the failed full run. Pytest
passed 28 multi-structure cases in one cell. The 20 reference and diagnostic
cases passed across two cells. Nine passed after the first edits and the
remaining 11 passed after restoring the original 3PTB registration URLs.
Six explicitly non-default unit cases are outside this targeted selection.
The cells used the routine Pint nm/ps session and published Pytest Receptor
1.2.2. The first multi-structure pytest selection also passed. Its launcher
incorrectly treated the addition of PyUnitWizard's `force_constant` fast
track as a policy change. The corrected launcher verified the physical
policy and saved the report difference.

The SDK at `95f693be10c9205ab9b912cb53453710a207bf45` staged and retired
709 digest-checked support files. Both 3PTB readers opened the exact document
bytes from the staged targets. Receipts are under
`/tmp/bindingmt-multistructure.MXwFIH/` and
`/tmp/bindingmt-receiving-repair.4mR6L1/`. The cells ran serially on one
logical CPU at low priority with a monitored 13 GiB memory reserve.

#### Successor source validation

The complete Linux x86_64/Python 3.14.10 source suite passed at
`9442a7218e0df7eb7e231c1867e440bb90aa209a`. JUnit and the finalized Pytest
Receptor 1.2.2 artifact agree on **4,254 items**, with **4,172 passed**,
82 skipped, zero failures and zero errors. The 55 items that failed or
errored at `3147eaac` all passed. All 55 H5BDM tests and the dependency
inventory check passed. The skips cover 71 cases requiring optional TopoMT
support and 11 requiring the exact PharmacophoreMT #86 packet.

The offline editable installation reported `0.2.0+37.g9442a721`. Its
distribution metadata declared `h5py` and had SHA-256
`32735e5f7fe6ae792ca961152b20d68307c5edef68013ca9adf62a17a0938d92`.
The runner verified the metadata, editable source path and Pint nm/ps policy.
It checked 6,910 files and links in the fixed provider and test dependency
snapshots before and after pytest. The provider commits are MolSysMT
`b8208fe8`, MolSysViewer `d9f5c1fe`, PyUnitWizard `e26492d6`, ArgDigest
`81f1c55e`, DepDigest `5ef6b22c`, SMonitor `39b93d4d` and PharmacophoreMT
`8a165bb9`. The snapshot manifest records the generated provider stamps,
the native module digest and the published test dependencies carried into
the local environment.

Ixtlilton unit `bindingmt-9442a721-235622.service` ran from 23:58:09 on
28 November to 00:16:58 on 29 November CST. It ran on one logical CPU with
native thread limits set to one. The unit took 18 minutes and 49 seconds,
peaked at 1.27 GiB without swap and kept at least 42.5 GiB of host RAM
available. It exited 0 and its
cgroup was removed. [Turn register](https://git.uibcdf.org/MolI/MolI-Infraestructura/issues/1)
· [BindingMT qualification #7](https://git.uibcdf.org/MolI/bindingmt/issues/7).

The receipt `successor-validation.json`, provider manifest and raw artifacts
are in `.molsyssuite/bindingmt-9442a721.CLH3Q2/`. Carry this source evidence
and the relocated 5X72 archive into the installed-artifact checkpoint for
the chosen candidate. Forgejo Actions and public platform checks remain
deferred under the [interim validation policy](https://git.uibcdf.org/MolI/MolI/src/branch/main/devguide/policies/interim_linux_validation_and_conda.md).

#### 5X72 Viewer preflight for the successor wheel

On 2026-11-29 the fresh editable `9442a721` environment opened the
digest-verified copy of `5x72-e2.h5bdm` using the successor provider pins.
The check recovered the result and carrier for each named entry, picked the
receptor and ordered ligand atoms from the verified bindings and opened the
result with `bindingmt.view`. The BindingMT addon selected frames 2, 0, 1 for
`p59-main` and 1, 0 for `p69-main`. For every selection the Viewer player's
index matched the binding, and the loaded coordinates of all 25 ligand atoms
matched both the saved frame and the original pose exactly in nanometers.

The local preflight took 7.4 seconds on one logical CPU with one native
worker at low priority. It peaked at 319 MiB sampled RSS and held the
13 GiB available-memory reserve. The Python API receipt has SHA-256
`155d956841eeaf729acbadf727fef8761ef423a5add975c033bdeb1deb1df7f9`.
The archive copy, script, logs and draft wheel qualification are in
`.molsyssuite/bindingmt-9442a721-wheel.Xidqln/`.

The preflight was followed by the installed receiving below.

#### Installed successor wheel and 5X72 Chromium readback

On 2026-11-29, [BindingMT #7](https://git.uibcdf.org/MolI/bindingmt/issues/7)
built `bindingmt-0.2.0+37.g9442a721-py3-none-any.whl` offline from
`9442a7218e0df7eb7e231c1867e440bb90aa209a`. Its SHA-256 is
`876db21e70d82e5cad7392bc48b225bd55b23fec44327fefb5ed798d08d23e71`.
The private wheel installed into a fresh Linux x86_64/Python 3.14.10 venv
with the seven fixed source providers above and explicit access to ordinary
dependencies from `MolI_dev@3.14`. The checks verified all 97 runtime
payloads, the wheel's installed archive identity, the `h5py` metadata
requirement and the BindingMT MolSysViewer entry point. The 6,910 pinned
inputs matched before and after the runs.

The installed reader reopened the unchanged named 5X72 study, checked its
native E2 outcome records and verified the five original poses, ranks,
scores, mapped coordinates and chemical states. A temporary receiving
directory outside the repository passed the same readback in 4.8 seconds
and was removed after the check. All four focused installed
tests passed under Pint nm/ps and Pytest Receptor 1.2.2. They cover the named
archive, its cross-entry and shared-carrier refusal controls, and the
multi-structure Viewer regression. The shared SDK verified and retired
709 declared support files.

The installed addon selected P59 frames 2, 0, 1 and P69 frames 1, 0. For each
selection, the 25 ligand atom coordinates matched the pose and saved carrier
exactly. Browser replay of the self-contained MolSysViewer exports reported
the same active frames in local headless Chromium 158.0.8127.36. With the
mapped ligand explicitly shown in ball-and-stick, all five WebGL canvas
captures were nonblank and distinct within each entry. The Viewer receipt
has SHA-256
`25b7daf3f550a6d5cd6893751ef8885b3f371949c54f5abd8bf6a5bd00045d49`.

The initial Qt offscreen image export could not create WebGL on this host.
The first Chromium launch exceeded the POSIX socket path limit. A private
short socket directory cleared startup. The default representation then
produced identical image bytes for two P59 poses despite the correct
frame indices. The final captures used the same wheel and the explicitly
mapped ligand representation. Chromium reached the 128-task ceiling with a
thread creation warning and completed every capture.

The four serial units used one logical CPU, one native worker for the
scientific code and low priority. They peaked at 873.5 MiB with zero unit
swap and kept at least 43.9 GiB host RAM available. All units exited before
the operator's deadline and the [Ixtlilton turn](https://git.uibcdf.org/MolI/MolI-Infraestructura/issues/1)
was released at 12:27 CST. The wheel, readback, five captures, attempts and
`installed-qualification.json` are in
`.molsyssuite/bindingmt-9442a721-wheel.Xidqln/`. This evidence covers the
private installed composition and the Chromium HTML path. Public Conda and
interactive host qualification retain their own evidence.

#### 3PTB from H5MSM to a portable docking study

The [3PTB walkthrough](../examples/docking_3ptb/README.md) links the existing
admission notebook to a single declared-site rigid redocking, pose
navigation, H5BDM writing and an independent installed reader.
[BindingMT #2](https://git.uibcdf.org/MolI/bindingmt/issues/2) tracks the
associated source and workflow.

On 2026-11-29, the current notebook initially stopped on the archived
`dockingmt.3ptb_molecular_admission@1` declaration. The maintained reader
now accepts that identifier and the current one. All nine cells then
passed with the original, unchanged source and declaration hashes. The
fresh run used notebook SHA-256
`e0987b69eca5298ec540c1ef8365f9525b89295f6a837dca36ec086ed739d5da`.
The H5MSM 1.0 exports reopened with one chemical state each and carried
3,220 receptor and 18 benzamidinium atoms, including the explicitly placed
hydrogens. Their SHA-256 values are
`764eee94a68ceabb01200f86004b930141c9455405df57e12315e1217c19021e`
and `d5e7d87729df6495766f577926ad64bfbd03fceb00e7a800314b91a31b9e07b6`
respectively.

The executed walkthrough used the verified private `9442a721` wheel
and fixed providers above with Python 3.14.10 and routine Pint nm/ps.
Vina 1.2.7 used the pinned extension with SHA-256
`d911feae47031bb4ea148ea6bdc74f24117449af25db49f4c8768e7b79673143`.
Both submitted PDBQT byte strings matched the current admission exports
and remained captured in the result. The 20 Å box was centered at
`[-1.759111, 14.461, 16.915778] Å` in the recorded backend call. One
completed search returned five poses. The first original Vina score was
−6.422 kcal/mol and the result audit was consistent.

The saved `3ptb-study.h5bdm` has SHA-256
`952a0f6b8a01c871a14014a4dd03fb1886340e2224f013547341beb3cde39285`.
A fresh process with only that file in an external working directory
recovered the exact original result JSON, five pose ranks and five
structure bindings. MolSysViewer selected all five frames in reverse
order. The coordinates of the 13 mapped ligand atoms matched each
original pose exactly in their selected frame. Reopening used zero
Vina calls. MolSysMT reported dropping the source-axis charge and typing
assignment attributes during display assembly. The retained inputs and
submitted records carry their original preparation evidence.

Exports from the reopened Viewer displayed the first and fifth poses
with their mapped ligand shown in ball-and-stick. Chromium
158.0.8127.36 reported frames 0 and 4 and produced distinct 640 × 480
canvas captures. The render receipt and the two PNGs accompany the
reader evidence.

The writer's first local cell reached its 120 s limit without a saved
result. The separate preflight found matching prepared inputs and took
114.5 s while the low-priority process averaged 9% of one CPU. On a
less busy logical CPU the complete writer took 19.5 s and peaked at
574 MiB sampled RSS. The fresh reader took 8.8 s. The cells ran
serially with one native worker and a monitored 13 GiB available-memory
reserve. The two H5MSM inputs, exact result JSON, archive, attempts and
readback receipt are under `.molsyssuite/bindingmt-3ptb.xdgXOO/`. This
scope covers the single installed dry redocking and portable study path.
The registered benchmark, general chemistry and public delivery retain
their own evidence.

#### Reopen a saved docking study in Docking Explorer

`bindingmt.view('3ptb-study.h5bdm')` opens the original complex, table of poses,
scores and recorded search box in BindingMT's MolSysViewer workspace. The
reader verifies the pose-to-frame bindings against the same native system it
passes to the Viewer. The ligand is highlighted by its stored atom indices.
An explicit `reference=` follows the saved frame order. Partial archives
show every pose in the table and disable selection for rows without a saved
binding. Switching named entries uses `entry=` and can reuse an existing
Viewer by passing `view=`. The original H5BDM remains readable as 0.1.

The focused H5BDM, Viewer addon, Viewer state and frontend contract selection
passed **93 tests** in `MolI_dev@3.14`. The regression mounted the public
addon panel, checked reverse frame order, partial coverage, an independent
player change and reloading a different carrier. Separate copies of the
original 3PTB and 5X72 archives retained their SHA-256. The editable Viewer
selected all five 3PTB poses and all five poses across the two named 5X72
entries. The selected ligand coordinates exactly matched the saved poses.
The [JupyterLab receipt](pending_proposals/qualify_saved_result_addon.md#3ptb-notebook-review--2026-11-29)
also confirms 3PTB pose 5 → 1 through the browser and both overlay controls.

The same 3PTB result, in archive `952a0f6b8a01c871a14014a4dd03fb1886340e2224f013547341beb3cde39285`,
was evaluated against its nine deposited BEN heavy atoms. The ordered IDs,
names, elements and group names agreed with the verified carrier selection.
Positional RMSD in the original receptor frame was **1.93370 Å** for rank 1
and **0.22835 Å** for rank 2. Both are within the registered 2 Å cutoff.
The three remaining poses exceeded the cutoff. This evaluates the existing
known-site 3PTB run. The comparison made zero new searches. The detached
evaluation report SHA-256 is
`b73e92f8b6a638ea56bed060537f6775701fabdd27de273794e7e2915cb34cb6`.

The checks used the editable MolSysMT checkout based on `a8bf1f17`,
MolSysViewer `825f125b` and PyUnitWizard `e26492d6` with Pint nm/ps. They ran
serially on one logical CPU with one native worker and a monitored 13 GiB
memory reserve. The relocated inputs, logs and evaluation are retained under
`.molsyssuite/bindingmt-core-review.CnbNxq/`. Hosted CI is deferred.

#### Private wheel receiving for the Core checkpoint

An isolated Linux/Python 3.14.10 check built and installed
`bindingmt-0.2.0+45.ga7ddbb3f-py3-none-any.whl` from `a7ddbb3f`.
SHA-256 `d539b562a0d8b841f6cf9bb1f887e5069562f2cfef0e0cc8f0090dcfccb9473e`.
All 97 runtime files were checked against the source and installed wheel,
including the generated version and the BindingMT add-on entry point.
The pinned composition used MolSysMT `b8208fe8`, MolSysViewer `d9f5c1fe`,
PyUnitWizard `e26492d6`, ArgDigest `81f1c55e`, DepDigest `5ef6b22c` and
SMonitor `39b93d4d`. Both input archive hashes stayed unchanged.

The installed add-on reopened and selected all ten bound poses across 3PTB
and the two named 5X72 entries. Mapped coordinates and complete result records
agreed with the archive. The nine-atom positional RMSD report agreed with the
editable calculation and updated the BindingMT evaluator stamp. Its SHA-256
is `a1725bb0c03683d129c44201014c0113e12a1e8a9a2500a9b0e136ae35d4f4a4`.
The earlier editable prefix still had older distribution metadata. The
installed retry used only the new private artifact. Missing optional sibling
Viewer add-ons were logged and did not prevent the BindingMT entry point.
The wheel and readback are under `private-wheel/` and `installed-reopen/`
in the same review directory. The artifact is for development qualification.

Pytest Receptor and JUnit agree on **403 passed** across 13 installed test
modules with the exact wheel and staged test support. The selected modules
cover API and dependency contracts, the Vina backend, native preparation
and traceability, saved 3PTB recovery, domain derivation, evaluation, audit,
score semantics, H5BDM and Viewer binding. One existing native multi-case
181L/1IEP/displaced search test was deliberately outside the selection. The
Vina overlay used the original native binary with SHA-256
`d911feae47031bb4ea148ea6bdc74f24117449af25db49f4c8768e7b79673143`.
The cell ran in 77.9 s with one logical CPU, one native worker, 509 MiB peak
RSS and a 13 GiB host reserve. The [full Linux gate](RELEASE_MILESTONES.md#full-linux-qualification-of-the-030-source-candidate)
later passed on selected source `f7e6df6b`.
Earlier raw attempts record missing Vina in the editable prefix and, after
adding the overlay, 402 passes and a metadata guard failure for the stale
editable distribution. The installed run passed that guard with `h5py` in
the exact wheel metadata. `core-installed-suite.identity.json` binds the
wheel, providers and selected modules. The independent JUnit is
`core-installed-suite.junit.xml`, SHA-256
`477ac60dc7d4b8e43aabac77b1f887f5e55eebd0bc1e9df75eae78c9ceab2814`.
