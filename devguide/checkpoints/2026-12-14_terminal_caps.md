# Same-axis contacts on capped chains

TIMs reported a rejection in
[BindingMT #101](https://git.uibcdf.org/MolI/bindingmt/issues/101)
when running [pairwise comparison](https://git.uibcdf.org/MolI/bindingmt/issues/114)
for [Praxis #19](https://git.uibcdf.org/MolI/praxis/issues/19).
The two-chain lysozyme control originally failed with
`requires_protein_chains` even though direct contacts worked.
The [same-axis contract](../pending_proposals/mapped_interface_models.md#supplied-copies-with-unchanged-axes)
now accepts terminal caps with stored attachment evidence.

## Offline control

Use MolSysMT `2611a71c68424a6326d7b58f444412ec600627d3`.
The bundled `t4_lysozyme_L99A.h5msm` has SHA-256
`aa27b48aaa3a7e8e9db797232db574193473e461765ad24a573fbaf2c4553c2a`.
The deliberately arbitrary translation tests identity and coverage.
It has no physical interpretation as a dimer model.

```python
import bindingmt as bmt
import molsysmt as msm

path = msm.systems["T4 lysozyme L99A"]["t4_lysozyme_L99A.h5msm"]
a = msm.extract(msm.convert(path), selection='molecule_type=="protein"')
b = msm.structure.translate(a, translation=bmt.pyunitwizard.quantity([1., 0., 0.], "nm"))
pair = msm.merge([a, b])
msm.set(pair, element="chain", chain_id=["A", "B"])
r = bmt.compare_interface_model_pairs(
    {"x": {"molecular_system": pair}, "y": {"molecular_system": msm.copy(pair)}},
    reference_id="x", same_axis_chain_ids=("A", "B"), cutoff="5 angstrom",
    max_dense_pairs=5_000_000, max_comparisons=1,
)
print(r["models"]["x"]["roles"]["A"]["terminal_caps"])
print(r["comparisons"][0]["coverage"])
```

Each role contributes 164 groups including 162 amino acids and two caps.
The four attachments are given in original complex-wide indices, cap
first. The input contains 5,224 atoms and 5,264 stored bonds. The stored
edges have no bond type annotations. MolSysMT accepts these edges as
connectivity evidence. No bond order or protonation is inferred.

| Chain | Cap group | Amino-acid group | Attachment atom pair |
| --- | --- | --- | --- |
| A | ACE 0 | 1 | 0, 6 |
| A | NME 163 | 162 | 2606, 2588 |
| B | ACE 164 | 165 | 2612, 2618 |
| B | NME 327 | 326 | 5218, 5200 |

The 1,059 direct heavy contact pairs match the original ordered list.
The sorted shared set retains all 1,059 including 11 involving caps.
Both orientations used exactly 648 paired amino-acid atoms per role.
The identical copies gave RMSD below 1e−10 nm in both directions.
The JSON retained the contacts and attachment witnesses.

## Coverage and limits

In the two-frame AceAlaNme example the reference is the second frame.
The first frame moves B by 3 nm. Both cap-to-cap contacts remain in the
reference region and are counted as losses. Each orientation uses
four backbone atoms per role. A heavy-only control also admits one
C-terminal cap on A and no caps on B. Removing the intergroup bond
alone, adding a second attachment, changing a group ID or introducing a
small-molecule group keeps the affected copy outside the denominator.
Missing recognition leaves uncapped comparisons available.

The change is limited to coordinate-only comparisons, including their
consumers in `measure_interface_changes` and `analyze_interface_ensemble`.
Placement, independent-reference scoring and rigid sampling keep their
own admission rules. Praxis retains preparation and scientific review.
The [regressions](../../tests/test_interface_same_axis.py) exercise
the four cases with the existing signatures.

## Local qualification

The four new controls passed. The first wider run passed 285 checks
and failed during setup of the existing burial round-trip test because
`unyt` was missing from `MolI_dev@3.14`. The individual test passed with
unyt 3.1.0, SymPy 1.14.0 and mpmath 1.3.0 in a temporary Python path.
The shared prefix stayed unchanged.

```bash
python -m pytest --receptor=llm -p no:cacheprovider tests/test_rigid_body.py tests/test_template_complex.py tests/test_interface_same_axis.py tests/test_interface_reference.py tests/test_argument_contracts.py tests/test_public_exceptions.py tests/test_reporting_protocol.py tests/test_interface_json_object_order.py tests/test_interface_energies.py tests/test_interface_changes.py tests/test_interface_ensemble.py tests/test_interface_burial.py
```

This selection passed all 286 tests without skips on clean
[BindingMT 0bbc78db](https://git.uibcdf.org/MolI/bindingmt/commit/0bbc78dbf5adddb14deaaef99796beaedd5a246d)
and [MolSysMT 2611a71c6](https://git.uibcdf.org/MolI/molsysmt/commit/2611a71c68424a6326d7b58f444412ec600627d3)
sources. Temporary editable metadata, imported versions and versioningit
agreed on `0.4.0+89.g0bbc78db` and `0.24.0+136.g2611a71c6`.
The reused MolSysMT binary had SHA-256
`0a0d24ae5f1c15c47eae91b22a089ff2f2f5f25a66762825437786f6e3e4a78a`.
This identifies the file without certifying its build origin. The run
used Python 3.14.10 on Ixtlilton, one logical CPU at nice 10, one worker
per native library and a monitored 13 GiB memory reserve. Resource and
index checks passed on the checkout and a fresh Git export.
No complete suite, remote CI or release gate ran.

## Praxis receipt

TIMs [confirmed the same-axis extension](https://git.uibcdf.org/MolI/bindingmt/issues/101)
at the two revisions above. The experimental Praxis entry
`prx.review_homodimer_interfaces` retained both caps and all 164 groups
per chain on its synthetic L99A copies, used 648 fit atoms per chain and
matched its single-pose contacts. TIMs reported 30 passing targeted tests,
the same eight rows for the prior TcTIM seed 732 panel and 28 evaluated
comparisons. Praxis did not repeat the multi-frame test. That evidence
comes from the separate BindingMT regression above.

TIMs retains `revision_interfaces_extremos_2026-12-14.tar.gz` under
`$HOME/repos@Projects/TIMs/devguide/evidence/`, SHA-256
`63f12ad3e758743ad4955681290ce6088264a800aa2b3ad82997259bfc48e621`.
Its `LEEME.md` identifies the original snapshot and reproduction steps.
BindingMT verified all 29 manifest entries and both hashes in
`bindingmt.sha256`. Independently taking intersections and directional
differences from the eight contact lists in `P52270/732/comparison.json`
reproduced the shared, lost and gained lists for every comparison.
This addresses the capped-chain request. The wider proposal stays open
for the series and sampling work.
