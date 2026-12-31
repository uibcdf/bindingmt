"""Check and summarize the native coordinate handoff without the optimizer."""

import json
import sys
from hashlib import sha256
from pathlib import Path

import numpy as np
import pyunitwizard as puw

import bindingmt as bmt

NAMES = ('parent', 'methyl', 'amide', 'isobutyl')
WATERS = [[8926, 8927, 8928], [8929, 8930, 8931], [19261, 19262, 19263]]


def receive(folder, extended=False):
    population = []
    original = None
    treatments = ('free',) if extended else ('fixed', 'restrained', 'free')
    expected = {(n, k) for n in (2, 3) for k in treatments}
    for ligand in NAMES:
        root = (folder / 'extended' if extended else folder) / ('gal-' + ligand)
        native = json.loads((root / 'poses.json').read_bytes())
        reference = np.load(root / 'reference_nm.npy')
        header = {k: v for k, v in native.items() if k != 'rows'}
        header['reference_sha256'] = sha256(
            (root / 'reference_nm.npy').read_bytes()
        ).hexdigest()
        if original is None:
            original = header
        assert original == header and reference.shape == (23767, 3)
        start = native['starts'][ligand]
        assert len(native['rows']) == len(expected)
        assert native['protocol']['maxiter'] == (1500 if extended else 500)
        if extended:
            base = folder / root.name
            first = json.loads((base / 'poses.json').read_bytes())
            assert (
                header['reference_sha256']
                == sha256((base / 'reference_nm.npy').read_bytes()).hexdigest()
            )
            assert {**first['protocol'], 'maxiter': 1500} == native['protocol']
            assert first['starts'] == native['starts']
            previous = {r['id']: r for r in first['rows']}
        assert {(len(r['waters']), r['treatment']) for r in native['rows']} == expected
        for row in native['rows']:
            assert (
                row['ligand'] == ligand
                and row['waters'] == WATERS[: len(row['waters'])]
            )
            assert row['id'] == f'{ligand}-{len(row["waters"])}-{row["treatment"]}'
            xyz = np.asarray(row['coordinates_nm'])
            if extended:
                old = previous[row['id']]
                assert row['waters'] == old['waters']
                stopped = old['status']['iterations'] == 500
                assert ('step500_nm' in row) == stopped
                if not stopped:
                    assert row['status'] == old['status']
                np.testing.assert_array_equal(
                    row.get('step500_nm', xyz), old['coordinates_nm']
                )
            assert xyz.shape == (len(start['elements']), 3)
            assert len(start['pose_atom_indices']) == 44
            pose = bmt.DockingPose(
                puw.quantity(xyz, 'nm'),
                pose_id=row['id'],
                partner_state_id=ligand,
                receptor_state_id='three' if len(row['waters']) == 3 else 'two',
            )
            report = bmt.evaluate_core_motion(
                pose,
                puw.quantity(reference, 'nm'),
                pose_atom_indices=start['pose_atom_indices'],
                reference_atom_indices=native['source_indices'],
                reference_id=native['frame'],
                core_treatment=row['treatment'],
                reference_info=dict(
                    trace_sha256=native['trace_sha256'], water_triples=row['waters']
                ),
            )
            assert report == row['measurement']
            assert (
                report['rmsd']['values'] == row['rmsd_angstrom']
                and report['maximum']['values'] == row['max_angstrom']
            )
            assert (
                native['source_indices'][report['maximum_position']]
                == row['max_source']
            )
            if row['treatment'] == 'fixed':
                assert row['max_angstrom'] < 1e-6
            population.append(
                {
                    k: v
                    for k, v in row.items()
                    if k not in ('measurement', 'coordinates_nm', 'step500_nm')
                }
            )
    out = {k: v for k, v in original.items() if k != 'starts'}
    out['starts'] = {
        name: {k: v for k, v in start.items() if k != 'coordinates_nm'}
        for name, start in original['starts'].items()
    }
    out['rows'] = population
    return out


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep validation assertions enabled.')
    assert sys.argv[3:] in ([], ['--extended'])
    data = receive(Path(sys.argv[1]), extended=bool(sys.argv[3:]))
    Path(sys.argv[2]).write_text(json.dumps(data, indent=2, allow_nan=False) + '\n')
