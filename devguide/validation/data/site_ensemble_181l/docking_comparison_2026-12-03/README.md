# Registered 181L receptor-ensemble comparison

BindingMT compared four receptor geometries with repeated searches on the
archived 181L reference. All 28 distinct Vina calls finished, returning
70 original poses. Both arms recovered benzene in both paired blocks.
The comparison met the docking CPU parity criterion and did not meet the
registered ensemble-benefit criterion. The
[prescription](prescription.json) remains the original pre-run record.
Both ligands are development inputs. The seed-42
[rehearsal](../docking_pair_2026-12-03/README.md) remains a separate population.
[BindingMT #103](https://git.uibcdf.org/MolI/bindingmt/issues/103).

## Inputs and search allocation

- **Benzene** uses the observed six-carbon pose in 181L for the recovery
  endpoint. The observed atoms also define the search box.
- **Para-xylene** is a neutral, rigid control with two methyl substituents.
  Its eight deposited carbons come from the frozen 187L mmCIF. MolSysMT
  checks the mapped bond endpoints and combines the deposited topology
  and coordinates with the declared aromatic SMILES state.
  The same fixed-state hydrogen, Gasteiger–Marsili charge and AutoDock4
  typing procedures apply to both ligands. The comparison measures
  preparation, native completion and pose retention for this control.
  The deposited chemical state remains in its original mmCIF. An assessed
  187L-to-181L atom and frame correspondence would be needed for
  geometric recovery. [Frozen crystal provenance](../../free_energy_lysozyme_2026-12-02/README.md).

| Block | Ensemble, one search on each receptor | Reference only, four searches |
| --- | ---: | --- |
| A | 17 | 17, 79, 101, 137 |
| B | 53 | 53, 163, 197, 229 |

Each block uses four searches per arm and ligand. One search is identical
across arms in each block and ligand. Execute that job once and count its
result and measured cost in both arms. The registration has 16 entries
per arm and 28 distinct native calls. Resolve the baseline by occurrence
ID, retain all 35 ordered site atoms and submit the same verified
181L box for both ligands. Vina 1.2.7 uses one CPU, exhaustiveness 1, five
requested poses and a 3 kcal/mol energy range.

## Recovery and cost

For benzene, assess positional RMSD in the common 181L frame using all
MolSysMT-admitted chemical correspondences and a 2.5 Å cutoff. Preserve
the fixed-name RMSD as a separate comparison with the rehearsal. Report
first-pose, top-three and any-returned outcomes per search, using native
result order. A four-search block succeeds if at least one pose recovers.
Treat an evaluated empty search as completed without a recovery. Report
incomplete blocks explicitly. P-xylene contributes only to its separate
workflow and cost summaries.

A paired benefit for this benzene workload requires at least one
ensemble-only recovered block, zero reference-only recovered blocks,
both blocks complete, and a pooled docking CPU ratio within 0.90–1.10
inclusive. Sum process CPU time around each public docking call with
prepared inputs and initialized imports. Also report Vina native wall
time, preparation cost and complete cold-arm costs with their declared
amortization. In particular, the ensemble prepares four distinct receptors
and the reference-only arm prepares one. Two paired blocks support a
development comparison at this site. Preserve the per-search evidence
for a later independent assessment.

## Input preflight

From the BindingMT checkout with the qualified providers and Vina 1.2.7,
point `ensemble` to the verified input ZIP. The example uses the
[Ixtlilton shared data location](../../../../shared_development_data.md#data-locations).

```bash
shared_inputs=/fast_data_2/MolI/bindingmt/local_data/site-ensemble-181l-0.1
ensemble="$shared_inputs/bindingmt-181l-site-ensemble-0.1.zip"
PYTHONPATH=. python devguide/validation/data/site_ensemble_181l/docking_comparison_2026-12-03/preflight.py \
    "$ensemble" \
    devguide/validation/data/free_energy_lysozyme_2026-12-02/inputs.zip \
    /path/to/new-preflight-receipt.json
```

The preflight verified both frozen sources, the complete atom maps for
the two ligands, all 35 site atoms on each of four carriers, one common
box and 12 benzene correspondences. The Vina 1.2.7 parser accepted both
ligands and all four receptors. The successful preparation took 34.06 s
on one logical CPU. The preflight stopped before docking.
[Input and resource receipt](preflight-receipt.json).

## Observed recovery and cost

| Ligand and arm | Completed searches | Returned poses | First / top three / any recovered | Dock CPU (s) | Cold CPU (s) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Benzene, ensemble | 8 | 16 | 7 / 7 / 7 | 12.040 | 33.049 |
| Benzene, reference only | 8 | 17 | 8 / 8 / 8 | 11.864 | 18.167 |
| Para-xylene, ensemble | 8 | 23 | — | 12.932 | 33.653 |
| Para-xylene, reference only | 8 | 24 | — | 13.124 | 19.137 |

The arm rows count the four shared jobs in both applicable arms. Both
benzene blocks recovered in both arms. The pooled ensemble/reference
docking CPU ratio was 1.0148, with ratios of 1.0414 and 0.9897 in blocks A
and B. The sole symmetry-aware miss was occurrence 2 with seed 17.
Its closest pose was 9.024 Å from the observed benzene. Fixed-name RMSD
counted three first-pose and six any-pose successes in each arm. The
cold cost charges each arm once per required prepared input for each ligand.
It includes four receptor preparations for the ensemble and one for the
reference-only arm. [Measured summary](summary.json).

## Saved study and independent receiving

The H5BDM includes the original 28 native records, captured PDBQT bytes,
per-job measurements and audit, and four named entries. Each entry uses
the first nonempty job exclusive to its arm, in registered order for that
ligand. Each benzene entry retains all original result rows and maps the
first pose to a single carrier frame. MolSysMT evaluated both selected poses
with the existing E4 methods. Each frame has zero observed hydrogen bonds
and 15 hydrophobic atom-pair occurrences. The two para-xylene entries retain
all seven of their mapped poses. Their recovery fields are unassessed.
The merged carriers drop the original per-role charge and type assignment
records. Their exact submitted PDBQT and preparation provenance remain in
the native job archives.

A receiving process opened the relocated H5BDM with an independently
installed BindingMT wheel and no Vina installation. It verified all 28
captured input pairs, all 70 original pose records, nine saved geometry
bindings, the two evaluated interaction inventories and the summary
recomputed from stored distances and timings.
[Portable study](comparison-study.zip) · [Receiving receipt](readback.json) ·
[Execution receipt](execution.json).

## Reproduce

Use the qualified source environment on one pinned CPU for the native
comparison. The runner accepts the same output directory to verify
completed records and continue outstanding jobs under the same execution
profile. The packager requires a new directory and uses the saved timings.

```bash
recipes=devguide/validation/data/site_ensemble_181l/docking_comparison_2026-12-03
shared_inputs=/fast_data_2/MolI/bindingmt/local_data/site-ensemble-181l-0.1
ensemble="$shared_inputs/bindingmt-181l-site-ensemble-0.1.zip"
crystals=devguide/validation/data/free_energy_lysozyme_2026-12-02/inputs.zip

taskset -c "$CPU" env PYTHONPATH=. python "$recipes/run_comparison.py" \
    "$ensemble" "$crystals" "$work/native"
taskset -c "$CPU" env PYTHONPATH=. python "$recipes/pack_comparison.py" \
    "$ensemble" "$crystals" "$work/native" "$work/packed"
```

Set `CPU` to the assigned logical CPU and `work` to a writable directory
in the admitted execution environment. Apply the host's worker and resource
limits. To receive the published archive without Vina, extract the ZIP, run
`sha256sum -c SHA256SUMS` and call
`python study_receiving.py study.h5bdm new-readback.json` from an independent
BindingMT installation. The saved results support this two-block development
comparison. The live browser filters and a held-out assessment retain their
separate acceptance criteria.
