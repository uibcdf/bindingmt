# OvTIM pairwise comparison on the original placements

Use the [pairwise contract](../archive/pairwise_interface_models.md)
for [BindingMT #114](https://git.uibcdf.org/MolI/bindingmt/issues/114) and
[Praxis #20](https://git.uibcdf.org/MolI/praxis/issues/20). The initial replay
covers five placements before relaxation. The [TIMs receipt](#tims-receipt)
adds two relaxed preparations.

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

## What the extra comparisons show

Placements 3 and 7 shared 114 contacts, gained 13 and lost 13 moving
from 3 to 7. The partner RMSDs were 0.30350 nm for A after fitting B
and 0.31390 nm for B after fitting A. Placement 5 against 7 is absent
from the archived baseline. From 5 to 7 the two models shared 109 contacts,
gained 18 and lost 14. Their corresponding RMSDs were 0.36394 and
0.36693 nm. Both values exceeded those in every comparison against 3.
Placement 7 uses chains C and D. The other four use A and B.
Role assignment followed the recorded order throughout.

## Checks and handoff

The clean offline replay used [BindingMT 5e6c15da](https://git.uibcdf.org/MolI/bindingmt/commit/5e6c15daf28da56fb129ed879de143f8614c7c7e)
and [MolSysMT bfa604e1c](https://git.uibcdf.org/MolI/molsysmt/commit/bfa604e1cf0c18d9ecd22497b6d44da7a2d1b6a6).
Task-local checkouts, versioningit and setuptools editable metadata gave
matching source, module and distribution versions `0.4.0+80.g5e6c15da`
and `0.24.0+128.gbfa604e1c`. The reused MolSysMT native extension had
SHA-256 `0a0d24ae5f1c15c47eae91b22a089ff2f2f5f25a66762825437786f6e3e4a78a`.
This identifies the binary without establishing its build origin.
The [ordinary editable stamps](2026-12-11_audit.md#check-the-actual-sources)
remain stale. The temporary checkouts did not change that environment.

All ten contact differences and all twenty orientation records matched
the four single-reference runs exactly with `--check-bases`. The complete
`--output` JSON had SHA-256
`ffe9e85040df228fe0c98c26534e78130a7d7bc8b6e34135d8cd40ae8b545dec`.
The digest is specific to these stamps, JSON ordering and numerical stack.
Use the scientific checks above for other environments.

On Ixtlilton, Linux and Python 3.14.10 in `MolI_dev@3.14`, 134 tests
passed on the same clean source. Serial execution used one logical CPU
at nice 10, one native worker and a monitored 13 GiB memory reserve.
The complete replay took 61.66 seconds including the four cross-checks.
No full suite, remote CI or release qualification was run.

```bash
python -m pytest --receptor=llm -p no:cacheprovider tests/test_template_complex.py tests/test_interface_same_axis.py tests/test_argument_contracts.py tests/test_public_exceptions.py tests/test_interface_changes.py tests/test_interface_ensemble.py tests/test_interface_reference.py tests/test_reporting_protocol.py
```

## TIMs receipt

On 2026-12-14, TIMs confirmed [#114](https://git.uibcdf.org/MolI/bindingmt/issues/114)
with the two source revisions above. All ten pairs in each state were
evaluable. The original and relaxed
series matched their archived contact and orientation records including
all 60 partner RMSDs. Each role retained 252 groups and 1,008 backbone
atoms. Both support lists matched the distinct contributing deposits.

| State | Common / union, five observations | Common / union, first three | Present in at least two deposits, full series |
| --- | --- | --- | --- |
| Original | 103 / 150 | 111 / 141 | 136 |
| Seed 732 | 119 / 144 | 131 / 134 | 134 |
| Seed 1732 | 123 / 146 | 129 / 136 | 134 |

TIMs owns these additional files under `devguide/evidence/` in its checkout.

| File | SHA-256 |
| --- | --- |
| `relajacion_ovtim_2026-12-14.tar.gz` | `af17810f91863c364d830cb440bf1843263d9694902803bb0d0db7cb67cda028` |
| `recibir_pares_ovtim_2026_12_14.py` | `ca012919a5ea768cd4e84b2c302b9eb19d78270ae6734e1e0617248f733077c6` |
| `recepcion_ovtim_2026-12-14.json` | `e195a6707bdd7beee7545749bcf0b01232d8529e805320a15c6c26bba64035b9` |

After verifying both archives, unpack them into separate task directories
`initial` and `relaxed`. Run the consumer once per state from the TIMs
checkout. It verifies the relaxed model hashes and uses MolSysMT to
extract the heavy atoms before measurement.

```bash
for state in initial 732 1732
do
    python devguide/evidence/recibir_pares_ovtim_2026_12_14.py "$initial/run/ov" "$relaxed" "$state"
done
```

BindingMT repeated the TIMs consumer on all three states with the clean
checkouts above. The 30 complete contact and orientation comparisons
passed against the audit files in the relaxation archive. The consumer
summaries matched every field in `BindingMT_114.series` except the two
package version strings. The original receipt records the correct source
revisions separately from stale editable stamps `0.4.0+50.gbde2939e`
and `0.24.0+8.g50406ff99`. The repeat used the matching clean stamps.

TIMs retained both archives locally pending versioning at receipt.
Praxis owns the next scientific decision under
[Praxis #20](https://git.uibcdf.org/MolI/praxis/issues/20).
