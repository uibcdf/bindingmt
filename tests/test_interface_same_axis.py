"""Coordinate-only comparisons must prove the supplied original axes."""

import json
from inspect import signature
from pathlib import Path

import molsysmt as msm
import numpy as np
import pytest

import bindingmt as bmt


@pytest.fixture
def source():
    if 'return_report' not in signature(msm.structure.least_rmsd_fit).parameters:
        pytest.skip('MolSysMT #733 is required for a mapped fit.')
    path = Path(__file__).parent / 'data/interface_topomt_pisa/3a8ee979/input.pdb'
    return msm.convert(str(path), to_form='molsysmt.MolSys')


def _compare(models, **kwargs):
    return bmt.compare_interface_models(
        {key: dict(molecular_system=value) for key, value in models.items()},
        reference_id='base',
        cutoff=kwargs.pop('cutoff', '4 angstrom'),
        same_axis_chain_ids=kwargs.pop('same_axis_chain_ids', ('A', 'B')),
        **kwargs,
    )


def _xyz(system):
    return bmt.pyunitwizard.get_value(msm.get(system, coordinates=True), to_unit='nm')[
        0
    ].copy()


def _turn(system, selection):
    return msm.structure.rotate(
        system,
        selection=selection,
        rotation=np.diag([-1.0, 1.0, -1.0]),
        rotation_center=bmt.pyunitwizard.quantity(
            np.array([[[0.0, 0.5, 0.555]]]), 'nm'
        ),
    )


def test_same_count_exchanged_pairs_and_joint_rotation(source):
    original = _xyz(source)
    relative = _turn(source, 'chain_index == 1')
    rotated = _xyz(relative)
    # The reference can occur anywhere. Both alternatives have four contacts.
    report = _compare(
        dict(turn=relative, base=source, joint=_turn(source, 'all')),
        subset_ids=['base', 'joint'],
    )
    assert report == json.loads(json.dumps(report, allow_nan=False))
    assert report['schema_version'] == '0.2'
    assert report['method']['same_axis_chain_ids'] == ['A', 'B']
    assert report['all_models']['template_ids'] == []
    assert report['all_models']['intersection'] == []
    assert len(report['all_models']['union']) == 8
    old, new = [[i, i + 4] for i in range(4)], [[i, 7 - i] for i in range(4)]
    assert report['subset']['intersection'] == report['subset']['union'] == old
    row = report['models']['turn']
    assert row['template'] is None and 'placement_sha256' not in row
    assert row['roles']['B']['maps']['atom'] == [[i, i] for i in range(20, 40)]
    assert row['roles']['B']['maps']['group'] == [[i, i] for i in range(4, 8)]
    assert row['contacts']['mapping_basis'] == 'same_axis'
    assert row['contacts']['coverage'] == 'complete'
    assert row['contacts']['pairs'] == row['contacts']['original_group_pairs'] == new
    assert row['vs_reference'] == dict(
        gained=new,
        lost=old,
        shared=[],
        unassessable=[],
        retention=dict(numerator=0, denominator=4, value=0.0),
    )
    for direction, start in [('B_after_fit_A', 20), ('A_after_fit_B', 0)]:
        measurement = row['orientation'][direction]
        indices = [i for i in range(start, start + 20) if i % 5 != 4]
        assert measurement['measured_atom_pairs'] == [[i, i] for i in indices]
        assert measurement['fit_atom_pairs'] == [
            [i, i] for i in range(20 - start, 40 - start) if i % 5 != 4
        ]
        # The inverse of this half turn is itself. Measure its actual effect
        # independently on the known backbone of each partner.
        delta = original[indices][:, [0, 2]] - [0, 0.555]
        expected = 2 * np.sqrt(np.mean(np.sum(delta**2, axis=1)))
        assert measurement['rmsd_nm'] == pytest.approx(expected, abs=1e-10)
        joint = report['models']['joint']['orientation'][direction]
        assert joint['rmsd_nm'] == pytest.approx(0, abs=1e-10)
    np.testing.assert_array_equal(_xyz(source), original)
    np.testing.assert_array_equal(_xyz(relative), rotated)


def test_empty_footprint_and_missing_mapping_are_different(source):
    far = msm.structure.translate(
        source,
        selection='chain_index==1',
        translation=bmt.pyunitwizard.quantity(np.array([[[0.0, 2.0, 0.0]]]), 'nm'),
    )
    missing = msm.extract(source, selection=list(range(39)))
    r = _compare(
        dict(base=far, original=source, missing=missing, unknown=None),
        subset_ids=['missing', 'unknown'],
    )
    assert r['all_models']['evaluated_ids'] == ['base', 'original']
    assert r['all_models']['unavailable_ids'] == ['missing', 'unknown']
    assert all(p['n_assessable'] == 2 for p in r['all_models']['support'])
    assert r['subset']['intersection'] is r['subset']['union'] is None
    assert r['models']['base']['contacts']['pairs'] == []
    row = r['models']['original']
    assert row['vs_reference']['retention'] == dict(
        numerator=0, denominator=0, value=None
    )
    assert len(row['vs_reference']['gained']) == 4
    assert row['orientation']['B_after_fit_A']['rmsd_nm'] == pytest.approx(2)
    for key, code in [('missing', 'axis_mismatch'), ('unknown', 'missing_geometry')]:
        unavailable = r['models'][key]
        assert unavailable['reason']['code'] == code
        assert unavailable['status'] == 'unavailable'
        assert (
            unavailable['contacts']
            is unavailable['orientation']
            is unavailable['vs_reference']
            is None
        )


