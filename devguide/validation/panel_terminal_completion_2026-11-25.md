# Reference panel terminal completion — 2026-11-25

[BindingMT #8](https://git.uibcdf.org/MolI/bindingmt/issues/8) owns panel
admission. The [read-only preflight](panel_template_assessment_2026-11-25.md)
identified one missing terminal oxygen (`OXT`) in each of the six chains.
This control uses the same frozen protein selections and limits atom creation
to those groups. Chemical template application, preparation for an engine and
searches have zero attempts in this increment.

## Completion and correspondence

MolSysMT inferred covalent connectivity once on each detached protein with
`supported_group_templates` and independently identified the intended
C-termini. The native terminal operation selected only those C-terminal
groups. Both strict attempts refused expansion because the new atoms would
lack B factors. Each explicit intersection attempt recorded the loss of
`b_factor` on the working copy with `StructuralAttributeDropWarning`. The source
files and checked source snapshots were preserved.

| Case | Input → output atoms | Generated output indices |
| --- | --- | --- |
| 1HSG | 1,514 → 1,516 | `757, 1515` |
| 1STP | 3,604 → 3,608 | `901, 1803, 2705, 3607` |

Each generated atom is `OXT` bonded to an existing terminal carbon. The
selected atoms retain their labels and exact observed coordinates in nm.
MolSysMT composed the verified assembly-to-protein order with its
`terminal_completion@1` report. Generated atoms have no original assembly
index and excluded groups remain outside the output axis. Placement is
reported as estimated geometry. Chemical state assignment remains pending.

## Native readback and occupancy

Both H5MSM 1.0 files preserved the operation history and maps. A separate
reader checked the stored files and compared the mapped coordinates against the
original assembly. Readback under Pint `nm/ps` was exact for retained atoms.
Reading these same files under `pm/fs` and converting lengths to nm gave
maximum coordinate differences of `8.88e-16 nm` and `4.44e-16 nm`, within the
declared absolute tolerance of `1e-15 nm`.

The original PDB carriers have occupancy arrays. The 1STP source has 71
non-unit occupancy values with a minimum of `0.42`. The value is already absent
after `make_bioassembly`, before protein extraction or terminal completion.
The two-atom reproduction preserves `[1.0, 0.42]` through extraction and
returns absent occupancy from the public merge for one and two inputs. The
owner received the reproduction, impact and acceptance criteria in
[MolSysMT #667](https://git.uibcdf.org/MolI/molsysmt/issues/667). The original
PDB files remain the authority for those observations. The current assembly
and derived artifacts record occupancy as unavailable.

## Evidence and next check

The [receipt](data/panel_terminal_completion_2026-11-25.json) binds the
source selections, provider reports, maps, H5MSM bytes and separate readback.
The run used BindingMT `919cb50`, MolSysMT `be9aadc06` and PyUnitWizard
`d9f7b23`. The three serial processes peaked below 263 MiB sampled process-group
RSS with a monitored 13 GiB available-memory reserve. Local evidence and the
two exact native files sit under
`.molsyssuite/t1-installed-20261125/panel-terminal-completion-01/`. The
independent reader and minimal reproduction sit under `panel-terminal-reader-01/`
and `panel-occupancy-minimal-01/` in the same parent.

Use the stored maps and exact native files for a separate per-chain
read-only template assessment. Verify the original residue scopes, the
generated terminal atoms and the exhaustive atom correspondence before calling
the public assessor. Preserve each conflict or unassessed result.
Recheck the assembly occupancy route when MolSysMT supplies a correction.
