---
summary: Select molecular states and record preparation decisions for docking
issue: uibcdf/bindingmt#4
status: partial
opened: 2026-09-22
closed:
verification: measured
area: [preparation, provenance]
guard: tests/test_redocking.py::test_direct_molsysmt_input_reaches_vina
normative:
blocked_by: []
supersedes: []
---

# Select molecular states and record preparation decisions for docking

**Reported:** 2026-09-22, from the MolSysMT–BindingMT Vina preparation and conversion review.
**Status:** Partial; BindingMT Core MVP work.

## Pause before the transfer searches on 1 January 2027

The [checkpoint](../checkpoints/2027-01-01_water_transfer.md) preserves the broader
7U2Z region, native 1IEP receptor and complete registered search policy.
The first 1IEP registration attempt stopped at the SDF property
storage decision. BindingMT owns the explicit structural conversion
and ligand atom-map review before resuming. The parked evaluator
and driver remain drafts. No new search outcome belongs to this checkpoint.

## Receptor regions on 1 January 2027

[BindingMT #2](https://git.uibcdf.org/MolI/bindingmt/issues/2)
registered region definitions for two receptors before sampling.
The [results](../validation/data/pocket_water_2027-01-01/README.md) document both
filtering the old 7U2Z runs and new searches in a smaller box.
Both selected the same oxygen. H/556 lay outside the region,
and the new fixed-water treatment recovered zero ligands.
In 1IEP, the probe matched a deposited oxygen within 0.406 Å.
The next registration needs broader receptor-defined pocket
coverage and a second matched ligand comparison.

## Single-water controls on 31 December 2026

[BindingMT #2](https://git.uibcdf.org/MolI/bindingmt/issues/2)
owns the [paired protocol](../validation/data/water_methods_2026-12-31/README.md)
and [worked example](../../examples/binding_cases/water_recovery.md).
The same 7U2Z dry searches were paired with one explicitly modeled
observed oxygen or one complete Vina probe pose. The probe matched
H/533 far from the ligand. H/556 recovered L7C in all three searches.
Mixed residue hierarchies with missing group IDs now give a preparation
argument error. The next decision is how to restrict a probe prospectively
using receptor information. Preserve this unrestricted control.

## Independent dry states on 31 December 2026

[BindingMT #130](https://git.uibcdf.org/MolI/bindingmt/issues/130)
uses [six checked ligand hypotheses and three dry receptors](../validation/data/independent_panel_2026-12-31/README.md#states).
The source conflicts for 62W and FNU remain on the deposited pathway.
Independent models retain named heavy-atom correspondence and pass both
canonical descriptors, stereo, fixed H and writer checks. Two assembly
partners enter the pocket. The next preparation decision under
[BindingMT #2](https://git.uibcdf.org/MolI/bindingmt/issues/2)
is how to address the three interrupted chains and the retained-water
inventories for a separate paired comparison. Preserve the dry
registration, all refusals and the original CCD evidence.

## Fixed waters in rigid receptors

28 December 2026 · [BindingMT #2](https://git.uibcdf.org/MolI/bindingmt/issues/2)
· [Worked example](../../examples/binding_cases/fixed_waters.md)
· [Checks and replay](../validation/data/fixed_waters_2026-12-28/README.md)

`prepare_receptor(fixed_waters=...)` now accepts an explicit water
selection on the same modeled structure as the receptor. MolSysMT
recognizes the complete neutral molecules before extraction. BindingMT
requires a separate base selection, retains each O and both H as rigid
atoms, and checks the projected AutoDock types and correspondence.
An omitted option preserves previous calls. See the [regression](../../tests/test_fixed_waters.py)
for preassigned and explicitly requested preparation stages.

Vina now copies both preparation metadata records. A caller edit after
`dock` previously changed the live result. The regression checks
that the live result, the saved result and the separate score of the
input retain their own preparation evidence. The test uses synthetic
molecules. [BindingMT #100](https://git.uibcdf.org/MolI/bindingmt/issues/100)
supplies the real export and negative controls. The 320 focused tests
passed locally. No full suite, installed or hosted qualification ran.

### Comparing captured results on 28 December 2026

[`compare_fixed_water_docking`](../../examples/binding_cases/compare_fixed_waters.md)
now checks two native results after reopening. MolSysMT reads the
captured receptor and measures displacement. BindingMT checks matching
conditions and the preparation maps, then reports site changes and
the two native scores. The [comparison checks and replay](../validation/water_docking.md#what-the-comparison-checks)
include the 7U2Z receptor inputs and 674 passing focused tests.

The [1UW6 check](../validation/water_docking.md#external-1uw6-check)
uses Vina directly. Keep the upstream AD4 workflow distinct from
fixed waters. [MolSysMT #807](https://git.uibcdf.org/MolI/molsysmt/issues/807)
tracks the observed PDBQT refusal of generated W sites. Maintain the
native ligand axis for RMSD. General cofactor, protonation and mobile
water treatment remain open. Full, installed and remote checks are pending.

### External maps and a mobile water probe on 28 December 2026

[`validate_autodock4_maps`](../../examples/binding_cases/autodock4_maps.md)
checks coverage, headers, sample counts and optional digests. All 18
example maps and the receptor matched. The [isolated replay](../validation/data/autodock4_maps_2026-12-28/README.md)
reproduced the standalone hydrated poses. A separate [water probe](../../examples/binding_cases/water_probe.md)
with ordinary Vina returned 11 poses. MolSysMT grouped their oxygens
into six centers. Two appeared with every seed. The regression selection
passed 453 tests. No site selection or AD4 search was added to `dock`.

### Reopening probes and checking the dry control on 28 December 2026

[`summarize_water_probes`](../../examples/binding_cases/water_probe_sites.md)
checks native captures, settings, identities and the MolSysMT export
and pose maps. It keeps every member and counts seeds separately.
The [two populations](../validation/data/water_probes_2026-12-28/README.md)
have six and 22 centers. Three expanded sites are on the submitted box
faces. Both budgets were compared with and without the boundary.
The 484-test regression selection and the overlapping 91-test replay
passed. The external dry control retains H serial 14. Its two poses
require the written atom order. MolSysMT supplies the physical tree.

Next separate pose cap and search effort. Evaluate new pockets without
tuning on their references. BindingMT owns the ligand recovery comparison
against deposited NCT in 1UW6.
Use [the comparison plan](../validation/water_docking.md#comparing-the-approaches)
for rotatable waters and pose-dependent placement.

### Independent reception of raw hydrated poses on 28 December 2026

[MolSysMT #807](https://git.uibcdf.org/MolI/molsysmt/issues/807)
delivered `read_hydrated_poses`. [The independent check](../validation/data/water_probes_2026-12-28/README.md#receiving-the-hydrated-reader)
with isolated provider `1e838a157` reproduced both AD4 outputs and
separated W serials 13 and 15. The two top heavy-atom poses differ by
0.161 Å. A separate 91-test selection passed.
Site decisions, native AD4 integration and full, installed and remote
checks remain open.

### Paired recovery against deposited nicotine on 28 December 2026

[The 1UW6 map](../validation/data/nct_2026-12-28/README.md#which-atoms-count)
uses MolSysMT to compare the 12 heavy atoms across two distinct
protonation declarations. All 23 physical poses were measured against
the same deposited axis. [`compare_redocking`](../../examples/binding_cases/paired_redocking.md)
checks complete pairs, exact reference snapshots, measured populations
and matched seeds. The single-cohort summary keeps its existing policy.
At effort one, each protocol recovered a different seed. At effort
eight, both recovered only seed 124. All four hits were second.
The 752-test selection passed locally. BindingMT retains the
[raw evidence](../validation/data/nct_2026-12-28/README.md#replay-on-ixtlilton).
The experiment cannot support automatic water selection.

### Ranking on the same returned poses on 28 December 2026

[`evaluate_reranking`](../../examples/binding_cases/reranking.md)
accepts a complete alternative order for each original evaluation.
It checks pose IDs and measured coordinate digests, then reports
top-N gains and losses and changes in first-pose RMSD. BindingMT
owns the ranking question. MolSysMT reads generated sites and
projects the physical coordinates onto the prepared template.

The [fixed scoring check](../validation/data/nct_2026-12-28/ranking.md)
used BindingMT `f76d21fc`, MolSysMT `1e838a15` and Vina 1.2.7.
Vina and Vinardo `lig_inter` independently gave the same seven
reversals, four top-one gains and three worse misses. All 46
captures passed the offline audit and 937 focused tests passed.
No full-suite, installed or hosted validation for this change.

### AD4 searches through the Vina adapter on 29 December 2026

[`VinaBackend.from_autodock4_maps`](../../examples/binding_cases/ad4_docking.md)
enables docking with verified external grids, an explicit box and
prepared PDBQT. It preserves physical and generated W axes using
MolSysMT. The default backend continues to reject unconfigured AD4.
The [exact tree, captures and replay](../validation/data/ad4_adapter_2026-12-29/README.md)
match the two independent seed-123 outputs byte for byte. All 1,037
focused tests passed with two existing attribute warnings. The older
editable provider lacks the W reader. Full, installed and remote checks
remain pending.

### Generated site outcomes on 29 December 2026

The [classification operation](../../examples/binding_cases/water_sites.md)
rechecks the captured ligand and raw models through MolSysMT. BindingMT
refuses recognized receptor waters and runs the reviewed upstream
processor once per pose. The [source and replay](../validation/data/water_sites_2026-12-29/README.md)
account for four decisions in 1UW6 and show how name-based overlap
checks skip WAT. The original scored bytes matched. All 1,065 focused
tests passed with two existing warnings. The [provider records](recorda_review.md)
cover the two projections independently of the final interpretation.

### Independent 1IEP comparison on 31 December 2026

The [transfer protocol](../validation/water_docking.md#independent-pocket-protocol)
was registered before the six searches on 29 December. The
[1IEP report](../validation/data/iep_transfer_2026-12-29/README.md)
and [saved evaluation recipe](../../examples/binding_cases/evaluate_water_sites.md)
complete the eighth [practical water objective](../checkpoints/2026-12-28_progress.md#water-docking).
Both arms recovered all three first poses at 2 Å. The hydrated searches
took 2.27 times the dry elapsed time and W21 matched HOH A/75 in each
first pose. There were 30 unmatched retained sites across five poses.
All 1,141 focused tests passed with two existing attribute warnings.

### Independent geometry check on 31 December 2026

The [geometry screen](../../examples/binding_cases/screen_water_sites.md)
uses MolSysMT selections, distances and contacts without changing
the audited result or classification. Across [seven saved models](../validation/data/water_screen_2026-12-31/README.md)
from 1UW6 and 1IEP it flagged 13 receptor overlaps and five ligand
overlaps. Eight unconflicted rows met the two-sided N/O criterion.
None of the three W21 matches did. All 703 focused tests passed.

**BindingMT next** compare saved classifications, geometry and optional
reference matches across seeds with consistent result and site identity.
Start with the two pockets, one without observed matches assessed.
Report ligand recovery separately. Automatic water selection remains open.
Full, installed and hosted validation remain pending.

## Installed public nine-atom evaluation delivered — 2026-11-03

[The registered evaluation](../validation/installed_3ptb_evaluation.md) completes
seven exact cells in normal and pm/fs kernels, preserving all 5+4 full original
poses. Provider selection/getters/extraction verify the declared nine-atom axis;
fresh public coordinate-only BindingMT records avoid private metadata slicing
and fabricated verified maps. Public evaluation/summary use MolSysMT RMSD and
the registered <=2 Å positional criterion, without fit/symmetry or reranking.
Full-population mismatch refuses before geometry. Native first/closest is about
1.934/0.228 Å, displaced 65.312/62.074 Å; this is retrospective one-hypothesis
evidence, not a general model, affinity or dataset claim.

Nine distinct poses produce eighteen measurements across policies; both kernels
close with no scientific preparation/engine/viewer attempts. Original payloads,
raw files and thirteen-atom records remain verified. Final offline tests pass
131 cases, zero skips, with two engine-entry tests deselected; earlier guarded
software selection failures remain separate. No missing molecular tool/runtime
API is needed. The bounded installed workflow is delivered, while this broader
source/replay issue remains partial. Next actual public dependency/candidate
readiness stays #30/#47; visual C4/C6 remains deferred.

## Installed two-search execution/inspection delivered — 2026-11-03

[The registered execution walkthrough](../validation/installed_3ptb_execution.md)
completes six exact outer cells, one unchanged nine-cell preparation and two
unchanged eight-cell saved inspections outside source. Native/displaced are
attempted once each and return 5+4 full thirteen-atom poses. Actual input hashes,
submitted boxes and resolved calls are retained. Both audits/captures, refusal
controls, unit-policy reading and detached roundtrip pass. All original
consumer/molecular/native payloads verify before/after, the kernel closes and
144 existing installed audit/schema guards pass, zero skips.

Startup/tooling stops remain separately recorded before any scientific attempt;
the frozen workflow code, chemistry and two-case denominator stay unchanged.
There is no retry, standalone score, RMSD or viewer call. Original scientific
populations are preserved; the new workflow source is distinct from archive
producers. This broader issue and #33 stay partial. Next declare and qualify
the public nine-observed-heavy-atom evaluation route before RMSD, keeping
molecular operations in MolSysMT and preserving the original full poses.

## Installed preparation and protocol admission delivered — 2026-11-03

[The public-API guide/notebook](../validation/installed_3ptb_preparation.md)
completes nine exact source cells in normal and pm/fs kernels outside source.
The original public source and declaration identities, explicit state/template
maps, fixed-state H and named charge/type choices recreate the admitted
2,011/13-atom inputs (+6/+1 e projected). Original prepared-value controls match;
both current PDBQT files are identical between policies. An invalid map refuses.
The unchanged consumer/molecular archives are checked before/after, both kernels
close and 64 existing installed backend/assessment guards pass without skips.
Initial generation/client assertion failures and corrections remain recorded
separately; no chemistry or tolerance is changed to obtain a pass.

All molecular operations use MolSysMT. No new runtime/API, native snapshot or
engine/evaluation/viewer action is added. The final Markdown proposes a separate
native/displaced two-search demonstration, which must be registered before
execution; reference/pose atom populations still need an explicit evaluation
decision. This broader issue and #33 remain partial. #52/#60 visual acceptance
and #30/#47 public delivery retain their distinct owners.

## Installed saved-result inspection delivered — 2026-11-03

[The maintained guide/notebook](../validation/installed_result_inspection.md)
delivers the accepted installed-user record slice. Both eight-cell kernel
profiles pass: original five-pose 3PTB evidence and an explicitly derived
missing-capture control. Source-free public APIs preserve original versus reader
identity, pose/score/unit meaning, detached reading and roundtrip; unsupported
schema and changed-capture controls refuse. All 63 installed consumer files and
loaded origins remain verified, all task kernels close, and 144 existing audit/
schema guards pass. No runtime/provider/recipe change or new scientific calculation
occurs; the original private archive and all historical evidence are preserved.

The [workflow review](../human_workflow_review.md) now tracks delivery and the
remaining preparation-to-execution walkthrough. This broader issue remains
partial for prepared-source/replay contexts; no molecular snapshot or general
archive is introduced. MolSysMT retains molecular operations/persistence, and
visual/public-delivery decisions retain their separate owners.

## Installed human workflow review — 2026-11-03

The [source/workflow review](../human_workflow_review.md) distinguishes existing
public result/preparation/execution APIs from the existing case-specific developer tools.
The executed addon notebook correctly verifies its qualification profile, but
depends on a data harness and `devtools`; it is not an installed-user walkthrough.
Do not promote the specific 3PTB prescription or its 24-row registration into
hidden preparation defaults, and do not equate an internal record audit with
the forensic tool's external case authentication.

The next bounded slice is a separate public-API saved-result inspection notebook,
running outside source with explicit caller data/identity, detached result,
declared score meaning/units, captured-input checks and a refusal control. It
performs no molecular restoration or new scientific computation. Acceptance is
specified in the review; implementation/execution is still next work. Broader
prepared-source/replay persistence stays partial. MolSysMT #256 remains the
post-1.0 mechanics-persistence owner, not a requirement for this record workflow.

## Prepared recovery consistency — 2026-10-29

[The #57 recovery correction](../validation/prepared_recovery.md) binds supplied
object declarations and available Vina input bytes before a saved result attaches
its problem. It prevents changed state/charge/type/torsion declarations and
coordinate changes at submitted precision, including substitution by backend text.
Public MolSysMT performs molecular export; no parser or snapshot is implemented.
Original-file identity, missing legacy evidence and full native persistence retain
their explicit limits. This broader #4 source-bundle workflow remains partial.

## Preparation/profile checkpoint — 2026-10-29

[The declared profile](../validation/preparation_profile.md) records the supported
one-state rigid-protein/small-molecule route and its linked source-bundle boundary.
A separately registered ordinary-installed admission of the unchanged 3PTB
hypothesis passes under two unit policies: both actual export/readback chains,
complete named fields, conserved charges and native input parsing, with no energy,
searches or generated poses. All 44 frozen source/evidence/authority files retain
their hashes. Original historical experiments are not relabelled.

#5's original placeholder defect is resolved; its remaining scientific model/
scoring acceptance is explicitly retained in #33. #33 remains partial for that
question and remaining input/reader profiles; #4 remains partial for general
prepared-source/replay persistence. Native prepared inputs retain honest absent
file fingerprints, with source binding established by the case bundle. No new
molecular operation or snapshot is implemented downstream. BMT-043 records the
bounded decision; visible C4/C6 remains deferred.

## Current acceptance audit — 2026-10-28

The [Core MVP audit](../validation/core_mvp_audit_2026-10-28.md) verifies declared state IDs, selected frames/axes,
named preparation, captured input hashes, backend defaults and per-score context
in the preserved 3PTB evidence bundle. Current implementation is `c9c8196`;
the original human result retains producer `1decee5` and its original provider.
Six ordinary-installed saved/roundtrip/domain/state controls pass without
repeating searches. Original errors and source identities remain intact.

This issue stays partial for supported provenance across arbitrary prepared
inputs and replay contexts. A standalone prepared-result JSON has absent original
source-file fingerprints; its qualification/admission sidecars supply that binding.
Do not infer pH, experimental state or a general native snapshot from state labels.
The confirmed selection-domain recipe gap is separately owned by #55. Full Core
acceptance and deferred visible evidence remain separate.

## What

Make the chosen ligand and receptor states and preparation decisions explicit in a docking run.

## How

Record ligand chemical state and conformer, receptor state, pH and residue variants, retained waters/cofactors, the named charge and atom-typing schemes, hydrogen projection, active torsions, and any transformation parameters; associate each result with those inputs.

## Why

The Core MVP requires prepared states and backend representations to be traceable to source systems.

## What is measured and what is assumed

**Inspected:** Inspected devguide/MVP.md and current preparation/result model. No end-to-end provenance audit was run.
**Assumed:** The proposed contract is useful for the stated consumer; quantitative impact and complete chemical coverage need representative validation.

## What was refuted

Implicit selection from a current coordinate frame was rejected because the same source can have several valid experimental states.

## Scope and exclusions

Selection and provenance for the initial protein–small-molecule workflow; chemical-state enumeration and receptor repair remain MolSysMT capabilities.

## Acceptance criteria

- A run can identify the selected source states, structure indices, named charge and atom-typing methods, hydrogen and torsion policies, preparation choices, and backend artifacts.
- Ambiguous state selection fails or requires an explicit documented policy; redocking tests verify traceability.

## Dependencies and risks

Related tracked work: uibcdf/bindingmt#3
Cross-component implementation links: uibcdf/molsysmt#217, uibcdf/molsysmt#218, uibcdf/molsysmt#220, uibcdf/molsysmt#221, uibcdf/molsysmt#222, uibcdf/molsysmt#223, uibcdf/molsysmt#229, uibcdf/molsysmt#230.
New functionality requires tests of scientific semantics and documentation appropriate to its public surface.

## 2026-09-22 progress

DockingProblem now records source form, atom selection and indices, chosen
structure and chemical-state identifiers, conversion report, and file content
fingerprint. Vina preparation records source charge availability, temporary
typing, retained atoms, omitted hydrogens, the polar-hydrogen policy, and the
rigid torsion policy. The backend now records SHA-256 digests of the exact
receptor and partner PDBQT bytes submitted to Vina. The chosen protocol and
preparation assessments remain in result provenance.

The proposal stays open. Named validated charge and atom-typing methods,
protonation and pH choices, residue variants, and explicit water/cofactor
decisions require provider capabilities or a documented preparation workflow.
An artifact digest proves which bytes were used when retained elsewhere; it
does not by itself preserve the generated PDBQT for later reconstruction.

## 2026-09-26 progress

`VinaProtocol(capture_backend_inputs=True)` now retains the exact receptor and
ligand PDBQT bytes in result provenance, alongside their SHA-256 digests. Vina
reads staged snapshots of file inputs to make the captured bytes the submitted
ones. The file-backed 181L manifest enables capture; replay checks each saved
payload against its digest before running and compares the new run's payloads
with the saved ones. Capture is opt-in because receptor PDBQT can make result
manifests large. These records strengthen backend-input auditability but do not
establish chemical validity or replace the remaining state and preparation
decisions in this proposal.

The 181L case was recorded and replayed in separate commands. The manifest was
197,158 bytes, retaining 103,120 receptor PDBQT bytes and 503 ligand PDBQT
bytes. Both recorded and replayed payloads matched, and the replay comparison
remained within tolerance. A deliberately changed ligand payload failed digest
validation before a docking rerun in the regression test.

## 2026-09-26 redocking state-selection correction

`DockingProblem.for_redocking()` no longer silently chooses structure 0 for a
multi-structure MolSysMT source. It requires `structure_index` in that case and
uses the chosen structure for receptor and ligand extraction and the search box.
A two-structure regression test gives the second structure a different position
and chemical-state ID, then checks the selected coordinates, box containment,
recorded state, and reconstruction. Single-structure input still selects index
0 by default. This resolves the ambiguity within BindingMT; the broader issue
remains partial until validated preparation methods and their decisions can be
recorded through the provider workflow.

## 2026-10-03 explicit chemical-template consumer qualification

The [consumer record](../validation/chemical_template_consumption.md), executed
notebook and raw indexed reports qualify public MolSysMT assessment/application
from exact source `c19a47ada0`. The existing `prepare_ligand` boundary consumes the
returned native system. Original 181L BNZ accepts a declared heavy-only template;
permuted 5X72 P59/P69 absent-field controls preserve both poses, IDs and chosen
state while receiving the expected R/S assignments. Original native SDF versus
adapter-template aromatic encodings remain unassessed; no normalization is added.

Fourteen focused consumer cases protect conflicts, absent edges, exhaustive H
mapping, matching explicit fields, unselected state preservation and non-default
units. A real Vina test retains default provisional rejection and saved-result
assessment after explicit exploratory opt-in. Reports remain separate workflow
records because MolSysMT #298 has no native report attachment. Charge/type
qualification and general preparation remain open; this issue stays partial.

The full source-qualified gate passes 538 tests without skips in 108.31 s on
Python 3.14.7, using an isolated MolSysMT archive and the existing CI viewer pin.
The executed notebook asserts the requested Conda interpreter. The initial live
viewer profile exposed an in-progress explicit frame-pairing requirement under
molsysviewer#151; its checkout is preserved and the separate consumer migration
is retained in the validation record. Ruff, indexes and diff checks pass.

## 2026-10-03 public preparation assessment

`bindingmt.assess_preparation` now exposes the existing provisional preparation
classification before engine execution. Vina consumes the public operation and
retains its bounded, detached `assessment_report` with stable reason codes and
declared charge/type sources, preserving the existing provenance fields and
default rejection policy. External PDBQT representations stay unassessed;
explicit zero charges alone do not imply placeholders. No molecular operations
or provider chemistry checks are duplicated.

The [contract](../validation/preparation_assessment.md) and executed notebook
document the public boundary. Thirty focused cases pass; the full source-qualified
gate passes 564 tests without skips in 100.53 s on Python 3.14.7 using unchanged
CI provider pins. Fresh-process absence of engine/viewer, malformed declarations,
detachment, real Vina persistence and template-transfer safeguards are covered.
This issue remains partial: public inspection does not deliver validated chemical
parameterization or scoring compatibility.

## 2026-10-04 explicit fixed-state H/charge stages

The [bounded consumer contract](../validation/ligand_preparation_stages.md),
tracked by bindingmt#41, adds opt-in provider option mappings to existing public
`prepare_ligand`. MolSysMT H addition precedes named charges, defaults to strict
attribute preservation and retains original reports/credit and composed input,
expanded, prepared and written correspondence. Generated H has no original input
index; no local chemistry or geometry algorithm is introduced.

The supported methanol control preserves original identity/coordinates, adds four
H, retains the polar H and conserves 0 e in the existing charge projection.
Idempotence, explicit attribute loss, non-default units, unchanged provider errors,
result persistence and the default provisional typing gate are guarded. The full
source-qualified suite passes 887 tests without skips on Python 3.14.7/Vina 1.2.7.
Original 181L BNZ remains a negative control pending MolSysMT #314 bond aromaticity;
the notebook retains the rejection and unchanged pose. #41 and this owning issue
remain partial. Published source pins are unchanged and sibling work is preserved.

## 2026-10-06 explicit real receptor hypothesis

The [181L workflow](../validation/181l_receptor_workflow.md) composes existing
public provider peptide templates, native OXT repair, fixed-state H, Gasteiger
charges and named AutoDock types. It explicitly declares HIE at original HIS31,
ammonium/carboxylate termini, no pH prediction, no retained waters/cofactors and
rigid BNZ. Source IDs and observed coordinates survive; generated OXT/H,
structural attribute loss, explicit generated-H naming and the charge/type
projection are retained with complete maps and original provider reports.

Six real Vina searches (three seeds, exhaustiveness 1/8) use default admission
and save exact backend inputs with the workflow decisions. Independent saved
result evaluation uses original BNZ source keys and a declared 2.5 angstrom
cutoff without alignment/symmetry correction. Five first poses and all six
returned pose sets satisfy that criterion; one top-1 failure is preserved.
This is one bounded hypothesis, not environmental protonation, water-policy,
affinity or general scientific validation. The issue remains partial, alongside
provider #223/#323 and installed/hosted qualification. Writer width defect #44
was discovered in this consumer workflow and has its own durable guard.

## Independent prospective state hypothesis — 2026-10-10

The [3PTB protocol](../validation/3ptb_prospective_protocol.md) declares
benzamidinium +1 separately from neutral CCD BEN, HID57/HIE40/HIE91,
charged termini, six deposited disulfides and excluded waters/calcium before
preparation or search. Public MolSysMT conversion/template assessment must admit
the original source and preserve every observed heavy coordinate. Fixed-state
H and named models require their original reports and full maps; no pH inference,
chemical overwrite, environmental refinement or implicit repair is authorized.
The sources and scientific prescription are recorded, while molecular admission
and all 24 searches remain unexecuted. #4 remains partial.


## 2026-10-10 executed 3PTB admission

3PTB admission executes the registered HID57/HIE40/HIE91, six CYX links, charged termini and benzamidinium +1 hypothesis through public MolSysMT tools. Fixed-state H requires explicitly reported occupancy/B-factor loss with original arrays retained. Source identities remain unchanged. No pH prediction, alternative state selection or environmental refinement is qualified.

The [executed admission](../validation/3ptb_admission.md), [notebook](../validation/3ptb_admission_2026-10-10.ipynb) and separate receipt retain measured scope. Owning issues remain partial/open.

## 2026-10-10 3PTB searches with the frozen state hypothesis

All [24 registered searches](../validation/3ptb_search.md) reuse admitted dry
HID57/HIE40/HIE91/CYX/charged-terminus receptor and benzamidinium +1 input bytes.
Separate reception measures all 167 saved poses under the original cutoff,
retaining original reporting failures. Native-box rank-1 recovery in both arms
is bounded evidence for this declared hypothesis, not experimental protonation,
model/valence certification, affinity or a state-selection rule. Calcium/waters
remain excluded; environmental H and other hypotheses are unassessed.
No preparation default changes and #4 remains partial/open.

## 2026-10-29 saved human-case recovery

[The #58 case-specific developer tool](../validation/saved_human_case_recovery.md)
verifies the existing qualification and all 16 retained members, then source,
admission, protocol, prepared declarations, captured bytes and saved-result links.
It recovers the five-pose record offline after relocation without molecular work,
new computation or a native problem attachment. Original producers and absent
source fingerprints remain unchanged. General molecular persistence remains
MolSysMT-owned (#256); broader source families and replay remain partial here.
