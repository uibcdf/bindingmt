"""Compare the pinned OpenPLBind reader with BindingMT's structural receipt."""

import argparse
import json
import platform
import sys
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path
from tempfile import TemporaryDirectory

import molsysmt as msm
from sabueso.core.errors import NotArchivedError, RecordNotFoundError
from sabueso.mappings.openplbind import map_selected_affinity
from sabueso.tools.db.openplbind import (
    OpenPLBindIntegrityError,
    OpenPLBindJoinError,
    SnapshotOpenPLBindClient,
    get_selected_affinity,
)

STRUCTURAL_RECEIPT = (
    Path(__file__).resolve().parents[1] / 'openplbind_case_receiving_2026-11-26.json'
)
INSTANCE_FIELDS = {
    'component_id': 'group_name',
    'auth_asym_id': 'chain_name',
    'label_asym_id': 'chain_id',
    'auth_seq_id': 'group_id',
}


def require_local_io(event, args):
    if event in (
        'socket.connect',
        'socket.getaddrinfo',
        'socket.gethostbyname',
        'socket.sendto',
    ):
        raise RuntimeError(f'Network access in OpenPLBind replay: {event}')


def replay_case(client, structural, expected, asset_hashes):
    pdb_id = structural['entry']
    group = structural['focal_group']
    native = get_selected_affinity(pdb_id, client=client)
    mapped = map_selected_affinity(native)
    assertion = mapped['source_assertion']
    instance = assertion['asserted_value']['ligand_instance']
    measurement = assertion['asserted_value']['reported_measurement']
    manifest = native['record']['training_manifest']
    expected_instance = {field: group[key] for field, key in INSTANCE_FIELDS.items()}
    expected_instance['selection_status'] = structural['selection_status']
    assert instance == expected_instance == expected['instance'], pdb_id
    assert assertion['source'] == {
        'type': 'database',
        'name': 'OpenPLBind',
        'record_id': pdb_id,
        'version': '2021+ v2',
    }, pdb_id
    assert assertion['id'] == expected['assertion_id'], pdb_id
    assert assertion['source_metadata'] == {
        'access': 'supplied_file',
        'asset_sha256': asset_hashes,
    }
    assert measurement['publication_doi'] == expected['doi'], pdb_id
    assert measurement['value'] == expected['value_literal'], pdb_id
    assert measurement['unit'] == expected['unit_literal'], pdb_id
    assert measurement['metric'] == expected['metric'], pdb_id
    assert measurement['qualifier'] == manifest['source_qualifier'] == '=', pdb_id
    for field in (
        'construct',
        'mutation',
        'assay_context',
        'assay_type',
        'evidence_statement',
    ):
        assert measurement[field] == manifest[field], (pdb_id, field)
    for field in ('annotation_index', 'annotation_count', 'evidence_page'):
        assert measurement[field] == expected[field], (pdb_id, field)
    half_width = mapped['quantities']['reported_uncertainty_half_width']
    assert half_width == expected['uncertainty_half_width'], pdb_id
    (acquisition,) = native['acquisition_trace']['records']
    assert (
        acquisition['access'] == 'supplied_file'
        and acquisition['network_attempts'] == 0
    )
    assert acquisition['response_identity']['hash'] == expected['response_identity'], (
        pdb_id
    )
    assert acquisition['producer']['version'] == version('sabueso')
    return {
        'instance': instance,
        'bindingmt_group_index': group['group_index'],
        'assertion_id': assertion['id'],
        'source': assertion['source'],
        'source_metadata': assertion['source_metadata'],
        'response_identity': acquisition['response_identity'],
        'network_attempts': acquisition['network_attempts'],
        'doi': measurement['publication_doi'],
        'selector': {
            field: measurement[field]
            for field in ('annotation_index', 'annotation_count', 'evidence_page')
        },
        'measurement': {
            field: measurement[field]
            for field in (
                'metric',
                'qualifier',
                'value',
                'unit',
                'construct',
                'mutation',
                'assay_type',
            )
        },
        'reported_uncertainty_half_width': half_width,
    }


