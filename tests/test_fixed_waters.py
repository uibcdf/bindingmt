"""Fixed-water receptor decisions, independent of any PDB example."""

import json
from hashlib import sha256

import molsysmt as msm
import numpy as np
import pytest
import pyunitwizard as puw
from molsysmt.native import Structures

import bindingmt as bmt
from bindingmt._private.smonitor import ArgumentError
from bmt_test_support.ligand_stage_fixtures import CHARGE, HYDROGEN, methanol_source

OPTIONS = dict(
    charge_options=CHARGE,
    typing_options={'typing_scheme': 'autodock4', 'method': 'chemical_environment'},
)
BASE = [3, 4, 5, 6, 7, 8]


@pytest.fixture(scope='module')
def source():
    """Three waters surrounding methanol without residue or chain labels."""
    graph = msm.convert(
        msm.convert('smiles:O', to_form='rdkit.Mol'), to_form='molsysmt.MolSys'
    )

    def water(x):
        pose = Structures(coordinates=puw.quantity([[[x, 0, 0]]], 'angstrom'))
        return msm.convert([graph, pose], to_form='molsysmt.MolSys')

    parts = []
    for n, part in enumerate([water(-3), methanol_source(), water(4), water(7)]):
        modeled = msm.build.add_missing_hydrogens(part, **HYDROGEN, return_report=True)[
            'molecular_system'
        ]
        ids = [str(n * 10 + i + 1) for i in range(msm.get(modeled, n_atoms=True))]
        msm.set(modeled, element='atom', atom_id=ids)
        parts.append(modeled)
    return msm.merge(parts)


def test_oxygen_or_complete_selection_tracks_noncontiguous_waters(source):
    requested = np.array([12, 0])
    base = np.array(BASE)
    wet = bmt.prepare_receptor(
        source, selection=base, fixed_waters=requested, **OPTIONS
    )
    requested[:] = 9
    base[:] = 9
    assert wet.metadata['selection'] == BASE
    whole = bmt.prepare_receptor(
        source, selection=BASE, fixed_waters=[0, 1, 2, 12, 13, 14], **OPTIONS
    )
    assert wet.to_pdbqt() == whole.to_pdbqt()
    assert wet.n_atoms == 9
    assert wet.metadata['retained_atom_indices'] == [0, 1, 2, 3, 4, 8, 9, 10, 11]
    assert wet.atom_types == ['OA', 'HD', 'HD', 'C', 'OA', 'HD', 'OA', 'HD', 'HD']
    record = wet.metadata['fixed_waters']
    assert record['recognition']['method'] == 'explicit_water_graph'
    assert record['requested_atom_indices'] == [0, 12]
    assert record['sites'] == [
        dict(
            input_atom_indices=[0, 1, 2],
            selected_atom_indices=[0, 1, 2],
            prepared_atom_indices=[0, 1, 2],
            pdbqt_serials=[1, 2, 3],
            oxygen_atom_id='1',
        ),
        dict(
            input_atom_indices=[12, 13, 14],
            selected_atom_indices=[9, 10, 11],
            prepared_atom_indices=[6, 7, 8],
            pdbqt_serials=[7, 8, 9],
            oxygen_atom_id='31',
        ),
    ]
    assert whole.metadata['fixed_waters']['sites'] == record['sites']
    before = msm.get(source, element='atom', coordinates=True)
    np.testing.assert_array_equal(
        puw.get_value(wet.coordinates, to_unit='nm'),
        puw.get_value(before, to_unit='nm')[0, [0, 1, 2, 3, 4, 8, 12, 13, 14]],
    )
    assert bmt.audit_preparation_charges(wet)['assessment'] == 'consistent'
    exported = json.loads(json.dumps(wet.to_dict(), allow_nan=False))
    assert exported['metadata']['fixed_waters'] == record
    exported['metadata']['fixed_waters']['sites'][0]['input_atom_indices'][0] = 99
    assert record['sites'][0]['input_atom_indices'][0] == 0


def test_default_preserves_existing_selection_and_needs_no_water_recognition(
    source, monkeypatch
):
    def forbidden(*args, **kwargs):
        pytest.fail('Water recognition must be opt-in.')

    monkeypatch.setattr(msm.physchem, 'get_water_sites', forbidden)
    dry = bmt.prepare_receptor(source, selection=BASE, **OPTIONS)
    legacy = bmt.prepare_receptor(source, selection='all', fixed_waters=None, **OPTIONS)
    assert (dry.n_atoms, legacy.n_atoms) == (3, 12)
    assert all('fixed_waters' not in item.metadata for item in (dry, legacy))


