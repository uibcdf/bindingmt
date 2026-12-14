---
summary: Test interface motion and mechanical response on 1TCD, S100A6 and MalK with explicit signed coordinates.
issue: https://git.uibcdf.org/MolI/bindingmt/issues/102
status: partial
opened: 2026-12-12
closed:
verification: measured
area: [interoperability, scientific-validation]
guard: devguide/validation/data/template_complex_tims_2026-12-11/check_mechanics.py
normative:
blocked_by: []
supersedes: []
---

# Mechanical sensitivity of a defined interface motion

## Question fixed before calculation

[BindingMT #102](https://git.uibcdf.org/MolI/bindingmt/issues/102)
starts from the [archived 1TCD dimer](../checkpoints/2026-12-11_interface_ensemble.md).
Use the 116 original interchain group pairs at 5 Å without H, in structure 1.
Keep these pairs even when a new conformation loses contacts.
Define Q as the arithmetic mean of their Cα–Cα distances.
An increase means opening on this coordinate. A decrease means closing.
This definition is deliberately local to this interface and this reference.
An ANM coefficient sign, buried area or Sc cannot substitute for Q.

## Design

- Use the complete dimer, one Cα node per residue, one state, no PBC.
  Compare 12 and 15 Å cutoffs with unit springs. Require six rigid modes,
  a connected network and a positive spectral window. Compare the first
  20, first 50 and all positive modes. Reject a split degenerate boundary.
- For each pair, push its endpoints directly apart with equal and opposite
  unit coefficients. Compute the first-order change in Q. Negative, zero
  and positive responses are all possible for a local load. Check reverse
  forces and reciprocity under the mean of the 116 pair loads.
- For each contacting group, report the mean signed response of its
  incident pairs and rank the root mean square of those responses.
  Use the same unweighted pairs at every setting. Compare ranks with
  contact count and individual reference burial at 960 points per sphere.
  Keep tied ranks, cancellations and changes of direction.
- For finite spring controls apply factors 0.5, 1 and 1.5 to just the
  incident reference pairs that are actual springs. Recompute response
  to the same distributed load. Use the full positive spectrum to
  interpret changes in compliance. A larger compliance means an easier
  displacement in this network under that load. A missing spring is
  ineligible. Removing every interchain spring is a rejection control.
- Reconstruct selected directions with signed nodal RMS amplitudes
  of −0.005, 0 and +0.005 nm by residue translation. Check Q, retained
  heavy-atom contacts, gains and B displacement after fitting A.
  Equal RMS proposals test direction separately from compliance.
  Include both the most negative and most positive signed local responses
  at 12 Å with all modes. These are exploratory examples selected on
  the same structure.
- Use MolSysMT for systems and maps, [ElastNetMT #10](https://git.uibcdf.org/MolI/elastnetmt/issues/10)
  for the network, response and reconstruction, and BindingMT for the
  paired measurements. Record actual method use through Ackredit.

## Scope

All quantities describing mechanical response use normalized model
coefficients. They carry no physical force or free-energy scale. BindingMT
owns this feasibility study. Experimental mutation data and a held-out
panel are separate requirements. Do not promote a mechanical rank to
an energetic hotspot or use it to select a sequence.

## External comparison fixed before reading affinity values

Reserve two further complexes as an exploratory retrospective panel.
Use the deposited A and B chains of [1A4Y](https://www.rcsb.org/structure/1A4Y)
and [1A22](https://www.rcsb.org/structure/1A22) and the shared
[SKEMPI 2.0](https://life.bsc.es/pid/skempi2/database/index) snapshot.
The structures and counts of database rows were inspected for availability.
No panel value is used for method selection. 1A22 is an engineered G120R
construct. Report it separately, without assuming that the assay background
matches every deposited residue. Neither case certifies assay comparability.

Keep direct single changes to alanine with unambiguous reported affinities,
stated temperature, exact PDB chain, author number and original residue
identity, and a measured reference contact. Count excluded records by reason.
Keep replicate observations and compare the median derived ΔΔG per site to
the predeclared RMS rank. Larger positive ΔΔG indicates weaker binding in
the measured comparison. Report Spearman correlations separately per structure
with all windows, contact count and reference burial. Retain disagreements
as well as agreements. Use the same contact and network settings as 1TCD.
This panel compares the unmodified network signature only. There is no
model for the chemical consequences of a mutation or training on this panel.

## First observations on December 12

The [measurement record](../checkpoints/2026-12-12_interface_mechanics.md)
covers both networks, 284 changes of spring constants, four reconstructed
series and a two-complex retrospective comparison. No contact had a
negative full-spectrum response at 12 Å. We retained the smallest positive
response for the planned lower extreme. Its sign changed at 15 Å.
Two follow-up diagnostics address the aggregate effect of the number of
springs and the heterogeneity between studies. Neither changes the
original site score or membership.

The contact count outperformed the RMS score in all six settings on each
complex by Spearman correlation with measured binding changes. Keep the
ranking experimental. BindingMT owns the next control on a different
dimer with an independently observed motion. A larger panel matched to
the assay construct would be needed to revisit the energetic question.
This study supplies no public predictor, sequence selection or Praxis rule.

## Second dimer, design fixed on December 14 before measuring motion

Use biological assembly 1 of human S100A6 in [1K9P](https://www.rcsb.org/structure/1K9P)
as the calcium-free reference. Compare with [1K96](https://www.rcsb.org/structure/1K96)
as the primary calcium-bound observation and [1K9K](https://www.rcsb.org/structure/1K9K)
as a second calcium-bound observation. All three are from
[Otterbein et al.](https://doi.org/10.1016/S0969-2126(02)00740-2).
Entry choice and axis feasibility were checked before measuring any
motion. These are independent of the elastic model but share a study.

- Preserve source chains A and A-2 for 1K9P and 1K96, A and B for 1K9K.
  Require matching amino acids and unique heavy atom names at author
  positions 2 through 90 per copy. Use MolSysMT's default conformers.
  Keep both fixed and exchanged copy assignments. Fit all 178 Cα atoms
  jointly to 1K9P. Retain both partner RMSDs after single-partner fits.
- Define Q as in 1TCD over the fixed 1K9P contact set at 5 Å without
  hydrogen, ions or water. Increasing Q means opening. Recompute Q
  on sets from 4.5 and 5.5 Å as sensitivity controls. Compare exact
  changes with the tangent along the fitted displacement. Keep losses
  and gains separately. Compare the spread between the two bound
  structures on that same reference axis.
- Before scoring either endpoint, solve the 1K9P Cα network with the
  1TCD loads, cutoffs and mode windows. Measure signed cosine between
  observed displacement and response to the outward gradient. Include
  the gradient itself as a baseline. Also compare the pair responses
  with observed distance changes and report the fraction of squared
  displacement spanned by the same modes. Keep all six settings.
- Report whether the tangent recovers the sign of each endpoint,
  whether both observations agree across cutoffs and mappings, and
  whether a single outward load describes the motion. Keep numerical
  zeros within 10⁻¹² distinct from experimental uncertainty. The
  network has no model of calcium forces. A change in Q cannot alone
  establish the direction of a calcium-driven transition.

## Second dimer outcome

The [S100A6 replay](../checkpoints/2026-12-14_s100a6_motion.md) preserves
two experimental observations and both copy assignments. ΔQ increased
in both structures across the three contact definitions. The tangent
along the observed displacement recovered the sign and underestimated
the change. Both bound displacements had cosine 0.967 with one another.
The largest cosine for the single outward network response was 0.359.
Retain the coordinate, contact identities and sensitivity controls.
A contracting experimental example is the next challenge. BindingMT
keeps this profile experimental and Praxis retains interpretation.

## MalK contraction control, design fixed on December 14

Use the isolated MalK dimers of [Chen et al.](https://doi.org/10.1016/j.molcel.2003.08.004).
Freeze [1Q1E](https://www.rcsb.org/structure/1Q1E) assembly 1 as open input,
[1Q12](https://www.rcsb.org/structure/1Q12) assembly 1 as the primary closed
comparison and [1Q1B](https://www.rcsb.org/structure/1Q1B) assembly 1 as
the semi-open comparison. Include assembly 2 for each comparison as a
within-entry control. The structures establish state labels independently
of our measurements. They do not form a measured time series.

- Source availability and identities were checked before measuring.
  Require identical author positions 4–370 and heavy atom names per
  copy. Use protein only, preserving both chain assignments. Fit all
  734 Cα atoms jointly to the open input and keep the two partner fits.
- Keep the S100A6 definition of Q over the original heavy-atom contacts
  within 5 Å. Include 4.5 and 5.5 Å sensitivity sets. Decrease means
  contraction. Record the exact change, its tangent along the fitted
  displacement, retained, lost and new contacts, and how many reference
  pairs connect the nucleotide-binding domains.
- A contact already present in an open dimer need not span the closing
  region. Independently measure D between the two unweighted Cα centroids
  of the nucleotide-binding domains. Use the observed portion of
  [positions 1–235](https://pmc.ncbi.nlm.nih.gov/articles/PMC1312379/).
  Expect D to decrease from open to semi-open to closed. Test whether Q
  has that same order. Preserve a disagreement even if D contracts.
- Solve the open dimer alone with 12 and 15 Å unit-spring networks and
  the first 20, first 50 and all positive modes. Retain the outward
  contact response as in S100A6. For the known closure direction compare
  two **inward** loads, the negative gradients of Q and D. Compare each
  normalized direction to the observed displacement by signed cosine,
  including each raw load as a baseline and the full subspace projection
  as an upper bound. The gradients use only the open input. Test whether
  the domain load improves on the contact load in every matched cell.
  No choice by observed score, fitted forces, mutation or energy claim.
  Treat 10⁻¹² as numerical zero.

## MalK outcome and scope

The [complete paired test](../checkpoints/2026-12-14_malk_motion.md) found
the predeclared contraction of the domains. In every comparison the mean
distance over the original contacts increased. The domain load had higher
directional agreement in all 48 matched settings, including both copy
assignments. The score relies on prior knowledge of the moving domains.

Keep Q as a measurement of the pairs it actually covers. An opening or
closing claim must identify the coordinate and its reference population.
BindingMT leaves the mechanical score experimental. Before any public
extension, the next consumer task is to review the MalK result alongside
the S100A6 and 1TCD records in Praxis and decide which measured fields are
needed. No transition or affinity predictor is qualified.
