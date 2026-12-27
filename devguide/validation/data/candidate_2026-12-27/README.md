# Focused checks on the private candidate · 27 December 2026

[Private review](../../../releases/0.5.0_private_review.md) ·
[Original full run and wheel](../candidate_2026-12-26/README.md#corrected-source-and-wheel) ·
[BindingMT #7](https://git.uibcdf.org/MolI/bindingmt/issues/7)

## Verify the receipts

Use `MolI_dev@3.14` on Ixtlilton with Pytest Receptor 1.2.2 and Node.
From the checkout root run the two readers in order. They need read
access to the [shared data](../../../shared_development_data.md) and
temporary space for links. Neither starts a scientific calculation or
viewer.

```bash
set -eu
root=/fast_data_2/MolI/bindingmt/local_data
guide=devguide/validation/data
python -I -B "$guide/candidate_2026-12-26/verify_integrated.py" "$root"
python -I -B "$guide/candidate_2026-12-27/verify.py" "$root"
```

The new directory is `candidate-review-b12b1c07-20261227` under `local_data/`.
SHA-256 of `SHA256SUMS` is
`aa1121185c6a0b5093b87db5b17d7aed0f27c6a22c06b0a2dd16b8ef80e73be5`.
There are 62 entries including `manifest.json`. The producer record
`run.json` also links 11 files in earlier inventories. Both mounts were
read back by size and digest with `moli-users` access. BindingMT keeps
this evidence for the tag decision or the next candidate review.
The parent `source-candidate-b12b1c07-20261226/SHA256SUMS` has SHA-256
`bb100195179ef298338a9315fe28755d2e9d6ef84c77f761d0bac6377313950a`.

The [second reader](verify.py) verifies the inventories, compares preflights,
checks the passed test IDs in JUnit and the Receptor event streams,
and compares saved scientific results against their earlier receipts.
The [refusal checks](check_refusals.py) repeat the second check,
change only temporary copies and verify the restored originals.
Run `python -I -B "$guide/candidate_2026-12-27/check_refusals.py" "$root"`
to include them. All eleven changes were rejected.
These covered duplicate test identity, source imports in a wheel run,
a valid event stream for another selection, incomplete support, a score,
the outcome ledger, the RMSD matrix, a 1IEP recovery count, a new search,
frame order and Context creation on invalid input.

Local Ruff lint and formatting passed on 483 files. The report indexes
were current and both reporting tests passed. MolSysSuite
`c4ce9c80bb595d95607e7716bab35c0b53cdfd41` verified 95 required paths and
719 installed-test support files. The private review adds no runtime,
fixture or build changes.

## Previously skipped tests

The full source run on `b12b1c07` passed 4,467 cases and skipped 26.
The isolated provider installations lacked the siblings' non-runtime
fixtures. The Git objects for those exact provider revisions already
contained the inputs. `site_inputs.sh` exports only the required paths
from those objects, checks the Case H observation and its declared
assets, water and pocket archive, and writes `evidence/site-inputs.sha256`.
All nine files matched before and after testing.

| Input variable | Owner revision | Path in the owner repository |
| --- | --- | --- |
| `BINDINGMT_PHARMACOPHOREMT_CASE_H` | [PharmacophoreMT 4dbe63c9](https://git.uibcdf.org/MolI/pharmacophoremt/commit/4dbe63c91729fc570bc16f9b273be7f371634b53) | `devguide/evidence/binding_site_regional_case_20261124` |
| `BINDINGMT_PHARMACOPHOREMT_CASE_H_SOURCE` | Same commit | `tests/data/feature_snapshot/water.h5msm` |
| `BINDINGMT_TOPOMT_POCKET_ARCHIVE` | [TopoMT 5aa8407e](https://git.uibcdf.org/MolI/topomt/commit/5aa8407e4e65a61b4fc8addac995f2915c72e15b) | `devguide/pocketeer/evidence/pocketeer_saved_output_public_receptor_20261106.zip` |

| New process | Expected identities from 26 December | Result |
| --- | --- | --- |
| `staging` · clean source | All 11 `test_site_pharmacophore` and 15 `test_site_topomt` skips in `evidence/junit.xml` | 26 passed |
| `stage2` · installed pair | Same 26 including every parameter ID | 26 passed |
| `checkfinal` · installed pair | Original 18 `test_h5bdm` selectors from `evidence/negative.xml` | 18 passed |

See `evidence/{source,wheel,h5}-cases.json` and the matching `.xml` and
`.jsonl` files. The three final processes had zero pytest warnings,
errors, failures or skips. Optional dependency messages about beartype
and the OpenCASTP add-on remain in the records. The installed runs
staged all 719 declared support files through MolSysSuite `c4ce9c80`
outside the package and removed the staging directory afterwards.

**Rejected attempt.** Pytest discovered the outer checkout configuration
despite `--rootdir`. The first installed attempt printed 26 passes but
failed its import check because it loaded the outer BindingMT package.
Keep `attempt/check.log` and exclude that attempt. The initial source
run with a Receptor rewrite warning was also superseded. `site_checks.py`
uses `-c` with the candidate's `pyproject.toml` in the isolated test
directory, checks paths at session start and finish, then verifies
imported modules. Use this isolation for future installed checks.

## Saved studies and Reference calculation

| Records under `evidence/` | Comparison |
| --- | --- |
| `extended.json` | `extended.py` verified the original E1, E2 and E3 manifests and the relocated `5x72-e2.h5bdm`. The three reports equal the corresponding fields of [the earlier receipt](../../../releases/0.5.0_candidate_receipt.json). The first comparison failed because its report omitted the E2 digest. Preserve `attempt/extended.py` and `control.log`. The corrected report included the digest and matched the unchanged expectation. |
| `1iep.json` | `saved_pair.py` reconstructed both problems from verified captured bytes. The 69-atom source, 40-position map, 37 heavy atoms, ranks, scores and positional RMSDs matched the [original pair](../e5_candidate_replay_2026-12-04/receipt.json). Strict replay refused the different revision. A separate altered source map failed. Zero backend calls. |
| `received/gb/` and `source-gb/` | Installed and source `estimate_mm_gbsa` results for the [four saved geometries](../free_energy_lysozyme_relaxation_2026-12-02/README.md#bindingmt-live-endpoint) matched the earlier `3611a93c` endpoint apart from record IDs, producer version and digests. Both reopened with OpenMM, ParmEd and Vina imports blocked. |
| `audit.log` | The [saved Foldseek reader](../interface_search_2026-12-15/README.md) reported 310 comparisons and 210 assignments. |

The original 5X72 file is under
`validation-data-2026-12-04/retained-runs/bindingmt-9442a721-wheel.Xidqln/receiver/`
with SHA-256 `6485f9e45beb107edecaa342603f22ca9aa3b5aa9cd4ad4c05c7d15eeaecdc4e`.
P59 used the registered 24 of 25 positions in the carrier. MolSysMT
returned a positional matrix within 10⁻¹² nm of the original (maximum
error zero). The linkage calculations used the saved symmetry distances.
See the [workflow results](../../../releases/0.5.0_private_review.md#extended-and-comparative-workflows)
for the scope of the inherited native observations.

MolSysMT `0.24.0+369.g942c8483c` and OpenMM 8.6.1 ran on Reference with
state 0 and structure order 3, 0, 2, 1. The OBC2/ACE endpoints in that
order were −81.4640, +201.1774, −43.4603 and +14.9898 kJ/mol. Maximum
absolute error over 36 Reference terms was 1.78 × 10⁻¹⁵ kJ/mol against
10⁻⁶. The largest signed-term difference from archived CUDA double was
0.000181 kJ/mol against 0.01. Each altered partner failed inheritance on
two improper entries before any Context was created. The rehashed failed
report was also rejected. No hardware GPU or dynamics were used.

## Repeat the focused selection

Follow the [site resource procedure](../../../local_development_resources.md)
and [original environment recipe](../candidate_2026-12-26/README.md#source-composition).
Use an empty task directory under this checkout's `.molsyssuite/` with
the recorded sibling Git objects available. After verifying both receipts,
copy the top-level `.py` and `.sh` files from the new directory and the
six top-level scripts in `run.json` under `reused` into that directory.
Resolve each `file` relative to `local_data/` and use the dictionary
key for the destination. Leave `evidence/` empty. Run from the task
directory under the recorded limits with `MolI_dev@3.14` active.

```bash
set -euo pipefail
py="$CONDA_PREFIX/bin/python"
wheel="$PWD/receiver/wheel-env/bin/python"
bash start-unit.sh
source site_inputs.sh
bash confirmed.sh
"$py" -I -B guard.py audit 95 /bin/bash endpoints.sh
"$py" -I -B guard.py control2 82 "$wheel" -I -B extended.py
"$py" -I -B guard.py projection 95 /bin/bash source-gb.sh
"$py" -I -B guard.py inventory 82 "$wheel" -I -B saved_pair.py
```

`start-unit.sh` probes the cgroup, reconstructs clean sources, verifies
the pins and installs the two existing wheels offline. Preserve the
original version bases. If a later tag changes version discovery, use
the original tag set in an isolated clone. For a future authorized
full suite on this composition, source `site_inputs.sh` once after
preflight and pass the three exported variables to the test process.
Compare the new file list to the retained `site-inputs.sha256` before
testing. A different provider revision needs its own input review.

All 11 measured steps, including the excluded attempts, ran serially
on CPU 13 at nice 10 with one native worker, CPU quota 100%, memory
high/max 10/12 GiB, 128 tasks, zero swap and a 16 GiB reserve. The
guard required 28 GiB at admission and was set to stop below 17 GiB. Peak
sampled usage was 1,508.2 MiB and 24 tasks. Available memory stayed
at or above 47.88 GiB. No resource interruptions occurred. See
`resources.json` and the individual `.tsv` files. Retire the isolated
environments, fixture exports and caches after checking the retained data.