def check_original_structure(path, instance, structural, expected_sha256):
    assert (
        sha256(path.read_bytes()).hexdigest() == expected_sha256 == structural['sha256']
    )
    system = msm.convert(str(path), to_form='molsysmt.MolSys')
    columns = msm.get(
        system,
        element='group',
        selection="group_name == 'L7C'",
        group_name=True,
        chain_name=True,
        chain_id=True,
        group_id=True,
        group_index=True,
    )
    addresses = list(zip(*columns, strict=True))
    selected = tuple(instance[field] for field in INSTANCE_FIELDS) + (
        structural['focal_group']['group_index'],
    )
    assert addresses.count(selected) == 1
    assert len(addresses) == 2
    return {
        'sha256': expected_sha256,
        'axis': [*INSTANCE_FIELDS, 'bindingmt_group_index'],
        'matches': addresses,
        'selected': selected,
    }


def expect_refusal(client, pdb_id, error_type):
    try:
        get_selected_affinity(pdb_id, client=client)
    except error_type:
        return error_type.__name__
    raise RuntimeError(
        f'{pdb_id} was accepted where {error_type.__name__} was expected'
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('snapshot', type=Path)
    parser.add_argument('sabueso_receipt', type=Path)
    parser.add_argument('original_mmcif', type=Path)
    args = parser.parse_args()
    sys.addaudithook(require_local_io)
    expected = json.loads(args.sabueso_receipt.read_bytes())
    structural = json.loads(STRUCTURAL_RECEIPT.read_bytes())
    assert (
        sha256(STRUCTURAL_RECEIPT.read_bytes()).hexdigest()
        == expected['bindingmt_receipt']['sha256']
    )
    files = expected['release']['files']
    asset_hashes = {name: spec['sha256'] for name, spec in files.items()}
    assert asset_hashes['structure_index.tsv'] == structural['structure_index_sha256']
    training, index, catalog = (
        args.snapshot / name
        for name in ('training_manifest.tsv', 'structure_index.tsv', 'catalog.json')
    )
    client = SnapshotOpenPLBindClient(training, index, catalog)
    cases = {
        row['entry']: replay_case(
            client, row, expected['cases'][row['entry']], asset_hashes
        )
        for row in structural['cases']
    }
    assert len(cases) == len(expected['cases']) == 3
    row_7u2z = next(row for row in structural['cases'] if row['entry'] == '7U2Z')
    original = check_original_structure(
        args.original_mmcif,
        cases['7U2Z']['instance'],
        row_7u2z,
        expected['original_mmcif_check']['sha256'],
    )
    with TemporaryDirectory(prefix='openplbind-controls-') as scratch:
        changed_path = Path(scratch) / 'catalog.json'
        changed = bytearray(catalog.read_bytes())
        changed[0] ^= 1
        changed_path.write_bytes(changed)
        controls = {
            'absent_id': expect_refusal(client, '9ZZZ', RecordNotFoundError),
            'unsupported_ligand_address': expect_refusal(
                client, '6R6A', OpenPLBindJoinError
            ),
            'same_size_modified_catalog': expect_refusal(
                SnapshotOpenPLBindClient(training, index, changed_path),
                '7U2Z',
                OpenPLBindIntegrityError,
            ),
            'missing_catalog': expect_refusal(
                SnapshotOpenPLBindClient(
                    training, index, Path(scratch) / 'missing.json'
                ),
                '7U2Z',
                NotArchivedError,
            ),
        }
    assert controls == expected['negative_controls']
    receipt = {
        'format': 'bindingmt.openplbind_offline_receiving@1',
        'python': platform.python_version(),
        'sabueso': version('sabueso'),
        'sabueso_receipt_sha256': sha256(args.sabueso_receipt.read_bytes()).hexdigest(),
        'original_structure_7U2Z': original,
        'cases': cases,
        'negative_controls': controls,
    }
    print(json.dumps(receipt, ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
