"""Real native footprint inputs shared by source and officially staged checks."""

import hashlib
import json
from pathlib import Path

import bindingmt as bmt


def example_data():
    import bmt_test_support

    staged = Path(bmt_test_support.__path__[0]) / 'site_interface'
    return (
        staged
        if (staged / 'case.json').is_file()
        else Path(__file__).resolve().parents[1] / 'examples/site_interface'
    )


def native_footprint(*, structure=1, remapped=False, participant='region'):
    import molsysmt as msm

    data = example_data()
    recipe = json.loads((data / 'case.json').read_text())
    digest = hashlib.sha256((data / 'source.h5msm').read_bytes()).hexdigest()
    assert digest == recipe['source']['sha256']
    original = msm.h5msm.read(str(data / 'source.h5msm'))
    system = original
    options = {}
    participants = {'region': [2], 'partner': [3]}
    frame = structure
    if remapped:
        permuted = msm.permute_atoms(original, [2, 0, 3, 1], return_report=True)
        system = msm.extract(
            permuted['molecular_system'], structure_indices=[structure]
        )
        participants = {'region': [0], 'partner': [2]}
        frame = 0
        options = {'atom_map': permuted['report'], 'source_structure_index': structure}
    result = bmt.calculate_interface_contacts(
        system,
        participants=participants,
        cutoff=recipe['recipe']['contact_cutoff'],
        structure_index=frame,
        source_id='footprint-native-control',
        **options,
    )
    return original, result, result.project_footprint(participant=participant)


def declare(footprint, **options):
    record = footprint.to_dict()
    source_id = (
        record['calculation']['context']['source_id']
        if record['format_version'] == '0.1'
        else record['reported_projection']['source_id']
    )
    return footprint.to_binding_site(
        **{
            'source': {'owner': 'caller', 'id': source_id},
            'claim': 'Candidate association region from these observed source atoms',
            'reason': 'Explicitly interpret this contact observation as a hypothesis',
            **options,
        }
    )
