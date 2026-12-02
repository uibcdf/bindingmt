# Four bound geometries of T4 lysozyme L99A and p-xylene

Under the same chemical state and AMBER parameters, the MM/GBSA endpoint changed from **+201.18 to −81.46 kJ/mol** over 60 iterations of bound-complex minimization. Most of that change came from the receptor–ligand Lennard-Jones term. The largest difference in the total endpoint between CUDA double and OpenMM Reference on the same geometry was 0.00017234 kJ/mol. This experiment measures the sensitivity of a single-trajectory endpoint to the supplied coordinates. [Preregistered question and criteria](prescription.json) · [Execution receipt](receipt.json).

| Structure | Cumulative iterations | ΔMM (kJ/mol) | ΔGBSA (kJ/mol) | ΔMM + ΔGBSA (kJ/mol) | Interpartner Lennard-Jones (kJ/mol) | Closest interpartner heavy atoms (nm) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 0 | +200.078 | +1.100 | +201.178 | +206.826 | 0.27613 |
| 1 | 5 | +13.061 | +1.929 | +14.990 | +20.316 | 0.28249 |
| 2 | 20 | −45.602 | +2.142 | −43.460 | −39.318 | 0.29742 |
| 3 | 60 | −84.423 | +2.959 | −81.464 | −76.614 | 0.30691 |

Each Δ is complex minus receptor minus ligand, with each partner at its coordinates in that bound structure. The first three energy columns use CUDA double. The Lennard-Jones column comes from a separate sum of cross-partner AMBER pairs. The mechanical contribution changed by −284.50 kJ/mol. The GBSA contribution changed by +1.86 kJ/mol. [Raw energies, AMBER and pair sums](relaxation.zip).

## Coordinates and force field

The starting structure is the matched OpenMMTools lysozyme–p-xylene preparation. All four structures share chemical state 0, the same three topology files and the same maps for 2,603 receptor atoms and 18 ligand atoms. The triplet supplies the partial charges. The 1,323 explicit hydrogens and the covalent graph come from the original bound preparation. The model uses ff96/GAFF, `mbondi2`, OBC2/ACE, zero salt, solute and solvent dielectric constants of 1 and 78.5, and unconstrained, nonperiodic interactions without a cutoff. [Matched preparation](../free_energy_lysozyme_positive_2026-12-02/README.md).

