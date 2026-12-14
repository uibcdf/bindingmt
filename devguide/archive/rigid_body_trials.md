---
summary: Measure a bounded caller-supplied series of rigid protein poses and replay individual trials by ID.
issue: https://git.uibcdf.org/MolI/bindingmt/issues/115
status: resolved
opened: 2026-12-14
closed: 2026-12-14
verification: measured
area: [interoperability, scientific-validation, public-api]
guard: tests/test_rigid_body.py::test_rigid_trials_preserve_each_motion_and_replay_by_id
normative:
blocked_by: []
supersedes: []
---

# Screening explicit rigid transforms

[Praxis #20](https://git.uibcdf.org/MolI/praxis/issues/20) tests whether
substantial contact counts and few short distances can occur at a different
relative orientation. The retention and improvement filters in the
[local sampler](rigid_body_sampling.md) would bias this test.
BindingMT now measures every supplied trial independently. The caller owns
the grid, interpretation, ranking and any held-out reference.

## Contract 0.1

Supply an unwrapped native MolSys with one structure, one chemical state
and two whole protein chains without an interchain bond. Explicitly assign
their distinct original indices. The example assumes chain A at index 0 and
chain B at index 1. Adjust the numerical limits to the input.

```python
import bindingmt as bmt
import molsysmt as msm
import numpy as np
import pyunitwizard as puw

rotation = msm.structure.get_rotation_matrix_from_axis_angle(
    np.array([0., 0., 1.]), "40 degrees"
)
trials = [
    dict(
        trial_id=f"turn-{i}",
        rotation=rotation,
        rotation_center="mobile_heavy_centroid",
        translation=puw.quantity(np.array([0., 0., i * 0.05]), "nm"),
    )
    for i in range(21)
]
report = bmt.screen_rigid_body_trials(
    system, source_id="input-1", fixed_chain_index=0, mobile_chain_index=1,
    trials=trials, cutoff="5 angstrom", short_cutoff="1.8 angstrom",
    max_trials=21, max_dense_pairs=20_000_000, batch_size=4,
)
pose = bmt.replay_rigid_body_trial(system, report=report, trial_id="turn-8")
```

The list or tuple must be nonempty. Each ID is a unique nonempty string.
Supply a proper 3 by 3 matrix with orthogonality and determinant +1 to
absolute tolerance 1e-12. A center can also be a length vector of shape
`(3,)`. Translations require length vectors of that same shape. Every step
starts from the source. Combined motions follow
`X' = (X - c) @ R.T + c + t` on every mobile atom, including hydrogens.
The fixed chain stays unchanged. An identity control is an explicit trial.
The order can be nonmonotonic and the series can start without contacts.

The positive integer `max_trials` is mandatory. Invalid declarations and
overlong lists fail before poses are built. `batch_size` defaults to one.
`max_dense_pairs` defaults to 65,536 and bounds the total heavy atom
Cartesian product across a batch. The effective size is the smallest of
the requested size, trial count and the number of products that fit.
The provider's own memory guards still apply. The JSON grows with the
number of trials and group contacts. Coordinate arrays stay in the current
batch and are absent from the report.

## Reading and replaying the result

The detached report carries software versions, original source ID, cutoffs
and units, structure and chemical state, identity maps, ordered occurrences
(fixed then mobile), heavy atom axes, budgets, status, reason and
`n_evaluated`. For each input the corresponding row of `trials` records
`trial_id`, `transform`, `status`, `reason` and these measurements.

| Field | Meaning |
| --- | --- |
| `group_pairs` | Sorted distinct original group index pairs in fixed-to-mobile order. |
| `n_group_pairs` | Number of those residue pairs containing a heavy atom pair at distance ≤ `cutoff`. |
| `n_short_atom_pairs` | Number of heavy atom pairs at distance ≤ `short_cutoff`. Each atom pair contributes separately. |

Both measurements use public MolSysMT Cartesian contacts with cell lists
and no periodic wrapping. H, D and T are excluded. Short distances alone
do not establish a steric overlap or a correct orientation. No automatic
stopping, ranking or admission rule applies.

An evaluated empty interface has `group_pairs=[]` and a zero count. For
unsupported inputs and unmeasured batches the rows keep their IDs and
reasons with null measurements. A provider memory refusal leaves other
batches available. The overall status is `partial` when only some rows
could be measured. Unexpected provider errors propagate.

Replay requires the original system and an evaluated ID. It verifies the
report checksum, original axes, atom identities, stored bonds, coordinates,
declared units and reconstructed geometry. The returned MolSys is a copy.
The digest detects changed data and carries no authentication guarantee.
A local PyUnitWizard nm context keeps the pivot and coordinate edits
reproducible when the caller changes length standards. It restores the
caller policy on exit. PyUnitWizard contexts remain process-wide.

## Acceptance

The [offline 1MO0 control](../checkpoints/2026-12-14_rigid_trials.md)
compares individual MolSysMT calls with mixed batches on three proteins.
Tests include known rotation and translation, identity, exact cutoff,
separation, contact recovery, both roles, limited memory and replay.
TIMs [published the receipt](../checkpoints/2026-12-14_rigid_trials.md#tims-reception)
for all 24 controls. BindingMT verified the archive, reconstructed all
24 IDs and reproduced every group list and both counts. This completes
[#115](https://git.uibcdf.org/MolI/bindingmt/issues/115).
