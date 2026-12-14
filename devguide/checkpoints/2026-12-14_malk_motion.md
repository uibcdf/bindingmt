# MalK closure and opening of the original contacts, 2026-12-14

**The two measurements give opposite signs.** In the primary closed
dimer the nucleotide-binding domains move 1.351 nm closer together.
The 53 original contact pairs move 0.088 nm farther apart on average.
For this dimer the mean distance of the original pairs cannot serve as
a global measure of closure. Keep the two distances and the identities
of gained and lost pairs separate.

## Design and source structures

The [design](../pending_proposals/interface_mechanical_response.md#malk-contraction-control-design-fixed-on-december-14)
was posted to [BindingMT #102](https://git.uibcdf.org/MolI/bindingmt/issues/102)
after verifying axis feasibility and before measuring motion. The
[experimental structures](https://doi.org/10.1016/j.molcel.2003.08.004)
establish a closure of the nucleotide-binding domains (NBDs) in isolated
MalK. We kept the [S100A6 contact definition](2026-12-14_s100a6_motion.md)
and specified an independent domain measurement before computing either.

| Entry | State | Resolution | Assemblies in order |
| --- | --- | ---: | --- |
| [1Q1E](https://www.rcsb.org/structure/1Q1E) | Open, nucleotide-free | 2.90 Å | 1 (A, B), sole reference |
| [1Q1B](https://www.rcsb.org/structure/1Q1B) | Semi-open, nucleotide-free | 2.80 Å | 1 (A, B), 2 (C, D) |
| [1Q12](https://www.rcsb.org/structure/1Q12) | Closed, ATP-bound | 2.60 Å | 1 (A, B), 2 (C, D) |

Assembly 1 of 1Q12 was the primary comparison. The other assemblies
control sensitivity to the choice of crystallographic copy. These
static observations come from one study and share one reference. Their
order describes geometry. It does not measure a pathway or a rate.

MolSysMT read the RCSB assemblies and selected only protein heavy atoms,
excluding ligands, water and ions. The deposited state labels still
identify the observations. No preparation, relaxation or PBC was used.
All ten chains matched exactly in residue identity and ordered atom
names at author positions 4–370. Each dimer has 5,706 selected atoms and
734 Cα positions. The atom indices refer to the converted input. The
saved per-copy list of 2,853 atom identities applies to both copies.

For fixed order, assign the first source chain to open chain A and
the second to B. Exchange these assignments for the second comparison.
Keep both. BindingMT `assess_interface_against_reference` supplies the
contact maps and both N/CA/C/O partner fits. A separate MolSysMT
`least_rmsd_fit` on all 734 paired Cα atoms supplies the displacement
u after joint alignment. The reader replays each rigid transform.

## Two coordinates

- **Q** is the mean Cα distance over residue pairs in contact in 1Q1E.
  At least one interchain heavy atom pair must be within the chosen
  cutoff. The same original pairs enter all subsequent distances, even
  when a contact is lost. The primary cutoff is 5 Å. Rebuild the original
  set at 4.5 and 5.5 Å as sensitivity checks.
- **D** is the separation of the unweighted NBD Cα centroids. We use
  the [domain boundary at residue 235](https://pmc.ncbi.nlm.nih.gov/articles/PMC1312379/)
  and the 232 observed positions 4–235 in each chain. MolSysMT computes
  the centroids. The saved Cα coordinates provide a second calculation.
  Residues 236–370 form the observed regulatory part.
- Increases are positive. For each coordinate the tangent is its gradient
  at 1Q1E dotted with u. This linearity check requires the measured
  endpoint. For both distances the exact change bounds the tangent from
  above along this straight displacement.

| Entry and assembly | D (nm) | ΔD (nm) | ΔQ fixed / swapped (nm) | Final contacts | Retained fixed / swapped | Gained fixed / swapped | New NBD–NBD pairs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1Q1E 1 | 4.16654 | 0 | 0 / 0 | 53 | 53 / 53 | 0 / 0 | 0 |
| 1Q1B 1 | 3.33514 | −0.83141 | +0.09552 / +0.09557 | 56 | 34 / 35 | 22 / 21 | 5 |
| 1Q1B 2 | 3.32427 | −0.84228 | +0.10241 / +0.10267 | 50 | 34 / 35 | 16 / 15 | 4 |
| 1Q12 1 | 2.81595 | −1.35059 | +0.08843 / +0.08934 | 94 | 38 / 39 | 56 / 55 | 42 |
| 1Q12 2 | 2.81566 | −1.35088 | +0.08842 / +0.08931 | 95 | 38 / 39 | 57 / 56 | 42 |

Only 6 of the 53 original pairs connect the two NBDs. In each closed
assembly 44 contacts connect those domains, including 42 new pairs that
cannot enter the original Q. The signs persist across contact cutoffs
and copy orders. The ranges below include both assemblies and orders
for each state.

| Cutoff | Reference pairs | NBD–NBD | Semi-open ΔQ (nm) | Closed ΔQ (nm) |
| ---: | ---: | ---: | ---: | ---: |
| 4.5 Å | 40 | 5 | +0.0852 to +0.0937 | +0.07709 to +0.07710 |
| 5.0 Å | 53 | 6 | +0.0955 to +0.1027 | +0.0884 to +0.0893 |
| 5.5 Å | 73 | 8 | +0.0845 to +0.0906 | +0.0772 to +0.0780 |

For 1Q12 assembly 1 in fixed order, the tangent gives −1.35877 nm
for D and +0.02936 nm for Q. The sign discrepancy is present even in
the first-order changes. The joint Cα RMSD is 0.71658 nm. The mean of
the original contact distances increases most in the semi-open state.

### Where the positive change comes from

After observing the opposite signs, we partitioned the original 53 pairs
by domain membership. No contact was added or removed from Q. For the
primary fixed-order 1Q12 assembly the contribution is the sum of the
changes within each class divided by 53. The class mean uses
the size of the class as its denominator.

| Original pair class | Count | Mean change in the class (nm) | Contribution to ΔQ (nm) |
| --- | ---: | ---: | ---: |
| One NBD and one regulatory domain | 33 | +0.10952 | +0.06819 |
| Two NBDs | 6 | +0.25769 | +0.02917 |
| Two regulatory domains | 14 | −0.03382 | −0.00893 |

Even among the six original NBD pairs, four distances increase and two
decrease. The six pairs give a limited view of two domains that together
contain 464 observed residues. Restricting Q to just those six would
still give the wrong sign for their centroid separation.

## Direction of the response

The two loads use only the open structure and the prior definition of
closure. Both have zero net force and torque. They are normalized model
coefficients without a physical force scale.

- The **contact load** is −∇Q. It pulls the Cα endpoints of each original
  pair together along their connecting line, with equal weight per pair.
- The **domain load** is −∇D. It distributes opposite coefficients along
  the line between the two NBD centroids, equally across the 232 Cα nodes
  on each side. All other coefficients are zero.

ElastNetMT solved connected unit-spring anisotropic networks without
PBC. The 12 and 15 Å networks had 10,689 and 18,941 edges respectively,
six rigid modes and 2,196 positive modes. Use the first 20, first 50 or
all positive modes for both loads. The earlier outward contact trials
are preserved under `networks[cutoff].windows[window].phi`. The two
response vectors used below point along the network response to each
**inward** load. We compare each with the observed u by signed cosine.
The raw direction uses the load alone, before applying the network.


| Observation | Network | Contact response cosine | Domain response cosine | Raw domain load cosine |
| --- | --- | ---: | ---: | ---: |
| Semi-open | 12 Å | +0.001 to +0.019 | 0.794 to 0.822 | 0.691 to 0.703 |
| Semi-open | 15 Å | −0.009 to +0.056 | 0.807 to 0.832 | 0.691 to 0.703 |
| Closed | 12 Å | −0.027 to −0.001 | 0.867 to 0.870 | 0.7536 to 0.7538 |
| Closed | 15 Å | −0.021 to +0.029 | 0.879 to 0.883 | 0.7536 to 0.7538 |

The table gives ranges over both assemblies, both copy orders and the
three mode windows. The raw contact load gave cosines between −0.021
and −0.006. The domain response scored higher than the contact response
in all 48 matched settings. These are repeated comparisons within one
dimer. The prior domain definition already gives substantial agreement.
Relative to that raw direction the network added 0.101 to 0.129 in
cosine across the grid. The score cannot be attributed to the network
alone.

The first 20 modes span 83–87% of the squared displacement toward
the semi-open structures and 89–91% toward the closed structures. The
first 50 span 89–92% and 94–95% respectively. Spanning a displacement
allows arbitrary coefficients. The full nonrigid subspace contains the
jointly fitted displacement by construction.

The direction of closure and the domain labels are prior inputs to this
comparison. A positive cosine tests directional agreement given that
information. It does not infer a binding event, its energy, the scale of
the displacement or the correct partners from the open structure.
The contact load cannot stand in for motion of two declared domains.
In particular, an increase in Q alone is insufficient evidence of
global opening.

## Evidence and offline replay

Use `malk-interface-motion-2026-12-14/` in the [shared data area](../shared_development_data.md).
The directory and subdirectory have mode 2770 and files have mode 0660
under `moli-users`. BindingMT owns this evidence. Review at retirement
of the control or a change of data population.

- `inputs/` contains the five RCSB assembly mmCIF downloads.
- `1q1e-assembly1.json` records the open atom and Cα maps, contact sets,
  network diagnostics, directional trials and Ackredit records.
  `open-12.npz` and `open-15.npz` contain the first 50 modes, full
  eigenvalues and all six response vectors per network. The full
  eigenvector matrices were checked during the solves and discarded.
- Each other assembly JSON carries a link to the open result by SHA-256,
  the two sets of ordered fit pairs, transforms, source and mapped
  coordinates, and the complete BindingMT reference assessment.
- `summary.json` includes per-pair changes in open contact order and
  `partition_exploratory` for each comparison. For example, read
  `comparisons["1q12-assembly1-fixed"]["responses"]["12/20"]` for the
  first closed structure, 12 Å and 20 modes.
- `sources.json` records producer and helper hashes, source and native
  revisions, input URLs, runtime versions and cell resources.

Read the scripts from this report's commit. Run the scientific commands
serially with the [local resource policy](../local_development_resources.md).
The Ixtlilton run used the MolI_dev@3.14 interpreter (3.14.10), one
logical CPU (13 on Intel Xeon E5-2630 v4), nice 10, single-threaded
libraries and a monitored 13 GiB reserve. The lowest available RAM across the
14 production and replay cells was 46,723,392 KiB.
The longest cell ran for 47.676 s against a 119 s cap. No resource
interruption occurred. The frozen source versions and distribution
stamps were prepared separately from the working copies.

| Library | Runtime revision |
| --- | --- |
| BindingMT | `932849a4aebcc9bc5c1ff27a0b719c155b32affc` |
| MolSysMT | `db49e9a3ea3f8cf5289bdbd37b69147016319b93` |
| ElastNetMT | `fe78fcf995776a97b733b0f68d2a8f25cb1f499e` |
| Ackredit | `7b4814d2811a1e8e084db0dcd43056cc933617d3` |

From the repository root, check the manifest and print the eight
comparisons in a terminal. Only NumPy is needed for the reader.
Use the recorded numerical stack for exact comparisons. Keep Python
assertions enabled.

```bash
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export NUMBA_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 RAYON_NUM_THREADS=1
export PYTHONDONTWRITEBYTECODE=1
study=devguide/validation/data/template_complex_tims_2026-12-11
saved=/fast_data_2/MolI/bindingmt/local_data/malk-interface-motion-2026-12-14
(cd "$saved" && echo '7b14ed54edbfab785de1a8bfec9b52c3e845afb47a25038de65d225453250674  SHA256SUMS' | sha256sum -c - && sha256sum --quiet -c SHA256SUMS)
python "$study/check_malk_motion.py" "$saved" --check
```

To recalculate the evidence, keep the variables above, use the pinned
libraries and choose fresh scratch. Solve the open input first.

```bash
work=$(mktemp -d)
ln -s "$saved/inputs" "$work/inputs"
for entry in 1q1e-assembly1 1q12-assembly1 1q12-assembly2 1q1b-assembly1 1q1b-assembly2
do
    python "$study/malk_motion.py" "$work" "$entry"
done
python "$study/check_malk_motion.py" "$work" > "$work/summary.json"
python "$study/check_malk_motion.py" "$work" --check
for file in "$work"/1q*-assembly*.json "$work"/open-*.npz "$work/summary.json"
do
    cmp "$saved/$(basename "$file")" "$file"
done
```

The full repeat matched all eight result files byte for byte on the
same stack. The post hoc partition left every original field unchanged.
On other stacks, check maps and counts exactly, then compare the
observables and reconstructed responses with explicit tolerances.
Eigenvector signs can differ. Release scratch after review.

## Checks and handoff

The offline reader verified the summary, projected contacts, domain
centroids, correspondence, transforms, truncated modal reconstructions
and full-response projections onto the 50 saved modes. Four geometry
controls covered expansion, contraction, zero displacement and common
translation. Four damaged copies were rejected after truncating atom
identities, coordinates, fit pairs or recovered contacts.

The focused run passed 63 tests. A temporary test-only overlay supplied
unyt 3.1.0, SymPy 1.14.0 and mpmath 1.3.0 for the
[known environment gap](2026-12-11_audit.md). The scientific run used
the default nm and ps policy. No full suite or remote CI was run.

```bash
python -m pytest --receptor=llm -p no:cacheprovider tests/test_interface_contacts.py tests/test_interface_reference.py tests/test_interface_ensemble.py tests/test_reporting_protocol.py
```

BindingMT keeps [#102](https://git.uibcdf.org/MolI/bindingmt/issues/102)
experimental. For [Praxis #21](https://git.uibcdf.org/MolI/praxis/issues/21)
review the observable, ordered selection and reference population
alongside the contact counts. Preserve the disagreement between local
contact separation and domain closure in any downstream interpretation.
This study leaves the public API and admission rules unchanged.
