# One-frame MM/GBSA control for T4 lysozyme L99A and p-xylene

BindingMT received MM, OBC2/ACE and total energies for a bound complex and its two isolated participants, saved the signed differences and reopened them on a second installation. The **one-frame endpoint is +201.177399 kJ/mol**. This unminimized OpenMMTools geometry has a repulsive receptor–ligand Lennard-Jones term of +206.826128 kJ/mol. The result qualifies the numerical calculation and file exchange. An experimental binding affinity requires a separate comparison with defined sampling and chemical conditions. [BindingMT work item](https://git.uibcdf.org/MolI/bindingmt/issues/67) · [Experimental series anchored at 181L](../free_energy_lysozyme_2026-12-02/README.md#affinity-series-anchored-at-181l).

## Models and numerical checks

AmberTools 24.8 `ante-MMPBSA.py` made the isolated receptor and ligand by stripping the original complex. Both use its ff96/GAFF parameters, explicit hydrogens, ligand AM1-BCC charges and `mbondi2` radii. The three coordinate files and complex topology retain the exact upstream bytes. The OpenMMTools receptor and ligand topologies packaged in `negative/` retain their original improper torsions. Regenerating the matched partners reproduced every byte after the AMBER version/date line. The full archive and frozen-file checksums cover that line too. [Original inputs and failed inheritance check](../free_energy_lysozyme_2026-12-02/README.md#p-xylene-tests-parameter-inheritance) · [Pinned OpenMMTools source](https://github.com/choderalab/openmmtools/tree/a42cbdc862a0a4fe996a579dd1b04611ce9916a4/openmmtools/data/T4-lysozyme-L99A-implicit).

| Energy in kJ/mol | MM | Polar GB | ACE | GBSA | MM + GBSA |
| --- | ---: | ---: | ---: | ---: | ---: |
| Complex | −15648.951533 | −10216.277518 | +271.254600 | −9945.022918 | −25593.974451 |
| Receptor | −15853.488983 | −10220.786448 | +274.346954 | −9946.439495 | −25799.928478 |
| Ligand | +4.459585 | −14.027802 | +14.344844 | +0.317042 | +4.776628 |
| Complex − receptor − ligand | **+200.077864** | **+18.536733** | **−17.437198** | **+1.099535** | **+201.177399** |

All preregistered per-system terms and signed differences passed. The direct sum over receptor–ligand Coulomb and Lennard-Jones pairs differs from ΔMM by **4.10 × 10⁻⁸ kJ/mol**, below the 10⁻⁶ kJ/mol limit. The original pair missed by +0.09425017 kJ/mol. Substituting either original partner into the positive triplet triggered the ordered-torsion check. AMBER `sander` gave ΔMM +200.078043 and Δpolar GB +18.535957 kJ/mol, within 0.00018 and 0.00078 kJ/mol of OpenMM. The AMBER comparison covers MM and polar GB. OpenMM Reference supplies ACE. [Preregistered values and tolerances](prescription.json) · [Raw terms, independent pair sum and AMBER comparison](reference.json).

OpenMM represents the isolated ligand's tabulated 12–6 interaction with a `CustomNonbondedForce` using the AMBER type pair for each coefficient. Its 18 particles and 81 exclusions belong to the mechanical calculation. The provider can use the recorded expression and table names to identify this contribution when verifying the model. [Resolved force settings](execution.json).

## Reopen the result and repeat the calculation

Download and extract the [offline ZIP](positive.zip), SHA-256 `4eb20c74b158587f86264d52338f933a5b80e9bd320f67abd69c1eb9c21eb462`. It includes the positive and negative inputs, state 0 in H5MSM 1.0, atom maps, the numerical references, `endpoint.json`, and the recipes and both licenses. The verified private Forgejo attachment has the same digest. [Forgejo download](https://git.uibcdf.org/attachments/82c8a662-8656-4f7e-a910-b27bfd8b5632).

With the development version of BindingMT that includes `bindingmt.free_energy`, run from the extracted directory. The example verifies the frame, preparation and reported energies and writes a fresh record. `README.txt` inside the ZIP also gives the commands to recalculate the three energies with AMBER and OpenMM.

```bash
sha256sum -c SHA256SUMS
python mm_gbsa_pxylene.py . replayed.json
```

MolSysMT imported the AMBER topology/coordinate pairs and wrote and reopened the carrier. The model axes coincide with the saved coordinates for all **2,603 receptor and 18 ligand atoms**. The participant bond sets account for all 2,641 bonds and their hydrogen inventories sum to 1,323. The state uses the explicit hydrogens and connectivity of the supplied force-field preparation. AMBER supplies partial charges. Formal charges and bond orders are unspecified in the H5MSM. [Carrier and map recipe](carrier.py) · [Example using the BindingMT API](../../../../examples/mm_gbsa_pxylene.py).

The installed BindingMT wheel wrote the original result with one structure, uniform weighting, solute entropy and standard-state correction omitted, and uncertainty unassessed. A fresh process on the source installation read the JSON alone with OpenMM imports blocked. With the inputs relocated it checked all four digests and role axes and reproduced the per-role and signed energies. A fresh run of the two independent engines from the ZIP reproduced the archived numerical JSON byte for byte. The selected endpoint and reporting tests passed on Linux/Python 3.14. [Recomputation recipe](reference.py) · [Installation, artifact and resource receipts](execution.json).

MolSysMT owns the next operation. On the two attached controls it must report how each partner inherits the complex parameters and supply the configured AMBER energy query. BindingMT can then compare `estimate_mm_gbsa` on structure 0 against these same terms before expanding the comparison to five ligands. [Provider handoff](https://git.uibcdf.org/MolI/molsysmt/issues/711#issuecomment-13110).
