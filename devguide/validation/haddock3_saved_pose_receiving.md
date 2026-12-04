# Saved HADDOCK3 pose receiving

[BindingMT #54](https://git.uibcdf.org/MolI/bindingmt/issues/54) owns the
optional provider proposal. PeptideMT asked to recover the receptor and
peptide coordinates from the same native pose and stage. This checkpoint
qualifies one geometry-only saved-file example. Live docking, upstream
chemistry, adapter installation and scientific validation remain separate.

## Native example

The [Bonvin Lab protein–peptide tutorial](https://www.bonvinlab.org/education/HADDOCK3/HADDOCK3-protein-peptide/)
publishes precalculated mouse MDM2–p53 results. The selected input is the
tutorial ZIP, with SHA-256
`c097e496fd55b93cd7e148fe4cf868e7ceae1a819fd911c3ae8a1338ad3b0d38`.
The archived run log identifies HADDOCK3 v2025.5.0. Take output positions
`flexref_1.pdb` and `flexref_2.pdb` from `run1/03_flexref`, the first
two numbered native models. The original stage contains 999 models. The
subset is a transport and evaluation-control fixture.

| Native model | Stage input | Native seed | Native score | H5MSM frame |
| --- | --- | ---: | ---: | ---: |
| `flexref_1.pdb` | `rigidbody_1.pdb` | 918 | −82.698114 | 1 |
| `flexref_2.pdb` | `rigidbody_2.pdb` | 919 | −40.302090 | 0 |

The native scores come from the archived stage index. They retain the
HADDOCK score meaning with no assigned physical unit. The archive has
no ranking declaration for this two-model sample. The tutorial used the
human 1YCR reference for its own assessment. This receiving uses only the
two mouse tutorial outputs and does not run a comparison to 1YCR.

## Saved representation and independent comparison

Both native PDBs contain the same ordered identities, with 849 receptor
atoms in chain A and 144 peptide atoms in chain B. MolSysMT reads the
coordinates and writes an H5MSM 1.0 carrier with the structures in reverse
order. The H5BDM binds each pose ID to the saved structure and local state
index. The participant state IDs denote the native pose geometry. The
carrier does not infer an engine force field or a complete chemical state.

The existing H5BDM writer admits `verified_native_order` alongside its
PDBQT marker. Both modes require complete ordered atom keys for the pose.
The core binding still verifies the peptide on the named structure. The
example receiver additionally recovers the two embedded original PDB
gzip files, verifies their hashes and native names, then checks atom
identities and coordinates for both participants using the recorded maps.
Comparing the PDB columns independently of the molecular importer verifies
all 1,986 saved atom positions in nanometers. The maps connect native PDB
atom positions to the saved H5MSM. The stage audit below connects those
geometries to the archived run inputs.

After relocation, the example receiver recovered the archived pose IDs
while visiting them in reverse order. Fitting 84 receptor Cα atoms from
pose 2 to pose 1 and measuring the 60 peptide backbone atoms without a
second fit gave 0.796385 nm peptide RMSD and 0.093351 nm receptor Cα RMSD.
These values exercise the PeptideMT evaluation geometry on the two saved
poses. A control that exchanged the receptors while retaining the correct
peptides passed the existing H5BDM peptide binding and failed the
whole-complex check.

## Reproduce and resume

Run [the recipe](data/haddock3_saved_poses/receive_tutorial.py) with
`build HADDOCK3-protein-peptide.zip example.h5bdm`. Obtain the input from the
[original tutorial download](https://surfdrive.surf.nl/public.php/dav/files/3GE8k07b8EtuVK8).
The build pins the exact archive bytes and reads only the selected models,
stage index and run log. In a separate BindingMT and MolSysMT process,
run the recipe with `verify example.h5bdm`. The verification uses the
saved example alone and imports no HADDOCK3 or CNS code.
The [local execution receipt](data/haddock3_saved_poses/receiving_2026-12-01.json)
identifies the archive and measurements. On Ixtlilton, the
[shared data manifest](../shared_development_data.md#data-locations) gives
the paths and checksums for the saved H5BDM and the upstream tutorial ZIP.

## Rehearsal of the PeptideMT evaluation

BindingMT exercised the [PeptideMT geometry criterion](https://git.uibcdf.org/MolI/peptidemt/src/commit/b2843be9c4c4e8a860ba8b91e2b0e75e507bcd5e/devguide/mdm2_pose_provider_discussion_2026_11_11.md#8-evaluation-and-interpretation-for-a-later-structural-study)
in a separate consumer script. It joins the public H5BDM result and bindings
by pose ID, uses Gemmi to reopen the embedded PDBs, and checks the full
receptor and peptide identities and coordinates. MolSysMT fits the receptor
and measures the peptide backbone in that frame. An independent SVD fit and
numerical check use the original PDB coordinates. The script requires full
coverage of the 84 receptor Cα and 60 peptide N/CA/C/O atoms in this tutorial
example. Both calculations agree within the documented 10⁻⁶ nm numerical
tolerance. Both original poses match the carrier with zero coordinate error.

The [consumer script](data/haddock3_saved_poses/verify_peptide_evaluation.py)
takes `example.h5bdm --sha256 DIGEST` and needs BindingMT, MolSysMT, and Gemmi.
The controls reject a crossed receptor after peptide binding has passed,
an incorrect H5BDM digest, and a missing peptide backbone oxygen. The
[consumer rehearsal receipt](data/haddock3_saved_poses/peptide_evaluation_2026-12-01.json)
records both calculations and the rejection points. This is a BindingMT-run
rehearsal of the documented consumer method. PeptideMT's owner readback
remains pending.

## Atom correspondence through the archived stages

The [stage audit](data/haddock3_saved_poses/audit_stage_lineage.py) binds the
same H5BDM digest to the original tutorial ZIP. The native `traceback.tsv`,
`flexref/io.json` and PDB parent lines agree on the model ancestry.
`flexref_1.pdb` descends from `rigidbody_1.pdb`, and `flexref_2.pdb` from
`rigidbody_2.pdb`. Both use the same `topoaa` receptor and the first,
helical conformer of the archived peptide ensemble. The record preserves
the original stage ranks and the hashes of the prepared PDB and PSF files.

| Participant | Archived input atoms | Prepared atoms | Exact atom identities across preparation | Unmatched archived / prepared identities |
| --- | ---: | ---: | ---: | --- |
| Receptor | 691 | 849 | 691 | 0 / 158 H |
| Peptide | 241 | 144 | 124 | 117 H / 20 H |

The submitted-to-split map preserves all identities and coordinates.
Every unmatched identity belongs to a hydrogen. Hydrogen name equivalence
and the survival of individual atoms through preparation remain unassessed.
The prepared-to-rigidbody, rigidbody-to-flexref
and flexref-to-H5MSM maps cover both participants completely in each pose.
The saved position check uses the mapped `flexref` coordinates. The report
composes the maps through the public MolSysMT operation and retains each
unmatched index explicitly.

The [lineage manifest](data/haddock3_saved_poses/stage_lineage_2026-12-01.json.gz)
is a companion to the original H5BDM. Run the stage audit with
`HADDOCK3-protein-peptide.zip example.h5bdm stage-lineage.json` to regenerate
it. The [audit receipt](data/haddock3_saved_poses/stage_lineage_receipt_2026-12-01.json)
gives the source identities and outcomes. This verifies correspondence on
the saved tutorial stages. Chemical interpretation of the PSFs and live
adapter qualification retain their own scope.

A subsequent executable profile requires a separately
qualified input-chemistry contract, execution bounds, original stage and
preparation maps, and review of the chosen provider distribution. See
[the upstream CNS documentation](https://www.bonvinlab.org/haddock3-user-manual/install-cns.html).
