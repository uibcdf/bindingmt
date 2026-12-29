# Water-probe sites and a paired AD4 control

28 December 2026 · [BindingMT #2](https://git.uibcdf.org/MolI/bindingmt/issues/2)
· [Cookbook](../../../../examples/binding_cases/water_probe_sites.md)
· [Methods and alternatives](../../water_docking.md#comparing-the-approaches)

**Requiring recurrence across all seeds would miss a shared position
in the original search.** Its two sites seen with every seed had zero matches.
Site 4 appeared only with seed 124, yet matched an observed oxygen in
each of two crystal structures. At higher effort both shared positions
were recovered, along with many candidates lacking a match.

## Single-water searches

Reopen captured `DockingResult` objects with
[`summarize_water_probes`](../../../../bindingmt/water_probes.py).
The [original preparation](../../../../examples/binding_cases/water_probe.md)
uses MolSysMT to establish a neutral indexed water before export.
The summary checks a rigid OA,HD,HD probe with matching atom identifiers,
charges, submitted bytes, export and pose maps. Keep the same receptor
state, receptor and partner hashes, protocol except for seed, search
box, versions and resolved Vina settings. These are internal consistency
checks. They cannot authenticate a saved result, reconstruct the chemical
graph or prove that someone left the pose coordinates unchanged.

Use ordinary Vina 1.2.7 scoring on one CPU. The [larger search](sample.py)
reuses the prepared inputs byte for byte and the same seeds, 123, 124
and 125. The two changed parameters are coupled in this comparison.

| Summary | Exhaustiveness | Pose cap per seed | Returned poses | First centers | Final sites | Seen with all three seeds |
| --- | ---: | ---: | --- | ---: | ---: | ---: |
| [Original](sites.json) | 1 | 5 | 2, 5, 4 | 7 | 6 | 2 |
| [Expanded](expanded.json) | 20 | 20 | 20, 20, 20 | 23 | 22 | 17 |

MolSysMT measures oxygen distances in the submitted frame without
periodic wrapping. Single linkage at 0.5 Å groups overlapping predictions.
At 1.6 Å each first-pass center has equal weight. All returned poses
participate. This borrows the two distances and repeated searches from
[WaterDock](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0032036).
There is no extra energy filter, displacement prediction or classifier.
Changing the second cutoff to 1.0 Å yields seven sites for the original
search. The site index is local to one summary.

## Crystal comparison

[check.py](check.py) uses the deposited asymmetric units from
[RCSB 1UW6](https://www.rcsb.org/structure/1UW6),
[RCSB 1UV6](https://www.rcsb.org/structure/1UV6) and
[RCSB 5BP0](https://www.rcsb.org/structure/5BP0).
[crystals.json](crystals.json) records input SHA-256, correspondence,
fitted RMSD, water identities, nearest distances and matches.

Fit each structure with MolSysMT using the 24 receptor Cα atoms within
10 Å of the 1UW6 box center. Each matches exactly once on chain A or B,
residue number, residue name and atom name. Only the protein defines
the fit. Select HOH oxygen atoms from the entire fitted model inside
the 15 Å cube, including its faces. Require **mutual nearest neighbors
within 1.5 Å**. This is a local criterion for this comparison. Ties
follow the first local position. The rule allows unmatched sites and
waters and does not maximize the number of assignments.

| Entry | Fit RMSD (Å) | Ligand in this box | Observed O | Original matches | Expanded matches | Expanded sites without match |
| --- | ---: | --- | ---: | ---: | ---: | ---: |
| 1UW6 | 0.000 | NCT A/1208 | 8 | 3 | 7 | 15 |
| 1UV6 | 0.829 | No CCE atoms | 0 | — | — | — |
| 5BP0 | 0.174 | FN1 A/302 | 2 | 1 | 2 | 20 |

1UW6 is the receptor's own crystal. 5BP0 is a separate deposition with
a different ligand. 1UV6 has neither a modeled water oxygen nor a CCE
atom in this A/B box. Its empty reference is unevaluable. Other pockets
in that crystal were not searched.

The two structures with usable observations were also compared directly,
using the same rule without any predicted positions. Two oxygen pairs
matched. Distances below are in Å. Site numbers start at zero.

| 1UW6 · 5BP0 | O–O | Original site | Expanded site | Expanded distance to 1UW6 · 5BP0 |
| --- | ---: | --- | ---: | --- |
| A/2042 · A/416 | 0.279 | none | 1 | 0.483 · 0.303 |
| A/2090 · B/426 | 0.266 | 4 | 8 | 0.347 · 0.549 |

**Boundary check.** Comparing floating-point bounds directly first
placed sites 2 and 20 just outside the box. At Vina's submitted box
precision, the minimum signed distance to a face rounds to zero at
six decimals in Å for expanded sites 2, 9 and 20 and 1UW6 A/2078.
The summary marks them `boundary` and retains all centers. Neither
search has exterior centers. Repeating the assignments on strictly
interior positions gives 3/7 and 6/7 for 1UW6, and 1/2 and 2/2 for
5BP0. The two shared positions remain inside. The JSON stores local
indices for each comparison. Use `expanded_interior_indices` and
`interior_water_indices` to recover the complete axes.

The higher budget improved observed coverage here but increased
unmatched predictions. The experiment was retrospective, with a
ligand-defined region and one spatial pocket per entry. It cannot
estimate general accuracy or occupancy. An unmatched prediction does
not establish that a water is absent. Before choosing sites automatically,
test more pockets with a fixed budget and thresholds and evaluate whether
retaining a modeled water improves ligand recovery against a matched
control.

## External AD4 control

[control.py](control.py) reruns a dry control alongside the
[upstream 1UW6 example](https://autodock-vina.readthedocs.io/en/latest/docking_hydrated.html)
as independent searches with Vina 1.2.7 AD4 scoring, one CPU, seed 123,
exhaustiveness 1, up to two poses and a 3 kcal/mol window.
The [paired record](control.json) preserves native totals separately.

For this exact input only, the reviewed dry fixture omits lines 19 and
23 of the upstream ligand. Every other byte remains unchanged. SHA-256
pins both files. The omitted rows are generated sites 13 and 15.
MolSysMT confirms the 13 remaining atoms including H serial 14 and the
two branches (1,7) and (2,14) in the dry input and output. The dry
directory contains the same receptor and 17 common maps. The hydrated
directory also has the W map. BindingMT validates each isolated
inventory before Vina loads it.

Both searches returned two poses. The hydrated raw output matches the
[earlier run](../../water_docking.md#external-1uw6-check) byte for byte.
A first positional check on the dry output failed because Vina's numeric
array and written PDBQT have different internal order in both poses.
The existing adapter verifies the complete coordinate multiset per
pose to three decimals in Å. MolSysMT supplies identities on the written
axis. Do not assign written labels by numeric row position.

The original dry control remains a frozen independent input. Use the
provider below to recover the physical projection in new checks.
Native score differences across these inputs cannot establish an
advantage or a water displacement free energy.

## Receiving the hydrated reader

BindingMT independently received [MolSysMT #807](https://git.uibcdf.org/MolI/molsysmt/issues/807)
from [`1e838a157`](https://git.uibcdf.org/MolI/molsysmt/commit/1e838a157f6e836517a00f7f5cd8987281cd4eb1).
The [consumer check](receive.py) uses the file and text forms of
`read_hydrated_poses` on the official prepared input and the raw output
of a new Vina 1.2.7 run. The physical ligand matches the dry input
byte for byte. Running AD4 on that projection and on the hydrated input
reproduced both previous output hashes. The provider keeps physical
serials 1–12 and 14 and returns sites 13 and 15 on branches 1→7 and 2→14.
Reversing the selected models reverses both axes. Both Recorda receipts
reopened with the expected source, projection hashes and model indices.

The [result](receive.json) records the generated site coordinates and
the RMSD in Å between each pair of ligand poses, measured by MolSysMT
in the receptor frame without fitting or symmetry correction. Dry
models are rows and hydrated models are columns.

| Dry model | Hydrated 1, 12 heavy atoms | Hydrated 2, 12 heavy atoms | Hydrated 1, 13 physical atoms | Hydrated 2, 13 physical atoms |
| --- | ---: | ---: | ---: | ---: |
| 1 | 0.160849 | 1.615771 | 0.157927 | 1.567916 |
| 2 | 2.179890 | 1.139360 | 2.168120 | 1.170756 |

These values measure changes between two searches with one seed.
The provider maps end at prepared rows. The subsequent
[nicotine study](../nct_2026-12-28/README.md) establishes the
correspondence to deposited NCT and evaluates recovery. Blank-charge `dry.py`
derivatives, water retention and integrated AD4 docking remain outside
the reader check. No provider checkout or editable install was changed.

## Replay locally

From the BindingMT checkout in `MolI_dev@3.14` on Ixtlilton, verify
the [three shared archives](../../../shared_development_data.md).
BindingMT retains these files through the next independent site
evaluation and AD4 integration. The PDB files are the public RCSB
downloads listed in `run.json`. The original example and its license
remain in `water-docking-20261228/reference/`. Use the producer files
matching the new `run.json`. The prior records retain their own
[original](https://git.uibcdf.org/MolI/bindingmt/src/commit/d5b9d4c9896553ccd1289851272f102158a9bb55/devguide/validation/water_docking.md)
and [map-check](https://git.uibcdf.org/MolI/bindingmt/src/commit/7c1524d093338ae87605bf0ba48b1d208b5ea3b3/devguide/validation/data/autodock4_maps_2026-12-28/README.md)
revisions.

```bash
set -euo pipefail
data=/fast_data_2/MolI/bindingmt/local_data
saved="$data/water-probes-20261228"
earlier="$data/ad4-maps-20261228"
(
    cd "$saved"
    echo 'b20553934f0bcf7007b4c7e3da3a5a186e37a77dc3f774d44ab1c17492fd8178  SHA256SUMS' | sha256sum -c -
    sha256sum --quiet -c SHA256SUMS
    cd "$earlier"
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

Set `scratch` to an empty task directory directly under `.molsyssuite/`.
Apply the [local resource policy](../../../local_development_resources.md)
for each serial step. The scripts verify previously staged Vina and test
dependencies from `source-candidate-3611a93c-20261226/`. Check current
provider revisions against `evidence/regression.log`. The original
searches stay in `ad4-maps-20261228/searches/` and the new ones in
`water-probes-20261228/expanded/`.

```bash
test -d "${scratch:?Set the empty task directory}"
cp "$saved"/*.sh "$earlier"/{tests.sh,verify_engine.py,identity.py} "$scratch/"
cp -R "$saved/pdb" "$saved/expanded" "$scratch/"
(
    cd "$scratch"
    mkdir tmp evidence frozen
    python -I -B verify_engine.py
    bash selection.sh audit ../..
    bash recheck.sh repeat ../..
)
```

`repeat.sh` reruns the external dry and hydrated controls, reopens
both probe populations without Vina, executes the three new cookbook
cells and repeats the crystal comparisons. It checks the four JSON
files byte for byte and runs the [offline observations](../../../../devtools/tests/test_water_probe_references.py)
and focused tests. `rerun.sh` repeats the three expanded searches using
[sample.py](sample.py). It prints both BindingMT version strings and
compares all remaining summary fields. Use the recorded source hashes
to identify the producer independently of editable version metadata.

**Local checks.** Python 3.14.10, parent `7c1524d0` plus the files
identified in `run.json`, MolSysMT `950998d1`, Vina 1.2.7. The
regression selection passed 484 tests with zero skips and two
attribute-drop warnings from merge and terminal atom addition. The
overlapping replay selection passed 91 tests. Both Pytest Receptor
artifacts verified. The [new tests](../../../../tests/test_water_probes.py)
exercise mixed settings, damaged captures, repeated seeds, stale maps,
single-site grouping and unit-sensitive box margins. Logs include the
preliminary axis and boundary checks. Jobs ran serially on CPU 13 at nice
10, one native worker, 12 GiB maximum, 16 GiB reserve and no GPU.
Full-suite, installed and remote checks remain open.

### Repeat the provider check

Use the same verified data and scratch layout above. The provider
check was a separate increment after [`4df6d539`](https://git.uibcdf.org/MolI/bindingmt/commit/4df6d5395e54cf1ab7d0cc4d1ef79bb794ef5546).
It needs the specified Git object in the sibling MolSysMT checkout
and the previously built local Rust extension. The staging script
checks both identities, exports only the provider package and preserves
the working tree. Its unstamped version string is `0+unknown`. The
Recorda source revision was `90017534`. The 91 checks against this
provider include the [physical-axis test](../../../../devtools/tests/test_hydrated_reception.py)
and the Vina output tests. There was one attribute-drop warning from
terminal atom addition. The nm/ps and pm/fs runs produced identical
`receive.json`. The shared archive contains the receipts, scripts,
logs and Pytest Receptor artifacts for review at AD4 integration.

```bash
reader="$data/hydrated-reader-20261228"
(
    cd "$reader"
    echo 'f635fc55ec75e5bb9aae286631189ef185318a7949611f372e61ff0cc0e01c47  SHA256SUMS' | sha256sum -c -
    sha256sum --quiet -c SHA256SUMS
)
cp "$reader"/*.sh "$scratch/"
(
    cd "$scratch"
    bash provider.sh
    bash check-receive.sh readback ../.. pm
)
```
