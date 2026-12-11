---
summary: Assess one mapped protein interface against a withheld two-chain reference.
issue: https://git.uibcdf.org/MolI/bindingmt/issues/109
status: partial
opened: 2026-12-11
closed:
verification: measured
area: [interoperability, scientific-validation, public-api]
guard: tests/test_interface_reference.py::test_reference_exchanged_chains_keep_alternatives
normative:
blocked_by: []
supersedes: []
---

# Reference-based interface assessment

[BindingMT #109](https://git.uibcdf.org/MolI/bindingmt/issues/109) supports
[Praxis #19](https://git.uibcdf.org/MolI/praxis/issues/19). Use this operation
when a native reference is available. Use [mapped model comparison](mapped_interface_models.md)
for a series without one. The caller establishes independence, equivalent
copies, chemical comparability and the suitability of the reference.
Praxis retains sampling and admission decisions.

## Public contract

Supply two one-frame native MolSys systems in whole Cartesian coordinates.
Select two disjoint complete protein chains in each. Role labels A and B
are independent of chain IDs. Set both selectors explicitly on each system.
The following example assumes an independently checked identical sequence
per corresponding chain. For unequal sequences inspect missing groups and
the meaning of the proposed correspondence before comparing.

```python
import bindingmt as bmt
import molsysmt as msm

roles = {"A": "chain_index == 0", "B": "chain_index == 1"}
pairs = []
for role in ("A", "B"):
    proof = msm.topology.get_invariant_sequence_pairs(
        candidate, native, selection=roles[role], reference_selection=roles[role]
    )
    assert proof["status"] == "evaluated"
    assert set(proof["pair_status"]) == {"identical"}
    assert len(proof["identical_group_pairs"]) == len(proof["selected_reference_indices"])
    pairs.extend(proof["identical_group_pairs"])
result = bmt.assess_interface_against_reference(
    candidate, native, participants=roles, reference_participants=roles,
    source_id="AF-P52270-F1-v6-on-1TPD", reference_id="1TCD",
    assignments={"fixed": {
        "group_pairs": pairs,
        "provenance": "MolSysMT invariant identical pairs on complete chains",
    }},
    max_dense_pairs=4_400_000,
)
if result["status"] != "unevaluated":
    row = result["assignments"]["fixed"]
    print(row["fnat"], row["interface_rmsd"]["rmsd_nm"])
    print(row["partner_rmsd"]["B_after_fit_A"]["rmsd_nm"])
```

Supply `fixed`, `swapped`, or both. Each has its own original zero-based
`[model group, reference group]` pairs and nonempty provenance. In
`swapped` the model's A goes to reference B and vice versa. BindingMT
checks uniqueness, role membership and identical residue names. It keeps
both results without optimizing the assignment. No placement report or
template enters this function.

## Reading JSON 0.1

- The model and reference retain source and chain IDs, chain indices, heavy
  atom and residue axes, contact pairs and geometry context. The method
  records versions, units and distance bounds. Frame 0, no PBC and explicit
  source, state and hydrogen choices apply. Use complete amino acid groups
  with unique heavy atom names and no inter-partner covalent bonds.
- Each assignment carries coverage, original maps and correspondence by
  atom name. Missing groups, differing heavy atom inventories and absent
  N/CA/C/O atoms remain visible. This inventory comparison cannot detect
  the same missing side-chain atom on both sides.
- Fnat divides recovered reference residue pairs by **all** native pairs
  with any heavy atoms within 0.5 nm, inclusive. `n_assessable` separately
  counts recovered pairs and known losses. Unknown groups and missing model
  atoms can make an absent observation unassessable. In that case the
  fraction is a lower bound. If no native contacts or no assessable pairs
  exist, the value is null with a reason. A displaced but fully mapped
  model can have an observed zero.
- Interface RMSD fits and measures the common N/CA/C/O atoms jointly on
  both sides of the native 1 nm heavy-atom patch. Partner RMSD fits the
  named reference role, moves the entire model, and measures the other role
  without refitting. Each fit keeps its exact ordered model/reference atom
  pairs, transform and result in nm. An incomplete correspondence restricts
  the measurement to common atoms. Check coverage before interpreting it.
- The dense limit applies separately to each heavy atom product. The
  default is 65,536. If either exceeds the budget, `unevaluated` precedes
  all contact and fit calls. A rejected fit yields `undefined` and preserves
  its reason. Missing coverage or an undefined metric makes the overall
  assessment `partial`. Invalid requests raise argument errors. Technical
  provider exceptions propagate to the caller.

## Independent comparison

See [inputs, verification and limits](../checkpoints/2026-12-11_reference_interface.md).
The runtime produces generic metrics. Only the separate upstream control
provides a DockQ score. Await a downstream receipt from TIMs before closing
the handoff.
