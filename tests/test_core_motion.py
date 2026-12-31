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


def test_core_capture_is_private_and_runs_once(tmp_path, monkeypatch):
    rec = pytest.importorskip('recorda')
    from bindingmt import core_motion

    monkeypatch.setenv('RECORDA_JOURNAL_DIR', str(tmp_path / 'private'))
    case = inputs()
    case['reference_info'] = {'note': 'private-source'}
    native = bmt.evaluate_core_motion(**case)
    assert not (tmp_path / 'private').exists()
    calls = []
    compute = core_motion._measure

    def count(*args):
        calls.append(1)
        return compute(*args)

    monkeypatch.setattr(core_motion, '_measure', count)
    report, view = bmt.evaluate_core_motion(**case, return_recorda=True)
    assert native == report and len(calls) == 1
    assert rec.inspect_operation(view.journal_path, view.operation_id) == view
    root = view.operations[0]
    assert root['name'] == 'bindingmt.evaluate_core_motion'
    assert root['parameters']['core_treatment'] == 'fixed'
    summary = root['outputs']['decision']
    assert summary['pairs'] == 2 and summary['maximum'] == native['maximum']
    assert 'displacements' not in summary
    assert 'private-source' not in json.dumps(root)
    with rec.session('owner', path=tmp_path / 'shared'):
        with rec.call('before'):
            pass
        assert bmt.evaluate_core_motion(**case) == native
        report, view = bmt.evaluate_core_motion(**case, return_recorda=True)
        with rec.call('after'):
            pass
    assert report == native and len(calls) == 3
    assert rec.inspect_operation(view.journal_path, view.operation_id) == view
    assert not {'before', 'after'}.intersection(op['name'] for op in view.operations)
    with rec.session(
        'private',
        path=tmp_path / 'suppressed',
        capture_policy=rec.CapturePolicy(outputs=False),
    ):
        _, view = bmt.evaluate_core_motion(**case, return_recorda=True)
        assert not view.operations[0]['outputs']
    with rec.session(
        'other',
        path=tmp_path / 'excluded',
        capture_policy=rec.CapturePolicy(profiles=['different']),
    ):
        _, view = bmt.evaluate_core_motion(**case, return_recorda=True)
        assert view.status == 'excluded_by_policy' and view.operation_id is None
    expected = ValueError('sentinel')

    def fail(*args):
        raise expected

    monkeypatch.setattr(core_motion, '_measure', fail)
    with rec.session('rejected', path=tmp_path / 'refused'):
        with pytest.raises(ValueError) as caught:
            bmt.evaluate_core_motion(**case, return_recorda=True)
    assert caught.value is expected
    assert rec.inspect(tmp_path / 'refused').operations[0]['outputs']['rejection'] == {
        'error_type': 'ValueError'
    }


def test_new_operations_refuse_recording_before_work(monkeypatch):
    from bindingmt._private import recording
    from bindingmt._private.smonitor import LibraryNotFoundError

    monkeypatch.setattr(recording, '_recording_provider', lambda: object())
    for operation, kwargs in (
        (bmt.evaluate_core_motion, inputs()),
        (bmt.compare_water_docking, dict(water_runs={})),
    ):
        with pytest.raises(ArgumentError):
            operation(**kwargs, return_recorda=1)
        with pytest.raises(LibraryNotFoundError):
            operation(**kwargs, return_recorda=True)
