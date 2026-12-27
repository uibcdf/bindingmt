# BindingMT 0.5.0 integration review, 26 December 2026

[BindingMT #7](https://git.uibcdf.org/MolI/bindingmt/issues/7) ·
[Dependency composition](https://git.uibcdf.org/MolI/bindingmt/issues/45) ·
[Plan](../releases/0.5.0_plan.md) · [Previous qualification](2026-12-14_candidate_review.md)

## What to resume

The [27 December follow-up](../releases/0.5.0_private_review.md)
consolidates the private source evidence. The [focused checks](../validation/data/candidate_2026-12-27/README.md)
passed the 26 missing-input cases in both environments. All counts
below remain those of the original runs.

| Question | Owner and evidence | Next decision |
| --- | --- | --- |
| Which source received the private tag? | [BindingMT b12b1c07](#corrected-source) was the earlier candidate with MolSysViewer `8e7f336a` and MolSysMT `942c8483c`. The [0.5.0 record](../releases/0.5.0.md) identifies the later source and wheel at `e4bba9a4`. | [BindingMT #7](https://git.uibcdf.org/MolI/bindingmt/issues/7) retains the wider support matrix. MolSysViewer retains the [camera observation](https://git.uibcdf.org/MolI/molsysviewer/issues/414). |
| Which coordinates can start the L99A trial? | Both [projected starts](#l99a-projected-starts) passed all constraints at step zero. The archived carriers precede projection. | [BindingMT #67](https://git.uibcdf.org/MolI/bindingmt/issues/67) should review the [paired cost pilot](../mm_gbsa_openmm_study.md#paired-cost-pilot) and secure an operator turn before dynamics. |
| Can reordering rescue missed poses? | No qualifying pose was returned in the [seven panel misses](../validation/data/panel_diagnostics_2026-12-26/README.md#results-on-the-frozen-panel). Separately, the [single dry 7U2Z search](../validation/data/openplbind_7u2z_2026-12-26/README.md#one-admitted-search) missed at 2 Å even at its best rank. | [BindingMT #100](https://git.uibcdf.org/MolI/bindingmt/issues/100) should review the retained water shell and state assumptions before proposing another preparation. Reopen the saved output without searching. |

## Integrated viewer

MolSysViewer accepted [PR 412](https://git.uibcdf.org/MolI/molsysviewer/pulls/412)
at `d46fdabf` and supplied the [integrated wheel](https://git.uibcdf.org/MolI/molsysviewer/issues/413)
at `8e7f336a`. The original BindingMT `3611a93c` wheel and MolSysMT
`942c8483c` passed 206 focused tests and 18 installed checks with it.
The panel, 181L and 1IEP readbacks matched byte for byte. The first
display opened the five rows once in both fresh notebooks. The first
run failed at the [camera comparison](https://git.uibcdf.org/MolI/molsysviewer/issues/414)
and reported an anywidget error on switching from Studio. The next
kernel completed the full editor check and had no page errors.

A separate controlled return from Studio reproduced two mounts and
the page error with the original BindingMT wheel. [BindingMT #120](https://git.uibcdf.org/MolI/bindingmt/issues/120)
replaces three navigation calls with one explicit panel destination.
The regression failed on the original wheel at the redundant workspace
call. All 253 focused source tests passed with the integrated viewer.
The six original Qt observations matched Python. The notebook reader
rejected all 23 altered navigation and editor states. Ruff, report
indexes and the shared inspection of 95 paths and 719 support files
passed locally. Keep `3611a93c` as the earlier producer. See the
[three original sessions](../validation/data/candidate_2026-12-26/README.md#reproduction-on-the-earlier-bindingmt-wheel)
for the failed and successful notebook checks and the separate Studio
transition.

## Corrected source

[BindingMT b12b1c07](https://git.uibcdf.org/MolI/bindingmt/commit/b12b1c0721522bb9745be00e590eb2860dc2cd47)
changes the saved-study navigation in `bindingmt/view.py` and adds one
regression in `tests/test_h5bdm.py`. These are the only two changed
paths outside `devguide/` since `3611a93c`. The [new wheel and full
source run](../validation/data/candidate_2026-12-26/README.md#corrected-source-and-wheel)
used MolSysViewer `8e7f336a` and MolSysMT `942c8483c`.
The runtime Git tree is `7db5d3a5e170c87b20d1ba45afb0532551aad716`
and the add-on tree remains `fcfb2ecec80069e1d9fa455f6069a82aa847ae8a`.

| Check | Result |
| --- | --- |
| Linux x86_64 source, Python 3.14.10 | 4,467 passed, 26 skipped and zero failures. JUnit and Pytest Receptor agreed. All 4,492 previous case identities and the new regression were present. The same 11 PharmacophoreMT and 15 TopoMT inputs were missing. |
| Installed Python | 207 focused tests and 18 H5BDM checks passed. The six saved selections agreed with the baseline. Reopening the study from Studio requested only the explicit explorer destination. |
| Saved calculations | Verified 285 panel files and relocated rows 0 and 12. Only the evaluator versions changed. Recovered 28 jobs and 70 poses for 181L. The 1IEP maps and saved results matched. The new reader fingerprint caused the expected strict replay refusal. |
| JupyterLab | In a fresh session first display, direct return from Studio and explicit panel navigation each had one request and one mount. In a second session all six selections passed. After replacement the editor was closed and empty. Neither session reported a page error. The reader rejected 16 altered Studio traces or results and 23 altered display or editor states. |
| [Sabueso Qt](../validation/e4_qt_final_walkthrough.md#integrated-viewer-and-studio-correction) | All six selections opened and reopened on frame 0. Pose, coverage and interaction counts matched Python and JupyterLab. The two rejected 3PTB inputs preserved the active preview. |

The [offline check](../validation/data/candidate_2026-12-26/README.md#verify-the-integrated-runs)
reopens both receipts including the [archived navigation defect](../archive/saved_explorer_navigation.md).
The [operator turn](https://git.uibcdf.org/MolI/MolI-Infraestructura/issues/1)
ended at 23:56 CDMX on 26 December. The 14 stages for the corrected
source ran serially on CPU 13 with nice 10, a single native worker,
10/12 GiB memory thresholds, 128 tasks, zero swap and no hardware GPU.
Maximum sampled memory was 2,994.2 MiB and the largest task count was
113. Available memory stayed at or above 45.81 GiB with a 16 GiB
reserve. There were no resource interruptions.

Ruff lint and formatting passed on 481 files. The guide indexes and
both reporting tests passed. MolSysSuite `c4ce9c80` verified 95 required
paths and 719 support files, including on an export of `b12b1c07`.

The camera check succeeded in the new full notebook. The earlier
[intermittent readback](https://git.uibcdf.org/MolI/molsysviewer/issues/414)
remains with MolSysViewer. This change concerns only BindingMT navigation.
The original [Core and Extended evidence](#what-this-candidate-verifies)
retains its producers, including the native E5 replay. The private pair
has no hosted CI result, cross-platform matrix or public installation
claim. No tag, release or publication was made.

## L99A projected starts

The [zero-step replay](../validation/data/free_energy_solvent_2026-12-26/README.md#projected-starts)
used the two converged carriers from `candidate-results-3611a93c-20261226/relax/`.
It retained the BindingMT `3611a93c` wheel and MolSysMT `3685b7072`
Python sources with the candidate native module. The guide additions
on top of `4bcdfd64` are pinned in `run.json`. Both projected coordinate
digests matched. Restoring the original constraints reduced the count
outside tolerance from 1,333 to zero in 181L and 1,336 to zero in
187L. Use these positions for the proposed trial. We checked detached
restraints only. No propagation, endpoint, affinity comparison or new
release qualification followed.

BindingMT retains [the two reports and checks](../validation/data/free_energy_solvent_2026-12-26/README.md#verify-and-replay-the-starts)
under `mmgbsa-starts-181l-187l-20261226/` through the cost review.
The SHA-256 of `SHA256SUMS` is
`e90e6c9c8107ddd8ce80cf5daae9e09bffcf392b5f20ea7ca02a3d94e67c12ab`.
All 14 entries passed on both Ixtlilton mounts with access through
`moli-users`. Five focused tests passed after correcting the alternate
unit policy and rounding check. All 12 altered inputs failed as expected.
On `MolI_dev@3.14` the 13 reporting and molecular delegation tests,
Ruff lint and formatting, report indexes and shared resource inspection
passed. MolSysSuite `c4ce9c80` counted 95 paths and 719 support files.

The final checks took 37.08 and 37.07 seconds serially on CPU 13.
Across preparation and verification, peak sampled use was 1,851.3 MiB.
Available memory reached a low of 47.78 GiB with a 16 GiB reserve and
no resource interruptions. The receipt keeps both earlier unit test
failures. Review the time limits and seed allocation for the two
discarded trials and the screening criteria for later equilibration.
See the [current review](#corrected-source) for the viewer and tag decision.

## Candidate boundary

The initial source is [dca11bff](https://git.uibcdf.org/MolI/bindingmt/commit/dca11bff9a6b4452d77019822ef36ea26c731f27)
on private `main`. Its runtime tree is `5f29584957ad9bd1cf8b1a2a93ea9446e4b5da33`
and the viewer add-on tree is `fcfb2ecec80069e1d9fa455f6069a82aa847ae8a`.
The changes since `7aecab7d` include the grouped MM/GBSA queries,
the [Foldseek-Interface reader](../validation/data/interface_search_2026-12-15/README.md)
and the [View migration](2026-12-25_view.md). The development version
`0.4.0+106.gdca11bff` follows the existing tag history.

Use the [Core map](../CORE_MVP_STATUS.md#all-35-core-criteria) and
[original acceptance record](../releases/0.5.0_candidate.md#core-evidence)
for the individual identifiers and first producers. This review keeps
each original experiment at its recorded revision. New development
checks and research recipes have their own source identities.

## 181L conversion evidence

The first run caught a stale expectation in
`tests/test_problem.py::test_selected_input_roundtrip_records_provenance`.
The 181L file declares both directions of the benzene edges. Since
[MolSysMT 3cfd7ca4b](https://git.uibcdf.org/MolI/molsysmt/commit/3cfd7ca4b)
an exact reverse alone produces no bond-order warning. The provider
reported `equivalent` and the test expected `lossy`. This says nothing
about whether the PDB establishes the ligand's chemical bond orders.

BindingMT now compares the full serialized conversion summary against
the public MolSysMT report, including issue reasons and audited scopes,
and checks it again after reconstruction. A separate two-carbon PDB
repeats the same target in one direction. The new
`test_repeated_pdb_neighbor_preserves_bond_order_warning` requires
a lossy outcome with the chemical-state adapter limitation for bond
order. The runtime, frozen 181L file and historical fixtures are unchanged.

The complete Linux source run at `dca11bff` returned **4,464 passed,
one failed and 26 skipped**. All 14 problem tests passed after the
correction. The preflight, CI composition, panel diagnostics and
reporting selection passed all 25 tests, including a two-carbon
distance control under an angstrom session. Its first run had one
test harness error from calling `tolist()` on a list. Removing the
redundant conversion preserved the original selection.

## Integrated source and wheels

[3611a93c](https://git.uibcdf.org/MolI/bindingmt/commit/3611a93c32a621d0b0f1f2c7cb34d516d4687be7)
keeps both runtime trees above and adds the provenance regression,
preflight profiles and receiving recipes. On Ixtlilton, Linux x86_64
and Python 3.14.10, the full source selection passed with **4,466
passed, 26 skipped, zero failures and zero errors**. JUnit and the
integrity-checked Pytest Receptor streams agree for all 4,492 cases
and for the earlier attempt. The 59 H5BDM, 51 MM/GBSA, 27 interface
search and 14 problem tests all passed. The missing [TopoMT #73](https://git.uibcdf.org/MolI/topomt/issues/73)
and [PharmacophoreMT #86](https://git.uibcdf.org/MolI/pharmacophoremt/issues/86)
inputs account for 15 and 11 skips respectively. The 43 warnings
cover dropped structural attributes, unused mechanical parameters,
legacy bond inference and deprecations. Optional beartype and the
OpenCASTP viewer add-on were unavailable in the isolated run.

The candidate preflight was identical before and after the suite.
Both profiles passed with the [specified dependencies](../validation/data/candidate_2026-12-26/README.md#source-composition).
The offline build and independent target installation verified the
following package files byte for byte against the wheels and sources.
BindingMT has 115 tracked runtime files and the generated version
module. Test support remains outside the runtime.

| Package and development version | Files | Wheel SHA-256 |
| --- | ---: | --- |
| BindingMT `0.4.0+107.g3611a93c` | 116 | `87e8b0ff5b766fbcec33863de650a4a59d28cfcb17eaedca07ec2937845a7bbd` |
| MolSysViewer `0.26.0+271.ga35d909f` | 741 | `7047e7148ce0ad9d57388ebfa7d90d35577cdf07314538fcac6540f4eb798bee` |

## What this candidate verifies

[BindingMT #7](https://git.uibcdf.org/MolI/bindingmt/issues/7) owns the
candidate. For each identifier, the [original record](../releases/0.5.0_candidate.md#core-evidence)
links the producer and case owner. Inherit the earlier tests and native
observations there. The table identifies the checks added on the installed
pair above. The [local receipt](../validation/data/candidate_2026-12-26/README.md#rebuild-the-local-installation)
keeps the machine-readable reports under `received/`.

| Criteria or case | Evidence on this pair and remaining scope |
| --- | --- |
| C0.1–11 and C5.1–6 | Import paths and package bytes matched. The installed H5BDM selection passed 18 checks including incompatible versions and profiles, incorrect pose mappings and contradictory saved associations. The 719 support files were staged outside the wheels. |
| C1.1–4, C2.1–5 and C3.1–3 | Verified the [0.4.0 panel](../releases/0.4.0.md) manifest with 285 entries. Relocated rows 0 and 12 preserved result bytes and maps. Repeating the registered 2 Å evaluation changed only the reader versions. Original search domains and native scores keep their producers. |
| C4.1–3 and C6.1–3 | Python checked the saved poses, interactions and frame restoration. JupyterLab checked box visibility, pose navigation and the keyboard inspector. Inherit the mapped-reference display from the Core review. |
| [E1, E2 and E3](../releases/0.5.0_candidate.md#extended-and-comparative-workflows) | Inherit the rigid13 scores, 5X72 collection including the refusal, and P59 geometry and clustering receipts. These installed experiments were not repeated. |
| [E4](../validation/e4_qt_final_walkthrough.md#view-compatible-receiver) | Both 3PTB files selected `pose_1` on frame 0 at positions 1 and 4. Filtering hid two hydrophobic segments and kept three hydrogen bonds. Stored observations survived cleanup. Each of six selections reopened in a fresh View with two panel mounts each time in Python. Qt reopened all six. The [notebook review](../validation/data/candidate_2026-12-26/README.md#jupyterlab-walkthrough) used one View across the six selections. |
| [E5](../validation/data/e5_candidate_replay_2026-12-04/README.md) | Verified 1IEP reference and control bytes, maps, 40 positions including 37 heavy atoms, and 1 + 3 poses. Strict replay rejected a different source fingerprint before Vina. The independent native E5 replay stays with its producer. |
| [181L](../validation/data/site_ensemble_181l/docking_comparison_2026-12-03/README.md) | With Vina imports blocked, 28 jobs, 70 poses, four entries and the recomputed summary matched apart from reader version. The four entries have 1 + 1 + 3 + 4 mapped poses. The two benzene entries each retained 15 hydrophobic observations and zero hydrogen bonds on frame 0. |
| [Experimental MM/GBSA](../validation/data/free_energy_lysozyme_relaxation_2026-12-02/README.md#bindingmt-live-endpoint) | On frames 3, 0, 2 and 1 in state 0 the largest absolute error across 36 Reference terms was 1.78 × 10⁻¹⁵ kJ/mol against 10⁻⁶. Signed differences from archived CUDA double were within 0.000181 kJ/mol against 0.01. Both invalid partners failed before Context creation. Rehashing failed inheritance still failed. A new reader opened the result with OpenMM, ParmEd and Vina blocked. |
| [Experimental interface search](../validation/data/interface_search_2026-12-15/README.md) | Replayed 310 comparisons and 210 assignments from verified saved reports. No live Foldseek search. |

A second scratch installation recreated the default source preflight
apart from paths and opened reordered 3PTB from the installed wheels.
It selected the original first-ranked pose at position 4 and frame 0.
The full suite and receiving table above ran in the first installation.
After transfer the second installation repeated all six View selections
and the 18 H5BDM checks. Its `views.json` matched byte for byte
(`d549bd62081afaab27e7695d58d5d12d32cbb508cd07e054381fca99c1026a2e`).

## Evidence and custody

Use the three [shared receipts](../shared_development_data.md#data-locations).
Each guide gives the exact manifest hash and offline checks. All three
directories passed size, SHA-256 and group access checks on the two
Ixtlilton mount paths. Reopening them also verified both suite event
streams, recipe hashes, both solvent journals and the saved panel
summary. The shared records retain the initial failure, dry-report
admission stop and interrupted panel attempt. The frozen panel and
the original solvent models remain the inputs.

The [site turn](https://git.uibcdf.org/MolI/MolI-Infraestructura/issues/1)
used sequential transient units on CPU 13, nice 10, 100% CPU quota,
one native worker, 128 tasks, 10/12 GiB memory thresholds, zero
swap allowance and no GPU. The monitored reserve was 16 GiB.
The corrected full unit took 1,190.42 seconds. The highest sampled
unit usage through the scientific review was 2,058.1 MiB and minimum
system availability was 48.76 GiB. Only the initial panel wall timer
interrupted a running calculation. The full panel rerun completed.

Ruff lint and formatting passed for 473 files. The guide indexes and
resource checks passed. The workspace and a fresh export of
`3611a93c` agreed on 95 required paths and 719 installed-test support
files. BindingMT owns the three retained receipts. Review the candidate
at target selection, the two geometries before the next relaxation and
the panel before extending the comparison. The disposable environments
and caches are unnecessary for these readbacks.

## Release boundary

A private tag, hosted CI, the release platform and Python matrix and
public installation are separate decisions. Conda publication remains
[deferred](https://git.uibcdf.org/MolI/bindingmt/issues/66). The
[source selection](#private-source-selection) preserves the original
producers of every inherited result. These development wheels cannot
establish the minimum viewer dependency.

## Follow-up controls

The first turn ended at 13:50 CDMX. This section records the focused
preparation at [db0362b7](https://git.uibcdf.org/MolI/bindingmt/commit/db0362b71fb2b5fa5ea0688a515ab639ab5b556c)
between turns. The [second turn](#admitted-results) has separate results.
BindingMT owns the [desktop review](../validation/e4_qt_final_walkthrough.md#view-compatible-receiver),
the [L99A pair](../validation/data/free_energy_solvent_2026-12-26/README.md#paired-extension)
and the [7U2Z control](../validation/data/openplbind_7u2z_2026-12-26/README.md).
These controls contain no native search, rendered window or new
minimization. Keep them distinct from the outputs.

The two candidate preflights matched the original composition apart
from paths. The fresh Python receiver reproduced all six entries
byte for byte. A comparison with the December 5 Qt records and seven
altered-record controls passed. The 27 DOM cases passed on Node
24.22.3 and the declared Node 26 line. The 84 focused Python tests
covered the source preflight, panel diagnosis, frontend protocol,
saved-result audit and reporting. Ruff, formatting, guide indexes and the installed-test
resource inventory are the local publication checks. The full-suite count above belongs
to the earlier run. The follow-up added no runtime files.

The shared [receipt](../shared_development_data.md#data-locations)
has 97 members, including the input inventory, host identities, command
files, logs and monitors. It passed SHA-256, size and group access
checks on both mounts. After transfer a new scratch directory reproduced
the 7U2Z reference report and extended solvent script byte for byte.
The 7U2Z inputs retain their November producer hashes. The six Python
records reuse the identical candidate file. The historical desktop
records, wheels and two 2,048-callback journals stay in their original
receipts. See `run.json` for each parent hash and recipe identity.

Run from the checkout root. Keep the following variables for the
linked checks. Use [task-owned scratch and monitored units](../local_development_resources.md).
The first block verifies files without creating environments.

```bash
set -eu
root=/fast_data_2/MolI/bindingmt/local_data
controls="$root/candidate-controls-3611a93c-20261226"
saved="$root/source-candidate-3611a93c-20261226"
data="$PWD/devguide/validation/data"
(
    cd "$controls"
    echo 'b720d05716633c9993198aa3f3df6d056380ecc6d41756f695445c350d77d852  SHA256SUMS' | sha256sum -c -
    sha256sum --check --quiet SHA256SUMS
)
python -I -B - "$controls" "$data" <<'PY'
import hashlib, json, sys
from pathlib import Path
controls, data = map(Path, sys.argv[1:])
for path, digest in json.loads((controls / 'run.json').read_bytes())['recipes'].items():
    assert hashlib.sha256((data / path).read_bytes()).hexdigest() == digest
PY
```

For a new isolated installation use the [candidate prerequisites](../validation/data/candidate_2026-12-26/README.md#rebuild-the-local-installation)
and the sibling Sabueso checkout. The setup verifies the historical
inputs and controllers, reconstructs both environments offline and
aligns Sabueso metadata to its archived source. The host check initially
saw the inherited distribution `0.14.0+310.gda861abc`. Use the corrected
`evidence/host-verified.json` for the pinned host. No shared installation
needs modification. Run these commands serially inside the site limits.

```bash
mkdir -p .molsyssuite
scratch=$(mktemp -d "$PWD/.molsyssuite/candidate-review.XXXXXXXX")
target="$scratch/receiver"
(
    cd "$scratch"
    mkdir evidence
    bash "$controls/preflight.sh"
    bash "$controls/stage.sh"
    bash "$controls/host.sh"
)
```

The first standalone template inventory used an incorrectly expanded
interpreter path. Its header-only trace has no scientific result.
The corrected run used the absolute wheel interpreter. The individual
guides describe the other errors and the controls that caught them.
For substantial work keep one CPU, nice 10, one worker, zero swap, no GPU,
128 tasks, 10/12 GiB high and maximum limits and a 16 GiB monitored
reserve. Inspect available memory, pressure, free disk and the agreed
deadline before each job. Preserve interruptions and review the cause
before scheduling any repeat.

## Admitted results

The second [Ixtlilton turn](https://git.uibcdf.org/MolI/MolI-Infraestructura/issues/1)
ran from 17:18 to 17:54 CDMX on 26 December, within the 19:00 limit.
The isolated installation matched both source preflights again. It used
the two wheels above, Sabueso `c75be3c1`, MolSysMT `942c8483c` for
docking and viewing, and `3685b7072` for the solvent work. See
`evidence/host-verified.json` and `evidence/solvent.json`.

| Independent check | Observation and evidence |
| --- | --- |
| [E4 desktop](../validation/e4_qt_final_walkthrough.md#view-compatible-receiver) | Six Qt opens and reopens agreed with Python. The narrow tables kept Rank and every pose ID on one line. An additional retained 3PTB inspection tested Tab, Enter, atom roles and a fixed-camera filter. See `qt-*/`, `inspection/` and `evidence/desktop.json`. |
| [L99A](../validation/data/free_energy_solvent_2026-12-26/README.md#extension-results) | The two original models reached the optimizer criteria in 2,295 and 2,282 iterations. Both zero-step projections reproduced the earlier displacement maxima. See `relax/` and `evidence/history.log`. |
| [7U2Z](../validation/data/openplbind_7u2z_2026-12-26/README.md#saved-result-replay) | Vina returned five poses. A post-write assertion stopped the producer with exit 1. The separate reader verified every saved byte and reproduced the evaluation without Vina. Best RMSD was 2.220 Å. Keep `evidence/redock.log`, `search/`, `readback/` and `evaluation.json` together. |

The sequential units used CPU 13 and the limits above. The maximum
sampled unit memory was 2,282.9 MiB, the maximum task count was 88
and minimum available memory was 46.44 GiB. No resource interruption
occurred. `resources.json` covers the 15 monitored steps through
the offline control. Packaging, transfer and readback followed.
No dynamics, fresh Chromium run, hosted CI, tag or release was attempted.

The validation reader is the only new Python source in this increment.
All 84 focused tests passed again on Python 3.14.10, covering preflight,
panel diagnostics, viewer protocol, result audit and reporting. The
reader itself passed the transferred-data replay and refusal checks.
Ruff lint and formatting passed for 477 files. Guide indexes were
current. MolSysSuite `c4ce9c80` found 95 required paths and 719 support
files. Keep the full source run attributed to `3611a93c`.

### Reopen the shared results

From the repository root use the [controls](#follow-up-controls) above
for the variables and parent verification. BindingMT retains the 92
manifest entries under `candidate-results-3611a93c-20261226/`. Both
mounts passed size, SHA-256 and `moli-users` access checks. Review at
candidate selection, before planning equilibration and before admitting
another reference case. The parent archives retain the wheels, frozen
inputs and byte-identical reference report. The desktop receipts omit
temporary input copies and debugging addresses.

```bash
set -eu
results="$root/candidate-results-3611a93c-20261226"
(
    cd "$results"
    echo '2a64294b9ecb23c2cb5c679fd82de426b4245738661b3f09548f2a3744ecd119  SHA256SUMS' | sha256sum -c -
    sha256sum --check --quiet SHA256SUMS
)
```

After the isolated setup above, run the following in task scratch on
Ixtlilton. It checks the parent and recipe hashes, resolves all 30
7U2Z inputs in a fresh directory, rejects three altered files, compares
the independent receipt and evaluation byte for byte, and checks the
desktop records, geometries and journals. It passed on the transferred
data. No search, desktop launch or minimization is needed for readback.

```bash
(cd "$scratch" && bash "$results/postread.sh")
```

## Private source selection

The original proposal for a private 0.5.0 tag was
[3611a93c32a621d0b0f1f2c7cb34d516d4687be7](https://git.uibcdf.org/MolI/bindingmt/commit/3611a93c32a621d0b0f1f2c7cb34d516d4687be7).
This commit has the [full Linux source run
and wheel identities](#integrated-source-and-wheels). The three subsequent
commits through [15a1fcec](https://git.uibcdf.org/MolI/bindingmt/commit/15a1fcec0a9fd497a3fe71bce8f23d0e22367c4a)
changed 21 paths, all under `devguide/`. That includes new research
recipes, so retain their individual revisions. The following check
also covers tests, packaging metadata and the add-on.

```bash
git diff --exit-code 3611a93c 15a1fcec -- . ':!devguide'
```

For the [35 Core criteria](../releases/0.5.0_candidate.md#core-evidence)
and [E1–E5 and the 181L comparison](../releases/0.5.0_candidate.md#extended-and-comparative-workflows),
read the original owners and producers alongside the [candidate table](#what-this-candidate-verifies).
The earlier experiments supply the original molecular and native-engine
evidence. E1–E3 retain their original receiving runs. The experimental
Reference and interface checks retain the scopes above.

### Repeat installation and host review

After the second turn a fresh isolated installation used the saved
wheels on the same Linux host. The [notebook receipt](../validation/data/candidate_2026-12-26/README.md#verify-the-notebook-evidence)
records four byte-identical JSON reports and all 18 installed H5BDM
test names. The test run passed with a single SMonitor assertion
rewrite warning. The 1IEP source mismatch still stops strict replay.
No new native search, preparation, minimization, build or full suite was
needed for this readback.

| Installed report | Observation | SHA-256 |
| --- | --- | --- |
| `panel.json` | 285 manifest entries and the relocated 2 Å evaluations for rows 0 and 12 | `fc43fdb9cdfde3dd8af46ee63caee10bc0564efa375e385d5086271a54fd9916` |
| `181l-readback.json` | 28 jobs, 70 poses, four named entries and the original summary | `e18417d8b704708686ab227e14fbf9f38412b3e602a83da72a7cdcc6411974d1` |
| `1iep-audit.json` | Both saved records, atom maps and the expected strict refusal | `246ad7c5c5012b85edeb849a413d843163705ed956f83603ab6ef1772725c6fb` |
| `views.json` | Six saved selections in Python | `d549bd62081afaab27e7695d58d5d12d32cbb508cd07e054381fca99c1026a2e` |

The [live JupyterLab review](../validation/data/candidate_2026-12-26/README.md#jupyterlab-walkthrough)
used those same wheels, the relocated files and one View. The initial
canvas needed a subsequent workspace selection. [BindingMT #70](https://git.uibcdf.org/MolI/bindingmt/issues/70)
owns the consumer retest after [MolSysViewer #410](https://git.uibcdf.org/MolI/molsysviewer/issues/410).
[BindingMT #76](https://git.uibcdf.org/MolI/bindingmt/issues/76) owns
the [interaction criteria](../pending_proposals/receive_docking_interaction_analysis.md#current-evidence-for-the-five-acceptance-criteria).
The geometry-only entry correctly showed zero interaction sets after
the switch, yet the open edit form still named the previous set and
filter. Check `records/xylene-studio.png` against `xylene-back.json`.
[MolSysViewer #411](https://git.uibcdf.org/MolI/molsysviewer/issues/411)
tracks this visual defect. No edit was submitted against the stale tag.

The notebook completed in 219.21 s using Mesa software rendering
after rejecting the earlier SwiftShader attempts. All 84 focused tests
passed again, covering the source preflight, panel diagnostics, viewer
protocol, result audit and reporting. The transferred receipt passed
the standard-library readback and all nine altered-input checks.
Ruff checked all 478 Python files, the report indexes were current
and MolSysSuite `c4ce9c80` verified 95 required paths and 719 support
files. BindingMT retains the 126 [manifest entries](../validation/data/candidate_2026-12-26/README.md#verify-the-notebook-evidence)
through the next viewer review. The scratch installation, browser
profiles and temporary study copies are disposable.

The installed version remains
`0.4.0+107.g3611a93c`. There is
no 0.5.0 tag, versioned artifact, new hosted CI result or public release
from this review. Keep the platform matrix and public support work in
the [release ladder](../RELEASE_MILESTONES.md#proposed-ladder).

### Viewer panel retest

**Both notebook cases passed in the first source retest.** The later
[private wheel check](#private-viewer-wheels) also counts widget requests.
[MolSysViewer PR 412](https://git.uibcdf.org/MolI/molsysviewer/pulls/412)
is open for provider review against `e9d18615`. The
[source change](https://git.uibcdf.org/MolI/molsysviewer/commit/0f5448ad11a303d05c969a759634fcdde58db987)
delivers pending navigation once after the first catalog and retires an
editor whose set, analysis or system has changed. The
[runtime commit](https://git.uibcdf.org/MolI/molsysviewer/commit/7f5339cfd2dbedd4322cf3675940f705fd567748)
contains the generated bundle. BindingMT kept the selected wheel and
MolSysMT source from the original receiving pair.

| Check | Evidence and limit |
| --- | --- |
| [First display](https://git.uibcdf.org/MolI/molsysviewer/issues/410) | The first cell opened all five rows. Position 4, rank 1 and frame 0 agreed with the saved association. No activation fallback ran. |
| [Interaction editor](https://git.uibcdf.org/MolI/molsysviewer/issues/411) | The live filter hid two hydrophobic contacts and preserved all five stored observations. After replacing the study and seeking to pose 4 and back, Studio showed an empty creation form and zero sets. |
| Provider checks | Three Python and three Node regressions failed on the base. The branch passed 108 focused Python cases, 466 reporting cases, 49 selected Node cases, TypeScript, scoped Ruff and the guide index. |
| Consumer checks | All 206 focused tests and 18 installed BindingMT H5BDM tests passed. Six reopened Python selections matched the live notebook and the original Qt records. The offline checks rejected nine altered baseline records and ten altered panel states. |
| BindingMT guide and resources | Ruff passed on 478 files, the guide indexes were current and both reporting tests passed again. MolSysSuite `c4ce9c80` verified 95 required paths and 719 support files. |

See the [replay and captures](../validation/data/candidate_2026-12-26/README.md#viewer-panel-retest).
The later [integrated viewer](#integrated-viewer) covers first display
and the editor on the accepted build. The earlier full Linux run, Qt session and
two-wheel result keep their original provider identities. This increment
ran no new Qt session, full suite, package build or hosted CI.

## Private viewer wheels

During the PR review the [original wheel](#integrated-source-and-wheels)
and MolSysMT `942c8483c` stayed fixed while the viewer changed.
The first private viewer wheel at `7f5339cf` opened the five rows, but
JupyterLab reported an anywidget initialization error. A separate
first-cell run recorded two requests and two mounts without the error.
The duplicate is reproducible. The cause of the intermittent error
remains uncertain.

[MolSysViewer 814280f6](https://git.uibcdf.org/MolI/molsysviewer/commit/814280f69fdbbcdba4a92c3558eaf293fc0b0ecb)
resolves the requested panel before asking Python to mount a widget.
The [runtime at 3cd17c6d](https://git.uibcdf.org/MolI/molsysviewer/commit/3cd17c6d299286583e0dc4de85623a120ef977ba)
is the revised head of [PR 412](https://git.uibcdf.org/MolI/molsysviewer/pulls/412).
See the [wheel hashes, captures and offline checks](../validation/data/candidate_2026-12-26/README.md#private-viewer-wheels).

| Scope | Observation |
| --- | --- |
| Controller | Two regressions failed before the change. All 54 selected Node cases passed afterwards, including entry, alternate, unknown and active panel destinations. TypeScript and 466 provider reporting tests passed. |
| Python | Both installed pairs passed the same 18 H5BDM checks and reopened each saved selection twice. With `3cd17c6d`, 206 focused BindingMT tests passed. The test session verified the installed origins of both packages and the add-on. |
| JupyterLab | One request and one mount opened the five-row table before the next cell. Position 4, rank 1 and frame 0 matched the reordered file. The filter left all five stored observations intact. After replacement the editor was empty and closed. No page errors or failed steps were recorded. |
| [Sabueso Qt](../validation/e4_qt_final_walkthrough.md#private-viewer-wheel) | All six selections reopened at frame 0. The two 3PTB files preserved the active pose at positions 4 and 1. All four 181L entries matched the Python and notebook observations. |
| Offline controls | The reader rejected 13 changes to navigation and selection and ten changes to activation and editing. |
| BindingMT guide | Ruff passed on 478 files. Both reporting tests passed again, the indexes were current and 21 changed links resolved. MolSysSuite `c4ce9c80` verified 95 paths and 719 support files. |

The PR branched from `e9d18615`. MolSysViewer `main` advanced to
[`978044ec`](https://git.uibcdf.org/MolI/molsysviewer/commit/978044ec9e12af22087643fd7469dc77c9828bf7).
A temporary export of Git's proposed tree passed 56 selected Node tests
and TypeScript. With the same build version, recompiling produced the
same JavaScript as Git's proposed combination. This check covered the
frontend only. Both installed pairs above used the PR branch.

The [integrated build](#integrated-viewer) supersedes this PR preview for
[first display](https://git.uibcdf.org/MolI/bindingmt/issues/70) and
[editor replacement](https://git.uibcdf.org/MolI/bindingmt/issues/76). No full suite
ran on these PR wheels. Hosted CI, a published dependency combination,
other platforms, tagging and release remain outside this check.
