---
summary: Place explicitly supplied molecular partners on assigned template chains for Praxis.
issue: https://git.uibcdf.org/MolI/bindingmt/issues/106
status: resolved
opened: 2026-12-11
closed: 2026-12-11
verification: measured
area: [complex-prediction, interoperability, scientific-validation]
guard: tests/test_template_complex.py::test_places_each_occurrence_with_original_axes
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

### Technical closeout

During the final offline replay from the extracted Praxis package, Praxis
confirmed all six original strict reports with BindingMT `66f95a7b` and
MolSysMT `5e7703e57`. The strict placement test guards the occurrence maps,
output chain identities and replay of the transforms against original
coordinates for repeated and distinct partners. The [0.2 receiving record](invariant_template_complex_placement.md#technical-closeout)
captures the separate invariant-anchor results. Scientific admission remains
with [Praxis #18](https://git.uibcdf.org/MolI/praxis/issues/18).

## Invariant-anchor profile

[BindingMT #107](https://git.uibcdf.org/MolI/bindingmt/issues/107) owns the
[opt-in profile and its 0.2 report](invariant_template_complex_placement.md#invariant-anchor-profile).

### Invariant-anchor replay

See the [replay and measured outcomes](invariant_template_complex_placement.md#invariant-anchor-replay)
for the optional profile and its Praxis receiving record.
