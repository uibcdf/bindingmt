"""Receiving complete axes, occurrence links and proposal-only contact counts."""

import json
from inspect import signature
from pathlib import Path

import molsysmt as msm
import numpy as np
import pytest
import pyunitwizard as puw

import bindingmt as bmt


@pytest.fixture
def source():
    if 'return_report' not in signature(msm.structure.least_rmsd_fit).parameters:
        pytest.skip('MolSysMT #733 is required for a mapped fit.')
    path = Path(__file__).parent / 'data/interface_topomt_pisa/3a8ee979/input.pdb'
    return msm.convert(str(path), to_form='molsysmt.MolSys')


def _far(source):
    return msm.structure.translate(
        source,
        selection='chain_index == 1',
        translation=puw.quantity(np.array([[[0.0, 2.0, 0.0]]]), 'nm'),
    )


def _analyze(system, **kwargs):
    return bmt.analyze_interface_ensemble(
        system,
        source_id='series',
        reference_structure_index=kwargs.pop('reference_structure_index', 0),
        same_axis_chain_ids=('A', 'B'),
        cutoff=kwargs.pop('cutoff', '4 angstrom'),
        probe_radius=kwargs.pop('probe_radius', '1.4 angstrom'),
        n_sphere_points=kwargs.pop('n_sphere_points', 120),
        **kwargs,
    )


def test_original_order_and_independent_evidence(source):
    joined = msm.append_structures(_far(source), source)
    msm.append_structures(joined, source, in_place=True)
    original = puw.get_value(msm.get(joined, coordinates=True), to_unit='nm').copy()
    declarations = [
        dict(
            occurrence_id='repeat', structure_index=2, metadata={'requested_nm': [0.0]}
        ),
        dict(
            occurrence_id='apart', structure_index=0, metadata={'requested_nm': [2.0]}
        ),
        dict(occurrence_id='input', structure_index=1),
    ]
    origin = {'provider': 'fixture', 'modes': [3]}
    result = _analyze(
        joined, reference_structure_index=1, occurrences=declarations, provenance=origin
    )
    assert isinstance(result, bmt.InterfaceEnsembleAnalysis)
    assert result.summary() == dict(
        source_id='series',
        reference_id='input',
        n_structures=3,
        n_proposals=2,
        n_evaluated_contacts=2,
        n_unavailable=0,
        n_surface_deltas=2,
    )
    saved = result.to_dict()
    assert saved == json.loads(json.dumps(saved, allow_nan=False))
    assert [o['chemical_state_index'] for o in saved['occurrences']] == [0, 0, 0]
    assert [o['structure_index'] for o in saved['occurrences']] == [0, 1, 2]
    frame = result.to_dataframe()
    assert frame.occurrence_id.tolist() == ['apart', 'input', 'repeat']
    assert frame.n_contacts.tolist() == [0, 4, 4]
    assert frame.contact_retention.tolist() == [0, 1, 1]
    assert frame.is_reference.tolist() == [False, True, False]
    assert frame.b_after_fit_a_rmsd_nm.iloc[0] == pytest.approx(2.0)
    assert frame.delta_mean_side_burial_nm2.iloc[0] < 0
    support = result.get_contact_persistence()
    assert support['evaluated_ids'] == ['apart', 'repeat']
    assert len(support['pairs']) == 4
    for pair in support['pairs']:
        assert pair['in_reference'] and pair['present_ids'] == ['repeat']
        assert (pair['numerator'], pair['denominator'], pair['fraction']) == (1, 2, 0.5)
    origin['modes'][0] = 99
    declarations[1]['metadata']['requested_nm'][0] = 5.0
    frame.loc[0, 'n_contacts'] = 77
    result.rows[0]['status'] = 'changed'
    row = result.get_observation('apart')
    assert row['occurrence']['metadata'] == {'requested_nm': [2.0]}
    assert row['comparison']['vs_reference']['lost'] == row['reference_group_pairs']
    assert len(row['measurement']['distances']['delta']['values']) == 4
    row['region'].clear()
    support['pairs'].clear()
    assert result.to_dict() == saved
    np.testing.assert_array_equal(
        puw.get_value(msm.get(joined, coordinates=True), to_unit='nm'), original
    )
    with pytest.raises(bmt.exceptions.ArgumentError):
        result.get_observation('missing')


