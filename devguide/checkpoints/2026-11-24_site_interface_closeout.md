# BindingSite and BindingInterface closeout — 2026-11-24

This checkpoint records the exact inputs, public consumer calls, their
observed outputs, and the shared and per-consumer dispositions for the
initial profiles. The two PeptideMT confirmations on 25 November complete
the remaining agreed receiving for the 0.2.0 source milestone. The
[candidate qualification](../releases/0.2.0_candidate.md#qualify-the-exact-source-after-plan-closeout)
follows on the selected source commit.
[BindingSite plan](../binding_site_implementation_plan.md#16-next-actionable-checkpoint)
· [BindingInterface plan](../binding_interface_implementation_plan.md#17-next-actionable-checkpoint)

## Current owner and consumer dispositions

This review follows BindingMT `1149a97203b3683104bd7d6e30b081c724b914a3`.
The Forgejo read covered the full comments on the owner handoffs and the six
historical comments in the recovered [MolSysSuite #126](https://git.uibcdf.org/MolI/MolSysSuite/issues/126)
thread for GitHub #195. Both plans retain their own acceptance decisions.

| Profile | Observed disposition and exercised scope | Next receiving action |
| --- | --- | --- |
| BindingSite T0/T1 | The exact mapped 2PK4 derivative passed production staging with all 84 direct member rows under both Pint policies. The crossed owner map refused before engine entry. [Exact staged receipt](2026-11-24_topomt_source_frame.md#production-mapped-receptor-admission) · [BindingMT source acceptance](https://git.uibcdf.org/MolI/bindingmt/issues/43#issuecomment-11555). | Retain the finite source scope in the shared closeout. |
| BindingSite H | BindingMT and PharmacophoreMT accepted the finite regional association. PharmacophoreMT independently exercised the saved H readback and overlay through the Python addon API. [Joint decision](https://git.uibcdf.org/MolI/bindingmt/issues/43#issuecomment-11437) · [Consumer evidence](../binding_site_pharmacophore_association.md#joint-case-h-acceptance-and-python-consumer-adoption). | Direct S1 import from the addon panel follows its later rollout. |
| BindingSite P | The [independent K/N receiving](../binding_site_owner_receiving.md#independent-receiving-of-the-peptidemt-kn-packages) reproduced both PeptideMT packages, with complete C15 in K and kernel-isolated N. [Joint pre-provider acceptance](https://git.uibcdf.org/MolI/bindingmt/issues/43#issuecomment-11738). | Carry this scope into candidate qualification. Molecular preparation and provider translation have their own receiving. |
| BindingInterface M1/MN1/MN2 | MolSysMT closed its restricted contacts/SASA owner review. BindingMT received its native contacts and burial using those public calls, scoped to the selected participant union, with side losses, maps, units, and completed-empty coverage. The current source also has cross-policy geometry replay. [MolSysMT #597](https://git.uibcdf.org/MolI/molsysmt/issues/597) · [Contacts](../binding_interface_contacts.md) · [Burial](../binding_interface_burial.md) · [Replay](2026-11-24_interface_geometry_replay.md) | Use these source receipts for the bounded shared review. Record per-consumer acceptance and any installed qualification with their own inputs and scope. |
| BindingInterface M2 | The optional saved TopoMT route received positive, evaluated-empty, unknown and failed original outcomes through scope-preserving record, footprint and cold readback controls. Availability remains an independent fact. TopoMT's native catalogue handoff remains open. [Saved route](../binding_interface_topomt_receiving.md) · [Scope checks](2026-11-24_topomt_interface_scope.md) · [TopoMT #150](https://git.uibcdf.org/MolI/topomt/issues/150) | Record receipt for the saved route in the shared review. Later native Topography profiles follow their own admission. |
| BindingInterface H | The bounded Pint native ionic, hypothesis and characterization paths have source evidence. The optional unyt construction control passes with the [PyUnitWizard #85 correction](2026-11-24_unit_policy_receiving.md#pyunitwizard-85-receiving--2026-11-24). | Use Pint for milestone qualification. The regional H-R1 entry remains conditional on the selected Interface profile. [Native interactions](../binding_interface_native_interactions.md). |
| BindingInterface P | P2, P3, the first P1 export and comparison, and the migrated second P1 are jointly accepted. [P2 decision](../binding_interface_peptide_receiving.md#p2-joint-acceptance--2026-11-24) · [P3 decision](https://git.uibcdf.org/MolI/bindingmt/issues/44#issuecomment-11466) · [First P1 decision](https://git.uibcdf.org/MolI/bindingmt/issues/44#issuecomment-11572) · [Migrated second P1 decision](https://git.uibcdf.org/MolI/bindingmt/issues/44#issuecomment-11740). | Carry the saved-exchange scope and the [exact tested provider revisions](../binding_interface_peptide_receiving.md#migrated-second-p1-replay-with-current-molsysmt) into candidate qualification. |

MolSysSuite accepted the exercised M1/MN1/MN2 and optional M2 profiles as
the shared source-development baseline. Remaining per-consumer adoption
and release evidence follow their respective plans and issues.
[Shared disposition](https://git.uibcdf.org/MolI/MolSysSuite/issues/126#issuecomment-11233)
· [BindingMT #44](https://git.uibcdf.org/MolI/bindingmt/issues/44#issuecomment-11239).

BindingMT submitted the three PeptideMT acceptance decisions to the shared
review on 2026-11-25. At submission the canonical record still reflected the
earlier P2 input-only state. MolSysSuite owns the canonical update and shared
disposition. The second P1 subsequently passed independent receiving and
obtained joint acceptance. [Update submitted to MolSysSuite](https://git.uibcdf.org/MolI/MolSysSuite/issues/126#issuecomment-11580)
· [Second P1 acceptance](https://git.uibcdf.org/MolI/bindingmt/issues/44#issuecomment-11740).

The complete named Forgejo comment snapshot is retained locally at
`.molsyssuite/closeout-reconciliation-20261124/forgejo.json`. This review uses
the linked source evidence at its original scope. The separate MolSysMT
namespace move remains in [BindingMT #41](https://git.uibcdf.org/MolI/bindingmt/issues/41).
[PR #99](https://git.uibcdf.org/MolI/bindingmt/pulls/99) supplied a private
adapter tested on both provider generations. Review of `bf06ebb2` verified
all runtime call sites and the staged-helper digest. Three independent
adapter probes confirmed old-entry forwarding, new-entry precedence and
unchanged provider-error propagation. The temporary fallback is compatible
with the existing provider generation and can be removed after the supported
floor moves. The [direct integration](2026-11-25_molsysmt_atom_map_api.md#direct-integration)
passed its focused source checks. The [installed development wheel](2026-11-25_molsysmt_atom_map_api.md#installed-development-wheel)
passed six checks with each provider route. The migrated PeptideMT exchange
passed its own independent source repeat. Exact candidate qualification
follows the plan closeouts.

## Earlier input checkpoint

| Plan | Delivered in source | What unlocks the next work |
| --- | --- | --- |
| BindingSite M1/M2 | Static declarations, native region and fixed-member/geometry application, and the explicit footprint interpretation through 0.5. [Native application](../binding_site_application.md) · [Footprint interpretation](../binding_site_footprint_interpretation.md) | These profiles can be used now. Their evidence supplies the baseline for provider receiving. |
| BindingSite T0/T1 | The exact candidate source and saved bundle pass the public TopoMT reader and replay controls. | Confirm the archive and reader, correspondence of the 84 original members, permitted fixed-member enclosure, and treatment of historical absent attribution. Then implement and qualify that adapter and first application. [TopoMT #73](https://git.uibcdf.org/MolI/topomt/issues/73) |
| BindingSite H | Regional case and owner handoff defined. | Receive the prepared regional case, complete chemical context and supported recognition/projection policy. Then admit and test the saved Site association. [PharmacophoreMT #86](https://git.uibcdf.org/MolI/pharmacophoremt/issues/86) |
| BindingSite P and BindingInterface P | Required input distinctions and PeptideMT's requested P1/P2/P3 checks are documented. | Receive the actual supplied/absent Site pair and the admitted Interface cases, with original/local/generated maps, expected effective payloads and supported public export calls. Qualify each supplied case separately. [PeptideMT #15](https://git.uibcdf.org/MolI/peptidemt/issues/15) · [Interface receiving ledger](../binding_interface_peptide_receiving.md) |
| BindingInterface M1/MN1/MN2/M2 | Data core, native contacts and burial, and the optional saved PISA intake and reported footprint are source-received. | The public saved route was checked again below after the 0.6 reader correction. Richer topographic profiles have their own admission. [Native contacts](../binding_interface_contacts.md) · [Burial](../binding_interface_burial.md) · [Saved TopoMT route](../binding_interface_topomt_receiving.md) |
| BindingInterface H0/H1 and H-R2 | The bounded Pint native ionic and characterization annotation profiles have source evidence. | Requalify the strict unyt construction control when the provider supplies the elementary-charge correction. Regional H-R1 remains conditional on the selected profile. [PyUnitWizard #85](https://git.uibcdf.org/MolI/pyunitwizard/issues/85) · [Native interactions](../binding_interface_native_interactions.md) |
| Shared closeout | MolSysSuite records the bounded Interface source disposition. | Record each tested consumer's implementation and adoption decision against the actual output. The central Interface review remains partial for per-consumer acceptance. [MolSysSuite review](https://git.uibcdf.org/MolI/MolSysSuite/src/commit/b23caf00d17fa6afb6bd4babfce3d9121be3db90/devguide/native_interface_characterization.md) |

The authenticated Forgejo read checked the full comment sets of the existing
handoffs. TopoMT #73 has the BindingMT reader report and questions. No provider
input disposition has arrived for the Site T/H or PeptideMT cases, and the
PyUnitWizard thread still awaits a supported revision. Resume whichever case
first supplies its prerequisites through [BindingSite #43](https://git.uibcdf.org/MolI/bindingmt/issues/43)
or [BindingInterface #44](https://git.uibcdf.org/MolI/bindingmt/issues/44).
Use the real public route, independently expected positive/empty/refusal
outcomes, both unit policies and saved readback. An agreed case can be deferred
from closeout only by an explicit maintainer scope decision with an owner and
revisit condition. Neither plan's scope is changed by this checkpoint.

## Current public saved Interface replay

After the [0.6 scope correction](2026-11-24_topomt_interface_scope.md), the
following five selectors in `tests/test_interface_topomt.py` passed
**18 cases under nm/ps and 18 under pm/fs** with `pytest --receptor=llm`.

- `test_actual_original_outcomes_and_independent_roundtrip`
- `test_original_quantities_keep_explicit_units_and_application_policy`
- `test_actual_reported_members_contributors_and_saved_footprint`
- `test_historical_match_survives_read_but_changed_current_source_refuses`
- `test_zero_analysis_unknown_and_original_failure_cannot_become_an_empty_projection`

The selected calls exercised original intake, public projection, readback and
changed-source refusal on the existing [provider inputs](../../tests/data/interface_topomt_pisa/receiving.json)
and [native saved sources](../../tests/data/interface_topomt_pisa/native_6deb0200/manifest.json).
The cells used BindingMT `709833848a9d8d2efade31d8b5d3779fa9f7b379`, MolSysMT
`be9aadc06`, PyUnitWizard `4b68ca4e`, Ackredit `7b4814d2`, and the existing
`MolI_dev@3.14` interpreter with the isolated unyt overlay. The mapped MolSysMT
extension SHA-256 was `baf0ea84c0e5bfd9974f9edac54e307962b8772d3ea42e3f3e37270422c096ce`.
The imported TopoMT package was a temporary export of the committed source
`f1caa85766315fbd9dae88c213852d309a872174`. Its package archive SHA-256 was
`1f5b234ce4c9f51a687c5be273c501e8f24f5928e61cf792791d1153479768f4`.
The export retired without changing TopoMT's active worktree. Both policies
retained the known import `SyntaxWarning` in `atom_label.py`. [TopoMT #74](https://git.uibcdf.org/MolI/topomt/issues/74)

The cells ran serially with one logical CPU and one worker, with a monitored
13 GiB available-memory stop threshold. Owned RSS peaked below 301 MiB. Inputs and observed
sources retained their hashes. Issue snapshots, exact invocations, import and
resource receipts are in `.molsyssuite/plan-closeout-20261124/`.
This validates the selected public saved Interface workflow in the development
composition. Site intake and consumer adoption require their own evidence.
Hosted and packaged qualification remain separate.
