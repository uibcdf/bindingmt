---
summary: Test signed mechanical response of the mapped 1TCD interface under local network perturbations.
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
