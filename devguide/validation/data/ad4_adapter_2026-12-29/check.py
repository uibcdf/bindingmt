"""Run the AD4 recipe and independently reopen the two saved results."""

import argparse
import gzip
import json
import os
import re
import sys
from hashlib import sha256
from pathlib import Path

import molsysmt as msm
import numpy as np
import pyunitwizard as puw
from pyunitwizard.record import QuantityRecord

import bindingmt as bmt

DATA = Path(__file__).resolve().parent.parent
ROOT = DATA.parents[2]
BOOK = ROOT / 'examples/binding_cases/ad4_docking.md'


def checked(path, expected):
    raw = path.read_bytes()
    assert sha256(raw).hexdigest() == expected
    return json.loads(raw)


def execute(folder, reference):
    os.chdir(ROOT)
    os.environ['AD4_EXAMPLE'] = str(reference)
    blocks = re.findall(r'```python\n(.*?)\n```', BOOK.read_text(), re.S)
    assert len(blocks) == 3
    scope = {}
    for block in blocks:
        exec(compile(block, str(BOOK), 'exec'), scope)
    folder.mkdir()
    for mode, result in scope['results'].items():
        raw = json.dumps(result.to_dict(), allow_nan=False).encode()
        (folder / f'{mode}.json.gz').write_bytes(gzip.compress(raw, mtime=0))


def audit(folder, archive, control, maps):
    for mode in ('dry', 'hydrated'):
        wet = mode == 'hydrated'
        expected = control[mode]
        with gzip.open(folder / f'{mode}.json.gz') as stream:
            record = json.load(stream)
        assert bmt.audit_result(record)['status'] == 'consistent'
        result = bmt.DockingResult.from_dict(record)
        assert (len(result), result.protocol_info['parameters']['scoring']) == (
            2,
            'ad4',
        )
        provenance = result.provenance
        artifacts = provenance['backend_artifacts']
        bmt.verify_captured_inputs(artifacts)
        assert artifacts['partner']['sha256'] == expected['ligand_sha256']
        assert artifacts['receptor']['sha256'] == maps['sha256'][maps['receptor_pdbqt']]
        output = provenance['backend_output']
        evidence = output['autodock4']
        assert evidence['maps'] == dict(
            maps,
            hydrated=wet,
            required_map_types=[
                t for t in maps['required_map_types'] if wet or t != 'W'
            ],
        )
        assert evidence['staged_map_types'] == expected['map_types']
        assert output['engine_info']['seed'] == control['seed']
        assert output['engine_info']['weights'] == expected['weights']
        assert 'compute_vina_maps' not in output['resolved_calls']
        assert (
            Path(output['resolved_calls']['load_maps']['map_prefix_filename']).name
            == 'grid'
        )
        raw = (archive / 'raw' / f'{mode}-123.pdbqt').read_bytes()
        assert (
            sha256(raw).hexdigest() == evidence['raw_sha256'] == expected['raw_sha256']
        )
        assert raw == evidence['raw_pdbqt'].encode()
        totals = QuantityRecord.from_dict(expected['totals']).to_quantity(
            field=f'bindingmt.ad4.{mode}.totals', unit='kcal/mol'
        )
        matrix = np.asarray(output['energies'])
        assert matrix.shape == (2, 5)
        np.testing.assert_array_equal(
            matrix[:, 0], puw.get_value(totals, to_unit='kcal/mol')
        )
        assert output['energy_columns'] == [
            'total',
            'inter',
            'intra',
            'torsions',
            'unbound',
        ]
        np.testing.assert_array_equal(
            matrix[:, 4],
            [
                float(line.split()[-1])
                for line in raw.splitlines()
                if line.startswith(b'REMARK UNBOUND:')
            ],
        )
        physical = 'pdbqt_text:' + raw.decode()
        if wet:
            projection = msm.form.string_pdbqt_text.read_hydrated_poses(physical)
            physical = projection['physical_pdbqt_text']
            report = evidence['output_projection']
            assert report == projection['report']
            assert (
                evidence['input_projection']['physical_sha256']
                == control['dry']['ligand_sha256']
            )
            for pose in report['poses']:
                assert [(s['serial'], s['branch_serials']) for s in pose['sites']] == [
                    (13, [1, 7]),
                    (15, [2, 14]),
                ]
        else:
            assert evidence['input_projection'] is evidence['output_projection'] is None
        assert (
            list(msm.get(physical, element='atom', atom_id=True))
            == control['physical_ligand']['atom_ids']
        )
        xyz = msm.get(physical, element='atom', coordinates=True)
        assert xyz.shape == (2, 13, 3)
        for pose, coords, row in zip(result, xyz, matrix, strict=True):
            np.testing.assert_allclose(
                puw.get_value(pose.coordinates, to_unit='angstrom'),
                puw.get_value(coords, to_unit='angstrom'),
                atol=1e-10,
                rtol=0,
            )
            np.testing.assert_array_equal(
                [pose.scores[key] for key in ('ad4', 'inter', 'intra', 'torsion')],
                row[:4],
            )
        print(mode, evidence['raw_sha256'], xyz.shape, matrix.tolist(), 'verified')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('folder', type=Path)
    parser.add_argument('archive', type=Path)
    parser.add_argument(
        '--run', type=Path, help='Run both searches using this example directory.'
    )
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError('Keep validation assertions enabled.')
    control = checked(
        DATA / 'water_probes_2026-12-28/control.json',
        '1e9a7b661a0bd486720ec8484556f28a4267636015b87e78d41abd74dad92eaa',
    )
    maps = checked(
        DATA / 'autodock4_maps_2026-12-28/maps.json', control['map_report_sha256']
    )
    folder = args.folder.resolve()
    archive = args.archive.resolve()
    with puw.context(standard_units=['nm', 'ps']):
        if args.run:
            execute(folder, args.run.resolve())
        else:
            sys.modules['vina'] = None
        audit(folder, archive, control, maps)
