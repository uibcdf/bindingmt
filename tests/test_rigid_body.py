"""Exercise bounded motion directly on an existing Cartesian assembly."""

import json
from pathlib import Path

import molsysmt as msm
import numpy as np
import pytest
import pyunitwizard as puw

import bindingmt as bmt


@pytest.fixture
def native():
    if not hasattr(msm.structure, 'get_steric_overlaps'):
        pytest.skip('Requires MolSysMT #737.')
    path = Path(__file__).parent / 'data/interface_topomt_pisa/3a8ee979/input.pdb'
    return msm.convert(str(path), to_form='molsysmt.MolSys')


def _shift(system, y):
    return msm.structure.translate(
        system,
        selection='chain_index==1',
        translation=puw.quantity(np.array([[[0.0, y, 0.0]]]), 'nm'),
    )


def _sample(system, **options):
    settings = dict(
        source_id='assembly',
        fixed_chain_index=0,
        mobile_chain_index=1,
        rotation_center='mobile_heavy_centroid',
        max_translation='0.1 nm',
        max_rotation='2 degree',
        min_contact_retention=0.4,
        move_existing=True,
    )
    return bmt.sample_rigid_body_poses(system, **{**settings, **options})


def _xyz(system):
    return np.array(
        puw.get_value(msm.get(system, coordinates=True), to_unit='nm')[0], copy=True
    )


def _internal(xyz):
    return np.linalg.norm(xyz[:, None, :] - xyz[None, :, :], axis=-1)


def test_baseline_without_permission_compatible_and_absent_interfaces(
    native, monkeypatch
):
    def forbidden(*args, **kwargs):
        pytest.fail('Motion needs permission, contacts and an initial overlap.')

    clash = _shift(native, -0.1)
    far = _shift(native, 2.0)
    monkeypatch.setattr(msm.structure, 'translate', forbidden)
    monkeypatch.setattr(msm.structure, 'rotate', forbidden)
    control = bmt.sample_rigid_body_poses(
        clash,
        source_id='control',
        fixed_chain_index=0,
        mobile_chain_index=1,
        max_translation='1 angstrom',
        max_rotation='2 degree',
        rotation_center='mobile_heavy_centroid',
        min_contact_retention=0.8,
    )
    r = control['report']
    assert not control['molecular_systems'] and not r['candidates']
    assert r['baseline']['n_overlaps'] == 12
    assert r['stop_reason'] == 'baseline_only' and r['attempts'] == 0
    assert r['improvement_found'] is None and not r['budget_exhausted']
    assert _sample(native)['report']['stop_reason'] == 'no_overlaps'
    empty = _sample(far)['report']
    assert (
        empty['stop_reason'] == 'no_interface_contacts'
        and not empty['baseline']['group_pairs']
    )
    assert empty['improvement_found'] is None


def test_rigid_replay_recovery_maps_and_independent_copies(native):
    clash = _shift(native, -0.1)
    before = _xyz(clash)
    out = _sample(clash, max_candidates=12)
    r = out['report']
    assert r == json.loads(json.dumps(r, allow_nan=False))
    assert r['search_size'] == 24 and r['attempts'] == 12
    assert r['budget_exhausted'] and not r['search_complete'] and r['improvement_found']
    assert (
        r['atom_map'] == list(range(40))
        and r['group_map'] == list(range(8))
        and r['chain_map'] == [0, 1]
    )
    fixed, mobile = r['occurrences']
    assert [fixed['copy_id'], mobile['copy_id']] == ['copy-0', 'copy-1']
    a, b = fixed['atom_indices'], mobile['atom_indices']
    assert a == list(range(20)) and b == list(range(20, 40))
    assert r['trials'][2]['reason'] == 'peak_increased'
    assert r['trials'][2]['n_overlaps'] < r['baseline']['n_overlaps']
    assert r['candidates'][0]['retention'] == dict(
        numerator=4, denominator=10, value=0.4
    )
    assert r['candidates'][0]['contacts']['n_overlaps'] == 0
    poses = out['molecular_systems']
    np.testing.assert_allclose(_xyz(poses[0]), _xyz(native), rtol=0, atol=1e-12)
    assert any(row['transform']['angle_rad'] for row in r['candidates'])
    for pose, row in zip(poses, r['candidates'], strict=True):
        xyz = _xyz(pose)
        np.testing.assert_array_equal(xyz[a], before[a])
        np.testing.assert_allclose(
            _internal(xyz[b]), _internal(before[b]), atol=1e-12, rtol=0
        )
        t = row['transform']
        assert t['length_unit'] == 'nm'
        c, rotation = t['rotation_center'], np.array(t['rotation'])
        np.testing.assert_allclose(c, np.mean(before[b], axis=0), atol=1e-12)
        assert np.linalg.det(rotation) == pytest.approx(1.0)
        assert np.linalg.norm(t['translation']) <= r['max_translation_nm']
        assert abs(t['angle_rad']) <= r['max_rotation_rad']
        replay = (before[b] - c) @ rotation.T + c + t['translation']
        np.testing.assert_allclose(xyz[b], replay, rtol=0, atol=1e-12)
    second = _xyz(poses[1])
    msm.set(
        poses[0], element='atom', coordinates=puw.quantity(np.zeros((1, 40, 3)), 'nm')
    )
    np.testing.assert_array_equal(_xyz(poses[1]), second)
    np.testing.assert_array_equal(_xyz(clash), before)
    repeat = _sample(clash, max_candidates=1)
    assert r['trials'] == repeat['report']['trials']
    assert r['candidates'][:1] == repeat['report']['candidates']


