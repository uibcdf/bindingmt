"""Attribution on prepared axes with real MolSysMT and mapped OpenMM controls."""

import json
from math import fsum

import molsysmt as msm
import numpy as np
import pytest
import pyunitwizard as puw

import bindingmt as bmt

pytest.importorskip('openmm')
pytestmark = pytest.mark.skipif(
    not hasattr(msm.molecular_mechanics, 'get_non_bonded_partition_energies')
    or not hasattr(msm.third_party.openmm, 'verify_parameterized_system'),
    reason='MolSysMT #748 and #749 are required.',
)
_ROLES = {'A': 'chain_index==0', 'B': 'chain_index==1'}
_TOTAL = 'total_kj_mol'
_TERMS = ('coulomb_kj_mol', 'lennard_jones_kj_mol', _TOTAL)


def _model(system, **overrides):
    settings = dict(
        forcefield='AMBER14',
        non_bonded_method='CutoffNonPeriodic',
        cutoff_distance='1 nm',
        constraints=None,
        rigid_water=False,
        remove_cm_motion=False,
    )
    return msm.third_party.openmm.build_parameterized_system(
        system, {}, **(settings | overrides)
    )


def _pair(shift=(0, 0, 0.6)):
    a = msm.build.build_peptide('AceAlaNme')
    b = msm.structure.translate(
        a, translation=puw.quantity(np.asarray([[shift]], dtype=float), 'nm')
    )
    source = msm.merge([a, b], keep_ids=True)
    msm.set(source, element='chain', chain_id=['A', 'B'])
    return msm.permute_atoms(
        source,
        [*msm.select(source, 'atom_type!="H"'), *msm.select(source, 'atom_type=="H"')],
    )


@pytest.fixture(scope='module')
def prepared():
    source = _pair()
    return source, _model(source)


def _measure(source, model, **options):
    settings = dict(model=model, participants=_ROLES, source_id='first')
    return bmt.measure_interface_energies(source, **(settings | options))


def _maps(report):
    return {
        s['name']: [[g['group_index'], i + 10] for i, g in enumerate(s['groups'])]
        for s in report['sides']
    }


def _reference(model, report):
    ctx = msm.convert(
        model['system'],
        to_form='openmm.Context',
        coordinates=model['coordinates'],
        platform='Reference',
    )
    forward = model['report']['atom_map']['source_to_output_atom_indices']
    axes = [
        [forward[g['atom_indices']].tolist() for g in s['groups']]
        for s in report['sides']
    ]
    energy = msm.molecular_mechanics.get_non_bonded_potential_energy(
        ctx, selection=axes[0], selection_2=axes[1]
    )
    return puw.get_value(energy, to_unit='kJ/mol')


def test_measured_partitions_close_and_match_reference(prepared):
    source, model = prepared
    report = _measure(source, model)
    assert json.loads(json.dumps(report, allow_nan=False)) == report
    assert report['status'] == 'evaluated' and report['unit'] == 'kJ/mol'
    assert (
        report['coverage']['n_hydrogens']
        == len(msm.select(source, 'atom_type=="H"'))
        > 0
    )
    assert report['coverage']['n_atoms'] == 44
    assert report['particle_to_atom_indices'] != list(range(44))
    assert report['group_pairs'] == [[i, j] for i in range(3) for j in range(3, 6)]
    assert report['provider']['recipe']['cutoff_distance_nm'] == 1
    assert report['provider']['recipe']['reaction_field_dielectric'] == 78.3
    reference = _reference(model, report)
    swapped = _measure(source, model, participants=dict(reversed(list(_ROLES.items()))))
    assert swapped['group_pairs'] == [[j, i] for j in range(3, 6) for i in range(3)]
    for term in _TERMS:
        values = np.asarray(report['energies'][term]).reshape((3, 3))
        reverse = np.asarray(swapped['energies'][term]).reshape((3, 3))
        np.testing.assert_allclose(values, reverse.T, atol=1e-10, rtol=0)
        if term == _TOTAL:
            np.testing.assert_allclose(values, reference, atol=1e-5, rtol=1e-9)
        for i, side in enumerate(report['sides']):
            assert side['name'] == side['groups'][0]['chain_id'] == 'AB'[i]
            assert [g['group_name'] for g in side['groups']] == ['ACE', 'ALA', 'NME']
            sums = [g['totals'][term] for g in side['groups']]
            np.testing.assert_allclose(sums, values.sum(axis=1 - i), atol=1e-12)
            assert fsum(sums) == pytest.approx(report['totals'][term])
        assert report['remainder'][term] == 0.0


