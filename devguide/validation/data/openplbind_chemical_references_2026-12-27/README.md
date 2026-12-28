# OpenPLBind · chemical references for 7LA9 and 7U2Z

27 December 2026 · [BindingMT #100](https://git.uibcdf.org/MolI/bindingmt/issues/100)
· [Cookbook](../../../../examples/binding_cases/chemical_state.md)
· [Original 7LA9 observation](../openplbind_7la9_2026-12-27/README.md)
· [Paired 7U2Z study](../openplbind_7u2z_pairs_2026-12-27/README.md)

**Keep 7LA9 for contact comparison. Defer XR7 preparation.** The CCD
and deposited ligand agree on atom identities and connectivity. Eight
atom aromaticity declarations conflict with the canonical descriptor
interpretation. This affects atoms on both sides of the interface.
For L7C, a different issue has been resolved. The current MolSysMT route
reproduces all 39 previously measured positional RMSDs.

## XR7 chemical identity

[preflight.py](preflight.py) rebuilt assembly 3 and verified the original
1,920-atom correspondence before reading the site. The 61 heavy atoms
of XR7 201 on label R correspond by exact names and elements to the
[XR7 CCD](https://www.rcsb.org/ligand/XR7), revision 2022-01-07. The
source file has SHA-256 `5fe79981ba6e0d2c8c6607ff1ab057a21dfee96a258ae4901d58353201b564a1`.
The `ccd_tables` projection has 50 H stored as counts, 66 heavy bonds
and formal charge zero. The strict assessment found the same stored
relationships, with no external edges or bonds to add. The table omits
radical counts for all 61 atoms. Its assessment is `unassessed`.

The CACTVS 3.385 and OpenEye OEToolkits 2.0.7 canonical descriptors
each gave eight graph matches, zero compatible assignments and
`descriptor_chemistry_conflict`. Explicit H and stored H counts agreed.
Changing the order or number of ligand atoms was unnecessary. The
[MolSysMT #802 diagnostic](https://git.uibcdf.org/MolI/molsysmt/issues/802)
in [565e1b08](https://git.uibcdf.org/MolI/molsysmt/commit/565e1b08d0770f8f766c68dd5599190052f2c94b)
identifies `atom_is_aromatic` as the sole conflicting field. At each
row below the original CCD flag is N. RDKit perceives an aromatic atom
on both the sanitized CCD graph and the parsed descriptor. Every
mapping disagrees at every one of the eight rows. The report retained
all witnesses and preserved the refusal.

[aromaticity.py](aromaticity.py) joined those witnesses to the saved
interfaces using the CCD row, name, original atom and assembly atom.
The [result](aromaticity.json) gives the original indices and counts
at 4 Å. All indices are zero-based.

| CCD row | Atom | Assembly index | Pairs on C | Pairs on E | Water pairs |
| ---: | --- | ---: | ---: | ---: | ---: |
| 3 | C04 | 1770 | 1 | 0 | 0 |
| 10 | C11 | 1777 | 4 | 0 | 0 |
| 12 | C13 | 1779 | 2 | 0 | 1 |
| 26 | C27 | 1793 | 0 | 0 | 0 |
| 27 | C28 | 1794 | 0 | 3 | 1 |
| 29 | C30 | 1796 | 0 | 2 | 1 |
| 45 | N02 | 1812 | 3 | 0 | 0 |
| 46 | N03 | 1813 | 0 | 3 | 0 |

Seven atoms contribute **18 of the 115 protein pairs**. They also
contribute three water pairs and zero EDO or ion pairs. The contact
criterion uses distances alone. This count describes which atoms
participate in the observation. It cannot predict a score change.
Normalizing orders on declared aromatic bonds cannot resolve these
atom flags. No flags, charges or radical counts were overwritten.

## Protein completeness

MolSysMT compared both chains with their deposited 125-residue
sequences. Each has 105 observed residues (Thr60 to Leu164), with
44–59 and 165–168 absent and no internal sequence gap. All 40 missing
residues and the 11 missing side-chain atoms below agree with the
original model 1 mmCIF annotations. Of 210 observed residues, 207
passed the heavy-atom inventory, including all 26 in the contact site.

| Chain C residue | Missing atoms | Nearest observed atom to XR7 | Distance to XR7 (Å) | Distance to protein footprint (Å) |
| --- | --- | --- | ---: | ---: |
| Lys102 | CG, CD, CE, NZ | N | 11.903530 | 11.206795 |
| Lys112 | CG, CD, CE, NZ | CB | 15.202020 | 12.286144 |
| Leu164 | CG, CD1, CD2 | O | 25.073841 | 21.660106 |

MolSysMT computed each minimum separately on the available residue
atoms in frame 0 without imaging. The footprint comprises 60 protein
atoms. For Lys112 the nearest atom to the footprint is N. Missing
atoms have no measured positions. These distances cannot exclude
effects of a modelled side chain or a missing segment.

With missing-bond inference disabled the imported system had 1,683
stored relationships and neither peptide axis could establish termini.
MolSysMT found all 104 consecutive C–N candidates per chain, from
1.303890 to 1.355739 Å, within its effective 1.53 Å limit. The boundary
between groups 104 and 105 joins different chains and was excluded.
On a detached copy `infer_covalent_bonds` added exactly those 208
pairs, preserving atom identity and coordinates. Its connectivity
status remains partial. Only the inferred copy identifies two exposed
Leu164 ends with missing OXT. The deposited sequence continues at
Pro165. Modelled or capped ends require an explicit decision. We
added no terminal atoms and made no receptor preparation.

## L7C comparison

[l7c.py](l7c.py) received [MolSysMT #777](https://git.uibcdf.org/MolI/molsysmt/issues/777)
at [95e83a3a](https://git.uibcdf.org/MolI/molsysmt/commit/95e83a3a98ce3a858d89de9eba68b28bde08aaed).
The original [fixed ligand](../openplbind_7u2z_2026-12-26/README.md#chemical-correspondence)
has C6 R and 24 null labels. We reassessed and applied the canonical
CACTVS template to a copy through the checked atom-name correspondence.
The template, updated copy and H5MSM readback each gave C6 R and
24 explicit `unspecified` labels. After explicit normalization of
12 declared aromatic bonds on copies, the complete search yielded
only the identity across 25 heavy atoms. Original graph and
correspondence digests and the reference coordinates matched exactly.

The new route needs no intermediate conversion through `rdkit.Mol`.
The provider still uses RDKit for descriptor interpretation. We reopened
each `DockingResult`, matched rank and pose ID, checked the spatial C6
assignment and recalculated positional symmetry RMSD in the deposited
frame, without alignment or periodic imaging. All five pilot values
and all 34 values across eight paired searches matched exactly. With
the original 2 Å criterion the pilot recovered zero poses. None of
the four paired dry searches recovered the pose. All four with waters
did. These are checks on the same saved results. Keep the historical
[producer](../openplbind_7u2z_2026-12-26/redock.py) intact.

## Replay offline

From the BindingMT checkout, use `MolI_dev@3.14`, [local limits](../../../local_development_resources.md)
and an empty owned `scratch`. Verify the [shared inputs](../../../shared_development_data.md)
first. This block works on the original editable MolSysMT `942c8483`.
It reads the 7LA9 records and repeats the structural assessment.

```bash
set -eu
test -d "${scratch:?Set scratch to an empty owned directory}"
base=/fast_data_2/MolI/bindingmt/local_data
saved="$base/openplbind-chemical-references-20261227"
previous="$base/openplbind-7la9-20261227"
controls="$base/candidate-controls-3611a93c-20261226"
scripts="$PWD/devguide/validation/data/openplbind_chemical_references_2026-12-27"
verify_inputs() (
    cd "$1"
    echo "$2  SHA256SUMS" | sha256sum -c -
    sha256sum --quiet -c SHA256SUMS
)
verify_inputs "$saved" a45387ec935b57243ecd92ce8812614abe5666d092e1364dcfe5cf9bfdd0d5d9
verify_inputs "$previous" 0c2e93994a6ac2a979065d3167b8e29e3385a68ae05736521fb0b45a58e77887
echo "e921b9d83e8ca07323ec24681b69af70ccfbf5ac7d41155e60721968e9d481a7  $scripts/preflight.py" | sha256sum -c -
python -I -B "$scripts/preflight.py" "$previous" "$saved/XR7.cif" > "$scratch/7la9.json"
cmp "$scratch/7la9.json" "$saved/7la9.json"
```

The following block continues in the same shell. Use MolSysMT
`565e1b08` for both provider confirmations. The original review used
a disposable source export with the unchanged Linux native extension.
The sibling Git repository must have the named commit. The verified
`overlay.py` checks the native digest and the imported package path.
The earlier editable revision lacks the new diagnostic and stereo
handling. No installation or engine execution is involved.

```bash
verify_inputs "$controls" b720d05716633c9993198aa3f3df6d056380ecc6d41756f695445c350d77d852
verify_inputs "$base/candidate-results-3611a93c-20261226" 2a64294b9ecb23c2cb5c679fd82de426b4245738661b3f09548f2a3744ecd119
verify_inputs "$base/openplbind-7u2z-pairs-20261227" bce915be3f25b9f9d2645e1bd5cd57b44bea81f6cdc694b182ce72f43d14258e
python -I -B "$controls/reopen.py" "$scratch/inputs"
fix=565e1b08d0770f8f766c68dd5599190052f2c94b
mkdir "$scratch/provider"
git -C ../molsysmt archive "$fix" molsysmt > "$scratch/provider.tar"
tar -xf "$scratch/provider.tar" -C "$scratch/provider"
cp -L ../molsysmt/molsysmt/_rust.abi3.so "$scratch/provider/molsysmt/"
echo "258a45371b08667a4fdaef169abad8003ce1352738fec431fa5836e7cc777551  $scripts/aromaticity.py" | sha256sum -c -
echo "478dfa56e4a336a20c6e8a0be3b8d1049a288b98a305e758b2d8eb041dbb8a4a  $scripts/l7c.py" | sha256sum -c -
python -I -B "$saved/overlay.py" "$scratch/provider" \
    "$scripts/aromaticity.py" "$base" > "$scratch/aromaticity.json"
cmp "$scratch/aromaticity.json" "$scripts/aromaticity.json"
python -I -B "$saved/overlay.py" "$scratch/provider" \
    "$scripts/l7c.py" "$base" "$scratch/inputs" "$scratch/ligand.h5msm" > "$scratch/7u2z.json"
cmp "$scratch/7u2z.json" "$saved/7u2z.json"
```

## Provenance and limits

BindingMT `788cb4e219d217b587bff25307585eca875491ad` plus the linked
scripts, Python 3.14.10, PyUnitWizard `e26492d6`, mmCIF 1.1.1 and
RDKit 2026.09.2. The original editable and MolSysMT `5a481668`
gave identical 7LA9 reports. Pint with nm or pm and ps also matched.
`95e83a3a` and `5a481668` gave identical L7C results. The later
`565e1b08` export repeated both reports and added the separate
[contact attribution](aromaticity.json). All exports used the native
extension with SHA-256 `baf0ea84c0e5bfd9974f9edac54e307962b8772d3ea42e3f3e37270422c096ce`.
Their source exports carried no build stamp. There were no Rust or
Cargo source changes between the editable and tested revisions.

| Output | SHA-256 |
| --- | --- |
| `7la9.json` | `cb17cf9a3d827a07c59176f981a78233e9c145c4fcf78e86a04896521490d896` |
| `7u2z.json` | `8924a5f0611a727ed688ce7f8634b417c851d4b4950c2461abf24be2c8cf7603` |
| `aromaticity.json` | `2fb0c591a4d60396879073bbfa049ef05b4d19b70ba5c09bad9d2af01c96864e` |

The shared `run.json` and `evidence/` retain the initial measurements,
458 focused tests and earlier attempts. A report writer encountered
a NumPy array after the complete CCD input had been verified. Two
early checks stopped on repeated JSON decoding and an array of indices.
The successful run preserved those indices as lists. This follow-up
with the new provider used [three further diagnostic checks](../../../../devtools/tests/test_7la9_aromaticity.py)
alongside the [original controls](../../../../devtools/tests/test_7la9_chemistry.py), for
461 passing tests. On Ixtlilton the first XR7 review took 32.57 s,
the two L7C replays 23.05 s and the `565e1b08` comparison 27.56 s.
Each ran separately on CPU 13, nice 10, with a 12 GiB limit, 16 GiB
reserve and no GPU. There was no resource interruption. No new docking,
installation, full suite or hosted CI ran. BindingMT retains the
files through the next chemical-state review.

**Next decision.** Under [BindingMT #100](../../../pending_proposals/qualify_openplbind_references.md#acceptance-and-next-action),
assess whether a separately documented XR7 state can be justified
and mapped without changing the observation. Resolve the protein
boundaries separately before any receptor preparation.

[Follow-up on the neutral model and six boundary controls](../openplbind_xr7_model_2026-12-27/README.md)
preserves the original rejection and identifies the remaining local overlaps.