def test_exchanged_chain_roles_and_units(native):
    model = _shift(native, -0.1)
    with puw.context(default_form='pint', standard_units=['pm', 'fs']):
        r = _sample(
            model,
            fixed_chain_index=1,
            mobile_chain_index=0,
            rotation_center=puw.quantity(np.array([10.0, 20.0, 30.0]), 'pm'),
            max_rotation='0.04 radians',
            max_translation='100 pm',
            max_attempts=6,
        )
    fixed, mobile = r['report']['occurrences']
    assert fixed['chain_id'] == 'B' and mobile['chain_id'] == 'A'
    assert r['report']['rotation_center_nm'] == pytest.approx([0.01, 0.02, 0.03])
    assert r['report']['max_translation_nm'] == pytest.approx(0.1)
    assert r['report']['max_rotation_rad'] == pytest.approx(0.04)
    assert all(i >= 4 and j < 4 for i, j in r['report']['baseline']['group_pairs'])
    assert r['report']['candidates'][0]['contacts']['n_overlaps'] == 0
    np.testing.assert_allclose(
        _xyz(r['molecular_systems'][0])[:20],
        _xyz(model)[:20] + [0.0, -0.1, 0.0],
        atol=1e-12,
    )
    np.testing.assert_array_equal(
        _xyz(r['molecular_systems'][0])[20:], _xyz(model)[20:]
    )


def test_hydrogen_moves_with_mobile_chain_but_does_not_score(native, tmp_path):
    source = Path(__file__).parent / 'data/interface_topomt_pisa/3a8ee979/input.pdb'
    path = tmp_path / 'with_h.pdb'
    path.write_text(
        source.read_text().replace(
            'TER      42',
            'ATOM     42  HA  ALA B   4       0.000   5.000  12.100  1.00  0.00           H\n'
            'TER      43',
        )
    )
    model = _shift(msm.convert(str(path), to_form='molsysmt.MolSys'), -0.1)
    output = _sample(model, max_attempts=5)
    r = output['report']
    mobile = r['occurrences'][1]
    assert mobile['atom_indices'] == list(range(20, 41))
    assert mobile['heavy_atom_indices'] == list(range(20, 40))
    assert (
        r['baseline']
        == _sample(_shift(native, -0.1), move_existing=False)['report']['baseline']
    )
    np.testing.assert_allclose(
        _xyz(output['molecular_systems'][0])[40],
        _xyz(model)[40] + [0, 0.1, 0],
        atol=1e-12,
    )


def test_separation_never_wins_and_exhaustion_is_not_no_improvement(native):
    model = _shift(native, -0.1)
    options = dict(max_translation='4 nm', max_rotation='0 degree')
    r = _sample(model, max_attempts=1, **options)['report']
    assert r['budget_exhausted'] and r['improvement_found'] is None
    trial = r['trials'][0]
    assert trial['n_overlaps'] == 0 and trial['retention']['numerator'] == 0
    assert trial['reason'] == 'insufficient_retention'
    full = _sample(model, max_attempts=12, **options)['report']
    assert full['search_complete'] and not full['budget_exhausted']
    assert full['improvement_found'] is False and not full['candidates']


def test_rotation_cannot_resolve_a_collision_at_the_fixed_center(native):
    atoms = msm.extract(native, selection=[1, 21])
    locked = _shift(atoms, -0.5)
    r = _sample(locked, max_translation='0 nm', max_rotation='1 degree')['report']
    assert r['baseline']['n_overlaps'] == 1 and r['search_complete']
    assert r['improvement_found'] is False and not r['candidates']
    assert all(step['n_overlaps'] == 1 for step in r['trials'])


