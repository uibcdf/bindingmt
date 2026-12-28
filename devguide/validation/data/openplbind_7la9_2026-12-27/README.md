# 7LA9 · one XR7 site across two BRD4 chains

[BindingMT #100](https://git.uibcdf.org/MolI/bindingmt/issues/100) ·
[Cookbook](../../../../examples/binding_cases/README.md#7la9) ·
[Example](../../../../examples/binding_cases/7la9.py) ·
[Measurement and reader](reference.py) · 27 December 2026

[Follow-up on XR7 chemistry and incomplete residues](../openplbind_chemical_references_2026-12-27/README.md)
identifies eight aromaticity disagreements and checks both protein chains.

**Use both C and E to describe the observed site.** One XR7 touches
60 protein atoms across 26 residues in assembly 3. Keeping only chain C
would lose 53 of 115 protein–ligand pairs. Preserve the solvent
observations separately. This reference supports comparison of an
observed interface. Receptor preparation and redocking remain open.

## Which ligand and which assembly?

[PDB 7LA9](https://www.rcsb.org/structure/7LA9) contains the first
bromodomain of human BRD4 with the bivalent inhibitor NC-III-49-1
(XR7). The [primary study](https://doi.org/10.1021/acs.jmedchem.2c00453)
and [assay record](../../../pending_proposals/qualify_openplbind_references.md#assay-provenance-receipt)
provide the experimental context. The contact analysis uses coordinates alone.

- The [November inventory](../openplbind_case_receiving_2026-11-26.json)
  records three occurrences of XR7, label chains G, O and R. The
  OpenPLBind v2 index chose **author C, label R, residue 201** in a
  burial tie. This is group 641 on the original zero-based axis.
  We measured only that occurrence. All 61 atoms are heavy, occupancy
  1.00, with no alternate positions.
- MolSysMT built assembly 3 from frame 0 of the 5,836-atom original
  using the identity operation on C, E, R, S, T, U, V, W, CA, DA, JA
  and LA. The assembly has 1,920 atoms. The reported correspondence
  maps source atom 5462 to assembly atom 1767, the first atom of XR7.
  Even with an identity transform the two index spaces differ.
- The reader checks the original inventory and reopens the public
  records. Measurement verifies all 1,920 original atom assignments,
  IDs, names, chain and group labels, occupancies and coordinates.
  `records.json` stores the original identity at each assembly index
  under `atoms`. The interface and footprint indices refer to the
  assembly. Coordinates stay in the original mmCIF.

## Direct contacts

BindingMT used MolSysMT's Cartesian contacts and distances at **4 Å**
in the deposited frame, chemical state 0, without periodic images, fits,
added hydrogens or inferred missing bonds. Each partner uses the same
61 XR7 atoms. The dense budget equals the product of the two selection
sizes for each call, at most 107,787 candidate pairs.

| Partner | Atoms tested | Atom pairs | Groups touching XR7 | Distinct XR7 atoms |
| --- | ---: | ---: | ---: | ---: |
| Protein C | 878 | 62 | 14 | 29 |
| Protein E | 889 | 53 | 12 | 25 |
| Both chains | 1,767 | 115 | 26 | 48 |
| All waters | 73 | 14 | 9 | 9 |
| All four EDO molecules | 16 | 8 | 1 | 6 |
| All ions | 3 | 0 | 0 | 0 |

The dimer pairs equal the disjoint union of the two individual
protein pair sets. Six ligand atoms contact **both** chains, C14,
C15, C40, C41, C42 and C44. Hence 29 + 25 − 6 = 48 distinct XR7 atoms.
C contributes 31 protein atoms and E contributes 29. Each chain
contacts Trp81, Pro82, Phe83, Gln85, Pro86, Val87, Asp88, Lys91,
Leu92, Leu94, Asn140 and Ile146. Only C also contacts Cys136 and
Met149. Each of the 36 contacting groups, including solvent, retains
its identity and pair count from the full asymmetric unit.

The joint `BindingInterface` gives a protein `ContactFootprint`.
The derived `BindingSite` names the assembly and states the proposed
use of the region. Chain-specific interfaces remain available to check
which half of the reference a future placement contacts.

## Water and ethylene glycol

A seventh interface compares the **complete** contacting solvent
molecules with both protein chains. It includes the nine water oxygens
and all four atoms of EDO, even the carbon outside the XR7 contact list.
There are 62 solvent–protein atom pairs. Each row below gives the
shortest recorded distances within 4 Å in each direction. The two
minima can involve different EDO atoms. The other protein chain lies
outside this cutoff for each row.

| Solvent label and author number | To XR7 (Å) | Protein chain | To protein (Å) |
| --- | ---: | --- | ---: |
| JA HOH 301 | 3.080185 | C | 2.502117 |
| JA HOH 306 | 3.716874 | C | 2.646060 |
| JA HOH 309 | 3.820310 | C | 2.701034 |
| JA HOH 312 | 2.720100 | C | 2.820490 |
| JA HOH 318 | 3.511111 | C | 2.833439 |
| LA HOH 301 | 3.754682 | E | 2.543502 |
| LA HOH 302 | 2.853598 | E | 2.579005 |
| LA HOH 303 | 3.817511 | E | 2.633345 |
| LA HOH 308 | 3.859917 | E | 2.782628 |
| CA EDO 201 | 2.951731 | E | 3.393489 |

EDO has author chain E, label CA and source group 652. Its author
number matches XR7's. The two waters numbered 301 also have different
labels. Always retain the chain and component identity. The distances
establish proximity only. Hydrogen bonding, solvent displacement and
effects on affinity have not been evaluated. Keep all ten observations
available for comparison, outside the 60-atom protein site. Before a
search, check whether a single mapped XR7 chemical state and both
protein chains can be prepared with their relevant atoms preserved.
Decide explicitly which solvent condition to test.

The [28 December follow-up](../openplbind_7la9_solvent_2026-12-28/README.md)
requires the same solvent oxygen near N or O atoms on both partners.
The [worked example](../../../../examples/binding_cases/solvent.md) compares
the Tyr97 neighbors in all three author dimers.

## Replay offline

Use `MolI_dev@3.14` and an empty owned `scratch` under the
[local limits](../../../local_development_resources.md) from the
repository root. The [shared data](../../../shared_development_data.md)
include the 1,142,604-byte 7LA9 mmCIF with SHA-256
`859e94a303797cd166d2ddcd0cb7f3778ce1f0e958f0c0916f8191a1c0659954`.
The pinned 7QC5 directory already holds the November inventory of
all three structures. The first command after verification reopens
seven interfaces, one footprint and one site without reading a molecule.
The next rebuilds the assembly and recomputes the observations.
Compare summaries because new records have new IDs.

```bash
set -eu
test -d "${scratch:?Set scratch to an empty owned directory}"
base=/fast_data_2/MolI/bindingmt/local_data
data="$base/openplbind-7la9-20261227"
prior="$base/openplbind-7qc5-20261227"
script="$PWD/devguide/validation/data/openplbind_7la9_2026-12-27/reference.py"
recipe="$PWD/examples/binding_cases/7la9.py"
verify_inputs() (
    cd "$1"
    echo "$2  SHA256SUMS" | sha256sum -c -
    sha256sum --quiet -c SHA256SUMS
)
verify_inputs "$data" 0c2e93994a6ac2a979065d3167b8e29e3385a68ae05736521fb0b45a58e77887
verify_inputs "$prior" c35decfec98c50efaf29ca8ecab236de09d022e97536a9bda00a3e7293ba9d41
echo "545547cb75428a77081e78e777308ee24e52a891e8e1f5714151b4640a4b1f5c  $script" | sha256sum -c -
echo "70624ee3e507e2f4ae12c7b7a4b75c62004148ea804c1103a968b75c4cc65253  $recipe" | sha256sum -c -
python -I -B "$script" read "$prior/previous.json" "$data/records.json" \
    --digest 3121e125362644d8390815bb829a9dec03a5f50a2863218f1e4e248bb6317104 > "$scratch/read.json"
cmp "$data/summary.json" "$scratch/read.json"
python -I -B "$script" capture "$prior/previous.json" "$scratch/records.json" \
    --cif "$data/7LA9.cif" > "$scratch/new.json"
cmp "$scratch/read.json" "$scratch/new.json"
```

## Evidence and limits

The summary SHA-256 is `9dbc88c1b6bc00c1a7ff0f8c6c735f81d46ff1ee633faaf8ca8201ed838b260b`.
Pint with nm or pm and ps reproduced it byte for byte at six decimal
places. BindingMT `3d927742bc0b4830472646b2f1a3c26307162967` plus the
two scripts above, MolSysMT `942c8483`, PyUnitWizard `e26492d6` and
Python 3.14.10 produced the records. `run.json` and
`evidence/review.log` identify the original revisions, native
extension and checks. `run.sh` includes the separate unit comparisons.
The early inventory probe indexed an absent alternate-location
attribute. The corrected probe retained the absence and the original
failed attempt is preserved. No resource interruption occurred.

On Ixtlilton, capture, readback and unit checks took 9.52 s on CPU 13
with nice 10, a 12 GiB limit, 16 GiB reserve and no GPU. The four
cookbook examples matched expected output. All 447 focused tests
passed with [optional inputs in scratch](../../../pending_proposals/export_binding_site_ensembles.md#exact-coordinate-readback-on-27-december).
[New controls](../../../../devtools/tests/test_7la9_reference.py) cover
wrong inputs, changed contact identities, incomplete or repeated pairs
and solvent membership. BindingMT retains this directory through the
next reference or preparation review. It also holds the separate
[7QC5 provider confirmation](../openplbind_7qc5_2026-12-27/README.md#provider-confirmation).
No new docking, installation, full suite or remote CI ran for these cases.
