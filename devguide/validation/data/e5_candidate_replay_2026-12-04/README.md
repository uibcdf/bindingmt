# Exact-candidate replay of the saved 1IEP pair

The BindingMT wheel from candidate `a127e0db` produced the registered
1IEP reference and a control displaced by 30 Å on the x axis. A separate
installation of the same wheel received the relocated records after the
producer's temporary PDBQT and SDF files were removed. It restaged the
captured input bytes and used the strict replay routine. Both installations
used Vina 1.2.7, seed 42, exhaustiveness 1, one logical CPU and Pint nm/ps.
[Registration fixed before execution](registration.json) · [BindingMT #79](https://git.uibcdf.org/MolI/bindingmt/issues/79).

| Run | Poses in each installation | Near-native poses at 2.5 Å | Best positional RMSD |
| --- | ---: | ---: | ---: |
| Reference | 1 | 1 | 0.8968616 Å |
| Displaced box | 3 | 0 | 22.4833985 Å |

The heavy-atom RMSD used the 37 mapped PDBQT positions in the original
SDF frame, with no alignment or symmetry correction. Both arms had
zero maximum drift in scores, pose coordinates and reference RMSD.
The strict reader refused a changed code fingerprint and a permuted
source map before either control could enter Vina. The two executed
cells took 42.319 s and 42.821 s. This is a repeat of one externally
prepared case with unassessed chemical suitability.
[Original producer and historical receiving](../../e5_timed_replay_2026-11-07.md#completed-receiving-and-bounded-acceptance) ·
[Exact candidate receipt](receipt.json).

## Receive the records

Install the exact candidate wheel and pin Vina and the suite providers
as recorded. Stage the unshipped `bmt_test_support` files from this
candidate through the declared installed-test support mechanism.
Decompress the [reference record](reference.json.gz) and the
[control record](control.json.gz) into a new directory and compare both
compressed and decoded SHA-256 values with the receipt. In the staged
receiver, run the existing replay recipe.

```bash
python -m bmt_test_support.replay_1iep_pdbqt \
  --manifest reference.json --control-manifest control.json --report replay.json
```

The two manifests contain the original PDBQT and SDF inputs. The
independent receiving check requires the saved code fingerprint and
original map before it starts a search.
