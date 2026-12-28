# 1SUX · two site definitions for one BTS occurrence

[BindingMT #118](https://git.uibcdf.org/MolI/bindingmt/issues/118) ·
[Resource decisions](../../../archive/compare_reported_binding_sites.md) ·
[Follow-up with the published criteria](../site_1sux_rules_2026-12-27/README.md) ·
[Local comparison](compare.py) · 27 December 2026

## Protein contacts

The two annotations agree on A Arg71 and B Tyr102. ROAD and PDBe also
include A Phe75. Its closest heavy atom is **3.976 Å** from BTS in
the local model. Both tested distance cutoffs recover all three groups.
This comparison cannot explain why Q-BioLiP omits A Phe75.

| Author residue | MolSys group | ROAD | Q-BioLiP | PDBe | Minimum (Å) | Pairs ≤ 4 Å | Pairs ≤ 4.5 Å |
| --- | ---: | --- | --- | --- | ---: | ---: | ---: |
| A Arg71 | 69 | Listed | Listed | Listed | 3.351174 | 9 | 12 |
| A Phe75 | 73 | Listed | Unlisted | Listed | 3.975552 | 1 | 7 |
| B Tyr102 | 350 | Listed | Listed | Listed | 3.127479 | 9 | 11 |

Each list has complete coverage on this import. The ROAD projection
has 3/3 groups and 34 atoms. Q-BioLiP has 2/2 groups and 23 atoms.
A control deliberately withheld the group correspondence for A Phe75.
It retained two matched contacts and one unmapped address. The partial
comparison leaves additional local membership undecided. A separate
test distinguishes a mapped noncontact from this omission. Four
other tests refuse a different ligand, chain, residue or insertion code.

## Water contacts

PDBe bm8 lists B 590 and B 642 separately. Both appear in the
water-only distance calculation. The 4 Å cutoff also includes B 647
at 3.992527 Å. The 4.5 Å calculation adds A 553, B 603, B 640 and B 644.
The two calculations return 6 and 17 atom pairs across 3 and 7 waters.
An oxygen within the radius establishes proximity only. Keep PDBe's
interaction assignments intact and waters outside protein coverage.

## Scope and inputs

Use Sabueso's [original source review](https://git.uibcdf.org/MolI/sabueso/src/commit/e231ccb692345e7d15353dd78cbb96bbc30480e1/devguide/pending_proposals/ligand_source_review.md)
and verified `comparison.json`. The records are ROAD `1SUX_B401BTS`,
Q-BioLiP `BL554375` (assembly `1sux_1`, BS06) and PDBe `bm8`.
Sabueso retains source provenance and response digests. BTS is author
B 401, label asym J in the source review. The local legacy PDB supplies
author addresses only. Its REMARK 350 describes biomolecule 1 as the
dimer formed by identity on A and B. We used those stored coordinates
directly, model index 0 and its chemical state 0. Exact equivalence of
the source assemblies and their contact definitions remains unverified.

The [MolSysMT PDB](https://git.uibcdf.org/MolI/molsysmt/src/commit/942c8483cfcd63ad5dc864c6caf76323359f27c1/molsysmt/data/pdb/1sux.pdb)
has SHA-256 `f974f24b2a9212239266c7d6e55b65f7f7e9bb2f18f90e4057392df1007a8ac3`.
Import omitted missing-bond inference. Every supplied atom is heavy.
The sole 17-atom BTS group is 507. Each cutoff compares it separately
with 3,818 amino-acid atoms across both chains and 374 water oxygens.
Seven sulfate groups stay outside the comparison. No interparticipant
bond was declared. `calculate_interface_contacts` used Cartesian
distances without PBC, fitting, hydrogen addition or preparation.

The source declarations, their explicit native group declarations,
resolved regions and four interfaces each reopen through BindingMT.
The script checks this fixed correspondence against MolSysMT group
labels. The outer comparison and the deliberate omission are local
analysis. Preserve the verified bundle for replay. Its SHA-256 covers
the caller's label table as well as the individual records.

## Replay and remeasure

Run from the repository root in `MolI_dev@3.14` with an empty owned
`scratch` and the [local resource limits](../../../local_development_resources.md).
`read` compares saved records without opening the PDB. `capture` measures
the PDB again. Fresh record IDs differ. Both summaries must match.

```bash
set -eu
test -d "${scratch:?Set scratch to an empty owned directory}"
case_dir="$PWD/devguide/validation/data/site_1sux_2026-12-27"
data=/fast_data_2/MolI
source_dir="$data/sabueso/local_data/validation/road-1sux-2026-12-14"
saved="$data/bindingmt/local_data/site-1sux-20261227"
verify_inputs() (
    cd "$1"
    echo "$2  SHA256SUMS" | sha256sum -c -
    sha256sum --quiet -c SHA256SUMS
)
verify_inputs "$source_dir" a295520ad42541fd998b82b0d404169d9759e933f9dff24fff5e1c758ee3d487
verify_inputs "$saved" 662ba33f5093befa74bbc9cb6db4f070962469f4ac73c83a603b82598083579b
ref="$source_dir/comparison.json"
cd "$scratch"
python -I -B "$case_dir/compare.py" read "$ref" "$saved/records.json" > read.json
cmp read.json "$saved/summary.json"
python -I -B "$case_dir/compare.py" capture "$ref" new.json > measured.json
cmp measured.json read.json
```

BindingMT `41857c75ada5a2b4ad937f3b8d780cc0fd2c062d` plus the script
`5bbd101f0e97254fe5ab6a895d4ff099556d0c7b9bc41f046dee12c805df5441`
used Python 3.14.10, MolSysMT `942c8483`, PyUnitWizard `e26492d6`,
Pint, nm and ps. The original records SHA-256 is
`7ec5688d620204b5c48a4daccbd3d5e317c1c9dd5fb011d494c8efd51cf6c1b7`.
The report SHA-256 is
`85fb40d687570d87657c266c214dcb4806acad2e291439189b6a5e60fe049381`.
On Ixtlilton the final capture and detached replay took 5.01 s
on CPU 13 at nice 10 with a 12 GiB limit, a 16 GiB reserve and no GPU.

The [shared receipt](../../../shared_development_data.md) preserves
the initial list and import-path probe failures and the initial
reader's incorrect top-level source lookup. Reading `site.context`
recovered the first records. A new capture and independent reader
agreed byte for byte on the summary. The first focused test run
lacked optional `unyt` (94 passed, one failed). With the same
[verified scratch dependencies](../../../pending_proposals/export_binding_site_ensembles.md#exact-coordinate-readback-on-27-december),
all 95 comparison, BindingSite, interface contact and reporting
tests passed. No full suite, hosted workflow or screening ran.
BindingMT retains this bundle until the next source-definition review.
