# Molecular references for the MM/GBSA endpoint

BindingMT registered two scientific questions under its [free-energy work item](https://git.uibcdf.org/MolI/bindingmt/issues/67). A single published lysozyme–p-xylene frame tests the numerical terms and whether the isolated partners preserve the complex force field. A series of measured affinities anchored at 181L supports a subsequent comparison of ligand preferences. [Endpoint plan](../../../binding_free_energy_implementation_plan.md).

## P-xylene tests parameter inheritance

OpenMMTools supplies the six original AMBER topology and coordinate files. Its LEaP input uses ff96 for the protein, GAFF for p-xylene, and `mbondi2`. OpenMMTools identifies the ligand charges as AM1-BCC. We used the original unminimized bound frame and the stored charges, including the ligand's small rounding residual of +0.0002 e. The receptor's 2,603 atoms precede the ligand's 18. All mapped coordinates, atom names, AMBER types, masses, charges, radii and screening factors match. The upstream energy test uses `igb=2` and constraints on covalent bonds to hydrogen. Our [preregistered prescription](prescription.json) specifies unconstrained OBC2 with ACE, zero salt, dielectric constants 1 and 78.5 and no cutoff. [Pinned upstream files and LEaP recipe](https://github.com/choderalab/openmmtools/tree/a42cbdc862a0a4fe996a579dd1b04611ce9916a4/openmmtools/data/T4-lysozyme-L99A-implicit) · [OpenMMTools model description](https://openmmtools.readthedocs.io/en/0.24.1/_modules/openmmtools/testsystems.html#LysozymeImplicit).

| OpenMM Reference, kJ/mol | MM | Polar GB | ACE | GBSA |
| --- | ---: | ---: | ---: | ---: |
| Complex | −15648.951533 | −10216.277518 | 271.254600 | −9945.022918 |
| Receptor | −15853.583233 | −10220.786448 | 274.346954 | −9946.439495 |
| Ligand | 4.459585 | −14.027802 | 14.344844 | 0.317042 |
| Complex − receptor − ligand | **200.172114** | **18.536733** | **−17.437198** | **1.099535** |

AMBER 24 `sander` evaluated the same three coordinate files with `igb=5`, `gbsa=0` and distance limits beyond the system. We disabled ACE in a separate OpenMM evaluation for the polar comparison. Per-system MM and polar energies agree within 0.780 kJ/mol. The signed MM differences agree within 0.000069 kJ/mol and the polar differences within 0.000777 kJ/mol. All eight comparisons pass their original thresholds. ACE has single-engine evidence on this frame. [OpenMM energies](openmm.json) · [AMBER terms and cross-engine differences](comparison.json) · [AMBER settings](sander.in).

**Reject these partner files for a single-trajectory endpoint.** Direct receptor–ligand Coulomb and Lennard-Jones sums from the AMBER tables give −6.748264 and +206.826128 kJ/mol, respectively. Their sum, +200.077864 kJ/mol, misses the observed ΔMM by +0.09425017 kJ/mol (limit 0.000001). The topologies differ in the order of four improper torsions, two in the receptor and two in the ligand. Evaluating those terms accounts for +0.09425012 kJ/mol. The two ligand changes contribute less than 10⁻⁸ kJ/mol on this geometry. The archived term definitions preserve the ordered atom quartet and its parameters. Agreement between engines on the supplied files coexists with a failure of the required intrapartner cancellation. [Ordered torsions](openmm.json) · [MolSysMT receiving request with the negative control](https://git.uibcdf.org/MolI/molsysmt/issues/711).

For a positive control on **this exact complex and frame**, partners that inherit all intrapartner terms must recover the cross-pair ΔMM. The unminimized frame has a large repulsive 12–6 contribution. It is suitable for a numerical check. BindingMT still needs the verified triplet, fixed-state H5MSM and maps from MolSysMT to run the public molecular endpoint. The crystal 187L establishes the same ligand identity. The preparation's assignment to particular 187L coordinates remains unverified. [187L deposition](https://www.rcsb.org/structure/187L).

The subsequent [matched p-xylene control](../free_energy_lysozyme_positive_2026-12-02/README.md) uses this exact frame. It supplies the positive topologies, state and maps, compares the independent pair sum, and reproduces the saved BindingMT result on a second installation. The original negative outcome above is part of the paired test.

## Affinity series anchored at 181L

The experimental values are standard binding free energies measured at **302 K**. Each row is one ligand measurement. Multiple structures for the same ligand share that observation. MolSysMT read nine deposited mmCIF files, including the trypsin control below. The receipt records the uncompressed file SHA-256, the selected atom names, and a digest over ordered observed protein residue IDs and names, including insertion codes. [Original calorimetry](https://doi.org/10.1021/bi00027a006) · [Published experimental column and temperature, Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC2104542/) · [Assay records and author-curated structure correspondence](assays.json) · [Crystal receipt](crystals.json).

| Ligand | Deposited structures and ligand code | Experimental ΔG° (kcal/mol) |
| --- | --- | ---: |
| Benzene | 181L, 4W52 · BNZ | −5.19 ± 0.16 |
| p-Xylene | 187L · PXY | −4.67 ± 0.06 |
| o-Xylene | 188L · OXE | −4.60 ± 0.06 |
| Ethylbenzene | 1NHB, 4W54 · PYJ | −5.76 ± 0.07 |
| n-Butylbenzene | 186L · N4B | −6.70 ± 0.02 |
| Toluene | 4W53 · MBN | −5.52 ± 0.06 |

Use **181L, 187L, 188L, 1NHB and 186L** as the first five-ligand series. All five share the same 162 observed residue IDs and names, including Thr54, Ala97 and Ala99. The two xylene measurements differ by only 0.07 kcal/mol with overlapping reported uncertainties. Treat their ordering as unresolved. For 181L the six deposited BNZ carbon atoms, the depositor's chemical component and the curated assay support benzene. A legacy free-text remark in that mmCIF says benzofuran. [181L coordinate file](https://files.rcsb.org/download/181L.cif) · [Curated ligand records](https://github.com/MobleyLab/lysozyme_binding/tree/f139751deb753d8d6205a751a8d7616ed2fa85a9/L99A).

4W52, 4W53 and 4W54 share a different set of 164 observed residues, with Cys54, Cys97 and Ala99. Keep them as a separate structural comparison. 4W54 also deposits two ethylbenzene positions with occupancies 0.60 and 0.40. Subsequent preparation must declare the retained conformer and common construct, termini, protonation, force field and sampling. The six observations remain at ligand/assay level. The four archived 181L docking receptor occurrences have their own identities. [4W52](https://www.rcsb.org/structure/4W52) · [4W53](https://www.rcsb.org/structure/4W53) · [4W54](https://www.rcsb.org/structure/4W54) · [BindingMT docking pilot](../site_ensemble_181l/receipt_2026-11-30.json).

**3PTB adds a charged site on a different protein.** MolSysMT selected the nine atoms of BEN in bovine trypsin and one deposited calcium ion. ITC on bovine β-trypsin gave a benzamidine association constant of **49,513 ± 2,732 M⁻¹ at 25 °C, pH 8.0 and 25 mM CaCl₂**. BindingMT's dry docking preparation excludes calcium and water. Qualify the chosen benzamidinium state, calcium treatment and relevant solvent conditions before comparing this system with the assay. [3PTB deposition](https://www.rcsb.org/structure/3PTB) · [Calorimetric measurement](https://pubmed.ncbi.nlm.nih.gov/16258627/) · [Local preparation](../../installed_3ptb_preparation.md).

## Reproduce the controls

The [offline input ZIP](inputs.zip) contains the original AMBER files and recipes, nine PDB depositions, provenance and the OpenMMTools license. Its SHA-256 is `e0b23298f100d78efea30fb3736d02dcb0eaeca4948091e51fdb3f8c16ccd4c1`. The original file hashes are in the prescription and crystal receipt. [OpenMMTools license](https://github.com/choderalab/openmmtools/blob/a42cbdc862a0a4fe996a579dd1b04611ce9916a4/LICENSE) · [PDB data policy](https://www.rcsb.org/pages/usage-policy).

Run from this directory with OpenMM, ParmEd, PyUnitWizard and the `sander` executable available. The reference producer verifies the six input digests before any energy calculation. The comparison checks the frozen OpenMM values, the independent AMBER results and the expected rejection. The last step requires MolSysMT. Use the shared workstation's one-core reserve monitor when running locally.

```bash
evidence=$(pwd)
work=$(mktemp -d)
python -m zipfile -e inputs.zip "$work"
mkdir "$work/run"
(
  cd "$work/run" || exit 1
  for role in complex receptor ligand; do
    sander -i "$evidence/sander.in" -o "$role.out" -p "../inputs/$role.prmtop" \
      -c "../inputs/$role.crd" -r "$role.rst" -inf "$role.info" || exit 1
  done
) || exit 1
python openmm_reference.py "$work/inputs" "$work/run/openmm.json"
python compare.py "$work/run/openmm.json" "$work/run"
python crystal_receipt.py "$work/crystals" > "$work/crystals.json"
diff -u crystals.json "$work/crystals.json"
```

OpenMM 8.6.1 Reference and AmberTools 24.8 completed a fresh-process replay on one logical CPU in 9.27 s with 242,752 KiB peak RSS. A separate offline run from the ZIP reproduced the OpenMM, cross-engine and nine-crystal JSON files byte for byte in 13.27 s. All 33 selected BindingMT endpoint and reporting regressions passed. The earlier pair-check run stopped at its preregistered assertion. The diagnostic replay preserves that failure as the expected disposition. The installed AMBER CLI supplied the independent calculation after the Python interface failed to load its native library. These are local validation producers. A production run and second-installation molecular receiving remain open. [Producer and resource receipts](execution.json).
