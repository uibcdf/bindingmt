---
summary: Place explicitly assigned partners using backbone anchors certified across all optimal full-sequence alignments.
issue: https://git.uibcdf.org/MolI/bindingmt/issues/107
status: resolved
opened: 2026-12-11
closed: 2026-12-11
verification: measured
area: [complex-prediction, interoperability, scientific-validation]
guard: tests/test_template_complex.py::test_invariant_pairs_keep_full_axes_and_exact_atom_order
normative:
blocked_by: []
supersedes: []
---

# Rigid complex placement with invariant anchors

[BindingMT #107](https://git.uibcdf.org/MolI/bindingmt/issues/107) owns the opt-in
invariant-anchor profile delivered in BindingMT `66f95a7b`. The
[strict profile and its 0.1 report](rigid_template_complex_placement.md) are
tracked in [BindingMT #106](https://git.uibcdf.org/MolI/bindingmt/issues/106).

## Invariant-anchor profile

The optional profile uses the full-axis proof in
`msm.topology.get_invariant_sequence_pairs` from
[MolSysMT #736](https://git.uibcdf.org/MolI/molsysmt/issues/736), verified at
[MolSysMT `5e7703e57`](https://git.uibcdf.org/MolI/molsysmt/commit/5e7703e572c99b505df6f93b5541b5df61090da2).
The ordinary call uses the strict 0.1 report and yields `indeterminate` when
optimal alignments disagree. Callers request the 0.2 profile with
`anchor_policy="invariant"` and `anchor_selections=None`.

```python
candidate, report = bmt.model_complex_from_template(
    partners=[monomer, monomer],
    template=biological_assembly,
    template_chain_ids=["A", "B"],
    anchor_policy="invariant",
    hypothesis_id="chosen-template-invariant",
    return_report=True,
)
```

The `anchor_policy` values are `"strict"` (the default) and
`"invariant"`. An explicit `anchor_selections` argument other than `None`
requires `"strict"`. The opt-in report uses `schema_version="0.2"` and
`method["anchor_policy"]="invariant"`. It preserves the hypothesis ID, ordered
occurrence rows, original chain assignments, candidate chain IDs and native
copy maps as in 0.1. Each row adds `anchor_evidence`, with `null` before that
occurrence reaches the proof stage.

| `anchor_evidence` field | Content |
| --- | --- |
| `proof` | MolSysMT's detached full-axis report. It records both original group axes in `query_indices` and `selected_reference_indices`, proof status and effective limits, position classifications including ambiguity, and `identical_group_pairs` common to every optimal alignment. |
| `used_group_pairs` | Ordered `[partner_group_index, template_group_index]` pairs projected onto complete backbone anchors. |
| `excluded_group_pairs` | Certified pairs excluded during projection. Each entry gives the `group_pair` and `atom_name_counts` by side (`partner`, `template`) for names with zero or multiple matches. |
| `requested_atom_pairs` | Ordered `[partner_atom_index, template_atom_index]` pairs supplied to the explicit fit. |
| `coverage` | `partner_groups` and `template_groups` are the sizes of the two full protein group axes. `certified_identical_pairs`, `used_group_pairs` and `fitted_atom_pairs` are counts. A count is `null` when its stage yields no evaluated value. |

For each occurrence, obtain the proof over the full protein sequence of the
partner and its assigned template chain. MolSysMT confirmed `identical_group_pairs`
in query order, with both indices on the original group axes. Consume pairs
only when the proof is `evaluated`, which also certifies an empty list. Each
retained pair contributes exactly one N, CA, C and O atom on each side, in that
name order. A missing or non-unique name excludes the entire pair. BindingMT
uses MolSysMT queries for the projection and keeps the original group and atom
axes.

Pass those ordered atom pairs to `msm.structure.least_rmsd_fit` with
`selection="all"` and `return_report=True`. Require exact ordered equality
between `anchor_evidence["requested_atom_pairs"]` and
`fit["atom_correspondence"]` before merging. For each placed copy,
`fit["group_correspondence"]` reports the corresponding deduplicated
`[partner_group_index, template_group_index]` pairs in the same order as
`anchor_evidence["used_group_pairs"]`. Both refer to the original input axes.
The provider returns `fit["basis"]="explicit"` and `fit["alignment"]=null`.
Full-sequence evidence, including any remaining ambiguity, is in
`anchor_evidence["proof"]`. A placement requires a unique rigid transform for
each partner. Praxis decides whether coverage and geometry support the
hypothesis.

Unavailable, unsupported or inconclusive proof and insufficient or degenerate
usable geometry return `indeterminate` with the evidence available at that
stage. A reported fit with different pairs returns `failed` and
`reason.code="fitted_anchor_mismatch"`, retaining both pair lists for review.
In either case the candidate and the output maps are `None`. A row with no
fit attempt has `fit=null`.

### Invariant-anchor replay

The [replay](../validation/data/template_complex_tims_2026-12-11/replay_invariant.py)
reads the two exact monomers supplied by TIMs and the three prepared biological
assemblies. The axes follow the TIMs non-hydrogen extraction and assignment A,
B for every template. The [shared input directory](../shared_development_data.md#data-locations)
retains the five SHA-256-verified originals. The three templates are exact
members of `modelos_TIMs_2026-12-11.tar.gz`; the archived selection and review
records are in `modelado_homodimeros_2026-12-11.tar.gz` in TIMs' evidence store.

```bash
python -B devguide/validation/data/template_complex_tims_2026-12-11/replay_invariant.py \
  /fast_data_2/MolI/bindingmt/local_data/tims-invariant-anchors-2026-12-11
```

On Linux with Python 3.14, 37 local tests passed against the exact MolSysMT
revision. The six complete strict reports matched the BindingMT `eb60e8d3`
implementation run against the same provider. Each gave `indeterminate`.
The invariant policy returned a rigid geometry in every case. The replay
checked exact ordered pair equality and independently reapplied each rigid
transform through the output atom map. Both copies in each case used the
same number of certified residues. RMSD measures the explicitly fitted atom
pairs. The [receipt](../validation/data/template_complex_tims_2026-12-11/invariant_receipt.json)
records proof classifications, per-copy coverage, source hashes and test
scope. The staged Python source reused the installed MolSysMT extension with
matching Rust and Cargo sources. The #107 contract check additionally compared
`fit["group_correspondence"]` with `anchor_evidence["used_group_pairs"]` for
all 12 copies. It matched on the original group axes in every copy. The
linked regression covers reversed chain assignment and nonmonotonic atom
indices.

| Monomer | Template | Used invariant residues per copy | Fit RMSD A / B (nm) |
| --- | --- | ---: | ---: |
| E0SA87 | 1TPD | 97 | 0.3974 / 0.3974 |
| E0SA87 | 1TCD | 93 | 0.3028 / 0.3000 |
| E0SA87 | 2JK2 | 109 | 0.3419 / 0.3395 |
| A0A1I7VC25 | 1TPD | 130 | 0.2418 / 0.2417 |
| A0A1I7VC25 | 1TCD | 124 | 0.2001 / 0.2233 |
| A0A1I7VC25 | 2JK2 | 155 | 0.1593 / 0.1554 |

[Praxis #18](https://git.uibcdf.org/MolI/praxis/issues/18) confirmed technical
receipt in [BindingMT #107](https://git.uibcdf.org/MolI/bindingmt/issues/107).
It recovered all six 0.2 decisions and three strict P52270 controls offline.
In the Praxis contact screen, E0SA87 on 2JK2 and A0A1I7VC25 on 1TPD retained
both sequences, generated coordinates and the full hypothesis after H5MSM
reopening. The six mixed outcomes and three controls are recorded under
the consumer's nine-case result SHA-256
`3b4c3704a2b9b9a0a2b13dbe2fbf28750dc89568aec8977f0f1164f59c7a3fd3`.
Praxis owns the independent scientific review of its two retained hypotheses.

### Technical closeout

Praxis repeated the six invariant placements and three controls from the
extracted local package with BindingMT `66f95a7b` and MolSysMT `5e7703e57`.
It reported exact agreement for both selection JSONs, the three reviews and
all nine measurements. The [strict profile receipt](rigid_template_complex_placement.md#technical-closeout)
covers the six original strict reports. The invariant-anchor regression
guards equality between requested and fitted pairs on the original axes,
including reversed chain assignment and nonmonotonic atom indices. The
consumer receipt closes technical delivery in [BindingMT #107](https://git.uibcdf.org/MolI/bindingmt/issues/107).
