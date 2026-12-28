# 7U2Z paired sensitivity test · registered on 27 December 2026

[BindingMT #100](https://git.uibcdf.org/MolI/bindingmt/issues/100) ·
[Preparation and orientation checks](README.md)

**Status.** BindingMT has registered the design. No search under this
design has run. The [pilot](../openplbind_7u2z_2026-12-26/README.md#one-admitted-search)
and [exploratory review](../openplbind_7u2z_review_2026-12-27/README.md)
motivated it. Seed 7126 and those five saved poses stay outside this
comparison. The question is whether fixing the three observed waters
changes L7C recovery in this one reference-derived, rigid system.

## Fixed inputs

Use the verified [local receipts](README.md#repeat-locally). Refuse any mismatch.

| Input | SHA-256 |
| --- | --- |
| Dry receptor | `275b8920023a157430c7bafaa8465ad3973b4f66592bbec7203147370e65c7db` |
| Three fixed waters, original local placement | `24328ca02d62b2ed25b05dd7bcf15fe5c33d8ebc3e0d0c3db3e3f363cf5aa448` |
| Rigid L7C | `fe0db4da7b479c9a663d57a88c1b923dde94b59b9fb2bf431b476e886599ff04` |
| Original plan for common settings | `73de2fee58bde2d50c7ce51256e13e0b1f4d6302e96391231b75e51f510a847f` |

Use the same deposited Tyr216 state, protein, ligand identity, charges
and atom map in every block. The second receptor adds all three waters.
Exclude the rotated diagnostic. The known-site box uses the observed
ligand bounds plus 8 Å per side. Rebuild it with the original
`registration` in [redock.py](../openplbind_7u2z_2026-12-26/redock.py).
Keep the original BindingMT map settings for docking. The even-voxel
option used to write diagnostic grids does not apply.

## Execution and readback

Use the BindingMT public docking route and the same verified Vina 1.2.7
runtime throughout. Scoring `vina`, one CPU, exhaustiveness 2, at most
five returned poses, 3 kcal/mol window, rigid receptor and ligand,
input capture enabled. Only receptor identity changes within a pair.
Use four fresh seeds and alternate order to balance the first run.

| Seed | First | Second |
| ---: | --- | --- |
| 7127 | Dry | Three waters |
| 7128 | Three waters | Dry |
| 7129 | Dry | Three waters |
| 7130 | Three waters | Dry |

Run serially. Keep each attempt, including empty returns, failed
requests and resource interruptions. Stop on a failed preflight,
inconsistent receipt or resource interruption. Do not replace a seed
or silently repeat a search. Record incomplete blocks separately.

Before searching, test both requests with a local echo and a detached
JSON readback, including receptor state IDs `7U2Z-dry-receptor` and
`7U2Z-three-waters`. Pin the execution script, environment, native
libraries, original declarations and this registration. Check the
captured input bytes, box, protocol, rank history, C6 R, correspondence,
and 45 observed contact pairs. Compare serialized JSON values across
the round trip to accommodate the [pilot’s tuple conversion](../openplbind_7u2z_2026-12-26/README.md#saved-result-replay).

## Outcomes

Primary outcome per seed and arm is any returned pose at or below
2 Å symmetry-corrected positional RMSD over the original 25 heavy atoms
without superposition or imaging. Count an empty completed return as
no recovery. A failed run has no outcome. Report each pair and counts
of dry only, three waters only, both and neither among complete blocks.

Also report first-pose recovery, first and minimum RMSD, best rank,
and retained direct protein–ligand atom pairs within 4 Å. Preserve all
returned poses and their original order. Compare exact original protein
contacts on their mapped axis. Waters never enter the protein contact
denominator. No fragment reweighting, post hoc ranking, seed extension
or affinity interpretation. Four pairs on one known site support only
a descriptive sensitivity check. The fixed-water treatment leaves
occupancy, exchange, orientation and the experimental Tyr216 state open.
