"""Exercise rigid template placement against independent coordinates and axes."""

import json
from functools import wraps
from inspect import signature

import molsysmt as msm
import numpy as np
import pytest

import bindingmt as bmt

_ROTATIONS = (np.eye(3), np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1]]))
_SHIFTS = (np.array([2.0, -1.0, 2.0]), np.array([15.0, 5.0, -3.0]))
_ATOMS = {
    'N': (0.0, 0.0, 0.0),
    'CA': (1.4, 0.2, 0.0),
    'C': (2.7, 0.7, 0.15),
    'O': (3.4, 0.2, 0.75),
    'CB': (1.6, -0.9, 0.95),
}


def _peptide(sequence, missing=None, linear=False):
    records = []
    for residue, group in enumerate(sequence, start=1):
        origin = np.array([3.8 * residue, 0.45 * (residue == 2), 0.38 * residue**2])
        for name, shift in _ATOMS.items():
            if (residue, name) == missing or (name == 'CB' and group == 'GLY'):
                continue
            coords = origin + shift
            if linear:
                coords = np.array([len(records), 0.0, 0.0])
            records.append((residue, group, name, coords))
    return records


def _pdb(tmp_path, name, chains):
    lines = []
    serial = 0
    for chain_id, records in chains:
        for residue, group, atom, (x, y, z) in records:
            serial += 1
            lines.append(
                f'ATOM  {serial:5d} {atom:^4} {group:3} {chain_id}{residue:4d}    '
                f'{x:8.3f}{y:8.3f}{z:8.3f}{1.0:6.2f}{10.0:6.2f}          {atom[0]:>2}'
            )
        lines.append('TER')
    path = tmp_path / f'{name}.pdb'
    path.write_text('\n'.join([*lines, 'END', '']))
    return msm.convert(str(path), to_form='molsysmt.MolSys')


def _in_template(records, index):
    rotation, shift = _ROTATIONS[index], _SHIFTS[index]
    return [
        (residue, group, atom, rotation @ coords + shift)
        for residue, group, atom, coords in records
    ]


def _template_with_extra_atom(records, index):
    moved = _in_template(records, index)
    residue, group, _, coords = moved[-1]
    return [*moved, (residue, group, 'OXT', coords + [0.0, 0.0, 1.2])]


def _coordinates(system):
    return np.asarray(
        bmt.pyunitwizard.get_value(msm.get(system, coordinates=True), to_unit='nm')
    )[0]


@pytest.fixture
def owners():
    if (
        'selection_move' not in signature(msm.structure.least_rmsd_align).parameters
        or 'return_report' not in signature(msm.merge).parameters
    ):
        pytest.skip('MolSysMT #733 and #734 reporting capabilities are required.')


