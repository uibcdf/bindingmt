# Receiving reported MM/GBSA component energies

BindingMT reproduced three per-structure endpoint differences from the
two-particle OpenMM 8.6.1 Reference control. The new preparation binds an
H5MSM 1.0 carrier in chemical state 0 to the three original models. Its
carrier lists the ligand first. The reference complex lists the receptor
first. MolSysMT composed the two partners' maps onto the carrier axis.
[Preparation and input digests](inputs/preparation.json) ·
[Original energies and producer digests](../free_energy_openmm_2026-12-01/receipt.json).

| Structure | Separation (nm) | ΔMM (kJ/mol) | ΔGBSA (kJ/mol) | Δtotal (kJ/mol) |
| ---: | ---: | ---: | ---: | ---: |
| 2 | 20.0 | −0.625210 | 0.617245 | −0.007964 |
| 1 | 0.6 | −20.871080 | 20.594008 | −0.277072 |
| 0 | 0.4 | −31.553082 | 30.699872 | −0.853211 |

The equal-weight mean of the three paired differences in total energy
was −0.3794156894 kJ/mol. Their sample standard deviation was
0.4318170234 kJ/mol. These structures are three prescribed separations.
Uncertainty of the mean and predictive performance for a molecular
cohort remain unassessed.

From the source checkout, the example verifies the four registered file
digests, checks coordinates and chemical state through MolSysMT, reads
the original energy report, saves the result and reopens it. Supply a
new output filename.

```bash
python -m examples.mm_gbsa_components endpoint.json
```

The live receiving test also reopened the three XML systems, set their
coordinates through MolSysMT on the mapped axes, and queried total and
per-force energies on a Reference Context for each role. All 27 system
values and nine binding differences agreed with the frozen reference
within 2 × 10⁻⁶ kJ/mol. The offline test opened the detached file in an
empty directory with OpenMM imports blocked. Further controls cover
relocated and swapped inputs, mixed chemical states, nonfinite coordinates,
alternative energy units, component cancellation and inconsistent
statistics under a recomputed digest.
[Public-API regressions](../../../../tests/test_mm_gbsa.py).

The result keeps the producing BindingMT version when another installation
reads it. The preparation's `evidence_refs` identify the synthetic state,
the original parameterization code and the model report. The XML digests
match the original producer. To regenerate the inputs with that producer
and OpenMM 8.6.1, pass a new destination to the build script. It records
the digest of the H5MSM bytes written by that installation.
[Input construction](build_control.py) ·
[Original independent OpenMM calculation](../free_energy_openmm_2026-12-01/openmm_gbsa_probe.py).

The checks ran serially on Linux with Python 3.14.10, one logical CPU,
one native worker and a monitored 13 GiB host reserve. The selected
MM/GBSA, argument-contract and reporting tests passed 67 cases in
3.22 s with the pinned [MolSysMT source](https://git.uibcdf.org/MolI/molsysmt/src/commit/b8208fe8dafcef58795870b156d80de8072ebd1b).
Peak RSS was 251,320 KiB. The real protein–ligand comparison still needs a MolSysMT
AMBER model report, a matched triplet and independently registered
per-system energies. [MolSysMT #711](https://git.uibcdf.org/MolI/molsysmt/issues/711).

## Independent installation

Source commit `f0ce7e8a4d7111a37d455f99c29e159f80cc804b` produced the
[archived endpoint](endpoint.json). A separate Python 3.14 environment
read it from the local wheel built at the same commit. The receiver ran
outside the checkout, verified the four relocated files and recovered
the same role axes and mean. The original wheel SHA-256 is
`33312b6a47a114f3aa969a1aac94a42680bf4d89e6cdb84886616eebf3b23f67`.
The saved JSON file SHA-256 is
`080c465e1c94c4800829a95bac860b2de4af2fc5f219293f5540c3d50e52d66e`.
Creating a new result assigns a new record ID. Reading the archived file
preserves its original ID, producer and content digest. The 31 MM/GBSA
regressions passed against the installed module in 2.87 s, including
readback of this original record. Peak RSS was 250,892 KiB.
