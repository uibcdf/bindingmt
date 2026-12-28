# 7LA9 · testing local changes at Leu164 with the XR7 site fixed

27 December 2026 · [BindingMT #100](https://git.uibcdf.org/MolI/bindingmt/issues/100)
· [Cookbook](../../../../examples/binding_cases/leu164.md)
· [Original site](../openplbind_7la9_2026-12-27/README.md)
· [Starting models](../openplbind_xr7_model_2026-12-27/README.md)

**One overlap can be removed while preserving all measured positions.**
In this finite test removing both requires replacing two observed
coordinates outside the site. Keep the original assembly intact.
Use these copies for geometry comparisons only.

## Primary comparison

[The previous experiment](https://git.uibcdf.org/MolI/bindingmt/src/commit/6439ad5155a19072c890d70dee9f05caf682da4a/devguide/validation/data/openplbind_xr7_model_2026-12-27/README.md)
left two overlaps in both capped Thr60 φ controls. On chain C the
reconstructed Leu164 CG approaches its own backbone O. On E the
measured Leu164 CD1 approaches the added N-methylamide (NME) N.
The native sequence continues past Leu164. Neither the acetyl (ACE)
nor NME groups were observed.

The [prescription](https://git.uibcdf.org/MolI/bindingmt/issues/100)
fixed assembly 3, frame 0 and the 1,955-atom `tp-phi-60` starting
copy. [leu164.py](leu164.py) verifies the parent file digests and
uses MolSysMT to shift each torsion separately by ±2°, ±5°, ±10°,
±15° and ±20° from the same starting point. No fit, periodic images,
minimization or random search enter the comparison. χ1 uses N–CA–CB–CG
and χ2 uses CA–CB–CG–CD1. Positions below are zero-based on the
capped copies only. Each axis has ten completed trials.

| Chain and torsion | Atoms allowed to move | Output positions | Starting angle | Shifts removing just that pair |
| --- | --- | --- | ---: | --- |
| C χ1 | Reconstructed CD1, CD2, CG | 892, 893, 894 | −177.000° | +5°, +10°, +15°, +20° |
| E χ2 | Observed CD1, CD2 | 1794, 1795 | 47.874° | +10°, +15°, +20° |
| E χ1 | Observed CG, CD1, CD2 | 1793, 1794, 1795 | 167.080° | +5°, +10°, +15°, +20° |

Use MolSysMT elemental van der Waals radii and count signed overlaps
at least 0.4 Å. An unordered pair must include one of the 21 generated
heavy atoms or one of the three potentially mobile E atoms. The other
atom may be any heavy atom. Each screen evaluated 46,196 pairs after
excluding 88 linked by up to three stored bonds. No pair was
unassessed and no witness list was truncated. Adding the three E
atoms to the old screen left the starting witnesses unchanged.
For −15° and −20° on either E axis a new CD1–backbone C overlap
appeared within E Leu164. The four trials are retained.

Require exact movement masks, no new witness and removal of the
targeted pair alone. Rank eligible trials per chain by fewest
observed positions moved, then smallest maximum displacement, then
absolute and signed increment. E χ1 +5° moved three observations by
up to 0.2172 Å. E χ2 +10° moved only two and won under the first
criterion. C χ1 +5° moved only reconstructed atoms, by up to 0.2172 Å.

Apply these increments together from the original starting copy
and transfer without refitting to the other two parents. `generated`
is the separate C-only control. `tp-caps` retains the original ACE
orientations as an adverse control. The counts in the last column
include all three original ACE–Thr60 OG1 overlaps on that parent.

| Model | C CG–O (Å) | E CD1–NME N (Å) | Maximum overlap (Å) | Pairs ≥0.4 Å |
| --- | ---: | ---: | ---: | ---: |
| `tp-phi-60` | 2.725452 | 2.724263 | 0.525737 | 2 |
| `tp-phi-60-generated` | 2.821606 | 2.724263 | 0.525737 | 1 |
| `tp-phi-60-joint` | 2.821606 | 2.961333 | 0.398394 | 0 |
| `tp-phi-120-joint` | 2.821606 | 2.961333 | 0.398394 | 0 |
| `tp-caps-joint` | 2.821606 | 2.961333 | 0.952091 | 3 |

## Sensitivity to the threshold

The primary result lies just 0.001606 Å below the cutoff. After
seeing it, we recorded a second prescription on the same issue.
Rescreen at **0.35 Å** and compare two additional copies with C χ1
+10° and E χ2 +10°. The extra C displacement affects generated atoms
only. Its maximum increases to 0.4340 Å. The E displacements are
unchanged. Keep this post-hoc check separate from the original ranking.

| Parent | Starting count | C +5°, E +10° | C +10°, E +10° | Maximum for the extra copy (Å) |
| --- | ---: | ---: | ---: | ---: |
| `tp-phi-60` | 3 | 2 | 1 | 0.353053 |
| `tp-phi-120` | 2 | 1 | 0 | 0.302179 |
| `tp-caps` | 6 | 5 | Untried | — |

The C-only control has three pairs at 0.35 Å. After the larger
C shift on `tp-phi-60`, the sole remaining overlap involves E ACE O
and Thr60 C (902 and 909). It precedes the Leu164 shifts. The
`tp-phi-120-sensitivity` copy passes both local screens. The result
does not establish a preferred terminal conformation.

## What stayed fixed

The three parents, 30 single shifts and six saved copies gave the
same **115 direct protein–XR7 pairs at 4 Å**, including multiplicities.
The comparison uses the previously verified 1,920-atom map, all 1,767
observed protein atoms plus 21 generated heavy atoms against the 61
observed XR7 atoms. The saved site contains 60 protein atoms. All
site, ligand, backbone, cap and solvent positions were unchanged
relative to each respective parent. The six bonds incident to the
mobile atoms retained their lengths within 10⁻⁶ Å. Measured torsion
changes agreed within 10⁻⁵ degrees after wrapping.

The six H5MSM copies were reopened and their atom labels, stored
bond endpoints, coordinates, occupancies and B factors checked. For
each copy with E χ2 changed, the observation-to-output correspondence
still identifies the atom. Its coordinate can now be modelled.

| E atom | Assembly → output | Shift (Å) | Original occupancy | Original B (Å²) |
| --- | --- | ---: | ---: | ---: |
| Leu164 CD1 | 1765 → 1794 | 0.251566 | 1 | 82.82 |
| Leu164 CD2 | 1766 → 1795 | 0.259078 | 1 | 87.63 |

Only these two observations lose occupancy and B factor on the
moved copies. Their original values remain in `replaced_observations`.
The C-only model retains all 1,920 measured positions and annotations.
Generated positions throughout retain missing experimental annotations.

## Replay offline

Use the [local limits](../../../local_development_resources.md),
[verified data](../../../shared_development_data.md), the sibling
MolSysMT checkout and `MolI_dev@3.14`. Start at the BindingMT root
with `scratch` set to a new owned directory. The commands check the
sources and resource correction, load a private MolSysMT source
export, rebuild all six copies and compare the measured JSON. H5MSM
container identifiers can change. The original files have their
own hashes.

```bash
set -euo pipefail
test -d "${scratch:?Set scratch to a new task directory}"
data=/fast_data_2/MolI/bindingmt/local_data
study="$data/openplbind-7la9-leu164-20261227"
prior="$data/openplbind-chemical-references-20261227"
scripts="$PWD/devguide/validation/data/openplbind_7la9_leu164_2026-12-27"
verify_files() (
    cd "$1"
    echo "$2  SHA256SUMS" | sha256sum -c -
    sha256sum --quiet -c SHA256SUMS
)
verify_files "$study" 6db35b88bd8a108bc21bf97fda601d14b9f09dce69048c93abfa175a61ab1078
verify_files "$prior" a45387ec935b57243ecd92ce8812614abe5666d092e1364dcfe5cf9bfdd0d5d9
verify_files "$data/openplbind-7la9-20261227" 0c2e93994a6ac2a979065d3167b8e29e3385a68ae05736521fb0b45a58e77887
verify_files "$data/openplbind-xr7-model-20261227" d014f98455ae89d5ebda0726fe3305a6ede43bf10a79641ae4a6e6dc954bbd53
python -I -B "$scripts/usage.py" "$data" > "$scratch/usage.tsv"
cmp "$scripts/usage.tsv" "$scratch/usage.tsv"
python -I -B - "$study" <<'PY'
import json, sys
from hashlib import sha256
from pathlib import Path
files = json.loads((Path(sys.argv[1]) / "manifest.json").read_text())["producer"]["scripts"]
for path, digest in files.items():
    assert sha256(Path(path).read_bytes()).hexdigest() == digest, path
PY
provider="$scratch/provider"
mkdir "$provider"
rev=560fdfd94ab4ef46edf6097b9054fc0ade60c028
git -C ../molsysmt archive "$rev" molsysmt | tar -xf - -C "$provider"
cp -L ../molsysmt/molsysmt/_rust.abi3.so "$provider/molsysmt/"
python -I -B "$prior/overlay.py" "$provider" "$scripts/leu164.py" "$data" "$scratch/models"
cmp "$study/comparison.json" "$scratch/models/comparison.json"
```

## Custody and checks

BindingMT maintains `openplbind-7la9-leu164-20261227/`
through the next receptor decision. The profile, attempts and producer
files are in `run.json`, `manifest.json` and `evidence/`. For resource
values use the correction below. The six H5MSM filenames match the
keys in `comparison.json` under `models`. Its SHA-256 is
`43ee3703d8eaa58ebee5cc86ea12bed985e4a880280fa6cc9300e57b9f87122d`.
The `starts` and `trials` rows retain all starting and single-axis
results, including failed shifts. `target_distances_A` follows C then E.
The earlier `evidence/primary.json` matches the corresponding primary
rows exactly. `evidence/primary.py` is the pre-sensitivity snapshot
and uses the same relative layout as [leu164.py](leu164.py).

The baseline used BindingMT `6439ad5155a19072c890d70dee9f05caf682da4a`
plus the new producer, MolSysMT [560fdfd9](https://git.uibcdf.org/MolI/molsysmt/commit/560fdfd94ab4ef46edf6097b9054fc0ade60c028)
and the native extension checked in `overlay.py`. The temporary
MolSysMT source reports `0+unknown`. Use the Git revision and native
digest in the manifest. Python 3.14.10, PyUnitWizard `e26492d6`,
Pint 0.25.3, NumPy 2.5.5, mmCIF 1.1.1 and h5py 3.16.0 were used.
The nm, ps and radian policy and the pm, ps and degree control
yielded identical decisions. Numeric differences in the reports
were below 10⁻¹⁰ in their respective units. No GPU was visible.
Each serial job used CPU 13 at nice 10 with a 12 GiB ceiling
and 16 GiB reserve. The combined comparison took 31.07 s.

One early display probe expected a bond array instead of a list.
The next used an unsupported setter keyword. Both stopped before
the main comparison. `metadata.py` verified `selection` and the
corrected list handling. No resource interruption occurred.
The [adverse controls](../../../../devtools/tests/test_7la9_leu164.py) cover substituted
witnesses, mobility masks, metadata, ranking and parent identity.
All 496 focused tests and the three cookbook cells passed locally.
No full suite, hosted CI, installation change or docking ran.

## Resource correction on 27 December

Use [usage.tsv](usage.tsv) for the 17 jobs under `openplbind-xr7-model-20261227`
and the eight under `openplbind-7la9-leu164-20261227`.
In the two frozen `run.json` files a column offset put maximum free
disk bytes under `peak_sample_bytes` and maximum sampled cgroup
memory under `tasks`. [usage.py](usage.py) verifies the manifests,
all original resource traces and this exact discrepancy. It reads
`cg_memory` and `tasks` by header and checks the original exit,
elapsed time and minimum available memory. Maximum samples per
study were 504,541,184 and 281,481,216 bytes respectively. Task
counts peaked at four and five. The live guard used the correct
fields. The error affected only the later summary. No scientific
measurements or historical files changed.

## Decision

Keep `tp-phi-60-generated` as the fixed-observation control and
`tp-phi-120-sensitivity` as a separate geometry for later assessment.
Partial connectivity limits bond exclusions. This local heavy-atom
screen cannot judge the entire structure, missing residues, hydrogen
geometry or energies. BindingMT still needs a choice of receptor ends
and complete chemical assignments through [MolSysMT #655](https://git.uibcdf.org/MolI/molsysmt/issues/655).
The separate neutral XR7 hypothesis stays outside the observed
assembly. Next, check which of the [nine waters and EDO](../openplbind_7la9_2026-12-27/README.md#water-and-ethylene-glycol)
place the same solvent oxygen near both a protein and a ligand N
or O. Keep the two EDO oxygens distinct. Such proximity alone
cannot establish hydrogen bonding or solvent retention.