def test_order_and_actual_atom_group_and_state_identity(source):
    swapped = msm.copy(source)
    msm.set(swapped, element='chain', chain_id=['B', 'A'])
    modified = {'swapped': swapped}
    for attribute, element, index, label in [
        ('atom_name', 'atom', 24, 'CX'),
        ('atom_id', 'atom', 24, '902'),
        ('group_id', 'group', 4, '903'),
        ('group_name', 'group', 4, 'VAL'),
    ]:
        system = msm.copy(source)
        values = list(msm.get(system, element=element, **{attribute: True}))
        values[index] = label
        msm.set(system, element=element, **{attribute: values})
        modified[attribute] = system
    changed_state = msm.copy(source)
    msm.set(changed_state, chemical_state=0, formal_charge=[0] * 39 + [1])
    modified['formal_charge'] = changed_state
    changed_bond = msm.copy(source)
    msm.set(
        changed_bond, element='bond', bond_order=[1] * msm.get(source, n_bonds=True)
    )
    modified['bond_order'] = changed_bond
    r = _compare(dict(base=source, **modified))
    assert r['all_models']['evaluated_ids'] == ['base']
    assert r['models']['swapped']['reason']['code'] == 'chain_order_mismatch'
    for key in set(modified) - {'swapped'}:
        reason = r['models'][key]['reason']
        assert reason['code'] == 'axis_mismatch' and key in reason['fields']
    with pytest.raises(bmt.exceptions.ArgumentError):
        _compare(dict(base=swapped, original=source))


def test_contacts_can_be_observed_without_a_defined_fit(source):
    sparse = msm.extract(source, selection=[1, 21])
    records = _compare(dict(base=sparse, other=msm.copy(sparse)), cutoff='0.6 nm')
    row = records['models']['other']
    assert row['vs_reference']['shared'] == [[0, 1]]
    assert row['vs_reference']['retention']['value'] == 1.0
    for fit in row['orientation'].values():
        assert fit['status'] == 'undefined' and fit['rmsd_nm'] is None
        assert fit['reason'] == 'insufficient_mapped_backbone'


def test_direct_contract_excludes_templates_swaps_and_implicit_mapping(source):
    for labels in [None, ['A', 'A'], ['B', 'A'], 'AB', ['A'], ['A', 0]]:
        with pytest.raises(bmt.exceptions.ArgumentError):
            _compare(dict(base=source), same_axis_chain_ids=labels)
    with pytest.raises(bmt.exceptions.ArgumentError):
        _compare(dict(base=source), swap_ids=['base'])
    with pytest.raises(bmt.exceptions.ArgumentError):
        bmt.compare_interface_models(
            dict(base=dict(molecular_system=source, placement={})),
            reference_id='base',
            cutoff='4 angstrom',
            same_axis_chain_ids=['A', 'B'],
        )
    with pytest.raises(bmt.exceptions.ArgumentError):
        _compare(dict(base=source), max_dense_pairs=399)


def test_ordered_model_pairs_on_supplied_axes(source):
    far = msm.structure.translate(
        source,
        selection='chain_index==1',
        translation=bmt.pyunitwizard.quantity(np.array([[[0.0, 2.0, 0.0]]]), 'nm'),
    )
    systems = dict(
        base=source, turn=_turn(source, 'chain_index == 1'), far=far, missing=None
    )
    order = [('far', 'turn'), ('turn', 'far'), ('missing', 'turn')]
    report = bmt.compare_interface_model_pairs(
        {key: dict(molecular_system=system) for key, system in systems.items()},
        reference_id='base',
        cutoff='4 angstrom',
        same_axis_chain_ids=['A', 'B'],
        max_comparisons=3,
        comparisons=order,
    )
    assert report['method']['comparison_mode'] == 'explicit'
    assert report['method']['mapping_basis'] == 'same_axis'
    assert report['all_models']['model_ids'] == list(systems)
    assert [(r['base_id'], r['candidate_id']) for r in report['comparisons']] == order
    forward, reverse, unavailable = report['comparisons']
    assert forward['status'] == reverse['status'] == 'evaluated'
    assert forward['contacts']['retention'] == dict(
        numerator=0, denominator=0, value=None
    )
    assert reverse['contacts']['retention'] == dict(
        numerator=0, denominator=4, value=0.0
    )
    assert forward['contacts']['gained'] == reverse['contacts']['lost']
    assert unavailable['status'] == 'unavailable'
    for row in (forward, reverse):
        expected = _compare(
            dict(base=systems[row['base_id']], other=systems[row['candidate_id']])
        )['models']['other']
        assert row['contacts'] == expected['vs_reference']
        assert row['orientation'] == expected['orientation']
