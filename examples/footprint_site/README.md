# From observed contacts to an explicit site hypothesis

**Draft for the recovered development increment.** Final qualification remains
incomplete. Both literal snippets below are prepared but **not yet executed**;
original source-test passes are separate evidence. See the
[continuity checkpoint](../../devguide/checkpoints/2026-11-19_forgejo_continuity.md)
for current Forgejo work and the new workspace. GitHub access remains prohibited.

A contact footprint records atoms observed under a particular criterion. You can
explicitly interpret those atoms as a new candidate binding region while retaining
the complete original observation. The original footprint and Interface stay intact;
the new hypothesis has unknown binding support.

This development-source example uses an actual saved footprint from the frozen
four-ion software control. Run from the checkout root, with a new output path:

```python
import bindingmt as bmt

footprint = bmt.ContactFootprint.read(
    'tests/data/site_footprint_compat/20261115/F-native.json',
    experimental=True,
)
site = footprint.to_binding_site(
    source={'owner': 'my-project', 'id': 'footprint-native-control'},
    claim='Candidate association region over these observed contact atoms',
    reason='Use the observed members as an explicitly stated regional hypothesis',
    name='Observed-members hypothesis',
)
assert site.views[0]['payload']['source_indices'] == [2]
assert site.inspect()['binding_support'] == 'unknown'
site.save('observed-members.binding-site.json')
print(site.describe())
```

Use the source id originally supplied to the interface calculation/projection.
Source ownership and an optional revision remain your declarations; this operation
does not authenticate an asset. A claim and reason make the interpretation explicit.
An evaluated-empty footprint supplies no observed members for this operation and
raises a structured error. Keep that empty observation or independently declare
the hypothesis you intend.

Source atom indices are preserved even when local indices differ. The hypothesis
is scoped to the recorded original structure. Its source chemical state remains
unknown: a local calculation's state number does not prove a source-state map.
The exact original known/unknown state, context, quantities, criterion and all
contributors remain available in `site.footprint_origin['record']`.

The new declaration uses experimental Site **0.5**, later than the `0.1.0` tag.
Current readers validate its required contact origin; older readers refuse it.
You can inspect it later without the molecular source, originating engine,
optional owner or external assets:

```python
import bindingmt as bmt

saved = bmt.BindingSite.read('observed-members.binding-site.json', experimental=True)
original = bmt.ContactFootprint.from_dict(saved.footprint_origin['record'], experimental=True)
assert original.source_atom_indices == [2]
assert saved.inspect()['footprint_origin']['current_assessment'] == 'not_performed'
print(saved.describe())
```

Reading keeps the original evidence historical. A later `resolve_region` or
`to_search_domain` is an explicit application of this new fixed-membership
hypothesis and keeps those operations' molecular checks and assumptions. It does
not renew the original contact finding. Defining a region, observing contacts and
establishing biological binding remain separate scientific steps.

The same public conversion accepts the independently readable reported-contact
footprints from the [preserved-analysis example](../preserved_interface/README.md).
See the [receiving contract](../../devguide/binding_site_footprint_interpretation.md)
for exact inputs, limits and evidence. The existing
[Site-to-interface walkthrough](../site_interface/README.md) starts in the other
direction and computes contacts/burial through MolSysMT.
