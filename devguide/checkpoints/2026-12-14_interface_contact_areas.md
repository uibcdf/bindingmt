# Comparing contact areas on the prepared 1TCD dimer

[BindingMT #117](https://git.uibcdf.org/MolI/bindingmt/issues/117)
has an [offline study contract](../pending_proposals/interface_contact_areas.md).
The [replay](../validation/data/template_complex_tims_2026-12-11/review_contact_areas.py)
uses MolSysMT `2611a71c6` for all molecular operations and the
[classic Voronota command](https://www.voronota.com/) as a temporary
external control for [TopoMT #195](https://git.uibcdf.org/MolI/topomt/issues/195).
No runtime dependency or online submission is involved.

## Inputs and recipe

Use the prepared TIMs P52270 H5MSM from the
[shared data](../shared_development_data.md), SHA-256
`40af13f83cd32034e99d52219513ae8def863a03fc7e82621c3d9edba79be9dd`.
Its 7,772 atoms include hydrogens. Select all 3,850 heavy atoms of A and B
from frame and state zero in original order. Calculate once per geometry
with all these atoms occluding, no PBC, MolSysMT element vdW radii,
1.4 Å probe and coordinates and radii written with ten decimal places in Å.
The unmodified balls input has SHA-256
`a803bbd1e71c7e5d1cb3f5c1dea57a6e3bae5a439840d4ac132e7539793442d2`.

Use the Ubuntu amd64 [Voronota package](https://archive.ubuntu.com/ubuntu/pool/universe/v/voronota/voronota_1.29.4415+ds-1build1_amd64.deb),
version 1.29.4415+ds-1build1. Its SHA-256 from the local Ubuntu index
is `9b52cb37eb25a6cd3a72b78e1967d4ac7c7c02966d72abf4f69efc25890293bc`.
Extract it with `dpkg-deb --extract` in disposable scratch. The script
checks the executable digest before running it. Use a new scratch
directory, one logical CPU and one worker per native library.

```bash
git -C ../sabueso show 75f9470be0717c99240a4c28d207a3d943b15d6c:temp_data/pdbe_pisa/interface__1TCD__1__1.json > "$scratch/pisa.json"
python devguide/validation/data/template_complex_tims_2026-12-11/review_contact_areas.py \
  /fast_data_2/MolI/bindingmt/local_data/tims-invariant-anchors-2026-12-11/P52270.h5msm \
  "$scratch/pkg/usr/bin/voronota" --pisa "$scratch/pisa.json" --output "$scratch/evidence.json"
```

The optional PISA file has SHA-256
`d30caa5ecc20ad75c4f5af2d830c2407c685b06f9e0e72b45004bd27eef9d6c5`.
Omit both optional arguments to run only the geometry and comparison
controls with automatic scratch cleanup. The script reloads the JSON and
recomputes every comparison from saved measurements.

## Observations

The baseline has 696 interchain atomic witnesses, 127 residue pairs and
1,471.711172 Å² in total. Both the 116 heavy pairs at 5 Å and the 127
Voronota pairs stay unchanged when B moves +0.01 Å along X. The number of
atomic witnesses drops to 694. The total changes by only −0.013325 Å².
Individual pair areas reveal a larger redistribution.

| Comparison with original | Sum of absolute pair changes (Å²) | Area overlap |
| --- | ---: | ---: |
| Reverse the order of the two named axes and map A to A | 0 | 1 |
| Rotate both chains 90° about Z | 0.006666 | 0.99999547 |
| Move B by +0.01 Å along X | 3.295916 | 0.99776298 |
| Assign A to B and B to A by explicit ordered sequence positions | 215.491063 | 0.86356634 |
| Move B by +100 Å along X | 1471.711172 | 0 |

The joint rotation establishes a nonzero numerical difference on this
input. It provides no general tolerance. Comparing the separated pair
with itself gives 63,001 known double zeros and an undefined ratio.
Withholding group 11 on A leaves 62,750 mapped cells, 251 unmapped cells
and positive pair [11, 326] outside the map in both observations. The
whole-interface ratio is then unavailable.

The classic command rejects fewer than four balls. In the four-sphere
control, two test spheres have radii 1.7 Å and centers 3 Å apart. Bringing
a spectator from 30 to 2.7 Å off their midpoint reduces their mutual
area from 23.0928 to 16.5055 Å². Once-only and mirrored output agree.
This control illustrates why filtering belongs after geometry calculation.

## Deposited observation

[Sabueso's PDBePISA file](https://git.uibcdf.org/MolI/sabueso/src/commit/75f9470be0717c99240a4c28d207a3d943b15d6c/temp_data/pdbe_pisa/interface__1TCD__1__1.json)
records 1,482.22 Å² for assembly 1, interface 1. Its 248 and 249 surface
rows begin at author numbers 4 and 3 and label positions 2 and 1.
Positive burial counts are 40 and 37. Local positive area counts happen
to match, but each prepared chain has 251 groups. The study keeps the
surface rows separate and infers no residue equivalence or numerical
reference from the matching counts.

## Reproduction

The [study revision](https://git.uibcdf.org/MolI/bindingmt/commit/6c6365ece86ca69517d5910cf985b8ae265d6481)
and a clean rerun of the unchanged scripts on the
[pinned comparison stack](2026-12-14_terminal_caps.md#local-qualification)
gave identical JSON with the optional surface file. The saved JSON SHA-256
is `f16915de6c2c5d24e2470bff2029e7250995b8c7e91d89fed64ee94dd5926b39`.
The executable SHA-256 is
`4a10cc0e18497f9a53ddc2230a75f3d8c826eceb6624dc3e510a36af1b07976b`.
Recreate these disposable files from the pinned inputs. Sabueso received
the observation and TopoMT has the control in
[#195](https://git.uibcdf.org/MolI/topomt/issues/195).
No complete suite, remote CI or release gate ran for this study.
