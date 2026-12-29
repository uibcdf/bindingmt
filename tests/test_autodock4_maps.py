"""Offline AutoGrid4 inventory and grid checks. No optional engine or data."""

import hashlib
import json
import sys

import numpy as np
import pytest
import pyunitwizard as puw
from pyunitwizard.record import QuantityRecord

import bindingmt as bmt
from bindingmt._private.smonitor import ArgumentError


def grid():
    header = (
        b'GRID_PARAMETER_FILE rec.gpf\nGRID_DATA_FILE rec.maps.fld\n'
        b'MACROMOLECULE rec.pdbqt\nSPACING 0.375\n'
        b'NELEMENTS 2 4 6\nCENTER 0 -1 2.5\n'
    )
    return header + b'-0.125\n' * 104 + b'3e-2\n'


@pytest.fixture
def inputs(tmp_path, monkeypatch):
    monkeypatch.setitem(sys.modules, 'vina', None)
    prefix = tmp_path / 'box[0].v2'
    receptor = tmp_path / 'rec.pdbqt'
    receptor.write_bytes(b'REMARK external receptor bytes\n')
    for name in ['A', 'OA', 'HD', 'd', 'e', 'W']:
        (tmp_path / f'{prefix.name}.{name}.map').write_bytes(grid())
    # A literal prefix cannot expand to another grid.
    (tmp_path / 'box0.v2.C.map').write_bytes(b'invalid')
    return dict(
        map_prefix=prefix,
        receptor_pdbqt=receptor,
        ligand_types=['OA', 'A', 'A'],
        hydrated=True,
    )


def map_path(inputs, name):
    prefix = inputs['map_prefix']
    return prefix.parent / f'{prefix.name}.{name}.map'


@pytest.mark.parametrize('unit', ['nm', 'pm'])
def test_grid_report_is_detached_and_uses_the_declared_wire_lengths(inputs, unit):
    files = [
        inputs['receptor_pdbqt'],
        *(map_path(inputs, t) for t in ['A', 'OA', 'HD', 'W', 'd', 'e']),
    ]
    expected = {
        path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in files
    }
    with puw.context(standard_units=[unit, 'fs' if unit == 'pm' else 'ps']):
        result = bmt.validate_autodock4_maps(**inputs)
        assert result['sha256_status'] == 'recorded'
        assert result['sha256'] == expected
        result = bmt.validate_autodock4_maps(**inputs, expected_sha256=expected)
        assert json.loads(json.dumps(result, allow_nan=False)) == result
        assert result['required_map_types'] == ['A', 'OA', 'W', 'd', 'e']
        assert result['map_types'] == ['A', 'HD', 'OA', 'W', 'd', 'e']
        assert result['grid']['nelements'] == [2, 4, 6]
        assert result['grid']['shape'] == [3, 5, 7]
        assert result['grid']['samples_per_map'] == 105
        for field, values in [
            ('center', [0, -100, 250]),
            ('spacing', 37.5),
            ('size', [75, 150, 225]),
        ]:
            saved = result['grid'][field]
            q = QuantityRecord.from_dict(saved).to_quantity(
                field='bindingmt.autodock4.' + field, unit='pm'
            )
            np.testing.assert_allclose(puw.get_value(q, to_unit='pm'), values)
    expected.clear()
    inputs['ligand_types'].clear()
    assert result['sha256_status'] == 'matched'
    assert len(result['sha256']) == 7
    assert result['ligand_types'] == ['A', 'OA']


def test_dry_only_needs_declared_maps_and_two_common_maps(inputs):
    map_path(inputs, 'W').unlink()
    inputs.pop('hydrated')
    inputs['map_prefix'] = str(inputs['map_prefix'])
    assert bmt.validate_autodock4_maps(**inputs)['required_map_types'] == [
        'A',
        'OA',
        'd',
        'e',
    ]


@pytest.mark.parametrize('label', ['W', 'e', 'd', 'A', 'OA'])
def test_required_map_absent(inputs, label):
    map_path(inputs, label).unlink()
    with pytest.raises(ArgumentError, match='Missing required maps') as error:
        bmt.validate_autodock4_maps(**inputs)
    assert label in str(error.value)


