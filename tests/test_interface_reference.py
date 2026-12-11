"""A reference assessment needs no pose generator or placement metadata."""

import json
from inspect import signature
from pathlib import Path

import molsysmt as msm
import numpy as np
import pytest

import bindingmt as bmt

_ROLES = {'B': 'chain_index==1', 'A': 'chain_index==0'}
_PAIRS = [[i, i] for i in range(8)]
_SWAP = [[i, (i + 4) % 8] for i in range(8)]


@pytest.fixture
def native():
    if 'return_report' not in signature(msm.structure.least_rmsd_fit).parameters:
        pytest.skip('MolSysMT #733 is required for a mapped fit.')
    source = Path(__file__).parent / 'data/interface_topomt_pisa/3a8ee979/input.pdb'
    return msm.convert(str(source), to_form='molsysmt.MolSys')


def _mapping(rows):
    return dict(
        group_pairs=rows, provenance='known input order in the four-alanine fixture'
    )


def _assess(model, reference, **kwargs):
    return bmt.assess_interface_against_reference(
        model,
        reference,
        participants=kwargs.pop('participants', _ROLES),
        reference_participants=_ROLES,
        source_id='model',
        reference_id='native',
        assignments=kwargs.pop('assignments', {'fixed': _mapping(_PAIRS)}),
        **kwargs,
    )


def _xyz(system):
    return bmt.pyunitwizard.get_value(
        msm.get(system, coordinates=True), to_unit='nm'
    ).copy()


def _move(system, vector, selection):
    displacement = bmt.pyunitwizard.quantity(np.array([[vector]]), 'nm')
    return msm.structure.translate(
        system, selection=selection, translation=displacement
    )


def test_reference_identity_and_joint_motion(native):
    original = _xyz(native)
    model = msm.copy(native)
    motion = original @ np.array([[0, 1, 0], [-1, 0, 0], [0, 0, 1]]) + [2.0, -3.0, 4.0]
    msm.set(model, element='atom', coordinates=bmt.pyunitwizard.quantity(motion, 'nm'))
    for candidate in (native, model):
        report = _assess(candidate, native)
        assert json.loads(json.dumps(report, allow_nan=False)) == report
        assert (
            report['status'] == 'evaluated'
            and report['method']['distance_unit'] == 'nm'
        )
        row = report['assignments']['fixed']
        assert row['fnat']['value'] == 1
        assert (
            row['fnat']['denominator'] == len(report['reference']['contact_pairs']) > 0
        )
        assert row['interface_rmsd']['rmsd_nm'] == pytest.approx(0, abs=1e-10)
        for result in row['partner_rmsd'].values():
            assert result['rmsd_nm'] == pytest.approx(0, abs=1e-10)
            assert (
                len(result['fit_atom_pairs'])
                == len(result['measured_atom_pairs'])
                == 16
            )
    np.testing.assert_allclose(_xyz(model), motion, atol=1e-10)
    np.testing.assert_array_equal(_xyz(native), original)


def test_reference_exchanged_chains_keep_alternatives(native):
    model = msm.merge(
        [msm.extract(native, selection=_ROLES[k]) for k in 'BA'], keep_ids=True
    )
    declarations = {'fixed': _mapping(_PAIRS), 'swapped': _mapping(_SWAP)}
    result = _assess(model, native, assignments=declarations)
    assert list(result['assignments']) == ['fixed', 'swapped']
    fixed, exchanged = result['assignments'].values()
    assert fixed['partner_rmsd']['B_after_fit_A']['rmsd_nm'] == pytest.approx(1)
    assert exchanged['model_to_reference_roles'] == {'A': 'B', 'B': 'A'}
    assert exchanged['fnat']['value'] == 1
    assert exchanged['interface_rmsd']['rmsd_nm'] == pytest.approx(0, abs=1e-10)
    assert exchanged['partner_rmsd']['B_after_fit_A']['fit_atom_pairs'][0] == [20, 0]
    assert exchanged['partner_rmsd']['B_after_fit_A']['rmsd_nm'] == pytest.approx(
        0, abs=1e-10
    )
    assert set(_assess(model, native)['assignments']) == {'fixed'}


def test_reference_displacement_and_missing_native_patch(native):
    far = _move(native, [0.0, 2.0, 0.0], _ROLES['B'])
    row = _assess(far, native)['assignments']['fixed']
    assert (
        row['fnat']['value'] == 0
        and row['fnat']['lost']
        and not row['fnat']['unassessable']
    )
    assert row['partner_rmsd']['B_after_fit_A']['rmsd_nm'] == pytest.approx(2.0)
    assert row['interface_rmsd']['rmsd_nm'] > 0
    absent = _assess(native, far)['assignments']['fixed']
    assert absent['fnat']['denominator'] == 0 and absent['fnat']['value'] is None
    assert absent['interface_rmsd']['reason'] == 'no_reference_patch'
    assert absent['partner_rmsd']['A_after_fit_B']['rmsd_nm'] == pytest.approx(2.0)