def test_reference_only_and_evaluated_zero_are_distinct(source):
    alone = _analyze(source)
    assert alone.summary()['n_proposals'] == 0
    assert all(
        p['fraction'] is None and p['denominator'] == 0
        for p in alone.get_contact_persistence()['pairs']
    )
    absent = _analyze(msm.append_structures(source, _far(source)))
    assert all(
        p['fraction'] == 0 and p['denominator'] == 1
        for p in absent.get_contact_persistence()['pairs']
    )
    gained = _analyze(msm.append_structures(_far(source), source))
    assert gained.rows[1]['contact_retention'] is None
    assert gained.rows[1]['n_gained'] == 4
    assert all(
        not p['in_reference'] and p['fraction'] == 1
        for p in gained.get_contact_persistence()['pairs']
    )


def test_missing_geometry_cannot_be_counted_as_lost(source):
    invalid = msm.copy(source)
    coords = puw.get_value(msm.get(invalid, coordinates=True), to_unit='nm').copy()
    coords[0, 0, 0] = np.nan
    msm.set(invalid, element='atom', coordinates=puw.quantity(coords, 'nm'))
    joined = msm.append_structures(source, invalid)
    result = _analyze(joined)
    assert result.summary()['n_unavailable'] == 1
    assert result.rows[1]['reason'] == 'missing_geometry'
    assert result.rows[1]['n_contacts'] is result.rows[1]['n_lost'] is None
    assert result.get_contact_persistence()['unavailable_ids'] == ['series/1']
    assert all(p['fraction'] is None for p in result.get_contact_persistence()['pairs'])
    with pytest.raises(bmt.exceptions.ArgumentError):
        _analyze(joined, reference_structure_index=1)


def test_undefined_surface_does_not_reduce_contact_coverage(source):
    sparse = msm.extract(source, selection=[1, 21])
    result = _analyze(msm.append_structures(sparse, sparse), cutoff='6 angstrom')
    assert result.rows[1]['status'] == 'partial'
    assert result.summary()['n_surface_deltas'] == 0
    assert (
        result.rows[1]['n_contacts'] == 1
        and result.rows[1]['mean_side_burial_nm2'] is None
    )
    assert result.get_contact_persistence()['pairs'][0]['denominator'] == 1


@pytest.mark.parametrize(
    'options',
    [
        dict(reference_structure_index=2),
        dict(reference_structure_index=True),
        dict(max_structures=1),
        dict(occurrences=[dict(occurrence_id='one', structure_index=0)]),
        dict(
            occurrences=[dict(occurrence_id='same', structure_index=i) for i in (0, 1)]
        ),
        dict(
            occurrences=[
                dict(occurrence_id=i, structure_index=0) for i in ('one', 'two')
            ]
        ),
        dict(
            occurrences=[dict(occurrence_id=str(i), structure_index=i) for i in (0, 2)]
        ),
        dict(provenance={'missing': float('nan')}),
    ],
)
def test_invalid_membership_is_refused_before_extraction(source, options, monkeypatch):
    joined = msm.append_structures(source, source)

    def forbidden(*args, **kwargs):
        pytest.fail('Invalid series reached extraction')

    monkeypatch.setattr(msm, 'extract', forbidden)
    with pytest.raises(bmt.exceptions.ArgumentError):
        _analyze(joined, **options)


