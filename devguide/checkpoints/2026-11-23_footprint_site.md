# Footprint-to-BindingSite validation resumed — 2026-11-23

The maintainer resumed development in `MolI_dev@3.14` through Forgejo. This
completes the pending local checks for the experimental
`ContactFootprint.to_binding_site` workflow. The [20 November checkpoint](2026-11-20_pause.md)
and its dated observations remain available. The [feature contract](../binding_site_footprint_interpretation.md)
defines the accepted behavior. The BindingSite and BindingInterface plans still
have independent owner-input and adoption work.

| Check | Result |
| --- | --- |
| Native contact-to-site control with direct and remapped indices, Pint pm/fs | 4 passed. |
| Native selection, region, application, geometry and walkthrough selection, with pm/fs as the default policy | 447 passed. Four previously observed shape-assignment deprecation warnings from Pint with NumPy 2.5 remain. Some individual cases exercise their own explicit unit contexts. |
| Officially staged SDK support, Pint nm/ps and Pint pm/fs | 63 passed per policy. Both attempts verified the staged support, retired its resources and removed its import entries. |
| Cold reading of six original emitted Site 0.5 records | 18 reads passed across Pint nm/ps, Pint pm/fs and unyt pm/fs. Optional owner imports, asset access and molecular operations were blocked. The original footprint provenance and the final inspection counts survived reading and copying. |
| Public example | Both literal Python blocks passed under both policies. The original contact observation and the saved and reopened hypothesis agreed. Four snippet executions in total. |

The [evidence manifest](../validation/data/footprint_site_2026-11-23/manifest.json)
contains the exact before-and-after source/input comparison identity, selected
tests, launchers and results. These runs used BindingMT
`ae509a6fbcf74ec5e2fecd27ba40b2d695909e84` and MolSysMT
`be9aadc06bdb6e5ad2da3dcf35736a24d6ac0b44`. MolSysMT's tracked Rust tree
`298cdaead60a5710551d575cb0e30eb04317b319` matches the earlier receiving,
and the bound operations passed the representative direct/remapped control
on the current mapped native binary
`baf0ea84c0e5bfd9974f9edac54e307962b8772d3ea42e3f3e37270422c096ce`.
The comparison identifies source and loaded bytes independently. Mapping the
binary and passing these controls do not establish its build provenance.
PyUnitWizard's runtime tree also matches the earlier receiving. The SDK source
is `95f693be10c9205ab9b912cb53453710a207bf45`. The earlier 347/347/447
counts and their original binary retain their historical scope.

The base interpreter had Pint 0.26.2 and NumPy 2.5.5 but lacked the optional
unyt backend. The original attempt stopped before collecting tests. The
accepted runs used a task-local import directory assembled offline from cached
Conda-forge unyt 3.2.0, SymPy 1.14.0 and mpmath 1.4.1 packages. The archive
retains both the package hashes and verified installed-file hashes. The SDK
launcher initially stopped on a relative path to the historical snapshot
helper. The new attempt corrects that path in a copy, and both setup failures
retain their original logs and exit codes. The underlying development
environment and dependency declarations are unchanged.

Execution was sequential on CPU 6 at nice 10 with one native thread. The
launcher monitored a 13 GiB available-memory reserve and a 512 MiB process
group RSS limit. The longest selection took 53.8 s including preflight and
postchecks and peaked at about 407 MiB sampled group RSS. All attempts ended
with no live owned child processes. Raw logs and the temporary quantity
backend are in `.molsyssuite/footprint-site-resume-20261123/`, for review on
2026-11-30. The review date is a custody checkpoint. These are bounded
development-source results. Hosted CI, installed-package and public delivery
have separate evidence requirements.

Next, check which finite TopoMT, PharmacophoreMT or PeptideMT case is ready
in the current Forgejo workflow. The local issue inventories still list the
original TopoMT #199, PharmacophoreMT #226 and PeptideMT #60 references among
the historical records awaiting recovery. Use the exact provider inputs and
agreement for the first available case. Their admission criteria are in the
[Site owner-input ledger](../binding_site_owner_receiving.md) and
[Interface P receiving contract](../binding_interface_peptide_receiving.md).
The historical pause receipts, inaccessible issue references and original
scientific producers keep their original identities.
