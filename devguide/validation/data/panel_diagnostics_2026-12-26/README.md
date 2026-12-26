# Coverage, ordering and heavy-atom overlaps in the 0.4.0 panel

[BindingMT #8](https://git.uibcdf.org/MolI/bindingmt/issues/8) ·
[Original panel](../../../releases/0.4.0.md) · [Reader](review.py)

## Question and prescription

When a first-ranked pose misses the reference, does another retained pose
recover it? Do heavy-atom overlaps occur in recovered and missed poses,
and in the observed geometry on the same prepared receptor?

Use all 24 completed searches and all 91 archived poses. Preserve the two
cases, two arms, three seeds and both effort levels. Keep the original
result order and the registered positional RMSD ≤ 2 Å, without alignment
or symmetry correction. Classify each search as first, later only or
absent from the returned set. An absence cannot tell us what the engine
visited and discarded. Keep per-pose geometry counts separate from the
search denominator.

Check the shared manifest, evaluator, pose IDs, ranks, saved ligand
bindings and atom maps before measuring. The ligand axis is the exact
45 or 16 heavy atoms in the original RMSD order. Derive the receptor
boundary from the writer map and verified carrier indices. Screen only
cross-partner heavy-atom pairs in the saved nonperiodic frame. Use
MolSysMT elemental van der Waals radii and an inclusive sum of radii
minus distance of 0.04 nm, as in the [earlier geometric controls](../free_energy_tail_2026-12-14/hydrogens.py).
Use no exclusions between these distinct partners. Retain the raw
counts and peak, up to five witnesses and the provider's tolerance.

For each row, transfer the registered observed coordinates onto the
corresponding heavy atoms of a detached copy of frame zero. Recheck
the transfer and repeat the same screen. Hydrogen positions in these
copies are outside the screen. Require the reference results to agree
within each case. These are repeated checks of two references.
Fail the review on missing or changed inputs, an incomplete pair
domain or unresolved correspondence. Do not drop rows or alter ranks.
The threshold is a diagnostic, with no claim about affinity, valence,
stereochemistry, planarity, hydrogen geometry or physical admission.

## Reproduction

Use the candidate installation and its verified MolSysMT provider.
Run one CPU with a fresh output path in task scratch. The reader
uses the existing molecular carriers and does not call Vina.

```bash
base=/fast_data_2/MolI/bindingmt/local_data/redocking-panel-0.4.0-20261201
python -I -B devguide/validation/data/panel_diagnostics_2026-12-26/review.py \
    "$base" "${scratch:?}/review.json"
```
