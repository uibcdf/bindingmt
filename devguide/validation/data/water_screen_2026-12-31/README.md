# Independent geometry check of retained AD4 water sites

31 December 2026 · [BindingMT #2](https://git.uibcdf.org/MolI/bindingmt/issues/2)
· [Cookbook](../../../../examples/binding_cases/screen_water_sites.md)
· [Observations](observations.json) · [Replay](check.py)

**18 of 36 retained W sites had an overlap** in the seven saved
models. The closest heavy atom belonged to the receptor in 13 of
those cases and the ligand in five. No retained sites overlapped
each other. The original AutoDock map labels and ranks remain intact.
The counts are site occurrences across poses, including repeated
ligand geometries in one pocket. They are not independent water
observations.

## Where the tests disagree

In the first 1UW6 model the original script kept W15 as WEAK. Its
distance to receptor oxygen 1385 is just 1.223 Å. W13 is a geometric
candidate in both models. We used no reference oxygen selection for
that search, so its reference matches remain unknown.

In the first 1IEP model for every seed, W21 matched deposited
HOH A/75. Yet its closest receptor N or O is N474 at 4.570–4.589 Å.
W19 had N or O close enough on both sides with no overlap by the
specified rules. It lacked an oxygen match. Its distance to receptor
oxygen 905 is only 2.143–2.165 Å, making the result sensitive to
the overlap threshold. In both second models W21 passed the geometry
test but lacked a reference match. A W serial identifies a generated
row. Its position moves with the pose.

| Pocket | Seed | Model | Retained | Receptor overlaps | Ligand overlaps | N/O near both | Candidates | Observed matches |
| --- | ---: | ---: | ---: | --- | --- | ---: | --- | --- |
| 1UW6 | 123 | 1 | 2 | 15 | — | 2 | 13 | Unassessed |
| 1UW6 | 123 | 2 | 1 | — | — | 1 | 13 | Unassessed |
| 1IEP | 123 | 1 | 6 | 4, 30 | 5 | 3 | 19 | 21 → 4582 |
| 1IEP | 123 | 2 | 7 | 4, 28, 32 | 5 | 4 | 21 | — |
| 1IEP | 124 | 1 | 6 | 4, 30 | 5 | 3 | 19 | 21 → 4582 |
| 1IEP | 125 | 1 | 6 | 4, 30 | 5 | 3 | 19 | 21 → 4582 |
| 1IEP | 125 | 2 | 8 | 4, 28, 49 | 5 | 5 | 21, 43 | — |

Overlap and candidate columns give W serials. N/O near both counts
sites before excluding conflicts. Of 21 such rows, eight passed the
overlap check. The original 12 displaced and one unresolved sites
stay outside the screen. None of the six 1IEP candidate rows was a
positional match under the [frozen comparison](../iep_transfer_2026-12-29/README.md).
This retrospective check adds no new searches, reference selection
or changes to that comparison.

## Protocol and limits

1. Reopen [1UW6](../ad4_adapter_2026-12-29/README.md) with its
   [classification](../water_sites_2026-12-29/README.md) and the
   three hydrated 1IEP records. Verify each input digest against its
   pinned manifest. Disable Vina. The [screen](../../../../bindingmt/water_screening.py)
   shares the site evaluator's checks for captured inputs, maps,
   physical ligand, raw model identity, ranks, site rows and decisions.
   Digest equality links the geometry to a particular classification.
   It cannot authenticate an externally altered report.
2. For each retained site use its original projected position in nm
   regardless of atom name. In these records the name was always WAT
   and the original name check skipped all rows. Use MolSysMT for
   atom selections, minimum distances and same-pose contacts. Exclude
   H, D and T. Receptor positions come from the captured input.
   Ligand positions come from the matching physical output pose.
   Only the temporary selection copy drops the torsion tree.
   An exploratory direct text selection raised the expected tree
   preservation error before we made this projection explicit.
3. Use the reviewed AutoDock `dry.py` heavy-atom distance boundaries
   of <2.03 Å for ligand and ≤2.03 Å for receptor. Add an independent
   ≤2.03 Å check against other retained sites in the same model. Flag
   both rows in a conflict. Keep the original serials and all reasons.
   No fitting, wrapping or ranking step intervenes.
4. For this diagnostic, require at least one N or O within 3.5 Å
   on each side and no conflict for a candidate. This uses a simple
   distance convention, independent of the AD4 map and observed oxygens.
   It omits donor and acceptor typing, protonation checks, angles,
   directionality and alternative solvent configurations. It cannot
   establish hydrogen bonds, occupancy or a scoring benefit.
5. Re-read the raw hydrated models with the MolSysMT reader. Independently
   reduce full distance matrices including hydrogen rows and check
   atom indices, serials, elements, distances (absolute tolerance
   1e−10 Å), all conflicts, nearby atoms and candidates. Reconcile
   retained populations and observed matches with the previous reports.
   Assert unchanged inputs and execute all three cookbook cells.
   No processor or map file is needed for this analysis.

## Evidence and next step

The measured BindingMT `bindingmt/` tree is
`b4573a4277089f2510265f3d0dfee5cc9ecff6f1` over [4437666b](https://git.uibcdf.org/MolI/bindingmt/commit/4437666bec53ca23adf7f8c5d15ecb504420668e).
The editable stamp still read `0.5.0+33.g69d88cc5.dirty`. Use the tree
and file hashes in `run.json` for identity. The observation digest is
`531cec2470040f03a68bd4ffb3a2ec71033e6f71c8ca637defca5769dff76258`.

On Ixtlilton with Python 3.14.10 in `MolI_dev@3.14`, the focused
selection passed **703 tests** with MolSysMT
[1e838a15](https://git.uibcdf.org/MolI/molsysmt/commit/1e838a157f6e836517a00f7f5cd8987281cd4eb1).
The [geometry tests](../../../../tests/test_water_screening.py)
cover exact cutoffs, ties, hydrogen exclusion, empty populations and
conflicts between sites. [Adapter checks](../../../../tests/test_vina_ad4.py)
cover reopened evidence, invalid inputs and pm/fs. The
[population regression](../../../../devtools/tests/test_water_screen.py)
reconciles the seven models and prior oxygen matches. The local
editable MolSysMT [a76597dd](https://git.uibcdf.org/MolI/molsysmt/commit/a76597dd3dd6fb8adf6b5a955085ed9ee2563097)
reproduced all four reports and passed **134 overlapping tests**. Both paths used the isolated PyUnitWizard 0.29.7
source and distribution metadata with the shared Pint, nm, ps defaults.
No complete suite, installation or hosted run for this increment.
The shared guide remains in [PR 128](https://git.uibcdf.org/MolI/bindingmt/pulls/128).

BindingMT next needs a reusable comparison across saved searches.
Join the classification, geometry and optional observed matches by
result, pose and site serial, with separate counts by seed. Keep
missing references distinct from zero matches and ligand outcomes
distinct from site counts. Exercise the same tool on both pockets.

## Replay on Ixtlilton

BindingMT owns `water-screen-20261231/` in the [shared data area](../../../shared_development_data.md).
It contains full reports under `results/`, execution scripts,
Pytest Receptor artifacts, resource traces, the earlier 1IEP export
checks and producer file digests. Review with the next paired water
comparison or processor change. Keep the three source archives for
1UW6, its site classification and 1IEP through that review.

Use fresh scratch one directory below `.molsyssuite/` and the
[local resource rules](../../../local_development_resources.md).
Use a single CPU at low priority, no GPU, at most 12 GiB memory
and a 16 GiB reserve. Follow the [1IEP staging instructions](../iep_transfer_2026-12-29/README.md#replay-on-ixtlilton)
through `bash units.sh`. Then run the following from that directory.

```bash
set -euo pipefail
screen=/fast_data_2/MolI/bindingmt/local_data/water-screen-20261231
(
    cd "$screen"
    echo '7bfb582e64b247cc262e6e90586279a1734ba89f684fa6caacde923f520d6d0c  SHA256SUMS' | sha256sum -c -
    sha256sum --quiet -c SHA256SUMS
)
cp "$screen/geometry.sh" .
bash geometry.sh repeated ../.. pinned "$screen/results"
```

The [script](check.py) verifies each individual input before use.
It writes fresh outputs to `repeated-results/`. The shell wrapper
compares the observations to Git and checks all four reports against
the shared copy. See `run.json` for the exact focused test selection.
The standalone [cookbook](../../../../examples/binding_cases/screen_water_sites.md)
needs just the verified 1IEP capture and saved classification.