@pytest.mark.parametrize(
    'request_atoms', [[], [4], [1], [0, 1], [9, 4], [12, 2], [[0], [12]]]
)
def test_no_empty_nonwater_or_partial_selection(source, request_atoms):
    with pytest.raises(ArgumentError) as exc:
        bmt.prepare_receptor(source, selection=BASE, fixed_waters=request_atoms)
    assert exc.value.extra['arg_name'] == 'fixed_waters'


@pytest.mark.parametrize('selection', ['all', BASE + [10]])
def test_base_cannot_silently_admit_extra_waters(source, selection):
    with pytest.raises(ArgumentError, match='Exclude all water atoms') as exc:
        bmt.prepare_receptor(source, selection=selection, fixed_waters=[0])
    assert exc.value.extra['arg_name'] == 'selection'


def test_provider_refusal_propagates_without_repair(source, monkeypatch):
    refusal = msm.StructuralInconsistencyError(reason='incomplete chemistry')

    def reject(system, **kwargs):
        assert msm.get(system, n_atoms=True) == 15
        assert kwargs == dict(chemical_state='structure', structure_indices=0)
        raise refusal

    monkeypatch.setattr(msm.physchem, 'get_water_sites', reject)
    with pytest.raises(msm.StructuralInconsistencyError) as exc:
        bmt.prepare_receptor(source, selection=BASE, fixed_waters=[0], **OPTIONS)
    assert exc.value is refusal


def test_a_water_oxygen_without_indexed_hydrogens_is_not_completed(source):
    # Remove both H from just one water, leaving the other two waters intact.
    partial = msm.extract(source, selection=[0, *range(3, 15)])
    assert msm.physchem.get_water_sites(partial)['water_atom_indices'].shape == (2, 3)
    with pytest.raises(ArgumentError, match='both indexed hydrogens'):
        bmt.prepare_receptor(
            partial, selection=list(range(1, 7)), fixed_waters=[0, 7], **OPTIONS
        )


@pytest.mark.parametrize('bad_index', [-1, 1, 5])
def test_projection_must_retain_the_exact_hydrogen_pair(source, monkeypatch, bad_index):
    project = msm.build.merge_nonpolar_hydrogens

    def changed(*args, **kwargs):
        result = project(*args, **kwargs)
        result['report']['source_to_output_atom_indices'][2] = bad_index
        return result

    monkeypatch.setattr(msm.build, 'merge_nonpolar_hydrogens', changed)
    with pytest.raises(ArgumentError, match='one OA and two HD'):
        bmt.prepare_receptor(source, selection=BASE, fixed_waters=[0], **OPTIONS)


def test_preassigned_receptor_and_serialized_docking_result(source):
    charged = msm.build.assign_partial_charges(source, **CHARGE)
    typed = msm.build.assign_autodock_atom_types(charged, **OPTIONS['typing_options'])
    prepared = bmt.prepare_receptor(
        typed, selection=BASE, fixed_waters=[9], state_id='one-water'
    )
    assert 'preparation_workflow' not in prepared.metadata
    assert prepared.metadata['fixed_waters']['sites'][0]['pdbqt_serials'] == [4, 5, 6]
    box = bmt.BoxRegion(
        center=puw.quantity([0, 0, 0], 'angstrom'),
        size=puw.quantity([10, 10, 10], 'angstrom'),
    )
    ligand = bmt.prepare_ligand(typed, selection=BASE)
    problem = bmt.DockingProblem(receptor=prepared, partner=ligand, search_domain=box)
    protocol = bmt.VinaProtocol(exhaustiveness=1, n_poses=1, cpu=1, seed=123)
    result = bmt.dock(problem, protocol)
    scored = bmt.score(problem, protocol, score_name='input')
    saved = bmt.DockingResult.from_dict(
        json.loads(json.dumps(result.to_dict(), allow_nan=False))
    )
    assert saved.top_pose.receptor_state_id == 'one-water'
    receptor = saved.provenance['preparation']['receptor']
    assert receptor['mode'] == 'provided'
    assert receptor['metadata']['fixed_waters'] == prepared.metadata['fixed_waters']
    context = saved.top_pose.score_definitions['vina']['context']
    assert (
        context['receptor_sha256'] == sha256(prepared.to_pdbqt().encode()).hexdigest()
    )
    prepared.metadata['fixed_waters']['sites'].clear()
    ligand.metadata['retained_atom_indices'].clear()
    evaluation = scored.metadata['scoring_history'][0]
    for record in (evaluation, result.provenance):
        recorded = record['preparation']['receptor']['metadata']
        assert recorded['fixed_waters'] == receptor['metadata']['fixed_waters']
        assert record['preparation']['partner']['metadata'][
            'retained_atom_indices'
        ] == [0, 1, 5]


