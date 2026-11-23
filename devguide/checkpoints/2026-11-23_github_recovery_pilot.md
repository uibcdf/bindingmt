# GitHub recovery pilot — 2026-11-23

The [follow-up checkpoint](2026-11-23_github_recovery_followups.md) records
the six current Forgejo issues and the additional archived texts. The
pilot evidence below retains its original scope.

The [private Forgejo archive](https://git.uibcdf.org/MolI/bindingmt/src/commit/e0f4c8380d43c8c51f4bdd48b1f6718a6b4515b2)
contains 53 recovered records. It provides both design threads and the related
owner requests as readable text, with their original URLs and available
attribution. This checkpoint records what the team can use to resume work.

| Record | Decision or request recovered | Work delivered and next decision |
| --- | --- | --- |
| **BindingMT #111 · BindingSite** [Saved thread](https://git.uibcdf.org/MolI/bindingmt/src/commit/e0f4c8380d43c8c51f4bdd48b1f6718a6b4515b2/bindingmt-111.txt) | Keep an immutable declaration with explicit structural scope. The ordinary molecular workflow uses the structures already in MolSys. Owner-defined geometry, per-structure observations and consumer-specific views have their own semantics. | Static declaration, selection, region projection and bounded applications are implemented. The finite owner cases remain the next shared checks. [Design review](../binding_site_design.md#131-disposition-of-the-three-contributions) · [Implementation status](../binding_site_implementation_plan.md#16-next-actionable-checkpoint) |
| **BindingMT #112 · BindingInterface** [Saved thread](https://git.uibcdf.org/MolI/bindingmt/src/commit/e0f4c8380d43c8c51f4bdd48b1f6718a6b4515b2/bindingmt-112.txt) | The three teams supported progressing with revision 4 through bounded cases. Native characterization takes priority. The review retains distinct regional chemistry, annotation and consumer information requirements. | Native contact, burial and several saved-result profiles have source evidence. Exact owner inputs and actual consumer adoption remain pending for the corresponding profiles. [Collaborator review](../binding_interface_plan_review.md#7-final-collaborator-round-and-recorded-contributions) · [Implementation status](../binding_interface_implementation_plan.md#17-next-actionable-checkpoint) |
| **TopoMT #199 and reply on #198** [Saved request and replies](https://git.uibcdf.org/MolI/bindingmt/src/commit/e0f4c8380d43c8c51f4bdd48b1f6718a6b4515b2/owner-requests.txt) | Confirm the exact saved input and public reader, role and source correspondence, the fixed-member enclosure interpretation, and the disposition when historical attribution is absent. #198 records related future regional provider support. | TopoMT and BindingMT can use the documented reader readiness and ask for the four outstanding dispositions before admitting the Site case. [Receiving record](../binding_site_topomt_receiving.md) |
| **PharmacophoreMT #226** [Saved request](https://git.uibcdf.org/MolI/bindingmt/src/commit/e0f4c8380d43c8c51f4bdd48b1f6718a6b4515b2/owner-requests.txt) | Supply a bounded prepared source, original Site membership, the complete recognition context and owner-selected projections with expected results. | PharmacophoreMT owns the exact H input and its recognition policy. BindingMT has recorded the requested contract and awaits that input or a dated disposition. [Site receiving ledger](../binding_site_owner_receiving.md#h-one-regional-receptor-workflow) |
| **PeptideMT #60** [Saved request and clarification](https://git.uibcdf.org/MolI/bindingmt/src/commit/e0f4c8380d43c8c51f4bdd48b1f6718a6b4515b2/owner-requests.txt) | Supply the finite P1/P2/P3 Interface cases and the separate supplied-site and absent-site Site inputs. Record information policy, exact inputs, the actual public export and expected effective payloads. | PeptideMT owns the inputs and consumer seam. BindingMT has documented the controls and awaits the owner package or a dated disposition. [Interface receiving ledger](../binding_interface_peptide_receiving.md) · [Site receiving ledger](../binding_site_owner_receiving.md#p-independent-supplied-site-and-absent-site-inputs) |

The next development increment is the first exact owner case that becomes
available. The saved requests establish their historical scope. Their delivery
and current acceptance still need evidence from the responsible team.

## Evidence and custody

The archive includes the original captured populations of 9 and 22 comments
and adds 12 and 2 texts respectively from historical publication receipts.
It retains two versions of the #111 issue body. The 53 count is by original
URL and includes six related owner records. The earlier #111 body is a second
version of the same record. The latest walkthrough receipt identifies two
further posts whose bodies remain unavailable in the inspected receipt.

All six archive files were read back through the authenticated Forgejo
contents API against commit `e0f4c8380d43c8c51f4bdd48b1f6718a6b4515b2` and
matched the selected local bytes. The [source manifest](https://git.uibcdf.org/MolI/bindingmt/src/commit/e0f4c8380d43c8c51f4bdd48b1f6718a6b4515b2/manifest.json)
has SHA-256 `80c96c37879605e87b0b84afbe183e04ad47b767328d491df93c189f1725faa3`.
Raw captures, generated views and readback receipts are held in
`.molsyssuite/lmmv-recovery-20261123/`. The private archive branch has
its own commit and is reached from this index. Its retention and final
correspondence follow the [recovery plan](../github_partial_recovery_plan.md).

The 23 November Forgejo check confirmed the four repositories are private
and examined 42 BindingMT, 72 TopoMT, 37 PharmacophoreMT and 6 PeptideMT
issues through the paginated issues endpoint. The design threads and their
owner requests remain in the archive. No new active work emerged from the
recovery review that needed a new Forgejo issue. The official migration map
continues to list verified imports.

## PharmacophoreMT review shortlist

Of the 159 matched missing issue bodies, 20 were open in the dated capture.
The first review can use the following cases. Their full saved texts are in
`.molsyssuite/lmmv-recovery-20261123/pilot/pharmacophoremt-review.md`.
Confirm their present state with the PharmacophoreMT owner before designating
any follow-up.

| Original issue | Why include it | Present evidence |
| --- | --- | --- |
| [#202](https://github.com/uibcdf/pharmacophoremt/issues/202) | Diagnostic affecting the BindingMT consumer of the public PoseEvaluator. | The saved body and the [BindingMT receiving note](../binding_interface_native_interactions.md) record the observed diagnostic. The current provider disposition needs confirmation. |
| [#23](https://github.com/uibcdf/pharmacophoremt/issues/23) | Current Python 3.14 support and installed qualification work. | Compare the saved body with the maintained [provider report](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/pending_proposals/adopt_required_python_314.md), which already describes the current work. |
| [#210](https://github.com/uibcdf/pharmacophoremt/issues/210) | An open architecture decision about tabular backends. | The [provider proposal](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/pending_proposals/evaluate_tabular_backends.md) already carries the working record. The original body provides context for review. |

The candidate #225 was open in the historical capture and has a dated
[resolution](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/archive/placement_argument_controls.md)
in the current provider guide. Preserve its text as history. PeptideMT already
has the [local Discussions catalogue](https://git.uibcdf.org/MolI/peptidemt/src/branch/main/devguide/scientific_resources/provenance.md).
Selection of additional TopoMT and PeptideMT texts stays with those teams.
