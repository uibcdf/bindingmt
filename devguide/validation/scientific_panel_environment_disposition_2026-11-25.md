# Reference panel environment disposition — 2026-11-25

[BindingMT #8](https://git.uibcdf.org/MolI/bindingmt/issues/8) owns admission of
the two original cases. The first preparation preflight will use an explicit
protein-only receptor and the one previously selected ligand per case. Preserve
the full observed assembly as the reference and record exactly which groups
were excluded from the submitted components. The
[original environment observations](scientific_panel_environment_2026-11-04.md#environment-observations-and-dispositions)
and [declared receptor and terminal hypotheses](scientific_panel_receptor_models_2026-11-08.md#scientific-choices-and-their-limits)
remain the basis for the case identity.

## Roles on the assembly axis

The selections below apply to assembly 1, structure 0, of the frozen PDB
inputs read with explicit-only connectivity. The complete, disjoint
[group-role record](data/panel_environment_disposition_2026-11-25.json)
uses zero-based, half-open group ranges. Group indices refer to this exact
assembly and must be checked again if the provider or assembly axis changes.

| Case | Protein selected for preflight | Target ligand group | Water kept in the reference | Other occupants kept in the reference |
| --- | --- | --- | --- | --- |
| 1HSG/MK1 | Both observed chains, 198 groups and 1,514 atoms | `198`, 45 observed atoms | All 127 groups, including the 10 in the saved 5 Å shell | None on this assembly axis |
| 1STP/BTN | All four observed-core chains, 484 groups and 3,604 atoms | `121`, 16 observed atoms | All 336 groups, including the five in the saved 5 Å shell | BTN groups `327`, `533`, `739`, as context for the other three sites |

The protein-only choice bounds the initial preparation check to the current
rigid-receptor profile. The archived water groups have observed oxygen positions.
The 1HSG water-site study motivates keeping that context available when
interpreting the protein-only result. A future water-retaining profile needs
its own declared groups, chemical model and provider evidence.
[Water-site study](https://pubmed.ncbi.nlm.nih.gov/28837642/)
· [AutoDock Vina hydrated docking documentation](https://autodock-vina.readthedocs.io/en/latest/docking_hydrated.html).

For 1STP, preserve the observed-core tetramer and ligand-bound reference
geometry. The three other BTN copies stay visible as occupied sites in the
reference. The preparation preflight represents a single selected ligand
against the protein tetramer. Effects of water and other-site occupancy on
energetics remain unassessed. [Original streptavidin study](https://pubmed.ncbi.nlm.nih.gov/2911722/).

## Readback of the selected protein

On BindingMT `83c60f0`, MolSysMT `be9aadc06` read the frozen PDB inputs and
used public `build.make_bioassembly`, `select` and `get` to classify all 326
and 824 groups. The new inventories agree with the archived protein-chain
counts, ligand identities, target atom axes and water-shell group identities.
The recorded categories cover every observed group and atom exactly once.

An independent serial cell used public `extract` with the explicit group
indices and PyUnitWizard `d9f7b23`. The extracted views contain one structure
each and preserve the expected group/chain labels and ordered assembly atom
correspondence. Observed coordinates are elementwise equal in nm. Both the
original source and the full assembly retain their coordinates, and the
frozen files retain their hashes. The record contains the SHA-256 of each
ordered assembly atom list serialized as a compact JSON array.

The two serial cells peaked below 165 MiB of sampled process-group RSS
with a monitored 13 GiB available-memory reserve. Source, native extension,
and input fingerprints are in the [record](data/panel_environment_disposition_2026-11-25.json).
The exact programs and raw outcomes are under
`.molsyssuite/t1-installed-20261125/panel-environment-inventory-01/` and
`panel-protein-projection-01/`. The scope is role inventory and extraction.
Prepared cases and searches both remain at zero.

## Next admission check

Register a read-only chemical-template assessment on the selected protein
and target ligand axes with explicit, independently checkable source-to-template
atom correspondence. Keep each reference tied to the original state
hypothesis. Use the public MolSysMT assessment API, preserve any mismatches
or incomplete maps, and report a concrete provider gap in its owning tracker.
Carry the verified assembly-to-protein order into any later terminal-completion
map composition. Any generated atoms have their own provider-reported origin
and coverage. Template application, preparation and the search matrix follow
their own evidence and registration.
