# Fixed waters in a rigid docking receptor

28 December 2026 · [Preparation decisions](https://git.uibcdf.org/MolI/bindingmt/issues/2)
· [Reference checks](https://git.uibcdf.org/MolI/bindingmt/issues/100)
· [Cookbook](../../../../examples/binding_cases/fixed_waters.md)

**Choose waters on the same modeled input as the base receptor.**
[`prepare_receptor`](../../../../bindingmt/preparation/receptor.py) accepts
`fixed_waters` as a MolSysMT atom selection. Supply one flat selection
of whole waters, their oxygen atoms, or a mixture of both. Leave all
waters out of the base `selection`. The default base is protein.
Omitting `fixed_waters` leaves existing selections alone, including
`selection='all'`.

## Admission and atom numbering

MolSysMT resolves both selections on the single input structure and its
associated chemical state. `msm.physchem.get_water_sites` uses RDKit
to recognize complete neutral waters on the intact chemical graph.
An empty request, non-water atom, H without its oxygen, O with only
one H selected, or any recognized water already in the base selection
stops the request. Provider failures propagate. BindingMT adds no
hydrogens, picks no water sites or charge model, and performs no repair.

BindingMT extracts the union in input order and uses the existing charge,
typing and nonpolar H projection steps. It requires both H and their O
to survive the round trip between projection indices with AutoDock4
types OA, HD, HD in O,H,H order. The waters stay rigid. This profile
does not model mobile waters, occupancy, displacement or the free
energy of water release.

`metadata['fixed_waters']` records the selection, resolved input indices
and MolSysMT recognition method, chemical state, software and attribution.
Each entry in `sites` identifies the oxygen by input labels where
available and lists three atoms in provider order, O then H by input
index. The following numbering also applies when the waters are
interspersed with the receptor.

| Field | Numbering |
| --- | --- |
| `input_atom_indices` | Zero-based, before either selection. Keep the original preparation map for earlier identities. |
| `selected_atom_indices` | Zero-based, on the extracted union used by existing preparation maps. |
| `prepared_atom_indices` | Zero-based, after MolSysMT projected the receptor. |
| `pdbqt_serials` | One-based, on the rigid receptor PDBQT. |

Pass the prepared receptor as `DockingProblem(receptor=..., ...)`.
The Vina adapter now copies the receptor and ligand metadata when
recording preparation. Previously an edit after docking could change the
live result. [Tests](../../../../tests/test_fixed_waters.py) exercise the
original input score, docking, saved result and subsequent caller edits
using a synthetic methanol and water system without residue labels.
The cookbook also exercises a two-item `dock_many` run on that control.

## Reproducing the 7U2Z inputs

[receptors.py](receptors.py) rebuilds the same 5,607-atom input using
the [original procedure](../openplbind_7u2z_shell_2026-12-27/README.md).
It uses Gasteiger–Marsili charges and AutoDock4 chemical-environment
typing. All three charge audits are consistent at +6 e. The first 3,408
names, types, charges, group identities and coordinates are unchanged.

| Requested water selection | Prepared atoms | H/556 PDBQT serials | Check |
| --- | ---: | --- | --- |
| None | 3,408 | absent | Original dry bytes |
| H/556 oxygen | 3,411 | 3409–3411 | Vina 1.2.7 accepted the input |
| All three modeled waters | 3,417 | 3412–3414 | Original three-water bytes |

The [receipt](receptors.json) includes all three SHA-256 values and the
water maps. H/556 always comes from input atoms 5601–5603. The oxygen
on the modeled input has ID 8368. MolSysMT read back both wet files
with maximum absolute component error below 0.000501 Å for coordinates
and 0.000501 e for partial charges. No new 7U2Z search ran. The
[earlier four paired searches](../openplbind_7u2z_pairs_2026-12-27/README.md)
tested the full set together. They cannot establish a benefit from
H/556 alone or a general retention rule.

## Limits of observed oxygen positions

[positions.py](positions.py) reopens the
[six previously identified waters](../openplbind_7la9_solvent_2026-12-28/tyr97.json)
of 7LA9. All six chains have the same ordered N, Cα, C and O atoms
at the [twelve shared BRD4 contact residues](../openplbind_7la9_2026-12-27/README.md#direct-contacts).
MolSysMT fits each copy to chain C, moving the water with its protein.
Tyr97, XR7 and solvent contribute no fit atoms. All 15 pairs use
nonperiodic distances. [positions.json](positions.json) stores both
fits and the oxygen identities. Values are rounded to six decimals in Å.

| Fit | Maximum anchor RMSD (Å) | Oxygen separation range (Å) | C versus E (Å) |
| --- | ---: | ---: | ---: |
| 48 backbone atoms | 0.260772 | 0.041582–0.297005 | 0.125795 |
| 12 Cα atoms | 0.237213 | 0.051310–0.282119 | 0.093981 |

These six observations share one crystal. The oxygen positions alone
establish neither hydrogen bonding nor a suitable docking model. On the
deposited structure, selecting the O atoms of JA/312 and LA/302 fails
the provider's complete-connectivity requirement. The synthetic control
also rejects oxygen without indexed hydrogens on a declared graph.
[Capped receptor chemistry](https://git.uibcdf.org/MolI/molsysmt/issues/655)
remains open.

## Replay

Use `MolI_dev@3.14` on Ixtlilton and the
[local resource controls](../../../local_development_resources.md).
From the checkout root set `scratch` to a new, empty, task-owned directory
under `.molsyssuite/`. The [shared folder](../../../shared_development_data.md)
holds the additional PDBQT, test receipts and replay scripts. The controls
reuse earlier data. Check the folder and its input manifests before use.

```bash
set -euo pipefail
test -d "${scratch:?Supply the empty directory}"
data=/fast_data_2/MolI/bindingmt/local_data
saved="$data/fixed-waters-20261228"
(
    cd "$saved"
    echo '404cb5515f4f092f658772fa20ba6c2442da8be6a11959d043f116fc8c7fd581  SHA256SUMS' | sha256sum -c -
    sha256sum --quiet -c SHA256SUMS
)
python -I -B - "$saved" <<'PY'
import json, sys
from hashlib import sha256
from pathlib import Path
saved = Path(sys.argv[1])
producer = json.loads((saved / "run.json").read_text())["producer"]
for name, digest in producer["prior_manifests"].items():
    assert sha256((saved.parent / name / "SHA256SUMS").read_bytes()).hexdigest() == digest
for name, digest in producer["scripts"].items():
    assert sha256(Path(name).read_bytes()).hexdigest() == digest
PY
cp "$saved"/*.py "$saved"/*.sh "$scratch/"
(
    cd "$scratch"
    mkdir tmp evidence
    bash frozen.sh
    bash repeat.sh ../.. replay
    bash focused.sh replay ../..
)
```

`repeat.sh` runs both controls, compares both summaries byte for byte
and runs the four cookbook cells and a synthetic pair. The incomplete
graph diagnostic is expected in the negative control. `focused.sh` runs
the selected tests with Pytest Receptor. Its `tests.sh` stages optional
test packages and the pinned Vina files in scratch without installation.

The producer used BindingMT `2cdaf8d8` plus the files hashed in
`run.json`, Python 3.14.10, MolSysMT `942c8483c`, RDKit 2026.09.2,
Pint, nm and ps. PyUnitWizard and SMonitor changed during live development.
The repeat used their `e26492d6` and `dd332330` sources in scratch.
Use the recorded source identities alongside the editable version strings.
`evidence/review.log` and `evidence/offline.log` record the fixed repeat.
Both local selections passed 320 tests, zero skips and seven warnings
in existing attribute and PDB controls. The initial input-score misuse
and the live metadata failure are retained separately in `run.json`.

The recorded jobs used CPU 13 at nice 10, one native worker, a 12 GiB
memory limit, 16 GiB reserve, no swap and no GPU. Peak sampled cgroup
memory was 939,425,792 bytes. Full suite, installed package and hosted CI
qualification remain separate. BindingMT owns the next [paired comparison
checks](../../../pending_proposals/select_molecular_states_and_record_preparation_decisions_for_docking.md#fixed-waters-in-rigid-receptors)
and reviews the shared receipts at that point.