MolSysMT minimized the intact complex, starting each L-BFGS call from the preceding positions, with successive budgets of 5, 15 and 40 iterations. Each call restarted the optimizer history and used its full budget. The final RMS forces after the three stages were 209.39, 50.53 and 41.29 kJ/(mol nm), above the target of 10. MolSysMT wrote and reopened four distinct coordinate arrays in H5MSM 1.0 and verified their ordered atom axes, state and coordinate digests. These checkpoints have no elapsed simulation time. Equilibrium populations, sampling uncertainty and experimental affinity require a separate study. The endpoint also omits solute entropy and the standard-state correction. [Coordinate and energy recipe](series.py) · [OpenMM minimizer](https://docs.openmm.org/latest/api-python/generated/openmm.openmm.LocalEnergyMinimizer.html).

## Independent checks on the four structures

MolSysMT queried persistent complex, receptor and ligand contexts in OpenMM, once with CUDA double on Ixtlilton GPU 1 and independently on CPU Reference. AMBER `sander` evaluated 12 role geometries at the same double-precision coordinates. A polar-only OpenMM query isolated the term matching AMBER `igb=5`. The ACE contribution is covered by the two OpenMM platforms. The original Reference frame also reproduced the previously frozen component values exactly. [Independent AMBER and pair-sum recipe](qualify.py) · [Platform and compiler setup](../free_energy_lysozyme_cuda_2026-12-02/README.md).

| Largest absolute difference across the four structures (kJ/mol) | Observed | Registered limit |
| --- | ---: | ---: |
| CUDA versus Reference, any role MM, GBSA or total | 0.003262 | 0.03 |
| CUDA versus Reference, any signed MM, GBSA or total | 0.000181 | 0.01 |
| Reference ΔMM versus independent Coulomb plus Lennard-Jones pairs | 4.105 × 10⁻⁸ | 10⁻⁶ |
| Either OpenMM platform versus AMBER, any role MM or polar GB | 0.824344 | 2 |
| Either OpenMM platform versus AMBER, signed MM or polar GB | 0.00094004 | 0.03 |

A second RTX 2080 Ti (GPU 2) reevaluated the four archived geometries and produced a byte-identical CUDA energy file. Independently repeating minimization from the starting structure on GPU 2 produced a maximum per-atom displacement of 1.49 × 10⁻⁹ nm from the archived coordinates at iteration 60. The fixed coordinates are the reference for energy replay. [Per-structure differences and resource measurements](receipt.json).

## Reopen or reproduce the result

Download and extract the [matched topology package](https://git.uibcdf.org/attachments/82c8a662-8656-4f7e-a910-b27bfd8b5632) into `base/` and the [four-structure supplement](https://git.uibcdf.org/attachments/56dc29a0-5a7f-4f79-aa83-b4c7faa59ed8) into `series/`. The supplement is 369,271 bytes and has SHA-256 `13e6694a0e5a73ad086b7744608d850ea42775f5486db7a38416efc404784725`. Both archives include member checksums. From their common parent, use the BindingMT development installation containing `bindingmt.free_energy`.

```bash
(cd base && sha256sum -c SHA256SUMS)
(cd series && sha256sum -c SHA256SUMS)
python series/mm_gbsa_relaxation.py base series replayed-endpoint.json
```

The [receiver](../../../../examples/mm_gbsa_relaxation.py) checks the preparation and ordered, independently qualified measurements, then constructs and saves a BindingMT result from the reported components. An installed wheel produced the archived record in order `[3, 0, 2, 1]`. A separate source installation reproduced each row and the summary after relocating the inputs. Swapping two indices in the independent comparison caused the receiver to reject it. A cold process with OpenMM imports disabled opened the original JSON alone and preserved its record ID. This minimal read uses the saved file.

```python
from bindingmt.free_energy import MMGBSAResult

record = MMGBSAResult.read("series/endpoint.json", experimental=True)
assert record.to_dict()["structure_indices"] == [3, 0, 2, 1]
```

## Replay through the public AMBER importer

MolSysMT `ab434ec69` imported the matched `.prmtop` files and supplied the effective OBC2/ACE models, maps and force groups. From the independently installed BindingMT wheel, the replay queried the imported models and matched all 36 archived Reference energies exactly in state 0 and order `[3, 0, 2, 1]`. The largest absolute difference across the signed MM, GBSA and total terms versus CUDA double was 0.00018073 kJ/mol, below the limit of 0.01. BindingMT saved the new endpoint from these reported components, reopened it and verified the four input identities. [MolSysMT importer](https://git.uibcdf.org/MolI/molsysmt/commit/ab434ec69df2d9a103ece089abf56dbeb5d9c96d) · [Import replay receipt](import-receipt.json) · [Full reports and saved result](import-replay.zip).

BindingMT's preparation manifest links the carrier to the complex, then the complex to each partner. Compose those maps in MolSysMT before calling the importer, which takes one map from the carrier to the requested role. Reversing the carrier's full atom axis for structure 3 reproduced each of the nine role energies exactly with composed maps. The same carrier with the old complex map raised a structural inconsistency.

With the provider source and BindingMT's `free_energy` API installed, run the replay from the common parent of the extracted inputs. Use a new directory for the output. The script is alongside this guide in the BindingMT checkout.

```bash
python /path/to/replay_imported_amber.py base series imported-result
```

The provider's independent control found two reordered improper torsions in each original partner. The matched partners preserved their improper terms. MolSysMT subsequently delivered the public comparison of bonded and nonbonded terms between each model and the corresponding atoms of the complex. [MolSysMT #711](https://git.uibcdf.org/MolI/molsysmt/issues/711).

## BindingMT live endpoint

`estimate_mm_gbsa` uses the public importer and parameter comparator from MolSysMT `0771b0d7c`. On OpenMM Reference it reproduced all 36 archived role energies exactly and saved structure order `[3, 0, 2, 1]`. Each negative was tried separately using a matching file digest in the manifest. The operation raised `MMGBSAInheritanceError` with two ordered improper discrepancies and created zero evaluation Contexts. A 0.2 result retains the effective models, both successful inheritance reports and the per-role energies. Its reader also supports archived 0.1 results.

The installed Linux wheel built from BindingMT `446cf241` reproduced the source result and both refusals. A cold process reopened the endpoint alone with OpenMM and ParmEd imports blocked. The focused unit check used one structure with pm, fs and kcal/mol as the application policy. The saved energies remained in kJ/mol and differed from Reference by at most 2.81 × 10⁻¹⁰ kJ/mol. All 45 selected source tests passed. Hosted CI and the 0.5.0 release matrix are pending. [Exact producer, checks and limits](live-receipt.json) · [Results and qualification recipes](live-endpoint.zip).

With the two input archives extracted and the compatible provider installed, run the [qualification script](qualify_endpoint.py) from their common parent. Choose a new output directory.

```bash
python /path/to/qualify_endpoint.py base series live-endpoint
```

The live result is qualified against four minimization checkpoints. The five-ligand affinity study requires matched preparation and equilibrium sampling at 302 K. [BindingMT work item](https://git.uibcdf.org/MolI/bindingmt/issues/67) · [Registered experimental series](../free_energy_lysozyme_2026-12-02/README.md#affinity-series-anchored-at-181l).