def test_projection_reports_remainder_without_restricting_force(prepared):
    full = _measure(*prepared)
    pairs = [[2, 5], [0, 3]]
    projected = _measure(*prepared, group_pairs=pairs)
    assert projected['group_pairs'] == pairs
    assert projected['sides'] == full['sides']
    assert projected['totals'] == full['totals']
    assert projected['coverage']['n_reported_pairs'] == 2
    assert projected['coverage']['n_group_pairs'] == 9
    assert abs(projected['remainder'][_TOTAL]) > 1e-6
    for name in _TERMS:
        assert projected['energies'][name] == [
            full['energies'][name][i] for i in (8, 0)
        ]
        assert projected['totals'][name] == pytest.approx(
            projected['reported_totals'][name] + projected['remainder'][name]
        )
    empty = _measure(*prepared, group_pairs=[])
    assert empty['energies'][_TOTAL] == [] and empty['reported_totals'][_TOTAL] == 0.0
    assert empty['remainder'][_TOTAL] == pytest.approx(full['totals'][_TOTAL])


def test_separated_model_and_unsupported_terms():
    source = _pair((0, 0, 10))
    zero = _measure(source, _model(source))
    assert zero['status'] == 'evaluated' and zero['totals'][_TOTAL] == 0.0
    assert zero['coverage']['n_outside_cutoff'] == zero['coverage']['n_pairs']
    assert zero['energies'][_TOTAL] == [0.0] * 9
    gb = _model(source, implicit_solvent='OBC2')
    rejected = _measure(source, gb)
    assert rejected['status'] == 'unevaluated' and rejected['reason']
    assert rejected['totals'] is rejected['energies'] is rejected['remainder'] is None
    assert all(
        g['totals'] is None for side in rejected['sides'] for g in side['groups']
    )
    comparison = bmt.compare_interface_energies(
        {'zero': zero, 'unknown': rejected},
        group_maps={'zero': _maps(zero), 'unknown': _maps(rejected)},
    )
    assert comparison['unavailable_ids'] == ['unknown']
    assert comparison['strata'][0]['n_assessed'] == [1] * 9


def test_crossed_exclusions_and_modified_exceptions_are_oriented():
    source = msm.build.build_peptide('AceAlaNme')
    model = _model(source, non_bonded_method='no cutoff', cutoff_distance=None)
    report = _measure(
        source, model, participants={'A': 'group_index==0', 'B': 'group_index!=0'}
    )
    assert report['coverage']['n_excluded'] > 0 and report['coverage']['n_modified'] > 0
    a, b = [s['atom_indices'] for s in report['sides']]
    for key in ('excluded_pairs', 'exception_pairs'):
        assert all(i in a and j in b for i, j in report['provider'][key])
    np.testing.assert_allclose(
        _reference(model, report).ravel(),
        report['energies'][_TOTAL],
        atol=1e-5,
        rtol=1e-9,
    )


def test_refuse_partial_hydrogens_bad_pairs_and_stale_geometry(prepared, monkeypatch):
    source, model = prepared

    def unexpected(*args, **kwargs):
        pytest.fail('Invalid request reached numerical provider')

    monkeypatch.setattr(
        msm.molecular_mechanics, 'get_non_bonded_partition_energies', unexpected
    )
    for opts in (
        dict(participants={'A': 'all', 'B': 'chain_index==1'}),
        dict(
            participants={
                'A': 'chain_index==0 and atom_type!="H"',
                'B': 'chain_index==1',
            }
        ),
        dict(participants={'A': [0], 'B': list(range(1, 44))}),
        dict(group_pairs=[[0, 3], [0, 3]]),
        dict(group_pairs=[[3, 0]]),
        dict(group_pairs=[[False, 3]]),
        dict(structure_index=True),
        dict(max_group_pairs=8, group_pairs=[]),
        dict(max_group_pairs=True),
    ):
        with pytest.raises(bmt.exceptions.ArgumentError):
            _measure(source, model, **opts)
    other = msm.structure.translate(
        source, translation=puw.quantity([[[0.0, 0.01, 0.0]]], 'nm')
    )
    with pytest.raises(bmt.exceptions.ArgumentError):
        _measure(other, model)
    with pytest.raises(bmt.exceptions.ArgumentError):
        _measure(
            source, dict(model, report=dict(model['report'], omitted_atom_indices=[0]))
        )


def test_sign_coverage_replicates_and_incompatible_recipe(prepared):
    reference = _measure(*prepared, group_pairs=[[0, 3], [2, 5]])
    second = _pair((0.6, 0, 0))
    alternative = _measure(
        second,
        _model(second),
        participants=dict(reversed(list(_ROLES.items()))),
        source_id='second',
        group_pairs=[[3, 0], [4, 1]],
    )
    dielectric = _measure(
        prepared[0], _model(prepared[0], reaction_field_dielectric=1.0)
    )
    reports = dict(first=reference, again=reference, other=alternative, rf=dielectric)
    maps = {key: _maps(r) for key, r in reports.items()}
    result = bmt.compare_interface_energies(reports, group_maps=maps)
    assert result == json.loads(json.dumps(result, allow_nan=False))
    regular, changed = result['strata']
    assert regular['run_ids'] == ['first', 'again', 'other']
    assert regular['source_ids'] == ['first', 'second']
    assert regular['group_pairs'] == [[10, 10], [11, 11], [12, 12]]
    assert regular['n_assessed'] == [3, 1, 2]
    assert regular['n_assessed_sources'] == [2, 1, 1]
    assert regular['sign_disagreement'][_TOTAL] == [True, None, False]
    assert regular['energies']['other'][_TOTAL][2] is None
    assert regular['energies']['other'][_TOTAL][0] == alternative['energies'][_TOTAL][0]
    assert regular['sides'][1]['n_assessed'] == [3] * 3
    assert (
        regular['sides'][1]['energies']['other'][_TOTAL][1]
        == alternative['sides'][0]['groups'][1]['totals'][_TOTAL]
    )
    assert changed['run_ids'] == ['rf']
    assert changed['sign_disagreement'][_TOTAL] == [None] * 9
    with pytest.raises(bmt.exceptions.ArgumentError):
        bmt.compare_interface_energies(reports, group_maps=maps, max_group_pairs=1)
    maps['again']['A'][0][1] = 11
    with pytest.raises(bmt.exceptions.ArgumentError):
        bmt.compare_interface_energies(reports, group_maps=maps)