@pytest.fixture(scope='module')
def searches(source):
    """Keep one source and run real, small paired searches with captured inputs."""
    ligand = bmt.prepare_ligand(source, selection=BASE, **OPTIONS)
    box = bmt.BoxRegion(
        puw.quantity([0, 0, 0], 'angstrom'), puw.quantity([10, 10, 10], 'angstrom')
    )
    receptors = [
        bmt.prepare_receptor(
            source, selection=BASE, state_id=name, fixed_waters=waters, **OPTIONS
        )
        for name, waters in [('dry', None), ('one', [12]), ('two', [0, 12])]
    ]
    problems = [
        bmt.DockingProblem(receptor=rec, partner=ligand, search_domain=box)
        for rec in receptors
    ]

    def run(scoring, items):
        protocol = bmt.VinaProtocol(
            exhaustiveness=1,
            n_poses=2,
            cpu=1,
            seed=123,
            scoring=scoring,
            capture_backend_inputs=True,
        )
        return [outcome.result for outcome in bmt.dock_many(items, protocol)]

    return run('vina', problems) + run('vinardo', problems[:2])


def reopen(result):
    return bmt.DockingResult.from_dict(
        json.loads(json.dumps(result.to_dict(), allow_nan=False))
    )


@pytest.mark.parametrize('start', [0, 3])
def test_dry_to_wet_compares_native_top_poses_after_reopening(searches, start):
    dry, one = searches[start : start + 2]
    first, second = reopen(dry), reopen(one)
    before = first.to_dict()
    after = second.to_dict()
    report = bmt.compare_fixed_water_docking(first, second)
    assert report == bmt.compare_fixed_water_docking(dry, one)
    assert json.loads(json.dumps(report, allow_nan=False)) == report
    assert report['base_n_atoms'] == 3
    assert report['conditions']['protocol']['parameters']['seed'] == 123
    assert report['water_oxygen_indices'] == {
        'added': [12],
        'removed': [],
        'shared': [],
    }
    assert report['before']['sites'] == []
    method = 'vina' if start == 0 else 'vinardo'
    for key, result in [('before', dry), ('after', one)]:
        observation = report[key]
        assert observation['n_poses'] == len(result)
        assert observation['score'] == dict(
            name=method, value=result.top_pose.scores[method], unit='kcal/mol'
        )
        assert observation['pose_id'] == result.top_pose.pose_id
        assert (
            observation['receptor_sha256']
            == result.provenance['backend_artifacts']['receptor']['sha256']
        )
    expected = dry.top_pose.get_rmsd(reference=one.top_pose)
    assert report['top_pose_rmsd']['unit'] == 'angstrom'
    assert report['top_pose_rmsd']['value'] == pytest.approx(
        puw.get_value(expected, to_unit='angstrom')
    )
    report['after']['sites'].clear()
    report['conditions']['protocol']['parameters'].clear()
    assert first.to_dict() == before and second.to_dict() == after


def test_shared_water_matches_input_indices_across_serial_changes_and_units(searches):
    _, one, two = searches[:3]
    forward = bmt.compare_fixed_water_docking(one, two)
    assert forward['water_oxygen_indices'] == dict(added=[0], removed=[], shared=[12])
    assert forward['before']['sites'][0]['pdbqt_serials'] == [4, 5, 6]
    assert forward['after']['sites'][1]['pdbqt_serials'] == [7, 8, 9]
    with puw.context(standard_units=['pm', 'fs', 'coulomb', 'kJ/mol']):
        reverse = bmt.compare_fixed_water_docking(reopen(two), reopen(one))
    assert reverse['water_oxygen_indices'] == dict(added=[], removed=[0], shared=[12])
    assert reverse['top_pose_rmsd']['value'] == pytest.approx(
        forward['top_pose_rmsd']['value']
    )


