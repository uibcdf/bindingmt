# P: finite PeptideMT receiving checkpoint

Owners: BindingMT #112, [PeptideMT #60](https://github.com/uibcdf/peptidemt/issues/60),
MolSysSuite #195. Recorded: 2026-11-13.
Status: synthetic P2 input verified and public export proposal reviewed.
The PeptideMT implementation and consumer receiving are pending.

## Current owner disposition in Forgejo — 2026-11-24

[PeptideMT #15](https://git.uibcdf.org/MolI/peptidemt/issues/15#issuecomment-11175)
supplies a dated disposition for the outstanding cases. The first pending
Interface case for joint review is P2. Its verified two-chain input and the
review of the proposed public export are recorded below. Receiving needs the
actual public export and save/read, with independently checked correspondence
and the separate core-hydrogen control.

P1 is deferred until the admitted original and derivative have complete
context and a public export. P3 is unsupported through the present PeptideMT
interface. Revisit it with a public mapped contribution view with explicit
coverage, denominator, partition and complete calculation identity. The
supplied-site and independently constructed absent-site controls are deferred
until the exact primary inputs and public export are available. These cases
remain tracked in [BindingMT #44](https://git.uibcdf.org/MolI/bindingmt/issues/44)
and [BindingMT #43](https://git.uibcdf.org/MolI/bindingmt/issues/43).

## P2 export proposal and input verification — 2026-11-24

The [PeptideMT proposal](https://git.uibcdf.org/MolI/peptidemt/issues/15#issuecomment-11284)
puts sequence interpretation and the input reader in PeptideMT, with MolSysMT
owning the H5MSM carrier and molecular correspondence. This is a suitable
boundary for P2. BindingMT can check the paired files and the three axes at
receiving. Its own save/read covers created Interface results. Whole-chain
numerical use of the derivative would require a separately admitted context
because some atoms lack original identities.

For the first export, keep explicit ordered sequence, local group and local
atom axes. Bind them to the exact H5MSM digest and structure index, and retain
the original source-axis declaration and owner map. Preserve separate fields
for original atom, generation provenance and group role. Agree the exact
canonical JSON bytes and one reproducible digest example before treating
version 1 as stable. Check relocation of the pair, rejection of a mismatched
carrier and rejection of contradictory correspondence even when the JSON
digest has been recomputed.

**Reordering.** The saved carrier has core local groups A `[1, 2]` and B
`[5, 6]`. Applying `msm.permute_atoms(..., return_report=True)` with
`[22, …, 43, 0, …, 21]` puts B's atoms first. Their native group indices
and memberships are preserved. Composing the returned report through
`msm.compose_atom_maps` also preserves original atom correspondence and
generated status. Use those literal expectations for the atom-only control.
If the joint review also requires A `[5, 6]` and B `[1, 2]`, request a
distinct carrier with an independently evidenced group permutation
`[4, 5, 6, 7, 0, 1, 2, 3]` and an owner group map. The export rows must
describe the group axis of their paired carrier.

**MolSysMT #663.** After the atom swap, `msm.get(..., element="group", chain_id=True)`
with its default selection returns B four times and then A four times, while
`group_index` remains `[0, …, 7]`. The same discrepancy occurs for
`chain_index`. Explicit selection of those eight group indices returns the
correct A-then-B memberships. A separate two-row synthetic control reproduced
both fields and was filed with the provider. Check alignment against explicit
group indices when receiving the export. [MolSysMT #663](https://git.uibcdf.org/MolI/molsysmt/issues/663).

**Evidence.** The public H5MSM read, topology queries and atom-map composition
used MolSysMT `be9aadc06bdb6e5ad2da3dcf35736a24d6ac0b44` in `MolI_dev@3.14`.
The check recovered all 20 original atoms and 24 generated terminal atoms,
including 14 H. The four terminal groups are `[0, 3, 4, 7]`. The input
contains no generated core H. All input hashes remained unchanged.

| Owner input | SHA-256 |
| --- | --- |
| `artificial-capped.h5msm` | `5d56c3c6130cf6ae68beb632ff98013dcff7a3425b468f057f9ccdef3f201720` |
| `composed-map.json` | `825c8ffca6a6cc79b609e10088f46cb6bd29891dd511029ea8bec795c91c761d` |
| `EXPECTATIONS.json` | `657a102eec9451529ed6cb6a30cd784ef34ef721b846ca5b35f2ebccf828c745` |

The executed checks and resource receipts are under
`.molsyssuite/p2-export-review-20261124/` in `preflight-03` and
`reproducer-02`. Each ran serially on one logical CPU. Peak sampled process
group RSS was 152 MiB, with no resource interruption. The evidence covers
the saved synthetic input and its in-memory atom permutation. PeptideMT's
actual `InterfaceInput` export and reader, paired reordered carrier and
separate core-H input remain to receive under [BindingMT #44](https://git.uibcdf.org/MolI/bindingmt/issues/44).
This checkpoint uses local source and documentation evidence. Hosted CI is
skipped for the checkpoint commit.

## What is agreed and what is available

The [accepted work order](binding_interface_implementation_plan.md#13-p-consumer-information-nativederived-context-and-comparisons)
and [P1/P2/P3 offer](https://github.com/uibcdf/bindingmt/issues/112#issuecomment-6838743888)
define finite consumer cases. Contacts/independent footprints, native SASA/burial,
ionic H0/H1 and H-R2 have their own source evidence. The
[#114 order correction](archive/interface_json_object_order.md) qualifies their
saved ordering separately. None of those local passes establishes PeptideMT
consumer adoption or supplies the outstanding P case data.

Inspection of PeptideMT checkout `359b778293a6dfcc9ef3f8f8e85a5ee038f63d0e`,
its fetched upstream `db043a4` and the complete #112 discussion finds the case
offer, without an immutable P input/expectation package or an implemented public
BindingInterface consumer seam. The three intervening upstream commits change
guides only. No sibling checkout is merged, edited or installed for this finding.
PeptideMT #60 now owns delivery or an explicit unsupported/deferred disposition.
This is an input handoff, not a reported numerical defect or a commissioned
prediction/preparation/docking campaign. Small synthetic or saved examples suffice.

## Receiving ledger

| Case | Owner-supported inputs and independent expectations | BindingMT checks when supplied | Present state |
| --- | --- | --- | --- |
| P1: original/derived | Original and derived MolSys/H5MSM; public construction/export calls; retained/removed/generated and moved-existing maps; omissions, representation and original confidence provenance; affected observation and separately scoped reference. | Original observations stay on their context; derivative results name their actual context; generated atoms gain no invented parent identity/confidence; affected missing reevaluation is unavailable, not zero/current. Admission is operation specific. | Awaiting PeptideMT #60. |
| P2: sequence/source/local | Nonidentity extraction/capping/permutation; actual MolSysMT maps; sequence-relative positions, original chain/residue addresses and local groups; chemical roles independent of generation history. | Map alignment survives reorder/save/read. Terminal groups have null sequence and source-residue fields. Generated core H has a null source-atom field and a core group with sequence and source residue. | Synthetic input and atom-only permutation verified. Awaiting actual PeptideMT export/read and remaining controls under [PeptideMT #15](https://git.uibcdf.org/MolI/peptidemt/issues/15). |
| P3: complete-system views | Full admitted participants/chemistry/occluders, explicit core/terminal atom/group subsets, independent additive sums where valid, coverage/denominator and partition/overlap policy. | Views preserve the fixed full calculation and its original contributors, with no silent population change/recalculation. Covalent caps remain in their participant. No automatic cap penalty/exclusion or affinity claim. | Raw native atomic/group contributions exist; exact consumer view admission remains pending. |
| K/N information boundary | Actual separate permitted-site and no-supplied-localization requests plus public exported/submitted population, held-out reference and independent expectations. | N inherits no localization from reference, K, prior poses/contacts/crops/restraints or viewer state. Preserve requested/exported/executed facts separately. | Offered specification; no fake request/export is treated as execution. |
| Comparison | Two poses of one pair with observable, criterion, frame, coverage/normalization; changed-criterion/coverage/partner adversary and meaningful/unsupported outcome. | Admit the particular comparison; unavailable is not zero. Structural descriptors, model confidence and affinity retain separate meanings. | Pending actual consumer seam/policy; no universal ranking policy added. |

## Current implemented boundaries that admission must respect

`calculate_interface_contacts` and `calculate_interface_burial` operate through
public MolSysMT tools. Their source metadata accepts actual owner correspondence
and requires every selected atom to have an original source identity. A selected
generated/unmapped member refuses that requested parent-source correspondence.
That refusal is not evidence of a completed empty calculation. A separately
identified derivative may use its own local identity; this does not fabricate
correspondence to the original prediction or implement P1/P2 sequence semantics.
The supplied case must make the intended identity/guarantee explicit before any
extension is designed.

Current burial retains the selected A-union-B environment and performs three
fixed-input calculations. Atoms outside that union are not automatically retained
as occluders. Raw `surface_calculation` includes aligned atomic side losses and
group contributions. A reporting subset can inspect those existing contributions;
changing chemistry/population/occluders requires another explicit calculation
context. A case requiring additional external occluders needs a separately admitted
profile; dropping them does not meet its expectation. No new molecular kernel,
generic map framework or contribution-view API is authorized merely by this ledger.

## Evidence and admission procedure

For each supplied case, record the immutable owner source, license/custody,
file SHA-256, producer identities, public export/read calls and independently
stated expected observations/refusals. Record supplied, unsupported and deferred
fields/cases with owner and revisit condition. Exact native map/chemistry needs
belong to MolSysMT; concrete gaps are reported there before consumer workarounds.

Then admit the operation/profile, prerequisites actually checked, caller
preconditions, units, coverage and correspondence. Execute the real public result
and saved readback with positive/empty/unavailable/refusal controls. Reading keeps
original producers/checks historical, performs no hidden recognition/calculation
and earns no new originating-engine credit. Consumer adoption gets its own
PeptideMT evidence; shared agreements/disposition stay in MolSysSuite #195.
An expected JSON example alone is not proof of actual export or executed adoption.

The finite input request is published in PeptideMT #60. Continue independent
BindingMT work while the owner supplies its cases. Regional H-R1 is conditional;
PISA T0/T1 remains deferred optional interoperability. #111 and #30 keep their
own design, installed/public/platform and full-suite gates. Subsequent PHMT
comparison edits are outside the earlier #114 scientific receiving.

Read-only owner snapshots, issue search/deduplication, publication/readback and
bounded documentation/resource receipts retain #50 custody under
`.molsyssuite/interface-p-and-summary-112-113-20261113/`, review 2026-11-14.
No scientific P workflow, shared-prefix change, native rebuild or hosted CI is
produced by this documentary admission checkpoint.
