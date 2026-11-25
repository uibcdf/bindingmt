# Saved regional pharmacophore association

[BindingMT #43](https://git.uibcdf.org/MolI/bindingmt/issues/43) owns reception.
[PharmacophoreMT #86](https://git.uibcdf.org/MolI/pharmacophoremt/issues/86#issuecomment-11176)
supplied the analytical three-atom water case at `d16d9a5`, with the original
Site, regions, native inventory, hypothesis and attribution.

## Associate the saved outputs

The application first saves the original Site and its region projection. It
uses PharmacophoreMT to capture the explicitly declared recognition context
and save its inventory and the selected hypothesis. For the supplied case,
`observation.json` carries the original attribution.

```python
import json
from pathlib import Path

import bindingmt as bmt

packet = Path('case-h')
observation = json.loads((packet / 'observation.json').read_text())
site = bmt.BindingSite.read(packet / 'site-S0.json', experimental=True)
associated = site.with_pharmacophore(
    site_file=packet / 'site-S0.json',
    region_file=packet / 'region-source.json',
    inventory_file=packet / 'inventory.json',
    hypothesis_file=packet / 'hypothesis-H.json',
    recognition_policy='expand_to_complete_participants',
    attribution=observation['attribution'],
    reason='Retain the selected projection for the recorded region',
)
associated.save('site-S1.json')
restored = bmt.BindingSite.read('site-S1.json', experimental=True)
reference = restored.pharmacophore_association['artifacts']['hypothesis']
hypothesis = restored.load_pharmacophore(packet / 'hypothesis-H.json')
```

The regional profile admits complete nonempty atom membership. Declare
`expand_to_complete_participants` when the owner evaluated a broader context
than that region. The retained features touch the original region and keep
their target and source atom indices. The context expansion is a record of
the caller's policy. The Site definition and binding support keep their
original meaning. Both source and target have at most 256 atoms. The profile
admits at most 64 features and 2 MiB per saved artifact.

For a mapped region, pass `recognition_source_sha256` for the prepared target
artifact. The original region uses the Site's source revision as the SHA-256.
The digest must match the native inventory's declared parent. The caller owns
the association between the original and target molecular artifacts. The
region reader verifies the saved correspondence. The attachment checks the
native hypothesis against the captured inventory, including ordered feature
axes and typed geometry, and preserves coverage and original producer facts.
PharmacophoreMT owns recognition, projection and interpretation of native
hypothesis fields.

## Historical replay

The optional extension preserves the original region record and the four
artifact names, lengths and SHA-256 digests. A later definition revision
retains that original association. Reading the Site only validates its saved
record, without importing the provider or accessing any referenced file.
Inspection reports `current_assessment='not_performed'` and
`asset_access='not_checked'`. An explicit `load_pharmacophore` reads the exact
local hypothesis through its owner. An absent file returns `None` and the
reference remains available. A different payload is refused before decoding.
The URI is historical metadata. Current molecular applicability after a
coordinate, state or correspondence change needs a fresh assessment.

## Evidence and remaining scope

The source fixture, saved artifacts and original expectations stay with
[PharmacophoreMT's case](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/d16d9a546f06cf395639808235ed8f4c0ca1d4b2/devguide/archive/binding_site_regional_case.md).
The BindingMT regression uses the exact provider bytes and checks the
association, offline Site reading, explicit native loading, missing/altered
asset handling, detached definition revisions and wrong geometry or mapping.
The successful mapped case produces separate native outputs for the publicly
permuted synthetic source. Its retained target indices `[2, 1]` correspond to
source `[1, 0]`. The provider's original files keep their hashes. Hosts without
the sibling checkout can supply the same directory and H5MSM with
`BINDINGMT_PHARMACOPHOREMT_CASE_H` and `BINDINGMT_PHARMACOPHOREMT_CASE_H_SOURCE`.

The complete selected source run passed **205 tests per policy** with
`pytest --receptor=llm`. It covered `test_site_pharmacophore.py`,
`test_binding_site.py`, `test_site_region.py`, `test_site_topomt.py` and
`test_binding_interface.py`. Both Pint policies supplied the complete
standards, with `nm/ps` or `pm/fs` for length and time.

The runs used BindingMT parent `162b9d3` with these changes,
PharmacophoreMT `d16d9a546f06cf395639808235ed8f4c0ca1d4b2`,
MolSysMT `be9aadc06` and PyUnitWizard `4b68ca4e` in `MolI_dev@3.14`.
The mapped MolSysMT extension SHA-256 was
`baf0ea84c0e5bfd9974f9edac54e307962b8772d3ea42e3f3e37270422c096ce`.
The tested association module SHA-256 was
`b0f7490173cfa14c2057931dc6af4a0f4db13e295529c2c8c520fc33b5ba761e`.
The immutable owner `observation.json` digest is
`ceca608b28656b7a42e99173fcbc9bf421d767fb845cd52254a2a13f8edb7fb8`.
Serial cells used one CPU and one native thread. They peaked below 418 MiB
sampled group RSS with a monitored 13 GiB available-memory reserve. Raw runs
are under `.molsyssuite/site-case-h-intake-20261124/`. The evidence is local
source receiving. Installed and hosted validation have their own gates.

## Cross-policy replay and complementary native controls

The saved association now checks the owner capture schema, Cartesian policy,
integer atom count and frame/state indices, and unique evaluated families.
The five adverse tests altered one field each and recomputed the outer digest.
All five passed through the reader at `8e6dc1d`. The corrected reader refuses
them before any owner access.

The targeted source cell passed **73 tests** with `pytest --receptor=llm` in
`MolI_dev@3.14`. It included `tests/test_site_pharmacophore.py`,
`tests/test_binding_site.py` and the three selected native controls in
`test_interface_characterization_annotation.py` and `test_interface_ionic.py`.
The two new replay cases save under one complete Pint policy and read the same
Site and exact hypothesis under the other. The region, record and hypothesis
quantities survive both directions. Feature recognition is blocked during
replay, and the application policy retains its authority. The separately
saved owner-native fixtures preserve a required zero-weight site and an
excluded-volume veto. These fixtures exercise the owner decision and native
save/read boundary; the regional case still uses the one supplied projection.

The run used PharmacophoreMT `d16d9a5`, MolSysMT `be9aadc06`, PyUnitWizard
`4b68ca4e` and the same mapped MolSysMT binary identified above. The changed
association module SHA-256 was
`5884e15dc227267a260d396da8a2c8b75b9e8e66178a71b59d58e616d277c124`.
One logical CPU and one native thread peaked near 307 MiB sampled group RSS.
The monitored available-memory reserve was 13 GiB. Raw receipts, including the
five failing results before the correction, remain in
`.molsyssuite/site-case-h-replay-20261124/`.

## BindingMT acceptance of the finite Case H handoff

BindingMT accepts the exercised public association and replay boundary. The
latest receiving check verified all eight source and packet file hashes against
PharmacophoreMT `d16d9a546f06cf395639808235ed8f4c0ca1d4b2` in Forgejo.
`tests/test_site_pharmacophore.py` passed **11 tests** with `pytest --receptor=llm`
at BindingMT `6c1123c`, PharmacophoreMT `1d3cbef`, MolSysMT `be9aadc06`
and PyUnitWizard `d9f7b23` in `MolI_dev@3.14`. The saved association and
exact hypothesis replayed under the two Pint policies. Incompatible maps,
inventory geometry and capture records were refused. The provider input
hashes held after execution.

The serial cell peaked below 259 MiB sampled group RSS. Source hashes, the
selection and execution receipts are under
`.molsyssuite/site-h-interface-p3-20261124/`. PharmacophoreMT supplied and closed
its producer case.
[PharmacophoreMT delivery](https://git.uibcdf.org/MolI/pharmacophoremt/issues/86#issuecomment-11176).

## Joint Case H acceptance and Python consumer adoption

Both teams accepted the finite Case H handoff. PharmacophoreMT saved S1 in
`nm/ps`, reread it in `pm/fs`, explicitly loaded the unchanged native
hypothesis through `BindingSite.load_pharmacophore` and registered and displayed
that model through its addon. The Python receipt preserves source region
`[1]`, recognition context `[0, 1, 2]` and donor `[1, 0]`. Recognition stayed
blocked, and overlay removal preserved the original system and a caller-owned
shape. [PharmacophoreMT consumer evidence](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/a3869d48132f9f5832abfe753372455133b897be/devguide/archive/binding_site_regional_case.md#bindingmt-acceptance-and-pharmacophoremt-consumer-check--2026-11-24).

BindingMT verified the published consumer report and the exact issue
readback. The accepted scope covers the Python API on the finite fixture.
Direct S1 import from the addon panel remains later work. The T1 and
PeptideMT Site cases continue under #43.
[Joint decision](https://git.uibcdf.org/MolI/bindingmt/issues/43#issuecomment-11437).

The [installed development check](releases/0.2.0_candidate.md#installed-development-check-for-p1-and-h)
passed ten saved-association controls from a private wheel built at `33b5a36`.
It included both directions of Pint policy replay and explicit owner reading
with the verified #86 packet.