def test_unmatched_native_inputs_and_order_are_rejected(searches):
    dry, one, _, _, vinardo = searches
    with pytest.raises(ArgumentError, match='distinct captured'):
        bmt.compare_fixed_water_docking(one, reopen(one))
    with pytest.raises(ArgumentError, match='protocol'):
        bmt.compare_fixed_water_docking(dry, vinardo)
    with pytest.raises(ArgumentError, match='backend order'):
        bmt.compare_fixed_water_docking(dry, one.rank_by('vina'))
    for pair in [(None, one), (dry, one.to_dict())]:
        with pytest.raises(ArgumentError):
            bmt.compare_fixed_water_docking(*pair)


@pytest.mark.parametrize(
    'change,reason',
    [
        ('seed', 'protocol'),
        ('cpu', 'protocol'),
        ('random_seed', 'positive seed'),
        ('grid', 'Vina settings'),
        ('box', 'Vina settings'),
        ('weights', 'Vina settings'),
        ('max_evals', 'resolved_calls'),
        ('energy', 'backend order'),
        ('missing', 'capture_backend_inputs'),
        ('integrity', 'capture_backend_inputs'),
        ('order', 'ligand order'),
        ('keys', 'verified atom identities'),
        ('ligand', 'ligand order'),
        ('site', 'projection'),
        ('serial', 'projection'),
        ('duplicate', 'distinct'),
        ('missing_site', 'fixed-water decisions'),
        ('partial', 'complete'),
        ('oxygen', 'oxygen identity'),
        ('preparation', 'preparation records'),
        ('charge', 'captured PDBQT'),
        ('type', 'captured PDBQT'),
    ],
)
def test_incoherent_or_unmatched_evidence_refused(searches, change, reason):
    dry, one = searches[:2]
    altered = reopen(one)
    prov = altered.provenance
    rec = altered.problem_info['receptor']['value']
    fixed = rec['metadata']['fixed_waters']
    engine = prov['backend_output']['engine_info']
    if change in ('seed', 'cpu', 'random_seed'):
        key = 'cpu' if change == 'cpu' else 'seed'
        value = 0 if change == 'random_seed' else 2
        for protocol in (prov['protocol'], altered.protocol_info):
            protocol['parameters'][key] = value
        if key == 'seed':
            engine[key] = prov[key] = value
    elif change == 'grid':
        engine['box_spacing'] = 0.5
    elif change == 'box':
        engine['box_center'][1] = 1.0
    elif change == 'weights':
        engine['weights'][1] = -2
    elif change == 'max_evals':
        prov['backend_output']['resolved_calls']['dock']['max_evals'] = 17
    elif change == 'energy':
        prov['backend_output']['energies'][0][0] += 1.0
    elif change == 'missing':
        del prov['backend_artifacts']['receptor']['content_base64']
    elif change == 'integrity':
        prov['backend_artifacts']['partner']['content_base64'] = 'YWJj'
    elif change == 'order':
        altered.top_pose.metadata['prepared_atom_indices'].reverse()
    elif change == 'keys':
        altered.top_pose.metadata['source_atom_keys'].reverse()
    elif change == 'ligand':
        engine['ligands'].clear()
    elif change == 'charge':
        rec['charges'][0] += 0.00001
    elif change == 'type':
        rec['atom_types'][0] = 'A'
    elif change == 'preparation':
        fixed['sites'].clear()
    else:
        site = fixed['sites'][0]
        if change == 'duplicate':
            fixed['sites'].append(site)
        elif change == 'missing_site':
            fixed['sites'].clear()
        elif change == 'partial':
            fixed['requested_atom_indices'].append(13)
        elif change == 'oxygen':
            site['oxygen_atom_id'] = '999'
        elif change == 'site':
            site['prepared_atom_indices'] = [0, 1, 2]
        elif change == 'serial':
            site['pdbqt_serials'][0] = 10
        prov['preparation']['receptor']['metadata']['fixed_waters'] = fixed
    with pytest.raises(ArgumentError, match=reason):
        bmt.compare_fixed_water_docking(dry, altered)


@pytest.mark.parametrize(
    'index, reason',
    [(3, 'base receptor'), (14, 'shared water'), (None, 'partner_sha256')],
)
def test_real_changes_in_captured_geometry_are_refused(source, searches, index, reason):
    _, one, two = searches[:3]
    edited = msm.extract(source, selection='all', copy_if_all=True)
    xyz = puw.get_value(
        msm.get(edited, element='atom', coordinates=True), to_unit='angstrom'
    ).copy()
    xyz[0, 3 if index is None else index, 1] += 0.001
    msm.set(edited, element='atom', coordinates=puw.quantity(xyz, 'angstrom'))
    receptor = bmt.prepare_receptor(
        source if index is None else edited,
        selection=BASE,
        fixed_waters=[0, 12],
        state_id='two',
        **OPTIONS,
    )
    ligand = bmt.prepare_ligand(
        edited if index is None else source, selection=BASE, **OPTIONS
    )
    changed = bmt.dock(
        bmt.DockingProblem(
            receptor=receptor, partner=ligand, search_domain=two.problem.search_domain
        ),
        bmt.VinaProtocol.from_dict(two.protocol_info),
    )
    assert bmt.audit_result(changed.to_dict())['status'] == 'consistent'
    with pytest.raises(ArgumentError, match=reason):
        bmt.compare_fixed_water_docking(reopen(one), reopen(changed))


