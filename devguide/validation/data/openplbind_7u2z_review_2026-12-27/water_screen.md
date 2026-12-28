# Additional fixed-water control · 27 December 2026

The [first analysis](protocol.md) found a 0.770 Å separation between
L7C F in the first dry pose and the deposited oxygen of H/556. This
motivates a **post hoc** check on the same saved coordinates. It adds
no independent searches.

Apply the [existing overlap screen](../panel_diagnostics_2026-12-26/README.md#reading-the-overlap-control)
to the observed structure and each of the five dry poses independently.
Use the 67 original water oxygens against 25 mapped ligand heavy atoms,
without exclusions, imaging, fitting or relaxation. Count all pairs
whose elemental van der Waals radii sum minus distance reaches 0.04 nm
with the provider's inclusive tolerance. Record the identities of every
flagged pair, including waters outside the original three. Refuse missing
radii, incomplete pair sets or truncated output. Cross-check every witness
against the distance matrix. Keep the original protein-only screen separate.

Use the observed structure as a control even if it flags. Treat these
counts as a test of simultaneous occupancy at fixed positions only.
Keep the original recovery definition, atom map and rank order unchanged.
Water movement, occupancy during binding and the energetic cost of
displacement remain unmeasured.

## Follow-up after inspecting the water screen

The authors describe weaker definition of the fluorophenyl density and
discuss an indirect G12 contact with Gln185 in [Figure 8 and the accompanying text](https://pmc.ncbi.nlm.nih.gov/articles/PMC8998611/).
The first pose displaced C16 most and placed F near H/556. Use the L7C
CCD bond table (entries 20–27) to define F and C13–C18 as one fragment.
Report its fixed-frame RMSD, the RMSD of the other 18 heavy atoms and
the fragment's share of total squared displacement for every pose.
Check the weighted sum against the original metric. Retain the 25-atom
criterion for recovery. Also read deposited occupancy and B factors for
the three waters and ligand atoms to describe the observed model.
These are exploratory summaries. They supply neither a density refit
nor experimental evidence for water retention.
