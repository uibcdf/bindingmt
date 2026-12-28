# Which 7U2Z contacts return with three fixed waters?

[BindingMT #100](https://git.uibcdf.org/MolI/bindingmt/issues/100) ·
[Registered observations](../openplbind_7u2z_pairs_2026-12-27/README.md) ·
[Original dry pilot](../openplbind_7u2z_review_2026-12-27/README.md) ·
[Pair identities](contacts.py) · [Distance check](distances.py) · 27 December 2026

**Every first pose with waters retains the same 36 of 45 observed
protein–L7C atom pairs at 4 Å.** The dry poses retain 20 or 21.
Nineteen pairs return in all four comparisons. Four disappear in
all four. The largest positional change is in the fluorophenyl
group. Eight of the 19 returning pairs involve its carbon atoms.

## Rank one in the deposited frame

We compared the two rank-one poses for each seed against the same
reference. Each RMSD cell gives dry / three-water values in Å. The
last four columns partition the 45 observed pairs for each seed.
A pair counts only when both original atom indices match.

| Seed | F and C13–C18 | Remaining 18 | Both | Waters only | Dry only | Neither |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 7127 | 3.681 / 0.412 | 1.207 / 0.413 | 16 | 20 | 4 | 5 |
| 7128 | 3.671 / 0.401 | 1.232 / 0.411 | 16 | 20 | 4 | 5 |
| 7129 | 3.712 / 0.397 | 1.225 / 0.410 | 17 | 19 | 4 | 5 |
| 7130 | 3.674 / 0.407 | 1.247 / 0.415 | 15 | 21 | 5 | 4 |

All 25 atoms were closer to their observed positions with waters in
each block. C16 displacement fell from 4.466–4.513 to 0.406–0.425 Å,
and F from 2.705–2.726 to 0.354–0.365 Å. The [pilot](../openplbind_7u2z_review_2026-12-27/README.md#position-and-shape)
showed the same localization of the dry error and documents the
weaker density for this group. Seed 7126 stays outside this comparison.

## Which pairs change?

Across all four blocks, 15 pairs occur in both conditions, 19 only
with waters, four only dry and four in neither. The other three vary
by seed in the dry condition. The eight consistently restored ring
pairs involve Ile62 O with C13 and C15, Gly63 CA with C14 and C15,
Asn64 N with C14 and C16, and Asn64 C and O each with C16. For
example Gly63 CA–C14 measures 3.439 Å in the reference, 7.644–7.701 Å
dry and 3.576–3.582 Å with waters. Eleven consistently restored pairs
involve other ligand atoms, including Ile62 O with C11 and C12.

The four consistent losses lie 0.028–0.166 Å beyond the cutoff with
waters. The three seed-dependent pairs straddle the cutoff in the dry
runs. Distances in Å show why a binary change can mean very little
motion. The final column gives dry / three-water counts out of four.

| Protein atom | L7C | Observed | Dry range | Three-water range | Counts |
| --- | --- | ---: | ---: | ---: | ---: |
| Tyr134 C | N | 3.969 | 3.856–3.903 | 4.028–4.031 | 4 / 0 |
| Arg141 NE | O1 | 3.739 | 3.176–3.210 | 4.048–4.061 | 4 / 0 |
| Arg141 CZ | O1 | 3.689 | 3.414–3.474 | 4.155–4.166 | 4 / 0 |
| Leu188 CD1 | C3 | 3.918 | 3.795–3.834 | 4.086–4.103 | 4 / 0 |
| Ala83 CB | C3 | 3.708 | 3.991–4.085 | 3.562–3.582 | 1 / 4 |
| Tyr134 CZ | C7 | 3.714 | 3.992–4.063 | 4.009–4.015 | 1 / 0 |
| Val135 N | C | 3.606 | 3.919–4.015 | 3.711–3.716 | 3 / 4 |

The saved `7u2z.json` names all 45 pairs, their original indices and
the seeds retaining each pair. `7u2z-distances.json` uses the same
ordered index pairs. MolSysMT distances reproduce every membership
before rounding for 45 pairs in nine geometries including the reference.

## Water overlay and limits

The [receptor](../openplbind_7u2z_shell_2026-12-27/README.md) retained
H/501, H/556 and H/565 together. In a separate overlay of all 67
deposited H-chain water oxygens, every dry pose flagged the same
seven pairs at a van der Waals overlap of at least 0.4 Å. H/556
flagged C12, C13, C17 and F, and H/565 flagged C17, C18 and F. With
waters there were zero flags in each pose. The F–O distance to H/556
changed from 0.760–0.772 to 2.817–2.823 Å and that to H/565 from
1.807–1.827 to 2.735–2.747 Å.

These are technical repeats in one reference-derived box with rigid
L7C and fixed protein. They cannot assign the effect to one water,
establish occupancy, exchange, hydrogen orientation, mechanism or
affinity, or predict performance elsewhere. Keep the original recovery
criterion and preparation defaults. Next check the [7QC5 assembly and
ligand placements](../../../pending_proposals/qualify_openplbind_references.md#acceptance-and-next-action)
before considering it as another reference.

## Reproduce the measurements

The review reads all eight `DockingResult` records, checks their
digests, states, rank, seed and round trip, and verifies the reference
atom map. The direct axes contain 2,785 B-chain protein and 25 E-chain
ligand heavy atoms. There is one complete symmetry correspondence.
MolSysMT places the coordinates and computes unfitted positional RMSD,
distances, contacts and overlaps without PBC. Each whole-ligand RMSD
and direct pair set matches the earlier readback. No search, rescore,
hydrogen placement or Vina import is required.

From the repository root in `MolI_dev@3.14` use an empty owned
`scratch` under the [local limits](../../../local_development_resources.md).

```bash
set -eu
test -d "${scratch:?Set scratch to an empty owned directory}"
data=/fast_data_2/MolI/bindingmt/local_data
saved="$data/site-contact-reviews-20261227"
scripts="$PWD/devguide/validation/data/openplbind_7u2z_contacts_2026-12-27"
verify_inputs() (
    cd "$1"
    echo "$2  SHA256SUMS" | sha256sum -c -
    sha256sum --quiet -c SHA256SUMS
)
verify_inputs "$saved" 17ffb49bee7973f984ef3a3ed53b37c6fb5755b76fae89bd186590a6c6dad5a6
verify_inputs "$data/candidate-controls-3611a93c-20261226" b720d05716633c9993198aa3f3df6d056380ecc6d41756f695445c350d77d852
verify_inputs "$data/openplbind-7u2z-pairs-20261227" bce915be3f25b9f9d2645e1bd5cd57b44bea81f6cdc694b182ce72f43d14258e
echo "c6b236fac5a370d6910df612da5a811e39699d6a5fa31e261d5ac6f6598a8307  $scripts/contacts.py" | sha256sum -c -
echo "9ef0e1e7d57f264b263be0445ae80d9597a4ce079be76fc9fcffcb66e6f6a16c  $scripts/distances.py" | sha256sum -c -
python -I -B "$scripts/contacts.py" "$data" > "$scratch/7u2z.json"
cmp "$scratch/7u2z.json" "$saved/7u2z.json"
python -I -B "$scripts/distances.py" "$data" "$scratch/7u2z.json" > "$scratch/7u2z-distances.json"
cmp "$scratch/7u2z-distances.json" "$saved/7u2z-distances.json"
```

The two SHA-256 values, in order, are
`4553b6f0e0fcc2aefe8c66bfeff918724c0b62a92fde43edc985cfe7330ee95d` and
`d6ef4fd1a46286d335b448cbbe5c29157a3175c61eec67fd947196642bf5a245`.
The scripts ran against BindingMT `20b6f686` and `de4d6cd7`
respectively, both with runtime tree `6a210bc2`, Python 3.14.10,
MolSysMT `942c8483` and PyUnitWizard `e26492d6`. All reports match
byte for byte at six decimals under Pint with nm or pm and ps.
The [shared record](../../../shared_development_data.md) retains
full software identities, source hashes and resource samples in
`run.json` and `evidence/`. Measurements took 3.51 and 3.01 s
on CPU 13, nice 10, with a 12 GiB limit, 16 GiB reserve and no GPU.
BindingMT will review retention alongside the next reference.
No full suite, installed build or hosted workflow ran for this study.
