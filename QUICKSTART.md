# BindingMT quickstart

For native site and interface characterization, start with the separate
[BindingSite-to-BindingInterface walkthrough](examples/site_interface/README.md).
It needs no prepared docking inputs or docking engine and demonstrates the
current experimental source APIs. To exchange a receptor and peptide sequence,
go to [Export a binding request](#export-a-binding-request).

## Dock with prepared inputs

This source milestone supports a declared small-molecule state, a rigid receptor
and an explicit physical search box. Start with prepared PDBQT inputs. For raw
molecular inputs, first follow the [explicit preparation walkthrough](devguide/validation/installed_3ptb_preparation.md)
and retain its state, hydrogen, charge, typing and torsion choices. Supplied
PDBQT retains its own torsion tree and has an unassessed chemistry declaration.

For installation use the [current source composition and receiving route](devguide/releases/0.1.0_source_install.md).
The source dossier links the exact candidate, qualification and availability;
a public Conda package is a separate milestone. The [development guide](devguide/DEVELOPMENT.md) describes
the editable group-of-repositories route.

Put `receptor.pdbqt` and `ligand.pdbqt` in your working directory. The example
uses a small 10 angstrom box around the origin and a short execution for checking
the workflow; choose the box and search effort for your actual case. The state
identifiers below are caller declarations for the prepared inputs. Use identifiers
from your own preparation records. One engine CPU is explicit; resource
allocation remains the execution environment's responsibility.

```python
import json
from pathlib import Path

import bindingmt as bmt
import pyunitwizard as puw

output = Path('result.json')
if output.exists() or output.is_symlink():
    raise FileExistsError(f'Choose a new result filename: {output}')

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
protocol = bmt.VinaProtocol(
    cpu=1, seed=123, exhaustiveness=1, n_poses=2, capture_backend_inputs=True
)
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

`dock` performs the calculation. Saving, restoring and auditing these mappings
do not rerun it. An existing output is refused before execution, and exclusive
output mode also preserves a file created concurrently.
Compare a restored result with the mapping read from JSON: JSON represents
Python tuples, including native engine weights, as lists.
An internally consistent audit checks the recorded information; scoring-model
accuracy, chemical suitability and producer authenticity have separate evidence.
Vina scores retain their method and conventional energy units, rather than an
experimental binding-affinity interpretation.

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
