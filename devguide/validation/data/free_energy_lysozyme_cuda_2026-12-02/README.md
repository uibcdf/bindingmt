# GPU evaluation of the lysozyme–p-xylene control on Ixtlilton

One NVIDIA GeForce RTX 2080 Ti evaluated the complete three-participant MM/GBSA endpoint in **67 ms with CUDA double precision** and **14 ms with mixed precision** once the models were resident. The optimized OpenMM CPU platform took **1.71 s on one logical CPU** using the same public MolSysMT queries. The largest absolute difference between the CUDA-double and independent AMBER signed MM and polar-GB terms was 0.00078 kJ/mol on this frame. [Frozen molecular reference](../free_energy_lysozyme_positive_2026-12-02/README.md) · [Measured runs, precision checks and software versions](receipt.json).

| OpenMM platform | Model and context setup (s) | First evaluation (s) | Median of five subsequent evaluations (s) | MM + GBSA (kJ/mol) | Difference from Reference (kJ/mol) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Reference | 0.478 | 5.358 | 5.524 | +201.177399 | 0 |
| CPU, one thread | 0.481 | 1.729 | 1.708 | +201.179540 | +0.002141 |
| CUDA double | 5.761 | 5.726 | 0.0674 | +201.177571 | +0.000172 |
| CUDA mixed | 5.943 | 3.929 | 0.0140 | +201.181722 | +0.004323 |

The CUDA timings in the table come from physical GPU 1. Separate double-precision runs on GPUs 0 and 2 reproduced every per-participant energy and signed difference from GPU 1 exactly. Each run used one card at a time. [Device-specific measurements](receipt.json).

Each measurement updates the positions, reads the force contributions and the total for the complex, receptor and ligand and converts the results to kJ/mol. The three persistent contexts receive the same bound structure from the H5MSM. The five timings measure repeated evaluation of that one structure. CUDA compilation and setup affect the first use of a platform. The timing excludes database access, file reads, a subsequent polar-only check and molecular dynamics. These data measure throughput for this case and query sequence. [Executable comparison](compare_platform.py).

## Numerical interpretation

The CPU Reference result reproduced the archived molecular energies. The registered limits are 10⁻⁵ kJ/mol for OpenMM reference replay and 10⁻⁶ kJ/mol for the independent mechanical pair sum. The optimized CPU and both CUDA modes exceeded the strict replay limits. In CUDA double, ΔMM differs from the independent pair sum by +0.00018077 kJ/mol. In CUDA mixed the difference is +0.00106140 kJ/mol. All four platforms meet the existing AMBER limits for MM and polar GB, both per participant (2 kJ/mol) and after subtraction (0.03 kJ/mol). ACE has OpenMM evidence only. [Registered tolerances](../free_energy_lysozyme_positive_2026-12-02/prescription.json) · [Per-term errors](receipt.json).

Use CUDA double for the next multi-frame comparison, retain the three contexts between structures, and carry Reference spot checks and the independent AMBER control forward. CUDA mixed has a larger observed energy difference and its suitability for ligand ranking needs evidence on the molecular series. The experiment used the independent recipe to create the AMBER models. MolSysMT supplied atom selection, coordinates, contexts and energy queries. The provider's general parameterized AMBER import and inheritance report remain the dependency for the public BindingMT estimator. [MolSysMT receiving issue](https://git.uibcdf.org/MolI/molsysmt/issues/711).

## Reproduce on Ixtlilton

The NVIDIA driver reported three 11 GiB RTX 2080 Ti GPUs, driver 580.178.04 and CUDA 13.0. OpenMM 8.6.1 in the Python 3.14 development environment loaded its CUDA plugin, but NVRTC 13.5.37 generated PTX the driver rejected with error 222. Loading NVIDIA's NVRTC 13.0.88 libraries only in the benchmark process let that same OpenMM installation evaluate the molecular system. The wheel SHA-256 is `ad9b6d2ead2435f11cbb6868809d2adeeee302e9bb94bcf0539c7a40d80e8575`. [NVIDIA compiler distribution](https://pypi.org/project/nvidia-cuda-nvrtc/13.0.88/) · [NVIDIA PTX compatibility](https://docs.nvidia.com/deploy/cuda-compatibility/latest/minor-version-compatibility.html) · [OpenMM platform and precision controls](https://docs.openmm.org/latest/userguide/library/04_platform_specifics.html).

Extract the [matched molecular ZIP](../free_energy_lysozyme_positive_2026-12-02/positive.zip) and set `inputs` to that directory. In a scratch directory, verify and extract the vendor wheel. Set `nvlib` to its `nvidia/cu13/lib` directory. Use the same BindingMT and MolSysMT development installation as the molecular example. Run one platform per process under the local resource monitor. For CPU profiles omit the NVIDIA variables. This example selects a physical GPU by its UUID and uses logical device zero inside that process.

```bash
gpu_uuid=$(nvidia-smi -i 1 --query-gpu=uuid --format=csv,noheader)
mkdir -p "$scratch/cuda-cache" "$scratch/openmm-cache"
CUDA_VISIBLE_DEVICES="$gpu_uuid" CUDA_CACHE_PATH="$scratch/cuda-cache" \
    OPENMM_CACHE_DIR="$scratch/openmm-cache" LD_LIBRARY_PATH="$nvlib" \
    LD_PRELOAD="$nvlib/libnvrtc.so.13" \
    python compare_platform.py "$inputs" CUDA-double "$scratch/cuda-double.json"
```

The recipe writes the measured energies and checks before returning exit status 1 for a numerical mismatch. The uninterrupted accelerated runs retain that status. The original CPU Reference prescription and result remain available for strict replay. [Source endpoint and resource evidence](../free_energy_lysozyme_positive_2026-12-02/execution.json).
