---
summary: Verify evaluated AMBER result maps offline and reimport original models on explicit input verification.
issue: https://git.uibcdf.org/MolI/bindingmt/issues/112
status: resolved
opened: 2026-12-11
closed: 2026-12-11
severity: high
verification: measured
area: [free-energy, interoperability]
guard: tests/test_mm_gbsa.py::test_evaluated_amber_rejects_rehashed_map_conflict
normative:
blocked_by: []
supersedes: []
---

# AMBER evidence identity

The 5a45c9a9 audit interchanged ligand atoms 2603 and 2604 on both axes
of a copied result and rebuilt the outer digests. The old reader and input
verification accepted this inconsistent model. MolSysMT rejected it on
reimport. The original archive was unchanged.

For evaluated records 0.2, MolSysMT composes the saved maps. BindingMT
checks the provider's confirmed `molsysmt.amber_obc2_ace_model@1` digest
of UTF-8 Python JSON with default separators over
`[n_source_atoms, output_to_source_atom_indices]`. Indices are the composed
ordered carrier indices. Reading requires no OpenMM. This check establishes
internal consistency. It cannot authenticate a rewritten package.

Explicit `verify_inputs` now uses the same MolSysMT import and inheritance
checks as the estimator and compares the original topology, carrier inventory,
map and serialized OpenMM System hashes. It evaluates no energies. It requires
a compatible provider and reproducible system serialization. The reported
components route 0.1 retains its original file and frame checks.

All 36 MM/GBSA tests passed on Linux Python 3.14 with MolSysMT fd8c83ba.
They include both adverse map tests, a rehashed system digest, original file
verification with energy calls forbidden and a live Reference frame against
the archived role components (absolute tolerance 1e-6 kJ/mol). The three
original ZIP fixtures have pinned installed-test declarations.
