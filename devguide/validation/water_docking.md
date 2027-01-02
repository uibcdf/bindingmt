# Water in small-molecule docking

The [transfer checkpoint](../checkpoints/2027-01-01_water_transfer.md) records
the broader 7U2Z region and the native 1IEP preparation. The new
ligand outcomes remain pending at that checkpoint.

[Choose and test one water](../../examples/binding_cases/water_recovery.md)
with `select_water_probe_site` and `compare_water_recovery`.
[Matched measurements](data/water_methods_2026-12-31/README.md)
separate positional recovery of the proposed oxygen from ligand recovery.
In 7U2Z a repeated probe was near H/533, over 11 Å from the ligand.
The H/556 control altered all three ligand outcomes. Keep the original
selection fixed. The [receptor region controls](data/pocket_water_2027-01-01/README.md)
test that restriction on 7U2Z and 1IEP. H/556 lay outside the
7U2Z region. The predictive follow-up requires broader pocket
coverage. Preserve the dry control and all missing returns.

[The 31 December studies](data/docking_workflows_2026-12-31/README.md)
join AD4 results and oxygen references, cross probe settings and
inspect the original PlaceWaters supplement. [Compare a new set of
searches](../../examples/binding_cases/compare_water_docking.md) or
[inspect supplied analogue cores](../../examples/binding_cases/core_motion.md).
[The first dry panel](data/independent_panel_2026-12-31/README.md)
preserves all six entries. Three admitted targets returned 16 poses in
nine searches. Three interrupted backbones remain unavailable. These
fixed-state positional controls do not compare water treatments.
Use matched receptor states, boxes and ligand maps when registering
the water arms. Keep native reference positions away from the chooser.