def test_sampling_pairs_by_occurrence_and_preserves_original_axes(source, monkeypatch):
    system = msm.append_structures(_far(source), source)
    msm.append_structures(system, source, in_place=True)
    coarse = _analyze(system, reference_structure_index=1)
    fine = _analyze(
        system,
        reference_structure_index=1,
        n_sphere_points=240,
        max_surface_evaluations=40_000_000,
    )
    saved = [r.to_dict() for r in (coarse, fine)]
    monkeypatch.setattr(msm.physchem, 'get_sasa', lambda *args, **kwargs: pytest.fail())
    result = bmt.compare_burial_sampling({'dense': fine, 'initial': coarse})
    assert result == json.loads(json.dumps(result, allow_nan=False))
    assert result['reference_id'] == 'series/1'
    assert [x['label'] for x in result['sampling']] == ['initial', 'dense']
    assert [x['n_sphere_points'] for x in result['sampling']] == [120, 240]
    assert len({x['analysis_sha256'] for x in result['sampling']}) == 2
    assert list(result['observations']) == ['series/0', 'series/2']
    far = result['observations']['series/0']
    assert far['status'] == 'evaluated' and far['missing'] == []
    assert far['mean_side']['sign_reversal'] is False
    assert far['mean_side']['maximum']['values'] < 0
    assert result['observations']['series/2']['mean_side']['sign_reversal'] is False
    expected = [
        r['changes']['measurements']['series/0']['surface']['delta'] for r in saved
    ]
    for role, area in far['region_loss'].items():
        assert (
            area['group_indices']
            == saved[0]['changes']['region'][role]['group_indices']
        )
        values = np.array([r[f'region_loss_{role}']['values'] for r in expected])
        np.testing.assert_allclose(area['deltas']['values'], values)
        np.testing.assert_allclose(area['span']['values'], np.ptp(values, axis=0))
        assert area['deltas']['manifest']['si']['exponents'] == {'m': 2}
        area['group_indices'].clear()
    assert [r.to_dict() for r in (coarse, fine)] == saved


def test_sampling_sign_roundoff_guard_retains_unrounded_areas():
    from bindingmt.burial_sampling import _range

    values = np.array([[-0.12, -1e-15, -0.1, 0], [0.2, 0.2, -0.2, -0.01]])
    record = _range(values)
    assert record['sign_reversal'] == [True, False, False, False]
    assert record['minimum']['values'][1] == -1e-15


def test_sampling_missing_surface_and_empty_region(source):
    sparse = msm.extract(source, selection=[1, 21])
    for system, status in [
        (msm.append_structures(sparse, sparse), 'unavailable'),
        (msm.append_structures(_far(source), source), 'evaluated'),
    ]:
        result = bmt.compare_burial_sampling(
            {
                str(n): _analyze(system, n_sphere_points=n, cutoff='6 angstrom')
                for n in (120, 240)
            }
        )
        row = result['observations']['series/1']
        assert row['status'] == status
        assert row['region_loss'] is None
        if status == 'unavailable':
            assert row['mean_side'] is None
            assert [x['n_sphere_points'] for x in row['missing']] == [120, 240]
            assert all(x['reason'] for x in row['missing'])
        else:
            assert row['mean_side']['minimum']['values'] > 0


def test_sampling_rejects_unpaired_inputs(source):
    system = msm.append_structures(source, _far(source))
    base = _analyze(system)
    for invalid in (
        None,
        [],
        {},
        {'a': base},
        {'a': base, 'b': base},
        {'a': base, 'b': base.to_dict()},
    ):
        with pytest.raises(bmt.exceptions.ArgumentError):
            bmt.compare_burial_sampling(invalid)
    for options in (
        dict(probe_radius='1.5 angstrom'),
        dict(reference_structure_index=1),
        dict(provenance={'basis': 'other'}),
        dict(cutoff='5 angstrom'),
    ):
        other = _analyze(system, n_sphere_points=240, **options)
        with pytest.raises(bmt.exceptions.ArgumentError):
            bmt.compare_burial_sampling({'a': base, 'b': other})
    shifted = _analyze(
        msm.append_structures(source, _far(_far(source))), n_sphere_points=240
    )
    with pytest.raises(bmt.exceptions.ArgumentError):
        bmt.compare_burial_sampling({'a': base, 'b': shifted})
