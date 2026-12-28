# 7QC5 · two sites with two AQI orientations each

[BindingMT #100](https://git.uibcdf.org/MolI/bindingmt/issues/100) ·
[November receipt](../openplbind_case_receiving_2026-11-26.json) ·
[Measurement and reader](reference.py) · 27 December 2026

[Cookbook example](../../../../examples/binding_cases/README.md#7qc5) ·
[Provider confirmation](#provider-confirmation)

**Keep C and I as alternative reference orientations of the indexed
site.** Test a given placement separately against each. The second
site, D and J, provides a different local environment. Keep it outside
the indexed result. Do not put both orientations of a site into a
single occupied model or count them as independent trials.

The [7QC5 structure](https://www.rcsb.org/structure/7QC5) contains
wild-type transthyretin with M-23 (AQI). [Figure 8 and its discussion](https://pmc.ncbi.nlm.nih.gov/articles/PMC9661476/)
describe two binding sites and equivalent orientations related by
180° rotation. The measured overlap and exchange of atom identities
below establish how to apply that interpretation to the local axes.

## From deposited atoms to assembly 1

OpenPLBind v2 selected author A, label C, residue 201, with a burial
tie. We verified this against the original [structure index and source
audit](../../../pending_proposals/qualify_openplbind_references.md#three-case-environment-and-contact-receiving).
The mmCIF contains 2,135 atom observations in model 1. MolSysMT loaded
2,070 atoms, one frame and six chains. The 65 two-label protein atoms
have one primary position each. A separate 42 ligand atoms each have
a single location label.

| Site | Author / label | AQI atom site IDs | Altloc | Occupancy per atom | Output chain and group, op 1 | Output chain and group, op 2 |
| --- | --- | --- | --- | ---: | --- | --- |
| Indexed | A / C | 1858–1878 | A | 0.500 | C, 232 | I, 702 |
| Control | B / D | 1879–1899 | B | 0.428 | D, 233 | J, 703 |

The altloc letters belong to different source chains. Each source
occurrence gives **two** orientations through assembly operations.
The occupancy is the deposited observation for each atom. These
numbers do not establish a probability for a docking pose or a
joint distribution of ligand and side-chain states.

The script matches the two transforms in MolSysMT's
`make_bioassembly(..., return_report=True)` to the original generator
and operator rows. Operation 1 is identity. Operation 2 rotates 180°
about z and translates 43.818 Å along y. The chain sets are A–F and
G–L in output order. The atom map links the original row ID, source
atom, operator and output atom. All 4,140 output indices occur once.
All occupancies matched the source rows through that map, including
the non-unit values. This receives [MolSysMT #667](https://git.uibcdf.org/MolI/molsysmt/issues/667)
on this case. We retained the original mmCIF.

## Spatial separation

Distances are in Å in the deposited frame, without fitting or PBC.
Centers use equal atom weights. MolSysMT evaluated each pair of
placements over 21 × 21 heavy atoms, with no bonded exclusions.
Flags count pairs whose van der Waals radius sum exceeds the separation
by at least 0.4 Å with the provider's comparison tolerance.

| Positions | Minimum distance | Center distance | Flags | Same-name positional RMSD |
| --- | ---: | ---: | ---: | ---: |
| C, I | 0.282673 | 0.821411 | 125 | 3.565140 |
| D, J | 0.299036 | 1.009105 | 117 | 3.640370 |
| C, D and I, J | 7.701197 | 18.786522 | 0 | Different sites |
| C, J and D, I | 7.632636 | 18.806424 | 0 | Different sites |

The closest pair within either site is C15–C15. Across sites it is
O01–O01. A future 2 Å comparison restricted to identical atom names
and just one placement would miss the other observed orientation.
Record both distances and identify the matched reference. A future
chemical symmetry calculation would require an admitted ligand graph.

## Contact evidence

`calculate_interface_contacts` used structure and chemical state 0
with no missing-bond inference, added H or interparticipant link.
The axes contain 3,584 protein atoms or 472 water oxygens against
one 21-atom AQI placement at 4 Å. All other AQI copies stay outside
the two participants. Each row has two Interface records, a protein
ContactFootprint and its candidate BindingSite.

| Placement | Protein chains and pair counts | Protein residues | Protein atoms | Water oxygens | Water pairs |
| --- | --- | ---: | ---: | ---: | ---: |
| C | A 37, G 22 | 15 | 30 | 4 | 10 |
| I | A 22, G 37 | 15 | 30 | 4 | 10 |
| D | B 35, H 20 | 15 | 31 | 8 | 15 |
| J | B 20, H 35 | 15 | 31 | 8 | 15 |

Restricting C to identity reproduces every November count for nine
residues on A and waters E 312 and 360. The other half contributes
six more residues and waters K 312 and 360. Exchanging both endpoints
through the operation map reproduces the exact atom pairs for each
mate, including waters. A water contact establishes proximity only.

## Protein alternatives

We used maximum occupancy for each source site. For Ser117 and
Thr119 this chooses B on both protein chains. We then selected A at
either residue or both on fresh asymmetric-unit copies, retaining
the same choices on symmetry mates. All 26 selected protein atom
IDs, occupancies and coordinates were checked against their assigned
rows. Every other source ID stayed fixed. Each placement retained the
same 15 contacting protein residues across all four choices.

| Ser117 / Thr119 | C or I pairs | Gained / lost vs BB | D or J pairs | Gained / lost vs BB |
| --- | ---: | ---: | ---: | ---: |
| B / B | 59 | 0 / 0 | 55 | 0 / 0 |
| A / B | 59 | 4 / 4 | 61 | 6 / 0 |
| B / A | 62 | 4 / 1 | 58 | 6 / 3 |
| A / A | 62 | 8 / 5 | 64 | 12 / 3 |

At the indexed site the Ser117 change alone replaces four atom
pairs while preserving the total. Use the saved identities in
`records.json`. These controls measure sensitivity to coordinate
choices. They do not assign a preferred joint conformation or
measure affinity.

## Order of operations

**Resolve alternate observations before building an assembly.**
On MolSysMT `942c8483`, resolving the only AQI label A after
assembly moves the generated chain I back onto the original chain C.
The unfitted displacement is 3.565140 Å on I and zero on C.
With maximum occupancy, resolving before versus after assembly
differs by 35.849535 and 36.365389 Å on the 32 and 33 alternate
protein atoms of G and H. The identity copies agree.

[MolSysMT #800](https://git.uibcdf.org/MolI/molsysmt/issues/800) owns the coordinate
frame of alternate records. BindingMT only analyzes primary coordinates
after assembly. To reassess a provider correction run `reproduce.py`
with the pinned `7QC5.cif` in the current directory, then
`evidence/alternate_checked.py 7QC5.cif`. Require agreement for
identity and transformed copies with all supported choices before
accepting post-assembly resolution. No local transformation was added.

## Provider confirmation

On 27 December BindingMT received and confirmed
[the MolSysMT fix](https://git.uibcdf.org/MolI/molsysmt/commit/b003b8a3fbe3b3ee0881f94d4a059e4092dcc3e8)
in [MolSysMT #800](https://git.uibcdf.org/MolI/molsysmt/issues/800).
The original reproducer returned **0 Å** for all 21 AQI atoms on
each of C and I. With the 107 source sites and 214 assembly sites,
choosing maximum occupancy, A or B (on sites carrying both labels)
gave a maximum absolute coordinate difference of **0 Å** over all
4,140 atoms between the two orders. The four placements and all
Ser117/Thr119 controls reproduced the original summary byte for byte.
This confirms the corrected provider on 7QC5. Continue to select on
the source when using the older editable revision `942c8483`.

The consumer check used a temporary package export on Python 3.14.10.
Its build stamp was absent (`0+unknown`). We verified the import path
and reused the editable native extension with SHA-256
`baf0ea84c0e5bfd9974f9edac54e307962b8772d3ea42e3f3e37270422c096ce`.
The Rust sources and Cargo files had no changes between these revisions.
The editable installation and original receipts were unchanged.

To repeat, use a separate empty `scratch` under the same local controls
and verify both manifests as in the [7LA9 offline replay](../openplbind_7la9_2026-12-27/README.md#replay-offline).
Keep its `data` (7LA9) and `prior` (7QC5) variables for this block.
Run from the BindingMT repository with the commit available in
the sibling MolSysMT repository. See `$data/evidence/control.log`
for the original consumer output.

```bash
set -eu
root="$PWD"
fix=b003b8a3fbe3b3ee0881f94d4a059e4092dcc3e8
mkdir "$scratch/fixed"
git -C ../molsysmt archive "$fix" molsysmt > "$scratch/package.tar"
tar -xf "$scratch/package.tar" -C "$scratch/fixed"
cp -L ../molsysmt/molsysmt/_rust.abi3.so "$scratch/fixed/molsysmt/"
cp "$prior/7QC5.cif" "$scratch/"
(
    cd "$scratch"
    python -I -B "$data/confirm.py" fixed "$prior" \
        "$root/devguide/validation/data/openplbind_7qc5_2026-12-27/reference.py"
)
```

## Replay offline

Use an empty owned `scratch` under the [local limits](../../../local_development_resources.md)
in `MolI_dev@3.14`. Run from the repository root. The first read
reopens 16 public records without rebuilding. The second run rebuilds
all four source variants and checks the same summary. New record IDs
differ. The last command repeats capture under Pint with nm or pm and
ps in the local editable environment.

```bash
set -eu
test -d "${scratch:?Set scratch to an empty owned directory}"
data=/fast_data_2/MolI/bindingmt/local_data/openplbind-7qc5-20261227
script="$PWD/devguide/validation/data/openplbind_7qc5_2026-12-27/reference.py"
(
    cd "$data"
    echo 'c35decfec98c50efaf29ca8ecab236de09d022e97536a9bda00a3e7293ba9d41  SHA256SUMS' | sha256sum -c -
    sha256sum --quiet -c SHA256SUMS
)
echo "4170f614c679ec79e4840f7fd34e152e2a3b56b669cbed8986fdf7305abd22c1  $script" | sha256sum -c -
python -I -B "$script" read "$data" "$data/records.json" \
    --digest a850a23c330b02b6eacaed2531672eb8d1d9c0a434faaae6acc22b5287ad2c30 > "$scratch/read.json"
cmp "$scratch/read.json" "$data/summary.json"
python -I -B "$script" capture "$data" "$scratch/records.json" > "$scratch/new.json"
cmp "$scratch/read.json" "$scratch/new.json"
python -I -B "$data/policies.py" "$script" "$data" "$data/summary.json"
```

The summary SHA-256 is `3302f3166b4682d9779fa9032f128d8967d7e266ed86cf48935f58c9f30edccb`.
The [shared directory](../../../shared_development_data.md) retains
the input and prior inventory, full maps, paired atom indices, run
commands, native identities, controls and monitor samples. Early
probes rejected a uniform A request on a B-only ligand and stopped
on a list mistaken for an array. Both are retained separately.

The final run used BindingMT `f0e1a257841b1e6d03a27a11e650b4460ec79941`
plus the script above, MolSysMT `942c8483`, PyUnitWizard `e26492d6`
and Python 3.14.10. Capture, separate read and both unit policies
took 20.55 s on Ixtlilton, CPU 13, nice 10 with a 12 GiB ceiling,
16 GiB reserve and no GPU. BindingMT retains the evidence through
the next provider review. The [regression tests](../../../../devtools/tests/test_7qc5_reference.py)
check changed sources, missing and duplicate copies and matching
counts with wrong atom pairs. The 437 focused tests passed with
the verified [optional test inputs](../../../pending_proposals/export_binding_site_ensembles.md#exact-coordinate-readback-on-27-december)
in scratch. No preparation, docking, full suite, installation or
hosted workflow ran. The next reference question is the bivalent
7LA9 environment under [the same issue](../../../pending_proposals/qualify_openplbind_references.md#acceptance-and-next-action).
