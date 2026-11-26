# Reference panel template preflight — 2026-11-25

[BindingMT #8](https://git.uibcdf.org/MolI/bindingmt/issues/8) owns panel
admission. This check follows the
[verified environment disposition](scientific_panel_environment_disposition_2026-11-25.md).
It covers the six archived protein templates and two declared ligand
references against their exact selected assembly axes.

## Protein template coverage

The observed group labels, ordering and chain identities agree with all six
archived group declarations. Comparing atom-name and element inventories
within each declared group found one absent template atom per chain. The
atom is the C-terminal oxygen `OXT`. The remaining observed atom labels are
present and unique within their groups.

| Case | Assembly chain indices | Observed/template atoms per chain | Assembly groups missing `OXT` |
| --- | --- | --- | --- |
| 1HSG | `0, 1` | 757 / 758 | `98, 197` (author residue 99) |
| 1STP | `0, 2, 4, 6` | 901 / 902 | `120, 326, 532, 738` (author residue 133) |

The protein evidence is label coverage. Full protein chemical assessment
requires an exhaustive map after resolving the missing terminal atoms.
The archived [protein references](panel_references_editable_2026-11-08.md)
retain their original residue-state and terminal hypotheses.

## Selected ligand assessments

MolSysMT `topology.get_atom_name_correspondence` returned exhaustive
`int64` maps, with template indices first and full assembly indices second.
The MK1 reference was rebuilt through the public template factory using the
exact archived CCD definition and original options. BTN used the exact
saved biotinate H5MSM and its native-file digest. MolSysMT reported
`compatible` for both selected components with `require_same_graph`,
without added bonds or issues.

| Ligand | Matched atoms | Reference used |
| --- | ---: | --- |
| 1HSG/MK1 | 45 | Archived neutral CCD definition |
| 1STP/BTN | 16 | Saved biotinate reference |

Compatibility covers the selected stored relationships and supplied map.
The reports retain unassessed valence, environmental protonation,
stereogenicity, conformer quality, force-field coverage and docking readiness.
The explicit reference choices remain model hypotheses. Original input
hashes and getter snapshots of coordinates, selected chemical inventory,
connectivity counts and preparation history held.

## Evidence and next check

The [receipt](data/panel_template_assessment_2026-11-25.json) records the exact
reference hashes, the six terminal differences, both ligand maps and the
full report hashes. The serial process used BindingMT `28efa21`, MolSysMT
`be9aadc06`, PyUnitWizard `d9f7b23` and a monitored 13 GiB available-memory
reserve. It peaked below 305 MiB sampled process-group RSS. The initial
launcher stopped during setup because it used an incorrect exception import.
The completed cell used the public exception and readiness entry points.
The plan, script, both attempts and detailed reports are in
`.molsyssuite/t1-installed-20261125/panel-template-assessment-*`.
Prepared cases and searches remain at zero.

Register a bounded C-terminal completion control on detached copies of the
two protein selections. Use MolSysMT to assess connectivity and record its
generated atoms, source/output maps and any attribute losses. Only the
declared missing oxygens belong to this control. Verify the mapped observed
coordinates and original source custody. The
[earlier 1HSG control](panel_terminal_receiving_2026-11-11.md) supplies the
strict-refusal and explicit attribute-loss evidence. Then build the exact
per-chain correspondence and assess chemistry before applying any template.
