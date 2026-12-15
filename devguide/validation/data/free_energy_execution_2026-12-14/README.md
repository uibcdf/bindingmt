# MM/GBSA execution and five crystal inputs

[BindingMT #67](https://git.uibcdf.org/MolI/bindingmt/issues/67) ·
[Study design](../../../mm_gbsa_openmm_study.md) ·
[Model and sampling contract](../../../binding_free_energy_implementation_plan.md)

## Choosing the evaluator

For the dry, inherited AMBER triplet use the original H5MSM, role maps
and topologies from the [four-frame example](../free_energy_lysozyme_relaxation_2026-12-02/README.md).
With the [matched topologies](../free_energy_lysozyme_positive_2026-12-02/positive.zip)
in `base/` and the [bound series](../free_energy_lysozyme_relaxation_2026-12-02/relaxation.zip)
in `series/`, the minimal Reference call is

```python
import json
from pathlib import Path
from bindingmt.free_energy import estimate_mm_gbsa, MMGBSAResult

series = Path("series")
inputs = dict(
    topologies={r: Path("base") / f"{r}.prmtop" for r in ("complex", "receptor", "ligand")},
    preparation=json.loads((series / "preparation.json").read_text()),
    structure_indices=[3, 0, 2, 1],
    population="p-xylene bound minimization checkpoints",
    experimental=True,
)
carrier = series / "series.h5msm"
result = estimate_mm_gbsa(carrier, **inputs)
result.save("reference.json")
reopened = MMGBSAResult.read("reference.json", experimental=True)
print(reopened.to_dict()["evaluator"])
print([row["difference"] for row in reopened.to_dict()["frames"]])
```

On an allocated CUDA device, select its **logical** index in the
process, for example zero when one GPU is visible.

```python
gpu = estimate_mm_gbsa(carrier, platform="CUDA", device_index=0, **inputs)
gpu.save("cuda-double.json")
```

The default `energy_query="grouped"` requests all MM groups together,
the separate OBC2/ACE group and an independent total. To reproduce the
previous summation order add `energy_query="decomposed"` on either platform.
Both routes check the complete force inventory before evaluation, preserve
the requested map and structure order and reuse a context across frames
of each role. A mismatch between the independent total and the sum fails
the entire call. The default Reference platform takes no device index.
CUDA requires a single visible index and double precision. No other
platform or mixed-precision mode is admitted. The library leaves visibility
and the process environment under the operator's control.

New evaluated records have **format 0.3**. The evaluator identifies
MolSysMT, OpenMM, the energy query and platform. For CUDA compare
`requested` and `effective` for `DeviceIndex` and `Precision`.
`effective.DeviceName` is the model name. Every role must agree.
Physical allocation, driver and compiler belong to the run receipt.
Reference stores two empty property mappings. The detached reader also
accepts the existing reported 0.1 and live Reference 0.2 files. An older
reader needs updating before opening 0.3. Reading requires no engine.
`verify_inputs` reimports the models and verifies evidence without scoring
or requiring the original GPU. A verified record attests consistency
with its inputs. It cannot authenticate the hardware of a third party.

## Numerical replay

[replay.py](replay.py) reads the two pinned ZIPs directly from this
checkout, verifies their SHA-256 digests and writes two endpoints and a
receipt per invocation. Run the platform checks serially with the pinned
environment, the local resource guard and separate new output directories.
For CUDA check the [compiler and device setup](../free_energy_lysozyme_cuda_2026-12-02/README.md#reproduce-on-ixtlilton)
first.

```bash
case_dir=devguide/validation/data/free_energy_execution_2026-12-14
python "$case_dir/replay.py" "$scratch/reference"
python "$case_dir/replay.py" "$scratch/cuda" --device-index 0
```

Each mode checks 36 raw terms and 12 signed terms against archived
OpenMM Reference in kJ/mol. The Reference absolute limit is 1e-6.
The [registered CUDA double limits](../free_energy_lysozyme_relaxation_2026-12-02/README.md#independent-checks-on-the-four-structures)
are 0.03 per role and 0.01 after subtraction. Retain each endpoint, its
digest and all failed controls. The two calls run in a fixed order and
include import and setup. Their elapsed times cannot establish a speedup.
Use the [paired experiment](../free_energy_queries_2026-12-14/README.md)
for the change in Reference query cost.

## Pilot inputs before preparation

[inspect_l99a.py](inspect_l99a.py) verifies the registered source hashes,
observed residue order and ligand atom names, then queries the deposited
reference sequence, heavy atoms and Val111 χ₁ through MolSysMT.

```bash
data=/fast_data_2/MolI/bindingmt/local_data
crystals="$data/validation-data-2026-12-04/retained-runs/bindingmt-release-040.zhFwb4/free-energy-study/lysozyme-reference/offline/crystals"
python "$case_dir/inspect_l99a.py" "$crystals" "$scratch/inputs.json"
```

| PDB | Ligand | Original ligand group ID | Val111 χ₁ (degrees) | Deposited waters |
| --- | --- | ---: | ---: | ---: |
| 181L | BNZ | 400 | −173.44 | 136 |
| 187L | PXY | 400 | −35.01 | 126 |
| 188L | OXE | 400 | −45.53 | 131 |
| 1NHB | PYJ | 401 | −168.21 | 127 |
| 186L | N4B | 400 | −42.54 | 133 |

All five verified inputs have the same 162 observed protein residues.
MolSysMT reports missing ASN and LEU after position 162 relative to the
deposited sequence, no missing heavy atoms flagged within observed
protein groups and zero deposited hydrogens. Each input also has two
CL groups and one HED. The χ₁ quartet N, CA, CB, CG1 uses source indices
855, 856, 859, 860. The CCD selection gives group index 165 on these
axes. Keep the original atom names and indices in the receipt. Do not
transfer these indices to a prepared model without a map.

Start with 181L and 187L. Before parameterization choose and record
the C-terminal treatment, protonation and auxiliary-group disposition
consistently across ligands. Preserve the deposited rotamers as distinct
initialization controls. The [mapped preparation request](https://git.uibcdf.org/MolI/molsysmt/issues/752)
covers generation of the complex and inherited partners. The optional
[polar-only request](https://git.uibcdf.org/MolI/molsysmt/issues/751)
can proceed independently. None of these raw crystals constitute a
prepared ensemble, a replicated binding score or a measured ΔG°.

## Pinned execution on Ixtlilton

The 2026-12-14 source replay used clean checkouts of
[BindingMT b4b69e3b](https://git.uibcdf.org/MolI/bindingmt/commit/b4b69e3ba27632256faf759d7b05139b8d1f3775)
and [MolSysMT 75bbb6a46](https://git.uibcdf.org/MolI/molsysmt/commit/75bbb6a46ec2107912eb43dfd5981ac9fbf63b3e).
Generated versions matched both source revisions and distributions
in scratch. Python 3.14.10 used the `MolI_dev@3.14` environment,
OpenMM 8.6.1, Pint, nm and ps. The reused MolSysMT extension had
SHA-256 `0a0d24ae5f1c15c47eae91b22a089ff2f2f5f25a66762825437786f6e3e4a78a`.
Its original build revision remains unverified.

These are maximum absolute deviations in kJ/mol from the original
Reference file over all four minimization frames, including the custom
ligand nonbonded term. Each cell passed its prespecified limit.

| Platform | Query | 36 role energies | 12 signed differences |
| --- | --- | ---: | ---: |
| Reference | decomposed | 0 | 0 |
| Reference | grouped | 1.78 × 10⁻¹⁵ | 0 |
| CUDA double | decomposed | 0.00326179 | 0.000180731 |
| CUDA double | grouped | 0.00326179 | 0.000180731 |

The two CUDA queries differed by at most 1.46 × 10⁻¹¹ kJ/mol after
subtraction. All four reports had identical preparation and AMBER
evidence. Each was reopened and verified against the inputs. A separate
process with OpenMM, ParmEd and simtk blocked reopened all four again,
including from shared storage. The [earlier control](../free_energy_lysozyme_relaxation_2026-12-02/qualify_endpoint.py)
also passed on the new grouped default. Both original mismatched partners
failed before a context opened, with two improper differences each.
An altered and rehashed inheritance result failed detached admission.

The physical GPU was RTX 2080 Ti 1, UUID
`GPU-7b50ae4d-5115-7aa2-d4eb-28dd84d20428`, driver 580.196.07.
It was the only visible device in the CUDA subprocess. All three
contexts reported logical device 0 and double precision. The Conda
environment listed CUDA 13.5. The probe used the archived NVIDIA NVRTC
13.0.88 wheel verified against the [compiler receipt](../free_energy_lysozyme_cuda_2026-12-02/README.md#reproduce-on-ixtlilton)
and loaded it locally to this process. The pinned run reused task-local
caches after the initial check. Reference took 54.61 s and CUDA 20.63 s
for the complete two-mode replays, including verification. The serial
guard bound work to logical CPU 13 at nice 10, one thread per library,
118 s per check and a 16 GiB reserve. Minimum available memory for
the two replays was 53,507,440 KiB. Peak RSS was unmeasured.

The [shared data inventory](../../../shared_development_data.md) lists
the source checks, endpoints, embedded run evidence and the five input
records. Verify the manifest before opening them.

```bash
receipt=/fast_data_2/MolI/bindingmt/local_data/mmgbsa-execution-b4b69e3b-20261214
(
  cd "$receipt"
  printf '%s  SHA256SUMS\n' ed4f87cec1bb464daaa638350eba9b515c618c958d2ed586116e64f5a71446aa | sha256sum -c -
  sha256sum -c SHA256SUMS
)
python "$receipt/detached.py"
```

The original paths in the logs identify disposable execution directories.
BindingMT maintains the receipt for the next profile comparison. Keep
the original crystal inputs in their existing shared location. This
receipt stores the selection and identities in `registered.json`.

## Source checks

With MolSysMT `75bbb6a46` and Python 3.14.10, 53 tests passed across
`tests/test_mm_gbsa.py` and `tests/test_reporting_protocol.py`.
These include the two live Reference routes, an isolated read without
OpenMM, rejection of altered force groups and a simulated CUDA property
check. The same 53 tests passed in the clean checkout. The broader
source preflight initially lacked the Vina and unyt overlays and then
SymPy. It passed with their retained test dependencies enabled. The
numerical replays ran independently of those test overlays. The earlier
candidate suite, installed package and hosted CI remain separate gates.