@pytest.mark.parametrize(
    'distinct,chain_ids',
    [(False, ['A', 'B']), (False, ['B', 'A']), (True, ['A', 'B'])],
)
def test_places_each_occurrence_with_original_axes(
    tmp_path, owners, distinct, chain_ids
):
    first = _peptide(['ALA', 'GLY', 'VAL'])
    second = _peptide(['SER', 'ASN', 'GLY']) if distinct else first
    monomer = _pdb(tmp_path, 'first', [('X', first)])
    other = _pdb(tmp_path, 'second', [('X', second)]) if distinct else monomer
    template = _pdb(
        tmp_path,
        'template',
        [
            ('A', _template_with_extra_atom(first, 0)),
            ('B', _template_with_extra_atom(second, 1)),
        ],
    )
    before = [_coordinates(item).copy() for item in (monomer, other, template)]

    candidate, report = bmt.model_complex_from_template(
        [monomer, other],
        template,
        chain_ids,
        hypothesis_id='independent-placement',
        return_report=True,
    )

    assert report['status'] == 'placed'
    assert report['reason'] is None
    assert report['hypothesis_id'] == 'independent-placement'
    assert json.loads(json.dumps(report, allow_nan=False)) == report
    assert list(msm.get(candidate, element='chain', chain_id=True)) == chain_ids
    assert len(_coordinates(candidate)) == len(before[0]) + len(before[1])
    assert [row['copy_id'] for row in report['placements']] == ['copy-0', 'copy-1']
    for index, row in enumerate(report['placements']):
        assert row['partner_index'] == index
        assert row['output_chain_index'] == index
        assert row['output_chain_id'] == chain_ids[index]
        assert row['maps']['group'] == [[i, i + index * 3] for i in range(3)]
        assert row['maps']['chain'] == [[0, index]]
        assert row['maps']['structure'] == [[0, 0]]
        source, output = np.asarray(row['maps']['atom']).T
        assert np.array_equal(source, np.arange(len(before[index])))
        assert len(set(output)) == len(source)
        assert row['fit']['moving_atom_indices'] == source.tolist()
        (transform,) = row['fit']['transforms']
        rotation = np.asarray(transform['rotation'])
        center = np.asarray(transform['rotation_center'])
        assert transform['length_unit'] == 'nm'
        assert np.linalg.det(rotation) == pytest.approx(1.0)
        predicted = (
            (before[index][source] - center) @ rotation.T
            + center
            + transform['translation']
        )
        np.testing.assert_allclose(
            _coordinates(candidate)[output], predicted, atol=1e-7
        )
        expected_index = ['A', 'B'].index(chain_ids[index])
        expected = (
            before[index] @ _ROTATIONS[expected_index].T + _SHIFTS[expected_index] / 10
        )
        np.testing.assert_allclose(predicted, expected, atol=1e-7)
        aligned_source, aligned_target = np.asarray(row['fit']['atom_correspondence']).T
        assert len(aligned_source) == 12
        np.testing.assert_allclose(
            predicted[aligned_source], before[2][aligned_target], atol=1e-7
        )
    for original, coordinates in zip((monomer, other, template), before, strict=True):
        np.testing.assert_array_equal(_coordinates(original), coordinates)
    assert list(msm.get(monomer, element='chain', chain_id=True)) == ['X']


def test_explicit_anchor_axes_and_canonical_report_units(tmp_path, owners):
    atoms = _peptide(['ALA', 'GLY', 'VAL'])
    monomer = _pdb(tmp_path, 'partner', [('X', atoms)])
    template = _pdb(
        tmp_path,
        'reference',
        [('A', _in_template(atoms, 0)), ('B', _in_template(atoms, 1))],
    )
    with bmt.pyunitwizard.context(standard_units=['pm', 'fs']):
        candidate, report = bmt.model_complex_from_template(
            [monomer, monomer],
            template,
            ['A', 'B'],
            anchor_selections=[('atom_name == "CA"', 'atom_name == "CA"'), None],
            return_report=True,
        )
        assert msm.get(candidate, n_structures=True) == 1
    first, second = report['placements']
    assert len(first['fit']['atom_correspondence']) == 3
    assert len(second['fit']['atom_correspondence']) == 12
    assert first['fit']['transforms'][0]['length_unit'] == 'nm'
    interface = bmt.calculate_interface_contacts(
        candidate,
        participants={
            row['copy_id']: [output for _, output in row['maps']['atom']]
            for row in report['placements']
        },
        cutoff='0.5 nm',
        structure_index=0,
        source_id='sample-template',
    )
    assert isinstance(
        interface.project_footprint(participant='copy-0'), bmt.ContactFootprint
    )


