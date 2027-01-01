# Paired water controls on 31 December 2026

[BindingMT #2](https://git.uibcdf.org/MolI/bindingmt/issues/2) ·
[Cookbook](../../../../examples/binding_cases/water_recovery.md) ·
[Water methods](../../water_docking.md) · [Independent dry choices](../panel_outcomes_2026-12-31/README.md)

**On 7U2Z a recurring probe reproduced a deposited oxygen away from
the ligand. Fixing that water gave zero recoveries in three searches.
Fixing observed H/556 gave three.** Two tests matter here. Does the
probe find an observed oxygen? Does fixing its entire modeled pose
change ligand recovery? This control separates those questions.

| Case and intervention | Effort | Paired seeds | Dry first / best hits | Water first / best hits | Short returns dry / water |
| --- | ---: | ---: | ---: | ---: | ---: |
| [7U2Z Vina, H/556](7U2Z-observed.json) | 8 | 3 | 0 / 0 | 3 / 3 | 0 / 0 |
| [7U2Z Vina, probe](7U2Z-predicted.json) | 8 | 3 | 0 / 0 | 0 / 0 | 0 / 0 |
| [1IEP AD4, generated W](1IEP.json) | 8 | 3 | 3 / 3 | 3 / 3 | 3 / 1 |
| [1UW6 AD4, generated W](1UW6.json) | 1 | 1 | 0 / 1 | 0 / 0 | 0 / 0 |

First means native rank one. Best means the lowest positional RMSD in
the actual return. Use ordered ligand heavy atoms, no fit or symmetry,
inclusive 2 Å, cap two, CPU one and a 3 kcal/mol window. No failed,
empty or unavailable arms in these four tables. The two Vina comparisons
share all three dry runs. Keep methods, targets and budgets separate.
The single 1UW6 capture pair uses effort one. The [earlier effort-eight
study](../nct_2026-12-28/README.md) has a different population.

## Registration and geometry

The protocol on #2 preceded the searches. [Rebuild](control.py) the
[deposited L7C and modeled protein](../fixed_waters_2026-12-28/README.md)
in the earlier reference-derived box. The original PDBQT hashes differ
under the current providers. Verify both full sets of hashes and exact
bytes after the four producer remarks. Keep the rigid ligand and the
dry 3,408-atom receptor fixed. Search one OA,HD,HD probe with Vina
1.2.7, effort two and cap five on seeds 101–103. Keep all 15 poses.
Use two-pass clustering at 0.5 and 1.6 Å. Require two seeds and interior
site center and member oxygen. Prefer support, then original rank,
seed and site index. No score tuning or post hoc site substitution.

The [preparation and search](redock.py) retained site 0 with all three
seeds and used `pose_1` of seed 101. Copy the neutral grouped HOH
topology, replace IDs and **all** positions with the selected triple,
and verify the merged atom correspondence. A group-free SMILES probe
alone lost residue IDs on merging with the grouped protein. This stopped
the first preparation before ligand search. Partial IDs now raise an
explicit argument error. The observed arm keeps H/556 with modeled
hydrogens. Both 3,411-atom receptors use the same base. Run dry,
observed and predicted for each of seeds 123–125. Each returned two
poses. The heavy comparison uses the first 25 of 26 written L7C atoms.

| Seed | Dry first (Å) | H/556 first (Å) | Probe first (Å) |
| ---: | ---: | ---: | ---: |
| 123 | 2.183 | 0.675 | 2.219 |
| 124 | 2.210 | 0.687 | 2.226 |
| 125 | 2.201 | 0.647 | 2.220 |

[Post-search geometry](location.json) covers 67 deposited water oxygens.
MolSysMT reproduced the distances on both selected and extracted axes
with explicit selections for both systems. Exactly one oxygen was
within 1.5 Å, H/533 at 0.336 Å. The probe oxygen lay 11.581 Å from
the nearest deposited ligand heavy atom. H/556 lay 2.767 Å from one
and 15.547 Å from the probe. This diagnostic had no role in selection.
These measurements do not establish occupancy, orientation quality,
affinity or transfer to a second pocket. BindingMT should next freeze
a receptor-defined pocket region independently of the native ligand
pose and retain the unrestricted control, including abstentions.

## Reopening and provenance

[Replay](replay.py) disables Vina. It uses the same dry control twice,
repeats selection and verifies the water geometry against the submitted
PDBQT. On 1IEP and 1UW6 it rechecks the complete AD4 inventory, receptor,
physical ligand bytes, captured models and settings. All first and best
ranks and RMSDs agree with the original evaluations within 10⁻¹⁰ Å.
The comparator preserves failures, unknowns and short returns. The
caller remains responsible for the explicit reference map and frame.

[Recorda checks](screens.json) under
[BindingMT #127](https://git.uibcdf.org/MolI/bindingmt/issues/127)
reopened four screens by ID and reproduced the previous combined report.
The comparison has 40 descendants including four BindingMT screens.
Across seven poses, 36 retained occurrences include 18 with overlaps,
21 near both partners and eight geometric bridge candidates. No bond
assignment follows. The new selection and recovery records also omit
individual coordinates. Keep producer labels as captured. The live
editable metadata read `0.5.0+33.g69d88cc5.dirty` on base
[6a792e34](https://git.uibcdf.org/MolI/bindingmt/commit/6a792e346bb07f9678b9b9c7778c6b002eda5272).
The older AD4 captures report MolSysMT `0+unknown`. Their original
receipts and input hashes remain authoritative.

## Local replay

Use [shared data](../../../shared_development_data.md). BindingMT owns
`water-methods-20261231` through the next independent water protocol
or provider change. Its 63 files include `run.json`, producer and
test logs, 12 captures, selection and reports. Manifest SHA-256
`a50c46f40e8ad9794ee43077d89e90120a28f0e85f362d41874c661189820a49`. Also verify the registered 7U2Z inputs,
`iep-transfer-20261229`, `ad4-adapter-20261229`, `nct-20261228`,
`water-sites-20261229` and `water-screen-20261231`. Keep all raw models
outside Git. Start in the checkout with a fresh scratch path.

```bash
d=/fast_data_2/MolI/bindingmt/local_data
v=devguide/validation/data/water_methods_2026-12-31
src="$d/water-methods-20261231"
(cd "$src" && echo 'a50c46f40e8ad9794ee43077d89e90120a28f0e85f362d41874c661189820a49  SHA256SUMS' | sha256sum -c - && sha256sum --quiet -c SHA256SUMS)
python -B "$v/replay.py" "$d" "$src/results" "$scratch/replay"
python -B "$v/recipe.py"
```

The [cookbook check](recipe.py) executes all four cells, reproduces
both prepared receptor hashes and requires rejection when H/556 is
substituted for the predicted water. For a new registered run only,
create a fresh empty directory and run `control.py` and `redock.py`
in that order with the data root and new directory as arguments.
Original outputs are write-once. Compare scientific measurements on
replay. Timings, live producer labels and derived digests can differ.

Use the local Python 3.14.10 sources, MolSysMT `a76597dd`, Recorda
0.3.3 `90017534`, RDKit 2026.09.2 and task-local PyUnitWizard 0.29.8
`45f60c0c` with Pint, nm and ps. The existing Vina 1.2.7 files and
unit provider were verified in isolated scratch. Scientific work ran
serially, one CPU, nice 10, 12 GiB ceiling, 16 GiB reserve and no GPU.
The archived traces stayed above 36 GiB available. Two early AD4 tests
caught tuple weights on live engines. Store the weights as a list.
After correction, 218 focused water and argument tests passed.
The separate preparation, exchange, recording and reporting selection
grew from 60 to [61 passing tests](../panel_outcomes_2026-12-31/checks.json)
with the new mask check, giving 279 distinct passes. That receipt
supersedes the earlier handoff source digest in `run.json`. The 181L
preparation emitted a MolSysMT warning about loss of occupancy and
B factors during terminal atom addition. No new full suite, build,
hosted CI or release qualification.