@pytest.mark.parametrize(
    'old,new,reason',
    [
        (b'rec.pdbqt', b'other.pdbqt', 'MACROMOLECULE'),
        (b'rec.gpf', b'other.gpf', 'source declarations'),
        (b'rec.maps.fld', b'other.fld', 'source declarations'),
        (b'CENTER 0', b'CENTER 1', 'geometry'),
        (b'0.375', b'0.250', 'geometry'),
        (b'2 4 6', b'4 2 6', 'geometry'),
        (b'2 4 6', b'2 4 5', 'NELEMENTS'),
        (b'2 4 6', b'2 0 6', 'NELEMENTS'),
        (b'2 4 6', b'2 -2 6', 'NELEMENTS'),
        (b'2 4 6', b'2 4.0 6', 'NELEMENTS'),
        (b'2 4 6', b'2  4 6', 'NELEMENTS'),
        (b'CENTER 0', b'CENTER inf', 'CENTER'),
        (b'CENTER 0', b'CENTER 0_0', 'CENTER'),
        (b'0.375', b'NaN', 'SPACING'),
        (b'0.375', b'0', 'SPACING'),
        (b'0.375', b'-1', 'SPACING'),
        (b'3e-2\n', b'', '104 samples'),
        (b'3e-2', b'1e309', 'invalid or extra'),
        (b'3e-2', b'NaN', 'invalid or extra'),
        (b'3e-2', b'', 'invalid or extra'),
        (b'3e-2', b'4 5', 'invalid or extra'),
        (b'3e-2', b'1\n2', 'invalid or extra'),
        (b'3e-2', b'1_7', 'invalid or extra'),
        (b'GRID_DATA_FILE', b'CENTER', 'GRID_DATA_FILE'),
    ],
)
def test_even_an_additional_map_must_be_well_formed(inputs, old, new, reason):
    map_path(inputs, 'HD').write_bytes(grid().replace(old, new, 1))
    with pytest.raises(ArgumentError, match=reason):
        bmt.validate_autodock4_maps(**inputs)


@pytest.mark.parametrize(
    'role', ['receptor', 'water', 'extra', 'missing_hash', 'malformed_hash']
)
def test_expected_inventory_covers_every_map_and_the_receptor(inputs, role):
    expected = bmt.validate_autodock4_maps(**inputs)['sha256']
    if role == 'water':
        map_path(inputs, 'W').write_bytes(grid().replace(b'3e-2', b'0.031'))
    elif role == 'receptor':
        inputs['receptor_pdbqt'].write_bytes(b'REMARK other bytes, same name\n')
    elif role == 'extra':
        map_path(inputs, 'N').write_bytes(grid())
    elif role == 'missing_hash':
        expected.pop('rec.pdbqt')
    else:
        expected['rec.pdbqt'] = False
    with pytest.raises(ArgumentError, match='expected_sha256'):
        bmt.validate_autodock4_maps(**inputs, expected_sha256=expected)


@pytest.mark.parametrize(
    'key,value',
    [
        ('map_prefix', None),
        ('receptor_pdbqt', 42),
        ('hydrated', 1),
        ('ligand_types', None),
        ('ligand_types', 'OA'),
        ('ligand_types', []),
        ('ligand_types', [1]),
        ('ligand_types', ['W']),
        ('ligand_types', ['e']),
        ('ligand_types', ['Cl', 'CL']),
        ('expected_sha256', []),
    ],
)
def test_explicit_map_arguments(inputs, key, value):
    inputs[key] = value
    with pytest.raises(ArgumentError, match=key):
        bmt.validate_autodock4_maps(**inputs)


@pytest.mark.parametrize('defect', ['missing', 'empty', 'directory'])
def test_receptor_file_required(inputs, defect):
    path = inputs['receptor_pdbqt']
    path.unlink()
    if defect == 'empty':
        path.touch()
    elif defect == 'directory':
        path.mkdir()
    with pytest.raises(ArgumentError, match='receptor_pdbqt'):
        bmt.validate_autodock4_maps(**inputs)


def test_a_header_path_is_evidence_only_and_newlines_are_hashed(inputs):
    for path in inputs['map_prefix'].parent.glob('*.map'):
        if path.name.startswith(inputs['map_prefix'].name):
            path.write_bytes(
                grid()
                .replace(b'rec.pdbqt', b'absent/rec.pdbqt')
                .replace(b'\n', b'\r\n')
            )
    result = bmt.validate_autodock4_maps(**inputs)
    assert result['grid']['macromolecule'] == 'absent/rec.pdbqt'
    path = map_path(inputs, 'W')
    assert result['sha256'][path.name] == hashlib.sha256(path.read_bytes()).hexdigest()


def test_no_grid_can_have_unrepresentable_bounds(inputs):
    for label in ['A', 'OA', 'HD', 'd', 'e', 'W']:
        map_path(inputs, label).write_bytes(grid().replace(b'0.375', b'1e308'))
    with pytest.raises(ArgumentError, match='representable extents'):
        bmt.validate_autodock4_maps(**inputs)