@pytest.mark.parametrize(
    'scenario,code,status',
    [
        ('ambiguous', 'alignment_conflicting', 'indeterminate'),
        ('duplicate_label', 'ambiguous_template_chain', 'indeterminate'),
        ('absent', 'unresolved_template_chain', 'failed'),
        ('insufficient', 'insufficient_anchors', 'failed'),
        ('missing', 'anchor_mismatch', 'failed'),
        ('both_missing', 'incomplete_backbone', 'failed'),
        ('linear', 'degenerate_anchors', 'failed'),
    ],
)
def test_reports_rejected_hypotheses(tmp_path, owners, scenario, code, status):
    sequence = ['ALA'] * 3 if scenario == 'ambiguous' else ['ALA', 'GLY', 'VAL']
    source = _peptide(
        sequence,
        missing=(2, 'O') if scenario in ('missing', 'both_missing') else None,
        linear=scenario == 'linear',
    )
    target = _peptide(
        sequence + ['ALA'] if scenario == 'ambiguous' else sequence,
        missing=(2, 'O') if scenario == 'both_missing' else None,
        linear=scenario == 'linear',
    )
    monomer = _pdb(tmp_path, 'partner', [('X', source)])
    template = _pdb(
        tmp_path,
        'reference',
        [('A', _in_template(target, 0)), ('B', _in_template(target, 1))],
    )
    if scenario == 'duplicate_label':
        msm.set(template, element='chain', selection=[1], chain_id=['A'])
    parameters = {
        'partners': [monomer, monomer],
        'template': template,
        'template_chain_ids': ['Z', 'B'] if scenario == 'absent' else ['A', 'B'],
        'hypothesis_id': scenario,
        'anchor_selections': [([0], [0]), None] if scenario == 'insufficient' else None,
    }
    before = _coordinates(monomer).copy()
    candidate, report = bmt.model_complex_from_template(
        **parameters, return_report=True
    )
    assert candidate is None
    assert report['status'] == status
    assert report['reason']['code'] == code
    assert report['reason']['partner_index'] == 0
    assert report['hypothesis_id'] == scenario
    assert all(row['maps'] is None for row in report['placements'])
    np.testing.assert_array_equal(_coordinates(monomer), before)
    if scenario == 'insufficient':
        with pytest.raises(bmt.exceptions.TemplatePlacementError) as failed:
            bmt.model_complex_from_template(**parameters)
        assert failed.value.report == report


def test_validates_declarations_and_refuses_an_older_provider(monkeypatch):
    def old_merge(molecular_systems):
        raise AssertionError('The old provider must be refused before assembly.')

    monkeypatch.setattr(msm, 'merge', old_merge)
    with pytest.raises(bmt.exceptions.ArgumentError):
        bmt.model_complex_from_template([object(), object()], object(), ['A', 'A'])
    with pytest.raises(bmt.exceptions.ArgumentError):
        bmt.model_complex_from_template(
            [object(), object()],
            object(),
            ['A', 'B'],
            anchor_selections=5,
        )
    candidate, report = bmt.model_complex_from_template(
        [object(), object()],
        object(),
        ['A', 'B'],
        hypothesis_id='old',
        return_report=True,
    )
    assert candidate is None
    assert report['hypothesis_id'] == 'old'
    assert report['reason']['code'] == 'provider_capability_unavailable'


@pytest.fixture
def invariant_owner(owners):
    if not hasattr(msm.topology, 'get_invariant_sequence_pairs'):
        pytest.skip('MolSysMT #736 full-axis proof is required.')


