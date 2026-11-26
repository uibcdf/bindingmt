# P: finite PeptideMT receiving checkpoint

Owners: BindingMT #112, [PeptideMT #60](https://github.com/uibcdf/peptidemt/issues/60),
MolSysSuite #195. Recorded: 2026-11-13.
Status: the finite synthetic P2 handoff, P3 reporting call, first P1 paired
export and comparison, and migrated second P1 are jointly accepted for the
recorded source combinations.
[P2 decision](https://git.uibcdf.org/MolI/bindingmt/issues/44#issuecomment-11418)
· [P3 decision](https://git.uibcdf.org/MolI/bindingmt/issues/44#issuecomment-11466)
· [First P1 decision](https://git.uibcdf.org/MolI/bindingmt/issues/44#issuecomment-11572)
· [Migrated second P1 decision](https://git.uibcdf.org/MolI/bindingmt/issues/44#issuecomment-11740)
· [Shared review update submitted](https://git.uibcdf.org/MolI/MolSysSuite/issues/126#issuecomment-11580).

## Initial owner disposition in Forgejo — 2026-11-24

[PeptideMT #15](https://git.uibcdf.org/MolI/peptidemt/issues/15#issuecomment-11175)
supplied a dated disposition for the outstanding cases. P2 subsequently
received the original pair, atom reorder and separate core-H control in the
[local delivery](#p2-independent-receiving--2026-11-24).

P1 is deferred until the admitted original and derivative have complete
context and a public export. At this checkpoint P3 required a public mapped
contribution view with explicit coverage, denominator, partition and complete
calculation identity. The supplied-site and independently constructed
absent-site controls are deferred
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
the saved synthetic input and its in-memory atom permutation. At that checkpoint,
the public export and reader and the saved reorder and core-H controls were
pending under [BindingMT #44](https://git.uibcdf.org/MolI/bindingmt/issues/44).
This checkpoint uses local source and documentation evidence. Hosted CI is
skipped for the checkpoint commit.

## P2 independent receiving — 2026-11-24

PeptideMT first delivered the public `peptidemt.interface` exporter and reader in the
clean local commit `dbc4ff17816dab6298ea3680e80eda230a346467`. The delivery
manifest under PeptideMT's `local_data/d52-p2-delivery-2026-11-24/` binds
all three pairs to that revision. Its SHA-256 is
`1efe358ceae495b29f1404d46f3f1784aaef71eff68a469027e3709dc67c2f3b`.
At receipt, Forgejo main `73f98f8` had neither that API nor a published
delivery branch. The [issue](https://git.uibcdf.org/MolI/peptidemt/issues/15)
still showed the earlier proposal.

| Pair | JSON SHA-256 | H5MSM SHA-256 |
| --- | --- | --- |
| Original | `d6d3cdb841abc674c11dc813b1a71797fd910f075e775958ac36730fde941b23` | `5d56c3c6130cf6ae68beb632ff98013dcff7a3425b468f057f9ccdef3f201720` |
| Atom-only B-first permutation | `7dab61e21d37ac02fa3eed3cd4a50c331f64681fd0702b97104585da93b4f6de` | `b138dc902c9e73b675d53e8180de1b1bbd95edfa187407c30da8b3502903f6fe` |
| Generated core H | `c239c8d749278e02d8739e156a75fdf1708118c19c4cef043de7fdd396b0b9a0` | `890cc878f84abb197ac54c7f6510a613c4b569c2a2aa47b1ff711f1b9b608cb2` |

BindingMT's independent test used `InterfaceInput.read` followed by
`validate_carrier` on the exact H5MSM. Each pair survived relocation, save/read
and re-export. Original sequence positions and source groups matched the
earlier independent declaration and every atom origin matched the owner map.
The atom permutation put B's atoms first while preserving the native group
axis. A core H at index 44 had no source atom, its owner attachment named
parent atom 7, and its group retained A residue 0 at sequence position 1.
All three pairs retained 14 generated terminal H. Detached reading ran
with MolSysMT and BindingMT imports blocked. All six crossed pairs failed
before molecular queries, and a contradictory group row still failed after
recomputation of the JSON digest.

The run passed **11 tests** with `pytest --receptor=llm` in `MolI_dev@3.14`
using MolSysMT `be9aadc06bdb6e5ad2da3dcf35736a24d6ac0b44` and the named
PeptideMT source. The initial test expectation reversed the owner report's
parent-then-child pair; the final run used the declared order. All owner
files and source hashes held. The serial run peaked below 193 MiB group RSS.
The executable test and receipt are retained in
`.molsyssuite/p2-independent-receiving-20261124/final-receiving/`.
This verifies the finite mapping handoff using local source. A group-axis
renumbering, numerical analysis of the derivative and the other P profiles
keep their separate scope. Hosted CI was skipped for the independent
receiving checkpoint.

## P2 joint acceptance — 2026-11-24

[PeptideMT #15](https://git.uibcdf.org/MolI/peptidemt/issues/15#issuecomment-11400)
confirmed publication of the [exact exporter commit](https://git.uibcdf.org/MolI/peptidemt/commit/dbc4ff17816dab6298ea3680e80eda230a346467)
on `p2-interface-input-export`. BindingMT verified the published exporter
and focused test file against the original receipt and confirmed that
the branch tip `1e9e98207979d1a827fcc01164d67c006ee95738` has the same
source tree. The local delivery manifest and all six file digests matched
the independent receipt. The three pairs remain in local custody.

The [joint decision in BindingMT #44](https://git.uibcdf.org/MolI/bindingmt/issues/44#issuecomment-11418)
accepts the exercised P2 synthetic correspondence transport. It reuses the
11 checks at the exact producer commit. Remote integration, installed and
release qualification retain their own evidence requirements. Resume #44
for P1 and P3 under their recorded revisit conditions. The supplied-site and
independently constructed absent-site cases continue under
[BindingMT #43](https://git.uibcdf.org/MolI/bindingmt/issues/43).
The Forgejo readback and digest receipt is retained in
`.molsyssuite/p2-joint-closeout-20261124/verified-delivery.json`.

## P3 reporting preflight from a saved calculation

An analytical four-sphere control exercised BindingMT's current result
boundary. Two separated pairs provide different known group losses. We used
public `calculate_interface_burial` with MolSysMT on two two-atom sides and
their four-atom union, then saved the result using the public Interface writer.
A different Pint policy read it back, with SASA and molecular extraction
blocked during reading and report assembly.

From the stored `surface_calculation`, the two A-side groups form a disjoint
partition that covers both A atoms. Their reported losses are
`0.30442294612672904 nm**2` and `0.15095352700498954 nm**2`, consistent with
the independently calculated spherical-cap areas within the sampling bound.
The one-atom reporting selection has coverage 1 of 2 A atoms and uses the
full A-side loss `0.4553764731317186 nm**2` as the declared denominator.
The saved source bytes, the owner calculation record and its two-side
population stayed intact.

The single preflight passed with `pytest --receptor=llm` at BindingMT
`6c1123c`, MolSysMT `be9aadc06` and PyUnitWizard `d9f7b23`. It computed under
`nm/ps` and read under `pm/fs`. Raw evidence is in
`.molsyssuite/site-h-interface-p3-20261124/P3-preflight/`. This provides the
arithmetic and saved-reader baseline for an explicitly chosen reporting view.
PeptideMT's P3 still needs an admitted complete calculation, mapped reporting
selections with independent expectations and a public consumer view. A case
with external occluders requires a separate scope decision. [BindingMT #44](https://git.uibcdf.org/MolI/bindingmt/issues/44).

## P3 first shared input and public call proposal

PeptideMT proposed receiving P3 before P1. For the first profile, admit one
chemically explicit capped short peptide and a second participant. The case
requires the complete saved `calculate_interface_burial` result and two
disjoint selections that cover the peptide side, with independently computed
sums from the saved atomic contributions. Every view declares its coverage
and uses the signed loss of the full peptide side as the denominator.

Propose a PeptideMT public call that takes the Interface returned by
BindingMT's public reader, a participant name and two explicit selections
in the calculation's local atom axis. The working name is
`summarize_burial_contributions(interface, *, participant, core_atom_indices, terminal_atom_indices)`.
Return the exact calculation and participant identity, selection and coverage,
area with units and the denominator. A zero denominator gives an unavailable
fraction with the areas retained. Refuse overlap, out-of-side indices or an
unusable calculation. Read the original result with molecular calculation
blocked. The first view uses the existing union-of-participants environment.
BindingMT posted the signature and proposed payload in
[PeptideMT #15](https://git.uibcdf.org/MolI/peptidemt/issues/15#issuecomment-11442).
The request covered the call, fields and a synthetic second participant.
The local publication receipt is at
`.molsyssuite/p3-proposal-publication-20261124/receipt.json`.

MolSysMT source `be9aadc06` was used to inspect three candidates through the
public chemical-readiness API. The bundled 22-atom ACE/ALA/NME has complete
stored connectivity and 12 explicit H. It lacks formal charges, bond orders
and atom stereo fields. The 32-atom native ACE/ALA/ALA/NME construction has 17
explicit H and assessed caps but unavailable connectivity coverage and the
same missing fields. The saved P2 pair has partial connectivity. The checks
support the reporting geometry and identify the additional declarations
needed to admit a chemically explicit fixture. An existing versioned native
carrier or a documented MolSysMT route was requested in the owning issue.
[MolSysMT #655](https://git.uibcdf.org/MolI/molsysmt/issues/655#issuecomment-11439).

The inventory and native construction probes used one logical CPU and peaked
below 190 MiB sampled group RSS. Their receipts are in
`.molsyssuite/site-h-joint-p3-entry-20261124/`. P1 still needs its exact
original/derived pair and observed availability boundary. PeptideMT retains
C15 for BindingSite's supplied case and constructs the absent case
independently when the two actual exports are available.

## P3 agreed call and candidate reference

[PeptideMT #15](https://git.uibcdf.org/MolI/peptidemt/issues/15#issuecomment-11449)
accepted the call and reporting semantics and supplied the exact 44-atom
capped pair. BindingMT matched H5MSM SHA-256
`588f1b73c9a7b9cb042bf5a51066edafca3dd78d7c5ce1b2ddd1b2f99015b1f0`
and the owner selections. The frame contains one chemical state and 42
stored bonds with complete connectivity and no covalent links crossing the
participant boundary. Each side retains 12 explicit H, formal charges zero
and its declared alpha-carbon `S` stereochemistry. The first side's ACE, ALA
and NME contain six, ten and six atoms respectively.

BindingMT generated a candidate reference with public
`calculate_interface_burial`, frame 0 and state 0, the element-vdW profile,
probe radius `0.14 nm`, 960 sphere points and `as_supplied` H. The
`peptide` and `partner` axes are 0–21 and 22–43, inclusive. The calculation
used the two sides and their union (22, 22 and 44 atoms). An independent
reduction read the saved result under `pm/fs` after writing under
`nm/ps`. SASA and extraction were blocked during readback. The selections
cover the peptide side exactly and reproduce the full signed side loss.

| Selection | Local atom indices | Coverage | Loss in nm² |
| --- | --- | --- | --- |
| Core | 6–15 | 10/22 | 0.17801370077653222 |
| Terminal | 0–5 and 16–21 | 12/22 | 0.22837282887498464 |
| Full peptide side and denominator | 0–21 | 22/22 | 0.40638652965151684 |

The saved candidate JSON hash is
`7db41d135a09cc1cecc8b3d66da1d303707de0d089634dd6b5a6d5aee1f60391`.
It is retained with `reference-receipt.json` under
`.molsyssuite/p3-reference-receiving-20261124/reference-02/`.
The focused `pytest --receptor=llm` control passed at BindingMT `e0a761d`,
MolSysMT `be9aadc06` and PyUnitWizard `d9f7b23`. It ran on one logical CPU
and peaked below 187 MiB RSS. The carrier and owner manifest hashes remained
unchanged. Hosted CI is deferred for this local checkpoint.

The settings and this saved output were proposed as the joint reference.
The [local implementation check](#p3-public-call-checked-on-both-saved-calculations)
records the actual PeptideMT call against this independent reduction.

## P3 public call checked on both saved calculations

PeptideMT's development checkout supplied the actual
`summarize_burial_contributions` implementation and focused tests. BindingMT
snapshotted the package source for read-only testing. The interface module
SHA-256 was
`c194910bda776d600ee3c2e844d98bfe03bd92753e69d6886d90accf8ac30159`.
The worktree source was local at the time of receiving. The Forgejo delivery
branch and issue still showed the earlier P2 delivery and P3 design agreement.

BindingMT read two exact complete records through `BindingInterface.read`.
The BindingMT candidate above was paired with a separately calculated
PeptideMT result on the same carrier, frame, probe, sampling and H policy, with SHA-256
`6e118cb9b881610c3c4cd169b86407bee66605252c9eb75e40b657da7afec434`.
The implemented call returned coincident areas, coverage and denominator
for the two records while preserving each record's own identity and atom
order. The public calls ran under `pm/fs` with the Pint session and with
SASA, extraction and recalculation blocked. Both original JSON hashes held.

The receiving cell passed **15 tests** with `pytest --receptor=llm`.
Six tests exercised the real saved records, covering both positive reads
and rejection of duplicates, overlap, off-participant atoms and incomplete
coverage. Nine tests used the owner's focused fixtures, including signed
losses, zero denominator, unusable burial and a wrong quantity field.
BindingMT source was `06c713d` with MolSysMT `be9aadc06` and PyUnitWizard
`d9f7b23`. The bounded serial cell peaked below 132 MiB sampled group RSS.
Source, test and artifact receipts are in
`.molsyssuite/p3-public-call-local-20261124/offline-check-03/`.

The clean local delivery commit `fddf83264d7de44fbc7de476232d3b1ad9215a22`
on PeptideMT's `p3-burial-contributions` branch matches the tested P3
interface module and focused test bytes. Its package snapshot differs from
the one used in the 15 tests only by an unrelated `peptidemt/evidence.py`
file. That file is outside the public reporting call's import path.
The local manifest SHA-256
`9c4357ef04f37fda345ae0ad0270bd82d6a51706fcfa68324e7fd25d2d2c1fc8`
matches both saved JSON digests, record identities, areas and coverage in
BindingMT's independent receipt. The producer proposal nominates the
BindingMT JSON `7db41d135a09cc1cecc8b3d66da1d303707de0d089634dd6b5a6d5aee1f60391`
as the joint reference, retaining the PeptideMT JSON as separate reproduction
evidence. This source and artifact check reused the receiving results.

The local integration commit `6d823d6b1822ae2dead245286dffb12496e48ed8`
merges P2 and P3 onto the Forgejo main base. Its tree differs from
`fddf832` only in the two contributor guides. BindingMT ran one combined
`pytest --receptor=llm` check on that clean checkout at BindingMT `e400cf1`.
The same process used public P2 read and carrier validation and public
P3 reporting on the nominated saved BindingMT reference. Under `pm/fs`,
P2 preserved the original group correspondence and 24 generated atoms,
P3 reproduced its areas and coverage, and the quantity policy and all
three input file hashes held. Burial and SASA calls were blocked.
The serial check peaked below 195 MiB group RSS. Its exact source and file
identities are in
`.molsyssuite/peptidemt-p2-p3-integration-20261124/merge-smoke/integration-receipt.json`.

The local delivery check is at
`.molsyssuite/p3-committed-source-receiving-20261124/verified-local-delivery.json`.
[PeptideMT #15](https://git.uibcdf.org/MolI/peptidemt/issues/15#issuecomment-11449)
· [BindingMT #44](https://git.uibcdf.org/MolI/bindingmt/issues/44).

## P3 published source and agreed reference — 2026-11-25

PeptideMT confirmed publication on `main` after 472 local tests. BindingMT
verified the same Git tree as integration commit `6d823d6b1822ae2dead245286dffb12496e48ed8`
and the exact interface, focused test and API documentation bytes in the
published commit. The existing 15 receiving tests and the combined P2/P3
readback cover this source. Hosted CI remains deferred.
[Producer confirmation](https://git.uibcdf.org/MolI/peptidemt/issues/15#issuecomment-11460)
· [Published commit](https://git.uibcdf.org/MolI/peptidemt/commit/688299fcd13f4daebb74fe04cb5d9a3b0f11ca3d).

Both teams agreed to use the saved BindingMT record `c7ef0865-a4e1-41c9-af78-a45019e87266`,
SHA-256 `7db41d135a09cc1cecc8b3d66da1d303707de0d089634dd6b5a6d5aee1f60391`,
as the P3 reference. The distinct saved PeptideMT record and its original
digest remain independent reproduction evidence. Both readings produce
0.17801370077653222 nm² for the 10 core atoms and 0.22837282887498464 nm² for
the 12 terminal atoms. Both use the full peptide-side loss of
0.40638652965151684 nm² as the denominator. This receives the finite
contribution-reporting call over the saved synthetic case. The published-tree
and artifact receipt is in
`.molsyssuite/p3-forgejo-receiving-20261125/published-delivery.json`.

Both teams' acceptance is recorded in the
[P3 joint decision](https://git.uibcdf.org/MolI/bindingmt/issues/44#issuecomment-11466).
Continue P1 in #44 when the original/derivative pair and export arrive. The
two BindingSite controls remain tracked in
[BindingMT #43](https://git.uibcdf.org/MolI/bindingmt/issues/43).

## P1 context preflight with a mapped derivative

BindingMT exercised part of the P1 availability contract on the existing
authored four-ion input. The original public characterization had one
retained observation and one explicitly evaluated-empty analysis, both with
frame 0 covered. The public owner atom permutation returned the new-to-old
map `[3, 0, 2, 1]` and preserved that coverage. A MolSysMT coordinate edit
on the derived copy changed only local/source atom 2 and cleared frame 0
coverage for both named analyses on the derivative. The original retained
its coordinates and coverage.

The derived H5MSM preserved the cleared coverage after write/read under
`nm/ps` to `pm/fs`. Both attempts to publicly characterize the derivative
from those unevaluated analyses refused current use. The original saved
BindingInterface still returned its original record, including the genuine
evaluated-empty observation. The detector was blocked throughout. All
original and result hashes held.

The focused `pytest --receptor=llm` control passed at BindingMT `c06e709`,
MolSysMT `be9aadc06` and PyUnitWizard `d9f7b23`. The one-CPU cell peaked
below 176 MiB sampled group RSS. The source SHA-256 is
`75ed110abb15515ed33806cdd03d9958eb231b3fbe2427dec0ffbc70aa287d1b`.
The original saved Interface and derived H5MSM hashes, map and exact test
are in `.molsyssuite/p1-context-preflight-20261124/p1-context/`.
The authored preflight covers preservation and refusal for a coordinate
edit. The PeptideMT original/derived case, generated/removed lineage,
confidence provenance, its separately scoped reference and public export
still require the owner's admitted inputs. [BindingMT #44](https://git.uibcdf.org/MolI/bindingmt/issues/44)
· [PeptideMT disposition](https://git.uibcdf.org/MolI/peptidemt/issues/15#issuecomment-11175).

## P1 paired-context proposal and independent preflight — 2026-11-25

PeptideMT supplied a saved coordinate-only control for the first P1 increment.
The original is the admitted synthetic P3 pair. The derivative moves the partner
first on the local atom axis and changes only its coordinates. The caps were
already present in the original. The P2 export remains scoped to its accepted
added-terminal-group cases. P1 uses the native axes and the MolSysMT map.
[PeptideMT proposal in BindingMT #44](https://git.uibcdf.org/MolI/bindingmt/issues/44#issuecomment-11468).

BindingMT independently verified seven original file hashes, including the
derivative H5MSM `4cd4ddb4cfd763f4913a58105654bd84fde15d94728e38fff20e806b91105fef`
and the MolSysMT permutation report
`717d64420c77af8d45aff91b68ec7afe2af117d6e156698b85c610573b9343f7`.
Readback from relocated copies reproduced 44 retained atoms, local 0–21
moving from original 22–43 by +0.25 nm in z, and unchanged mapped bond
orders, formal charges, implicit H and stored stereochemistry. The monomer
retains its own file, atom axis and stored frame-0 stereo assignment.

The private native characterization check used by `with_characterizations`
matched the geometry, group membership, state index and surface radii of
both existing burial records on the original. It refused both on the
derivative. Each record kept its native identifier, including its exact
source label. The two labels denote the same carrier here: one starts with
`sha256:` and the other with `peptidemt:p3-capped-alanine-pair:`. Treat those
labels as opaque and bind each explicitly to the carrier digest in the
exchange record. The first test run exposed the different labels by assuming
a single spelling. The complete corrected run passed **10 tests**, five
each with `nm/ps` and `pm/fs` under Pint. The declaration read preserved
unknown derivative burial and its explicit `not_evaluated` reason. A crossed
carrier failed its byte check. A structurally acceptable identity map whose
declared digest matched its bytes still contradicted the participant axes
and measured moved membership.

The checks used `pytest --receptor=llm`, BindingMT `485209d74012f95f2b37042fc8d9d43fdef1d570`,
MolSysMT `be9aadc06bdb6e5ad2da3dcf35736a24d6ac0b44` and PyUnitWizard
`d9f7b23e834a8aa07a8443502126753ee3882c1f`. SASA, burial and extraction
were blocked and original hashes held. The serial cell peaked below 175 MiB
sampled group RSS. The fixture, registration, receptor output and hashes
are retained in `.molsyssuite/site-interface-next-20261125/p1-receiving-02/`.

### Proposed public boundary for the first P1 increment

`BindingInterface.read` and `characterize_interface` preserve data-only
references. `with_characterizations` checks a supplied live source when
attaching evidence to an admitted ionic recipient. A standalone public check
for a saved burial record is the missing reusable operation for P1.

Propose `saved.check_burial_context(molecular_system, *, source_id)` for a
complete native burial on its original unprojected axis. `source_id` is the
exact label independently associated with the live MolSys by the caller.
The operation would reuse the existing geometry, radii, group and state
checks, validate the native frame and participant axes, and return detached
checked facts with record ID, analysis ID, producer, frame, state and ordered
participants. It would refuse disagreement and leave the saved record's
availability and provenance intact. The operation would do no file lookup
and perform no numerical reevaluation.

PeptideMT's portable P1 export would associate each context label with its
exact carrier digest, frame, state and local participants, and preserve the
owner map and the historical result's reference. Reading the declaration
would require no external files. Explicit validation would accept the supplied
H5MSM files, map and saved result, verify bytes before reading, and compare
the independently checked facts against the declared context. MolSysMT owns
the readers and correspondence axes. Validate mapped participants and moved
membership across the two carriers even when the map digest is correct. A
separate monomer observation needs its own file, frame, axis and producer.
The derivative stays unavailable with absent value until reevaluation.
Preserve completed-empty results as explicit evaluations.

BindingMT sent the proposed call and exchange responsibilities for PeptideMT
review. The reply refers to the verified paired input and asks for agreement on
the data returned by the paired export validation.
[BindingMT reply in #44](https://git.uibcdf.org/MolI/bindingmt/issues/44#issuecomment-11476).

A local prototype separated the live-MolSys check from carrier-file validation.
It returned detached, ordered native context facts for both saved burial
records. It refused the alternate source label even on the correct carrier,
the changed derivative even with the correct label, an in-memory coordinate
edit with the same labels and axes, a caller-declared analysis, and implicit
file loading. The fixture rechecked all input hashes. **14 tests passed** with
`pytest --receptor=llm`, seven with each Pint unit policy. The run used
BindingMT `510966f836c8e6750a9cfbabc0577c2afc355583` and the same MolSysMT and
PyUnitWizard commits as the paired-input check. The serial cell peaked below
194 MiB sampled group RSS. The prototype and test receipt are retained at
`.molsyssuite/site-interface-next-20261125/p1-candidate-01/`.

### Agreed public burial context check

PeptideMT accepted the call and the returned IDs, producer, source label,
frame, state and ordered participants. The agreed paired exchange keeps
file validation, the MolSysMT map, moved-existing atoms, the saved observation
reference and optional monomer provenance in the PeptideMT export. Two added
controls cover a cross-participant H1 swap with an internally consistent map
and replacement with a distinct saved result for the same original carrier.
[PeptideMT agreement](https://git.uibcdf.org/MolI/bindingmt/issues/44#issuecomment-11477).

`BindingInterface.check_burial_context(molecular_system, source_id=...)`
now checks usable native burial on its original axes. The detached result
includes `record_id`, `analysis_id`, `owner`, `producer`, `definition`,
`source_id`, `structure_index`, `chemical_state_index` and `participants`.
The caller supplies the exact opaque label and its independently bound live
MolSys. The check preserves the saved record and delegates group, state,
radii and geometry queries to the existing MolSysMT-backed check. The paired
validator compares these returned identities with its own declaration.

The public route passed 16 independent checks on the two saved results,
eight per Pint unit policy. The results have different record and analysis
IDs despite matching the same original geometry and ordered participants.
Together with the burial and annotation regressions, 101 checks passed in
the first serial cell. Two existing optional unyt checks initially returned
the missing-backend error in the development environment. Both passed on
targeted rerun using the existing unyt overlay. The first cell peaked below
268 MiB sampled group RSS. Both cells used `pytest --receptor=llm`, the same
provider commits as the paired-input check, and interface source SHA-256
`1692fa9b04667ecf2930d20d1f2ab2951ea9da28bcb147458ab6098f23cd392b`.
Receipts are at `.molsyssuite/site-interface-next-20261125/p1-public-01/`
and `.molsyssuite/site-interface-next-20261125/p1-public-existing-optional/`.
Hosted CI is deferred.

The [installed development check](releases/0.2.0_candidate.md#installed-development-check-for-p1-and-h)
also passed all 16 saved-observation controls from the private wheel built at
`33b5a36`, on the same Pint policies and development providers.

### Independent receiving of the first P1 export

PeptideMT delivered the first P1 exchange in local commit
`aea4c1662fe7108fc047f549c2cb2e6a7a2e839c` over its published P2/P3 main
`688299f`. BindingMT tested a temporary export of that exact producer source,
tree `89275c6451aeeb4fd377a982b718e412b9be557e`, and checked all four manifest
source hashes. The private manifest identifies the 12 files and both saved
observations with SHA-256
`b7bff6450bc720a68ad2033712e30924b99f515ffdfbf92787c8f3deb0d7dda3`.
[PeptideMT delivery](https://git.uibcdf.org/MolI/bindingmt/issues/44#issuecomment-11484).

The public `InterfaceContext.read` and `validate` passed the two positive
cases and five refusals from both locations under each Pint policy. Each
positive report preserved 44 retained atoms, 22 moved atoms, ordered
participants, original record and analysis IDs, the separate monomer
stereochemistry, and pending derivative burial with an absent value.
The five refusals were crossed complex and monomer carriers, crossed burial
bytes, the H1 swap with a matching digest and inverse map, and substitution
with the other result's bytes and label. Four additional checks regenerated
both declarations through `export_interface_context`, saved and reread them,
and matched the original declaration data and observed facts.

Four bounded comparison checks used this same saved pair as a pilot for the
proposed fixed-frame criterion. The independently checked anchor participant
remained fixed after correspondence. MolSysMT's public `structure.get_rmsd`
returned `0.25 nm` on the 22 mapped partner atoms under each Pint policy. The
receiving probe required all 22 atoms and returned unavailable with an absent
value for the 21-atom control before invoking RMSD. The saved burial records
retain their original geometry and identities. Agree this finite comparison
criterion in #44 and record the actual consumer decision.

`pytest --receptor=llm` passed **36 checks** on the delivery, comprising 28
manifest cases, four export round trips and four comparison checks. The
original package hashes held, and the checks blocked SASA, burial and
extraction. Another **12** focused P2/P3 regressions passed on the same
PeptideMT tree, including the shared persistence boundary. The main serial
cell peaked below 185 MiB sampled group RSS. BindingMT was `234445d`, MolSysMT
`be9aadc06` and PyUnitWizard `d9f7b23`. The test, manifest identity and two
receipts are retained under `.molsyssuite/p1-export-receiving-20261125/`.

BindingMT published the independent receiving result on the local producer
commit and endorsed the finite fixed-frame comparison criterion for this pair.
It requested the published P1 revision for exact tree verification and joint
acceptance. The full P1 case with removed and generated atoms and original-only
confidence follows separately.
[BindingMT P1 receipt](https://git.uibcdf.org/MolI/bindingmt/issues/44#issuecomment-11556).

### Published first P1 source and comparison evidence

PeptideMT published the exact tested `aea4c1662fe7108fc047f549c2cb2e6a7a2e839c`
commit on its internal P1 delivery branch. BindingMT verified that the branch
tip `1fa259083983204753beac8da62d59e40787214e` is a direct administrative child
with no file changes. Both published root trees match the tested tree
`89275c6451aeeb4fd377a982b718e412b9be557e`. The four source and reference
files and all 12 private manifest assets match the original receiving hashes.
The existing 36 receiving checks and 12 P2/P3 regressions apply to that tree.
Hosted CI is pending. The published source check is in
`.molsyssuite/after-t1-p1-replies-20261125/p1-published-receiving.json`.
[PeptideMT publication](https://git.uibcdf.org/MolI/bindingmt/issues/44#issuecomment-11571).

BindingMT and PeptideMT accepted the published all-retained P1 case and its
fixed-frame comparison. The complete 22-atom correspondence gives `0.25 nm`.
The incomplete correspondence leaves the comparison unavailable, with no value.
[Joint first P1 decision](https://git.uibcdf.org/MolI/bindingmt/issues/44#issuecomment-11572).

### Remaining full P1 receiving

PeptideMT proposed a second synthetic control for partial lineage maps and
original-only confidence. Its locally checked derivative keeps nominal
chemistry and coordinates while replacing one identity. The proposed map
retains 43 atoms, leaves one original atom without a destination, and leaves
one generated atom without a source. The derivative uses the removed atom's
former index for a different retained atom. This makes index-based transfer
of either original confidence value detectable. Movement and reordering
already have independent coverage in the accepted first P1.
[PeptideMT second P1 proposal](https://git.uibcdf.org/MolI/bindingmt/issues/44#issuecomment-11579).

BindingMT confirmed this control for reviewing lineage and confidence in
isolation and requested the public export with an explicit partial-map profile.
Keep the first profile's reading and validation behavior. A change of
representation has its own admission and evidence.
[BindingMT reply](https://git.uibcdf.org/MolI/bindingmt/issues/44#issuecomment-11583).

The receiving scope checks the following through the public reading and
validation boundary under both Pint unit policies.

- Compare the original and derived axes with the owner maps. Check retained,
  removed and generated members, including the absence of source identity on a
  generated member. Keep moved retained atoms distinct from generated members.
- Check that original-model confidence remains attached to its original context
  even for a retained atom. Keep the separately scoped reference on its own
  identity wherever the export includes it.
- Recheck the affected observation's context and the unavailable derivative
  result. Its value stays absent until an explicit reevaluation. Verify public
  save and readback after relocation, refusal of crossed artifacts or
  contradictory attributions, and preserve the delivered input hashes.

### Independent receiving of the second P1 export

PeptideMT delivered producer `220d4e8ecff920182643558e98cab2a49a08efae`
and the version 2 public call in [BindingMT #44](https://git.uibcdf.org/MolI/bindingmt/issues/44#issuecomment-11593).
The delivery head `30396024b6accb71c4e8df05a3e4c59e36fa6f71` and producer
share tree `3f619b8072fc76cb3915cc4c4293fe630a5e6514`. BindingMT audited a
temporary export of that producer and matched the three declared source
hashes and all 18 assets against manifest SHA-256
`4d27ef87bb5ccdf7fdace61bb3a7ee1d5c0d3ba8fcd15aeebe681db0d8aacb72`.

`pytest --receptor=llm` passed 14 version 2 and four version 1 checks.
`export_interface_context(..., schema_version=2)`, save, read and validate
agree at the original and relocated paths under `nm/ps` and `pm/fs`.
The complete forward and inverse maps retain 43 atoms. Original index 29
has no destination, original 30 maps to derived 29, and derived 43 has
no source. Both original confidence values retain their original address
and provenance. Derived confidence and burial remain unavailable with
`not_evaluated` and an absent value. The separately scoped monomer and
original burial retain their identities. The refusals cover false
retention, crossed attachment, wrong confidence context, crossed carrier
and crossed monomer. The four version 1 round trips retain both original
observations under both policies.

The run used BindingMT `7294264`, PyUnitWizard `d9f7b23` and MolSysMT
`be9aadc06`, with the mapped extension SHA-256
`baf0ea84c0e5bfd9974f9edac54e307962b8772d3ea42e3f3e37270422c096ce`.
The tests blocked extraction, SASA and burial execution. Both the original
artifacts and manifest hashes held. Peak serial group RSS was below
276 MiB. The source export was retired. The test, receipts and Pytest
Receptor events are in `.molsyssuite/t1-installed-20261125/p1-lineage-independent-01/`.
Hosted CI remains pending. BindingMT published the technical receipt for
this saved synthetic lineage profile in [BindingMT #44](https://git.uibcdf.org/MolI/bindingmt/issues/44#issuecomment-11649).
The PeptideMT producer for that run called the former `msm.compose_atom_maps`
in two places. The reply recorded receiving with the relocated provider API
as a PeptideMT compatibility follow-up.
MolSysMT reported to the maintainer a local patch over `30396024` with 14
focused checks passing on each provider generation. Receive the exact
integrated PeptideMT revision before replaying the full saved second P1
package with the relocated provider API.
PeptideMT reported that local candidate `b2d15ea` passed saved P1 and P2
receiving with MolSysMT `98d662b` and `be9aadc06`.
[PeptideMT update](https://git.uibcdf.org/MolI/bindingmt/issues/44#issuecomment-11658).

### Migrated second P1 replay with current MolSysMT

BindingMT fetched the announced PeptideMT producer
`b2d15eabd6e33da4ffe676ee12e990fb51203ef5` and delivery head `536e0aef`.
Both have tree `8eb2d1ecb4e8f001a1f305eac9f67e55700b428b`. The version 2
manifest kept SHA-256 `4d27ef87bb5ccdf7fdace61bb3a7ee1d5c0d3ba8fcd15aeebe681db0d8aacb72`
and all 18 assets matched before and after the run. [Published migration](https://git.uibcdf.org/MolI/bindingmt/issues/44#issuecomment-11718).

The independent repeat ran the same **14 version 2 checks and four version 1
regressions** with `pytest --receptor=llm`. It used BindingMT `3fe543e`,
PeptideMT `b2d15ea`, MolSysMT `98d662ba7a3746e0844fbedd85cc8400d5d27c00`
and PyUnitWizard `d9f7b23`. The tested provider source exposes the compositor
at `molsysmt.element.atom.compose_atom_maps`. The old root entry is absent.
The temporary MolSysMT source export and earlier development provider share
the Rust tree `298cdaead60a5710551d575cb0e30eb04317b319` and toolchain file.
The run used the same mapped extension SHA-256
`baf0ea84c0e5bfd9974f9edac54e307962b8772d3ea42e3f3e37270422c096ce`.
The source export reports `0+unknown` without a build stamp. The exact Git
revision identifies the imported provider source.

Both Pint policies preserved the complete retained, removed and generated
maps, original-only confidence, absent derivative values, and historical
burial and monomer identities. Repeated save/read, relocation and adverse
inputs retained the same results. The serial group peaked below 230 MiB,
and the temporary source exports retired. The commands and receipts are in
`.molsyssuite/t1-installed-20261125/p1-current-provider-01/`. PeptideMT
confirmed joint acceptance on 25 November for this saved exchange and the
tested PeptideMT, MolSysMT and BindingMT revisions.
[Independent receipt](https://git.uibcdf.org/MolI/bindingmt/issues/44#issuecomment-11732)
· [Joint acceptance](https://git.uibcdf.org/MolI/bindingmt/issues/44#issuecomment-11740).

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
| P1: original/derived | Original and derived MolSys/H5MSM; public construction/export calls; retained/removed/generated and moved-existing maps; omissions, representation and original confidence provenance; affected observation and separately scoped reference. | Original observations stay on their context; derivative results name their actual context; generated atoms gain no invented parent identity/confidence; affected missing reevaluation is unavailable, not zero/current. Admission is operation specific. | [First pair jointly accepted](https://git.uibcdf.org/MolI/bindingmt/issues/44#issuecomment-11572). [Migrated second P1 jointly accepted](https://git.uibcdf.org/MolI/bindingmt/issues/44#issuecomment-11740). |
| P2: sequence/source/local | Nonidentity extraction/capping/permutation; actual MolSysMT maps; sequence-relative positions, original chain/residue addresses and local groups; chemical roles independent of generation history. | Map alignment survives reorder/save/read. Terminal groups have null sequence and source-residue fields. Generated core H has a null source-atom field and a core group with sequence and source residue. | Jointly accepted for the three verified synthetic pairs in development source. [BindingMT #44](https://git.uibcdf.org/MolI/bindingmt/issues/44#issuecomment-11418). |
| P3: complete-system views | Full admitted participants/chemistry/occluders, explicit core/terminal atom/group subsets, independent additive sums where valid, coverage/denominator and partition/overlap policy. | Views preserve the fixed full calculation and its original contributors, with no silent population change/recalculation. Covalent caps remain in their participant. No automatic cap penalty/exclusion or affinity claim. | Jointly accepted at the published source with the exact saved reference. |
| K/N information boundary | Actual separate permitted-site and no-supplied-localization requests plus public exported/submitted population, held-out reference and independent expectations. | N inherits no localization from reference, K, prior poses/contacts/crops/restraints or viewer state. Preserve requested/exported/executed facts separately. | [Pre-provider exchange jointly accepted](https://git.uibcdf.org/MolI/bindingmt/issues/43#issuecomment-11738) in BindingSite #43. |
| Comparison | Two poses of one pair with observable, criterion, frame, coverage/normalization; changed-criterion/coverage/partner adversary and meaningful/unsupported outcome. | Admit the particular comparison; unavailable is not zero. Structural descriptors, model confidence and affinity retain separate meanings. | [Jointly accepted](https://git.uibcdf.org/MolI/bindingmt/issues/44#issuecomment-11572) for the first pair's fixed-frame RMSD and incomplete-axis control. |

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
