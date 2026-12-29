# Where would a water probe dock in this pocket?

This small experiment uses a single neutral water as the moving partner.
It asks where **an isolated probe** tends to land in a specified empty
pocket. The water has an oxygen and two indexed hydrogens. There is no
drug ligand in these searches and no generated `W` site.

Use your own rigid receptor PDBQT path `receptor` and `BoxRegion` named
`box`, or run the three [map validation cells](autodock4_maps.md) first.
For 1UW6 we reuse the receptor and the region only. BindingMT runs
ordinary Vina scoring. The AD4 maps are not needed for this experiment.

## Prepare one probe

This example chooses an explicit fixed chemical state, RDKit hydrogen
placement, Gasteiger–Marsili charges and AutoDock4 atom typing.

```python
import bindingmt as bmt
import molsysmt as msm
import pyunitwizard as puw
from molsysmt.native import Structures

graph = msm.convert("smiles:O", to_form="rdkit.Mol")
graph = msm.convert(graph, to_form="molsysmt.MolSys")
origin = Structures(coordinates=puw.quantity([[[0, 0, 0]]], "angstrom"))
oxygen = msm.convert([graph, origin], to_form="molsysmt.MolSys")
water = msm.build.add_missing_hydrogens(
    oxygen, mode="fixed_chemical_state", pH=None, engine="RDKit", return_report=True
)["molecular_system"]
msm.set(water, element="atom", atom_id=["1", "2", "3"])
site, = msm.physchem.get_water_sites(water)["water_atom_indices"]
probe = bmt.prepare_ligand(
    water, selection="all", state_id="water-probe",
    charge_options={"method": "gasteiger_marsili"},
    typing_options={"typing_scheme": "autodock4", "method": "chemical_environment"},
)
oxygen_index = probe.metadata["retained_atom_indices"].index(int(site[0]))
assert probe.atom_types[oxygen_index] == "OA"
```

## Run three small searches

Give the external receptor a state identifier so every ranking record
can refer back to it. Save full results only where sharing the molecular
inputs is appropriate. To repeat the grouping later, reload these JSON
records with `bmt.DockingResult.from_dict`.

```python
import json

problem = bmt.DockingProblem(
    receptor=receptor, partner=probe, search_domain=box,
    metadata={"receptor_state_id": receptor.stem},
)
records = []
for seed in (123, 124, 125):
    protocol = bmt.VinaProtocol(
        cpu=1, scoring="vina", seed=seed, exhaustiveness=1, n_poses=5,
        capture_backend_inputs=True,
    )
    record = bmt.dock(problem, protocol).to_dict()
    assert bmt.audit_result(record)["status"] == "consistent"
    records.append(json.dumps(record, allow_nan=False))
```

## Locate recurring oxygen positions

Keep each oxygen linked to its seed and pose ID. Resolve the atom from
the verified written order. These identities matter when atom order
changes on export.

```python
import numpy as np

observations, xyz = [], []
for text in records:
    result = bmt.DockingResult.from_dict(json.loads(text))
    for pose in result:
        assert pose.metadata["pose_atom_order"] == "verified_pdbqt_order"
        row = pose.metadata["prepared_atom_indices"].index(oxygen_index)
        xyz.append(puw.get_value(pose.coordinates, to_unit="nm")[row].tolist())
        observations.append((result.provenance["seed"], pose.pose_id))

points = puw.quantity([xyz], "nm")
members = [[i] for i in range(len(observations))]
for cutoff in (0.5, 1.6):
    distances = msm.structure.get_distances(points, pbc=False)[0]
    clusters = msm.structure.get_distance_clusters(
        distances, cutoff_distance=puw.quantity(cutoff, "angstrom"),
        method="single_linkage",
    )
    labels = clusters["cluster_indices"]
    groups = [np.flatnonzero(labels == k).tolist() for k in sorted(set(labels))]
    points = msm.structure.get_center(points, selection=groups)
    members = [[i for j in group for i in members[j]] for group in groups]

for position, indices in zip(points[0], members, strict=True):
    seeds = sorted({observations[i][0] for i in indices})
    print(puw.convert(position, to_unit="angstrom"), seeds)
```

In the [1UW6 control](../../devguide/validation/data/autodock4_maps_2026-12-28/README.md),
11 poses gave seven first-pass centers and six final candidates. Two
candidates received observations from all three seeds. The second pass
weights each first-pass center equally. The number of contributing
seeds describes recurrence under these settings. Single linkage can
connect distant points through intermediate observations.

[Ross, Morris and Biggin (2012)](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0032036)
used repeated Vina searches, energy filtering and two clustering passes
in WaterDock. This demonstration uses their two distances with a smaller
search budget and **keeps every returned pose**. It does not reproduce
the published method or its classifier. These centers are hypotheses.
Compare them against independent structural evidence before deciding
which waters merit an explicit model. A candidate center alone lacks
the hydrogens and chemical graph required by [fixed waters](fixed_waters.md).
