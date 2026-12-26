# Solvent relaxation on 181L and 187L, 26 December 2026

[BindingMT #67](https://git.uibcdf.org/MolI/bindingmt/issues/67) ·
[MolSysMT #759](https://git.uibcdf.org/MolI/molsysmt/issues/759) ·
[Sampling plan](../../../mm_gbsa_openmm_study.md#before-starting-solvent-dynamics)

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

BindingMT's next step is a separately budgeted convergence test from
the same starting models. Check mobile forces, water constraints and any
solute displacement upon restoring fixed constraints. These receipts
contain diagnostics and hashes only. No restart, dynamics, endpoint
estimate or binding free energy was produced.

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
