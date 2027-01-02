# Pause before the next water docking searches

1 January 2027 · BindingMT owns this checkpoint under
[BindingMT #2](https://git.uibcdf.org/MolI/bindingmt/issues/2).
The scientific code baseline is [`7b781a01`](https://git.uibcdf.org/MolI/bindingmt/commit/7b781a01c45f4786d79c52fa2da15a8410852579).
The check-in pauses after protocol registration and preparation.
No new probe or ligand searches reached Vina. All validation
units for this increment had exited at closeout.

## Last measured baseline

The [previous region study](../validation/data/pocket_water_2027-01-01/README.md)
retains the original controls. In 7U2Z the narrow region excluded
H/556. Both the narrow and unrestricted predicted water controls
gave 0/3 ligand recoveries within 2 Å. Observed H/556 gave 3/3.
In 1IEP the earlier probe localized one observed oxygen within
0.406 Å. The earlier 1IEP AD4 comparisons remain their own records.
The 158 focused passes apply to the earlier source increment.
The [0.5.0 release](../releases/0.5.0.md) gives the package baseline.

## What is ready

| Evidence | Result |
| --- | --- |
| Archived 7U2Z receptor | The 3,408-atom dry PDBQT retains SHA-256 `dae134f15c922b4d247d37dfc52c436a356dbd60258e12e42592991748833efe`. |
| Broader 7U2Z region | A/Tyr134 O, A/Arg141 NE and A/Gln185 O map to written indices 794, 859 and 1232. Apply 4.5 Å padding and intersect with the original ligand box. Center in Å `[-79.7305, -2.7205, 38.009]`. Lengths in Å `[17.023, 18.743, 16.298]`. The archive retains both the derived and intersected boxes. |
| 1IEP source preflight | The original hydrogenated PDB contains 4,412 protein atoms. The charge calculation refused its incomplete connectivity declaration after bond addition. The full refusal is in `evidence/preflight.log`. |
| 1IEP native receptor | The existing MolSysMT template workflow used HIE for histidines, a charged amino terminus and an NME cap. The 273 peptide C–N links span 1.3222–1.3456 Å. The 274 alpha carbons agree with the deposited frame within 10⁻⁶ Å. The resulting receptor exports 2,704 atoms, with consistent audited charges and zero provisional reasons. |
| 1IEP data loss during cap placement | MolSysMT reported dropped occupancy and B factors on the working copy. Original PDB bytes remain pinned. |
| 1IEP ligand and region | Registration stopped on the SDF property-storage diagnostic before writing the ligand map or final region. The deposited ligand mapping from the earlier study remains available. The new native ligand's written map still needs verification. |

The exact native 1IEP PDBQT SHA-256 is
`ea990754f2cc54062d0d418d1d84ae90d770e26d16a25ed5c1eb01c4157c51af`.
The retained H5MSM SHA-256 is
`217140f7daec79b45b92e632d9ec7de37caac9ac6c662cc4720894187d43fb7d`.
These are development preparation inputs. The separate AD4 receptor
and original PDBQT retain their own producer identities.

## Ten milestones at this checkpoint

| Milestone | State at pause |
| --- | --- |
| 1. Register the wider 7U2Z receptor region | Registered and resolved to a box. |
| 2. Evaluate coverage of observed oxygen positions | Draft evaluator parked. Check interior, face and outside counts, matching and abstentions before adoption. |
| 3. Admit a common native 1IEP receptor | Dry receptor prepared and audited. Wet projections remain pending. |
| 4. Verify the 1IEP heavy-atom map | Pending after the SDF property diagnostic. |
| 5. Sample the probes | Pending for both cases. |
| 6. Preserve the selected O,H,H in the fixed receptor | Pending. Inspect the merged atom axes and require complete triples. |
| 7. Run paired ligand searches | Pending. Reopen the original 7U2Z controls and run the new conditions at their frozen settings. |
| 8. Report oxygen location and first/best ligand recovery | Pending. Keep all registered slots and report per-arm failures and short returns. |
| 9. Qualify code and compatibility | Checkpoint admission checks cover the recorded inputs and documentation. The draft needs focused tests and replay before integration. |
| 10. Retain a reproducible record | Pause record and draft archive available. The experiment report and final cookbook remain pending. |

The [Recorda review](../pending_proposals/recorda_review.md) governs
any coverage evaluator that becomes public. The draft
`evaluate_water_probe_site` and the experiment runner are preserved
as editable material. They require review, tests and scientific
evidence before entering the public API. MolSysMT continues to own
molecular recognition, geometry, chemistry and atom correspondence.

## Registered protocol at resumption

BindingMT recorded the complete protocol in issue #2 before
searching. 7U2Z keeps its original ligand box and controls.
Its new anchors were chosen using existing pocket knowledge and
the earlier coverage gap. The box uses only receptor coordinates.
For 1IEP use A/Thr315 OG1 and A/Asp381 OD1, with 3.5 Å padding and
intersection with the existing ligand box. The observed A/47 water
is a known-location control with modeled hydrogen coordinates.

In both cases use Vina 1.2.7 and the same rigid neutral OA,HD,HD probe
with one CPU, seeds 101–103, effort two, cap five and a 3 kcal/mol
energy window. Retain the existing two-pass grouping and require the
site center and members from at least two distinct seeds strictly
inside. Preserve the selected member's O,H,H geometry. Run the ligand
arms at seeds 123–125, effort eight, cap two and 3 kcal/mol. Match the
same rigid ligand, receptor base, search box and settings in each
pair. Measure oxygen matches at 1.5 Å and ordered heavy-atom
positional RMSD at 2 Å without alignment or symmetry. Count missing
and failed arms separately from measured misses.

### First action when work resumes

Verify the archive, then use a fresh checkout or scratch copy of the
drafts at the recorded source baseline. Address the 1IEP SDF diagnostic
with an explicit decision at the conversion boundary. The stored SDF
contains ModelServer job, input and timing properties. If their loss
on the working native copy is accepted, use MolSysMT's
`discard_properties=True` path and retain the original file and its
hash. Check the 69 input atoms, the graph and charges, the 40 written
rows and the correspondence of the 37 heavy rows to the deposited
frame before opening an engine. Complete the region receipt, then
admit the six probe searches. If a required preparation still fails,
record its status before choosing any fallback. Resume the parked
coverage evaluator with a regression for face positions and an
offline replay before making it public.

## Evidence and custody

[The development data guide](../shared_development_data.md)
registers the 21-file archive under
`water-transfer-checkpoint-20270101/`. Its manifest SHA-256 is
`60628742b82714aaca8c2a3fe0d8a4827e771abe167e83582ac87b495b6138dc`. Verify both the manifest and the listed files.

```bash
archive=/fast_data_2/MolI/bindingmt/local_data/water-transfer-checkpoint-20270101
(cd "$archive" && printf '%s  SHA256SUMS\n' '60628742b82714aaca8c2a3fe0d8a4827e771abe167e83582ac87b495b6138dc' | sha256sum -c - && sha256sum --quiet -c SHA256SUMS)
```

The archive contains `checkpoint.json`, registered inputs, preparation
and resource logs, environment bootstraps and `draft/`. The patch
targets `7b781a01`. Check it with `git apply --check` on clean source
before recovering it in an appropriate working branch. The draft
`study.py` belongs under
`devguide/validation/data/water_transfer_2027-01-01/` when recovered.
Its preparation commands expect a fresh output directory. The recorded
partial registration remains a separate evidence set.

BindingMT retains these files through the next transfer run or provider
review. Preparation ran on the local editable suite with Python 3.14.10,
the task-local PyUnitWizard 0.29.8, one CPU, nice 10 and a 12 GiB ceiling
with a 16 GiB external reserve. The receipt retains the observed headroom.
`tests/test_reporting_protocol.py` passed both checks on the
documentation checkpoint. Ruff, report indexes and the Markdown
destination check also passed. Full source, hosted CI and package
qualification remain separate.
