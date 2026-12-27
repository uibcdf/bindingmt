# Local Foldseek-Interface results for supplied dimers

[BindingMT #119](https://git.uibcdf.org/MolI/bindingmt/issues/119) ·
[Independent reference measurements](https://git.uibcdf.org/MolI/bindingmt/issues/109) ·
[Sabueso #183](https://git.uibcdf.org/MolI/sabueso/issues/183)

For new searches see the [27 December local runner](../interface_search_2026-12-27/README.md).

## What the user can do

**Replay the two native reports offline** with
`bmt.read_foldseek_interface_search`. This experimental function reads
local files only. It needs neither a Foldseek installation nor a service.
It never sends a query, downloads a database, selects a reference or
certifies a biological interface. The caller provides the provenance,
complete input inventories and native files. The reader checks the
two file digests. A separate [extraction report](#check-extraction-evidence)
can also bound the alignments and identify an empty extraction.
The reported executable and input PDB hashes remain
producer declarations. Use a trusted source for those declarations.

```python
import bindingmt as bmt

result = bmt.read_foldseek_interface_search(
    chain_tsv, complex_report, queries=queries, references=references,
    provenance=provenance, experimental=True,
)
for pair in result["comparisons"]:
    for i in pair["hit_indices"]:
        hit = result["hits"][i]
        print(hit["query"], hit["target"], hit["chain_pairs"],
              hit["complexqtmscore"], hit["complexttmscore"],
              hit["interfacelddt"])
```

[replay.py](replay.py) constructs these inputs, including the explicit
self control, and checks each comparison against the TIMs table.

* Key each dictionary by its exact native complex label, for example
  `1TPDbio1_A_B`. Values include the transport `sha256`, ordered
  `chain_ids` and a `source` with a `file` identifier. Preserve source
  paths as labels only. The reader never opens those paths.
* For a deposited assembly, keep its string `assembly` ID and two
  `copies` in transport order, each with `source_chain_id`,
  `operation_index` and `output_chain_id`. Names may repeat. The
  transport IDs must be distinct single alphanumeric characters.
  An assignment can reverse either side. Match IDs back to the
  inventory before using a copy.
* The provenance dictionary contains `version` (the full native
  version below or `11.b853a93` from Bioconda), `executable_sha256`, `chain_tsv_sha256`,
  `complex_report_sha256`, `parameters` and `status`. The supported
  profile has `threads=1`, `distance_threshold_angstrom=10` and
  `min_interface_residues_perchain=4`. Use `completed` or `truncated`
  only for a pair of coherent reports. A failed job or missing
  executable has no valid completion record.
* Limits are 16 MiB per ASCII report, 50,000 explicit combinations,
  50,000 assignments and 100,000 chain rows. The reader rejects unknown
  labels, missing or duplicate rows, incomplete assignments, mismatched
  digests, invalid vectors, nonfinite values, unsupported layouts and
  CIGARs inconsistent with the reported spans.

## Interpreting the result

`queries` and `references` retain the input metadata. `comparisons`
contains the full Cartesian product. A reported pair indexes every
assignment through zero-based `hit_indices`. A missing pair has an
empty list. With only the two native reports the status is
`no_reported_match` for a completed run or `indeterminate` for a
truncated run. The reader assigns no numeric
score to a missing row. A completed command need not find every
possible alignment.

`hits` retains the complex report order, one-based `row`, raw
`native_row`, string `assignment_id` and ordered `chain_pairs` in
query → target direction. The join key is the query, target and
assignment together. IDs recur across queries. The 14-column complex
report supplies the assignments. The chain TSV has empty qchains and
tchains in this profile. Its labels identify the two rows to check.
The reader keeps both score precisions. The TM comparison allows
5.51 × 10⁻⁵ for the different printed precisions. LDDT and coverage
must agree exactly for this profile.

`complexqtmscore` and `qcomplexcoverage` are query-directed.
`complexttmscore` and `tcomplexcoverage` are target-directed.
They and `interfacelddt` are dimensionless. Each alignment keeps the
native label pair, one-based TSV line, scores, CIGAR and one-based
inclusive spans on the **extracted interface**. Full-chain
`residue_correspondence` remains `unresolved`. The CLI files do not
supply a checked back-map. Never use these positions as MolSysMT
group indices or as a ready correspondence for reference assessment.

## Local qualification on 15 December 2026

The TIMs source package `homologos_pk_wb_2026-12-15.tar.gz` has SHA-256
`c60f8a0cce9f04fb56c0a419d91f55fccf32936b7930bf8be8f6c4e04ee1188b`.
Its separate `foldseek_interfaces_2026-12-15.provenance.json` has SHA-256
`b723dc4e740a29e8aa91328f6e172c000fa15e021b8808337eeac76bbdd2d890`.
TIMs retains the sources under its project evidence directory.

On Ixtlilton we checked 41 PDB digests, including the byte copy of
1TCD assembly 1 under `queries/control.pdb`. We ran the already
supplied Linux AVX2 executable for Foldseek 11-b853a93 with version
`b853a934220a12e4a1815dbc7640b88dc9f17c75` and binary SHA-256
`02838cb23c28ba740dcc613e364410092921e6f31135095f0c40050cd6c27fe4`.
The command used fresh local output and scratch paths. Both reports
matched TIMs byte for byte. No remote request was made.

```bash
"$FOLDSEEK" easy-interfacesearch queries refs fold/lote fold/tmp \
    --threads 1 -v 2 --distance-threshold 10 --min-interface-residues-perchain 4 \
    --format-mode 4 --format-output query,target,qchains,tchains,complexqtmscore,complexttmscore,interfacelddt,qcomplexcoverage,tcomplexcoverage,complexassignid,qstart,qend,tstart,tend,cigar
```

The reader matched all 310 TIMs rows from 31 queries and ten references.
It linked 420 chain alignments to 210 assignments and preserved 100
unreported comparisons. Self scores were all one. The 1TCD → 1TPD
complex scores were 0.93725, 0.97400 and 0.971 in query TM, target TM
and interface LDDT order. The 2JK2 assignment reversed A/B. The two
5ZFX entries retained A/B and C/D independently. These are retrieval
controls. Interface size differs between the retained and missing
examples, which precludes a general admission threshold here.

### Why execution remains separate

Two additional local searches produced **byte-identical empty reports**.
Both exited successfully with a TSV header only and a zero-byte
complex report. One used 1TCD with chain B translated by 30 nm. The
other used the two `tccrystals` controls against the same 1TCD target.
A separate `createdb → createdimerdb → createinterfacedb → convert2fasta`
pass with matching extraction settings found no sides for the separated
control and lengths 5/9 and 5/10 for the other two. The native pair
alone cannot distinguish an absent interface from a short extracted
interface without a hit. The final TIMs interface FASTA covers 62
query sides, including those without hits.

[transport.py](transport.py) exercises MolSysMT `dcf3f8c54` on
1TCD and 1TPD assembly 1 and the archived PK placement-1 seed 732.
In 1TPD the two copies have chain name A and operations 0 and 1.
Explicit `pdb_chain_id="chain_id"` recovers both labels A/B.
The original model has 124 missing heavy-atom occupancies. The strict
PDB conversion correctly refuses them. For this one-state case,
MolSysMT combines the extracted topology and chemical states with a
coordinates-only Structures copy. The resulting 3920 ATOM records
match TIMs exactly, with the original coordinates, occupancies and
H5MSM bytes preserved. Transport placeholders are not observations.

The [27 December runner](../interface_search_2026-12-27/README.md)
now captures both inventories separately and replays the native files.
The original controls above remain a separate producer.

## Check extraction evidence

Use the optional `extraction_report` argument on development sources
from 27 December. Supply its independently recorded SHA-256 in the
search provenance. Omitting both preserves the exact 0.1 result.
A declared digest requires the corresponding file. With the file,
the result schema is `bindingmt.foldseek_interface_search@0.2` and
`result["extraction"]` preserves the validated report.

```python
result = bmt.read_foldseek_interface_search(
    chain_tsv, complex_report, queries=queries, references=references,
    provenance={**provenance, "extraction_report_sha256": expected_sha256},
    extraction_report=report_path, experimental=True,
)
for pair in result["comparisons"]:
    if not pair["hit_indices"]:
        print(pair["query"], pair["target"], pair["status"])
```

The report is a local UTF-8 JSON object, at most 16 MiB, with unique
keys. Use `schema="bindingmt.foldseek_interface_extraction@0.1"`,
`status="completed"` and the same `version`, `executable_sha256` and
`parameters` as the native search. Include `queries`, `references` or
both. Each supplied dictionary must cover every label in that role.
Omit a role when its extraction is unavailable. Unknown fields, partial
inventories and failed or truncated extractions are refused.

Each label maps to one of these two records. The examples use the
transported PDB digest for the corresponding label.

```python
short = dict(pdb_sha256=pdb_digest, status="extracted", chain_lengths={"A": 5, "B": 9})
empty = dict(pdb_sha256=other_digest, status="empty", chain_lengths={})
```

Lengths count extracted residues per transport chain. Both chain IDs
must match, with integer lengths of at least four for this profile.
The same transported bytes must have consistent lengths across roles.
An empty record explicitly declares that extraction produced no sides.
Never generate an empty record from a missing hit or an absent file.
The reader checks the bytes of the report and its agreement with the
declared PDB identities. It cannot independently verify the producer's
extraction or recover a full-chain residue map.

| Search and extraction | Comparison |
| --- | --- |
| Reported assignment | `reported`. Each supplied side must cover its one-based inclusive span, following the native assignment even when reversed. An empty side or overrun rejects the input. |
| Missing pair in a truncated search | `indeterminate`. The separate extraction observation remains available. |
| Missing pair in a completed search, explicit empty on either side | `no_interface_extracted` under this extraction profile. This says nothing about biological binding. |
| Other missing pair in a completed search | `no_reported_match`. No score or cause is inferred. |

### Replay the TIMs extraction record

The [verification script](check_extraction.py) checks the original five
files, runs the original replay, and reconstructs the 31 query records
from `exportacion.json` and the two `extracted_*` columns in
`interfaces.csv`. All ten rows for each query must agree. It uses
neither hit counts nor alignment endpoints to estimate lengths.
Run from the BindingMT checkout with `MolI_dev@3.14`.

```bash
set -eu
root=/fast_data_2/MolI/bindingmt/local_data
base="$root/foldseek-interface-replay-20261215"
record="$root/foldseek-interface-extraction-20261227"
(
    cd "$record"
    echo 'd65861cc08c99dcc7a8696a3d41aca223747a62166d4453625dbbb14548f7345  SHA256SUMS' | sha256sum -c -
    sha256sum -c SHA256SUMS
)
python -I -B devguide/validation/data/interface_search_2026-12-15/check_extraction.py "$base"
```

Use `--output` with a new local path to write a reproducible copy of
`queries.json`. The retained file has 7,022 bytes and SHA-256
`58a8dd4019a0d9551c10622f89236e5363e548e3b645efaa8051240f2685b39a`.
BindingMT checked both [shared mounts](../../../shared_development_data.md)
and group access. Retain this query-only receipt with the original
inputs. The [independent comparison](../interface_search_2026-12-27/README.md#repeat-the-controls)
uses a different binary for the ten reference extractions.

On 27 December all 310 comparisons, 210 assignments and 420 chain
alignments matched the original reader. The 100 missing pairs came from
ten queries that each had two extracted sides. Marking the same search
truncated changed those 100 statuses to `indeterminate`. In a separate
control the script filters the original rows to 1TCD and uses the
byte-identical query copy to check both roles. It confirms 21 assignments,
42 chain alignments and ten missing pairs. This control does not supply
independent target measurements for the full panel. Empty extractions
are exercised by reader tests. No native job ran during this replay.
See the [implementation and local checks](../../../archive/local_interface_search.md).

## Replay on Ixtlilton

The [shared store](../../../shared_development_data.md) retains only the
five files needed for the reader. No PDB, H5MSM or executable is required.

```bash
base=/fast_data_2/MolI/bindingmt/local_data/foldseek-interface-replay-20261215
(
    cd "$base" &&
    echo '76fcfe96fbec701edc2de93b66644849d6c3ad7791c57bc35842331f00b15570  SHA256SUMS' | sha256sum -c - &&
    sha256sum -c SHA256SUMS
) || exit 1
python devguide/validation/data/interface_search_2026-12-15/replay.py "$base" "$base/provenance.json"
```

The local qualification used Python 3.14.10 with MolSysMT
`dcf3f8c54bf96e4566d0d6162a41e636764b51a9` for transport, one logical
CPU at low priority and a monitored 16 GiB reserve. The native MolSysMT
extension was reused with SHA-256
`0a0d24ae5f1c15c47eae91b22a089ff2f2f5f25a66762825437786f6e3e4a78a`.
Its original build revision is unknown. The shared replay and 135
directed tests passed, including the new reader, public errors, argument
contracts, reference assessment, same-axis and template controls and
reporting. No hosted CI, full suite, live service or other executable
revision was tested.

To repeat the optional transport check, use the original TIMs evidence
directory as `e` and verify its `insumos.sha256` from the source package
first. The strict occupancy error is an expected control. Retire the
temporary copies after use.

```bash
scratch=$(mktemp -d)
tar -xzf "$e/controles_homodimeros_2026-12-14.tar.gz" -C "$scratch" \
    --strip-components=5 ./entradas/evidence/extended-capture/coordinates/1TCD.bcif.gz \
    ./entradas/evidence/extended-capture/coordinates/1TPD.bcif.gz
tar -xOf "$e/perfiles_pk_wb_2026-12-15.tar.gz" \
    ./salidas/original/pk/placement-1/732/modelo.h5msm > "$scratch/modelo.h5msm"
python devguide/validation/data/interface_search_2026-12-15/transport.py \
    "$scratch" "$scratch/modelo.h5msm" "$scratch/negative"
```
