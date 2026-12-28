# Explicit water export check for 7U2Z

[BindingMT #100](https://git.uibcdf.org/MolI/bindingmt/issues/100) ·
[Reason for this check](../openplbind_7u2z_review_2026-12-27/README.md#preparation-decision)

The dry miss and the oxygen overlay are already known. An exploratory
export retained nine water atoms and exposed repeated atom identifiers
after merging independent components. Freeze the following checks for
the mapped export and inspect local geometry before considering any
search.

1. Reopen the original hydrogenated protein and deposited assembly 2
   with their maps and hashes. Take exactly H/501, H/556 and H/565,
   the full original 4 Å shell. Keep the Tyr216 state, all protein
   hydrogens and all observed positions fixed.
2. Test an explicit neutral water hypothesis per oxygen. Use MolSysMT
   to apply a stored-count `[OH2]` template and materialize both H
   atoms by RDKit local placement without optimization. Retain the
   observation on O. Give each copied water atom a fresh ID after the
   protein range. Track original oxygen identity, generated H parentage,
   merged axis, reduction map and written serials separately.
3. Use the same merged source for the default receptor selection and
   the explicit whole input. Use the original Gasteiger–Marsili and
   AutoDock4 chemical-environment methods. Require the original dry
   bytes and exact protein charges, types, coordinates and ATOM rows
   in the retained-water export. Require neutral OA/HD/HD triplets,
   charge audits, independent PDBQT readback within output precision
   and acceptance by the archived Vina receptor reader. No score or search.
4. Report minimum separations from each water atom to the full protein,
   the other waters and observed L7C heavy atoms. Compare O–H placement
   directions across sites. Inspect short contacts explicitly. The
   placement has no local network or ligand optimization. A valid file
   alone cannot establish appropriate water orientations, simultaneous
   occupancy or improved recovery. Revisit any questionable geometry
   before registering the paired comparison.
