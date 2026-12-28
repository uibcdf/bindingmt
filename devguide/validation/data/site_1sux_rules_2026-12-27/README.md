# Why the two BTS site lists differ on 1SUX

[BindingMT #118](https://git.uibcdf.org/MolI/bindingmt/issues/118) ·
[Source decisions](../../../archive/compare_reported_binding_sites.md) ·
[Original mapping and controls](../site_1sux_2026-12-27/README.md) ·
[Recalculation](rules.py) · 27 December 2026

**A Phe75 falls inside a 4 Å sphere and outside the radius limit for
its closest atom pair.** Its CE1 carbon and BTS C2 are 3.975552 Å
apart. The two carbon radii give a strict upper limit of 3.900000 Å.
The difference of 0.075552 Å is enough to recover the two published
lists on a single unchanged dimer.

## Rules, assembly and atoms

- [ROAD, Methods 4.1](https://pmc.ncbi.nlm.nih.gov/articles/PMC13749612/) takes the protein residues
  across all chains reached by ligand heavy atoms at 4.5 Å. Its
  three-residue minimum for retaining a site is met here. The distance
  to a functional site answers a different question.
- [Q-BioLiP, database construction](https://pmc.ncbi.nlm.nih.gov/articles/PMC11423850/) works on
  quaternary structures with receptor chains of at least 30 residues.
  Its closest protein–ligand pair for each residue must satisfy
  `d < r₁ + r₂ + 0.5 Å` using van der Waals radii. We applied this
  rule directly. No extra count of contacts was required.
- [PDB 1SUX](https://www.rcsb.org/structure/1SUX) reports a C2
  homodimer. The pinned PDB describes assembly 1 as identity on A
  and B. We used both chains as stored, frame and chemical state 0,
  BTS B 401 (group 507, source label J), with no fitting, imaging,
  inferred bonds or added H. Waters and sulfate are outside both
  protein lists. The original PDBe water comparison remains separate.

The [Sabueso source records](https://git.uibcdf.org/MolI/sabueso/src/commit/e231ccb692345e7d15353dd78cbb96bbc30480e1/devguide/pending_proposals/ligand_source_review.md)
identify ROAD `1SUX_B401BTS` and Q-BioLiP `BL554375`, `1sux_1`, BS06.
`rules.py` verifies their saved projections, all original 4.5 Å atom
pairs and the two participant axes before interpreting either rule.

## Results in Å

| Author residue | Closest protein–BTS pair | Distance | Limit from radii | Pairs ≤ 4.5 | Pairs below own limit |
| --- | --- | ---: | ---: | ---: | ---: |
| A Arg71 | NE–C6 | 3.351174 | 3.750 | 12 | 5 |
| A Phe75 | CE1–C2 | 3.975552 | 3.900 | 7 | 0 |
| B Tyr102 | OH–C1 | 3.127479 | 3.720 | 11 | 8 |

MolSysMT evaluated all 3,818 × 17 = 64,906 heavy-atom pairs.
`get_contacts` matched the 30 original pairs. `get_atomic_radius`
supplied C 1.70, N 1.55, O 1.52 and S 1.80 Å. Even the largest
possible limit is 4.10 Å. No other residue can qualify on these axes.

`get_steric_overlaps` reports the signed radius sum minus distance.
At a threshold of −0.5 Å, it supplies candidate pairs for the published
rule. Here a passing pair indicates proximity alone. The screen uses
an inclusive comparison. The [boundary tests](../../../../devtools/tests/test_binding_contact_reviews.py)
require complete witnesses and refuse an ambiguous equality within
the provider tolerance. No such case, exclusion or unassessed pair
occurred. Thirteen pairs passed. For each residue we also checked
the exact nearest pair from `get_minimum_distances`. On this structure
both tests give the same two residues. Selecting any passing pair
need not agree with testing the closest pair for other structures.

This reproduces the difference with the stated local radii. We have
no exact copy of the database builders' radius tables, preprocessing
or assembly transforms. The observation establishes sufficiency on
this input. It leaves the historical production path unverified.

## Independent file comparison

The MolSysMT PDB (`f974f24b…`) and the [AlloMT control](https://git.uibcdf.org/MolI/allomt/src/commit/4a0038de95325148aa266d69936d2a48e04b261e/devguide/validation/site_recovery_references_execution.json)
(`2c9eb1c4…`) differ as files. `compare_sources.py` pins both full
hashes. After the same MolSysMT import, `msm.compare` matched atom
indices, IDs, names and types, group indices, IDs and names, chain IDs
and coordinates. The unfitted RMSD over 4,244 atoms in 882 groups
was 0 Å. AlloMT owns its own site recovery analysis.

## Repeat locally

From the repository root use `MolI_dev@3.14`, an empty owned `scratch`
and the [local limits](../../../local_development_resources.md).
The last two commands also require AlloMT's shared 1SUX PDB.
The first comparison works independently of that file.

```bash
set -eu
test -d "${scratch:?Set scratch to an empty owned directory}"
root=/fast_data_2/MolI
data="$root/bindingmt/local_data"
saved="$data/site-contact-reviews-20261227"
source_dir="$root/sabueso/local_data/validation/road-1sux-2026-12-14"
previous="$data/site-1sux-20261227"
script="$PWD/devguide/validation/data/site_1sux_rules_2026-12-27/rules.py"
verify_inputs() (
    cd "$1"
    echo "$2  SHA256SUMS" | sha256sum -c -
    sha256sum --quiet -c SHA256SUMS
)
verify_inputs "$saved" 17ffb49bee7973f984ef3a3ed53b37c6fb5755b76fae89bd186590a6c6dad5a6
verify_inputs "$previous" 662ba33f5093befa74bbc9cb6db4f070962469f4ac73c83a603b82598083579b
verify_inputs "$source_dir" a295520ad42541fd998b82b0d404169d9759e933f9dff24fff5e1c758ee3d487
echo "6c8c6433ac53e3fba8cbe223af3ac3881e8391f76cc967de554e8c53c48da81e  $script" | sha256sum -c -
python -I -B "$script" "$previous" "$source_dir/comparison.json" > "$scratch/1sux.json"
cmp "$scratch/1sux.json" "$saved/1sux.json"
python -I -B "$saved/compare_sources.py" > "$scratch/compare.log"
cmp "$scratch/compare.log" "$saved/evidence/audit.log"
```

The output SHA-256 is `c806073372f69f7e53440e7c7661c9b587c08b7f8072f4f22e0d495ac0f01b0d`.
BindingMT `20b6f686491b0e50c3d2122f21dbcfd49316825e` plus the
script above used Python 3.14.10, MolSysMT `942c8483` and PyUnitWizard
`e26492d6`. The report took 3.01 s on CPU 13 at nice 10, 12 GiB
limit, 16 GiB reserve, GPU disabled. The separate file check took
2.51 s. Repeating the report with Pint and either nm or pm (ps for
time) gave identical bytes. The [shared record](../../../shared_development_data.md)
includes the source and native identities, commands, resource samples
and initial missing probe script followed by its successful run.
BindingMT retains it for the next independent site comparison. No
runtime API, full suite, installed build or hosted run was involved.