def test_model_identity_is_required_before_energies(prepared, monkeypatch):
    source, model = prepared
    changed = _pair()
    msm.set(changed, chemical_state=0, formal_charge=[0] * 43 + [1])
    other = _model(source, reaction_field_dielectric=20.0)
    legacy = dict(model['report'])
    del legacy['identity']

    def unexpected(*args, **kwargs):
        pytest.fail('Unverified model reached numerical provider')

    monkeypatch.setattr(
        msm.molecular_mechanics, 'get_non_bonded_partition_energies', unexpected
    )
    for system, stale in (
        (source, dict(model, system=other['system'])),
        (source, dict(model, report=legacy)),
        (changed, model),
    ):
        with pytest.raises(bmt.exceptions.ArgumentError):
            _measure(system, stale)
    monkeypatch.delattr(msm.third_party.openmm, 'verify_parameterized_system')
    with pytest.raises(RuntimeError, match='749'):
        _measure(source, model)


def test_comparison_separates_chemical_identities_and_rejects_edits(prepared):
    first = _measure(*prepared)
    changed = _pair()
    msm.set(changed, chemical_state=0, formal_charge=[0] * 43 + [1])
    second = _measure(changed, _model(changed))
    reports = {'a': first, 'b': second}
    maps = {k: _maps(report) for k, report in reports.items()}
    result = bmt.compare_interface_energies(reports, group_maps=maps)
    assert len({s['chemistry_sha256'] for s in result['strata']}) == 2
    assert [s['run_ids'] for s in result['strata']] == [['a'], ['b']]
    second['energies'][_TOTAL][0] += 1.0
    with pytest.raises(bmt.exceptions.ArgumentError):
        bmt.compare_interface_energies(reports, group_maps=maps)


def test_reject_mismatched_partition_evidence(prepared, monkeypatch):
    measure = msm.molecular_mechanics.get_non_bonded_partition_energies
    change = None

    def altered(*args, **kwargs):
        result = measure(*args, **kwargs)
        change(result)
        return result

    monkeypatch.setattr(
        msm.molecular_mechanics, 'get_non_bonded_partition_energies', altered
    )
    for change in (
        lambda r: r.update(coordinates_nm_sha256='a' * 64),
        lambda r: r.update(atom_map_sha256='b' * 64),
        lambda r: r.update(system_sha256='c' * 64),
        lambda r: r.update(energy_unit='kcal/mol'),
        lambda r: r['selection'].reverse(),
        lambda r: r['coverage'].update(n_unassessed=1),
        lambda r: r['totals'].update(total_kj_mol=1e6),
        lambda r: r['energies'][_TOTAL][0].reverse(),
    ):
        with pytest.raises(bmt.exceptions.ArgumentError):
            _measure(*prepared)


def test_session_length_policy_does_not_change_verified_model(prepared):
    expected = _measure(*prepared)
    with puw.context(default_form='pint', standard_units=['pm', 'fs']):
        result = _measure(*prepared)
    assert result == expected


def test_partner_and_group_identity_survive_json_reordering(prepared):
    source, model = prepared
    first = _measure(source, model)
    second = _measure(
        source,
        model,
        participants={
            s['name']: list(reversed(s['atom_indices']))
            for s in reversed(first['sides'])
        },
    )
    reports = {'one': first, 'two': json.loads(json.dumps(second, sort_keys=True))}
    maps = {k: _maps(report) for k, report in reports.items()}
    result = bmt.compare_interface_energies(reports, group_maps=maps)
    (same,) = result['strata']
    assert same['n_assessed_sources'] == [1] * 9
    np.testing.assert_allclose(
        same['energies']['one'][_TOTAL],
        same['energies']['two'][_TOTAL],
        atol=1e-10,
        rtol=0,
    )
    # Exchanging two distinct group identities in the correspondence breaks comparability.
    maps['two']['A'][0][1], maps['two']['A'][1][1] = 11, 10
    split = bmt.compare_interface_energies(reports, group_maps=maps)
    assert [r['run_ids'] for r in split['strata']] == [['one'], ['two']]
