# 7U2Z saved-pose analysis plan · 27 December 2026

[BindingMT #100](https://git.uibcdf.org/MolI/bindingmt/issues/100) ·
[Dry control](../openplbind_7u2z_2026-12-26/README.md) ·
[Water context](../openplbind_7u2z_water_context_2026-11-26.json)

This retrospective analysis starts with the known dry miss. The closest
pose was already ranked first. Which part of the displacement is a change
of position, which contacts were lost, and what can the deposited waters
and Tyr216 say about the preparation? Use the existing local checkouts.

- Take the only completed search and all five saved poses in their original
  order. Use the observed assembly 2, chain B receptor, chain E L7C, chain
  H water oxygens and the verified map of 25 ligand heavy atoms. Require
  matching hashes and identities for the earlier results, inputs and maps.
  Compare with the original fixed-frame distances and the exact atom and
  residue pairs at 4 Å. Stop on any discrepancy. Preserve the original
  failed producer exit and independent readback.
- In the deposited frame, use equal weights, the admitted identity mapping
  and no periodic imaging. Retain the original positional RMSD threshold
  of 2 Å. Measure each atom displacement and the displacement of the
  geometric center. The mean squared displacement equals the squared
  center displacement plus the mean squared residual after centering.
  Also measure least RMSD on the same mapping to describe internal
  geometry only. Never use a fitted ligand for contacts, recovery or
  water distances. Compare retained, lost and gained contacts by residue
  and ligand atom. Check the observed geometry against itself.
- For the observed ligand and each pose, retain all 67 deposited waters
  at their original positions. Reconstruct the observed 4 Å ligand shell.
  For each of the original three waters report the nearest ligand atom,
  its distance, and distances to L7C carboxamide O and Gln185 backbone O.
  Check the joint 3.5 Å cutoff over all 67 waters. Keep O and O1 distinct.
  Report the closest Tyr216 heavy atom to the ligand and the minimum
  distance from its phenolic oxygen. Do not model a phosphate.
- Outputs describe geometry only. A short distance cannot establish a
  water assignment, a hydrogen bond, affinity or the cause of a miss.
  Keep the dry model, experimental description and deposited structure
  distinct. No new ligand preparation, docking, seed, pose ranking or
  threshold change. Use a single low-priority CPU, no GPU, a 16 GiB
  reserve and bounded read-only checks in task scratch.
