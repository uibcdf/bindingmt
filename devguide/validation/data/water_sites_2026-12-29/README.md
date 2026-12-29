# Water decisions for 1UW6

29 December 2026 · [BindingMT #2](https://git.uibcdf.org/MolI/bindingmt/issues/2)
· [Worked example](../../../../examples/binding_cases/water_sites.md)
· [Replay code](check.py)

**Three W rows were retained and one was displaced by the map.**
This is a per-pose interpretation of the [original hydrated search](../ad4_adapter_2026-12-29/README.md)
for nicotine with Vina 1.2.7, AD4, seed 123, exhaustiveness 1 and up
to two poses. The test reopened the capture with Vina disabled.
It did not change the ligand order, score, coordinates or ranking.

| Vina MODEL | W serial | Input row, zero-based | Branch | Label | Printed map score (kcal/mol) |
| ---: | ---: | ---: | --- | --- | ---: |
| 1 | 13 | 12 | 1–7 | STRONG | −0.92 |
| 1 | 15 | 14 | 2–14 | WEAK | −0.33 |
| 2 | 13 | 12 | 1–7 | WEAK | −0.42 |
| 2 | 15 | 14 | 2–14 | DISPLC | −0.20 |

The 13 physical rows include H serial 14. Site coordinates remain
in nm on the separate MolSysMT axis. The concatenated scored files
matched the [earlier whole-file control](../../water_docking.md#external-1uw6-check)
byte for byte, SHA-256 `8608b17c1bc8a703beb07680200689bb70827a610b03c965e4c6bcc72c52b36b`.
Reversing the result with `rank_by` changed the reported ranks to
2 and 1 while keeping both site lists fixed to their original poses.

## Protocol

[BindingMT](../../../../bindingmt/water_sites.py) owns the requested
interpretation and checks. MolSysMT reads the captured receptor group
names, physical ligand, tree and original generated rows. AutoDock owns
the filtering, grid lookup and labels. Use the [upstream example](https://autodock-vina.readthedocs.io/en/latest/docking_hydrated.html)
at AutoDock-Vina commit `bb64e5e26b520569a86360d69248069b5e665b3f` and
its `example/autodock_scripts/dry.py` with SHA-256
`ed6b77ab827aacbe7b8424f26ff1adfc5cd7b6a4dec1ad700827ec9e6b2e5a7c`.
No copy of the postprocessor ships with BindingMT.

1. Require a consistent audit and captured PDBQT inputs. Reject dry
   searches, unnamed groups or any receptor group recognized by
   `msm.element.group.water.is_water` after uppercasing its name. This
   conservative gate avoids mixing receptor waters and ligand-generated
   sites. It cannot detect an unrecognized water alias or establish how
   a third party prepared the maps. No distance cutoff is used for this
   gate.
2. Repeat the native AD4 identity checks through MolSysMT on the
   original ligand and poses. Verify projections, maps, model IDs and
   physical positions (absolute tolerance 1e−10 Å). Use the original
   `pose_N` for model N, independent of its current rank.
3. Check the script bytes against the pinned digest and the W map
   against the result inventory. Stage those same bytes, receptor and
   one unmodified Vina MODEL envelope per private working directory.
   This version reads a PDBQT file as one ligand. Separate calls
   prevent overlap tests between poses. The command uses the current
   Python, `-I -B dry.py -d -F -r receptor.pdbqt -m W.map -i poses.pdbqt`.
   The explicit timeout applies to each child separately. The child
   needs NumPy. No shell, PATH lookup, remote fetch, alternate engine,
   new map or automatic script execution on result load is involved.
4. Match overlap traces to original rows verbatim. Read the grid
   decisions in surviving row order. Check the survivor count, separate
   STRONG and WEAK row echoes and scored remarks. Do not parse the
   blank-charge derivative as a new molecular system. Keep the
   processor label even at a rounding boundary. The printed map
   affinity is a PyUnitWizard quantity record in kcal/mol with two
   decimal places. It is separate from all ligand scores.
5. Return one row per input site with status, reason and evidence.
   Preserve raw input, script, receptor, W map, AD4 receipt, scored
   model and stream hashes. Replace the temporary directory in stderr
   with `<scratch>` before hashing. The interpreter printed two upstream
   invalid-escape SyntaxWarnings per call. Files and process exceptions
   propagate. A missing or contradictory trace from a successful process
   raises `WaterSiteOutputError` (BMT-E016).

| Evidence | Status | Reason |
| --- | --- | --- |
| STRONG or WEAK with a grid sample and matching retained row | retained | `water_map` |
| DISPLC with a grid sample | displaced | `water_map` |
| Ligand or receptor overlap removal | unresolved | `ligand_overlap` or `receptor_overlap` |
| DISPLC from a failed lookup or the untouched initial minimum 999 | unresolved | `outside_map` or `no_grid_sample` |

## Limits demonstrated by controls

The script checks the alphabetic atom **name** for overlap and the
AutoDock **type** for scoring. All four 1UW6 rows have name WAT and type
W. Accordingly `overlap_name_eligible` is false for all four. In the
artificial processor test two rows named W were removed on overlap,
one with ligand and one with receptor. A WAT at the ligand atom position
was retained on a uniform favorable map. An outside point and an
unsampled edge returned DISPLC but neither had a usable score. All
four ambiguous rows remained unresolved. The fixture tests code paths
only. Never infer a clash-free water, physical occupancy, a verified
bridge or binding improvement from these labels.

The [classification tests](../../../../tests/test_water_sites.py) also
distinguish a measured zero from an absent sample and exercise duplicate,
missing and conflicting evidence. The [adapter tests](../../../../tests/test_vina_ad4.py)
cover mismatched inputs, changed sites even with a refreshed digest,
a named receptor water, changed physical coordinates, pm/fs, process
failure, timeout, cleanup and result immutability.

## Source and tests

Linux Python 3.14 in `MolI_dev@3.14`, baseline Pint, nm and ps.
The exact `bindingmt/` Git tree `89487cb102ac413a3c91179c79e67b4f499d53ff`
was exported from the index over [e1416630](https://git.uibcdf.org/MolI/bindingmt/commit/e14166304c54c90241794cfcf5e2f605262da1c5).
Its scratch stamp was `0.5.0+32.ge1416630.dirty`. The regression used
the same local code with an older editable stamp. The MolSysMT export
was [1e838a157](https://git.uibcdf.org/MolI/molsysmt/commit/1e838a157f6e836517a00f7f5cd8987281cd4eb1)
with the [verified local extension](../water_probes_2026-12-28/README.md#receiving-the-hydrated-reader).
Recorda 0.3.3 was present only for the [provider review](../../../pending_proposals/recorda_review.md).
The primary report was identical with and without that caller session.

**1,065 focused tests passed**, none skipped. The two existing RDKit
mapping warnings concerned dropped occupancy and B factors on terminal
atom addition and dropped charge and type assignment metadata on
merge. An overlapping run with editable MolSysMT `950998d1` had 85
passes and 17 skips requiring the hydrated reader. No installation
changed. Complete, installed and remote validation remain pending.

The first parser control rejected the extra space after WEAK. The
first altered-coordinate test tried writing a read-only property.
The final checks use the actual printed spacing and a modified saved
record. The initial repeat showed that upstream warnings embedded
a random path. Both the live run and the isolated snapshot now produce
`sites.json` with SHA-256
`918aaa3c4d63e70e79780318e0e6890ceaca16289166faf6b053a37a8b512f4e`.

## Replay on Ixtlilton

BindingMT keeps `water-sites-20261229/`, the original
`ad4-adapter-20261229/` captures and `water-docking-20261228/` upstream
inputs in [shared data](../../../shared_development_data.md) through
the first independent transfer check or processor change. The new
archive has the detached result, producer file digests, staging scripts,
test artifacts, resource traces and pilot notes. Private journals
remain outside the archive.

Use a fresh task directory under `.molsyssuite/` at the source root.
Run serially under the [local resource rules](../../../local_development_resources.md).
This run used one logical CPU, one native worker, nice 10, no GPU,
12 GiB maximum and a monitored 16 GiB reserve. Remove disposable
files after verification. The staging script reuses the pinned local
[adapter prerequisites](../ad4_adapter_2026-12-29/README.md#replay-on-ixtlilton).

```bash
saved=/fast_data_2/MolI/bindingmt/local_data/water-sites-20261229
(
    cd "$saved"
    echo 'd02e2e3c0585ca5019433675e1540c42942623fce4fa1c46e7f7fa0eed0e14a4  SHA256SUMS' | sha256sum -c -
    sha256sum --quiet -c SHA256SUMS
)
cp "$saved"/{stage.sh,nct-env.sh,study.sh,regression.sh,guard.py} .
mkdir -p tmp evidence journals cache mpl
bash stage.sh
bash study.sh repeated ../.. "$saved/results"
bash regression.sh regression ../..
```

This demonstrates [objective seven](../../../checkpoints/2026-12-28_progress.md#water-docking).
For the next test use the [prospective comparison](../../water_docking.md#independent-pocket-protocol)
on an independent pocket. Keep sampling, ranking and site decisions
as separate observations.
