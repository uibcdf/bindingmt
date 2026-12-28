# 7U2Z · four paired searches on 27 December 2026

[BindingMT #100](https://git.uibcdf.org/MolI/bindingmt/issues/100) ·
[Registered comparison](../openplbind_7u2z_shell_2026-12-27/paired.md) ·
[Receptor preparation](../openplbind_7u2z_shell_2026-12-27/README.md) ·
[Execution and readback](pairs.py) ·
[Follow-up on the eight first poses](../openplbind_7u2z_contacts_2026-12-27/README.md)

**All four seeds recovered the observed L7C pose with three fixed
waters. None recovered it with the dry receptor.** Each successful
search returned exactly one pose within 2 Å. It ranked first. Both
receptors used the same rigid ligand, Tyr216 state and box derived from
the known site. The [original dry pilot](../openplbind_7u2z_2026-12-26/README.md)
with seed 7126 remains separate.

## Registered outcomes

Recovery required at least one returned pose at or below 2 Å over 25
heavy atoms. MolSysMT computed symmetry-corrected positional RMSD
without fitting or imaging. The complete correspondence search allowed
one mapping. Every pose preserved C6 R. In each search the closest pose
ranked first, so the first and minimum RMSDs coincide. The pairs column
counts the 45 observed direct protein–ligand atom pairs retained by
that first pose at 4 Å. Waters are outside both contact axes.

| Seed | Order | Dry poses | Dry RMSD (Å) | Dry pairs | Three-water poses | Three-water RMSD (Å) | Three-water pairs |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 7127 | Dry first | 5 | 2.2004 | 20 | 4 | 0.4125 | 36 |
| 7128 | Waters first | 5 | 2.2059 | 20 | 5 | 0.4082 | 36 |
| 7129 | Dry first | 3 | 2.2225 | 21 | 3 | 0.4065 | 36 |
| 7130 | Waters first | 5 | 2.2132 | 20 | 4 | 0.4129 | 36 |

The four complete pairs gave **three waters only 4, dry only 0, both
0, neither 0**. The same counts hold for first-pose recovery. Of the
34 poses in native order, 4/16 with waters and 0/18 dry qualified.
The first dry poses made 49–50 direct pairs in total, compared with 41
with waters. The higher dry count therefore concealed poorer agreement
with the observed contacts.

These are technical repeats on one reference-derived system. Both
the observed oxygen positions and the bound ligand geometry were
available in advance. This result measures sensitivity to the combined
three-water input. It cannot identify the contribution of each water,
establish occupancy or exchange, select a hydrogen orientation, settle
the experimental Tyr216 state or support affinity or general performance
claims. Keep preparation defaults unchanged. BindingMT will compare
the first-pose fluorophenyl displacements and individual recovered
contacts with the [pilot analysis](../openplbind_7u2z_review_2026-12-27/README.md)
using saved results before selecting a separate validation case.

## Execution record

The producer used BindingMT `b8eb9fe551b651f70da1383e8ed44fc726e6bb1f`
plus [pairs.py](pairs.py), MolSysMT `942c8483c`, PyUnitWizard `e26492d6`,
Pint, nm and ps in `MolI_dev@3.14` (Python 3.14.10). Use
`study/environment.json` for the editable source identities and
`study/search/requests.json` for the Vina 1.2.7 extension and mapped
Boost hashes. The registration SHA-256 is
`36e68a850e9087bbffad344adf7c0a75e25a8e376083da8f215ff0f600e6354c`.

Before sampling, all eight public requests passed an echo with the
unchanged ligand, placeholder scores and zero measured displacement.
Independent readback matched all eight. The echo performed zero searches.
The execution checked `before.sha256` before and after the eight real
calls to `bmt.dock`. Each used one CPU, exhaustiveness 2, up to five
poses within 3 kcal/mol and the original grid settings. The rotated
diagnostic and even-voxel export option stayed outside this test.

On Ixtlilton the searches ran serially in 49.61 s on CPU 13, nice 10,
without GPU access. The cgroup limit was 12 GiB with swap disabled.
Available memory stayed above 41 GiB at the search samples against a
16 GiB reserve. The peak reported by systemd was 626.7 MiB. All eight
requests completed once. The saved `run.json` identifies the commands,
reused controls, guard and per-stage resource logs.

A separate process loaded all 34 poses without importing Vina. It
verified the captured input bytes, protocol, states, box, native calls,
energies, ranks and JSON, then recomputed the measurements. The
`study/read-search.json` SHA-256 is
`4fee4c4eeb680dd5dc6e2a56a7e61b9940215acf65a57f531ee127d52425ef85`.
All 18 focused tests passed across the four 7U2Z test modules and the
reporting protocol. Local negative controls rejected changed seed, arm,
state identifiers, box and protocol, and refused an existing search
directory. No full suite or hosted workflow ran for this increment.

## Replay without docking

From the repository root in the editable environment, set `scratch` to
an empty owned directory and use the [local resource limits](../../../local_development_resources.md).
The three [shared directories](../../../shared_development_data.md)
remain under BindingMT custody for the contact review. Check each
manifest before using its contents. Both replay reports must match
the originals byte for byte. No Vina overlay is needed.

```bash
set -eu
test -d "${scratch:?Set scratch to an empty owned directory}"
testcase="$PWD/devguide/validation/data/openplbind_7u2z_pairs_2026-12-27"
data=/fast_data_2/MolI/bindingmt/local_data
controls="$data/candidate-controls-3611a93c-20261226"
shell="$data/openplbind-7u2z-shell-20261227"
pairs="$data/openplbind-7u2z-pairs-20261227"
verify_inputs() (
    cd "$1"
    echo "$2  SHA256SUMS" | sha256sum -c -
    sha256sum --quiet -c SHA256SUMS
)
verify_inputs "$controls" b720d05716633c9993198aa3f3df6d056380ecc6d41756f695445c350d77d852
verify_inputs "$shell" 1ea541ecac583da0629f816d55449cd51d21768e61ba86fc37e7c02b29602745
verify_inputs "$pairs" bce915be3f25b9f9d2645e1bd5cd57b44bea81f6cdc694b182ce72f43d14258e
echo "3b25fb37cc8e8da0175671f8bfea11ea34aa7427f2e5201843d71e4ede371007  $testcase/pairs.py" | sha256sum -c -
cd "$scratch"
python -I -B "$controls/reopen.py" inputs
mkdir replay
cp -R "$pairs/study/echo" "$pairs/study/search" "$pairs/study/environment.json" replay/
for phase in read-echo read-search; do
    python -I -B "$testcase/pairs.py" "$phase" "$data" inputs replay
    cmp "replay/$phase.json" "$pairs/study/$phase.json"
done
```
