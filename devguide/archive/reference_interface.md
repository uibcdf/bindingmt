---
summary: Assess one mapped protein interface against a withheld two-chain reference.
issue: https://git.uibcdf.org/MolI/bindingmt/issues/109
status: resolved
opened: 2026-12-11
closed: 2026-12-11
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
when a native reference is available. Use [mapped model comparison](../pending_proposals/mapped_interface_models.md)
for a series without one. The caller establishes independence, equivalent
copies, chemical comparability and the suitability of the reference.
Praxis retains sampling and admission decisions.

For a withheld-target control, freeze the model and the choice of assignment
policy before scoring. In the TcTIM replay the only placement template was
1TPD. The same-target 1TCD was opened after placement to measure recovery.
Comparing the model with 1TPD instead would measure agreement with the
generating homologue. Use the template projection in
[the placement profile](../pending_proposals/mapped_interface_models.md#placement-receiving-contract)
for that diagnostic. Keep it outside the withheld-target results.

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
assignments = {}
for name, order in (("fixed", "AB"), ("swapped", "BA")):
    pairs = []
    for source, target in zip("AB", order, strict=True):
        proof = msm.topology.get_invariant_sequence_pairs(
            candidate, native, selection=roles[source], reference_selection=roles[target]
        )
        assert proof["status"] == "evaluated"
        assert set(proof["pair_status"]) == {"identical"}
        matched = proof["identical_group_pairs"]
        assert len(proof["query_indices"]) == len(matched) == len(proof["selected_reference_indices"])
        pairs.extend(matched)
    assignments[name] = {
        "group_pairs": pairs,
        "provenance": "MolSysMT invariant identical pairs on complete chains",
    }
result = bmt.assess_interface_against_reference(
    candidate, native, participants=roles, reference_participants=roles,
    source_id="AF-P52270-F1-v6-on-1TPD", reference_id="1TCD",
    assignments=assignments,
    max_dense_pairs=4_400_000,
)
if result["status"] != "unevaluated":
    for name, row in result["assignments"].items():
        f = row["fnat"]
        print(name, row["coverage"], f["numerator"], f["denominator"], f["n_assessable"])
        print("interface", row["interface_rmsd"]["rmsd_nm"], result["method"]["distance_unit"])
        for direction, fit in row["partner_rmsd"].items():
            print(direction, fit["rmsd_nm"], result["method"]["distance_unit"])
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
provides a DockQ score. TIMs confirmed both orders through
`prx.assess_homodimer` and Recorda on [#109](https://git.uibcdf.org/MolI/bindingmt/issues/109).
The [independent replay](../checkpoints/2026-12-11_reference_interface.md#praxis-receipt)
verified the full assignments against the archived consumer results.
This closes the BindingMT measurement request. Prospective validation
and admission policy remain in Praxis.