def test_unsuitable_sources_and_pair_limit_stop_before_scoring(native, monkeypatch):
    def forbidden(*args, **kwargs):
        pytest.fail('Cannot measure this source.')

    monkeypatch.setattr(msm.structure, 'get_steric_overlaps', forbidden)
    single = msm.extract(native, selection='chain_index == 0')
    r = _sample(single)['report']
    assert (r['status'], r['stop_reason']) == ('unsupported', 'requires_two_chains')
    r = _sample(native, max_dense_pairs=399)['report']
    assert (
        r['status'] == 'unevaluated' and r['stop_reason'] == 'max_dense_pairs_exceeded'
    )
    assert r['dense_pairs'] == 400 and r['baseline'] is None
    invalid = _xyz(native)
    invalid[39, 1] = np.nan
    msm.set(native, element='atom', coordinates=puw.quantity(invalid[None], 'nm'))
    r = _sample(native)['report']
    assert (r['status'], r['stop_reason']) == ('unevaluated', 'nonfinite_coordinates')


def test_interchain_bond_prevents_rigid_motion(native, monkeypatch):
    get = msm.get

    def linked(*args, **kwargs):
        if kwargs.get('bonded_atom_pairs'):
            return np.array([[4, 24]])
        return get(*args, **kwargs)

    monkeypatch.setattr(msm, 'get', linked)
    r = _sample(native)['report']
    assert (r['status'], r['stop_reason']) == ('unsupported', 'interchain_bond')
    assert r['attempts'] == 0 and r['baseline'] is None


@pytest.mark.parametrize(
    'reason, status',
    [
        ('unsupported_radius', 'unsupported'),
        ('nonfinite_distance', 'unevaluated'),
    ],
)
def test_partial_assessment_withholds_even_earlier_improvements(
    native, monkeypatch, reason, status
):
    measure = msm.structure.get_steric_overlaps
    calls = 0

    def partial(*args, **kwargs):
        nonlocal calls
        calls += 1
        result = measure(*args, **kwargs)
        if calls == 7:
            result.update(status='partial', n_pairs_unassessed=1, n_pairs_evaluated=399)
            result['n_pairs_unassessed_by_reason'][reason] = 1
        return result

    monkeypatch.setattr(msm.structure, 'get_steric_overlaps', partial)
    out = _sample(_shift(native, -0.1))
    r = out['report']
    assert r['status'] == status and r['attempts'] == 6
    assert r['trials'][4]['improved'] and r['improvement_found'] is None
    assert not r['search_complete'] and not r['budget_exhausted']
    assert not out['molecular_systems'] and not r['candidates']


def test_failed_provider_motion_is_detected_before_scoring(native, monkeypatch):
    source = _shift(native, -0.1)
    before = _xyz(source)
    monkeypatch.setattr(msm.structure, 'translate', lambda *args, **kwargs: None)
    with pytest.raises(bmt.exceptions.ArgumentError):
        _sample(source)
    np.testing.assert_array_equal(_xyz(source), before)


def test_list_only_and_zero_bounds(native):
    model = _shift(native, -0.1)
    proposals = _sample(model, return_report=False, max_candidates=1, max_attempts=5)
    np.testing.assert_allclose(_xyz(proposals[0]), _xyz(native), rtol=0, atol=1e-12)
    r = _sample(model, max_translation='0 nm', max_rotation='0 radian')['report']
    assert r['search_complete'] and r['attempts'] == r['search_size'] == 0
    assert r['improvement_found'] is False


@pytest.mark.parametrize(
    'key,value',
    [
        ('source_id', ''),
        ('fixed_chain_index', 1),
        ('mobile_chain_index', False),
        ('max_translation', 1.0),
        ('max_translation', '-1 nm'),
        ('max_translation', '1 ps'),
        ('max_rotation', 2.0),
        ('max_rotation', '2 percent'),
        ('max_rotation', 'inf degree'),
        ('max_rotation', '-1 degree'),
        ('max_rotation', '181 degree'),
        ('rotation_center', 'centroid'),
        ('rotation_center', [0, 0, 0]),
        ('move_existing', 1),
        ('min_contact_retention', 0),
        ('min_contact_retention', True),
        ('min_contact_retention', 1.01),
        ('max_attempts', 0),
        ('max_candidates', 0),
        ('overlap_threshold', '-1 nm'),
    ],
)
def test_requires_explicit_valid_bounds(native, key, value):
    with pytest.raises(bmt.exceptions.ArgumentError):
        _sample(native, **{key: value})
