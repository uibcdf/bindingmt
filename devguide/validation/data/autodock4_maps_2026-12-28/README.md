# External AD4 maps and a single-water probe

28 December 2026 · [BindingMT #2](https://git.uibcdf.org/MolI/bindingmt/issues/2)
· [Comparing the approaches](../../water_docking.md#comparing-the-approaches)

The two experiments reuse the same 1UW6 receptor and region. They ask
different questions. [check.py](check.py) executes all six cookbook
cells and checks the external AD4 example on an isolated copy.

## What can we verify before a search?

The [map recipe](../../../../examples/binding_cases/autodock4_maps.md)
uses the inventory from the [original example](../../water_docking.md#external-1uw6-check).
The [report](maps.json) matches all 18 maps and the receptor against
that inventory. The declared physical types require `A`, `C`, `HD`,
`N` and `NA`. The hydrated example also requires `W`, in addition to
electrostatics and desolvation. Each map has 68,921 finite samples on a
41 × 41 × 41 grid with 0.375 Å spacing. Its center is
(83.64, 69.684, −10.124) Å and its side lengths are 15 Å.

The [offline tests](../../../../tests/test_autodock4_maps.py) exercise
the public validator without Vina. Verification covers the bytes and
grid declarations. It cannot establish whether the declared chemistry
is appropriate or which receptor AutoGrid actually used. With no prior
inventory the validator records hashes for review. It never reads a
path specified by a map header.

For a separate engine check, the driver verifies the prepared ligand
hash and calls the validator again on the copies. Vina 1.2.7 with AD4
scoring returned the original two poses, with identical raw output
SHA-256 `dd6621344aaded47e8e8d9f77816077ac0b6325a5726cd4dd0b5d2cfb51648c5`.
The standard BindingMT backend still rejects AD4 scoring.

## Where does one mobile water land?

The [probe recipe](../../../../examples/binding_cases/water_probe.md)
uses ordinary Vina scoring and a neutral modeled water as the sole
moving molecule. It uses only the box and the receptor from the first
experiment. Seeds 123, 124 and 125 returned 2, 5 and 4 poses respectively
at exhaustiveness 1 with a maximum of five poses each. All three results
passed `audit_result` with a receptor state ID and captured inputs.

MolSysMT grouped the oxygen positions by single linkage at 0.5 Å,
then grouped the seven centers at 1.6 Å. The [six candidates](candidates.json)
preserve every seed and pose ID. The first two groups have three and
four poses respectively, each from **three** seeds. Each of the other
four has one observation. The [offline summary checks](../../../../devtools/tests/test_autodock4_reference.py)
distinguish pose counts from seed counts and reopen the quantity records.

This small experiment omits the published WaterDock score filter,
larger search budget and classification. Recurrence alone establishes
neither occupancy nor an improvement in ligand docking. BindingMT next
needs independent structures for site evaluation and a matched
unhydrated AD4 control with the same physical ligand. Bind the exact
reviewed inputs to the search. Keep generated sites separate from
physical atoms pending [MolSysMT #807](https://git.uibcdf.org/MolI/molsysmt/issues/807).

## Replay locally

Use the [shared data](../../../shared_development_data.md) on Ixtlilton
with `MolI_dev@3.14`. The folder `ad4-maps-20261228/` contains the three
audited results in `searches/`, scripts, logs, resource traces and
Pytest Receptor artifacts. BindingMT retains both folders for the first
controlled site evaluation and external-map integration. From the
checkout matching the files in `run.json`, verify the two manifests.

```bash
set -euo pipefail
data=/fast_data_2/MolI/bindingmt/local_data
saved="$data/ad4-maps-20261228"
(
    cd "$saved"
    echo '16839c6cab9626eecd84142c7d5320a335d905bc4cdb521dd253c8e16d5a0049  SHA256SUMS' | sha256sum -c -
    sha256sum --quiet -c SHA256SUMS
    cd "$data/water-docking-20261228"
    echo '77623262129b95a66ae1b9b0ab18a40d7d20e761270a9016289a91afda7466a8  SHA256SUMS' | sha256sum -c -
    sha256sum --quiet -c SHA256SUMS
)
python -I -B - "$saved" <<'PY'
import json, sys
from hashlib import sha256
from pathlib import Path
producer = json.loads((Path(sys.argv[1]) / "run.json").read_text())
for name, digest in producer["files"].items():
    assert sha256(Path(name).read_bytes()).hexdigest() == digest, name
PY
```

Set `scratch` to an empty task directory directly under the checkout's
`.molsyssuite/`. Follow the [local resource policy](../../../local_development_resources.md)
for each serial step. The scripts verify and stage the engine and test
dependencies from `source-candidate-3611a93c-20261226/`. They use the
local editable providers. Check their identities in `evidence/regressions.log`
before replay.

```bash
test -d "${scratch:?Set the empty task directory}"
cp "$saved"/*.py "$saved"/*.sh "$scratch/"
(
    cd "$scratch"
    mkdir tmp evidence frozen
    python -I -B verify_engine.py
    bash selection.sh audit ../..
    bash repeat.sh repeat ../..
)
```

The producer was `d5b9d4c9` plus the files in `run.json`, Python 3.14.10,
MolSysMT `950998d1`, PyUnitWizard `6e15ba0d` and SMonitor `0f3f8880`.
An exploratory run lacked the external receptor state ID needed for
ranking audit. Only the complete rerun supplies the saved observations.
The regression selection passed **453 tests** with zero skips and two
attribute-drop warnings from merge and terminal atom addition. The
replay matched both summaries byte for byte and passed **95 tests** in
an overlapping selection. Both Pytest Receptor artifacts verified.
Jobs ran serially on logical CPU 13 at nice 10 with one native worker,
12 GiB maximum, a 16 GiB reserve and no GPU. Full, installed and remote
qualification remain open.
