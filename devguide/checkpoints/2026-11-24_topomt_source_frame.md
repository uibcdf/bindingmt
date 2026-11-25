# Retain the verified source frame through TopoMT box use — 2026-11-24

The TopoMT #73 archive supplies the original H5MSM and saved provider bundle.
The bundle contains the submitted PDB and original result records. The
supplied artifact set contains no prepared PDBQT for the exact case with its
preparation and writer correspondence. The final positive prepared-payload
check for this case remains open under [BindingSite #43](https://git.uibcdf.org/MolI/bindingmt/issues/43).
[Provider disposition](https://git.uibcdf.org/MolI/topomt/src/commit/04e71ad0a09f8352d8d3b2e051146a2481477a82/devguide/archive/bindingmt_saved_pocketeer_receiving.md)

## Source-frame witness at actual use

BindingMT `af8958a` verified the original source when capturing the box.
After placement, changing a detector-input atom outside the 84 fixed members
left the existing member-position check satisfied. The actual public problem
constructor and backend-box export both admitted that changed source.

The source-bound TopoMT placement now emits `site_domain_application` 0.2.
It records the positional SHA-256 of the original selected frame in full
source atom order, using the same canonical nanometer coordinates as the
member witness. These witnesses use MolSysMT's native `Structures.get_coordinates`
to avoid a round trip through the session's display standard. Actual problem
construction and backend export check the frame digest again. Final
staged-payload admission uses the same actual-input check.
The witness covers positions on the selected frame. Owner recovery, atom
correspondence and consistent chemistry retain their separate authority.

The earlier TopoMT-derived 0.1 box remains readable as history. Its live
use needs a recapture through `to_search_domain` with the original bundle.
Independent native member and declared geometry applications continue under
their respective admitted contracts.
[Native application contract](../binding_site_application.md)

## Verification

At `af8958a26708a445fa843c1dde27eaaf561e4981`, both new mutation regression
cases failed because no error was raised. After the correction, the complete
selection `tests/test_site_topomt.py tests/test_site_application.py
tests/test_site_footprint.py` passed **261 checks under each of nm/ps and
pm/fs**, using `pytest --receptor=llm`. It covers both newly guarded public
boundaries, older record reading and recapture, and the existing prepared
writer and containment tests on their separate software controls. Each run
retained two previously observed Pint/NumPy shape deprecation warnings.

The first full-frame implementation passed both independent policies and
refused an unchanged source in a cross-policy replay. `msm.get` had
standardized the coordinates before the hash converted them back to nm.
The native reader correction keeps exact digests stable in both policy
directions. An independent export of `af8958a` produced a genuine 0.1 box
that the current reader accepted as history and refused for live use until
recapture. That run also verified a recaptured nm/ps box under pm/fs.

The final tests used `MolI_dev@3.14`, TopoMT `04e71ad`, MolSysMT `be9aadc06`
and PyUnitWizard `4b68ca4e`. The adapter archive and native extension match
the [preceding source receipt](2026-11-24_topomt_site_application.md#verification).
The changed application source SHA-256 was
`622c1f39fc12ac6e8bc0e579f50367d2b44f5a33a23648226f2486ce1768f367`.
The supplemental test file SHA-256 was
`aefcbc65e85d9126cf4afeae34f40a97611b3b645cb9c36d07a48e53a46abd6d`.
The serial cells used one logical CPU and one worker, peaked below 357 MiB
sampled owned RSS, and monitored a 13 GiB available-memory stop threshold.
Raw attempts and source receipts are under
`.molsyssuite/site-topomt-source-frame-20261124/`.

## Exact normalized input and preparation preflight — 2026-11-24

The public TopoMT reader recovered the admitted archive again.
`BindingSite.from_topomt`, `to_search_domain` and `DockingProblem` supplied
the original-to-normalized correspondence. The source structure at index 1
became structure 0, with chemical state 0 and the full native 745-atom axis.
All 84 fixed members kept their indices. A new H5MSM written and read through
MolSysMT preserved the atom axis, chemistry inventory and bitwise-equal
coordinates in nm. Both policy cells recovered the same coordinate array,
with SHA-256 `aa58e7166cea887a543a535fa45cdd5c66f8ef214ceab90284a40888cee84867`
over little-endian float64 values. The owner archive, original H5MSM and
provider bundle retained their original hashes.

| Pint session policy | Saved normalized H5MSM SHA-256 |
| --- | --- |
| nm/ps | `3447eea021d520e8dab4684f6d06f73c9fa3a5ba848f2bcdb5c365f5897ede39` |
| pm/fs | `52d7146fd12ec7aefd22cbcb90f552ea83bac916a2a859b7128f2de7c78d7b4c` |

The normalized input has partial connectivity with 661 bonds, zero explicit
hydrogens and absent partial charges and AutoDock types. The public
`prepare_receptor` call refused the unassigned input in both policy cells.
MolSysMT's public residue coverage report assessed the 80 protein groups.
Of those groups, 78 completed the bounded comparison and two lacked heavy
atoms. THR at local group 19 (residue label 18) lacked two, and ARG at local
group 33 (label 32) lacked six. The public strict native heavy-atom
preflight reported both groups as unassessed because validated placement of
multiple missing side-chain atoms is unavailable. Its report returned
`status="unchanged"` and no generated atoms. The normalized input stayed
intact. [Provider evidence on MolSysMT #48](https://git.uibcdf.org/MolI/molsysmt/issues/48#issuecomment-11359).

All fixed Site members are within the 630-atom protein selection. Neither
incomplete group contributes a fixed Site member. Any narrower preparation
scope requires a declared input and explicit receiving decision. The exact
T1 check still needs an independently identified prepared system and the
exact writer bytes. The observed coordinates of all 84 members must survive
with direct identities through normalization, any owner completion and
selection stages, and the writer. The final check evaluates the positions
read from those bytes against the exported box. Resume with a supported
provider preparation profile or a separately approved derivative under
[BindingSite #43](https://git.uibcdf.org/MolI/bindingmt/issues/43).

The checks used BindingMT `104f6f575e8e4396b290c03e413df4ce8429e0e6`,
TopoMT `04e71ad0a09f8352d8d3b2e051146a2481477a82`, MolSysMT
`be9aadc06bdb6e5ad2da3dcf35736a24d6ac0b44` and PyUnitWizard
`1cdc88fd3ef7997e49904a8a0bd5c7bad95e93e3` in `MolI_dev@3.14`.
Scripts, receipts, normalized files and owner diagnostics are under
`.molsyssuite/site-t1-normalized-20261124/` in the two policy cells,
`chemistry-coverage` and `native-heavy-preflight`. The serial checks ran
on one logical CPU, peaked below 193 MiB sampled group RSS and experienced
no resource interruption. This is local source evidence through normalized
readback and the preparation refusal. Hosted CI is skipped for this checkpoint.

## Source gaps and separate prepared-source preflight

The parent `2pk4.pdb` in TopoMT's historical source package has SHA-256
`491d6fc18883b7b3f82c8b9c85023129a7390c7120ba94eb16b199801f2ee1c1`.
Both incomplete side-chain inventories match the parent PDB, the full saved
carrier and the normalized H5MSM. The missing names are absent even when all
parent PDB alternate-location rows are counted. The omissions predate
BindingMT normalization.

The local groups 19 and 33 contain ten atoms and no fixed Site member.
Omitting these groups would retain all 84 Site members and sever four stored
covalent bonds, at group boundaries `18–19`, `19–20`, `32–33` and `33–34`.
The read-only check queried stored bonds through MolSysMT with missing-bond
inference disabled. The owner issue records the observation. Retain the current
case scope until a mapped preparation or a separately admitted case is agreed.
[MolSysMT #48](https://git.uibcdf.org/MolI/molsysmt/issues/48#issuecomment-11447).

We also checked the independent, historically chemically prepared Pocketeer
source in TopoMT's [PharmacophoreMT handoff archive](https://git.uibcdf.org/MolI/topomt/src/commit/04e71ad0a09f8352d8d3b2e051146a2481477a82/devguide/pocketeer/pharmacophore_handoff_checkpoint.md).
The saved `nm/ps` carrier hash is
`c967e3f15cdb5a5401ab016588aa1cf886675083ab750ea8fbd0008eabff8580`.
The public saved reader recovered run
`7fcbeed17628286c37e3a86c5fa38603ee9288901080aea367d8807236036688`.
BindingMT used its 408 fixed members on frame 1, state 0 and verified that
their original positions lie within the enclosing box. The 4,047-atom source
declares complete connectivity and lacks stored partial charges and
AutoDock atom types. This gives a separate source-bound geometry control.
The exact prepared writer payload and the decision to admit this profile
remain separate from the 84-member case.

Both probes used BindingMT `46347a4`, MolSysMT `be9aadc06` and TopoMT
`04e71ad` in `MolI_dev@3.14`. Both preserved the input hashes. The bounded
cells peaked below 263 MiB sampled group RSS and used one logical CPU.
Their receipts and commands are in `.molsyssuite/t1-scope-review-20261124/`.
Hosted CI is skipped for this documentation checkpoint.

## Receive the exact mapped 2PK4 derivative — 2026-11-25

MolSysMT supplied a prepared protein-only derivative of the original TopoMT
case, along with the three native carriers, direct correspondence, owner
reports and the actual PDBQT. BindingMT verified the attached ZIP SHA-256
`18a2855b097464821d86e3b9071c480f0f5a998081ad54256b2b0ae35a260a59`, all 16
manifest-file hashes and the original TopoMT archive, source and bundle hashes.
[BindingMT #43 delivery](https://git.uibcdf.org/MolI/bindingmt/issues/43#issuecomment-11497)
· [MolSysMT method and scope](https://git.uibcdf.org/MolI/molsysmt/issues/48#issuecomment-11500).

All three native derivatives retained the exact identities and positions of
630 directly mapped original atoms. The stages left 638 atoms after the
heavy repair, 1,218 in the assigned preparation input and 799 in the reduced
receptor. The ordered 84 fixed members map directly to distinct written rows.
The existing BindingMT writer regenerated **byte-identical** PDBQT from the
assigned H5MSM in both `nm/ps` and `pm/fs`, SHA-256
`2da90e1c0fd16a9023096b57a4c281272cc8b98291213172c65acdd10de90b50`.
The MolSysMT reader recovered all 84 positions to the expected three-decimal
angstrom precision. The nearest box face was approximately 1 Å away.

The four independent checks at BindingMT `ad6a353`, TopoMT `04e71ad`, MolSysMT
`be9aadc06` and PyUnitWizard `d9f7b23` passed under `pytest --receptor=llm`.
The local MolSysMT extension was
`baf0ea84c0e5bfd9974f9edac54e307962b8772d3ea42e3f3e37270422c096ce`.
Both runs reproduced the current staging refusal. The validator requires the
actual preparation report to start on the original 745-atom normalized
axis. The actual 799-atom prepared receptor instead starts its final native
projection on the 1,218-atom assigned input. This is a missing BindingMT
admission route for the verified report sequence.

### Staged prototype and remaining integration

A disposable BindingMT source export tried an explicit owner map from the
original normalized axis to the assigned preparation input. For the admitted
source-bound TopoMT 0.2 recipe, the staging validator composed that map with
the actual final preparation projection and actual writer report through
MolSysMT. The source-frame witness, direct member correspondence, actual
payload digest and written containment checks ran through normal staging.
Both policies accepted the delivered bytes. Both refused a structurally
consistent map that swapped two fixed members and contradicted their
full-precision geometry. The corrected prototype passed four tests. The
initial attempt stopped at the import-origin assertion because the editable
package was used. Explicitly importing from the temporary export resolved it.

Production integration needs an explicit live prepared receptor and its owner
prefix map alongside the original DockingProblem source. Keep the original
source for box and state replay. At use, validate the map endpoints and
retained identities, compose the actual preparation and writer reports,
and check the exact payload. The normal entry point and historical receipt
need to preserve the distinction between the source and prepared input.
The prototype did not change production source. T1 remains open in
[BindingMT #43](https://git.uibcdf.org/MolI/bindingmt/issues/43).

The bounded serial cells peaked below 342 MiB sampled group RSS. The files,
commands, failed attempt, corrected prototype and receipts are under
`.molsyssuite/t1-prepared-receiving-20261125/`. No preparation modeling or
docking engine ran during the receiving cells. Hosted CI is deferred.

### Production mapped-receptor admission

The normal `DockingProblem` and `dock` path accepts an explicit live
`prepared_receptor` with its `receptor_preparation_map` on the source-bound
TopoMT 0.2 profile. The problem's original receptor and selected structure
still bind the box. The owner map starts on the normalized original axis
and ends on the input used for native receptor preparation. The problem
record retains the detached map and the prepared declaration's digest.
Reconstruction requires the live prepared receptor, and actual staging
checks the current original source, map endpoints, direct support identity,
full-precision support positions, written positions and the actual payload
digest. MolSysMT owns map composition and PDBQT readback.

At parent `a1dc2ab` with the production changes, four independent controls
ran the public problem reconstruction and `dock` entry point under Pint
`nm/ps` and `pm/fs`. The admitted staged payload in both cases had SHA-256
`2da90e1c0fd16a9023096b57a4c281272cc8b98291213172c65acdd10de90b50` and mapped
all 84 fixed original members to distinct rows. The crossed-map control
refused before the engine boundary under both policies. A software sentinel
marked the engine entry. Exact provider commits and carrier hashes match
the independent receipt above.

Thirty-six focused problem, TopoMT and native staging regressions passed.
The combined attempt reached the owned RSS ceiling during a cold reader.
The complete selection then passed in separate serial cells with the same
ceiling. The focused receipt, complete admitted map and pytest logs are
in `.molsyssuite/t1-prepared-receiving-20261125/production-02/` and the three
`regressions-*` cells. Hosted CI is deferred. BindingMT recorded its finite
T1 source acceptance. #43 stays open for K/N and shared closeout.
[T1 source acceptance](https://git.uibcdf.org/MolI/bindingmt/issues/43#issuecomment-11555).

The [installed development check](../releases/0.2.0_candidate.md#installed-development-check-for-mapped-t1)
passed the same four T1 public-path controls from the wheel at `7e87100`.
Its admitted payload digest, box and 84 written indices match the source
receipt on both unit policies.
