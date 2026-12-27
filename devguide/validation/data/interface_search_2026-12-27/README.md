# Run a local Foldseek-Interface search

[BindingMT #119](https://git.uibcdf.org/MolI/bindingmt/issues/119) ·
[Implementation and local checks](../../../archive/local_interface_search.md) ·
[Offline file contract](../interface_search_2026-12-15/README.md) ·
[Reproduce the controls](verify.py)

Use this experimental route to retrieve candidates from a small,
explicit collection of dimers. BindingMT runs the local program on
temporary PDB copies. It neither installs a tool nor contacts a service.
Reference selection, exclusions and interpretation belong to the caller.
[Sabueso #183](https://git.uibcdf.org/MolI/sabueso/issues/183) owns external
catalogs. A high score alone does not validate a biological interface.

## Inputs and execution

Use a trusted local Foldseek 11-b853a93 CPU executable on `PATH` on a
POSIX host. The optional DepDigest entry has a Bioconda route for
`foldseek` and disables PyPI. Check availability separately from actual
execution. The [pinned gate](#repeat-the-controls) verifies the selected
binary by SHA-256 before the first native step.

Pass 1–32 named entries per role. Use a stem of at most 64 ASCII
letters, digits, underscores or hyphens, starting with a letter or digit.
Each entry supplies one MolSys with a single structure and two protein
chains. Prepare the desired assembly or selections with MolSysMT before
calling. Keep the chain IDs distinct, one letter or digit each. Chain
names may repeat. The source file is an identifier. BindingMT never
opens it. For example, given two local MolSys objects and the matching
assembly report for 1TPD, run

```python
from pathlib import Path
import bindingmt as bmt

out = Path("local-search")  # New directory in an existing parent
result = bmt.run_foldseek_interface_search(
    out,
    queries={"model": {"molecular_system": proposed, "source": {"file": "model.h5msm"}}},
    references={
        "ref": {
            "molecular_system": assembly_1tpd,
            "source": {
                "file": "1TPD.bcif.gz",
                "assembly": "1",
                "copies": [
                    {"source_chain_id": "A", "operation_index": 0, "output_chain_id": "A"},
                    {"source_chain_id": "A", "operation_index": 1, "output_chain_id": "B"},
                ],
            },
        },
    },
    timeout_seconds=120,
    experimental=True,
)
for pair in result["comparisons"]:
    print(pair["query"], pair["target"], pair["status"])
    for i in pair["hit_indices"]:
        hit = result["hits"][i]
        print(hit["chain_pairs"], hit["complexqtmscore"], hit["complexttmscore"])
```

The caller supplies the copy declarations from the MolSysMT report.
BindingMT checks them against the output IDs and preserves the source
chain indices on the supplied system. See [verify.py](verify.py) for
assembly construction and verification against an independent inventory.

MolSysMT selects protein heavy atoms and exports the primary coordinates
with `pdb_chain_id="chain_id"`. Use at most 99,999 selected atoms per
dimer. Alternate sites can produce extra ATOM records. Constructing a
single-site Structures copy preserved all ten reference hashes,
including 1MO0 and 3KRS. Nonfinite coordinates are rejected. If either
occupancies or B factors are incomplete, both are omitted on the copy.
The `observation_fields` flag records that decision. PDB placeholders
do not represent observations. Retain the original systems separately.

The extraction and search share the same profile of one CPU thread,
10 Å and at least four interface residues per chain. All native commands
share one timeout of 1–600 seconds after transport. The output records
the commands and binary digest. Give the process its own resource
limits for memory and disk. A trusted local executable and writable
scratch are required. Existing output directories are refused.

## Interpret and reopen a completed run

Inspect `queries`, `references`, `extraction`, `comparisons` and `hits`.
The native command reads the two directories and writes `hits` and
`hits_report`. For each role a separate sequence of `createdb`,
`createdimerdb`, `createinterfacedb` and `convert2fasta` preserves
chain lookups, dimer lookups and FASTA. The reader checks the hashes
of the paired results and `extraction.json`. The qualification script
also verifies the PDBs and the raw extraction files against `run.json`.
Trust or independently pin that metadata before replay.

```python
import json

saved = bmt.read_foldseek_interface_search(
    out / "hits",
    out / "hits_report",
    extraction_report=out / "extraction.json",
    **json.loads((out / "run.json").read_bytes()),
    experimental=True,
)
assert saved == dict(result, route="saved_local_reports")
```

| Observation | Meaning |
| --- | --- |
| `reported` | All reported assignments index directional hits. Keep competing assignments. |
| `no_interface_extracted` | The completed extraction saw both input chains and no interface on at least one side. |
| `no_reported_match` | Both extractions succeeded with interfaces and the completed search returned no assignment. |
| `indeterminate` | A missing comparison in explicitly truncated saved reports. A local timeout never produces a completed record. |
| `bmt.exceptions.LibraryNotFoundError` | The optional executable is absent. Replay stays available. |
| `ArgumentError` or `CapabilityMismatchError` | Invalid inputs or unsupported provider version. |
| `FoldseekOutputError` | A successful command produced incomplete or incoherent evidence, including unmappable labels. Inspect the stage and cause. |
| `subprocess.TimeoutExpired` or `CalledProcessError` | Shared deadline exhausted or nonzero exit. The timeout terminates the local command group. Native file and launch errors retain their original types. |

A missing match has no numeric score. The two TM scores and coverages
are directional. Interface LDDT is dimensionless. The one-based inclusive
spans and CIGAR index **extracted interfaces**. The original residue
map stays unresolved. An explicit validated correspondence is required
before [reference assessment](https://git.uibcdf.org/MolI/bindingmt/issues/109).

## Repeat the controls

From the BindingMT checkout with `MolI_dev@3.14`, verify both receipts
and replay offline. The script checks the older manifest internally.

```bash
set -eu
data=/fast_data_2/MolI/bindingmt/local_data
base="$data/foldseek-interface-replay-20261215"
record="$data/foldseek-interface-local-20261227"
verify=devguide/validation/data/interface_search_2026-12-27/verify.py
(cd "$record" && echo '833dd527c1f69e60223464380fe7c4f159621769fe728c9673827c9444645742  SHA256SUMS' | sha256sum -c - && sha256sum --quiet -c SHA256SUMS)
python -B "$verify" "$base" "$record/native"
```

For a new live check, use a fresh destination in task scratch and the
same single-CPU resource controls. The Linux x86_64 Bioconda package
`foldseek-11.b853a93-he833c27_0.conda` had SHA-256
`94b5b8b6fa0f94b94fe098c87802c6a7d8060a1a7068c23703cf72d71b16f5e7`.
Its isolated `bin/foldseek` reported `11.b853a93` and SHA-256
`07c2d2c00b2304c45e3bbcb05c3af07a96ee22c609516294803ff71e4dc31e48`.
The gate rejects a missing or different executable. No binary is
distributed with the data or installed by the API.

```bash
python -B "$verify" "$base" "$scratch/new-search" --live "$record/raw"
```

The 27 December control used eight BCIF files from
`https://models.rcsb.org/{pdb_id}.bcif.gz`. The manifest records their
individual digests and the exact producer files. MolSysMT checkout
`942c8483cfcd63ad5dc864c6caf76323359f27c1` reproduced all ten
transport PDB digests, atom counts, chain identities and ordered copies.

| Query against ten references | Extracted lengths | Outcome |
| --- | --- | --- |
| 1TCD assembly 1 | 54 and 52 | Ten hits. All ten complex rows and twenty chain rows matched the original control byte for byte. |
| Same assembly with chain B shifted by 30 nm | Empty | Ten comparisons with no extracted interface. |
| Synthetic pair of 20-residue fragments with a missing occupancy | 20 and 20 | Ten unreported matches. The missing observation and original control coordinates were unchanged. |

The self scores were 1. The 1TPD query TM, target TM and interface LDDT
were 0.93725, 0.97400 and 0.971. The 2JK2 assignment reversed the chains.
5ZFX assemblies 1 and 2 retained A/B and C/D separately.

The older TIMs search used a different executable digest. The gate
compared all 420 historical alignments against the 31 independent
query extractions and ten newly measured reference extractions.
All spans fit their assigned sides. This compares two producers.
The old reports, their 210 assignments and 100 missing pairs remain
unchanged. No new search of the 30 historical models was needed.
