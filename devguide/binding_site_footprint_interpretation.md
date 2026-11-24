# Explicit contact-footprint interpretation as a BindingSite

Owners: BindingMT #111 and #112. Admission: 2026-11-15, before implementation.
Status: **local source and SDK qualification complete in MolI_dev@3.14**.

The [23 November validation checkpoint](checkpoints/2026-11-23_footprint_site.md) records
447 pm/fs application passes, 63 SDK-staged cases under each policy, 18 cold
reads and both literal examples under both policies. The historical section
below retains its original source, binary, outcomes and limits. Independent
owner, installed-package and public receiving keep their own evidence.

## Accepted workflow and boundaries

Implementation-plan #112 section 14 explicitly retains a later public
footprint-to-BindingSite convenience once the actual declaration and footprint
APIs exist. Both now exist, including original native and optional reported
footprints. The maintainer requests continuing both plans. Select this local
workflow while the independent TopoMT #199, PharmacophoreMT #226 and PeptideMT
#60 owner inputs remain pending. It does not admit those foreign workflows.

`ContactFootprint.to_binding_site(*, source, claim, reason, name=None)` creates
a **new caller-interpreted hypothesis** over exactly the nonempty observed source
atom indices. The caller explicitly supplies the source owner/id, optional revision, claim
and interpretation reason. The declared source id must equal the footprint's
recorded source id; matching text is not source authentication.

The result is separate from the original footprint and parent Interface. It
preserves their exact identities, original quantities, criteria, witnesses,
source/local axes, state/context and historical checks without molecular calls,
provider imports, asset lookup or current-use reassessment. It performs no
contact detection, binding inference, geometry construction or chemical repair.
Binding support remains unknown; a criterion-bound footprint is not automatically
a complete functional binding site. An evaluated-empty footprint refuses this
construction instead of fabricating an observed region.

## Public and wire decisions

The result uses experimental BindingSite **0.5**, with the existing single atom
membership view/`declared_members` role plus a required `footprint_origin` object.
That object holds the complete actual Footprint 0.1/0.2 record and original
caller claim/reason. The shared existing ContactFootprint reader validates it;
no second contact codec is introduced. Embedding the exact core record preserves
all contributor and quantity meaning when no optional owner/asset is available.
No molecular coordinates/trajectory or native ZIP is introduced.

The initial derivation points directly to the exact footprint id/digest with
kind `footprint_interpretation`; it creates no references to inaccessible
intermediate Site objects. The first criterion explicitly records exact observed
source membership and the footprint reference. Existing public definition/evidence
revisions retain that original footprint/interpretation while using their normal
immediate Site parent. `copy`, save/read and JSON-key reorder preserve meaning.
The Site ID must differ from the IDs of the original footprint and its source
interface. Both known IDs are invalid as immediate Site revision parents or
annotation definition references. These checks use the embedded origin and
leave references to other records subject to the normal offline validation.
See the [lineage regression checkpoint](checkpoints/2026-11-23_site_origin_lineage.md).
Versions 0.1–0.4 retain their fields/readers; the real previous reader must reject
0.5. No implicit migration or shared schema freeze occurs.

Membership follows the original **source** indices, never the separately aligned
local indices. Scope is the recorded original source structure. Chemical-state
indices remain **unknown in the new declaration**: a native calculation's local
state index is not a source-state transport proof. The entire original known/
unknown state and applicability context stays in the embedded observation.
This profile does not infer a state map, broaden to other structures/states,
or promote a historical check to current applicability.

Source and interpretation are required even for an already checked footprint.
The first profile bounds the embedded original serialized footprint to 2 MiB;
unqualified larger origins refuse explicitly. No user extension can replace
required origin semantics. The result's existing fresh `resolve_region` and
placement operations keep their own molecular checks/caller preconditions;
they apply a new fixed-membership hypothesis, not a renewed contact finding.

The [reported Site application checkpoint](checkpoints/2026-11-24_reported_site_application.md)
exercises that boundary on the three saved reported cases. It verifies the
projected atom membership, independently derived enclosure and offline readback
through the existing public methods under nm/ps and pm/fs.

