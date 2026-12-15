# P52270 interaction energy evidence

[BindingMT #116](https://git.uibcdf.org/MolI/bindingmt/issues/116)
uses [two public operations](../archive/interface_energies.md)
to assign signed contributions and compare corresponding groups.
[Praxis #20](https://git.uibcdf.org/MolI/praxis/issues/20) retains interpretation.

## Offline replay

The TIMs-owned archive `devguide/evidence/alternativas_controles_2026-12-14.tar.gz`
has SHA-256 `c0d9cf1a16cd9542ee6269fd48ade1e432bda47c3073648a3eb512ffdc645801`.
Use the [replay script](../validation/data/template_complex_tims_2026-12-11/replay_interface_energies.py)
with Python assertions enabled. It reads four original H5MSM files and
their preparation, provenance and contact records from the verified archive.
Temporary inputs are removed after replay. Optional `--output` writes the
four reports and the comparison to a new scratch file.

```bash
script=devguide/validation/data/template_complex_tims_2026-12-11/replay_interface_energies.py
archive="$HOME/repos@Projects/TIMs/devguide/evidence/alternativas_controles_2026-12-14.tar.gz"
python "$script" "$archive"
```

Inputs under `fine/runs/P52270/fine` and `runs/P52270/small` use seeds
1732 and 732. The SHA-256 of the parent before hydrogen placement identifies
the source. There are four runs and two parent labels. Each input has
7,772 atoms including 3,922 hydrogens. The replay checks both particle
maps and the bond count against the archived recipe. It recreates AMBER14
without a water model or constraints and uses CutoffNonPeriodic at 1 nm
with reaction-field dielectric 78.3. The 5 Å heavy-atom contact lists
are checked independently using MolSysMT. Only reporting uses those lists.

## Measurements

All energy columns are in kJ/mol. Reference uses MolSysMT's separate
`get_non_bonded_potential_energy` with the mapped whole chains on the
OpenMM Reference platform. The last column is the absolute total difference.

| Run | Reported pairs | Pair subtotal | Remainder | Total | Reference | Difference |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| fine 1732 | 60 | −503.098952 | −83.084933 | −586.183885 | −586.183885 | 3.24e−9 |
| fine 732 | 54 | −447.016557 | −100.063322 | −547.079879 | −547.079879 | 4.10e−9 |
| small 1732 | 122 | −1962.665684 | −84.319722 | −2046.985406 | −2046.985406 | 2.63e−9 |
| small 732 | 117 | −1900.638654 | −74.686653 | −1975.325307 | −1975.325307 | 2.09e−10 |

For fine 1732 the full 251 × 251 product gave the same group sums and
60 selected entries as the projection. Of 15,100,996 atom pairs, 28,728
were in range. There were zero exclusions, modified or unassessed pairs.
Coulomb contributed −257.495746 and Lennard-Jones −328.688138 kJ/mol.
Limiting the calculation to the heavy contacts would lose the remainder.

The comparison uses explicit identity maps across the four original axes.
The union contains 164 contact pairs. Fifteen were reported in all four
runs. Five pairs had total contributions of both signs across their
available observations. A missing contact carries no value in that run.
These measurements establish numerical agreement for the chosen model.
They do not estimate binding free energies or justify an orientation choice.

## Qualification and handoff

[MolSysMT #748](https://git.uibcdf.org/MolI/molsysmt/issues/748) supplied
the partition operation at `821814c7d797800b8486cf1e393acd221ae3136c`.
Swapping an OpenMM System could leave the old report in place.
[MolSysMT #749](https://git.uibcdf.org/MolI/molsysmt/issues/749)
tracks the independent construction check.

A local integration with the MolSysMT verifier passed 11 energy tests
and the four geometries above. The tests cover both sides, reordering,
actual and omitted hydrogens, the 10 nm zero, an unsupported force,
crossed exclusions and modified exceptions, stale coordinates and System,
changed formal charges, wrong numerical evidence, unit policy, sign
disagreement and missing observations. A separate negative run with
MolSysMT `384b40cda` refused the missing verifier and the comparison of
pre-verification reports.

TIMs independently archived its preliminary run on the draft before
`model_identity`. The TIMs evidence file `energia_interfaz_2026-12-14.tar.gz`
has SHA-256 `a616c27aeb08936f7b4065984bac7d7eea24c046a77f944003221d74e76c555b`.
BindingMT verified all 565 member hashes. On the four rows above, the
new reports matched the preliminary values of `sides`, `group_pairs`,
`energies`, `totals`, `reported_totals`, `remainder`, `source_id`,
`particle_to_atom_indices`, `coverage` and `provider` exactly. The old
reports lack identity evidence and cannot be used for new comparisons.

The focused source selection can be repeated with the following command.

```bash
python -m pytest --receptor=llm -p no:cacheprovider tests/test_rigid_body.py tests/test_template_complex.py tests/test_interface_same_axis.py tests/test_interface_reference.py tests/test_argument_contracts.py tests/test_public_exceptions.py tests/test_reporting_protocol.py tests/test_interface_json_object_order.py tests/test_interface_energies.py
```

No complete suite, remote CI or release gate ran for this increment.

## Committed source verification

The four geometries and all 197 selected tests passed without skips with
[BindingMT 88f0e090](https://git.uibcdf.org/MolI/bindingmt/commit/88f0e0903daa4c27fcb9a22dcd205f59dc04edfd)
and [MolSysMT 2611a71c6](https://git.uibcdf.org/MolI/molsysmt/commit/2611a71c68424a6326d7b58f444412ec600627d3).
Both clean checkouts used temporary versioningit stamps and matching
editable metadata, `0.4.0+86.g88f0e090` and `0.24.0+136.g2611a71c6`.
The environment was Python 3.14.10 in `MolI_dev@3.14` on Ixtlilton
with OpenMM 8.6.1. The reused MolSysMT binary had SHA-256
`0a0d24ae5f1c15c47eae91b22a089ff2f2f5f25a66762825437786f6e3e4a78a`.
That digest identifies the file without certifying its build origin.
Each run used one logical CPU at nice 10, one worker per native library
and a monitored 13 GiB memory reserve. The default Pint nm/ps policy
applied outside focused unit regressions.

The new provider verified each construction, and each partition call
agreed with the verified System, coordinate and immediate map identities.
The four reports retained the exact numerical results, coverage and axes
from the preliminary archive. The report hashes below include software
versions. Recreate them with the pins above. Later documentation commits
change the development version.

| Run | Original H5MSM SHA-256 | Report content SHA-256 |
| --- | --- | --- |
| fine-1732 | `e4cf988b5790c875fe9adfda286ca6d9f4b2f6327f49198ab25feca45456f6ea` | `7c6fbd8cecabd0783a33aed5d7680a5ddce0de7085b720d739f123b0562cb08a` |
| fine-732 | `85318b830308fa7654131dd254ef183f22d9dfe380fbb7f774504bebda3d5ac5` | `0e6845dfe8b14296cdde6f42226cba62d4a831a559abc694cbd2746b59de44c5` |
| small-1732 | `8c62469971ed6ce7d23ecd5453e7fdf7ba8b0ce533a09cabf199861d35f5cf87` | `a4dd2ac99f74ea2834440eda01e3b9a05313846aaa8f47778a52edfb2ef53235` |
| small-732 | `3b8e775aa075d518fe2aad56cc6588664dc06bbafda5f398a97dc1ee46c93cfe` | `5491c78d7367cc20bb1aa4ec0331569ff64583d43a17c1c859ac71f703d20913` |

The comparison content SHA-256 was `539708f738b8f0d5e8749290132c09ab4836b65310bba0f5dea0d8cfadd5e4cb`.

The run denominators were 1, 2, 3 and 4 for 12, 130, 7 and 15 pairs,
respectively. Just 23 pairs had observations from both parent labels.
Of the five pairs with opposite signs across runs, one had observations
from a single parent only. For the 12 singly measured pairs the sign
comparison was null. These distinctions matter when interpreting changes
between seeds.

## TIMs reception

TIMs [confirmed the published revisions](https://git.uibcdf.org/MolI/bindingmt/issues/116).
Under `$HOME/repos@Projects/TIMs/devguide/evidence/` on Ixtlilton, use
`identidad_energia_2026-12-14.tar.gz` with SHA-256
`caf8a35faed961f7b6d49196f573bf01d0fedc94dcf0a1416283657dde30a66f`
alongside the preliminary archive above. Its `LEEME.md` describes how
to replay in separate scratch directories with both source revisions.
The final `recibo_identidad_2026-12-14.json` has SHA-256
`8e26bb6d4021447c5769135f51d07c7961627dc8ebe017e9667bbd9ac2bc01c0`.
TIMs reproduced the supplement byte for byte, including the rejection of
both P52270 fine geometries paired with the other seed's model.

BindingMT verified the 84 member digests and matched both commit IDs,
all 54 report file digests, totals, System and chemistry digests and four
comparison file digests against the final receipt. On the clean sources
above, reading the supplement's reports by sorted filename and applying
explicit identity maps to each side reproduced the four saved comparison
objects exactly. The TIMs files retain the producer's version strings.
Use the receipt for the execution revisions and the earlier table for
BindingMT's separately stamped measurements.

| Input reports | Runs per stratum | Parent labels per stratum | Distinct pairs per stratum |
| --- | ---: | ---: | ---: |
| P04789 contacts | 14, 2 | 7, 1 | 192, 35 |
| P52270 contacts | 14, 2 | 7, 1 | 187, 35 |
| P60174 contacts | 18 | 9 | 229 |
| P52270 complete | 4 | 2 | 63,001 |

The full matrices repeat four of the 50 geometries. The first three rows
cover five chemistry strata. Both teams also reproduced the four-run
projection above. The BindingMT request is resolved. TIMs retains the
archives and Praxis reviews the scientific evidence.

## Installed example follow-up

The [TcTIM worked case](../../examples/interface_energy_contributions.md)
uses the complete matrix, both signs and the corresponding residue totals.
The [candidate receipt](2026-12-14_candidate_review.md#signed-residue-contributions)
records the direct partition comparison, independent OpenMM Reference
cells and [MolSysMT #750](https://git.uibcdf.org/MolI/molsysmt/issues/750)
for interpreting zero cells. The original measurements above remain pinned.
