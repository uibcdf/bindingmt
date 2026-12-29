# BindingMT quickstart

The [worked cases](examples/README.md) index the molecular systems, inputs
and measured outcomes used to qualify the routes below.

For native site and interface characterization, start with the separate
[BindingSite-to-BindingInterface walkthrough](examples/site_interface/README.md).
It needs no prepared docking inputs or docking engine and demonstrates the
current experimental source APIs. To exchange a receptor and peptide sequence,
go to [Export a binding request](#export-a-binding-request).

## Dock from MolSys or H5MSM

For an end-to-end run with a declared molecular system, follow the
[3PTB redocking and H5BDM walkthrough](examples/docking_3ptb/README.md).

Start with a rigid receptor and a small-molecule ligand, each in a single
structure with a chosen chemical state and explicit hydrogens. Use two H5MSM
files or the equivalent `molsysmt.MolSys` objects already in memory. For PDB
or other unprepared inputs, follow the
[molecular preparation walkthrough](devguide/validation/installed_3ptb_preparation.md)
to declare the state and place hydrogens before this step.

The example below uses a receptor-only input. For a protein in a larger
modeled system, use the default protein selection and
[choose individual fixed waters](examples/binding_cases/fixed_waters.md)
with `prepare_receptor(system, fixed_waters=..., **preparation)`.
Each water needs two indexed hydrogens. Keep the ligand outside the
receptor. This option is available in the current development source.
To [compare two selections](examples/binding_cases/compare_fixed_waters.md),
use `capture_backend_inputs=True` in a shared protocol with an explicit
CPU count and a positive seed. Pass the two results to
`bmt.compare_fixed_water_docking(before, after)`.

To explore possible water positions using a receptor PDBQT and a box,
try the [single-water probe](examples/binding_cases/water_probe.md) with
ordinary Vina scoring. With two or more captured searches using
different seeds, [summarize the positions](examples/binding_cases/water_probe_sites.md)
with `bmt.summarize_water_probes(results)`. For external AutoDock4 experiments,
[check the supplied grids](examples/binding_cases/autodock4_maps.md)
with `bmt.validate_autodock4_maps`. Running AD4 still requires the
separate upstream workflow.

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

## Save and open an H5BDM study

H5BDM 0.1 is experimental in the current development source. Move the
`.h5bdm` file to exchange the saved study. It contains the original records
and their associated molecular systems in native H5MSM format.

### Open a saved docking study

Open an archive in Docking Explorer to inspect its saved poses and scores.
For a study with several results, select a named entry.

```python
import bindingmt as bmt

view = bmt.view('study.h5bdm')
view
```

Once the widget renders, open **Studio → Add-ons → BindingMT**. If the add-on
is missing on a fresh notebook, run these commands in a second cell after the
canvas appears.

```python
view.addons.enable('bindingmt')
view.set_panel_mode('addons')
view.set_workspace('bindingmt')
view.set_workspace_panel('explorer', workspace='bindingmt')
```

For example, use `bmt.view('5x72-e2.h5bdm', entry='p59-main')` to open the
P59 result of the named study. A partial archive keeps every pose in the
table. Its geometry controls are available for the poses with saved frames.
Supply `reference=` with an explicit ligand in the same coordinate frame
when you want the reference overlay.

Use the reader directly when you need the records and mappings in Python.

```python
import bindingmt as bmt

with bmt.h5bdm.read('study.h5bdm') as study:
    print(study.format_version, study.profile)
    print(study.manifest['assets'])
    result = study.read_docking_result()
    binding = study.verify_pose_binding(0)
    complex_system = study.read_molecular_system()

print(result.poses[0].scores, binding['structure_index'])
```

The returned result and complex remain usable after closing the archive.
The binding checks the mapped ligand in the selected frame. The saved result
retains its original score definitions, ranks and audit evidence. Call
`study.verify_pose_bindings([1, 0, 1])` to verify an ordered selection in
one carrier read. To recover native bytes, use
`study.extract_asset('docking_result', 'recovered-result.json')`.

### Save an existing pose association

If you already have a `PoseInteractions` from `bmt.bind_interactions()`,
use it directly and choose a new output filename.

```python
bmt.h5bdm.write_pose_interactions('study.h5bdm', pose_interactions)
```

The writer takes the ordered map and the associated structure from the
object, and saves the entire result with its original scores and ranks. A
one-pose result has complete coverage. A result with more poses has partial
structure coverage. The associated structure needs a known chemical state
and exact mapped coordinates for H5BDM 0.1. The association and all named
analyses travel with the archive.

### Save a result and a mapped complex in memory

Use an existing `DockingResult` and its prepared multi-structure `MolSys`
complex. Pass original zero-based pose positions as keys and complex
structure positions as values. The example maps two poses to a carrier
whose structure order is reversed.

```python
bmt.h5bdm.write_docking_result(
    'mapped-study.h5bdm',
    result,
    complex_system,
    pose_to_structure={0: 1, 1: 0},
    ligand_atom_indices=[3, 4, 5],
)
```

The ligand indices are in the original pose atom order and apply to every
mapped pose. Supply them from the correspondence used to create the complex.
A map for a subset saves partial coverage and keeps the complete result.
The writer obtains each mapped structure's chemical state from MolSysMT
and checks the ordered atom identities and coordinates on its specific frame.

### Save from existing files

Choose a new output path. Supply a saved `DockingResult` JSON and the
corresponding H5MSM 1.0 complex. Take the ligand selection and ordered
atom map from the correspondence used to build the complex. For example,
this mapping describes a one-pose result whose ligand occupies complex
atoms 3, 4 and 5 in pose order and whose frame has chemical state 0.

```python
bmt.h5bdm.write_docking(
    'study.h5bdm',
    result_json='result.json',
    complex_h5msm='complex.h5msm',
    ligand_atom_indices=[3, 4, 5],
    pose_bindings=[
        {
            'pose_index': 0,
            'pose_id': 'pose_1',
            'structure_index': 0,
            'chemical_state_index': 0,
            'atom_indices': [3, 4, 5],
        },
    ],
)
```

For complete coverage, include one declaration per saved pose in result
order. When you have structures for a subset, pass `pose_coverage='partial'`
and supply a binding for each covered pose using its original zero-based
position and pose ID. Keep the full `result.json`. The partial manifest
records `bindings.result_pose_count` and the saved positions in
`bindings.poses`. Use `read_docking_result()` to recover every pose and
`verify_pose_bindings()` to check the available bindings. Requesting an
original position with no structure raises an error for that binding.

If a producer supplied original input or audit bytes, pass them by role in `assets`
using `bmt.h5bdm.Asset(path, kind, schema_version)`. Pass
`expected_sha256` by role to check independently recorded digests during
publication.

### Save and open several named docking results

Pass standalone docking snapshots in the order you want to see them in
the study. Each entry keeps its own result, carrier, pose positions and
optional original files. The study can also carry a shared audit record.

```python
bmt.h5bdm.write_docking_study(
    '5x72-e2.h5bdm',
    snapshots={'p59-main': 'p59.h5bdm', 'p69-main': 'p69.h5bdm'},
    assets={'outcome_ledger': bmt.h5bdm.Asset('study_report.json', 'outcome_ledger')},
)

with bmt.h5bdm.read('5x72-e2.h5bdm') as study:
    for name in study.entry_names:
        result = study.read_docking_result(entry=name)
        first = study.verify_pose_binding(0, entry=name)
        print(name, len(result), first['pose_id'])
    p69_complex = study.read_molecular_system(entry='p69-main')
    study.extract_asset('docking_result', 'p69-result.json', entry='p69-main')
    study.extract_asset('outcome_ledger', 'recovered-study-report.json')
```

Open a named result with `entry=`. A pose position and ID refer to that
entry's original result, so each entry can have its own `pose_1`. A partial
entry retains the complete result and its original subset of structure
bindings. Once saved, the combined file is sufficient for readback.

### Save a site and interface study

This example packages the saved output directory from the
[site/interface walkthrough](examples/site_interface/README.md) for frame 1.
The five native records describe the same original source, structure and
chemical state.

```python
from pathlib import Path

saved = Path('/tmp/bindingmt-example-1')
roles = ('site', 'region', 'contacts', 'burial', 'footprint')
bmt.h5bdm.write_site_interface(
    'site-study.h5bdm',
    source_h5msm=saved / 'source.h5msm',
    records={role: saved / f'{role}.json' for role in roles},
    structure_index=1,
    chemical_state_index=1,
    experimental=True,
)
with bmt.h5bdm.read('site-study.h5bdm') as study:
    site = study.read_site_record('site', experimental=True)
    checked = study.verify_site_context(experimental=True)
print(site.record_id, checked['chemical_state_index'])
```

[Format reference and receiving evidence](devguide/h5bdm_implementation_plan.md).

## Combine reported MM/GBSA energies

From the source checkout, run the two-particle control with a new output
filename. The example verifies a prepared coordinate file and three model
files, then combines reported OBC2/ACE energies for three bound structures.

```bash
python -m examples.mm_gbsa_components endpoint.json
```

The result records the mechanical, GBSA and total energy differences in
kJ/mol. To inspect it later, copy just the JSON file and read it with
BindingMT.

```python
from bindingmt.free_energy import MMGBSAResult

result = MMGBSAResult.read("endpoint.json", experimental=True)
print(result.to_dict()["summary"])
```

[Example source](examples/mm_gbsa_components.py) ·
[Input files and numerical reference](devguide/validation/data/free_energy_reported_2026-12-02/README.md).
