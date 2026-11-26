# Reference panel chain template assessment — 2026-11-25

[BindingMT #8](https://git.uibcdf.org/MolI/bindingmt/issues/8) owns panel
admission. This read-only check starts from the two exact H5MSM outputs and
the generated-atom maps in the [terminal completion checkpoint](panel_terminal_completion_2026-11-25.md).

## Observed results

The public MolSysMT `topology.get_atom_name_correspondence` matched atoms
within each declared residue. The chain maps join these residue matches and
cover each selected atom once. The six maps together cover all 5,124 atoms of
the two saved proteins without overlap, including all six generated `OXT`
atoms identified by the saved generation history. All six calls to
`physchem.assess_chemical_template` returned `compatible` with
`require_same_graph`. No issues or proposed added links were returned.

| Entry | Assembly chain index | Groups | Matched atoms | Native `OXT` index |
| --- | ---: | ---: | ---: | ---: |
| 1HSG | 0 | 99 | 758 | 757 |
| 1HSG | 1 | 99 | 758 | 1515 |
| 1STP | 0 | 121 | 902 | 901 |
| 1STP | 2 | 121 | 902 | 1803 |
| 1STP | 4 | 121 | 902 | 2705 |
| 1STP | 6 | 121 | 902 | 3607 |

Compatibility applies to the selected chains, archived templates and stored
graph. The provider reports template authenticity, valence, environmental
protonation, stereogenicity, conformer quality, force-field coverage and
docking readiness as unassessed. Getter snapshots and file hashes confirm the
inputs were unchanged. Zero templates were applied. Occupancy lost before
terminal completion remains tracked in [MolSysMT #667](https://git.uibcdf.org/MolI/molsysmt/issues/667).

## Evidence and resumption

The [receipt](data/panel_chain_assessment_2026-11-25.json) captures exact
input/report/map hashes, source commits and the native-extension hash. The
provider ran with MolSysMT `be9aadc06`, PyUnitWizard `d9f7b23` and Pint nm/ps
in `MolI_dev@3.14`. The three serial cells ran on one logical CPU at low
priority, with a 13 GiB available-memory reserve. Peak sampled process-group
RSS was 225 MiB rounded up. The registered plan, public-call script, separate
reader and full outputs are local under `.molsyssuite/t1-installed-20261125/`.

The maintainer paused panel work before template application. When work
resumes, start on fresh copies of the exact H5MSM inputs. Assess each chain
on the current copy before applying its template with MolSysMT, and verify
that preceding edits preserve unrelated chains and that coordinate, map and
provenance records survive readback. The original input files remain the
scientific references. Search admission requires its own evidence.
