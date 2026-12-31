"""Core motion follows explicit paired axes in a shared docking frame."""

import json

import pytest
import pyunitwizard as puw

import bindingmt as bmt
from bindingmt._private.smonitor import ArgumentError


def inputs():
    return dict(
        pose=bmt.DockingPose(
            puw.quantity(
                [[1.0, 0.0, 0.0], [0.0, 2.0, 0.0], [4.0, 0.0, 0.0]], 'angstrom'
            ),
            pose_id='p',
        ),
        reference=puw.quantity(
            [[[0.1, 0.0, 0.0], [9.0, 0.0, 0.0], [0.0, 0.2, 0.0]]], 'nm'
        ),
        pose_atom_indices=[1, 0],
        reference_atom_indices=[2, 0],
        reference_id='parent',
        core_treatment='fixed',
    )


def test_known_displacements():
    case = inputs()
    first = bmt.evaluate_core_motion(**case)
    assert first['rmsd']['values'] == pytest.approx(0, abs=1e-12)
    case.update(pose_atom_indices=[1, 2], core_treatment='restrained')
    with puw.context(standard_units=['pm', 'fs']):
        moved = bmt.evaluate_core_motion(**case)
    assert moved['displacements']['values'] == pytest.approx([0.0, 3.0])
    assert moved['rmsd']['values'] == pytest.approx(3 / 2**0.5)
    assert moved['maximum']['values'] == pytest.approx(3)
    assert moved['maximum_position'] == 1
    assert json.loads(json.dumps(moved, allow_nan=False)) == moved
    assert case['pose_atom_indices'] == moved['pose_atom_indices']


@pytest.mark.parametrize(
    'key,value',
    [
        ('pose', None),
        ('pose_atom_indices', [1, 1]),
        ('pose_atom_indices', [True, 2]),
        ('pose_atom_indices', [1, 3]),
        ('reference_atom_indices', [0]),
        ('reference_atom_indices', [0, -1]),
        ('reference_atom_indices', [0, 3]),
        ('reference', puw.quantity([[1, 2, 3]], 'ps')),
        ('reference', [[0, 1, 2]]),
        ('core_treatment', 'post-filtered'),
        ('reference_id', ''),
    ],
)
def test_core_contract(key, value):
    case = inputs()
    case[key] = value
    with pytest.raises(ArgumentError):
        bmt.evaluate_core_motion(**case)
