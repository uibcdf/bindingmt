# Receiving external AD4 maps in the Vina backend

29 December 2026 · [BindingMT #2](https://git.uibcdf.org/MolI/bindingmt/issues/2)
· [Cookbook](../../../../examples/binding_cases/ad4_docking.md)
· [Replay and audit code](check.py)

**The dry and hydrated calls to `bmt.dock` reproduced both original
1UW6 PDBQT outputs byte for byte.** This covers one prepared nicotine
ligand, one rigid receptor, seed 123, one CPU, exhaustiveness 1, up to
two poses and a 3 kcal/mol window. The underlying implementation is
Vina 1.2.7 using AD4 scoring. [The earlier independent driver](../nct_2026-12-28/sample.py)
used the upstream Python interface directly.

| Search | Staged maps | Input rows | Physical rows per pose | Returned poses | Raw PDBQT SHA-256 |
| --- | ---: | ---: | ---: | ---: | --- |
| Dry | 17 | 13 | 13 | 2 | `e591ef0c419a54539b20ebac0d04c06d7d8f3296d233d3f8e52660925c85689d` |
| Hydrated | 18 | 15 | 13 | 2 | `dd6621344aaded47e8e8d9f77816077ac0b6325a5726cd4dd0b5d2cfb51648c5` |

Both calls checked the [19-file inventory](../autodock4_maps_2026-12-28/maps.json).
The dry call excluded W from the private directory given to Vina.
The projected dry input matches the [earlier dry control](../water_probes_2026-12-28/control.json).
W serials 13 and 15 belong to branches 1–7 and 2–14. The polar H
at serial 14 remains physical. Both records passed `audit_result` and
a fresh process reopened them with Vina unavailable.

## Contract and limits

[`VinaBackend.from_autodock4_maps`](../../../../bindingmt/engines/vina.py)
accepts a literal prefix, a complete trusted receptor and map digest
inventory and an explicit hydration flag. Pass this backend to `dock`
with `VinaProtocol(scoring='ad4')`. Use a receptor PDBQT file and one
unwrapped, prepared ligand PDBQT file or explicit text. The search box
must match the grid center and dimensions after the usual six-decimal
projection in Å. The energy window must be positive. No automatic
preparation, protocol torsion cuts, fixed-pose scoring or map generation
is available on this route. The ordinary Vina backend still rejects AD4.

- The [map checks](../../../../bindingmt/engines/autodock4_maps.py)
  use the actual physical atom types and verify headers, samples,
  inventory and receptor bytes. Each copied map must match again before
  loading. Only private files reach `load_maps`. The original PDBQT
  inputs retain hashes and optional byte captures. Map hashes identify
  the files needed for another run. They cannot prove how a third party
  computed them. Keep the external maps separately.
- [MolSysMT](https://git.uibcdf.org/MolI/molsysmt/commit/1e838a157f6e836517a00f7f5cd8987281cd4eb1)
  reads the ligand, tree, charges, coordinates and generated sites.
  The [adapter](../../../../bindingmt/engines/_vina_ad4.py) checks
  model order and identical physical and generated row identities
  across the input and output. The complete coordinate multiset per
  pose must agree with the numeric Vina output to PDBQT precision.
  Only physical atoms enter `DockingPose.coordinates` in written order.
- `provenance.backend_output.autodock4` preserves the raw pose text,
  map report, staged types and both hydrated projections. The site
  coordinates in each projection are in nm. Source and output positions
  can differ. Raw file lines contain these positions, so the identity
  check uses serial, row index, name, type, fragment and branch.
  The first live attempt exposed the error of comparing the entire
  line. A moving-site test now covers it.
- The original `engine_info` leaves grid spacing unset after
  `load_maps`. Score definitions obtain spacing from the verified maps
  and include a digest of the report. The five native energy columns
  are preserved in kcal/mol. On these four AD4 poses the fifth value
  agrees with the written `REMARK UNBOUND` including sign, for example
  −0.131 for the first hydrated pose. The wrapper docstring labels it
  `-intra`. We retain the observed value and label it `unbound`. The
  standard Vina and Vinardo column remains `intra_best_pose`.
- The [offline audit](../../../../bindingmt/core/audit.py) checks
  consistency of the saved evidence. The independent replay compares
  the external raw bytes, score totals, fifth column, site maps and
  physical coordinates (absolute tolerance 1e-10 Å). Reopening a
  result requires no external maps or Vina. Temporary paths document
  calls and do not serve as replay inputs.

This is objective six of the [eight water objectives](../../../checkpoints/2026-12-28_progress.md#water-docking).
It brings the working estimate to **6/8, or 75%**. The broader
pre-stabilization estimate remains 80%. A generated site has no assigned
occupancy. Next compare retained, displaced and unresolved sites against
versioned upstream postprocessing on the same raw poses. Then test a
fixed protocol on an independent pocket. This replay cannot measure
transfer or establish a preferred solvent model.

## Source and tests

The producer used the BindingMT `bindingmt/` Git tree
`ad72a4981e177af0a259fcfd6ad35cb0bd8c649c` exported from the index
over [3a961c04](https://git.uibcdf.org/MolI/bindingmt/commit/3a961c04c91727158f55bc4ed82951eb086384bf).
Its scratch stamp `0.5.0+31.g3a961c04.dirty` records the uncommitted
changes at measurement. `run.json` gives the precise files. The
regression used the same local code with an older editable version
stamp. The pinned MolSysMT export used its verified local Rust
extension and reported `0+unknown`. No installation changed.

**1,037 focused tests passed**, none skipped. Both warnings came
from the existing RDKit ligand mapping test. Terminal atom addition
dropped occupancy and B factors. Merging dropped the assignment
metadata for partial charges and atom types. The [adapter tests](../../../../tests/test_vina_ad4.py)
include changed maps before and during copying, changed ligand and
receptor, incorrect box, changed output, capture audit, cleanup and
a pm/fs control. The earlier 318 cases overlap. With the original
editable MolSysMT `950998d1`, 68 tests passed and four needed the
newer hydrated reader. Full-suite, installed and hosted validation
remain outside this development check.

The first repository check reported guide drift against unpublished
edits in a sibling checkout. The guide here is byte-identical to the
committed [MolSysSuite 441cbe65](https://git.uibcdf.org/MolI/MolSysSuite/commit/441cbe65ca71cfb78481a3fe0d4061af36873477)
copy. Use that clean checker and the published policy target for the
source and export checks. The sibling edits and synchronized guides
remain untouched.

## Replay on Ixtlilton

BindingMT retains `ad4-adapter-20261229/` in the
[shared data directory](../../../shared_development_data.md) through
the first site classification check or next independent pocket. Keep
the original `nct-20261228/` and its upstream inputs. The archive
contains the two captured JSON results in `results/` and the original
logs, resource traces, Pytest Receptor artifacts and staging scripts.

Use `MolI_dev@3.14` and a fresh task directory immediately below the
checkout's `.molsyssuite/`. Apply the [local resource limits](../../../local_development_resources.md)
to each command serially. This run used one logical CPU and one
native worker at nice 10, no GPU, a 12 GiB limit and a monitored
16 GiB reserve.

```bash
saved=/fast_data_2/MolI/bindingmt/local_data/ad4-adapter-20261229
(
    cd "$saved"
    echo 'b0f7fdd49c9b810b3c979b79bf1933963e6511459200efc9a98ce445a2a2ea2e  SHA256SUMS' | sha256sum -c -
    sha256sum --quiet -c SHA256SUMS
)
test -d "${scratch:?Set the task directory}"
cp "$saved"/*.sh "$saved/guard.py" "$scratch/"
cd "$scratch"
mkdir tmp cache mpl journals evidence
bash stage.sh
bash study.sh repeated ../.. "$saved/results"
bash regression.sh regression ../..
```

`study.sh` verifies the earlier input archive, runs all three cookbook
cells and audits both new and archived captures. To inspect only the
archived results after staging, run the following in the same directory.

```bash
(
    source nct-env.sh offline ../..
    python -B "$target/devguide/validation/data/ad4_adapter_2026-12-29/check.py" "$saved/results" "$DATA/nct-20261228"
)
```