def test_invariant_pairs_keep_full_axes_and_exact_atom_order(tmp_path, invariant_owner):
    atoms = _peptide(['ALA', 'CYS', 'ASP', 'GLU', 'ALA', 'ALA', 'LYS'])
    order = ['CB', 'C', 'N', 'O', 'CA']
    partner_atoms = sorted(atoms, key=lambda item: (item[0], order.index(item[2])))
    partner_atoms = [item for item in partner_atoms if item[:3] != (2, 'CYS', 'O')]
    repeated = [item for item in atoms if item[0] < 7]
    repeated.extend(
        (7, group, name, xyz + 1) for res, group, name, xyz in atoms if res == 6
    )
    repeated.extend(
        (8, group, name, xyz) for res, group, name, xyz in atoms if res == 7
    )
    partner = _pdb(tmp_path, 'invariant-partner', [('X', partner_atoms)])
    template = _pdb(
        tmp_path,
        'invariant-template',
        [('A', _in_template(repeated, 0)), ('B', _in_template(repeated, 1))],
    )
    before = [_coordinates(system).copy() for system in (partner, template)]
    args = ([partner, partner], template, ['B', 'A'])
    strict, strict_report = bmt.model_complex_from_template(*args, return_report=True)
    assert strict is None
    assert strict_report['schema_version'] == '0.1'
    assert strict_report['reason']['code'] == 'alignment_conflicting'

    candidate, report = bmt.model_complex_from_template(
        *args,
        anchor_policy='invariant',
        hypothesis_id='h-invariant',
        return_report=True,
    )
    assert report['status'] == 'placed'
    assert report['schema_version'] == '0.2'
    assert report['hypothesis_id'] == 'h-invariant'
    assert report['method']['anchor_policy'] == 'invariant'
    assert json.loads(json.dumps(report, allow_nan=False)) == report
    assert list(msm.get(candidate, element='chain', chain_id=True)) == ['B', 'A']
    for index, row in enumerate(report['placements']):
        offset = 8 * (1 - index)
        evidence = row['anchor_evidence']
        assert evidence['proof']['query_indices'] == list(range(7))
        assert evidence['proof']['selected_reference_indices'] == list(
            range(offset, offset + 8)
        )
        assert evidence['proof']['pair_status'][4:6] == ['ambiguous', 'ambiguous']
        assert evidence['used_group_pairs'] == [
            [0, offset],
            [2, offset + 2],
            [3, offset + 3],
            [6, offset + 7],
        ]
        assert evidence['excluded_group_pairs'] == [
            {
                'group_pair': [1, offset + 1],
                'atom_name_counts': {'partner': {'O': 0}, 'template': {}},
            }
        ]
        assert evidence['coverage'] == {
            'partner_groups': 7,
            'template_groups': 8,
            'certified_identical_pairs': 5,
            'used_group_pairs': 4,
            'fitted_atom_pairs': 16,
        }
        requested = evidence['requested_atom_pairs']
        assert requested == row['fit']['atom_correspondence']
        assert evidence['used_group_pairs'] == row['fit']['group_correspondence']
        assert row['fit']['basis'] == 'explicit'
        assert row['fit']['alignment'] is None
        requested_source, requested_target = np.asarray(requested).T
        assert np.any(np.diff(requested_source) < 0)
        assert row['fit']['moving_atom_indices'] == list(range(len(before[0])))
        source, output = np.asarray(row['maps']['atom']).T
        (transform,) = row['fit']['transforms']
        matrix = np.asarray(transform['rotation'])
        center = np.asarray(transform['rotation_center'])
        moved = (before[0] - center) @ matrix.T + center + transform['translation']
        np.testing.assert_allclose(
            moved[requested_source], before[1][requested_target], atol=1e-7
        )
        np.testing.assert_allclose(
            _coordinates(candidate)[output], moved[source], atol=1e-7
        )
    for original, coords in zip((partner, template), before, strict=True):
        np.testing.assert_array_equal(_coordinates(original), coords)


@pytest.mark.parametrize(
    ('scenario', 'expected_status', 'reason'),
    [
        ('inconclusive', 'indeterminate', 'invariant_proof_unevaluated'),
        ('zero', 'indeterminate', 'insufficient_invariant_anchors'),
        ('degenerate', 'indeterminate', 'degenerate_invariant_anchors'),
        ('reordered', 'failed', 'fitted_anchor_mismatch'),
        ('groups', 'failed', 'fitted_anchor_mismatch'),
    ],
)
def test_invariant_rejections_preserve_evidence(
    tmp_path, monkeypatch, invariant_owner, scenario, expected_status, reason
):
    sequence = ['ALA'] * 3 if scenario == 'zero' else ['ALA', 'GLY', 'VAL']
    atoms = _peptide(sequence, linear=scenario == 'degenerate')
    target = _peptide(sequence + ['ALA']) if scenario == 'zero' else atoms
    partner = _pdb(tmp_path, 'partner', [('X', atoms)])
    template = _pdb(
        tmp_path,
        'template',
        [('A', _in_template(target, 0)), ('B', _in_template(target, 1))],
    )
    if scenario == 'inconclusive':
        proof = msm.topology.get_invariant_sequence_pairs

        @wraps(proof)
        def limited_proof(*args, **kwargs):
            return proof(*args, **kwargs, max_alignment_cells=1)

        monkeypatch.setattr(msm.topology, 'get_invariant_sequence_pairs', limited_proof)
    if scenario in ('groups', 'reordered'):
        fit = msm.structure.least_rmsd_fit

        @wraps(fit)
        def reordered_fit(*args, **kwargs):
            fitted = fit(*args, **kwargs)
            field = (
                'group_correspondence'
                if scenario == 'groups'
                else 'atom_correspondence'
            )
            fitted['report'][field].reverse()
            return fitted

        monkeypatch.setattr(msm.structure, 'least_rmsd_fit', reordered_fit)
    candidate, report = bmt.model_complex_from_template(
        [partner, partner],
        template,
        ['A', 'B'],
        anchor_policy='invariant',
        return_report=True,
    )
    assert candidate is None
    assert report['status'] == expected_status
    assert report['reason'] == {
        'code': reason,
        'stage': 'alignment',
        'partner_index': 0,
    }
    first, second = report['placements']
    assert second['anchor_evidence'] is None
    assert first['maps'] is second['maps'] is None
    evidence = first['anchor_evidence']
    if scenario in ('inconclusive', 'zero'):
        assert first['fit'] is None
        assert evidence['coverage']['fitted_atom_pairs'] is None
        assert evidence['coverage']['certified_identical_pairs'] == (
            0 if scenario == 'zero' else None
        )
    if scenario == 'reordered':
        assert (
            first['fit']['atom_correspondence']
            == evidence['requested_atom_pairs'][::-1]
        )


