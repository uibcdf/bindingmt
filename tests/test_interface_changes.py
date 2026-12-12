"""Fixed residue support, reference-frame sampling and observable signed changes."""

import json
from inspect import signature
from pathlib import Path

import molsysmt as msm
import numpy as np
import pytest
import pyunitwizard as puw
from pyunitwizard.record import QuantityRecord

import bindingmt as bmt


@pytest.fixture
def source():
    if 'return_report' not in signature(msm.structure.least_rmsd_fit).parameters:
        pytest.skip('MolSysMT #733 is required for a mapped fit.')
    path = Path(__file__).parent / 'data/interface_topomt_pisa/3a8ee979/input.pdb'
    return msm.convert(str(path), to_form='molsysmt.MolSys')


def _measure(source, **kwargs):
    copies = kwargs.pop('copies', {})
    return bmt.measure_interface_changes(
        {
            key: dict(molecular_system=value)
            for key, value in {**copies, 'base': source}.items()
        },
        reference_id='base',
        same_axis_chain_ids=kwargs.pop('same_axis_chain_ids', ('A', 'B')),
        cutoff=kwargs.pop('cutoff', '0.4 nm'),
        probe_radius=kwargs.pop('probe_radius', '1.4 angstrom'),
        n_sphere_points=240,
        **kwargs,
    )


def _translate(source, vector, selection='chain_index == 1'):
    return msm.structure.translate(
        source,
        selection=selection,
        translation=puw.quantity(np.array([[vector]]), 'nm'),
    )


def _values(record, field='bindingmt.burial.area'):
    power = 2 if field == 'bindingmt.burial.area' else 1
    unit = 'nm**2' if power == 2 else 'nm'
    quantity = QuantityRecord.from_dict(record).to_quantity(
        field=field, dimensionality={'[L]': power}, unit=unit, form='pint'
    )
    return np.asarray(puw.get_value(quantity, to_unit=unit))


def _xyz(system):
    return puw.get_value(msm.get(system, coordinates=True), to_unit='nm').copy()


def test_joint_rotation_and_translation_preserve_all_observables(source):
    turned = msm.structure.rotate(
        source, rotation=np.array([[0.0, -1.0, 0.0], [1.0, 0.0, 0.0], [0.0, 0.0, 1.0]])
    )
    joint = _translate(turned, [0.35, -0.6, 1.0], 'all')
    before = [_xyz(s) for s in (source, joint)]
    report = _measure(source, copies=dict(joint=joint))
    assert report == json.loads(json.dumps(report, allow_nan=False))
    assert report['comparison']['schema_version'] == '0.2'
    assert (
        report['comparison']['models']['joint']['vs_reference']['retention']['value']
        == 1
    )
    assert report['method']['surface_frame'] == 'reference_A'
    assert report['region']['B']['group_indices'] == [4, 5, 6, 7]
    assert report['region']['B']['atom_indices_by_group'][0] == [20, 21, 22, 23, 24]
    for row in report['measurements'].values():
        assert row['status'] == 'evaluated'
        np.testing.assert_allclose(
            _values(row['distances']['delta'], 'bindingmt.changes.delta'), 0, atol=1e-12
        )
        for record in row['surface']['delta'].values():
            np.testing.assert_allclose(_values(record), 0, atol=1e-12)
    for system, original in zip((source, joint), before):
        np.testing.assert_array_equal(_xyz(system), original)


def test_lost_pairs_still_have_distances_and_the_same_region(source):
    far = _translate(source, [0.0, 2.0, 0.0])
    report = _measure(source, copies=dict(far=far))
    base, row = [report['measurements'][key] for key in ('base', 'far')]
    pairs = [[i, i + 4] for i in range(4)]
    assert report['reference_group_pairs'] == pairs
    assert report['comparison']['models']['far']['vs_reference']['lost'] == pairs
    # In the fixture each A oxygen and its B beta carbon differ by
    # 2.1 and 2.7 angstrom along x and y before moving B.
    expected = np.hypot(0.21, 0.27)
    increased = np.hypot(0.21, 2.27)
    assert row['distances']['closest_atom_pairs'] == [
        [i + 3, i + 24] for i in range(0, 20, 5)
    ]
    np.testing.assert_allclose(
        _values(base['distances']['minimum'], 'bindingmt.changes.minimum'), expected
    )
    np.testing.assert_allclose(
        _values(row['distances']['delta'], 'bindingmt.changes.delta'),
        increased - expected,
    )
    initial = base['surface']['values']
    final = row['surface']['values']
    delta = row['surface']['delta']
    assert _values(initial['mean_side']) > 0
    assert _values(final['total']) == 0
    assert _values(delta['total']) == pytest.approx(-2 * _values(initial['mean_side']))
    for role in 'AB':
        loss = _values(initial[f'region_loss_{role}'])
        assert loss.sum() == pytest.approx(_values(initial[f'side_loss_{role}']))
        np.testing.assert_allclose(_values(delta[f'region_combined_area_{role}']), loss)
        np.testing.assert_allclose(
            _values(delta[f'region_isolated_area_{role}']), 0, atol=1e-12
        )
        np.testing.assert_allclose(_values(delta[f'region_loss_{role}']), -loss)


