# Native BindingInterface record scope — 2026-11-23

[BindingMT #96](https://git.uibcdf.org/MolI/bindingmt/issues/96) records the
saved-reader correction under [Interface receiving #44](https://git.uibcdf.org/MolI/bindingmt/issues/44).
Native contact and burial records retain their original participants, group
order and contexts in the displayed declaration. A question revision keeps
those fields and the saved analysis. The reader rejects disagreement with
the embedded claim for native versions 0.2 and 0.3. Other authorities and
record versions keep their own validation. See the
[revision contract](../binding_interface_data_core.md).

## Verification

At `db69e8a` the actual frozen contact Interface `I-native.json` admitted
each of three changes to its outer scope after recalculating its content digest.
The regression uses both native records emitted by the existing four-ion
walkthrough and tests initial and question-revised records. It changes the
participant's source ID, group order or calculation context. Each case
preserves the analysis and restores a valid control before attempting to read
the changed record. All twelve cases reproduced the acceptance defect before
the fix. The corrected reader reports the affected field. Existing versions,
frozen record bytes and native calculation calls are unchanged.

The representative source selection passed 306 cases under each of the
nm/ps and pm/fs policies. It covers the public walkthrough, contacts, burial,
core saved Interfaces, footprint interpretation and independent preserved
TopoMT records.

The walkthrough passed 29 tests with official SDK-staged support under each
policy. The supplemental source selection passed 269 tests per complete
policy, covering annotations, participant selection, contact options and
JSON-key order. The first supplemental attempt retained eight failures in
the length/time-only configuration and exposed an incorrect launcher
assumption about importing PharmacophoreMT. Its retry supplies the documented
complete policy and records the actual provider source. The isolated
[diagnostic check](https://git.uibcdf.org/MolI/pharmacophoremt/issues/87#issuecomment-11042)
confirmed the failure without the angle standard and successful construction
when radians is supplied. That provider disposition remains pending.

The [receipt](2026-11-23_native_interface_scope_receipt.json) records source
and input hashes, exact selectors, the mapped MolSysMT binary, staged support
and actual resource outcomes. The checks ran sequentially with one CPU
and a 13 GiB monitored reserve. Peak sampled group RSS was below 404 MiB.
The SDK retired its fixtures and import entries. Hosted and packaged delivery
retain their separate evidence requirements.

## Owner handoff

The verified saved-reader evidence and exact four owner questions are on
[TopoMT #73](https://git.uibcdf.org/MolI/topomt/issues/73#issuecomment-11037).
The first saved Site case awaits its supported input and reader, original
source membership, first application and historical attribution decisions.
PharmacophoreMT #86 and PeptideMT #15 were still awaiting owner replies at
the issue check. Continue on the first accepted exact case through
[BindingSite #43](https://git.uibcdf.org/MolI/bindingmt/issues/43) or
[BindingInterface #44](https://git.uibcdf.org/MolI/bindingmt/issues/44).