def test_reference_truncation_and_missing_atoms(native):
    model = msm.extract(native, selection='group_index != 7 and atom_index != 3')
    report = _assess(model, native, assignments={'fixed': _mapping(_PAIRS[:-1])})
    row = report['assignments']['fixed']
    assert row['status'] == report['status'] == 'partial'
    assert row['coverage']['unmapped_reference_groups'] == [7]
    assert row['coverage']['missing_heavy_atoms'] == [
        {'group_pair': [0, 0], 'model': ['O'], 'reference': []}
    ]
    fnat = row['fnat']
    assert fnat['status'] == 'partial' and fnat['unassessable'] and not fnat['lost']
    assert fnat['denominator'] == len(report['reference']['contact_pairs'])
    assert fnat['numerator'] == fnat['n_assessable'] < fnat['denominator']
    assert fnat['value'] == pytest.approx(fnat['numerator'] / fnat['denominator'])
    assert len(row['backbone_atom_pairs']['A']) == 15
    assert len(row['backbone_atom_pairs']['B']) == 12


def test_reference_one_unmapped_side_and_budget(native, monkeypatch):
    row = _assess(native, native, assignments={'fixed': _mapping(_PAIRS[:4])})[
        'assignments'
    ]['fixed']
    assert row['fnat']['n_assessable'] == 0
    assert row['fnat']['value'] is None
    assert row['fnat']['reason'] == 'no_assessable_contacts'
    assert row['interface_rmsd']['reason'] == 'unmapped_interface_side'
    assert row['partner_rmsd']['B_after_fit_A']['rmsd_nm'] is None

    def fail(*a, **kw):
        pytest.fail('Budget exhaustion must precede numerical work.')

    monkeypatch.setattr(msm.structure, 'get_contacts', fail)
    r = _assess(native, native, max_dense_pairs=399)
    assert r['status'] == 'unevaluated' and r['reason'] == 'max_dense_pairs_exceeded'
    assert r['model']['dense_pairs'] == r['reference']['dense_pairs'] == 400
    assert 'fnat' not in r['assignments']['fixed']


@pytest.mark.parametrize(
    'assignment',
    [
        {},
        {'arbitrary': _mapping(_PAIRS)},
        {'swapped': _mapping(_PAIRS)},
        {'fixed': _mapping([[0, 0], [0, 1]])},
        {'fixed': _mapping([[0, 0], [1, 0]])},
        {'fixed': _mapping([[False, 0]])},
        {'fixed': _mapping([[0, 8]])},
        {'fixed': dict(group_pairs=_PAIRS, provenance='')},
    ],
)
def test_reference_rejects_invalid_correspondence(native, assignment):
    with pytest.raises(bmt.exceptions.ArgumentError):
        _assess(native, native, assignments=assignment)


def test_reference_rejects_partial_chain_selection(native):
    with pytest.raises(bmt.exceptions.ArgumentError):
        _assess(native, native, participants=dict(A='group_index==0', B=_ROLES['B']))


def test_reference_does_not_call_a_missing_heavy_atom_a_lost_contact(native):
    model = msm.extract(native, selection='atom_index != 3')
    model = _move(model, [0.0, 2.0, 0.0], _ROLES['B'])
    f = _assess(model, native)['assignments']['fixed']['fnat']
    assert f['lost'] and f['unassessable']
    assert all(i == 0 for i, _ in f['unassessable'])
    assert all(i != 0 for i, _ in f['lost'])
    assert len(f['lost']) == f['n_assessable'] < f['denominator']


def test_reference_fit_rejection_stays_distinct_from_provider_failure(
    native, monkeypatch
):
    def rejected(*args, **kwargs):
        return dict(report=dict(status='rejected', reason='degenerate_anchors'))

    monkeypatch.setattr(msm.structure, 'least_rmsd_fit', rejected)
    row = _assess(native, native)['assignments']['fixed']
    assert row['status'] == 'partial' and row['fnat']['value'] == 1
    for result in (row['interface_rmsd'], *row['partner_rmsd'].values()):
        assert result['status'] == 'undefined' and result['rmsd_nm'] is None
        assert result['reason'] == 'degenerate_anchors'

    def fail(*args, **kwargs):
        raise OSError('provider unavailable')

    monkeypatch.setattr(msm.structure, 'least_rmsd_fit', fail)
    with pytest.raises(OSError, match='provider unavailable'):
        _assess(native, native)
