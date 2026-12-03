"""Recover archived 3PTB bindings and reopen the inputs for the E4 browser review."""

import argparse
import gzip
import json
from hashlib import sha256
from pathlib import Path

import molsysmt as msm
import pyunitwizard as puw

import bindingmt as bmt
from bindingmt.exceptions import ArgumentError

NATIVE = 'e4_native_unevaluated_2026-11-07/attempts/empty-normal-01/output'
REORDERED = 'e4_view_editable_2026-11-08/attempts/normal-reordered/output'
ASSOCIATION_ARGS = (
    'pose_index',
    'pose_atom_indices',
    'partner_state_id',
    'receptor_state_id',
    'assume_aligned',
)


def archived(folder, name):
    return gzip.decompress((folder / f'{name}.gz').read_bytes())


def coverage(system):
    return {
        name: {
            'evaluated': bool(0 in analysis.evaluated_structure_indices),
            'occurrences': analysis.query().to_page()['total_count'],
        }
        for name, analysis in system.interactions.items()
    }


def restore(data, output):
    output.mkdir()
    retained = data / NATIVE / 'retained_pose'
    translated = data / NATIVE / 'translated_geometry_control'
    cases = {
        'retained': (retained, retained, 0, True, 3, 2),
        'reordered': (data / REORDERED, retained, 3, True, 3, 2),
        'coverage_control': (translated, translated, 0, False, 0, 0),
    }
    records = {}
    for name, (
        records_dir,
        carrier_dir,
        index,
        evaluated,
        hbonds,
        hydrophobic,
    ) in cases.items():
        result_bytes = archived(records_dir, 'result.json')
        association_bytes = archived(records_dir, 'association.json')
        carrier_bytes = archived(carrier_dir, 'bound_carrier.h5msm')
        path = output / f'{name}-found.h5msm'
        path.write_bytes(carrier_bytes)
        system = msm.h5msm.read(str(path))
        association = json.loads(association_bytes)
        assert association['pose_index'] == index
        args = {key: association[key] for key in ASSOCIATION_ARGS}
        args['coordinate_tolerance'] = puw.quantity(
            **association['coordinate_tolerance']
        )
        result = bmt.DockingResult.from_dict(json.loads(result_bytes))
        live = bmt.bind_interactions(result, system, **args)
        assert live.association == association
        if name == 'retained':
            crossed = result, args
        if name == 'coverage_control':
            try:
                bmt.bind_interactions(crossed[0], system, **crossed[1])
            except ArgumentError as error:
                assert 'coordinates differ' in str(error)
            else:
                raise AssertionError('The crossed carrier was admitted.')
            measured = coverage(live.to_molecular_system())
            snapshot_sha256 = None
        else:
            snapshot = bmt.h5bdm.write_pose_interactions(output / f'{name}.h5bdm', live)
            with bmt.h5bdm.read(snapshot) as archive:
                assert archive.read_docking_result().to_dict() == result.to_dict()
                pose = archive.verify_pose_binding(index)
                assert pose['pose_id'] == association['pose_id']
                assert pose['structure_index'] == 0
                measured = coverage(archive.read_molecular_system())
            snapshot_sha256 = sha256(snapshot.read_bytes()).hexdigest()
        assert measured == {
            'hbonds': {'evaluated': evaluated, 'occurrences': hbonds},
            'hydrophobic': {'evaluated': True, 'occurrences': hydrophobic},
        }
        records[name] = {
            'source_result_sha256': sha256(result_bytes).hexdigest(),
            'source_association_sha256': sha256(association_bytes).hexdigest(),
            'source_carrier_sha256': sha256(carrier_bytes).hexdigest(),
            'h5bdm_sha256': snapshot_sha256,
            'pose_id': association['pose_id'],
            'pose_index': index,
            'structure_index': 0,
            'original_pose_count': len(result),
            'coverage': measured,
        }
    receipt = {
        'cases': records,
        'crossed_carrier_refused': True,
        'browser_observed': False,
    }
    (output / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps(receipt, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data', type=Path)
    parser.add_argument('output', type=Path)
    options = parser.parse_args()
    restore(options.data, options.output)