def test_invariant_requires_provider_and_owns_anchor_selection(monkeypatch):
    monkeypatch.delattr(msm.topology, 'get_invariant_sequence_pairs', raising=False)
    inputs = ([object(), object()], object(), ['A', 'B'])
    with pytest.raises(bmt.exceptions.ArgumentError):
        bmt.model_complex_from_template(
            *inputs, anchor_policy='invariant', anchor_selections=[None, None]
        )
    with pytest.raises(bmt.exceptions.ArgumentError):
        bmt.model_complex_from_template(*inputs, anchor_policy='first_optimal')
    candidate, report = bmt.model_complex_from_template(
        *inputs, anchor_policy='invariant', return_report=True
    )
    assert candidate is None
    assert report['status'] == 'indeterminate'
    assert report['reason']['code'] == 'invariant_proof_unavailable'


@pytest.fixture
def comparison_inputs(tmp_path, owners):
    peptide = _peptide(['ALA', 'GLY', 'VAL'])
    second = [(*a[:3], a[3] + np.array([4.0, 3.0, 0.0])) for a in peptide]
    monomer = _pdb(tmp_path, 'query', [('X', peptide)])
    template = _pdb(tmp_path, 'dimer', [('A', peptide), ('B', second)])

    def make(order='AB', motion=None, restrict=False, target=template):
        model, r = bmt.model_complex_from_template(
            [monomer, monomer],
            target,
            list(order),
            hypothesis_id='test-' + order,
            anchor_selections=[('group_name=="ALA"', 'group_name=="ALA"')] * 2
            if restrict
            else None,
            return_report=True,
        )
        assert r['status'] == 'placed'
        if motion:
            xyz = _coordinates(model).copy()
            if motion == 'joint':
                xyz = xyz @ _ROTATIONS[1] + _SHIFTS[1]
            else:
                xyz[len(peptide) :, 2] += 2.0
            msm.set(
                model,
                element='atom',
                coordinates=bmt.pyunitwizard.quantity(xyz[None, ...], 'nm'),
            )
        return dict(molecular_system=model, placement=r)

    base = make()
    base['template'] = template
    return base, make


