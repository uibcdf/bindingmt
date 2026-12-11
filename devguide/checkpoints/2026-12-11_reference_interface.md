# Reference interface replay on 2026-12-11

[Public contract](../pending_proposals/reference_interface.md) ·
[BindingMT #109](https://git.uibcdf.org/MolI/bindingmt/issues/109) ·
[Praxis #19](https://git.uibcdf.org/MolI/praxis/issues/19)

## What was held out

The TcTIM model uses AF-P52270-F1 v6 and only 1TPD for placement.
The recipe opens the prepared 1TCD after generating this single candidate.
It uses 1TCD as the native reference for scoring, with no template
selection or optimization against it. This technical replay repeats a known
observation. Neither historical training independence nor prospective
blinding has been established. The second case deliberately translates
chain B of 1YCR by (0.1, −0.2, 0) nm as a non-TIM geometric control.

The [generator](../validation/data/template_complex_tims_2026-12-11/review_reference.py)
pins the ModelCIF to SHA-256
`5f33a9bc769eed6f07d4e775431d714137fbc7f5a0d1bfcf1609c79683d66c41`,
checks 1TPD and 1TCD against the [five-file collection](../shared_development_data.md)
and checks the MolSysMT 1YCR input against
`d8f23749da9ec22da2e17bb31c33803e3db6123233cd0404bdc005111196e7a3`.
All measurements use the heavy-atom systems. The generator saves and
reopens each H5MSM model with exact coordinates. It obtains invariant
identical pairs on the complete original axes for each allowed assignment.

## Results

| Model | Assignment | Recovered / native | Model pairs | Interface RMSD (nm) | B after A (nm) | A after B (nm) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| TcTIM | fixed | 104 / 116 | 116 | 0.08703996 | 0.19311740 | 0.17101495 |
| TcTIM | swapped | 104 / 116 | 116 | 0.08704008 | 0.19311556 | 0.17101076 |
| 1YCR | fixed | 39 / 48 | 46 | 0.08244355 | 0.22360680 | 0.22360680 |

Both TcTIM assignments remain available. Reversing their labels gives
no independent replicate. The 1YCR displacement norm is 0.22360680 nm.
These comparisons establish no biological admission threshold.

## External control

Run the [separate control](../validation/data/template_complex_tims_2026-12-11/dockq_reference.py)
in Python 3.12 with [DockQ 2.1.3](https://pypi.org/project/dockq/2.1.3/)
from source archive SHA-256
`50c4e2b4bced3bf865b12061ec0b56e23de1383dc70b445441848224f6c72c0d`,
NumPy 1.26.4, Biopython 1.85, networkx 3.4.2 and parallelbar 2.5.
Only this external program supplies the DockQ scores in `upstream.json`.
No runtime DockQ dependency is needed.

The writer initially refused nonfinite occupancy on rebuilt atoms. The
PDB export also used the repeated chain name on the two copies of the
monomer. On **export copies only**, the recipe sets occupancy to one and
B factors to zero and uses the unique chain IDs as names. It reopens each
PDB and checks chain IDs, atom names, residue names, chain and group indices,
and each Cartesian component within 0.000051 nm. The PDB files contain
export timestamps. The upstream receipt binds their exact bytes by SHA-256.

The verifier checks assignments, native, recovered and model contact counts
and Fnat exactly. It checks both RMSDs within 0.00001 nm after conversion
by PyUnitWizard. The largest observed deviation was 0.000000472 nm.
DockQ used A after B for equally long TcTIM chains and B after A for 1YCR.
DockQ's strict cutoffs differ from MolSysMT's inclusive boundaries. This
agreement applies to the three measured comparisons. It does not establish
equivalence at a threshold, on missing residues, or under automatic mapping.

## Retained comparison

The [implementation](https://git.uibcdf.org/MolI/bindingmt/commit/2fd2a2eb2dce44a6c80ed79977058812581fff8c)
and MolSysMT `3b7b8bcdf` were replayed from clean local Git checkouts
with versioningit stamps `0.4.0+61.g2fd2a2eb` and `0.24.0+89.g3b7b8bcdf`.
The focused 94 tests passed again in 22.43 s. The exact upstream input
bytes, models, maps, placement and outputs are in the shared
`reference-interface-2026-12-11/` directory under BindingMT `local_data/`.
The manifest records source hashes and file sizes. All 12 listed files
passed SHA-256 checks. The directories use mode 2770 and files 0660 with
group `moli-users`. Reopening both shared `model.h5msm` files and reusing
only the saved group maps and provenance against the original references
reproduced both complete `result.json` objects exactly.

```bash
output=/fast_data_2/MolI/bindingmt/local_data/reference-interface-2026-12-11
(
    cd "$output" || exit 1
    echo '3be1368a929c0475a833b7c502c502e3f511604ea26331b18f1ef19e633a01ca  SHA256SUMS' | sha256sum -c - &&
    sha256sum -c SHA256SUMS
)
python -B devguide/validation/data/template_complex_tims_2026-12-11/review_reference.py "$output"
```

## Reproduce

Use an empty task directory and the two environments above. The last
command also verifies an existing result directory offline.

```bash
scripts=devguide/validation/data/template_complex_tims_2026-12-11
output=$(mktemp -d)
root=/fast_data_2/MolI
af="$root/sabueso/local_data/validation/prediction-confidence-164-20261211/AF-P52270-F1-model_v6.cif"
shared="$root/bindingmt/local_data/tims-invariant-anchors-2026-12-11"
python -B "$scripts/review_reference.py" "$output" --monomer "$af" --shared "$shared"
"$dockq_python" -B "$scripts/dockq_reference.py" "$output"
python -B "$scripts/review_reference.py" "$output"
```

The focused Ixtlilton run used Python 3.14.10 and MolSysMT
`3b7b8bcdfb001ea38b4d10f5d7eb9a501701e367`, with the
[native extension](2026-12-11_praxis_interfaces.md#execution-and-limits)
used in the prior controls. One logical CPU, nice 10, one native worker and
a monitored 13 GiB available reserve applied to each cell. All 94 tests
passed in the selection below. No full suite, remote CI or release is claimed.

```bash
python -B -m pytest --receptor=llm -p no:cacheprovider \
    tests/test_interface_reference.py tests/test_template_complex.py \
    tests/test_argument_contracts.py tests/test_public_exceptions.py \
    tests/test_reporting_protocol.py
```

TIMs can now repeat this receipt from the public function. Scientific review
stays in Praxis. The separate [shape complementarity request](https://git.uibcdf.org/MolI/bindingmt/issues/110)
requires an independently verified provider.
