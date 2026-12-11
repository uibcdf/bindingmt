---
summary: Place explicitly supplied molecular partners on assigned template chains for Praxis.
issue: https://git.uibcdf.org/MolI/bindingmt/issues/106
status: active
opened: 2026-12-11
closed:
verification: measured
area: [complex-prediction, interoperability, scientific-validation]
guard:
normative:
blocked_by: []
supersedes: []
---

# Rigid complex placement from explicit template chains

BindingMT generates a rigid candidate for the partners and chain assignments
supplied by the caller. MolSysMT owns molecular selection, correspondence,
least-RMSD fitting, rigid coordinate transforms and merge maps. Praxis owns
case eligibility, interpretation, scientific review and Recorda receipts.
[Praxis #18](https://git.uibcdf.org/MolI/praxis/issues/18) ·
[MolSysMT fit report](https://git.uibcdf.org/MolI/molsysmt/issues/733) ·
[MolSysMT merge maps](https://git.uibcdf.org/MolI/molsysmt/issues/734).

## Public call and result

```python
import bindingmt as bmt

candidate, report = bmt.model_complex_from_template(
    partners=[monomer, monomer],
    template=biological_assembly,
    template_chain_ids=["A", "B"],
    hypothesis_id="chosen-template",
    return_report=True,
)
```

The first profile takes one-structure native MolSys inputs and one chain
per partner. Partner occurrence order governs output copy IDs. Two distinct
partners use the same call. An optional `anchor_selections` sequence gives
each occurrence a pair of MolSysMT atom selectors or `None`. The two selectors
address the original partner and template axes. The template filter is
always restricted to the assigned chain. The matched residues must be
identical. The default requires their complete N, CA, C and O anchors.
Explicit restrictions can select fewer names, subject to sufficient
non-collinear paired points.

The report uses `schema_version="0.1"`. It carries `hypothesis_id`,
`method`, `status`, `reason` and one `placements` row per requested
occurrence. The candidate contains the placed partners and labels their
output chains by the template assignments. Coordinates and molecular
chemistry come from the partners. The report records the geometry of a
candidate with no scientific assessment attached.

| Field in a placement row | Meaning |
| --- | --- |
| `partner_index`, `copy_id` | Zero-based input occurrence and a distinct local ID such as `copy-0`. |
| `template_chain_id`, `template_chain_index` | Explicit chain assignment and resolved original template index. |
| `output_chain_id`, `output_chain_index` | The corresponding chain in the output candidate. |
| `maps` | MolSysMT's `atom`, `group`, `chain`, `molecule` and `structure` pairs, from each original partner axis to the candidate axis. |
| `fit` | MolSysMT's alignment report for this occurrence. It carries the actual atom and group pairs on the input axes, the moved atoms, alignment diagnostics and a transform with its convention, length unit and RMSD. |

The one-frame result has one entry in each placed row's `fit["transforms"]`.
For row-vector coordinates use `X' = (X - c) @ R.T + c + t`, where
`c` is `rotation_center`, `R` is `rotation` and `t` is `translation`.
The center, translation and RMSD are in the reported length unit, nm.
Use the atom map to compare the transformed original row with the candidate.

Successful placement uses `status="placed"`. An ambiguous template chain,
an alignment conflict or incomplete ambiguity evaluation gives
`status="indeterminate"`.
Other declined placements give `status="failed"`. For a decline,
`candidate` is `None` and `reason` gives the `code`, `stage` and
`partner_index` where applicable. The original hypothesis ID and assigned
chain rows survive. Without `return_report=True`, a declined placement raises
`bindingmt.exceptions.TemplatePlacementError` with the report attached.
Invalid declaration syntax and unexpected provider exceptions keep their
error identities.

## Inspect the candidate interface

For a binary result, use the atom maps to choose output populations, including
when the two occurrences originated from the same system.

```python
if report["status"] == "placed":
    participants = {
        row["copy_id"]: [output for _, output in row["maps"]["atom"]]
        for row in report["placements"]
    }
    left, right = participants.values()
    interface = bmt.calculate_interface_contacts(
        candidate,
        participants=participants,
        cutoff="0.5 nm",
        structure_index=0,
        source_id=report["hypothesis_id"],
        max_dense_pairs=len(left) * len(right),
    )
    footprint = interface.project_footprint(participant="copy-0")
```

This example supplies a Cartesian contact rule and the explicit dense
candidate-pair budget. The caller chooses the populations and cutoff for
the question under study.

## Receiving

The development provider is [MolSysMT `9d46c8cfe`](https://git.uibcdf.org/MolI/molsysmt/commit/9d46c8cfe1ed125405d5dbcb3d848399cac98823),
which supplies both reporting APIs. With that exact Python source, 31 tests
passed in the placement, public exception and development governance
selection on Linux and Python 3.14. The [receipt](../validation/data/template_complex_tims_2026-12-11/receipt.json)
records the environment, test selection and structure replay. The local run
reused the installed MolSysMT native extension. Its Rust and Cargo sources
matched the pinned revision.

[Independent structure and mapping controls](../../tests/test_template_complex.py)
exercise repeated inputs, a constructed heterodimer, colliding chain labels,
swapped assignments, non-default units, rejected fits, transform replay and
the contact-footprint example.

The [TIMs replay](../validation/data/template_complex_tims_2026-12-11/replay.py)
uses the retained AF-P52270-F1 v6 monomer and prepared 1TPD and 2JK2
biological assemblies. The two witnesses in each default fit disagree on the
regional alignment map. Reversing the assignment makes each chain the first
fit and detects the conflict in both. The earlier TIMs procedure chose one
optimum and measured contacts on the resulting geometry.

| Template | Number of optimal alignments | Default placement in both orders | Earlier interchain residue pairs at 0.5 nm |
| --- | ---: | --- | ---: |
| 1TPD | 729 | `indeterminate` with `alignment_conflicting` | 116 |
| 2JK2 | 21,415,919,616 | `indeterminate` with `alignment_conflicting` | 141 |

The replay also shifts each 2JK2 template chain before supplying it as its
own partner. That control placed both chains and recovered all 3,752 atoms
with a maximum coordinate component error of `1.39e-15 nm`. It verifies
placement and mapping against known coordinates.

The replay checks the files and template members against the recorded
SHA-256 values. Use the AF v6 ModelCIF from the Sabueso validation store
and `modelos_TIMs_2026-12-11.tar.gz` from the TIMs evidence directory.

```bash
python -B devguide/validation/data/template_complex_tims_2026-12-11/replay.py \
  /path/to/AF-P52270-F1-model_v6.cif /path/to/modelos_TIMs_2026-12-11.tar.gz
```

[Praxis #18](https://git.uibcdf.org/MolI/praxis/issues/18) received the strict
profile at BindingMT `eb60e8d3` and MolSysMT `9d46c8cfe`. Its independent
two-copy T4 lysozyme control checked the native candidate, both copy maps and
the review under a non-default unit policy. Praxis reproduced all six archived
selections and full reviews. Its subsequent AF-P52270-F1 v6
control on 1TCD reported two 251-residue copies, 119 residue contact pairs at
0.5 nm and zero interchain heavy-atom pairs at or below 0.18 nm. Its H5MSM
round trip preserved the two-chain, 3,850-atom hypothesis and reopened its
complete report. These are consumer-reported
controls of the strict profile. [BindingMT #106 receiving record](https://git.uibcdf.org/MolI/bindingmt/issues/106).

## Invariant-anchor profile

The optional profile uses the full-axis proof in
`msm.topology.get_invariant_sequence_pairs` from
[MolSysMT #736](https://git.uibcdf.org/MolI/molsysmt/issues/736), verified at
[MolSysMT `5e7703e57`](https://git.uibcdf.org/MolI/molsysmt/commit/5e7703e572c99b505df6f93b5541b5df61090da2).
The ordinary
call uses the strict 0.1 report and yields `indeterminate` when optimal
alignments disagree. Callers can request the new profile explicitly without
supplying anchor selections.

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
`fit["atom_correspondence"]` before merging. The fit uses the certified subset,
with any remaining sequence ambiguity visible in `proof`. Placement requires a
unique rigid transform for each partner. Praxis decides whether the measured
coverage and resulting candidate support the hypothesis.

Unavailable, unsupported or inconclusive proof and insufficient or degenerate
usable geometry return `indeterminate` with the evidence available at that
stage. A reported fit with different pairs returns `failed` and
`reason.code="fitted_anchor_mismatch"`, retaining both pair lists for review.
In either case the candidate and the output maps are `None`.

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
matching Rust and Cargo sources.

| Monomer | Template | Used invariant residues per copy | Fit RMSD A / B (nm) |
| --- | --- | ---: | ---: |
| E0SA87 | 1TPD | 97 | 0.3974 / 0.3974 |
| E0SA87 | 1TCD | 93 | 0.3028 / 0.3000 |
| E0SA87 | 2JK2 | 109 | 0.3419 / 0.3395 |
| A0A1I7VC25 | 1TPD | 130 | 0.2418 / 0.2417 |
| A0A1I7VC25 | 1TCD | 124 | 0.2001 / 0.2233 |
| A0A1I7VC25 | 2JK2 | 155 | 0.1593 / 0.1554 |

Praxis owns receipt and scientific admission of the six candidates.
