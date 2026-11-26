# BindingMT quickstart

For native site and interface characterization, start with the separate
[BindingSite-to-BindingInterface walkthrough](examples/site_interface/README.md).
It needs no prepared docking inputs or docking engine and demonstrates the
current experimental source APIs. To exchange a receptor and peptide sequence,
go to [Export a binding request](#export-a-binding-request).

## Dock from MolSys or H5MSM

Start with a rigid receptor and a small-molecule ligand, each in a single
structure with a chosen chemical state and explicit hydrogens. Use two H5MSM
files or the equivalent `molsysmt.MolSys` objects already in memory. For PDB
or other unprepared inputs, follow the
[molecular preparation walkthrough](devguide/validation/installed_3ptb_preparation.md)
to declare the state and place hydrogens before this step.

For installation use the [current source composition and receiving route](devguide/releases/0.1.0_source_install.md).
The source dossier links the exact candidate, qualification and availability;
a public Conda package is a separate milestone. The [development guide](devguide/DEVELOPMENT.md) describes
the editable group-of-repositories route. Install the optional Vina Python
bindings in the environment that will run the docking cells.

Put `receptor.h5msm` and `ligand.h5msm` in your working directory. This
short redocking example uses the ligand in its observed bound position to
define the box in the receptor frame. It declares Gasteiger–Marsili charges,
AutoDock4 typing, a rigid ligand and one Vina worker. Change the state IDs
and settings to match your molecular inputs and scientific question.

```python
import json
from pathlib import Path

import bindingmt as bmt
import molsysmt as msm

output = Path('result.json')
if output.exists() or output.is_symlink():
    raise FileExistsError(f'Choose a new result filename: {output}')

receptor = msm.h5msm.read('receptor.h5msm')
ligand = msm.h5msm.read('ligand.h5msm')
box = bmt.BoxRegion.from_selection(ligand, padding='4 angstrom')
preparation = dict(
    charge_options={'method': 'gasteiger_marsili'},
    typing_options={'typing_scheme': 'autodock4', 'method': 'chemical_environment'},
)
prepared_receptor = bmt.prepare_receptor(
    receptor, selection='all', state_id='receptor-state-01', **preparation
)
prepared_ligand = bmt.prepare_ligand(
    ligand, selection='all', state_id='ligand-state-01',
    active_torsion_bonds=[], **preparation
)
problem = bmt.DockingProblem(
    receptor=prepared_receptor, partner=prepared_ligand, search_domain=box
)
protocol = bmt.VinaProtocol(cpu=1, seed=123, exhaustiveness=1, n_poses=2)
result = bmt.dock(problem, protocol)
for pose in result.poses:
    print(pose.rank, pose.scores)

record = result.to_dict()
with output.open('x') as stream:
    json.dump(record, stream, indent=2, allow_nan=False)
restored_record = json.loads(output.read_text())
restored = bmt.DockingResult.from_dict(restored_record)
assert restored.to_dict() == restored_record
print('Audit:', bmt.audit_result(restored_record)['status'])
```

`dock` handles PDBQT interchange with Vina internally. Keep the original
H5MSM files for the molecular states and `result.json` for the poses, scores
and run provenance. The saved result can be read and audited without running
Vina again. The audit reports `incomplete` when the submitted input bytes
are absent. For byte-level engine audit, set `capture_backend_inputs=True`
on `VinaProtocol` to retain the submitted PDBQT in the result.

To export the first ranked pose as a molecular system, use its matching
prepared ligand from the same run and choose a new H5MSM filename. The pose
contains the atoms retained by the engine, so keep the original ligand H5MSM
for the full input state. In a later session, read that ligand and repeat the
same preparation recipe to supply the matching molecular system.

```python
if restored.top_pose is not None:
    pose_system = restored.top_pose.to_molecular_system(prepared_ligand)
    msm.h5msm.write(pose_system, 'pose-1.h5msm', format_version='1.0')
```

### Use existing Vina PDBQT inputs

If your receptor and ligand were already prepared for Vina, keep the imports
and result-file guard above. Replace the H5MSM reads, preparation and problem
declaration with the block below, then resume at `VinaProtocol`. Set the box
center and size for your receptor frame and use state IDs from your preparation
records. This route uses the torsion tree in the supplied ligand. Its chemistry
remains unassessed and native pose export requires a matching molecular source
with a verified atom map.

```python
import pyunitwizard as puw

problem = bmt.DockingProblem(
    receptor='receptor.pdbqt',
    partner='ligand.pdbqt',
    search_domain=bmt.BoxRegion(
        center=puw.quantity([0, 0, 0], 'angstrom'),
        size=puw.quantity([10, 10, 10], 'angstrom'),
    ),
    metadata={
        'receptor_state_id': 'receptor-state-01',
        'partner_state_id': 'ligand-state-01',
    },
)
```

Continue with [named rescoring](devguide/validation/same_state_rescoring_workflow.md),
[serial collections](devguide/validation/e2_native_collection_2026-11-07.md#short-reviewed-public-route)
or the [public API reference](devguide/PUBLIC_API.md). Each linked workflow states
its supported inputs and qualified composition.

## Export a binding request

A request packages an existing receptor H5MSM, a selected structure and
declared peptide chemistry. The examples use the bundled four-ion fixture
to demonstrate the API. Run them from the repository root with BindingMT
`0.2.0` or its current development source.

### Start without a supplied site

```python
from pathlib import Path

import bindingmt as bmt

receptor = Path('examples/site_interface/source.h5msm')
structure_index = 1
sequence = 'AAA'
chemistry = {
    'n_terminal': 'acetyl',
    'c_terminal': 'primary_amide',
    'nominal_ph': 7.0,
    'stereochemistry': 'canonical_l',
    'formal_charge': {
        'unit': 'e',
        'side_chain_overrides': [],
        'expected_total': 0,
    },
}
manifest = bmt.export_binding_request(
    Path('request-n'),
    receptor_h5msm=receptor,
    receptor_structure_index=structure_index,
    peptide_sequence=sequence,
    peptide_chemistry=chemistry,
)
```

Choose a new output directory under an existing parent. To inspect the
declarations, open the manifest. To check the H5MSM and its association with
the declared structure and state, call `validate_carrier()` separately.

```python
request = bmt.BindingRequest.read(manifest)
carrier = request.validate_carrier()
print(request.peptide_sequence, request.receptor['chemical_state_index'])
print(request.site_region, carrier.name)
```

Here the selected structure has chemical state 1 and `site_region` is
`None`. You can move the request directory and read `request.json` at its
new path. Keep `request.json` and `receptor.h5msm` together.

### Supply a site on the same receptor

For a request with a supplied site, use a complete, nonempty site projection
on the selected receptor structure. The following example uses atom 2 as
an explicit member of the fixture. The digest binds the projection to the
H5MSM bytes included in the request.

```python
from hashlib import file_digest

import molsysmt as msm

with receptor.open('rb') as stream:
    receptor_sha256 = file_digest(stream, 'sha256').hexdigest()

system = msm.h5msm.read(str(receptor))
site = bmt.BindingSite.from_atoms(
    source={'owner': 'bindingmt', 'id': 'site-interface-fixture'},
    atom_indices=[2],
    structure_indices=[structure_index],
    chemical_state_indices=[1],
)
region = site.resolve_region(system, structure_index=structure_index)
manifest_with_site = bmt.export_binding_request(
    Path('request-k'),
    receptor_h5msm=receptor,
    receptor_structure_index=structure_index,
    peptide_sequence=sequence,
    peptide_chemistry=chemistry,
    site_region={'target_sha256': receptor_sha256, 'record': region},
)
with_site = bmt.BindingRequest.read(manifest_with_site)
with_site.validate_carrier()
print(with_site.site_region['projection']['exported_target_atom_indices'])
```

The two directories are independent. This exchange ends at request validation.
See the [sequence-first request contract](devguide/binding_site_owner_receiving.md#public-sequence-first-request-01)
for supported chemistry fields and provider handoff boundaries.