def test_empty_contact_region_has_no_distance_or_accessibility_vectors(source):
    far = _translate(source, [0.0, 2.0, 0.0])
    report = _measure(
        far,
        copies=dict(
            close=source,
            absent=None,
            missing=msm.extract(source, selection=list(range(39))),
        ),
    )
    assert report['region_status'] == 'empty' and report['reference_group_pairs'] == []
    assert (
        report['comparison']['models']['close']['vs_reference']['retention']['value']
        is None
    )
    row = report['measurements']['close']
    assert row['distances'] is None and row['status'] == 'evaluated'
    assert 'region_combined_area_A' not in row['surface']['values']
    assert _values(row['surface']['delta']['total']) > 0
    for key, code in [('absent', 'missing_geometry'), ('missing', 'axis_mismatch')]:
        row = report['measurements'][key]
        assert row['status'] == 'unavailable' and row['reason']['code'] == code
        assert row['distances'] is row['surface'] is None


def test_undefined_fit_preserves_the_observed_distance(source):
    sparse = msm.extract(source, selection=[1, 21])
    near = _translate(sparse, [0.0, -0.1, 0.0])
    report = _measure(sparse, copies=dict(near=near), cutoff='0.6 nm')
    row = report['measurements']['near']
    assert row['status'] == 'partial'
    assert row['surface']['status'] == 'undefined'
    assert row['surface']['reason'] == 'insufficient_mapped_backbone'
    assert row['surface']['values'] is row['surface']['delta'] is None
    np.testing.assert_allclose(
        _values(row['distances']['delta'], 'bindingmt.changes.delta'), [-0.1]
    )


def test_length_and_area_records_cross_unit_policies(source):
    near = _translate(source, [0.0, -0.02, 0.0])
    with puw.context(default_form='pint', standard_units=['pm', 'fs']):
        report = _measure(
            source, copies=dict(near=near), cutoff='400 pm', probe_radius='140 pm'
        )
    row = report['measurements']['near']
    np.testing.assert_allclose(
        _values(row['distances']['delta'], 'bindingmt.changes.delta'),
        np.hypot(0.21, 0.25) - np.hypot(0.21, 0.27),
    )
    assert _values(row['surface']['values']['mean_side']) > 0
    assert report['method']['probe_radius']['values'] == pytest.approx(0.14)


@pytest.mark.parametrize(
    'options',
    [
        dict(same_axis_chain_ids=None),
        dict(same_axis_chain_ids=('B', 'A')),
        dict(max_dense_pairs=399),
        dict(max_surface_evaluations=100),
        dict(max_grid_cells=1),
    ],
)
def test_requires_the_declared_axis_and_explicit_budgets(source, options):
    with pytest.raises(bmt.exceptions.ArgumentError):
        _measure(source, **options)


def test_tracking_observes_both_results_and_reuses_references(source, tmp_path):
    provider = pytest.importorskip('ackredit', minversion='0.9.0')
    far = _translate(source, [0.0, 2.0, 0.0])
    untracked = _measure(source, copies=dict(far=far))
    with provider.session('workflow'), provider.capture('two observations') as workflow:
        first = _measure(source, copies=dict(far=far), track_attribution=True)
        empty = _measure(far, track_attribution=True)
    assert empty['region_status'] == 'empty'
    receipt = first.pop('ackredit')
    assert first == untracked
    assert receipt['status'] == empty['ackredit']['status'] == 'tracked'
    saved = receipt['attribution']
    reused = empty['ackredit']['attribution']
    assert reused['context']['n_reference_pairs'] == 0
    assert saved['context']['n_reference_pairs'] == 4
    assert saved['context']['probe_radius']['values'] == pytest.approx(0.14)
    assert saved['context']['n_sphere_points'] == 240
    assert saved['context']['cutoff_nm'] == pytest.approx(0.4)
    assert (
        saved['context']['measurement_sha256']
        != reused['context']['measurement_sha256']
    )
    outer = workflow.attribution.to_dict()
    for result in [saved, reused, outer]:
        assert result['schema'] == 'ackredit.attribution@1'
        assert {
            item['title'] for item in result['items'] if item['type'] == 'software'
        } == {'BindingMT', 'MolSysMT'}
        assert {
            item['doi'] for item in result['items'] if item['type'] == 'article'
        } == {first['method']['attribution']['method_doi']}
        assert {role for use in result['uses'] for role in use['roles']} == {
            'executed_software',
            'scientific_criterion',
        }
    assert len(saved['uses']) == len(reused['uses']) == 3
    assert len(outer['uses']) == 6
    assert reused['items'] == saved['items']
    path = tmp_path / 'receipt.json'
    path.write_text(json.dumps(receipt, allow_nan=False))
    saved['items'][0]['title'] = 'changed'
    assert reused['items'][0]['title'] != 'changed'
    _check_fresh_reader(path, first['method']['producer'])


