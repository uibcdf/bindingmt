# 7U2Z receptor with the three observed waters

[BindingMT #100](https://git.uibcdf.org/MolI/bindingmt/issues/100) ·
[Original dry result](../openplbind_7u2z_2026-12-26/README.md#one-admitted-search) ·
[Why the water shell matters](../openplbind_7u2z_review_2026-12-27/README.md#what-the-fixed-water-positions-show)

**BindingMT can export the three fixed waters with the protein
unchanged.** Both receptors passed Vina 1.2.7 input reading. Removing
the waters changed all seven written interaction maps. Rotating the
six water hydrogens left those maps byte-identical. BindingMT therefore
registered a [paired comparison](paired.md) for this specific model.

No new pose was scored, minimized or searched. The pilot still has
zero recoveries from five returned poses. The next step is to test
both registered requests and their saved readback before docking.

## From observed oxygen to PDBQT

The [export check](protocol.md) uses the [saved protein and assembly](../openplbind_7u2z_2026-12-26/README.md#reference-evidence).
The deposited oxygen-only groups have neither a complete connectivity
declaration nor stored H counts. Fixed-state H addition correctly
refused the raw input. For this control, [shell.py](shell.py) applies
an explicit neutral `[OH2]` template to each isolated oxygen through
MolSysMT. RDKit places two hydrogens locally without optimization.
The original occupancies and B factors follow the oxygens at this
step and remain missing on generated H atoms.

Independent component IDs collided on merging in an early probe.
The final procedure assigns fresh IDs only to water copies, starting
after the last protein atom ID. It verifies every merge correspondence,
O–H bond and reduction index. Indices are zero-based. PDBQT serials
start at one. Each triplet is O, H2, H3 in that order.

| Water | Original O index | Assembly O index | Original O ID | Merged IDs | PDBQT serials |
| --- | ---: | ---: | ---: | --- | --- |
| H/501 | 5677 | 2811 | 5681 | 8365–8367 | 3409–3411 |
| H/556 | 5732 | 2866 | 5736 | 8368–8370 | 3412–3414 |
| H/565 | 5741 | 2875 | 5745 | 8371–8373 | 3415–3417 |

The map in `report.json` retains chain H, the original oxygen ID and
the generated status of each water hydrogen. The docking writer uses
chain A, occupancy 1 and B factor 0 for presentation. Use the map and
the observations for identity and experimental metadata.

Both preparations start with the same 5,607 atoms. BindingMT's default
protein selection reproduces the original dry PDBQT byte for byte.
Explicit `selection='all'` on this isolated protein plus three waters
keeps all nine water atoms. No ligand or other solvent enters this
selection. Both arms use Gasteiger–Marsili charges and AutoDock4
chemical-environment typing. The 3,408 protein rows, retained names,
types, charges and positions match exactly. Total charge stays +6 e.

Water types are OA, HD, HD. Charges are −0.411509522, +0.205754761
and +0.205754761 e before output rounding. Each water is neutral.
Both charge audits are consistent. MolSysMT read back all 3,417 atoms
in order. Maximum coordinate component and charge errors were
0.000499244 Å and 0.000499792 e. The [reader](check_reader.py) loaded
the pinned Vina extension and two Boost libraries. The general
BindingMT preparation assessment remains `unassessed`.

## Orientation and contacts

The two O–H vectors agree across the three sites within 10⁻¹⁰ Å.
These directions come from the placement procedure. Their suitability
for a hydrogen-bond network remains unknown. H/501 H2 lies 1.636 Å
from Thr138 OG1. H/501 H3 lies 1.840 Å from Tyr140 H6 in the full
model. That nonpolar protein H merges into CD2. The nearest written
protein neighbor of H/501 H3 is then CD2 at 2.835 Å. The [saved
readback](#repeat-locally) records both atom axes.

For the separate [orientation control](orientation.md), [maps.py](maps.py)
rotated the two hydrogens on each water by +90°, 180° and −90°
respectively about an x axis through its oxygen. Only those six
coordinate records changed among ATOM rows. Intrawater distances were
preserved. Vina loaded the same rigid L7C before each map calculation.
The requested box and 0.375 Å spacing were fixed. The writer requires
even voxel counts, giving 57 × 69 × 71 grid points for each map.

| Vina map | Values changed by removing waters | Values changed by rotating H |
| --- | ---: | ---: |
| C_H | 59,542 | 0 |
| C_P | 59,387 | 0 |
| F_H | 64,300 | 0 |
| N_A | 61,350 | 0 |
| N_D | 61,249 | 0 |
| N_P | 60,309 | 0 |
| O_A | 62,627 | 0 |
| **Total** | **428,764** | **0** |

Across 1,954,701 values, all seven rotated map files also matched the
original water maps by SHA-256. This result concerns the tested rotations
and written precision. It leaves the native refinement stage, other
scoring functions and water mobility untested. Use the original
three-water export for the comparison. The rotated file is a control.

## Repeat locally

Use the local editable suite in `MolI_dev@3.14` on Ixtlilton with
[task scratch and local limits](../../../local_development_resources.md).
Set `scratch` to an empty owned directory. Run from the repository root.
The engine overlay is process-local. The two saved directories contain
the [data manifests](../../../shared_development_data.md), logs, scripts
and exact producer identities for their respective stages.

```bash
set -eu
test -d "${scratch:?Set scratch to an owned directory}"
root="$PWD"
scratch=$(realpath "$scratch")
case="$root/devguide/validation/data/openplbind_7u2z_shell_2026-12-27"
data=/fast_data_2/MolI/bindingmt/local_data
controls="$data/candidate-controls-3611a93c-20261226"
shell="$data/openplbind-7u2z-shell-20261227"
maps="$data/openplbind-7u2z-maps-20261227"
verify_inputs() (
    cd "$1"
    echo "$2  SHA256SUMS" | sha256sum -c -
    sha256sum --quiet -c SHA256SUMS
)
verify_inputs "$controls" b720d05716633c9993198aa3f3df6d056380ecc6d41756f695445c350d77d852
verify_inputs "$shell" 1ea541ecac583da0629f816d55449cd51d21768e61ba86fc37e7c02b29602745
verify_inputs "$maps" 5508d1e564128663c11091b7d55b864b3262e83e5bb1d807aefa127ec02bc5b1
saved="$shell/evidence/confirmed"
cd "$scratch"
python -I -B "$controls/reopen.py" inputs
python -I -B "$case/shell.py" "$data" observed-shell
cmp observed-shell/report.json "$saved/report.json"
cmp observed-shell/shell.pdbqt "$saved/shell.pdbqt"
python -I -B "$case/check_reader.py" "$data" observed-shell/shell.pdbqt \
    24328ca02d62b2ed25b05dd7bcf15fe5c33d8ebc3e0d0c3db3e3f363cf5aa448
python -I -B "$shell/inspect_written.py" "$case/shell.py" "$data" observed-shell written.json
cmp written.json "$shell/evidence/written.json"
cp "$shell/verify_engine.py" .
python -I -B verify_engine.py
export PYTHONPATH="$scratch/tmp/engine/lib/python3.14/site-packages"
python -B "$case/maps.py" inputs observed-shell/shell.pdbqt orientation
cmp orientation/maps.json "$maps/evidence/first/maps.json"
cmp orientation/rotated.pdbqt "$maps/evidence/first/rotated.pdbqt"
```

The 27 December runs used Python 3.14.10, bindingmt `27aa8d0e` plus
the recorded analysis scripts, MolSysMT `942c8483c`, PyUnitWizard
`e26492d6`, Pint, nm and ps. The engine was the verified 1.2.7
CPython 3.14 build in the saved candidate inputs. Its manifest hash
starts with `5e9d470c`. Use `evidence/software.json` and `run.json`
to distinguish checkout commits from editable package labels.
Local limits were one low-priority CPU, no GPU, 12 GiB maximum
and 16 GiB reserved for other work.

The initial single-water probe queried the wrong audit key. The complete
checks use `assessment`. One test collection failed when a helper imported
Vina. The verified scratch runtime resolved collection. All 18 focused
tests passed, including altered fields, two unit policies, incomplete
grids and a shifted center. Seven one-byte input changes were rejected.
Independent processes reproduced the receptor, report, rotated file and
map digests byte for byte. No full suite or hosted workflow ran.
BindingMT will review both retained receipts before the paired test.
The diagnostic grids can be regenerated and were discarded.
