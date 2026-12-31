# Independent pocket check with 1IEP and imatinib

29 December searches · 31 December 2026 evaluation · [BindingMT #2](https://git.uibcdf.org/MolI/bindingmt/issues/2)
· [Cookbook](../../../../examples/binding_cases/evaluate_water_sites.md)
· [Observations](observations.json)

**Both preparations recovered the ligand in the first pose for all
three seeds.** The first pose moved farther from the deposit with
generated water sites in every pair. Hydrated calls took 2.27 times
the total dry call time on one CPU. A single reference oxygen matched
across the three first poses. This second pocket demonstrates the
workflow. Three seeds on one bound starting geometry cannot establish
a general solvent policy.

## Ligand recovery and search cost

| Seed | Dry RMSD (Å) | Hydrated RMSDs in native order (Å) | Dry (s) | Hydrated (s) |
| ---: | ---: | ---: | ---: | ---: |
| 123 | 0.324 | 0.932, 1.790 | 485.02 | 1116.30 |
| 124 | 0.284 | 0.929 | 488.53 | 1132.86 |
| 125 | 0.279 | 0.927, 1.790 | 506.61 | 1112.24 |

All six searches completed and passed the offline audit. Four of the
six returned just one of the two requested poses. All eight physical
poses met the 2 Å criterion. The first was also the closest in each
search. For both top one and any returned, 3/3 paired seeds recovered
in both arms, with zero gains, losses, misses or incomplete pairs.
Native elapsed times totaled 1480.16 and 3361.40 seconds. The complete
unit including startup and checks took 4900.34 seconds, with a peak
of 916.1 MiB and no swap. Earlier interrupted work is separate below.

## Observed water positions

| Seed | Model | Retained | Displaced serials | Unresolved serials | Matched W → oxygen | Distance (Å) | Unmatched W | Missed O |
| ---: | ---: | ---: | --- | --- | --- | ---: | ---: | ---: |
| 123 | 1 | 6 | 28, 32, 49 | — | 21 → 4582 | 1.166 | 5 | 14 |
| 123 | 2 | 7 | 49 | 43 | — | — | 7 | 15 |
| 124 | 1 | 6 | 28, 32, 49 | — | 21 → 4582 | 1.150 | 5 | 14 |
| 125 | 1 | 6 | 28, 32, 49 | — | 21 → 4582 | 1.130 | 5 | 14 |
| 125 | 2 | 8 | 32 | — | — | — | 8 | 15 |

All 45 W decisions are accounted for. Of 33 retained rows, three
match **the same** HOH A/75. Another 11 were displaced. W43 in
seed 123, model 2 had no grid sample. The `labels` in the observations
follow the registered W serial order. Nearest indices and distances
follow the retained serials. Unmatched and missed lists are per model.
All 45 names were WAT, outside the script's name-based overlap screen.
The pinned processor emitted two SyntaxWarnings per model. A sampled
grid value alone cannot validate a water position or a bridge.
Next use MolSysMT to check distances to the receptor and the moving
ligand independently, preserving the original labels.

## Selection and frozen comparison

We [registered the protocol in Forgejo](https://git.uibcdf.org/MolI/bindingmt/issues/2)
before either search. The [prospective rules](https://git.uibcdf.org/MolI/bindingmt/src/commit/69d88cc557c39a9027f72260fbaf8d3111451a2e/devguide/validation/water_docking.md#independent-pocket-protocol)
exclude the 1UW6 family. That eliminated the only W map already in the
shared inventory. We then considered the pinned Vina `example/*/solution`
map inventories in path order. `basic_docking/solution` was first and
eligible. We inspected no later candidate to replace it. 1IEP is independent
of 1UW6 for the water question. It was previously used in [BindingMT
adapter controls](../../1iep_external_pdbqt.md).

- [RCSB 1IEP](https://www.rcsb.org/structure/1IEP) supplies the
  [deposited coordinates](https://files.rcsb.org/download/1IEP.pdb).
  The rigid receptor and original ligand SDF are identical to the
  reviewed `tests/data/vina_torsions` copies. Chain A has 274 matching
  Cα labels and positions within 1e−6 Å. No named receptor waters
  are included. The cube centered at (15.190, 53.903, 16.917) Å with
  side 19.5 Å contains one complete STI copy, A/201. The 15 HOH oxygen
  indices include A/144 on the boundary.
- External AutoDock Vina examples at `bb64e5e26b520569a86360d69248069b5e665b3f`
  supplied the prepared receptor, ligand SDF, upstream license, grids
  and scripts. `mapwater.py` combined OA and HD with BEST and the
  default weight 0.6. Its invalid escape produced a SyntaxWarning.
  Meeko `f1718c20e5af149d98859918ceda62e63179864c` with `-w` prepared
  the hydrated input separately. Neither tool is a new runtime dependency.
  Receptor and ligand preparation remain unassessed. The common inventory
  contains the receptor and 18 maps. Vina receives 17 maps in the dry arm.
- [Registration code](freeze.py) checks all 40 physical rows against
  the SDF and fixes the one-to-one 37-heavy-atom map to the deposit
  by element and unique position within 0.001 Å before any pose is
  available. The prepared ligand starts in the deposited frame. Both
  arms use those physical atoms, including three H. Only the hydrated
  arm uses the nine extra W sites. MolSysMT provides the projection,
  labels and geometry. The supplied inputs have no independent
  protonation, bond assignment or grid-generation qualification here.
- [Search code](sample.py) uses BindingMT [69d88cc5](https://git.uibcdf.org/MolI/bindingmt/commit/69d88cc557c39a9027f72260fbaf8d3111451a2e),
  Vina 1.2.7 AD4, one CPU, seeds 123, 124 and 125, dry then hydrated,
  exhaustiveness 8, up to two poses within 3 kcal/mol. No budget was
  changed in response to poses. [Protocol](protocol.json) SHA-256
  `7f5120a49b95f3f4c272a8657c58a8f215d36dcb86a59ac9829d3f8fb2db3cdc`.
  Input and script manifest `frozen.sha256` SHA-256
  `14573d9c5eb9d782c92f2a84baa4259a482ec224006c1c405854baea8b4526ad`.
- [Evaluation code](evaluate.py) reopens the saved records with Vina
  disabled. It validates the captures, inputs, box and protocol, then
  projects only the registered heavy atoms for `evaluate_redocking`.
  It preserves native order and uses positional RMSD ≤2 Å with no fit,
  symmetry reassignment or reranking. `compare_redocking` pairs by seed.
  Short returns keep their actual size. Failed arms exclude the entire
  pair from paired rates.
- [Site classification](../../../../examples/binding_cases/water_sites.md)
  runs the pinned `dry.py` on each raw hydrated model. The
  [evaluator](../../../../bindingmt/water_evaluation.py) compares only
  retained rows in that pose to the selected oxygens. It requires
  mutual nearest neighbors within 1.5 Å, including the cutoff, with
  ties settled by first local position and no periodic wrapping.
  A separate reduction of the full MolSysMT distance matrix checks each
  match, nearest distance and both unmatched populations.

## Source and checks

This is a local development control on Ixtlilton, Linux x86_64,
`MolI_dev@3.14`, Python 3.14.10, Pint, nm and ps. MolSysMT
[1e838a15](https://git.uibcdf.org/MolI/molsysmt/commit/1e838a157f6e836517a00f7f5cd8987281cd4eb1)
was exported into scratch with the verified local Rust extension.
It supplies the hydrated reader missing from the older editable source.

The [PyUnitWizard notice](../../../pending_proposals/review_python_ecosystem_policy_adoption.md#pyunitwizard-minimum-on-29-december-2026)
arrived during the initial series. That source tree matched 0.29.7
but both its stamp and distribution metadata were older. We stopped
the unit at 16:05:57 CDMX after 658.911 seconds. The first dry search
had returned one pose in 484.485 seconds and the hydrated search was
interrupted. Both are excluded. The archive preserves `interrupted/`
and `evidence/search.*`. We reconstructed the registration byte for byte
and restarted all six searches with the verified **0.29.7** source and
fresh isolated metadata. The shared installations remain unchanged.

The raw seed-123 dry PDBQT repeated exactly, SHA-256
`af8a0595a5271126ff4bbd3c0ab821cca25ad1c503009594d337c0b3fecbeed9`.
The qualified analysis used the exported BindingMT `bindingmt/` tree
`bfd25ccdd8b76b604a17556013bfdb08c89b18e6` over `69d88cc5` with stamp
`0.5.0+33.g69d88cc5.dirty`. The archive's `run.json` pins the
corresponding files. The three cookbook cells reproduced the seed-123
water report. The observed summary has SHA-256
`0b22b5c4df8014a41d146fc0c091383e4de21bd797d0907f00972caa96ccebf4`.

All **1,141 focused tests passed**. The existing RDKit control emitted
two structural attribute warnings during terminal atom addition
(occupancy and B factor) and merging (partial-charge and atom-type
assignments). The [geometry controls](../../../../tests/test_water_evaluation.py)
cover competition, ties, boundaries and empty axes. The [reopened
controls](../../../../tests/test_vina_ad4.py) include pm/fs and damaged
records. A [separate check](../../../../devtools/tests/test_iep_transfer.py)
reconstructs the paired outcomes and accounts for every selected index.
An additional **119 tests passed** with the current editable MolSysMT
[a76597dd](https://git.uibcdf.org/MolI/molsysmt/commit/a76597dd3dd6fb8adf6b5a955085ed9ee2563097)
and the same verified isolated PyUnitWizard. This newer checkout also
supplies the hydrated reader.
The suite [runtime checker](https://git.uibcdf.org/MolI/MolSysSuite/src/commit/a358ab04ea8a9d37a8ba3da87a463a090b5315fa/devtools/scripts/pyunitwizard_clients.py)
verified both isolated PyUnitWizard paths. No full suite, installed
package or hosted run was undertaken. The common guide update remains
under [PR 128](https://git.uibcdf.org/MolI/bindingmt/pulls/128).

## Replay on Ixtlilton

BindingMT owns `iep-transfer-20261229/` in the
[shared data area](../../../shared_development_data.md). Review it and
the retained upstream controls at the next independent panel or change
of processor. The archive keeps inputs, scripts, interrupted evidence,
captures, analysis, Pytest Receptor artifacts and resource traces.
Read [observations.json](observations.json) directly for a compact
summary. Full reports live in `analysis/`. `results/` contains only the
qualified captures and process status.

Use a fresh task directory one level below `.molsyssuite/` in the
development checkout. Use the [local resource rules](../../../local_development_resources.md)
for each step, one CPU, low priority, no GPU, 12 GiB maximum memory
and 16 GiB reserve. Check the source revisions in `run.json` before
reuse. Stage the verified providers and recompute the comparisons from
the captures without another search.

```bash
set -euo pipefail
saved=/fast_data_2/MolI/bindingmt/local_data/iep-transfer-20261229
(
    cd "$saved"
    echo 'e8f89d12c32145423cc969fee4ea6423e3f3258242f331575854d6c0be4c738c  SHA256SUMS' | sha256sum -c -
    sha256sum --quiet -c SHA256SUMS
)
mkdir -p evidence tmp
cp "$saved"/{base,nct-env,study,regression}.sh .
cp "$saved"/replay/*.sh .
cp -R "$saved"/{locked,inputs,native} .
cp "$saved"/{search.sh,inputs.sh,frozen.sha256} .
bash stage.sh
bash base.sh
bash units.sh
bash study.sh repeated ../.. "$saved"
```

The scripts in `replay/` use the archived Linux extension after
checking its original digest and take PyUnitWizard from the verified
tag independently of changes in either working tree. The original
staging scripts remain in the archive root.
The base step extracts the registered search revision. The units step
requires the sibling PyUnitWizard 0.29.7 tag, generates private version
metadata and verifies the reference axes against the locked input.
The study uses the current analysis code and compares all water reports
and observations byte for byte. The original full ligand reports include
the version of the evaluator. For the [cookbook](../../../../examples/binding_cases/evaluate_water_sites.md)
alone, set `IEP_ARCHIVE` to `$saved` and use the verified provider path
from `nct-env.sh`. No engine or upstream processor runs in those cells.

To run the focused tests separately use `bash regression.sh regression ../..`
using the same staging and fresh output names. Only the optional
`bash qualified.sh` step executes all six new searches. Copy the script
from the archive into the staged scratch before running it.
It verifies the frozen scripts and inputs and refuses an existing results
directory. New wall times, paths and archive hashes will differ. The
original `inputs.sh` records how to reconstruct the prepared files from
the external sources. Replaying the saved data does not require Meeko.
