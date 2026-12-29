"""Reopen the 46 complete fixed-score records and tie them to the two Git tables."""

import argparse
import gzip
import json
import sys
from pathlib import Path

import numpy as np
import pyunitwizard as puw

import bindingmt as bmt
from bindingmt.evaluation import _coordinates_record, _digest

HERE = Path(__file__).resolve().parent


def audit(archive):
    sys.modules['vina'] = None
    data = json.loads((HERE / 'fixed.json').read_bytes())
    assert set(data['methods']) == {'vina', 'vinardo'}
    assert set(data['efforts']) == {'1', '8'}
    count = 0
    for effort, arms in data['efforts'].items():
        original = json.loads((HERE / f'effort-{effort}.json').read_bytes())
        assert arms.keys() == original.keys()
        for mode, cases in arms.items():
            assert cases.keys() == original[mode].keys()
            for case, observed in cases.items():
                rows = original[mode][case]['poses']
                for row, fixed in zip(rows, observed['poses'], strict=True):
                    assert fixed['pose_id'] == row['pose_id']
                    assert fixed['coordinates_sha256'] == row['coordinates_sha256']
                    path = archive / effort / (row['pose_id'] + '.json.gz')
                    with gzip.open(path) as stream:
                        record = json.load(stream)
                    report = record['projection']
                    assert (
                        report['source_payload']['sha256']
                        == data['physical_template_sha256']
                    )
                    assert report['output_payload']['sha256'] == fixed['partner_sha256']
                    assert report['output_to_coordinate_atom_indices'] == list(
                        range(13)
                    )
                    assert record['evaluations'].keys() == data['methods'].keys()
                    for method, pose in record['evaluations'].items():
                        audit_record(pose, row, fixed, method, data['methods'][method])
                        count += 1
    assert count == 46
    print(count, 'score captures verified with Vina blocked')


def audit_record(pose, row, fixed, method, expected):
    assert bmt.audit_pose(pose)['status'] == 'consistent'
    assert pose['pose_id'] == row['pose_id'] and pose['rank'] == row['rank']
    coords = bmt.DockingPose.from_dict(pose).coordinates
    assert np.shape(puw.get_value(coords)) == (13, 3)
    assert (
        _digest(_coordinates_record(coords[:12], 'pose')) == row['coordinates_sha256']
    )
    (entry,) = pose['metadata']['scoring_history']
    artifacts = entry['backend_artifacts']
    bmt.verify_captured_inputs(artifacts)
    assert artifacts['partner']['sha256'] == fixed['partner_sha256']
    assert artifacts['receptor']['sha256'] == expected['context']['receptor_sha256']
    key = method + '.lig_inter'
    assert pose['scores'][key] == fixed['lig_inter'][method]
    assert entry['scores'][key] == pose['scores'][key]
    definition = pose['metadata']['score_definitions'][key]
    assert definition == {
        **{k: v for k, v in expected.items() if k != 'producer'},
        'context': {**expected['context'], 'partner_sha256': fixed['partner_sha256']},
    }
    assert {k: entry[k] for k in expected['producer']} == expected['producer']


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('archive', type=Path)
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError('Run with validation assertions enabled.')
    with puw.context(standard_units=['nm', 'ps']):
        audit(args.archive)
