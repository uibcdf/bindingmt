# 7LA9 · solvent oxygens next to both XR7 and BRD4

28 December 2026 · [BindingMT #100](https://git.uibcdf.org/MolI/bindingmt/issues/100)
· [Cookbook](../../../../examples/binding_cases/solvent.md)
· [Original dimer](../openplbind_7la9_2026-12-27/README.md)
· [Separate Leu164 models](../openplbind_7la9_leu164_2026-12-27/README.md)

**Three of the ten solvent molecules meet the primary 3.5 Å
criterion.** Two of the waters lie close to Tyr97 and XR7 even at
3 Å. The same arrangement occurs on all six chains in the three
author dimers of [7LA9](https://www.rcsb.org/structure/7LA9).
These observations come from one crystal. They do not determine
water orientation, hydrogen bonding or a preferred docking model.

## Indexed dimer

Use the original 1,920 atoms of assembly 3, frame 0, reference
structure state 0. Keep XR7 on label chain R, protein chains C and E,
and all observed solvent in the deposited Cartesian frame. There is
no alignment, periodic imaging, chemical assignment or addition of
atoms. The neutral ligand and the derived receptor copies from earlier
studies are separate. [solvent.py](solvent.py) verifies all original
atom correspondences and the previously recorded solvent contacts.
The [initial selection](../openplbind_7la9_2026-12-27/README.md#water-and-ethylene-glycol)
contains nine waters and one ethylene glycol (EDO). Its 13 atoms
include two distinct EDO oxygens, giving 11 oxygen positions.

For each distance, ask whether the **same solvent oxygen** is within
the cutoff of at least one protein N or O and at least one XR7 N
or O. Both distances must pass. These element selections make no
donor or acceptor assignments. The [prescription](https://git.uibcdf.org/MolI/bindingmt/issues/100)
set 3.5 Å as the primary cutoff before measurement. Each cutoff
is inclusive. Membership comes from MolSysMT at full precision
through `bindingmt.calculate_interface_contacts`. Counts below refer
to the original ten groups. All qualifying groups are waters.

| Cutoff (Å) | Protein pairs | XR7 pairs | Shared oxygen positions by label chain and water number | Groups |
| ---: | ---: | ---: | --- | ---: |
| 3.0 | 11 | 2 | JA 312, LA 302 | 2/10 |
| 3.2 | 11 | 3 | JA 301, JA 312, LA 302 | 3/10 |
| 3.5 | 12 | 3 | JA 301, JA 312, LA 302 | 3/10 |
| 4.0 | 23 | 5 | JA 301, JA 312, LA 301, LA 302 | 4/10 |

The coverage check includes all 73 water and eight EDO oxygens in
the assembly against 598 protein and 15 XR7 N or O atoms. The two
dense budgets are 48,438 and 1,215 pairs per cutoff. The four
protein counts on this larger selection are 63, 89, 121 and 188.
The XR7 counts are unchanged. No additional solvent group met both
criteria. Restricting back to the ten groups reproduces the matching
subset of the original 14 water–XR7, eight EDO–XR7 and 62
protein–solvent pairs by atom identity and distance within 10⁻⁹ Å.
The site check uses all 1,767 observed protein and 61 XR7 atoms.
All 115 protein–XR7 pairs and the 60-atom protein footprint agree.

## Direct site and solvent neighbors

We checked the following distinctions after the primary result.
At 3.5 Å there are four protein neighbors of the three shared waters.
The two Tyr97 residues never contact XR7 directly at 4 Å. The
backbone N of Cys136 on C is outside the direct footprint even
though the residue contributes another atom. Keep solvent and
the direct protein site as separate observations.

| Water | XR7 oxygen (Å) | Protein atom (Å) | Direct protein coverage at 4 Å |
| --- | --- | --- | --- |
| JA 301 | O01 (3.080185) | C Pro86 O (2.502117) | Same atom |
| JA 312 | O02 (2.720100) | C Tyr97 OH (2.820490) | Outside contacting residues |
| JA 312 | O02 (2.720100) | C Cys136 N (3.250919) | Same residue only |
| LA 302 | O08 (2.853598) | E Tyr97 OH (2.579005) | Outside contacting residues |

The E Cys136 N–LA 302 distance of 3.500823 Å exceeds 3.5 Å.
JA 301 and LA 301 have different source group indices (768 and
867). JA 306, JA 309, JA 318, LA 303 and LA 308 have no qualifying
XR7 N or O neighbor through 4 Å.

EDO CA 201 has an all-heavy minimum of 2.951731 Å from O1 to XR7
C17 and 3.393489 Å from O2 to E Met149 CE. Both partners are carbon.
O1 approaches XR7 O04 at 3.787740 Å. Neither EDO oxygen has a
protein N or O neighbor within 4 Å. The less restrictive group
comparison therefore gives the same counts here. The [tests](../../../../devtools/tests/test_7la9_solvent.py)
include an example where combining different oxygens would change
the answer.

## Tyr97 across the three dimers

This follow-up was registered after seeing the two Tyr97 neighbors.
[tyr97.py](tyr97.py) uses MolSysMT to build all three assemblies,
verify source labels and coordinates under the identity operation and
check every water oxygen against Tyr97 OH and the deposited XR7
oxygen names O02 and O08. Each dimer has two Tyr97 residues with
24 atoms in total and one 61-atom XR7. The selected atoms have
unit occupancy. No alternate positions were reported. Both contacts
must use one water. No chain order or ligand symmetry assignment
determines the match.

| Dimer | Waters screened | Tyr97 chain | Water | XR7 label and atom | Tyr97 OH–water (Å) | Water–XR7 (Å) |
| ---: | ---: | --- | --- | --- | ---: | ---: |
| 1 | 114 | A | HA 303 | G O02 | 2.544193 | 2.849650 |
| 1 | 114 | D | KA 305 | G O08 | 2.568094 | 2.806904 |
| 2 | 81 | B | IA 316 | O O08 | 2.724115 | 2.723376 |
| 2 | 81 | F | MA 301 | O O02 | 2.453242 | 2.688601 |
| 3 | 73 | C | JA 312 | R O02 | 2.820490 | 2.720100 |
| 3 | 73 | E | LA 302 | R O08 | 2.579005 | 2.853598 |

All 268 waters were considered once per distance comparison.
There was exactly one matching water per chain at 3.0 Å.
The 3.5 Å control gave the same six triples. The three direct
4 Å Tyr97–XR7 screens (1,464 candidate pairs per dimer) all
returned zero pairs. Assembly 3 repeats the indexed observation
and contributes no additional independent evidence. The local
oxygen names refer to the deposited file only.

**Next decision.** Keep JA 312 and LA 302 as a paired condition to
investigate, with JA 301 as a separate sensitivity observation.
Before a retention decision, use MolSysMT to compare the water
positions after fitting equivalent protein atoms across the six
chains. Keep XR7, waters and Tyr97 out of the fit. No common-frame
agreement has yet been measured. MolSysMT's `get_water_bridges`
requires explicit water hydrogens and attributed hydrogen bonds.
Only oxygen coordinates are observed for these waters. Receptor
[capping chemistry](https://git.uibcdf.org/MolI/molsysmt/issues/655)
also remains open.

## Replay offline

The [cookbook](../../../../examples/binding_cases/solvent.md) reads both summaries in Git.
[solvent.json](solvent.json) stores the 11 oxygen indices and both
neighbor tables. Each `pair_rows` entry indexes its own role's
4 Å table. Within that table, pair indices refer to assembly 3
and `atoms` gives each original source index. [tyr97.json](tyr97.json)
has one atom table per assembly. Its triples are ordered Tyr OH,
water O, XR7 O. The distance columns follow the two adjacent pairs.
Always check the quantity field and unit. Distance summaries in Å
are rounded to six decimals after the comparison.

For fresh measurements on Ixtlilton use the [verified data](../../../shared_development_data.md),
[local limits](../../../local_development_resources.md) and `MolI_dev@3.14`
from the BindingMT root. Supply `scratch` as a new owned directory.
The last check reopens the saved and freshly calculated interfaces,
comparing all calculation fields except producer metadata and the
generated analysis ID. Keep actual producer identities in each record.

```bash
set -euo pipefail
test -d "${scratch:?Use an empty owned directory}"
data=/fast_data_2/MolI/bindingmt/local_data
input="$data/openplbind-7la9-20261227"
saved="$data/openplbind-7la9-solvent-20261228"
scripts="$PWD/devguide/validation/data/openplbind_7la9_solvent_2026-12-28"
verify_files() (
    cd "$1"
    echo "$2  SHA256SUMS" | sha256sum -c -
    sha256sum --quiet -c SHA256SUMS
)
verify_files "$input" 0c2e93994a6ac2a979065d3167b8e29e3385a68ae05736521fb0b45a58e77887
verify_files "$saved" 61240fbd524276226519e05a1da0b688d2af4c3800c24fb898ea5fffe6334c71
python -I -B - "$saved" <<'PY'
from hashlib import sha256
import json, sys
from pathlib import Path
producer = json.loads((Path(sys.argv[1]) / "manifest.json").read_text())["producer"]
for filename, digest in producer["scripts"].items():
    assert sha256(Path(filename).read_bytes()).hexdigest() == digest, filename
PY
python -I -B "$scripts/solvent.py" "$input" "$scratch/primary"
cmp "$scratch/primary/solvent.json" "$scripts/solvent.json"
python -I -B "$scripts/tyr97.py" "$input/7LA9.cif" "$scratch/dimers"
cmp "$scratch/dimers/tyr97.json" "$scripts/tyr97.json"
python -I -B "$saved/readback.py" "$saved" "$scratch/primary/interfaces.json" "$scratch/dimers/interfaces.json"
```

## Provenance and limits

BindingMT `f9d3d4734f018fd31917fb3f2a1c705f399b86d2` plus the recorded
scripts used the original local MolSysMT checkout
`942c8483cfcd63ad5dc864c6caf76323359f27c1` and PyUnitWizard
`e26492d6eace02d64307b99e214d533be41fffe6`. Use source revisions
and tree hashes in the logs because the editable version strings
predate these checkouts. Python 3.14.10, NumPy 2.5.5, Pint 0.25.3
and mmCIF 1.1.1 were active. The two measured JSON summaries were
byte-identical under nm and pm policies with ps. All 24 interface
calculations matched a second readback on the nm baseline.

| Result | SHA-256 |
| --- | --- |
| `solvent.json` | `5b323e1dad57f13d687b160bd9639a08f86a04582940533c8606e0e5fe903fa0` |
| `tyr97.json` | `93333fa67b8a4d5da1902080e2fe353d1715ed74cf6290372a497017df0f70e4` |

BindingMT keeps `openplbind-7la9-solvent-20261228/` through the
next solvent decision. `solvent-interfaces.json` stores nine
records. `tyr97-interfaces.json` holds five more per assembly.
`manifest.json` identifies the producers and inputs, `run.json`
records jobs and resources and `evidence/` preserves diagnostics,
the pre-follow-up comparison and Pytest Receptor receipts. All
original screen rows matched the enriched report. The ten jobs ran
serially on CPU 13 at nice 10 with a 12 GiB ceiling, 16 GiB reserve
and no GPU. The two final measurements took 4.01 s apiece. No
resource interruption occurred. All 514 focused tests and four
example cells passed. No installation change, full suite, remote
CI, docking or affinity calculation ran.
