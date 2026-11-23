# Interim recovery of GitHub issues and Discussions

Maintainer-authorized pilot, 2026-11-23. BindingMT owns the pilot. Each
component owns decisions about its own records. MolI-git owns the eventual
import and reconciliation procedure. Internal work continues in private
Forgejo under the [MolI-git migration decision](https://git.uibcdf.org/MolI/MolI-git/src/branch/main/devguide/decisions/0012-traspaso-de-issues-internos.md).

## What we can recover now

The local inventory at `.molsyssuite/lmmv-recovery-20261123/README.md` and
`inventory.tsv` points to 467 texts from 236 selected JSON files and two
members of a verified ZIP. The saved metadata explicitly attributes 246 texts
to LMMV. The TSV SHA-256 is
`0892d85006d94db294d9538b3d2f8c8bb8312af7fc69fa9373e86b4df6f63502`.
The counts describe the inspected sources. Publication receipts provide some
additional verified texts.

| Priority | Available text | Immediate use |
| --- | --- | --- |
| BindingMT #111 and #112 | Opening texts and 9 and 22 captured comments respectively, with author and original comment links where recorded. Some later posts have separate verified publication receipts. | Restore the design and review trail for both implementation plans. |
| TopoMT #199, PharmacophoreMT #226 and PeptideMT #60 | Published requests as saved in captures or exact readback receipts. TopoMT #198 has a verified related BindingMT reply. | Recover the exact owner requests and identify the decisions and inputs still awaiting confirmation. |
| Other PharmacophoreMT issues | 160 captured LMMV issue bodies and 3 PR descriptions. 159 of those issue bodies match references listed as missing in its 19 November migration inventory. | Select relevant issues with the PharmacophoreMT maintainers. The list is dated and its scope is the opening texts. |
| Discussions | The verified PeptideMT ZIP holds 50 Discussion texts and 3 comments. TopoMT has 42 captured opening texts and 10 comments across two snapshots without author metadata. PharmacophoreMT has smaller groups of captured texts. | Use the existing PeptideMT catalogue and consult a small number of other threads by need. |
| Already imported BindingMT records | 39 issues and 105 comments imported. The migration recorded 355 comments pending in 12 threads. The current local TSV provides no comment overlap with those mapped BindingMT threads. | Keep the Forgejo issue as the working record. Add an offline reference only when an actual complementary text is found. |

The comparison uses the dated [BindingMT migration inventory](ISSUE_TRACKING.md)
and the corresponding sibling inventories. It establishes matches against those
snapshots. Coverage of subsequent edits, later replies, attachments, reactions
and other repositories remains open. BindingMT #50 is an example of an
outstanding reference with no text in the current TSV.

## Interim operating model

Use a read-only recovery collection for the historical text and its original
links. Start with the existing local Markdown copies for #111 and #112. For
team access, use an agreed private location with persistent custody and a
discoverable index. Keep the source archives and original receipts in their
existing restricted locations. A shared index can link to reviewed excerpts
or to a restricted collection when the owner approves access. Retain the
repository reports and implementation plans as the sources for current
technical decisions.

Use the existing private Forgejo issue for any current activity it already
owns. For actionable work with no issue in Forgejo, use a new, clearly named
internal follow-up only when the owner has an action to track. Give the new
record its current owner, status and acceptance criteria, and link the original
GitHub URL and recovery entry as context. Record that relation as a follow-up
in the recovery index. The canonical GitHub-to-Forgejo import map continues to
describe verified imports. Source comments stay readable together in the
recovery copy. Historical PR descriptions stay with their original PR
references and historical Discussions stay in the collection or a component's
existing catalogue.

## Pilot and expansion

1. **Restore the decision trail.** Review the two BindingMT Markdown copies
   against their captures. Add the later exact posts available from receipts
   and link the three owner requests and the TopoMT #198 reply. Prepare a
   one-page index with the recorded agreement, the work already delivered,
   the next decision or input, and the responsible team. Use the
   [BindingSite owner ledger](binding_site_owner_receiving.md) and the
   [BindingInterface receiving record](binding_interface_peptide_receiving.md)
   as the operational cross-check. An open question in a saved thread stays
   pending until a dated owner disposition is available.
2. **Review the pilot in its intended location.** Check that a colleague can
   follow both design threads and the three provider handoffs using just the
   index and the accessible files. Verify the body hashes, original URLs,
   attribution and correspondence with the dated import map. Check each
   proposed live follow-up against existing Forgejo work and verify the
   destination's permissions before any authorized sharing. The pilot is
   ready when the decisions and gaps are traceable, the links work for their
   intended readers and there is one live tracking issue at most for each
   concrete task.
3. **Extend by need and by owner.** First offer the PharmacophoreMT maintainers
   a shortlist from the 159 matched references, prioritizing active decisions
   and blockers over already documented closed work. Let TopoMT and PeptideMT
   confirm which entries to include from their own captures and catalogue.
   Track the number reviewed, usable texts and unresolved gaps for each
   batch. Expand after the first shortlist proves useful. Request a decision
   through MolI-git if a shared destination or procedure becomes necessary.

Use a small Markdown entry and the existing TSV for each selected record.
Retain the original host, owner, repository, type, number, source URL and
stable ID if available. For comments retain the parent thread and comment ID.
Record source and capture date when known, original author and dates when
present, a pointer and SHA-256 for the exact saved body, and any restricted
access required. Indicate whether the evidence is a capture, a text with
verified publication readback, a cited summary or a reference alone.
Keep a separate field for a local recovery location or a current Forgejo
follow-up. Leave missing values explicit. Prefer stable source IDs for
matching and use exact historical URLs when IDs are unavailable. Confirm
renamed-repository aliases before treating two URLs as one record.
Retain both versions when saved texts disagree and identify the evidence
behind the version shown.

## Reconcile after access returns

Once the maintainer confirms the account is available and authorizes GitHub
access, MolI-git can take a new paginated snapshot for the participating
repositories using its [migration procedure](https://git.uibcdf.org/MolI/MolI-git/src/branch/main/devguide/migracion-progresiva.md#reanudar-la-recuperación).
Compare the original IDs, later edits, reply IDs and record types with the
offline inventory and the verified Forgejo map. Distinguish matched texts,
newly available texts, conflicts and remaining gaps. A snapshot taken during
the restriction remains dated evidence of what the API returned at that time.

Use the established `moli-git:github-issue:<id>`,
`moli-git:github-comment:<id>` and `moli-git:github-pr:<id>` source markers
to deduplicate imports and append missing comments to the matching Forgejo
thread. Check PR source and base commits
before deciding how to represent a historical PR. Reconcile Discussions
through their owning repository's Decisions and Discussions routes. Link any
current follow-up to the canonical record when available and retain its work
and decisions. Archive the interim index with its final correspondence,
including unresolved items. Verify the resulting links and update the
original migration inventory with the verified additions.

## Current state

The [pilot checkpoint](checkpoints/2026-11-23_github_recovery_pilot.md) indexes
the delivered private Forgejo archive, the recorded decisions and the
remaining owner inputs. The archive contains 53 recovered records and was
verified through the Forgejo contents API. The original text without a current
work item is available through its archive link. The first expansion shortlist
is ready for review by PharmacophoreMT. The full reconciliation remains tied
to verified return of GitHub access.
