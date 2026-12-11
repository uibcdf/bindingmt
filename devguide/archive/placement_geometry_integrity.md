---
summary: Reject nonfinite placement coordinates and inconsistent invariant group order.
issue: https://git.uibcdf.org/MolI/bindingmt/issues/111
status: resolved
opened: 2026-12-11
closed: 2026-12-11
severity: high
verification: measured
area: [complex-prediction, interoperability]
guard: tests/test_template_complex.py::test_nonfinite_placement_coordinates
normative:
blocked_by: []
supersedes: []
---

# Geometry admission in rigid placement

The 5a45c9a9 audit reproduced a placed model with a nonfinite CB and an
SVD exception with a nonfinite N. Reversing only the provider's fitted group
pairs also escaped the invariant comparison. Both policies now query every
moving atom and selected template anchors in nm and validate fitted and merged
coordinates. Missing or nonfinite positions return no candidate. The failure
code names the partner, template, fitted or merged coordinates. A template
side chain outside the fit does not contribute coordinates. Strict report
0.1 and invariant 0.2 retain their valid results and ordinary exception route.

The invariant fit also checks exact ordered equality of reported atom and
group pairs with the request and projected query group pairs. The
`test_invariant_rejections_preserve_evidence` controls exercise both mismatches.
Thirty placement and comparison tests passed against MolSysMT fd8c83ba,
including input preservation. Replaying the [six assignments](../checkpoints/2026-12-11_praxis_interfaces.md)
after the correction preserved the contacts, projections and partner RMSDs.
Scientific selection remains with Praxis.