## Required receiving before delivery

Use actual native MolSysMT contact results, including a public owner-produced
nonidentity map and source-structure/local-structure distinction. Independently
check source membership, unknown new state scope, all original provenance and
new declaration identity. Receive the actual frozen optional-owner-derived A/B,
empty and mixed-group footprint corpus without importing the optional owner.

Qualify explicit positive/empty/invalid-source/claim/reason controls, save/read,
copy/revision, resealed contradictory origins/members/scopes/parents, sorted JSON,
ordinary and pm/fs plus unyt record reading, and original resource/process error
identity. A fresh blocked-provider/molecular reader must inspect actual emitted
0.5 records, preserving the original footprint bytes/producer. Exercise fresh
native region use separately; no current-contact or scientific binding claim is
made. Run applicable source/support/resources/report and committed-export gates.

## External coordination now received

The new [central #195 acceptance](https://github.com/uibcdf/bindingmt/issues/112#issuecomment-6906333033)
at MolSysSuite `8f76336c25f2974ae632fd486b65c9ddd10fd4bd` accepts the previously
delivered molecular/native/correction/example/optional T0/T1 source profiles
within their existing limits. #204 records the TopoMT relationship as optional
`runtime-integration`, without inventing a package extra/public floor. This is
source/shared disposition, not this new bridge's receiving or actual PeptideMT
adoption. It changes no local caller/SDK/install or scientific execution policy.

## Local implementation and paused receiving — 2026-11-15

The 63-case guard is `tests/test_site_footprint.py`. Actual four-ion MolSysMT
operations use original source atom 2/structure 1 and an independently permuted
local atom 0/structure 0. The new hypothesis retains original membership/scope,
while its declaration leaves chemical-state transport unknown. Optional reported
A/B/mixed inputs come from the separately frozen actual owner-derived records;
empty observations refuse. New records point directly to the actual footprint.
Definition/evidence revisions preserve the origin and cannot reuse its record ID.
Detached `footprint_origin` and inspection distinguish the retained observation
from added annotations; `evidence_count` includes that observation.

| Receiving population | Disposition |
| --- | --- |
| Final core/new bridge, ordinary and pm/fs | 347 cases pass per policy, including all 63 new cases; current runtime/input hashes match the final receipts. |
| Final native selection/region/application/domain/walkthrough, ordinary | 447 pass, four original Pint/NumPy shape deprecation warnings; source/input hashes match. |
| Same complete application selection, pm/fs | Pending; not run on final source. |
| Official SDK support pair | Earlier 62-case selections pass; final 63-case normal/pm-fs selections pending. |
| Independent blocked-provider reader | Earlier 18 reads pass; repeat after final inspection/identity refinements pending. |
| Actual previous source reader | Exported `a17e6f3` rejects all six unchanged frozen Site 0.5 inputs; generated stamp is separately identified, no installed-reader claim. |
| Both literal example snippets | Prepared, not executed; pending. |

Ten actual emitted records and their original manifest remain frozen under
`tests/data/site_footprint_compat/20261115/`. Their writer precedes final
inspection/identity guards; later receiving is not their production. Three
unsuccessful setup/producer attempts remain failed and retained. The separate
fourth producer supplies this frozen corpus. No original input is regenerated.
`devtools/conda-build/resources.toml` declares the new runtime helper and the
exact two unshipped helpers/eleven data inputs; support stays out of runtime.

The checkpoint's machine ledger and compressed evidence preserve exact sources,
native digest, units, commands, outcomes, resource controls and task custody.
All owned scientific groups are terminal. Until explicit resumption, perform
only this offline documentation/resource/export closeout. Next finish the
pending finite receiving serially, then update this contract and both plans
before any permitted issue synchronization/publication. Full #111/#112, hosted,
installed/public/platform/final-pair and scientific-method accuracy gates remain
independent; no new tag, release, installation or native build is selected.