def _check_fresh_reader(path, producer):
    import subprocess
    import sys

    script = """
import sys, json
import bindingmt
assert 'ackredit' not in sys.modules
import ackredit
with ackredit.session('reader'):
    with open(sys.argv[1]) as stream:
        receipt = json.load(stream)
    data = receipt['attribution']
    restored = ackredit.Attribution.from_dict(data).to_dict()
    assert restored == data
    assert all(restored['context'][k] == v for k, v in json.loads(sys.argv[2]).items())
    assert ackredit.get_attribution().to_dict()['uses'] == []
"""
    subprocess.run(
        [sys.executable, '-B', '-c', script, str(path), json.dumps(producer)],
        check=True,
    )


def test_tracking_failure_is_diagnosed_after_science(source, monkeypatch):
    import warnings

    from bindingmt._private import interface_attribution as tracking
    from bindingmt._private.smonitor.warnings import AttributionWarning

    calls = []

    def failed():
        calls.append('load')
        raise RuntimeError('unavailable provider')

    monkeypatch.setattr(tracking, 'is_installed', lambda name: True)
    monkeypatch.setattr(tracking, '_load_provider', failed)
    normal = _measure(source)
    with pytest.raises(bmt.exceptions.ArgumentError):
        _measure(source, max_dense_pairs=1, track_attribution=True)
    assert not calls
    with pytest.warns(AttributionWarning) as captured:
        result = _measure(source, track_attribution=True)
    assert captured[0].message.code == 'BMT-W004'
    assert result.pop('ackredit') == dict(
        status='failed',
        diagnostic='BMT-W004',
        error_type='RuntimeError',
        attribution=None,
    )
    assert result == normal
    with warnings.catch_warnings():
        warnings.simplefilter('error', AttributionWarning)
        result = _measure(source, track_attribution=True)
    assert result.pop('ackredit')['status'] == 'failed'
    assert result == normal
    monkeypatch.setattr(tracking, 'is_installed', lambda name: False)
    result = _measure(source, track_attribution=True)
    assert result.pop('ackredit') == dict(status='unavailable', attribution=None)
    assert result == normal


@pytest.mark.parametrize('unusable', ['base', 'first'])
def test_unusable_surface_only_invalidates_dependent_deltas(
    source, monkeypatch, unusable
):
    from types import SimpleNamespace

    from bindingmt import interface_changes

    def observed(system, **kwargs):
        result = bmt.calculate_interface_burial(system, **kwargs).surface_calculation
        if kwargs['source_id'] == unusable:
            result['numerical']['burial_usable'] = False
        return SimpleNamespace(surface_calculation=result)

    monkeypatch.setattr(interface_changes, 'calculate_interface_burial', observed)
    report = _measure(
        source, copies=dict(first=msm.copy(source), second=msm.copy(source))
    )
    rows = report['measurements']
    assert rows[unusable]['reason']['code'] == 'inconsistent_negative_loss'
    assert rows[unusable]['surface']['values'] is None
    assert report['coverage']['distance_ids'] == ['first', 'second', 'base']
    assert rows['second']['surface']['values'] is not None
    if unusable == 'base':
        assert rows['second']['reason']['code'] == 'undefined_reference_surface'
        assert rows['second']['surface']['delta'] is None
        assert report['coverage']['surface_delta_ids'] == []
    else:
        assert rows['second']['status'] == 'evaluated'
        assert _values(
            rows['second']['surface']['delta']['mean_side']
        ) == pytest.approx(0)
        assert report['coverage']['surface_delta_ids'] == ['second', 'base']
