---
summary: Export prepared and mapped occurrences of one binding site for receptor pharmacophore screening.
issue: https://git.uibcdf.org/MolI/bindingmt/issues/103
status: partial
opened: 2026-11-30
closed:
verification: measured
area: [binding-site, interoperability, scientific-validation]
guard: tests/test_site_ensemble.py
normative: devguide/pending_proposals/export_binding_site_ensembles.md
blocked_by: [https://git.uibcdf.org/MolI/elastnetmt/issues/13]
supersedes: []
---

# BindingSite ensemble for receptor pharmacophore screening

## 181L handoff

[BindingMT #103](https://git.uibcdf.org/MolI/bindingmt/issues/103) owns the
site definitions and realized occurrences. The first export uses the
archived ElastNetMT 181L source, reference region and three retained ANM
proposals. The archival report and source ensemble are copied byte for byte.
Each exported occurrence retains the original and prepared region records,
archived structure position and ancestry, stable structure and chemical
model identities, and a checksummed native H5MSM file. The per-occurrence
preparation and Ackredit records travel with the receptor.
[ElastNetMT pilot](https://git.uibcdf.org/MolI/elastnetmt/src/commit/b61276ffaa2601f633024c8e9718cff8abf22666/devguide/anm_sampling_plan.md#181l-archive-site-projection-and-exclusion-pilot)
· [Execution receipt](../validation/data/site_ensemble_181l/receipt_2026-11-30.json).

MolSysMT extracted the protein from each archived frame, completed its one
missing terminal oxygen and applied the previously declared HIE,
ammonium and carboxylate hypothesis. It materialized the fixed-state H
inventory. Each of the four prepared receptors has 2,603 atoms and one
known chemical state. The original 1,289 receptor atoms retain their
exact coordinates. The composed map gives every generated atom an absent
observed source index. The original four region projections and the new
prepared projections select the same 35 observed heavy atoms in the same
order.

The shared coordinate frame keeps the archived 181L Cartesian axes.
The site-relative transform uses the uniform centroid of the 35 mapped
reference atoms as the common translation and retains their ordered
coordinates for verification. The reference geometry and transform are
bound to the reference occurrence. The declared site itself comes from
observed 181L benzene contacts. Retain benzene in the development-ligand
inventory for any downstream overlap audit.
[PharmacophoreMT #194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194).

| Archived frame | Role | Site positional RMSD to reference (Å) |
| --- | --- | ---: |
| 0 | Reference | 0 |
| 1 | Sampled | 0.34964 |
| 2 | Sampled | 0.20435 |
| 3 | Sampled | 0.24978 |

A fresh reader reopened all four relocated receptors, their chemical states,
mapping records and the common site transform. PharmacophoreMT
`e826e96447ec08d5f2157f4f67eeb6f4b1f5f90f` rebuilt 35 exclusions per
prepared receptor. All 140 sphere centers and radii matched the corresponding
archived queries through the explicit source map. The measured spread
describes those four aligned occurrences. Access remains unassessed on all
four. The molecular receiving supplies input and geometric controls for the
consumer. Compound screening and enrichment remain part of #194.

The relocated ZIP replay reproduced the same four RMSD values and maps.
The reader refused four controls covering an altered carrier, an exchanged
receptor, a mismatched chemical-state position and an omitted occurrence.
Seven focused projection and reporting tests passed. The original local
attempts and the PharmacophoreMT warning about optional `beartype` are
retained in the receipt. This increment carries local evidence with
remote CI skipped.

## Reproduce and resume

The [producer](../validation/data/site_ensemble_181l/export_181l.py) runs one
`prepare PILOT FRAME OUTPUT` cell per archived frame. Use
`assemble PILOT FRAMES OUTPUT` with those four ordered
`receptor-NNN` directories, and then
`verify PACKAGE MANIFEST_SHA256` from a separate process.
The producer requires the exact archived ElastNetMT pilot. The native reader
needs just the exported directory and its manifest digest. The
[PharmacophoreMT receiver](../validation/data/site_ensemble_181l/receive_pharmacophoremt.py)
also reads the original queries to verify their steric geometry on the
prepared output axes. The ZIP path, SHA-256, source and provider identities
are in the execution receipt.

## PharmacophoreMT occurrence receiving

PharmacophoreMT `7011064f2bb5df32a8d535b4d07a180cfc362ea7` accepted the
original 181L handoff by occurrence ID. All four carrier structure and
chemical-state indices are zero. The consumer reproduced 192 decisions and
used a simulated clock with native calls to verify retention of the last
match in each time-limited arm. Its receipt distinguishes the 16 and 60
attempts from the 80 and 36 later missing placements.
[Consumer replay and checkpoints](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/7011064f2bb5df32a8d535b4d07a180cfc362ea7/devguide/receptor_ensemble_screening.md#execution-with-separate-receptor-files--2026-11-30)
· [Consumer receipt](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/7011064f2bb5df32a8d535b4d07a180cfc362ea7/devguide/evidence/receptor_ensemble_l99a_occurrence_execution_20261130.json).

## Reusable export 0.1

`bindingmt.export_site_ensemble` and `bindingmt.read_site_ensemble` use a
new experimental manifest, with explicit `experimental=True` opt-in.
Provide a single BindingSite, a sequence of accepted occurrences with
stable distinct IDs, and the reference occurrence ID. Each occurrence
binds a prepared H5MSM file and its caller-declared SHA-256 to a complete,
nonempty resolved BindingSite region. The local structure and chemical
state come from the region and are checked against the file. The caller
supplies the prepared receptors and their common alignment.

```python
path = bmt.export_site_ensemble(
    output_directory,
    site=site,
    occurrences=[
        {
            "occurrence_id": prepared_occurrence_id,
            "receptor_h5msm": prepared_file,
            "receptor_sha256": prepared_sha256,
            "region": resolved_region,
            "metadata": {"attribution": preparation_attribution},
        },
    ],
    reference_occurrence_id=prepared_occurrence_id,
    site_to_receptor={
        "rotation": rotation,
        "translation": {"value": translation_nm, "unit": "nm"},
        "relative_landmarks": {"value": site_relative_points_nm, "unit": "nm"},
        "tolerance": {"value": 1e-13, "unit": "nm"},
    },
    experimental=True,
)
ensemble = bmt.read_site_ensemble(path, experimental=True)
reference = ensemble["occurrences"][ensemble["reference_occurrence_id"]]
```

The returned manifest lists ordered `members` with `id`, `directory` and
`sha256` fields for consumer binding. The occurrence records retain
`structure_index`, `chemical_state_index`, `ordered_site_atom_indices` and
`ordered_observed_source_atom_indices`. Their values belong to their own
carrier and source axes. Repeating a local index is supported. Occurrence
IDs are independent of directory names and of the reference's position.
An optional `provider_region={"path": path, "sha256": digest}` keeps the
original JSON bytes for a query previously bound to that region. Its
verified structure position is recorded as `archive_structure_index`.
Finite detached metadata can carry supplied attribution and provenance.

The exporter validates the posed reference landmarks in their supplied
order with the declared proper rotation and translation. See the
caller-supplied `tolerance` for the numerical scope. The reference check
assumes all input receptors already use the intended common frame.
H5MSM payloads are copied byte for byte. The writer validates the new
directory before publication, and the reader rechecks hashes, carrier
axes, site maps and coordinates after relocation. Use
`manifest_sha256` to bind the manifest to an external verification record.
The original pilot producer and its files retain their earlier schema.

The [reusable export witness](../validation/data/site_ensemble_181l/qualify_reusable_export.py)
repacks the original 181L receptors with the reference at position 1 and
matches consumer slots by occurrence ID before independently replaying
the archived benzene decisions. It preserves the originating receptor and
provider region hashes. The [local receipt](../validation/data/site_ensemble_181l/reusable_export_receipt_2026-11-30.json)
records the original and new artifact identities and the measured checks.

BindingMT re-opened the relocated archive with all four local frame and
state indices at zero. The reference was the second exported member.
PharmacophoreMT `7011064` bound its query slots by occurrence ID and
reproduced all 192 archived decisions. The archive and replay ledger
carry distinct manifest and cohort hashes for this new binding. The
focused exporter, existing BindingRequest and reporting selection passed
24 tests. It includes a single changed length-unit policy, duplicated and
missing IDs, incorrect reference placement, improper rotation, incompatible
state and changed-carrier refusals. The registered 0.4.0 runtime was also
reopened from its detached source and reproduced row 1 inputs in a dry
check. Remote CI remains skipped for this increment.

## Exact coordinate readback on 27 December

[PharmacophoreMT reported](https://git.uibcdf.org/MolI/bindingmt/issues/103)
that the original four-member export opened under nm and failed under
Å. BindingMT reproduced the failure with the original ZIP on source
`b8eb9fe5`, MolSysMT `942c8483` and PyUnitWizard `e26492d6` in
`MolI_dev@3.14` on Linux (Python 3.14.10). Picometers also failed.
The session conversion followed by conversion back to nm changed
the following numbers of scalar coordinates out of 105 per member.
The largest absolute discrepancy was 4.44 × 10⁻¹⁶ nm.

| Occurrence suffix | nm | Å | pm |
| --- | ---: | ---: | ---: |
| /0 | 0 | 0 | 1 |
| /1 | 0 | 8 | 3 |
| /2 | 0 | 10 | 3 |
| /3 | 0 | 6 | 3 |

Both export and readback now use the public
`system.structures.get_coordinates` operation on the ordered site
indices and the selected local structure. It returns native nm.
PyUnitWizard extracts the values in that same unit. All four records
matched exactly under all three policies and each caller retained
its settings. The original manifest, H5MSMs, schema and comparison
remain unchanged. The reference transform tolerance applies only to
landmark placement. A historical export containing rounded coordinates
that differ from its carrier still fails verification.

Run in [owned scratch](../local_development_resources.md) with
`TMPDIR` pointing there. This check uses the [retained ZIP](../shared_development_data.md#data-locations).

```python
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import bindingmt as bmt
from bindingmt import pyunitwizard as puw

data = Path("/fast_data_2/MolI/bindingmt/local_data")
archive = data / "site-ensemble-181l-0.1/bindingmt-181l-site-ensemble-0.1.zip"
assert sha256(archive.read_bytes()).hexdigest() == (
    "2456d893ee28d083ecd4f9c8959a23e11db3d113a0e4ab078b0f75cc9679795c"
)
digest = "cc7e82af3bbcb009f3c4ae837e899b5c7f3782e3c7928b19f285430863d8f571"
with TemporaryDirectory() as tmp:
    with ZipFile(archive) as bundle:
        bundle.extractall(tmp)
    manifest = Path(tmp) / "181l-site-ensemble-0.1/ensemble.json"
    results = []
    for length in ("nm", "angstrom", "pm"):
        with puw.context(standard_units=[length, "ps"]):
            policy = puw.configure.report()
            record = bmt.read_site_ensemble(
                manifest, manifest_sha256=digest, experimental=True
            )
            assert puw.configure.report() == policy
            assert len(record["members"]) == 4
            assert all(
                len(row["ordered_site_atom_indices"]) == 35
                for row in record["occurrences"].values()
            )
            results.append(record)
    assert results[0] == results[1] == results[2]
```

The two [cross-policy regressions](../../tests/test_site_ensemble.py)
failed before the change and passed afterward. With updated digests,
the reader still rejected a one-step floating-point change, reversed
atom indices and an invalid local state. The ensemble and reporting
selection passed 14 tests. Adding BindingRequest, site membership and
region tests exposed a missing optional `unyt` backend (169 passed,
one failed). All 170 passed with verified `unyt` 3.2.0, SymPy 1.14.0
and mpmath 1.3.0 from `source-candidate-3611a93c-20261226/inputs/`
on the test process path in scratch. No environment changes, full
suite, hosted workflow or new docking. The original consumer may
now repeat [its annotation](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194)
in its own units. Sampling and physical access remain open separately.

## Paired docking rehearsal for 0.5.0

BindingMT independently reopened the verified four-occurrence ZIP and sent
one seed-42 benzene search to Vina on each of two receptors. The saved pair
retains the occurrence identities, common box and every returned pose.
This rehearsal supplies input and archive evidence for the larger docking
comparison. The [registered 28-job comparison](../validation/data/site_ensemble_181l/docking_comparison_2026-12-03/README.md) defines
both development ligands, the two paired blocks and the cost criterion.
The completed study preserves 28 native searches and 70 poses. A detached
wheel independently recovered all inputs and nine saved geometry bindings.
[Paired docking receipt](../validation/data/site_ensemble_181l/docking_pair_2026-12-03/README.md).

## Accessibility qualification

PharmacophoreMT confirmed independent receiving of the exact experimental
0.1 ZIP. The consumer joined the four queries by `occurrence_id`, selected
the second member as reference by `reference_occurrence_id`, reproduced 192
decisions, and reproduced the partial results under a simulated deadline.
[Consumer receipt](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/227c90af4bfc208def3877740a6a294a86af34cf/devguide/evidence/receptor_ensemble_bindingmt_01_receiving_20261130.json).

The [manifest](../validation/data/site_ensemble_181l/expected_accessibility_2026-11-30.json)
gives the expected results by `occurrence_id`. The
[control ZIP](../validation/data/site_ensemble_181l/181l-accessibility-controls.zip)
contains the original manifest bytes, mapped observed H5MSM carriers,
deposition maps, TopoMT observations and independent synthetic certificates.
Both crystal carriers preserve all 35 observed site atoms. The original
crystal alternate locations are fixed to chain A, location A. The 151
common core Cα atoms define the fit to 181L. The observed 181L benzene
centroid anchors the topography. The original 35-atom site centroid and
transform still define placement in the 0.1 ensemble.

| Occurrence | Expected result |
| --- | --- |
| `181l-accessibility/4W52/A/0` | Closed crystal conformation. The mapped DFND component has zero exterior links at 0.14 and 0.10 nm. Physical access is unresolved. |
| `181l-accessibility/4W59/A/0` | Open crystal conformation. The mapped DFND component has one exterior link at each probe. Physical access is unresolved. |
| `181l-accessibility/4W52/A/0/missing-member` | Complete projection refuses one intentionally absent correspondence. Partial projection retains 34 atoms. |
| `topomt/closed_shell/origin` | A wall-coverage certificate proves the free origin is enclosed at 0.14 nm. |
| `topomt/shell_with_opening/origin` | A ray certificate connects the free origin to the exterior at 0.14 nm. |

The pinned fixed-state preparation trial refuses explicit bond-order
conflicts on the crystal controls. Retain these carriers for geometry and
preflight only. A scientific comparison using prepared crystal queries
requires a provider-reviewed chemical preparation and an observed-to-prepared
map. Keep the physical status of the crystal paths unresolved until the
provider supplies a certificate for the chosen observed or prepared input.
The five controls contain no held-out compound outcomes.
[ElastNetMT #13](https://git.uibcdf.org/MolI/elastnetmt/issues/13) ·
[TopoMT #154](https://git.uibcdf.org/MolI/topomt/issues/154) ·
[PharmacophoreMT #194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194).

Build the controls with
[`accessibility_controls.py`](../validation/data/site_ensemble_181l/accessibility_controls.py)
using `build CRYSTALS PILOT TOPOMT_ARCHIVE OUTPUT`. Supply the pinned
ElastNetMT [calibration script](https://git.uibcdf.org/MolI/elastnetmt/src/commit/3198456551b9c4ac5c7a4e363a35861ae06e1d3e/examples/cavity_calibration_181l.py)
and example checkout on `PYTHONPATH`, the verified 0.1 ensemble directory,
and the three mmCIFs declared in the manifest. Use the TopoMT source archive
at the manifest revision on `PYTHONPATH` and as `TOPOMT_ARCHIVE`. On a separate
process use `verify EXTRACTED_DIRECTORY MANIFEST_SHA256` with BindingMT and
MolSysMT. This receiving command does not run topography or chemistry.
The [execution receipt](../validation/data/site_ensemble_181l/accessibility_receipt_2026-11-30.json)
records exact artifact identities, local outcomes and surviving limits.

### Consumer confirmation and prepared crystal delivery

PharmacophoreMT independently received all five accessibility controls by
`occurrence_id` with reverse manifest traversal. Exchanging the crystal
observations failed the consumer comparison. BindingMT confirmed that the
consumer receipt binds the same ZIP, manifest, reference occurrence and site
definition. [PharmacophoreMT receiving](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/9a5a8b856810012e589d54f73e03b9d957fc291e/devguide/receptor_ensemble_screening.md#bindingmt-accessibility-controls--2026-11-30).

[MolSysMT #702](https://git.uibcdf.org/MolI/molsysmt/issues/702) owns the
preparation review. A focused assessment from the frozen H5MSM files found
22 explicit bond-order conflicts in 4W52 and 26 in 4W59. Every conflict
affects a paired CZ–NH1 or CZ–NH2 assignment in an observed arginine.
For example, A:ARG8 has orders 1 and 2 in both observed carriers while the
template declares 2 and 1. Both observed orders survive heavy-atom repair
and aromatic normalization. The refusal prompted owner review. The later
prepared and consumer receipts resolve that dependency for both crystal
occurrences. [Assessment receipt](../validation/data/site_ensemble_181l/crystal_preparation_handoff_2026-11-30.json).

Receive the owner-approved files into a new manifest revision that cites
the frozen observed manifest SHA-256. For each existing crystal ID, attach
the prepared H5MSM digest, local structure and chemical-state indices,
declared chemical model, preparation provenance and bidirectional
observed-to-prepared atom map. Identify generated atoms and the ordered 35
prepared site indices explicitly. Verify the map against the observed
carrier SHA-256 and compare retained atom identities and coordinates using
the provenance for any declared changes. Reopen the prepared files after
relocation and require a PharmacophoreMT read by the existing occurrence IDs
before admitting the prepared crystal queries to the cohort comparison.
The observed DFND and physical-access values retain their original input
scope. Physical access remains unresolved on both crystals.

### Prepared crystal manifests — 2026-12-01

The prepared revision binds the original observed manifest SHA-256 and
keeps all five occurrence IDs. For 4W52 and 4W59 it links a prepared
H5MSM 1.0, its local structure and chemical-state indices, the declared
chemical model, the preparation record and the bidirectional atom map.
The archive contains both manifests and the files needed to verify them after
relocation. [Prepared manifest](../validation/data/site_ensemble_181l/prepared_accessibility_2026-12-01.json) ·
[Prepared ZIP](../validation/data/site_ensemble_181l/181l-accessibility-prepared.zip) ·
[Readback receipt](../validation/data/site_ensemble_181l/prepared_accessibility_receipt_2026-12-01.json).

MolSysMT used an exact peptide template with HIE histidines, an ammonium
N-terminus and a carboxylate C-terminus. It paired the template's two
terminal nitrogen assignments in 11 arginine groups of 4W52 and 13 of
4W59 with the observed CZ–NH1 and CZ–NH2 orders. Atom names, coordinates
and explicit order assignments were preserved at those sites. Native
heavy-atom repair and terminal completion generated 19 and 11 atoms,
respectively. RDKit placed 1,328 hydrogens in each fixed chemical state.

The relocated readback retained every observed atom and its coordinates
exactly and projected all 35 site atoms in their original order for each
prepared state. It rejected a carrier from the other crystal using the
recorded digest. Repair dropped the occupancy and B-factor columns on
the prepared carriers. These columns remain available in the frozen
observed files. Physical access remains unresolved for both crystal
occurrences. The prepared readback does not include a cohort screen.

### PharmacophoreMT receiving and paired comparison — 2026-12-01

PharmacophoreMT independently accepted the prepared 4W52 and 4W59 carriers
by occurrence ID. Both use local structure and chemical-state index 0.
The consumer recovered all 35 ordered site atoms and used them as centers
for 35 exclusions of radius 0.12 nm per query. The frozen comparison
combines those two queries and the four archived 181L occurrences. The
static arm chooses the same 181L reference by occurrence ID. Both arms
use the same positive aromatic site. BindingMT checked the prepared
archive and manifest hashes, the ordered query identities, the 12 frozen
query and region files, and the native decision archive.
[Consumer receiving](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/cf5379b2185e64f4ef438d8041501b2a5bba8147/devguide/receptor_ensemble_screening.md#prepared-crystals-and-development-ligand-review--2026-12-01) ·
[BindingMT receiving receipt](../validation/data/site_ensemble_181l/pharmacophoremt_comparison_receipt_2026-12-01.json).

The fixed-query comparison accounted for all 1,824 calls in each arm
across 19 compounds and 16 chemical series. Binary calls agreed for all
19 compounds. Each arm called all four assay binders and 14 of the 15
assay nondetections positive. Ensemble rankings had higher point estimates
for top-four enrichment and binder recovery at a matched false-positive
rate. Both paired 95% difference intervals include zero. The saved results
therefore describe this fixed aromatic-site hypothesis and compound set.
[Published comparison](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/a5ba9a86e7c1510d5df9ccaa24dbe8b0d7cb0930/devguide/receptor_ensemble_screening.md#paired-l99a-result--2026-12-01).

The later geometric confinement trial used the separate development
partition. It preserved all nine binder hits in each arm and reduced the
ensemble's positive calls on assay nondetections from six to five. A
confirmatory panel of independent chemical series remains with
[PharmacophoreMT #194](https://git.uibcdf.org/MolI/pharmacophoremt/issues/194).
BindingMT's prepared-carrier delivery and consumer readback are complete
for this six-receptor profile. Physical access remains unresolved on both
crystals. The broader sampling qualification remains tracked at
[ElastNetMT #13](https://git.uibcdf.org/MolI/elastnetmt/issues/13).
[Development trial](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/86fd594f8c1614dfda87d7f7b8c06229b7e97eb5/devguide/receptor_ensemble_screening.md#ligand-confinement-development-trial--2026-12-01).
