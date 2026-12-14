# Supplied 1MO0 trials for TIMs

[BindingMT #115](https://git.uibcdf.org/MolI/bindingmt/issues/115)
provides [screening and replay](../pending_proposals/rigid_body_trials.md)
for [Praxis #20](https://git.uibcdf.org/MolI/praxis/issues/20).
The [local refinement checks](2026-12-11_rigid_body.md) and their contact
retention requirement remain separate.

## Offline replay

Use the TIMs-owned archive `devguide/evidence/controles_homodimeros_2026-12-14.tar.gz`
with SHA-256 `941fc40019b51a6c2cd7504d309a0d4ec9c6550a0aff96a21a9ee2d68153ee71`.
The [script](../validation/data/template_complex_tims_2026-12-11/replay_rigid_trials.py)
checks the digest and reads only `./run/<accession>/1MO0.h5msm` in scratch.
Use Python assertions and run one accession at a time.

```bash
script=devguide/validation/data/template_complex_tims_2026-12-11/replay_rigid_trials.py
archive="$HOME/repos@Projects/TIMs/devguide/evidence/controles_homodimeros_2026-12-14.tar.gz"
for accession in P04789 P52270 P60174
do
    python "$script" "$archive" "$accession"
done
```

Use `--output` with a new scratch path to inspect the complete JSON.
The explicit fixed chain is A and the mobile chain is B. The input has
no H, D or T atoms. MolSysMT supplies the center of the unique atoms
in initial interchain contacts at 5 Å and the vector AB from the center
of A to the center of B. Each trial starts from the original structure.
The short heavy atom cutoff is 1.8 Å.

Each series uses 26 of the 2,100 TIMs grid points and two extra controls.
It includes the complete +40° sweep about AB with 21 offsets from 0 to
1 nm in 0.05 nm steps. Five more trials use X −10°, Y +25°, Z −75°,
AB −120° and X +180° at offsets 0, 0.20, 0.45, 0 and 1 nm along AB.
The two controls are the unchanged pose and separation by 10 nm along AB.
The script uses batches of four and a 20,000,000 pair limit across each batch.

## Observations

| Accession | Original residue pairs | Original short atom pairs | Trials with short pairs | Trials with zero contacts |
| --- | ---: | ---: | ---: | ---: |
| P04789 | 121 | 0 | 17 | 1 |
| P52270 | 131 | 0 | 19 | 1 |
| P60174 | 123 | 0 | 17 | 1 |

All 84 residue pair lists and short atom counts agreed with individual
MolSysMT operations. The 10 nm control removed every contact in each case.
After JSON round-trip the script replays the identity, the +40° trial at
0.40 nm and the complete separation by ID on each protein. P52270 at
+40° and 0.15 nm yielded 158 residue contacts and 92 short atom pairs.
At 0.75 nm the same rotation yielded 36 contacts and zero short pairs.
Neither observation establishes a correct orientation.

## Checks and next action

A focused unit regression reproduced a replay rejection when moving from
pm to nm due to rounding of the mobile centroid and coordinates. The
operation now evaluates those steps in nm and restores the session policy.
The P52270 reproduction then passed. The focused source selection passed
144 tests including the legacy sampler, trial limits, contact equality,
mixed batches, the unit change and altered replay records.

```bash
python -m pytest --receptor=llm -p no:cacheprovider tests/test_rigid_body.py tests/test_template_complex.py tests/test_interface_same_axis.py tests/test_interface_reference.py tests/test_argument_contracts.py tests/test_public_exceptions.py tests/test_reporting_protocol.py
```

Repeat on clean stamped sources and request TIMs verification of the
published contract. The full TIMs grid, ranking and independent review
belong to Praxis. No complete suite, remote CI or release gate ran.