def test_compare_models_fixed_swapped_subset_and_joint_motion(comparison_inputs):
    base, make = comparison_inputs
    entries = dict(
        base=base,
        reverse=make('BA'),
        joint=make(motion='joint'),
        other=make(motion='apart'),
    )
    before = [
        _coordinates(item['molecular_system']).copy() for item in entries.values()
    ]
    result = bmt.compare_interface_models(
        entries,
        reference_id='base',
        cutoff='0.4 nm',
        subset_ids=['base', 'reverse', 'joint'],
        swap_ids=['reverse'],
    )
    assert json.loads(json.dumps(result, allow_nan=False)) == result
    models = result['models']
    pairs = models['base']['contacts']['pairs']
    assert pairs and any([j, i] not in pairs for i, j in pairs)
    assert result['subset']['intersection'] == result['subset']['union'] == pairs
    assert result['all_models']['intersection'] == []
    assert models['base']['template']['model_vs_template']['shared'] == pairs
    assert models['reverse']['roles']['A']['copy_id'] == 'copy-1'
    assert models['other']['vs_reference']['lost'] == pairs
    for name, row in models.items():
        for direction in ('B_after_fit_A', 'A_after_fit_B'):
            assert row['orientation'][direction]['rmsd_nm'] == pytest.approx(
                2.0 if name == 'other' else 0.0, abs=1e-10
            )
    for original, item in zip(before, entries.values()):
        np.testing.assert_array_equal(original, _coordinates(item['molecular_system']))
    with bmt.pyunitwizard.context(default_form='pint', standard_units=['pm', 'fs']):
        fixed = bmt.compare_interface_models(
            {'base': base, 'reverse': entries['reverse']},
            reference_id='base',
            cutoff='400 pm',
        )
    assert fixed['models']['reverse']['contacts']['pairs'] == sorted(
        [[j, i] for i, j in pairs]
    )
    assert fixed['method']['cutoff_nm'] == pytest.approx(0.4)


def test_compare_models_missing_maps_rejection_and_limits(comparison_inputs):
    base, make = comparison_inputs
    sparse = make()
    sparse['placement']['placements'][0]['maps']['group'] = []
    failed = dict(
        placement=dict(
            schema_version='0.1',
            status='indeterminate',
            reason={'code': 'alignment_conflicting'},
        )
    )
    cases = dict(base=base, partial=sparse, rejected=failed)
    result = bmt.compare_interface_models(
        cases, reference_id='base', cutoff='0.4 nm', subset_ids=['rejected']
    )
    assert result['subset']['intersection'] is None
    summary = result['all_models']
    assert summary['unavailable_ids'] == ['rejected']
    assert summary['partial_map_ids'] == ['partial']
    assert summary['support']
    for item in summary['support']:
        assert item['n_present'] == item['n_assessable'] == 1
        assert item['present_ids'] == ['base']
        assert item['unassessable_ids'] == ['partial']
    record = result['models']['partial']
    assert record['vs_reference']['lost'] == []
    assert (
        record['vs_reference']['unassessable']
        == result['models']['base']['contacts']['pairs']
    )
    assert record['orientation']['B_after_fit_A']['status'] == 'undefined'
    for options in (
        {'subset_ids': ['missing']},
        {'swap_ids': ['base', 'base']},
        {'max_dense_pairs': 1},
    ):
        with pytest.raises(bmt.exceptions.ArgumentError):
            bmt.compare_interface_models(
                cases, reference_id='base', cutoff='4 angstrom', **options
            )
    sparse['placement']['placements'][0]['maps']['atom'].append([1, 1])
    with pytest.raises(bmt.exceptions.ArgumentError):
        bmt.compare_interface_models(cases, reference_id='base', cutoff='4 angstrom')


def test_interface_comparison_reports_missing_geometry_and_template_coverage(
    comparison_inputs,
):
    base, make = comparison_inputs
    sparse = make(restrict=True)
    sparse['template'] = base['template']
    inputs = dict(base=base, missing={'placement': base['placement']}, sparse=sparse)
    result = bmt.compare_interface_models(
        inputs, reference_id='base', cutoff='4 angstrom'
    )
    assert result['models']['missing']['reason']['code'] == 'missing_geometry'
    assert result['all_models']['unavailable_ids'] == ['missing']
    c = result['models']['sparse']['template']
    assert c['coverage'] == 'partial' and c['unmapped_contact_pairs']
    assert c['model_vs_template']['gained'] == []
    assert c['model_vs_template']['unassessable'] == [
        pair for pair in result['models']['base']['contacts']['pairs'] if pair != [0, 0]
    ]
    for row in result['all_models']['support']:
        expected = ['base', 'sparse'] if row['pair'] == [0, 0] else ['base']
        assert row['template_present_ids'] == row['template_assessable_ids'] == expected
    bad = make()
    bad['placement']['placements'][0]['output_chain_id'] = 'wrong'
    with pytest.raises(bmt.exceptions.ArgumentError):
        bmt.compare_interface_models(
            dict(bad=bad), reference_id='bad', cutoff='4 angstrom'
        )


