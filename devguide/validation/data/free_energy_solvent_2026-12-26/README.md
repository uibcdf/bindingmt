# Solvent relaxation on 181L and 187L, 26 December 2026

[BindingMT #67](https://git.uibcdf.org/MolI/bindingmt/issues/67) ·
[MolSysMT #759](https://git.uibcdf.org/MolI/molsysmt/issues/759) ·
[Sampling plan](../../../mm_gbsa_openmm_study.md#before-starting-solvent-dynamics)

**Current outcome.** Both [solvent minimizations](#extension-results)
converged. The [projected starts](#projected-starts) reproduced both
coordinate digests and passed all 74,000 constraints at zero steps.
Use those positions for the proposed [cost pilot](../../../mm_gbsa_openmm_study.md#paired-cost-pilot).
No dynamics ran.

## What passed

On both [initial periodic models](../free_energy_solvated_2026-12-15/README.md),
one L-BFGS iteration moved every water and chloride particle. The protein,
ligand and periodic box remained exactly fixed. Both minimizations stopped
with `iteration_budget` and `converged=False`.

| System | Fixed atoms | Ligand particles, inclusive | Mobile particles moved | Fixed constraints omitted in copy | Mobile constraints retained | Largest initial fixed deviation (nm) |
| --- | ---: | --- | ---: | ---: | ---: | ---: |
| 181L, benzene | 2649 | 2637–2648 | 35715 / 35715 | 1337 | 35706 | 0.003113 |
| 187L, p-xylene | 2655 | 2637–2654 | 35625 / 35625 | 1341 | 35616 | 0.003397 |

[receive.py](receive.py) starts from each H-only 164-residue complex,
structure and chemical state 0. MolSysMT reconstructs the periodic model
with seed 732 and nine chlorides. Each build report matched its December
15 original. The dry map identifies generated particles. The solvated
MolSys has a separate identity map to the OpenMM particles. We checked
both directions, the selected axes and the final coordinate digest.
Reverification of each original model gave the same result after the call.

There were no mixed constraints. The final relative water constraint
error was below 3.09 × 10⁻⁸ for both systems, within 10⁻⁵. The final
physical force RMS on mobile atoms was 35402.94 and 36449.64 kJ mol⁻¹ nm⁻¹,
respectively, far above the requested 10. The optimizer gradient also
includes constraint penalties. The potential energy changes below
include the initial water projection and cannot establish ligand preference.

| System | Initial potential (kJ/mol) | Final potential (kJ/mol) | Elapsed time including reconstruction (s) |
| --- | ---: | ---: | ---: |
| 181L | 15526616.60 | 694613.13 | 46.47 |
| 187L | 16055280.60 | 671644.69 | 47.68 |

The one-iteration receipts contain diagnostics and hashes only.
No restart, dynamics, endpoint estimate or binding free energy was
produced. The [longer test](#bounded-convergence-and-restoration-test)
starts again from the original verified models.

## Replay on Ixtlilton

From the BindingMT repository root, check the [shared receipt](../../../shared_development_data.md)
and inspect both journals without building a System. BindingMT retains
these files for the sampling pilot. Review them when that pilot closes.

```bash
set -eu
root=/fast_data_2/MolI/bindingmt/local_data
saved="$root/mmgbsa-solvent-181l-187l-20261226"
(
    cd "$saved"
    echo '6e3fe73ae99fbe8a67b320154f62224ef758d1e6643a591f9228860b25220d6a  SHA256SUMS' | sha256sum -c -
    sha256sum -c SHA256SUMS
)
python -B - "$saved" <<'PY'
import json
import sys
from hashlib import sha256
from pathlib import Path

import recorda

folder = Path(sys.argv[1])
for name, expected in json.loads((folder / "run.json").read_text())["recipe_sha256"].items():
    assert sha256(Path(name).read_bytes()).hexdigest() == expected
for pdb in ("181L", "187L"):
    result = json.loads((folder / f"{pdb}.json").read_text())
    op = recorda.inspect_operation(folder / f"{pdb}.jsonl", result["operation_id"])
    assert op.status == "succeeded"
    for key in ("solvent_relaxation", "local_model", "minimization"):
        assert op.operations[0]["outputs"][key] == result[key]
    assert result["n_moved"] == result["local_model"]["n_mobile"]
    assert not result["minimization"]["converged"]
    assert result["minimization"]["stop_reason"] == "iteration_budget"
    print(pdb, result["n_moved"], result["minimization"]["stop_reason"])
PY
```

## Fresh one-iteration check

This also needs the [periodic receipt and its two dry input directories](../free_energy_solvated_2026-12-15/README.md#replay-on-ixtlilton).
Keep the source pins below for this check. Run serially in a monitored
one-CPU session under the [local resource policy](../../../local_development_resources.md).
Use the `root` above and a fresh writable directory for the output.
Remove the temporary files after comparison.

```bash
mkdir -p .molsyssuite
scratch=$(mktemp -d "$PWD/.molsyssuite/solvent-check.XXXXXXXX")
case_dir=devguide/validation/data/free_energy_solvent_2026-12-26
(
    export RECORDA_JOURNAL_DIR="$scratch/journals"
    export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
    export NUMBA_NUM_THREADS=1 OPENMM_CPU_THREADS=1 NUMEXPR_NUM_THREADS=1
    for pdb in 181L 187L; do
        python -B "$case_dir/receive.py" "$root" "$scratch" "$pdb"
    done
)
```

The runtime used BindingMT `feaad50abdb5438f7a76554c046683eec62b6692`
plus the new recipe identified in `run.json`, [MolSysMT
`3685b7072`](https://git.uibcdf.org/MolI/molsysmt/commit/3685b70721369f54fb90bbc85dcad7b50bbe49f2),
and 17 Recorda Python files identical to `src/recorda` at
`90017534c0d4019111f143f5b25c0301a901bb5a`. The native MolSysMT extension
is identified by SHA-256 in `run.json`. Its original build revision is
unknown. The OpenMM report lists `8.6.1.dev-b399af4`. The local runs used
Linux, Python 3.14.10, CPU platform, one logical CPU, one thread,
nice 10 and a monitored 16 GiB memory reserve.

The focused local run of `tests/test_mm_gbsa.py` and
`tests/test_reporting_protocol.py` passed all 53 tests. This check
covered neither the full suite nor hosted CI.

## Bounded convergence and restoration test

[BindingMT #67](https://git.uibcdf.org/MolI/bindingmt/issues/67) ·
[Recipe](convergence.py) · [Sampling plan](../../../mm_gbsa_openmm_study.md#before-starting-solvent-dynamics)

Rebuild both original periodic models from the H-only 164-residue
parents. Require the original build reports, particle counts, charge
balance, System digests, ligand maps and initial verification. The
one-iteration geometries are not restart inputs.

Use one serial OpenMM CPU L-BFGS call per system, with a maximum of
2,048 callbacks across penalty phases, the same 10 kJ mol⁻¹ nm⁻¹
mobile tolerance and at most 15 minutes per minimization including
reconstruction. Sample the objective history every 25 callbacks,
retaining the phase starts and final report. Keep solute and box
exactly fixed. Check the constrained optimizer's convergence flag,
termination reason and final water error against its relative tolerance.
Its objective includes penalties and uses the mobile-fraction scaling.
Report physical force RMS on the mobile particles separately. It
includes components along constrained directions.

Preserve the detached geometry, atom maps and journal, even for a
completed budget stop. Reopen the H5MSM in a separate process and
match the coordinate hash and particle order. Use the untouched
original System and one OpenMM constraint projection in a new
MolSysMT-created CPU Context. Record maximum atom displacements for
the solute, ligand and solvent without superposition or wrapping.
A successful journal records execution. A budget stop, an unresolved
optimizer flag, changed model, failed projection or resource interruption
does not admit sampling. Neither projection nor minimization runs
a dynamics step or estimates affinity. Preserve interrupted attempts.

Use the same shared `root` and a new `scratch` as above. Set the
journal and thread limits in the monitored session. Review both
projections before proposing a separate sampling budget.

```bash
case_dir=devguide/validation/data/free_energy_solvent_2026-12-26
python -I -B devtools/check_pilot_sources.py --profile solvent
for pdb in 181L 187L; do
    python -I -B "$case_dir/convergence.py" "$root" "$scratch" "$pdb"
    python -I -B "$case_dir/convergence.py" "$root" "$scratch" "$pdb" --project
done
```

## Receiving the convergence test

The first 181L attempt stopped during dry admission, before optimization.
The earlier reader requires complete equality with archived AMBER import
reports. On [MolSysMT 942c8483c](https://git.uibcdf.org/MolI/molsysmt/commit/942c8483cfcd63ad5dc864c6caf76323359f27c1)
the only difference on either dry **complex** was an additional
`lennard_jones` field. A passing signature preflight cannot establish
report equality. See `min181.log`, `compare_parents.py` and `compare.log`
in the [candidate receipt](../candidate_2026-12-26/README.md#rebuild-the-local-installation).
The historical reader and input manifests remain intact.

For this experiment the BindingMT wheel kept its original identity.
Use MolSysMT [3685b7072](https://git.uibcdf.org/MolI/molsysmt/commit/3685b70721369f54fb90bbc85dcad7b50bbe49f2),
the Python source of the one-iteration checks, in a separate environment.
The native module comes from the December 26 candidate composition.
It differs from the unidentified build used in the one-iteration checks.
This is a measured receiving combination, with no native build claim
for the historical Python revision. Both complex reports matched and
the solvent profile passed. Keep `942c8483c` for the docking panel.

After following the candidate installation instructions, use its
`saved` and `target` variables in an admitted session. Set `root` to
the BindingMT shared data directory. This step creates the additional
environments and checks the source. It does not start a minimization.

```bash
(
    cd "$target"
    python -I -B "$saved/solvent_env.py"
    cd source
    "$target/solvent-env/bin/python" -I -B devtools/check_pilot_sources.py --profile solvent
)
```

Use `$target/solvent-wheel-env/bin/python` for the two
`convergence.py` calls above. To repeat only the constraint check,
create a fresh directory per case beneath `$scratch`, copy the verified
`minimize.json`, `maps.json` and `relaxed.h5msm` there and use only
`--project`. The output location must be writable. Keep the original
shared files frozen.

For **offline inspection** verify the receipt, then read the two Recorda
journals and check their outputs, sampled histories and projection
identities. This command does not rebuild the periodic models. BindingMT
owns these files for review before a subsequent relaxation or sampling
pilot. Use the same `root`, `saved` and `target` as above.

```bash
set -eu
results="$root/mmgbsa-convergence-181l-187l-20261226"
(
    cd "$results"
    echo 'c41940f59ef4ddfa221cdb6302760b8ebf65420ccae3df71a0f4aa3215c365cc  SHA256SUMS' | sha256sum -c -
    sha256sum -c --quiet SHA256SUMS
)
"$target/solvent-wheel-env/bin/python" -I -B "$saved/read_solvent.py" "$results"
```

## Results and decision

**Neither model converged at 2,048 callbacks.** Both minimizations completed on
the registered inputs and returned `iteration_budget` and
`converged=False` at 2,048 callbacks. The 181L admission failure above
did not enter the optimizer. The completed runs retained both original
Systems, atom maps, periodic boxes and all solute coordinates. They used
OpenMM `8.6.1.dev-b399af4` on CPU. The elapsed times below include
reconstruction, minimization, verification and writing the carrier.

| PDB | Elapsed (s) | Last objective RMS | Scaled tolerance | Final mobile physical RMS | Last reported relative error | Final relative error |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 181L | 645.34 | 33.8115 | 9.6486 | 663.3044 | 0.002748 | 3.085 × 10⁻⁸ |
| 187L | 526.56 | 28.7214 | 9.6470 | 661.4543 | 0.002517 | 3.085 × 10⁻⁸ |

The three force columns use kJ mol⁻¹ nm⁻¹. The optimizer compares its
penalized gradient to 10 times the square root of the mobile fraction.
Both histories retain 84 records. The penalty strength increased from
10⁶ to 10⁷ kJ mol⁻¹ nm⁻² at callbacks 762 and 783 respectively. The
last reported water errors exceed 10⁻⁴. After projection on budget
exit both final errors satisfy 10⁻⁵. A small projected error does not
establish optimizer convergence. The physical force includes components
along constrained directions and has a separate diagnostic role.

In two fresh processes the H5MSM hashes, maps and coordinate digests
matched. One projection with all original constraints gave the following
maximum displacements from the saved geometries in nm. Solute includes
ligand. Solvent includes water and ions.

| PDB | Solute | Ligand | Solvent |
| --- | ---: | ---: | ---: |
| 181L | 0.00287096 | 0.00057402 | 1.54 × 10⁻¹⁵ |
| 187L | 0.00313011 | 0.00129716 | 1.33 × 10⁻¹⁵ |

These solute changes occur when **restoring** the omitted constraints.
The solvent-only minimizations themselves gave zero solute displacement.
Keep both geometries as diagnostic outputs. No propagation, endpoint
calculation or affinity comparison followed these runs.

## Paired extension

[BindingMT #67](https://git.uibcdf.org/MolI/bindingmt/issues/67) ·
[Follow-up receipt and environment](../../../checkpoints/2026-12-26_candidate_review.md#follow-up-controls)

The two reopened journals agree with the saved geometries, optimizer
summaries and projections. None of the 84 retained callbacks per model
met both the scaled gradient threshold and the reported constraint
error limit of 10⁻⁴. The last gradients were 3.5043 and 2.9772 times
their scaled tolerances. This check covers sampled callbacks only.

**Registered before the second turn.** Start again from each verified
initial periodic model. Continuing from a projected geometry resets
the penalty history. Keep the original optimizer, tolerance, CPU
platform, mobile particles and restoration test. Set the maximum to
8,192 callbacks per case and the scalar history stride to 50, retaining
phase starts and the last callback. This leaves room under the 256-row
limit. Reject truncated histories. Plan about 78 minutes for the two
minimizations if the earlier costs scale linearly. Allow at most
50 minutes per minimization and 3 minutes per projection, sequentially.
Check the agreed time remaining before launching the pair.

[extension.py](extension.py) verifies the archived 2,048-callback
receipt and the original recipe hash before staging a new copy.
Only the budget and history stride change. The staged script's SHA-256
is `069aff442645b847e766309034ae7c864b13f9f6e145b270b463ae618f5ce8b7`.
Staging and CLI import passed before either minimization ran.

```bash
old="$root/mmgbsa-convergence-181l-187l-20261226"
plan="$data/free_energy_solvent_2026-12-26/extension.py"
py="$target/solvent-wheel-env/bin/python"
out="$scratch/relax"
"$py" -I -B "$plan" "$old" --stage "$out"
"$py" -I -B "$out/extended.py" --help
```

In an admitted session run each call in its own monitored process.
Stop on error or interruption. Keep initial and working System digests,
maps, carriers and Recorda journals. Reopen both geometries and require
zero dynamics steps. Compare against the original starts and distinguish
the last optimizer gradient, reported water error, final projected
error and physical force. A budget stop or missing convergence evidence
keeps sampling on hold. A successful pair still needs a separate
review of constraint restoration before an equilibration decision.

```bash
for pdb in 181L 187L; do
    "$py" -I -B "$out/extended.py" "$root" "$out" "$pdb"
    "$py" -I -B "$out/extended.py" "$root" "$out" "$pdb" --project
done
"$py" -I -B "$plan" "$old" --compare "$out"
```

## Extension results

Both systems returned `engine_returned` with `converged=True` on
OpenMM `8.6.1.dev-b399af4` CPU. Each run started from its original
periodic model, kept solute displacement at zero and finished below
the 8,192-callback ceiling. The three force columns use kJ mol⁻¹ nm⁻¹.

| PDB | Iterations | Elapsed (s) | Objective RMS | Scaled tolerance | Mobile physical RMS | Last reported relative error | Final relative error |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 181L | 2,295 | 701.00 | 4.3574 | 9.6486 | 666.5461 | 2.371 × 10⁻⁵ | 3.085 × 10⁻⁸ |
| 187L | 2,282 | 669.86 | 5.4489 | 9.6470 | 664.1993 | 2.345 × 10⁻⁵ | 3.085 × 10⁻⁸ |

Each history retained 50 rows without truncation. All 42 rows with a
matching callback in the shorter run agreed exactly for each system.
Penalty phases from 10⁶ through 10⁹ kJ mol⁻¹ nm⁻² started at callbacks
1, 762, 2,284 and 2,290 for 181L and 1, 783, 2,271 and 2,277 for
187L. Only the final retained row in each run met both the gradient
and 10⁻⁴ reported-error criteria. The final projected water error
met 10⁻⁵. The physical force includes constrained components.

Two fresh processes reopened the respective carriers and restored
the original constraints once, in 40.08 and 35.57 s. Each rejected
the changed atom map. All six displacement maxima matched the
[shorter-run table](#results-and-decision) exactly. The additional
solvent relaxation resolved the optimizer stop. It left the displacement
on restoring solute constraints unchanged. The H5MSM files contain
the relaxed coordinates **before** restoration. Each `projection.json`
binds the carrier and original System to the projected coordinate digest
and records zero steps.

For readback, use the [verified results](../../../checkpoints/2026-12-26_candidate_review.md#reopen-the-shared-results)
and the isolated solvent interpreter. These commands read both sets of
journals and summaries without restarting either model.

```bash
old="$root/mmgbsa-convergence-181l-187l-20261226"
py="$target/solvent-wheel-env/bin/python"
"$py" -I -B "$data/free_energy_solvent_2026-12-26/extension.py" "$old" --compare "$results/relax"
"$py" -I -B "$results/history.py" "$old" "$results/relax"
```

## Projected starts

**Use the projected coordinates for both initial positions and restraint
centers.** The H5MSM carriers still contain the pre-projection positions.
For each crystal, [starts.py](starts.py) verifies the carrier, maps,
optimizer summary, Recorda journal and projection against the frozen
[extension results](../../../checkpoints/2026-12-26_candidate_review.md#reopen-the-shared-results).
It reconstructs the original periodic System with MolSysMT, verifies
the ligand, both maps and box, then calls `applyConstraints(1e-5)` once.
The solvent minimizer's working copy lacks the fixed constraints.

We measured each original constrained distance in the intact image
through MolSysMT, in particle-pair order. The relative error is
|distance / target − 1|. A value above 10⁻⁵ fails. The last two columns
give the maxima over **all** constrained pairs, including water.

| Crystal | Constraints | Outside before | Outside after | Max before | Max after |
| --- | ---: | ---: | ---: | ---: | ---: |
| 181L, benzene | 37,043 | 1,333 | 0 | 0.028557 | 1.7942 × 10⁻⁶ |
| 187L, p-xylene | 36,957 | 1,336 | 0 | 0.031169 | 7.2079 × 10⁻⁶ |

The table below gives maximum shifts in nm during projection only.
The solute includes ligand and protein. Every archived displacement
maximum matched exactly. Solvent shifts stayed below 1.54 × 10⁻¹⁵ nm.

| Crystal | All solute | All ligand | Protein heavy | Ligand heavy | Heavy sites |
| --- | ---: | ---: | ---: | ---: | ---: |
| 181L | 0.00287096 | 0.00057402 | 0.00024172 | 0.00004818 | 1,306 + 6 |
| 187L | 0.00313011 | 0.00129716 | 0.00026759 | 0.00010887 | 1,306 + 8 |

The projected coordinate digests cover the full particle axis in nm
as little-endian float64 triples. Both matched the original projections
at step zero. The reports also bind each ordered list of heavy particle
indices as little-endian int64.

| Crystal | Projected coordinates SHA-256 |
| --- | --- |
| 181L | `8f1460d2b71f1a58c7a50acc8d0cbc4c0d76747989dfe07e6ee4a45b207001cd` |
| 187L | `9342206a097c5bd29e9a7f817562a786c7322f9b6675ee82ef4df9807db0ee0f` |

We selected non-hydrogen atoms on the dry parent and mapped them to
their projected sites. MolSysMT returned **detached** periodic point
restraints for 1,000, 100 and 0 kJ mol⁻¹ nm⁻². Each had the expected
expression, parameter, indices and centers. The original System force
count stayed fixed. No force was attached or evaluated, and we drew
no velocities. The check establishes a reproducible geometry. Thermal
stability, cost and ligand retention under dynamics remain open.

### Verify and replay the starts

BindingMT retains `mmgbsa-starts-181l-187l-20261226/` through the
[paired cost review](../../../mm_gbsa_openmm_study.md#paired-cost-pilot).
From the repository root, verify the shared receipt and the guide
scripts before running them. The two JSON reports are sufficient for
offline review. `run.json` pins the parent manifests and environment.

```bash
set -eu
root=/fast_data_2/MolI/bindingmt/local_data
starts="$root/mmgbsa-starts-181l-187l-20261226"
(
    cd "$starts"
    echo 'e90e6c9c8107ddd8ce80cf5daae9e09bffcf392b5f20ea7ca02a3d94e67c12ab  SHA256SUMS' | sha256sum -c -
    sha256sum -c --quiet SHA256SUMS
)
python -I -B - "$starts/run.json" "$root" <<'PY'
import hashlib, json, sys
from pathlib import Path
run = json.loads(Path(sys.argv[1]).read_bytes())
for name, expected in run['recipe_sha256'].items():
    assert hashlib.sha256(Path(name).read_bytes()).hexdigest() == expected, name
for name, expected in run['parent_sums_sha256'].items():
    path = Path(sys.argv[2]) / name / 'SHA256SUMS'
    assert hashlib.sha256(path.read_bytes()).hexdigest() == expected, name
PY
```

Use the [candidate installation](../candidate_2026-12-26/README.md#rebuild-the-local-installation)
through the `reproduce.py` step, then the [solvent environment](#receiving-the-convergence-test).
Keep the absolute `target` and `work` paths. The receiving combination
was BindingMT wheel `0.4.0+107.g3611a93c`, MolSysMT Python `3685b7072`
with the candidate native module, OpenMM `8.6.1.dev-b399af4` CPU with
one thread, Python 3.14.10 and PyUnitWizard `0.29.5+5.g4b68ca4` with
Pint, nm and ps. In a monitored workspace run each case serially.
Use a fresh output directory and keep the original carriers read-only.
This replay skips the optimizer.

```bash
guide="$PWD/devguide/validation/data/free_energy_solvent_2026-12-26"
py="$target/solvent-wheel-env/bin/python"
out=$(mktemp -d "$work/starts.XXXXXXXX")
"$py" -I -B -m pytest --receptor=llm --import-mode=importlib -o pythonpath= \
    --basetemp="$out/tmp" -o cache_dir="$out/cache" "$guide/test_starts.py"
for pdb in 181L 187L; do
    "$py" -I -B "$guide/starts.py" "$root" "$pdb" "$out/$pdb.json"
    cmp "$out/$pdb.json" "$starts/$pdb.json"
done
```

Both final reports matched the earlier readbacks byte for byte.
Changing one bit in a scratch copy of the manifest or any one of the
five input files failed before reconstruction in all 12 cases.
[Five tests](test_starts.py) cover an unrestored bond, incorrect
displacements or units and reordered sites under an Å/fs policy.
The first test attempts exposed missing energy standards and a
one-unit-in-the-last-place conversion difference. The corrected test
keeps all other standards. Only rescaled centers permit that rounding
difference. Centers already in nm, indices, displacement maxima and
coordinate digests require exact agreement. See `pretest.log`,
`fixtures.log`, `focused.xml` and `control.log` in the receipt.