28 December 2026 · [BindingMT #2](https://git.uibcdf.org/MolI/bindingmt/issues/2)
· [Run a paired comparison](../../examples/binding_cases/compare_fixed_waters.md)

**Use [external AD4 docking](../../examples/binding_cases/ad4_docking.md)
to run paired searches with and without generated W sites.** If a
user can specify which modeled
waters to retain, the [fixed-water API](../../examples/binding_cases/fixed_waters.md)
can test the sensitivity of the ligand pose to that choice.

## Which method answers which question?

| Question | What the algorithm does | Consequence for BindingMT |
| --- | --- | --- |
| What changes if this water stays in the receptor? | Include a specified O,H,H molecule in the rigid receptor. Change the subset between matched searches. | Available with Vina or Vinardo. The user supplies positions and chemical state. Water selection and orientation stay fixed during each search. |
| Where might an ordered water bind? | [WaterDock, Ross, Morris and Biggin (2012)](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0032036) repeatedly docks a water probe with Vina, filters and clusters candidate sites. The paper also investigates separate conservation and displacement classifiers. | A way to propose sites, with its own validation against water positions. A predicted site still needs a model before inclusion in the rigid workflow. |
| Which known waters can rotate or leave? | [GOLD, Verdonk et al. (2005)](https://pubmed.ncbi.nlm.nih.gov/16190776/) varies occupancy and orientation of selected waters during search. Keeping a water incurs an entropic penalty. | Useful comparator for joint sampling. A set of independent rigid receptor searches lacks both the rotations and the retention cost. |
| Can the ligand bring a potential bridging water? | [Forli and Olson (2012)](https://pmc.ncbi.nlm.nih.gov/articles/PMC3319101/) place displaceable spherical water sites along ligand hydrogen-bond vectors. They travel with the ligand. The model rewards displacement on overlap and evaluates possible retained waters on an affinity grid. | [Vina supports this method with AutoDock4](https://pmc.ncbi.nlm.nih.gov/articles/PMC10683950/). A generated `W` site needs its own identity, separate from the physical ligand and from receptor O,H,H. |
| Can the interface determine water positions during sampling? | [PlaceWaters (2022)](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0269072) samples explicit interface waters during RosettaLigand docking. The full protocol did not improve ligand docking over omitting that step in its comparison. | Measure water recovery, ligand sampling and top-pose ranking independently. |

**Keep a paired dry control.** [Eberhardt et al. (2021)](https://pmc.ncbi.nlm.nih.gov/articles/PMC10683950/)
tested six HSP90 ligands with AutoDock4 scoring. Hydrated docking improved
top-one success from 50% to 67% overall. One case worsened from a mean
top-pose RMSD of 1.9 Å to 5.2 Å. These numbers belong to that small
experiment. The [2025 fragment study by Almena Rodriguez, Spanke and Kersten](https://pubmed.ncbi.nlm.nih.gov/41284474/)
also found target-dependent preferences for docking tool and solvent
model. Report per-target reversals alongside aggregate recovery.

## Reuse in Vina

The [official 1UW6 example](https://autodock-vina.readthedocs.io/en/latest/docking_hydrated.html)
uses nicotine and acetylcholine-binding protein. Its stages are separable.

1. The upstream example supplies a ligand with additional `W` rows.
   [Meeko documents `-w` or `--hydrate`](https://meeko.readthedocs.io/en/develop/lig_cli_options.html).
   Treat that prepared ligand as an external control under
   [BMT-029](../DECISIONS.md#bmt-029--native-mvp-preparation-uses-molsysmt-and-bindingmt).
   The current native preparation path has no Meeko dependency.
2. AutoGrid4 computes receptor maps. `mapwater.py` combines the `OA` and
   `HD` maps into a dedicated `W` map. A normal Vina affinity grid is
   insufficient for this protocol.
3. Use Vina with `--scoring ad4 --maps PREFIX` or the
   [Python API](https://autodock-vina.readthedocs.io/en/stable/vina.html)
   with `Vina(sf_name="ad4")` and `load_maps(prefix)`.
4. Keep raw poses. [Classify each site](../../examples/binding_cases/water_sites.md)
   with the reviewed upstream `dry.py`. Only DISPLC with a sampled
   map score counts as displaced. Keep upstream overlap removals and
   missing samples unresolved.
   Its name refers to processing hydrated poses. A dry control requires
   an independent search. The tutorial cautions that scores across
   different ligands need normalization. Do not pool them for screening.

The [BindingMT adapter](../../bindingmt/engines/vina.py) computes
maps internally for Vina and Vinardo. For AD4, configure a separate
`VinaBackend.from_autodock4_maps` instance. The [two 1UW6 searches](data/ad4_adapter_2026-12-29/README.md)
use the original maps. [The site replay](data/water_sites_2026-12-29/README.md)
matched the earlier scored bytes. It also showed that the upstream
name-based overlap filter skips the WAT rows used here.
Run [the independent geometry screen](../../examples/binding_cases/screen_water_sites.md)
on each retained population, including those names. Across [two
pockets](data/water_screen_2026-12-31/README.md) 18 of 36 retained
rows had an overlap by the stated distances. Keep map retention,
steric checks, positional matches and ligand recovery separate.
Automatic water selection remains open.

## What the comparison checks

[`compare_fixed_water_docking`](../../bindingmt/water_docking.py) accepts
two results, including reopened JSON. Pass the baseline first. Keep the
same modeled receptor source, chemical state and input indexing. The
tool checks recorded input consistency. It cannot authenticate a source,
recover information rounded away in PDBQT or prove the chemical model.

- Require complete captured receptor and ligand bytes, consistent result
  audit, backend ranking and the native first total. The producer must
  be the Vina 1.2.7 Python adapter with Vina or Vinardo scoring. Each
  preparation record must agree with its problem declaration.
- Match the recorded versions, protocol including explicit positive seed
  and CPU count, requested box and submitted box, resolved search calls,
  weights, spacing and refinement policy. Match ligand bytes, prepared
  declaration, atom order and identities. Keep the same base selection
  and charge, typing and hydrogen policies.
- Read each captured receptor through MolSysMT. Check ordered fields,
  submitted charges within 0.0005000001 e of the declared charges and
  their preparation digest. Check the O,H,H triplets through the saved
  extraction and projection maps. Match base atoms and shared waters
  by ordered IDs, labels, types, declared and written charges and zero
  MolSysMT RMSD at submitted precision. PDBQT serials may change.
- Return `water_oxygen_indices` on the input axis plus per-result
  `sites`, hashes, pose counts, pose IDs and scores. `top_pose_rmsd` in
  Å uses the existing MolSysMT-backed pose comparison, including
  retained ligand H, without alignment or symmetry correction. It
  compares two placements. For accuracy use `evaluate_redocking` against
  a common reference. Keep scores separate across different receptors.

The [synthetic controls](../../tests/test_fixed_waters.py) include real
paired searches, changed ligand, base and shared-water coordinates
(0.001 Å), changed settings, damaged captures, stale maps, a reranking
and a pm/fs readback alongside the standard Pint nm/ps policy. A first
attempt exposed the distinction between Vina's live weight tuple and
its JSON list. The comparison now checks the same numeric values in both.

As a separate **receptor-only** check, the three [7U2Z exports](data/fixed_waters_2026-12-28/receptors.json)
matched their earlier SHA-256 values. All 3,408 base rows agreed. Going
from H/556 alone to the three-water receptor added input O indices 5598
and 5604. O index 5601 stayed in place despite the shift from serial
3409 to 3412. No new 7U2Z ligand search ran. The [earlier four pairs](data/openplbind_7u2z_pairs_2026-12-27/README.md)
predate the explicit site records and remain separate evidence.

## External 1UW6 check

The [small standalone driver](data/hydrated_vina_2026-12-28/native.py)
uses the **upstream prepared ligand and AD4 maps** from the local
AutoDock-Vina checkout at `bb64e5e26b520569a86360d69248069b5e665b3f`.
No Meeko import, ligand preparation, AutoGrid4 calculation or BindingMT
docking was involved. Treat external chemistry as unassessed.

| Check on Linux, 28 December 2026 | Observation |
| --- | --- |
| Regenerate the water map with upstream `mapwater.py` from the supplied OA and HD maps | Identical to the distributed W map, SHA-256 `8f875bb5f74eff214d7a47cd5d51896d2b931d318d67c920fea89e2948242d20` |
| Call Vina 1.2.7 with `ad4`, seed 123, one CPU, exhaustiveness 1, up to two poses, 3 kcal/mol window | Two poses, coordinates of shape (2, 15, 3), energy rows of shape (2, 5). Repeated raw output SHA-256 `dd6621344aaded47e8e8d9f77816077ac0b6325a5726cd4dd0b5d2cfb51648c5` |
| Run the upstream `dry.py` on those raw poses | Pose one retained W serials 13 and 15. Pose two retained 13. The tool classified one strong, two weak and one displaced across the two poses. Repeated output SHA-256 `8608b17c1bc8a703beb07680200689bb70827a610b03c965e4c6bcc72c52b36b` |
| Run the same script on the separate upstream example output | Byte-identical to the distributed processed result, SHA-256 `39e432b4135f9a5b1295303ce10321e1226e47265ff590b50ef088f083c5b27d` |

The low-budget run establishes local interoperability. It cannot
establish pose recovery, experimental water occupancy, or an advantage
over dry docking. The names strong, weak and displaced are script
classifications. The two local runs repeat one seed.

## Integration decision

**BindingMT now checks a complete external grid set.** The
[read-only validator](../../examples/binding_cases/autodock4_maps.md)
checks the receptor name, required map types, geometry, sample counts
and optional producer hashes. The [1UW6 replay](data/autodock4_maps_2026-12-28/README.md)
first validates an isolated copy, then runs the standalone AD4 driver.
The [29 December adapter replay](data/ad4_adapter_2026-12-29/README.md)
checks the actual ligand and copied files at execution and keeps the raw
poses. The [classification protocol](data/water_sites_2026-12-29/README.md#protocol)
checks the original pose identities before running the postprocessor
separately on each MODEL. Never infer displacement from absence alone.

[MolSysMT #807](https://git.uibcdf.org/MolI/molsysmt/issues/807)
delivered an explicit `read_hydrated_poses` operation in `1e838a157`.
The [BindingMT check](data/water_probes_2026-12-28/README.md#receiving-the-hydrated-reader)
reproduced the dry ligand and both raw poses per arm. On `942c8483c`,
`msm.get(text, element="atom", atom_ff_type=True)` rejects the first
`W` row in the official prepared ligand and the raw pose file. In the
processed file a retained `W` has a blank charge field. Never treat
either form as ordinary water or substitute a chemical element. Serial
14 is a physical H between the two generated rows. Preserve all 13
physical ligand rows for mapping. A fixed suffix removal would corrupt
that correspondence. Keep [native preparation ownership](meeko_native_capability_review.md)
and use the explicit provider maps when exposing hydrated poses as
`DockingResult` objects. Both paired searches now yield 13 physical
rows per pose. Only the hydrated search has a separate W projection.

## Comparing the approaches

Prioritize the workflow that answers the user's question. Keep the
fixed-water comparison as a sensitivity test. Two complementary
experiments can proceed without adding another docking engine.

1. **Predict candidate sites without the drug ligand.** The new
   [probe recipe](../../examples/binding_cases/water_probe.md) uses one
   modeled water, ordinary Vina and MolSysMT distances, single linkage
   and centers. The [WaterDock study](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0032036)
   ran three searches at exhaustiveness 20, filtered predictions and
   clustered twice at 0.5 and 1.6 Å. The [summary tool](../../examples/binding_cases/water_probe_sites.md)
   keeps all returned poses. [Two search budgets](data/water_probes_2026-12-28/README.md#crystal-comparison)
   recovered one shared position at the lower budget and both at
   the higher budget. Increasing the budget also increased the unmatched
   predictions. Before recommending sites, fix the probe representation, search budget,
   score filter and region independently of the evaluation structures.
   Measure one-to-one oxygen matches, unmatched predictions and missed
   reference sites using a declared distance threshold. Start with a
   consensus from independent structures. Several chains in one
   crystal are a within-crystal control.
2. **Allow displacement as the drug ligand moves.** Pair hydrated AD4
   with an independently run unhydrated AD4 search. Keep receptor,
   physical ligand preparation, torsions, box, scoring, per-seed budget
   and all common maps fixed. Vary only the generated sites and their
   required map. Check for double counting if modeled receptor waters
   are present. A postprocessed hydrated pose cannot serve as its own
   baseline. The [external pair](data/water_probes_2026-12-28/README.md#external-ad4-control)
   preserves H serial 14 in the dry ligand and both dry poses.
   The [deposited ligand map and two budgets](data/nct_2026-12-28/README.md)
   now cover 23 poses with the same 12 measured atoms. All four
   qualifying poses were second. Use the [paired recipe](../../examples/binding_cases/paired_redocking.md)
   to see which searches changed outcome at each budget.
   [Rerank the same physical poses](../../examples/binding_cases/reranking.md)
   to isolate the order. The [two fixed interaction scores](data/nct_2026-12-28/ranking.md)
   moved all four qualifying poses to first place. They also increased
   the first RMSD in three dry searches. Both use the physical ligand
   without W sites. Neither assigns retention or displacement.

Two further approaches answer questions that neither experiment settles.

| Mechanism | Smallest informative comparison | Evidence needed before adoption |
| --- | --- | --- |
| [GOLD](https://pubmed.ncbi.nlm.nih.gov/16190776/) can turn selected waters on or off and rotate them with a retention penalty. | For one known site, compare dry, fixed, rotatable and displaceable settings with identical scoring and ligand sampling within that engine. | Record input identities, final poses, per-water decisions and the penalty. Use an authorized engine or published matched fixtures. Enumerating fixed subsets cannot reproduce joint rotation and sampling. |
| [PlaceWaters](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0269072) searches unoccupied space around the current ligand pose, groups voids and considers nearby polar partners on both sides. | In one RosettaLigand protocol compare the placement step enabled and disabled. First test candidate positions for the same saved ligand poses to isolate placement from refinement. | Keep the pose-to-site correspondence and compare predicted bridges and native ligand recovery separately. Prefer the existing implementation. Any general geometry or chemical recognition belongs in MolSysMT. |

For all ligand comparisons, use the same independent reference frame,
physical atom correspondence, symmetry policy and recovery threshold.
Report top-one and best-of-k recovery per target and paired seed,
alongside search failures and computational cost. Examine reversals.
A site prediction has no ligand rank. Compare recovery across engines
on the same cases and keep their score scales separate. Neither GOLD
nor Rosetta was run or added as a BindingMT dependency.

## Independent pocket protocol

29 December 2026 · Objective eight under [BindingMT #2](https://git.uibcdf.org/MolI/bindingmt/issues/2)
was registered before the 1IEP searches. The [31 December analysis](data/iep_transfer_2026-12-29/README.md)
and [worked comparison](../../examples/binding_cases/evaluate_water_sites.md)
apply the following rules unchanged.
These rules extend the [nicotine comparison](data/nct_2026-12-28/README.md)
and the [oxygen matching rule](data/water_probes_2026-12-28/README.md#crystal-comparison).

1. Before inspecting docking outcomes, record the first eligible
   independent protein pocket in the reviewed input inventory. Exclude
   the 1UW6 family and equivalent sites from its crystal comparisons.
   Require a deposited, unambiguous ligand reference in the receptor
   frame, resolved water oxygen positions in the search box, a reviewed
   rigid receptor without fixed waters, hydrated input with its physical
   projection and a complete matching AD4 map inventory. Record each
   refusal and its reason. Freeze the identifiers, hashes, box, ligand
   heavy-atom correspondence and reference oxygen indices first.
2. Use the local Vina 1.2.7 AD4 adapter with one CPU, seeds 123, 124
   and 125, exhaustiveness 8, up to two poses and a 3 kcal/mol window
   for each arm. Use identical receptor, physical ligand, box and common
   maps. Only the hydrated search gets the generated sites and W map.
   Keep both captures. Do not change the budget after seeing the poses.
3. Compare the native first and best returned heavy-atom RMSDs at
   ≤2 Å per seed. Use the fixed mapping without ligand fitting, symmetry
   remapping or reranking. Report actual counts, both gains and losses,
   incomplete pairs, execution failures and cost. A short return stays
   short. Exclude failed pairs from paired rates and report their count.
4. For every returned hydrated pose, tabulate all W decisions with
   the same pinned processor and report overlap eligibility. Separately
   compare the retained sites to reference oxygens using MolSysMT in
   the receptor frame, mutual nearest neighbors at ≤1.5 Å and first
   local position for ties. Report unmatched predictions and missed
   oxygens per pose. Do not count a missing reference as a negative
   or use these observations to choose the ligand rank.

The first transfer test evaluates tool behavior on a separate input.
It cannot establish a general advantage for hydrated docking.

## Replay locally

Use [the shared data guide](../shared_development_data.md). BindingMT
keeps `water-docking-20261228/` through the first external-map and
provider review. The folder contains the upstream license and files in
`reference/`, independent input hashes, driver, scripts and results.
The earlier `fixed-waters-20261228/` remains the preparation reference.
Use [its producer revision](https://git.uibcdf.org/MolI/bindingmt/src/commit/147e5481de8806ecbc4a5ce857966d0394990ac1/devguide/validation/data/fixed_waters_2026-12-28/README.md)
for its frozen source checks.

Run the original controls from [`d5b9d4c9`](https://git.uibcdf.org/MolI/bindingmt/src/commit/d5b9d4c9896553ccd1289851272f102158a9bb55/devguide/validation/water_docking.md)
matching `run.json` on Ixtlilton, in `MolI_dev@3.14`,
with an empty task directory under `.molsyssuite/`. Follow the
[resource limits](../local_development_resources.md) for each serial
step. Verification of the shared copy does not execute the stored scripts.

```bash
set -euo pipefail
data=/fast_data_2/MolI/bindingmt/local_data
saved="$data/water-docking-20261228"
(
    cd "$saved"
    echo '77623262129b95a66ae1b9b0ab18a40d7d20e761270a9016289a91afda7466a8  SHA256SUMS' | sha256sum -c -
    sha256sum --quiet -c SHA256SUMS
    cd reference
    sha256sum --quiet -c ../inputs.sha256
)
python -I -B - "$saved" <<'PY'
import json, sys
from hashlib import sha256
from pathlib import Path
producer = json.loads((Path(sys.argv[1]) / "run.json").read_text())
for name, digest in producer["files"].items():
    assert sha256(Path(name).read_bytes()).hexdigest() == digest
PY
```

The next block runs the external example twice, tests the upstream
postprocessor, runs the focused tests and the four new cookbook cells,
and checks the three 7U2Z preparations. The example uses supplied maps
and the existing verified Vina 1.2.7 files from the December 26 source
candidate. The 7U2Z part also needs the [previous inputs](data/fixed_waters_2026-12-28/README.md#replay).
The expected provider diagnostics are recorded in `evidence/inventory.log`
and `evidence/echo.log`.

```bash
test -d "${scratch:?Set the empty task directory}"
cp -r "$saved/reference" "$saved/inputs.sha256" "$saved"/*.py "$saved"/*.sh "$scratch/"
(
    cd "$scratch"
    mkdir tmp evidence
    bash frozen.sh
    bash hydro.sh hydrate
    bash repeat_native.sh
    cmp tmp/hydrate/probe.pdbqt "$saved/evidence/probe.pdbqt"
    cmp tmp/hydrate/probe_DRY_SCORED.pdbqt "$saved/evidence/probe_DRY_SCORED.pdbqt"
    bash selection.sh repeat ../..
    python -I -B walkpair.py ../..
    PYTHONPATH="$PWD/frozen:$(realpath ../..)" python -B real.py
)
```

The source was `147e5481` plus the exact files in `run.json`.
Python 3.14.10, MolSysMT `942c8483c`, PyUnitWizard `e26492d6`,
SMonitor `dd332330`, RDKit 2026.09.2. See `evidence/audit.log` for
source identities and `selection.sh` for the exact selection.
**674 tests passed** with zero skips and three attribute-drop warnings.
Pytest Receptor verified the artifact. `run.json` also records the
earlier failed weight comparison and its correction. The jobs ran
serially on logical CPU 13 at nice 10, with one native worker, no GPU,
12 GiB maximum and 16 GiB reserved. Full-suite, package and remote
qualification remain open.
