# P52270 interaction energy evidence

[BindingMT #116](https://git.uibcdf.org/MolI/bindingmt/issues/116)
uses [two public operations](../pending_proposals/interface_energies.md)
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

Repeat on the committed provider and consumer before TIMs regenerates
the 50 measurements. The source selection is

```bash
python -m pytest --receptor=llm -p no:cacheprovider tests/test_rigid_body.py tests/test_template_complex.py tests/test_interface_same_axis.py tests/test_interface_reference.py tests/test_argument_contracts.py tests/test_public_exceptions.py tests/test_reporting_protocol.py tests/test_interface_json_object_order.py tests/test_interface_energies.py
```

No complete suite, remote CI or release gate ran for this increment.