@pytest.mark.parametrize('policy', ['strict', 'invariant'])
@pytest.mark.parametrize(
    ('side', 'atom'), [('partner', 0), ('partner', 4), ('template', 0), ('template', 4)]
)
def test_nonfinite_placement_coordinates(tmp_path, owners, policy, side, atom):
    atoms = _peptide(['ALA', 'GLY', 'VAL'])
    partner = _pdb(tmp_path, 'source', [('X', atoms)])
    template = _pdb(
        tmp_path, 'two', [('A', _in_template(atoms, 0)), ('B', _in_template(atoms, 1))]
    )
    target = partner if side == 'partner' else template
    coords = _coordinates(target).copy()
    coords[atom, 0] = np.nan
    msm.set(
        target,
        element='atom',
        coordinates=bmt.pyunitwizard.quantity(coords[None, ...], 'nm'),
    )
    args = ([partner, partner], template, ['A', 'B'])
    result, report = bmt.model_complex_from_template(
        *args, anchor_policy=policy, return_report=True
    )
    np.testing.assert_array_equal(_coordinates(target), coords)
    if side == 'template' and atom == 4:
        assert report['status'] == 'placed' and np.isfinite(_coordinates(result)).all()
        return
    assert result is None and report['status'] == 'failed'
    assert report['reason']['partner_index'] == 0
    assert report['reason']['code'] == f'invalid_{side}_coordinates'
    assert all(p['maps'] is None for p in report['placements'])
    with pytest.raises(bmt.exceptions.TemplatePlacementError) as error:
        bmt.model_complex_from_template(*args, anchor_policy=policy)
    assert error.value.report['reason'] == report['reason']


def test_interface_model_pairs_reuse_and_match_each_baseline(
    comparison_inputs, monkeypatch
):
    from itertools import combinations

    from bindingmt import interface_models

    base, make = comparison_inputs
    alternate = msm.copy(base.pop('template'))
    msm.set(alternate, element='chain', chain_id=['C', 'D'])
    models = dict(
        reverse=make('BA'), base=base, far=make('CD', motion='apart', target=alternate)
    )
    options = dict(
        swap_ids=['reverse'], cutoff='4 angstrom', subset_ids=['base', 'reverse']
    )
    sources = dict(base='entry1', reverse='entry1', far='entry2')
    calls = []
    calculate = interface_models.calculate_interface_contacts

    @wraps(calculate)
    def count(*args, **kwargs):
        calls.append(kwargs['source_id'])
        return calculate(*args, **kwargs)

    monkeypatch.setattr(interface_models, 'calculate_interface_contacts', count)
    report = bmt.compare_interface_model_pairs(
        models, reference_id='base', max_comparisons=3, source_ids=sources, **options
    )
    assert calls == list(models)
    assert json.loads(json.dumps(report, allow_nan=False)) == report
    assert report['schema_version'] == '0.1'
    assert report['method']['distance_unit'] == 'nm'
    assert report['method']['comparison_mode'] == 'all'
    assert report['source_ids'] == sources
    assert report['models']['reverse']['roles']['A']['copy_id'] == 'copy-1'
    assert report['models']['base']['roles']['A']['copy_id'] == 'copy-0'
    assert report['models']['far']['roles']['A']['output_chain_id'] == 'C'
    assert report['all_models']['intersection'] == []
    assert report['subset']['intersection'] == report['all_models']['union']
    assert report['all_models']['support']
    for pair in report['all_models']['support']:
        assert pair['present_ids'] == ['reverse', 'base']
        assert pair['present_source_ids'] == ['entry1']
        assert pair['assessable_source_ids'] == ['entry1', 'entry2']
        assert pair['n_assessable'] == 3
    assert all(
        pair['assessable_source_ids'] == ['entry1']
        for pair in report['subset']['support']
    )
    assert [(r['base_id'], r['candidate_id']) for r in report['comparisons']] == list(
        combinations(models, 2)
    )
    for key in ('reverse', 'base'):
        old = bmt.compare_interface_models(models, reference_id=key, **options)
        assert 'comparisons' not in old
        assert 'present_source_ids' not in old['all_models']['support'][0]
        for row in report['comparisons']:
            if row['base_id'] != key:
                continue
            original = old['models'][row['candidate_id']]
            assert row['status'] == 'evaluated' and row['reason'] is None
            assert row['contacts'] == original['vs_reference']
            assert row['orientation'] == original['orientation']
            for coverage in row['coverage'].values():
                assert coverage == dict(
                    base_groups=3,
                    candidate_groups=3,
                    paired_groups=3,
                    base_backbone_atoms=12,
                    candidate_backbone_atoms=12,
                    paired_backbone_atoms=12,
                )


