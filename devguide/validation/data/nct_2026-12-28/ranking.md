# Does reordering the same 1UW6 poses help?

28 December 2026 · [BindingMT #2](https://git.uibcdf.org/MolI/bindingmt/issues/2)
· [Run the offline example](../../../../examples/binding_cases/reranking.md)
· [Original recovery measurements](README.md#measured-results)

Both rules put a qualifying pose first in **4 of 12 searches**, up
from zero. They increased the first RMSD in **three** searches.
Both rules produced the same permutations on this sample. These 12
searches cover a single pocket and ligand. The 46 scores represent
two observations on each of 23 existing poses.

## What changed

A hit is a positional RMSD at most 2 Å over the
[12 measured heavy atoms](README.md#which-atoms-count), without fitting
or symmetry correction. For each search, rank the physical ligand by
increasing `lig_inter` within each method separately. Keep original
order for ties. There were no ties. The effort is the AD4 search
`exhaustiveness` that produced the poses.

| Effort | Search | Poses | New top-one hits by seed | Higher first RMSD by seed | Unchanged by seed |
| ---: | --- | ---: | --- | --- | --- |
| 1 | Dry | 6 | 123 | 125 | 124 |
| 1 | Hydrated | 5 | 124 | — | 123, 125 |
| 8 | Dry | 6 | 124 | 123, 125 | — |
| 8 | Hydrated | 6 | 124 | — | 123, 125 |

Of seven reversals, the four gains promoted the only four available
hits. The other three moved a pose about 4.83 Å from the reference
ahead of one about 2.17 Å away. No original hit could be lost at
position one. All eight searches without a hit remained misses. The
single-pose result for hydrated seed 125 at effort 1 is retained.
No additional sampling, geometry optimization or ligand fitting took
place in this comparison.

These are retrospective diagnostics on structures with known outcomes.
The apparent agreement cannot establish a general preference for a
ranking method or water model. The two columns share the receptor and
ligand model. Both omit generated sites at scoring time. The original
AD4 scores and the new components retain separate meanings. No
binding free energy or water occupancy is inferred.

## How the scores were produced

[rescore.py](rescore.py) reads the original dry and hydrated PDBQT
outputs from [the earlier archive](README.md#replay-on-ixtlilton).
It checks the raw digests and reuses the original atom, charge, type
and torsion checks. It never reads crystal RMSDs or hit labels.
MolSysMT separates the generated sites, then projects each complete
13-row physical geometry onto a common template. The retained polar
H at serial 14 participates in scoring. Only the 12 heavy atoms
participate in the coordinate digest matched to the evaluation.
The projected ligand retains prepared charge and torsion declarations.
The external preparation remains unassessed.

Each conformation goes to `bmt.score` twice with backend inputs
captured, Vina 1.2.7, one CPU and seed 123. Use the same
[15 Å box](../water_probes_2026-12-28/sites.json) and receptor in every
call. The diagnostic uses the reported empirical `lig_inter` component
in kcal/mol. Neither the native total nor the reference RMSD enters
the order. [fixed.json](fixed.json) stores the common descriptor and
producer per method, with the conformation-specific partner digest
on each row. The script uses the pinned BindingMT evaluation check
for the selected component and verifies each input digest against
the projection before comparing the common fields. The positional
PDBQT exercise carries no complete prepared chemical graph. It does
not extend the [prepared-input comparison profile](../../same_state_rescoring_workflow.md).

The [public reader](../../redocking_summary.md#fixed-pose-reranking)
accepts independent orders and leaves the original reports intact.
[The example test](../../../../devtools/tests/test_nct_reranking.py)
executes the recipe with Vina blocked. It also substitutes the other
budget's dry rows, with identical IDs, and verifies refusal.

## Replay on Ixtlilton

The fixed-score producer was [BindingMT f76d21fc](https://git.uibcdf.org/MolI/bindingmt/commit/f76d21fc8e5f28fbdf73030c9432f0c054c79cd3)
exported with its Git-derived version in scratch. Use [MolSysMT 1e838a15](https://git.uibcdf.org/MolI/molsysmt/commit/1e838a157f6e836517a00f7f5cd8987281cd4eb1)
with its verified local extension. The provider export reports
`0+unknown`. The editable BindingMT stamp in the regression log is
older than the tested code. See `run.json` for file digests and
actual producer identities.

The [shared archive](../../../shared_development_data.md) holds
each complete evaluation, backend inputs, projection report, elapsed
resource traces, scripts and local results. [audit_fixed.py](audit_fixed.py)
reopens all 46 records without loading Vina. It verifies input bytes,
producer fields, score descriptors, pose positions, reported scores
and the measured coordinate digests against the original evaluations.
The original run took 75 seconds. A second pass took
75 seconds and reproduced the table and all 23 compressed records
byte for byte.

BindingMT retains this evidence and the original search inputs until
the next independent pocket or hydrated AD4 adapter test. In
`MolI_dev@3.14`, use a fresh task directory immediately below the
checkout's `.molsyssuite/` and the [local controls](../../../local_development_resources.md).
The recorded jobs ran serially, one logical CPU, nice 10, one worker,
no GPU, 12 GiB limit and 16 GiB reserve.

```bash
saved=/fast_data_2/MolI/bindingmt/local_data/ranking-20261228
(
    cd "$saved"
    echo 'df163ecff9afc8ae5b0a841acf11f8212707163d1be5fe686c517dcf379e65d0  SHA256SUMS' | sha256sum -c -
    sha256sum --quiet -c SHA256SUMS
)
test -d "${scratch:?Set the task directory}"
cp "$saved"/*.sh "$saved/guard.py" "$scratch/"
cd "$scratch"
mkdir tmp cache mpl journals evidence
```

Run each command in the task directory with the same resource limits.
The staging script checks the shared prerequisites. The next command
audits the captures and replays the recipes. The last three commands
regenerate the fixed scores, compare outputs and run the wider tests.

```bash
bash stage.sh
bash reopen.sh audit ../.. "$saved/fixed"
bash score.sh repeated ../..
diff -qr "$saved/fixed" repeated
bash regression.sh regression ../..
```

The [regression selection](../../../../tests/test_redocking_summary.py)
included the new reader, loss and empty cases, identity refusals and a
pm/fs control. In total **937 focused tests passed**, none skipped,
with three MolSysMT warnings about discarding occupancy and B factors
when adding terminal atoms. The 123 offline checks overlap this selection.
The full suite, installation and hosted CI remain outside this increment.
