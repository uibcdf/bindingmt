---
summary: Measure fixed-coordinate nonbonded interaction contributions and compare mapped residue pairs across runs.
issue: https://git.uibcdf.org/MolI/bindingmt/issues/116
status: resolved
opened: 2026-12-14
closed: 2026-12-14
verification: measured
area: [interoperability, scientific-validation, public-api]
guard: tests/test_interface_energies.py::test_measured_partitions_close_and_match_reference
normative:
blocked_by: []
supersedes: []
---

# Interaction energies on two prepared partners

[Praxis #20](https://git.uibcdf.org/MolI/praxis/issues/20) needs signed
contributions at each supplied geometry. BindingMT assigns terms to the
interface, the participating groups and individual pairs.
MolSysMT owns [parameterization](https://git.uibcdf.org/MolI/molsysmt/issues/740),
[identity verification](https://git.uibcdf.org/MolI/molsysmt/issues/749)
and [partition energies](https://git.uibcdf.org/MolI/molsysmt/issues/748).
Praxis owns interpretation and admission. The terms describe one model's
direct nonbonded interaction. They cannot establish binding free energy,
enthalpy, mutation effects or which orientation is correct.

## One geometry

Use a native prepared MolSys and the complete result of
`msm.third_party.openmm.build_parameterized_system` for that structure.
Here `pairs` contains original group indices in A, B order.

```python
import bindingmt as bmt

row = bmt.measure_interface_energies(
    system, model=model, participants={"A": "chain_index==0", "B": "chain_index==1"},
    source_id=parent_id, structure_index=0, group_pairs=pairs, max_group_pairs=70000,
)
if row["status"] == "evaluated":
    print(row["reported_totals"], row["remainder"], row["totals"])
else:
    print(row["reason"])
```

The ordered selections must cover every prepared atom exactly once, keep each
group intact and include hydrogens. The immediate particle map must be bijective.
A missing or stale construction identity, unassigned state, omitted atoms,
overlapping sides, duplicate or reversed pairs and over-budget requests prevent
measurement. The numerical result must refer to the verified System, map and
coordinates. The method supports the provider's NoCutoff and CutoffNonPeriodic
profiles. Unsupported forces give `unevaluated` with a reason and null energies.
An evaluated zero outside the cutoff stays zero.

The JSON report uses `bindingmt.interface_energies@1`, schema version `0.1`.

- `energies[term]` follows `group_pairs` with signed `coulomb_kj_mol`,
  `lennard_jones_kj_mol` and `total_kj_mol` in kJ/mol. The default
  `group_pairs=None` returns the full product in row-major order. An explicit
  list preserves caller order. An empty list puts the full sum in `remainder`.
  `max_group_pairs` defaults to 65,536 and bounds the complete calculation,
  even for a short list. The provider ceiling is 1,000,000 cells.
- `sides` follows participant order. Each side carries `name`, `atom_indices`,
  `hydrogen_atom_indices` and `groups`. Each group retains `group_index`,
  `group_id`, `group_name`, `chain_index`, `chain_id`, `atom_indices`,
  `composition_sha256` and `totals` against the whole opposite side.
  Each side independently sums to the interface. Adding the sides double counts it.
- `coverage` counts prepared atoms, hydrogens, group pairs and crossed atom
  pairs, including exclusions, modified exceptions, out-of-range and
  unassessed pairs. Modified exceptions are included in evaluated pairs.
  `provider` records exclusions and modified pairs on prepared axes, the
  effective recipe, reference tolerance and call-time digests.
  `particle_to_atom_indices` maps particles back to that prepared atom axis.
  `model_identity` records construction and observation. The report digest
  checks JSON integrity, without authenticating the sender.

## Compare runs

```python
comparison = bmt.compare_interface_energies(
    reports, group_maps=maps, max_group_pairs=70000,
)
for series in comparison["strata"]:
    print(series["run_ids"], series["source_ids"], series["n_assessed"])
```

Supply at least two intact reports keyed by distinct run IDs. For each run
declare `maps[run_id] = {"A": [[local, common], ...], "B": [...]}` with
a complete one-to-one map per named side. Common indices are scoped to the
side. The first report sets side order. Reversed axes are transposed by
participant name. Repeat the source ID for repeated measurements of one
parent. Different source labels alone cannot establish independence.

`runs` links each run to its report digest, coordinates, source, totals,
status and maps. `unavailable_ids` lists unevaluated runs. Evaluated runs
share a stratum only with matching System, chemistry, state, recipe,
mapped composition and tolerance. This conservative rule may separate
equivalent preparations serialized differently. It prevents pooling a
change of chemistry or force settings as a replicate.

Each stratum reports a sorted union of mapped `group_pairs`, bounded by
`max_group_pairs`, and parallel `energies[run_id][term]`, `n_assessed`,
`n_assessed_sources` and `sign_disagreement[term]`. A pair absent from a
run is null and contributes to neither denominator. Sign disagreement
requires observations beyond the absolute tolerance in both directions.
Fewer than two measurements give null. The same columns on
`sides[i]["group_indices"]` describe whole-side group totals.

The [P52270 replay and handoff](../checkpoints/2026-12-14_interface_energies.md)
separate selected heavy contacts from the model cutoff and compare against
OpenMM Reference.

## Resolution

TIMs [confirmed reception](https://git.uibcdf.org/MolI/bindingmt/issues/116)
on the published revisions. BindingMT matched all 54 report hashes and
reproduced all four comparisons from the
[TIMs supplement](../checkpoints/2026-12-14_interface_energies.md#tims-reception).
The two deliberately crossed models failed verification. Praxis owns
interpretation of the wider study.
