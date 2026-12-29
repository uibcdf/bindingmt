"""Read the reviewed AD4 physical-axis comparison without either optional engine."""

import json
from hashlib import sha256
from pathlib import Path

import numpy as np
import pyunitwizard as puw
from pyunitwizard.record import QuantityRecord

HERE = (
    Path(__file__).resolve().parents[2]
    / 'devguide/validation/data/water_probes_2026-12-28'
)


def test_physical_poses_and_generated_sites_stay_on_separate_axes():
    raw = (HERE / 'receive.json').read_bytes()
    assert (
        sha256(raw).hexdigest()
        == '697f8ebf5d0f4b1e6aeda2d99bca0126276ca6fe6bcdc90712d21fc9d8d21fd0'
    )
    report = json.loads(raw)
    control = (HERE / 'control.json').read_bytes()
    assert report['control_sha256'] == sha256(control).hexdigest()
    assert (
        report['physical_ligand_sha256'] == json.loads(control)['dry']['ligand_sha256']
    )
    assert report['physical_atom_serials'] == [*range(1, 13), 14]
    assert report['input_row_to_physical_atom_index'] == [*range(12), None, 12, None]
    assert report['site_branches'] == [[1, 7], [2, 14]]
    assert report['site_serials'] == [13, 15] and report['model_ids'] == ['1', '2']
    with puw.context(standard_units=['pm', 'fs']):

        def values(key, field):
            q = QuantityRecord.from_dict(report[key]).to_quantity(
                field='bindingmt.ad4.' + field, unit='angstrom'
            )
            return puw.get_value(q, to_unit='angstrom')

        sites = values('site_positions', 'site_positions')
        assert sites.shape == (2, 2, 3) and np.isfinite(sites).all()
        np.testing.assert_allclose(
            values('physical', 'rmsd.physical'),
            [[0.157927, 1.567916], [2.168120, 1.170756]],
        )
        np.testing.assert_allclose(
            values('heavy', 'rmsd.heavy'), [[0.160849, 1.615771], [2.179890, 1.139360]]
        )