def test_interface_model_pairs_partial_and_unavailable(comparison_inputs):
    base, make = comparison_inputs
    partial = make()
    partial['placement']['placements'][0]['maps']['group'] = []
    models = dict(base=base, partial=partial, missing=dict(placement=base['placement']))
    result = bmt.compare_interface_model_pairs(
        models,
        reference_id='base',
        cutoff='0.4 nm',
        max_comparisons=3,
        source_ids=dict(base='one', partial='two', missing='three'),
    )
    row, missing, both = result['comparisons']
    assert row['status'] == 'partial'
    assert 'incomplete_groups_A' in row['reason']['causes']
    assert row['coverage']['A']['paired_groups'] == 0
    assert row['coverage']['A']['candidate_backbone_atoms'] == 12
    assert row['coverage']['A']['paired_backbone_atoms'] == 0
    assert row['contacts']['lost'] == []
    assert (
        row['contacts']['unassessable'] == result['models']['base']['contacts']['pairs']
    )
    assert row['orientation']['B_after_fit_A']['rmsd_nm'] is None
    for item in result['all_models']['support']:
        assert item['assessable_source_ids'] == ['one']
        assert item['unassessable_ids'] == ['partial']
    for current in (missing, both):
        assert current['status'] == 'unavailable'
        assert (
            current['reason']['models']['missing']['reason']['code']
            == 'missing_geometry'
        )
        assert (
            current['contacts'] is current['orientation'] is current['coverage'] is None
        )


def test_interface_model_pairs_validate_before_measuring(monkeypatch):
    from bindingmt import interface_models

    def unexpected(*args, **kwargs):
        pytest.fail('Invalid plan reached series preparation.')

    monkeypatch.setattr(interface_models, '_placed_records', unexpected)
    models = dict(a={}, b={}, c={})
    for options in (
        dict(max_comparisons=2),
        dict(max_comparisons=True),
        dict(max_comparisons=0),
        dict(comparisons=[('a', 'b'), ('b', 'a')], max_comparisons=1),
        dict(comparisons=[]),
        dict(comparisons='ab'),
        dict(comparisons=['ab']),
        dict(comparisons=[('a', 'a')]),
        dict(comparisons=[('a', 'z')]),
        dict(comparisons=[('a', 'b'), ('a', 'b')]),
        dict(source_ids={'a': 'only'}),
        dict(source_ids=dict(a='x', b=' ', c='y')),
    ):
        with pytest.raises(bmt.exceptions.ArgumentError):
            bmt.compare_interface_model_pairs(
                models,
                reference_id='a',
                cutoff='4 angstrom',
                **(dict(max_comparisons=3) | options),
            )


def test_explicit_pairs_validate_unrequested_models_on_sparse_axes(comparison_inputs):
    base, make = comparison_inputs
    sparse, other = make(), make()
    sparse['placement']['placements'][0]['maps']['group'] = []
    # A conflict beyond the chosen reference and pair would corrupt all_models.
    groups = other['placement']['placements'][0]['maps']['group']
    groups[0][0], groups[1][0] = groups[1][0], groups[0][0]
    with pytest.raises(bmt.exceptions.ArgumentError):
        bmt.compare_interface_model_pairs(
            dict(sparse=sparse, base=base, other=other),
            reference_id='sparse',
            cutoff='4 angstrom',
            max_comparisons=1,
            comparisons=[('sparse', 'base')],
        )
