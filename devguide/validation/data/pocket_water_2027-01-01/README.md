# Receptor-defined regions for water probes

[BindingMT #2](https://git.uibcdf.org/MolI/bindingmt/issues/2) ·
[Region recipe](../../../../examples/binding_cases/water_recovery.md#choose-a-region-from-the-receptor) ·
[Earlier paired controls](../water_methods_2026-12-31/README.md)

The receptor region excluded H/556, the 7U2Z water that restored
ligand recovery in the observed-water control. It also excluded
H/533, the oxygen found by the unrestricted probe. Restricting
the region changed the selected site and gave zero recoveries
in three ligand searches.

| Case and sampling | Chosen seed / rank | Supporting seeds | Nearest observed O (Å) | Nearest ligand heavy atom (Å) |
| --- | ---: | ---: | --- | ---: |
| 7U2Z · earlier unrestricted | 101 / 1 | 3 | H/533 · 0.336 | 11.581 |
| 7U2Z · restrict the earlier returns | 101 / 3 | 2 | H/539 · 10.998 | 7.255 |
| 7U2Z · new searches in the region | 101 / 1 | 3 | H/539 · 10.998 | 7.255 |
| 1IEP · new searches in the region | 101 / 1 | 3 | A/47 · 0.406 | 7.942 |

Both restricted 7U2Z procedures selected oxygen
`(-84.869, -10.046, 43.871) Å`. Their second H positions differ
by 0.001 Å at PDBQT precision. Of 67 deposited water oxygens,
one lay inside the region. H/556 lay 13.133 Å from the new
selected oxygen. In 1IEP five of 172 deposited oxygens lay inside
its region. One oxygen in the complete inventory matched the
selected probe at 1.5 Å. These observations measure oxygen
location. The oxygen distances to the ligand give separate
evidence on relevance for docking.

## Cases, registration and inputs

[BindingMT #2](https://git.uibcdf.org/MolI/bindingmt/issues/2)
records the choices before new searches. Use padding of 3.5 Å
around the bounds of the following two-atom selections on the
same dry PDBQT submitted to Vina. The selections use known
pocket annotations. Neither calculation consumes ligand
or observed water coordinates. The cases have known structures
and previous controls. The study measures the effect of these
fixed region choices.

| Case | Receptor anchors | Submitted center (Å) | Submitted lengths (Å) |
| --- | --- | --- | --- |
| 7U2Z | A/Tyr134 O and A/Arg141 NE | −82.794, −2.7205, 38.845 | 8.896, 16.743, 14.152 |
| 1IEP | A/Thr315 OG1 and A/Asp381 OD1 | 15.6405, 53.8005, 15.753 | 11.357, 8.441, 18.792 |

All six Vina 1.2.7 probe runs used an OA,HD,HD ligand, 1 CPU,
seeds 101–103, effort 2, cap 5 and a 3 kcal/mol window. They each
returned five poses. Use the existing single-linkage passes at
0.5 Å and 1.6 Å. Preserve the full site membership. Require the
center and chosen oxygen strictly inside the declared region,
with the oxygen of at least one member from each of two
distinct seeds inside. Prefer sites with greater interior seed
support, then smaller native rank, seed and site index. Keep the
entire O,H,H geometry of the winning pose.

The [7U2Z dry input](../water_methods_2026-12-31/README.md) and the
[reviewed 1IEP receptor](../iep_transfer_2026-12-29/README.md)
are pinned by full file digests in [study.py](study.py). The box
declarations record the original file hashes and resolved PDBQT
atom indices. MolSysMT supplies molecular selection, coordinates,
distance calculations and water composition. BindingMT defines
the spatial admission rule, ranks candidates and validates the
paired search protocol.

## Ligand recovery on 7U2Z

Choose the water before measuring recovery. Use its three
coordinates in one rigid receptor water with the original dry
protein. The new [predicted arm](7U2Z-recovery.json) held the same
three ligand seeds, effort 8, cap 2, 3 kcal/mol and the original
larger ligand box fixed. Positional RMSD uses the same 25 ordered
heavy atoms in the receptor frame and includes 2 Å.

| Seed | Dry first / best (Å) | New predicted first / best (Å) |
| ---: | ---: | ---: |
| 123 | 2.183 / 2.183 | 2.210 / 2.210 |
| 124 | 2.210 / 2.210 | 2.223 / 2.223 |
| 125 | 2.201 / 2.201 | 2.212 / 2.212 |

Each new arm returned two poses. The best pose in each new arm
was the first. The original H/556 result remains 3/3, and the
original unrestricted probe remains 0/3. The new comparator
rejects a narrow probe search if its box was not supplied as
the selection region. 1IEP measures oxygen localization only.
The earlier 1IEP AD4 ligand measurements have their original
settings and case identifiers.

The main limitation is coverage. The declared region cuts out
the positive control at 7U2Z. This leaves the recurrence rule
unevaluated at H/556. A follow-up can freeze receptor regions
with broader pocket coverage, then measure independent site
and ligand recovery across cases and report cases whose reference
sites fall outside those regions. Preserve the two original
region receipts and results.

## Reopen and verify

Use the shared [development archives](../../../shared_development_data.md)
for the two input cases, earlier controls and the new captures.
BindingMT keeps the 51 files under `pocket-water-20270101/`
through the next water protocol or provider review. The verified
manifest SHA-256 is `9c69f6c4661dc70b3498d5dbe0cfa309bb29a302f92d0a068427638771f3b15a`. The source
runner has three modes. The `probe` and `ligand` modes generate captures
for a new run. The `replay` mode uses exported captures, disables the Vina
import, rechecks the atom correspondence and comparisons, and records the
independent geometry check. Run from the checkout in the verified local
suite environment, with a new scratch output directory.

```bash
d=/fast_data_2/MolI/bindingmt/local_data
src="$d/pocket-water-20270101"
v=devguide/validation/data/pocket_water_2027-01-01
(cd "$src" && printf '%s  SHA256SUMS\n' '9c69f6c4661dc70b3498d5dbe0cfa309bb29a302f92d0a068427638771f3b15a' | sha256sum -c - && sha256sum --quiet -c SHA256SUMS)
python -B "$v/study.py" replay "$d" "$src/results" --output "$scratch/replay"
cmp "$v/7U2Z-recovery.json" "$scratch/replay/7U2Z-recovery.json"
```

The [Recorda receipt](recording.json) reopens the selection with
the grouping as a distinct child of the operation. The report digest,
cluster counts and return counts survived reopening. The recipe's
region and selection cells reproduce the saved decisions. Recorda
and editable version labels can change independently of the legacy
scientific payloads. The historical replay reproduced 1IEP,
1UW6, both earlier 7U2Z comparisons, location and screen JSON
files byte for byte. The archive preserves their producer hashes.

The controls used Python 3.14.10, Vina 1.2.7, MolSysMT
`a76597dd3`, PyUnitWizard 0.29.8 `45f60c0c`, and Recorda
0.3.3 `90017534`. The source baseline was `b8747433`.
One CPU, nice 10, 12 GiB limit and a 16 GiB reserve applied to
each scientific command. The archived run receipt identifies the
code, tests and resource traces. The 158 focused tests passed.
The scope is local source validation. The full suite, hosted CI
and package delivery are separate qualification steps.
