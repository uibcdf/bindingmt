# Paired 181L docking rehearsal

The first pair of Vina searches used the same benzene input, Cartesian box
and seed 42 on two mapped receptor occurrences. The reference returned
one pose within the registered 2.5 Å threshold. The sampled occurrence
returned two poses farther from the observed benzene. A separate process
reopened both snapshots and the named H5BDM study from another directory
and verified all three mapped poses. [Registration](prescription.json) ·
[Measured receipt](receipt.json) · [Saved study](paired-study.zip).

| Occurrence | Returned and evaluated | First-pose RMSD (Å) | Closest RMSD (Å) | Recovered at 2.5 Å |
| --- | ---: | ---: | ---: | --- |
| Archived 0, reference | 1 | 2.2916 | 2.2916 | Yes |
| Archived 1, sampled | 2 | 12.4074 | 12.2159 | No |

BindingMT resolved the reference by occurrence ID even though it was
second in the export. Each of the four prepared receptors supplied the
same 35 ordered site atoms in its own local structure and state 0. All
four passed Vina preparation and the complete site fit inside the same
box. MolSysMT assigned Gasteiger–Marsili partial charges and named
AutoDock4 types from the archived states. Generated H names that exceeded
PDBQT's width were shortened on the in-memory copies through MolSysMT.
The projected site coordinates matched their H5MSM source coordinates
exactly. The two submitted ligand PDBQT digests matched, the receptor
digests differed, and all submitted box coordinates matched.

The box uses the observed six benzene carbons plus 8 Å padding per side.
Its Vina center is (26.9075, 6.1350, 4.1855) Å and its lengths are
(17.859, 18.122, 18.567) Å. Vina 1.2.7 used one CPU, exhaustiveness 1,
five requested poses and a 3 kcal/mol energy range. The adapter recorded
preparation and timing separately from the RMSD evaluation. RMSD uses the
declared carbon correspondence in the common frame with no alignment or
symmetry correction. This single seed tests the workflow for one ligand.
An ensemble performance claim requires the registered multi-seed
comparison and a declared cost tolerance.

## Reproduce

Use the exact 181L site-ensemble 0.1 ZIP identified in the
[export receipt](../reusable_export_receipt_2026-11-30.json), with the
BindingMT development checkout and its compatible MolSysMT and Vina
installation. Run from the BindingMT source root with the unshipped
test-support namespace on the import path.

```bash
recipe=devguide/validation/data/site_ensemble_181l/docking_pair_2026-12-03/run_pair.py
PYTHONPATH=. python "$recipe" run /path/to/bindingmt-181l-site-ensemble-0.1.zip /tmp/181l-pair
cp -R /tmp/181l-pair /tmp/181l-pair-relocated
PYTHONPATH=. python "$recipe" reopen /tmp/181l-pair-relocated
```

The published archive contains the named study, per-arm evaluations,
admission maps, ledger and readback. Verify the extracted files using
`sha256sum -c SHA256SUMS`. The next study increment is to register the
second ligand state, full seed set and cost comparison before running
the larger selection. [BindingMT #103](https://git.uibcdf.org/MolI/bindingmt/issues/103) ·
[0.5.0 comparison design](../../../../releases/0.5.0_plan.md#3-deliver-the-comparative-receptor-ensemble-study).
