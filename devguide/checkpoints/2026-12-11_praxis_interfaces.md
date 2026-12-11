# TIMs interface review on 2026-12-11

Start from the [comparison contract](../pending_proposals/mapped_interface_models.md)
and the [burial profile](../binding_interface_burial.md). BindingMT owns the
interface evidence. MolSysMT owns molecular operations. [Praxis #19](https://git.uibcdf.org/MolI/praxis/issues/19)
sets the scientific policy and reviews each hypothesis. TIMs independently reproduced both public routes at BindingMT
29d07625 and MolSysMT cafa97c5b. See [#101](https://git.uibcdf.org/MolI/bindingmt/issues/101)
and [#108](https://git.uibcdf.org/MolI/bindingmt/issues/108). The
[reference assessment](2026-12-11_reference_interface.md) and
[shape complementarity](https://git.uibcdf.org/MolI/bindingmt/issues/110) are separate studies.

## Offline replay

Use the [five shared originals](../shared_development_data.md) from #107.
TIMs owns the revision archive, SHA-256
`4a10cc1a945da759aa70ea1028b59d0c33c8cc2cc750b6c46847f8bd9e268845`.
The script reads two H5MSM members and the archived reviews directly. It
executes only tracked BindingMT code and the installed providers.

```bash
script=devguide/validation/data/template_complex_tims_2026-12-11/review_interfaces.py
archive="$HOME/repos@Projects/TIMs/devguide/evidence/revision_homodimeros_2026-12-11.tar.gz"
shared=/fast_data_2/MolI/bindingmt/local_data/tims-invariant-anchors-2026-12-11
python -B "$script" "$archive" --compare "$shared"
python -B "$script" "$archive"
python -B "$script" "$archive" --brute A0A1I7VC25
```

The six reconstructions verify the original maps and fitted pairs. The
retained coordinates agree with H5MSM to 1e-12 nm. Rows below use fixed A,B
roles and heavy atoms within 0.5 nm. RMSD is for B after fitting A using
common N/CA/C/O atoms. The retained proposal for each sequence is the
internal baseline. Four excluded models are diagnostic only.

| Query | Template | Group pairs | B RMSD (nm) | Shared with projected template |
| --- | --- | ---: | ---: | ---: |
| A0A1I7VC25 | 1TPD | 86 | 0 | 26 |
| A0A1I7VC25 | 1TCD | 98 | 0.19679005 | 27 |
| A0A1I7VC25 | 2JK2 | 122 | 0.19814841 | 78 |
| E0SA87 | 1TPD | 124 | 0.50256850 | 10 |
| E0SA87 | 1TCD | 89 | 0.24762214 | 13 |
| E0SA87 | 2JK2 | 103 | 0 | 44 |

A0A1I7VC25 has 77 common and 130 distinct pairs, E0SA87 has 70 and 147.
The single retained subsets have 86 and 103 respectively. Projection uses
only mapped template groups. Coverage differs among templates. Neither
frequency nor template agreement estimates a binding probability.

In the six-model replay with BindingMT source `e8a86405` and MolSysMT
`cafa97c5b319cbda4aaf33fd2d2559ddaf01bf09`, every pair in each query's
union was assessable in all three models. The script checks the lists of
observing models, the denominators on both sides of each baseline comparison
and each role against its archived copy. It independently selects N/CA/C/O
on the monomer and projects the ordered atoms through both original maps to
check the fit and measurement in both directions. Each retained subset
reports 1/1 per observed pair. This provides no independent corroboration.

## Surface evidence

On Ixtlilton, 240 sampling points, 0.14 nm probe, supplied heavy atoms,
6,400,000,000 worst-case evaluations and the default grid limit gave
13.06758654 nm² for A0A1I7VC25 and 14.75206951 nm² for E0SA87 (mean side).
The direct replay on the same `cafa97c5b` profile confirms the absence of H
before calculation. On reopening the results it checks mean side in Å²
against 1306.75865 for A0A1I7VC25–1TPD and 1475.20695 for E0SA87–2JK2
within 0.000005 Å². It requires only the molecular systems and explicit
participants, independently of how the poses were generated.
Both accelerated records reopened and passed context verification. The
paired A0A1I7VC25 run with MolSysMT 5e7703e57 measured 75.89 s brute force
and 2.13 s cell list for the public calculation, excluding save and read.
The serialized participants including per-atom areas and group contributions,
totals, numerical flags, context and probe were equal. A single warm process
on one host establishes a case measurement only.

## Execution and limits

Linux Python 3.14.10, one CPU, nice 10, 13 GiB available reserve, one native
worker. After an interrupted import during an edit of MolSysMT's build
namespace, validation used a clean source export of
`fd8c83ba518eac09d4817339909177f58705ba03` and native extension SHA-256
`0a0d24ae5f1c15c47eae91b22a089ff2f2f5f25a66762825437786f6e3e4a78a`
from the #107 profile. The replay passed on that composition. The 279
focused tests passed including template placement, comparison, contact,
burial, interface, JSON order, selection, argument, exception and reporting
contracts. The temporary dependency overlay supplied unyt and Vina.
Build versions in editable installs can lag the Python sources. Source
identities above take precedence for this receipt. No remote CI, full-suite
or release qualification is claimed.

The follow-up with `cafa97c5b` used the same native extension and limits.
Both offline routes passed, along with 32 tests in `test_template_complex.py`
and `test_reporting_protocol.py`. The partial-map control checks every
support row. A missing map excludes the affected model from the pair's
denominator and leaves the pair unassessable in that comparison.

A separate MolSysMT #737 check on the original models, with a diagnostic
0.04 nm vdW threshold, heavy atoms and exclusion through three bonds, found
28 atom overlaps in 8 group pairs for A0A1I7VC25 and 33 in 16 for E0SA87.
Limits of 0 and 10 witnesses preserved the full counts. This independent
observation leaves the original distance screen and coordinates unchanged.

With MolSysMT `3b7b8bcdf` and BindingMT `5f4a357a`, the full group axes
matched the sorted unique group indices of all witnesses on each side.
Limits 0, 1 and 10 preserved the axes obtained with an untruncated limit of
100. Reversing the selections exchanged the lists. There were six groups
per side for A0A1I7VC25 and eleven for E0SA87. Receipt in
[MolSysMT #737](https://git.uibcdf.org/MolI/molsysmt/issues/737).