def test_recovery_across_registered_fixed_water_slots(searches, monkeypatch):
    import sys

    monkeypatch.setitem(sys.modules, 'vina', None)
    dry, wet = searches[:2]
    reference = dry.top_pose.coordinates[[1, 0], :]
    failure = bmt.DockingOutcome(
        4, error=dict(type='RuntimeError', message='failed search', code=None)
    )
    pairs = {
        125: dict(dry=bmt.DockingResult([]), water=failure),
        123: dict(dry=bmt.DockingOutcome(0, result=reopen(dry)), water=reopen(wet)),
        124: dict(dry=None, water=None),
    }
    result = bmt.compare_water_recovery(
        pairs,
        reference,
        pose_atom_indices=[1, 0],
        water_method='fixed',
        rmsd_cutoff='0.01 pm',
    )
    assert result == json.loads(json.dumps(result, allow_nan=False))
    counts = result['counts']
    assert counts['paired'] == 1 and counts['unpaired'] == 2
    assert counts['dry']['status'] == dict(evaluated=1, unavailable=1, empty=1)
    assert counts['water']['status'] == dict(evaluated=1, unavailable=1, failed=1)
    assert result['water_oxygen_indices']['added'] == [12]
    assert counts['first']['dry_only'] == counts['best']['dry_only'] == 1
    good, missing, failed = result['seeds']
    assert good['dry']['first']['rmsd'] == pytest.approx(0)
    assert missing['seed'] == 124 and not missing['paired']
    assert failed['water']['error'] == failure.error


def test_recovery_requires_one_matched_intervention(searches):
    dry, wet, two, _, other = searches
    target = dry.top_pose.coordinates[[0], :]

    def compare(left=dry, right=wet, **opts):
        kwargs = dict(
            pose_atom_indices=[0], rmsd_cutoff='2 angstrom', water_method='fixed'
        )
        return bmt.compare_water_recovery(
            {123: dict(dry=left, water=right)}, target, **(kwargs | opts)
        )

    for a, b in [(wet, two), (wet, dry), (dry, dry), (dry, other)]:
        with pytest.raises(ArgumentError):
            compare(a, b)
    for options in [
        dict(water_method='other'),
        dict(water_method='predicted'),
        dict(water_method='hydrated'),
        dict(probe_options={}),
        dict(pose_atom_indices=[999]),
        dict(pose_atom_indices=[0, 0]),
    ]:
        with pytest.raises(ArgumentError):
            compare(**options)
    with pytest.raises(ArgumentError):
        compare(
            right=bmt.DockingOutcome(
                1,
                protocol_info={'parameters': {'seed': 4}},
                error=dict(type='Exception', message='failed', code=None),
            )
        )


def test_recovery_counts_and_missing_reference(searches):
    target = searches[0].top_pose.coordinates[[0], :]
    kwargs = dict(water_method='fixed', pose_atom_indices=[0], rmsd_cutoff='2 angstrom')
    pair = dict(dry=None, water=None)
    report = bmt.compare_water_recovery({1: pair}, target, **kwargs)
    assert report['conditions'] is None and report['counts']['paired'] == 0
    assert not any(report['counts']['first'].values())
    for pairs in [
        {},
        {False: pair},
        {1: {}},
        {1: {**pair, 'extra': None}},
        {1: {'water': None}},
        {123: dict(dry='file', water=None)},
        {1: dict(dry=searches[0], water=None)},
    ]:
        with pytest.raises(ArgumentError):
            bmt.compare_water_recovery(pairs, target, **kwargs)
    for ref in (
        puw.quantity([[0, 0, 0]], 'ps'),
        [0, 0, 0],
        searches[0].top_pose.coordinates,
    ):
        with pytest.raises(ArgumentError):
            bmt.compare_water_recovery({1: pair}, ref, **kwargs)
