# OvTIM pairwise comparison on the original placements

Use the [pairwise contract](../pending_proposals/pairwise_interface_models.md)
for [BindingMT #114](https://git.uibcdf.org/MolI/bindingmt/issues/114) and
[Praxis #20](https://git.uibcdf.org/MolI/praxis/issues/20). The current
population comprises the original five placements before relaxation.

## Offline replay

Use the TIMs-owned file `devguide/evidence/consenso_2026-12-14.tar.gz`,
SHA-256 `24f741a3ac9b27fd4c6813f3fc18cb05cf565bba10417b36a3312b6af8c158b8`.
The [replay](../validation/data/template_complex_tims_2026-12-11/replay_ovtim_pairs.py)
reads only the selected files under `./run/ov/` after checking the digest.
It joins each H5MSM to its `placements.json` row by hypothesis ID and takes
the source from `structure_ref`. The archived `comparison.json` supplies
the placement-3 baseline. Release the temporary H5MSM copies after loading.

```bash
study=devguide/validation/data/template_complex_tims_2026-12-11
archive="$HOME/repos@Projects/TIMs/devguide/evidence/consenso_2026-12-14.tar.gz"
python "$study/replay_ovtim_pairs.py" "$archive" --check-bases
```

Omit `--check-bases` to skip the four additional single-reference runs.
Use `--output` with a new scratch path to inspect the complete JSON.
The script needs Python assertions enabled and the MolSysMT reporting APIs.

## Results and limits

Placements 3 through 7 represent 2JK2, 1MO0, 1YPI and two assemblies
of 5ZFX, in order. All ten pairs were evaluable at 5 Å without hydrogen.
The four archived comparisons agreed on contact differences and ordered
atom pairs. The eight RMSDs agreed within an absolute tolerance of
`1e-10 nm`. Both fits move both partners. Each role has 252 common
groups and 1,008 common N/CA/C/O atoms.

| Population | Contact result |
| --- | --- |
| All five observations | 103 shared across all, 150 in the union |
| First three observations | 111 shared across all, 141 in the union |
| Four distinct deposits | 136 contacts in at least two, 107 in all four |

All four deposits are assessable for each contact in the full union.
The difference between 107 and 103 arises because a contact in either
5ZFX assembly counts once for that deposit. Both assemblies remain
visible. Among the contacts observed in all four deposits, placement 6
alone supplies the 5ZFX observations for [75, 102], [85, 19] and
[102, 75]. Placement 7 alone supplies [73, 101]. These are zero-based
group indices on the assigned A and B axes.
The two relaxation seeds and the admission decision remain with Praxis.

## Checks and handoff

The preliminary run used the local editable packages with the
[known stale version stamps](2026-12-11_audit.md#check-the-actual-sources).
The focused selection passed 86 tests and 46 related interface tests.
No full suite, remote CI or release qualification was run.

```bash
python -m pytest --receptor=llm -p no:cacheprovider tests/test_template_complex.py tests/test_interface_same_axis.py tests/test_argument_contracts.py tests/test_public_exceptions.py
python -m pytest --receptor=llm -p no:cacheprovider tests/test_interface_changes.py tests/test_interface_ensemble.py tests/test_interface_reference.py
```

Next, verify a clean stamped source replay and request TIMs reception of
the published revision in [#114](https://git.uibcdf.org/MolI/bindingmt/issues/114).
