---
summary: Sample bounded rigid poses while retaining the original protein interface.
issue: https://git.uibcdf.org/MolI/bindingmt/issues/113
status: resolved
opened: 2026-12-11
closed: 2026-12-11
verification: measured
area: [interoperability, scientific-validation, public-api]
guard: tests/test_rigid_body.py::test_rigid_replay_recovery_maps_and_independent_copies
normative:
blocked_by: []
supersedes: []
---

# Local rigid-body proposals for a placed protein pair

[BindingMT #113](https://git.uibcdf.org/MolI/bindingmt/issues/113) provides
the local orientation step for [Praxis #20](https://git.uibcdf.org/MolI/praxis/issues/20)
and [#19](https://git.uibcdf.org/MolI/praxis/issues/19). A side-chain search
preserves distances between fixed atoms. Moving the entire mobile copy can
change those distances while preserving its internal geometry.

## Contract 0.1

Use a native MolSys with one structure, one chemical state, two whole amino
acid chains in a common Cartesian image and no stored interchain bond.
The caller supplies the original indices, connectivity, units and permission.
The example uses pilot settings. They carry no general acceptance threshold.

```python
import bindingmt as bmt
import molsysmt as msm

pose = msm.h5msm.read("E0SA87_2JK2.h5msm")
result = bmt.sample_rigid_body_poses(
    pose, source_id="E0SA87-2JK2", fixed_chain_index=0, mobile_chain_index=1,
    max_translation="0.05 nm", max_rotation="2 degree",
    rotation_center="mobile_heavy_centroid", min_contact_retention=0.8,
    move_existing=True, cutoff="0.5 nm", overlap_threshold="0.04 nm",
    max_attempts=12, max_candidates=3, max_dense_pairs=5_000_000,
    return_report=True,
)
r = result["report"]
print(r["status"], r["stop_reason"], r["attempts"], r["search_size"])
for copy, row in zip(result["molecular_systems"], r["candidates"], strict=True):
    print(row["attempt"], row["retention"], row["contacts"]["n_overlaps"])
```

The six required keyword arguments identify the source and chain indices,
bound the translation and rotation, specify the center and set the minimum
retained fraction in (0, 1]. Supply a length vector of shape (3,) or the
unweighted mobile heavy-atom centroid. Angles accept degrees or radians up
to half a turn. The defaults shown above apply except for `move_existing`
(False, baseline only) and `max_dense_pairs` (65,536 heavy atom pairs per
measurement). With `return_report=False` the result is just the list of copies.

- The input is the unchanged baseline. `baseline` and each candidate's
  `contacts` carry MolSysMT steric settings, pair counts and signed maximum
  overlap in nm, plus sorted `group_pairs` when evaluated. The pairs run
  from fixed to mobile on the original group axis. A pair counts once if
  any heavy atom distance is at most the cutoff. Sterics use
  [MolSysMT #737](https://git.uibcdf.org/MolI/molsysmt/issues/737), vdW radii,
  exclusion through three bonds and the inclusive threshold. Both measures
  use Cartesian coordinates without PBC. All mobile atoms move, including H.
- `occurrences` lists fixed then mobile, each with role, copy ID, chain index,
  chain ID and ordered atom, heavy atom and group indices. The common
  `atom_map`, `group_map` and `chain_map` are identity lists indexed by source.
  The input and each returned row carry `geometry_sha256_nm_float64`.
  These digests identify coordinates only.
- `method=bindingmt.local_rigid_axes@1` samples each axis X, Y, Z in order.
  Try positive then negative translation, then positive then negative rotation
  around that axis. Repeat at half limits. Omit zero modes and the duplicate
  negative half turn. Each attempt starts from the original. The 12-attempt
  example covers the first half of 24 steps. Each row in `trials` records
  the attempt and its transform, scores and reason. `candidates[k]` describes
  `molecular_systems[k]`. For mobile coordinates in nm replay
  `(X - c) @ R.T + c + t` with the row's `transform.rotation_center`,
  `rotation` and `translation`. The fixed chain must stay exactly unchanged.
  BindingMT checks proper rotation and replay before scoring any trial.
- `retention.numerator` counts original pairs still present,
  `denominator` counts all original pairs and `value` is their ratio.
  New contacts never replace lost ones in that ratio. Require the minimum
  and a peak increase at most 1e-12 nm. Require fewer overlaps or, at equal
  count, a peak reduction greater than 1e-12 nm. Rank by count, peak,
  descending retained count and attempt. The output cap only limits storage.

| Result | Consumer action |
| --- | --- |
| `unsupported` | Inspect chemistry, radii, chain count and connectivity. |
| `unevaluated` | Inspect missing data, incomplete sterics or the dense-pair bound. Any incomplete measurement withholds proposals. |
| `evaluated` with `baseline_only` or `no_interface_contacts` | No search. Improvement is unknown. |
| `evaluated` with `no_overlaps` | The original already clears the threshold. |
| `evaluated` with `max_attempts` | Budget exhausted. A found improvement is real for that trial. Without a hit, `improvement_found` is null. |
| `evaluated` with `grid_complete` | `search_complete` covers this finite grid. `improvement_found` is a boolean. |

Malformed arguments and technical failures raise. The grid depends on the
coordinate frame. It does not combine steps, rotate side chains, estimate
energies or minimize. The translation limit applies at the center. Atoms far
from that center can move farther under rotation. Recompute all derived
evidence on each copy. Praxis owns the review of orientation and admission.

## Local checks and receipt

The [offline replay](../validation/data/template_complex_tims_2026-12-11/review_rigid_body.py)
uses the two original TIMs H5MSM hypotheses and a perturbed 1YCR heteromer.
Use MolSysMT `1d22aff131ad4a0fad9a8269ebabf3ec378c435b`. From the repository
root, choose a fresh output directory and run one case at a time.

```bash
script=devguide/validation/data/template_complex_tims_2026-12-11/review_rigid_body.py
archive="$HOME/repos@Projects/TIMs/devguide/evidence/revision_homodimeros_2026-12-11.tar.gz"
out=$(mktemp -d)
python "$script" E0SA87 "$out" --archive "$archive"
python "$script" A0A1I7VC25 "$out" --archive "$archive"
python "$script" 1ycr "$out"
```

The recipe verifies each source, writes JSON and H5MSM 1.0, checks the
reopened axes and rigid transform and recomputes both scores. The initial
source run gave 33 to 21 overlaps with 96/103 contacts retained for E0SA87,
28 to 22 with 82/86 for A0A1I7VC25 and 27 to 19 with 42/46 for displaced
1YCR. A0A1I7VC25 attempt 8 had only 21 overlaps but increased the peak from
0.12860 to 0.15334 nm. The separation test removes all overlaps and loses
every contact. Both cases fail the joint rule.

126 local checks passed across rigid motion, reference assessment,
template placement, argument contracts, public exceptions and reporting.
They include a compatible input, known recovery, locked center, separation,
chain exchange, explicit units, hydrogen movement, actual pair distances,
partial sterics, caps and independent copies. Full suite, remote CI and
release qualification remain separate. The [committed-source replay](../checkpoints/2026-12-11_rigid_body.md)
at `edd72a7c` reproduced these figures, including all seven H5MSM copies.
TIMs confirmed the [12- and 24-attempt runs through Praxis](../checkpoints/2026-12-11_rigid_body.md#praxis-receipt).
The sampling handoff is complete. Scientific review remains with Praxis.
