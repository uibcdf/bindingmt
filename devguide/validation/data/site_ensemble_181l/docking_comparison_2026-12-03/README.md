# Registered 181L receptor-ensemble comparison

BindingMT will compare four available receptor geometries with repeated
searches on the archived reference geometry at the same number of Vina
calls. The [prescription](prescription.json) fixes the inputs, conditions,
full execution order, recovery rule and CPU criterion before any registered
search starts. Both ligands are development inputs. The seed-42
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
  typing procedures apply to both ligands. BindingMT will compare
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

From the BindingMT checkout with the qualified providers and Vina 1.2.7:

```bash
PYTHONPATH=. python devguide/validation/data/site_ensemble_181l/docking_comparison_2026-12-03/preflight.py \
    /path/to/bindingmt-181l-site-ensemble-0.1.zip \
    devguide/validation/data/free_energy_lysozyme_2026-12-02/inputs.zip \
    /path/to/new-preflight-receipt.json
```

The preflight verified both frozen sources, the complete atom maps for
the two ligands, all 35 site atoms on each of four carriers, one common
box and 12 benzene correspondences. The Vina 1.2.7 parser accepted both
ligands and all four receptors. The successful preparation took 34.06 s
on one logical CPU. The preflight stopped before docking.
[Input and resource receipt](preflight-receipt.json).

The next execution step is
to run the listed jobs in order, preserving each result and audit before
advancing. Reopen the mapped named study in a separate installation after
completing both arms.
