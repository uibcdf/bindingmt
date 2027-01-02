"""Water-probe search populations, atom axes, geometry and evidence."""

import json
import sys

import molsysmt as msm
import numpy as np
import pytest
import pyunitwizard as puw
from molsysmt.native import Structures
from pyunitwizard.record import QuantityRecord

import bindingmt as bmt
from bindingmt._private.smonitor import ArgumentError
from bmt_test_support.ligand_stage_fixtures import CHARGE, HYDROGEN, methanol_source


def reopen(result):
    return bmt.DockingResult.from_dict(json.loads(json.dumps(result.to_dict())))


def read(report, name):
    return QuantityRecord.from_dict(report[name]).to_quantity(
        field='bindingmt.water_probe.' + name, unit='angstrom'
    )


@pytest.fixture(scope='module')
def searches():
    def prepare(graph):
        modeled = msm.build.add_missing_hydrogens(
            graph, **HYDROGEN, return_report=True
        )['molecular_system']
        ids = [str(i + 1) for i in range(msm.get(modeled, n_atoms=True))]
        msm.set(modeled, element='atom', atom_id=ids)
        return modeled

    native = msm.convert(
        msm.convert('smiles:O', to_form='rdkit.Mol'), to_form='molsysmt.MolSys'
    )
    origin = Structures(coordinates=puw.quantity([[[0, 0, 0]]], 'angstrom'))
    water = prepare(msm.convert([native, origin], to_form='molsysmt.MolSys'))
    (site,) = msm.physchem.get_water_sites(water)['water_atom_indices']
    assert site.tolist() == [0, 1, 2]
    source = prepare(methanol_source())
    options = dict(
        selection='all',
        charge_options=CHARGE,
        typing_options=dict(typing_scheme='autodock4', method='chemical_environment'),
    )
    probe = bmt.prepare_ligand(water, state_id='probe', **options)
    receptor = bmt.prepare_receptor(source, state_id='rigid', **options)

    def run(seed, rec=receptor, lig=probe):
        box = bmt.BoxRegion(
            puw.quantity([0, 0, 0], 'angstrom'), puw.quantity([10, 10, 10], 'angstrom')
        )
        return bmt.dock(
            bmt.DockingProblem(receptor=rec, partner=lig, search_domain=box),
            bmt.VinaProtocol(
                seed=seed,
                cpu=1,
                exhaustiveness=1,
                n_poses=5,
                capture_backend_inputs=True,
            ),
        )

    changed = bmt.prepare_receptor(water, state_id='rigid', **options)
    other = bmt.prepare_ligand(source, state_id='probe', **options)
    return run(11), run(12), run(12, rec=changed), run(12, lig=other)


def test_reopen_offline_and_group_all_positions(searches, monkeypatch):
    monkeypatch.setitem(sys.modules, 'vina', None)
    a, b = searches[:2]
    before = a.to_dict()
    result = bmt.summarize_water_probes([reopen(b), reopen(a)])
    assert (
        result
        == bmt.summarize_water_probes((a, b))
        == json.loads(json.dumps(result, allow_nan=False))
    )
    assert result['seeds'] == [11, 12] and result['poses_per_search'] == [
        len(a),
        len(b),
    ]
    conditions = result['conditions']
    assert 'seed' not in conditions['protocol']['parameters']
    assert (
        conditions['receptor_sha256']
        == before['provenance']['backend_artifacts']['receptor']['sha256']
    )
    expected = {(r.provenance['seed'], pose.pose_id) for r in (a, b) for pose in r}
    keys = [
        (item['seed'], item['pose_id'])
        for site in result['sites']
        for item in site['members']
    ]
    assert len(keys) == len(set(keys)) and set(keys) == expected
    assert all(s['site_index'] == i for i, s in enumerate(result['sites']))
    assert all(
        s['box_position'] in {'inside', 'boundary', 'outside'} for s in result['sites']
    )
    assert read(result, 'centers').shape == (len(result['sites']), 3)
    result['conditions']['protocol'].clear()
    assert a.to_dict() == before


def test_singleton_second_pass_and_units(searches):
    a, b = searches[:2]
    with puw.context(standard_units=['pm', 'fs']):
        result = bmt.summarize_water_probes(
            [reopen(b), reopen(a)],
            overlap_cutoff='2 nm',
            site_cutoff=puw.quantity(2000, 'pm'),
        )
    assert result['n_overlap_clusters'] == len(result['sites']) == 1
    site = result['sites'][0]
    assert site['seeds'] == [11, 12] and site['n_seeds'] == 2
    assert site['n_poses'] == len(a) + len(b) > 2
    np.testing.assert_allclose(
        puw.get_value(read(result, 'cutoffs'), to_unit='angstrom'), [20, 20]
    )
    oxygen = [
        puw.get_value(pose.coordinates, to_unit='angstrom')[0]
        for r in (a, b)
        for pose in r
    ]
    np.testing.assert_allclose(
        puw.get_value(read(result, 'centers'), to_unit='angstrom')[0],
        np.mean(oxygen, axis=0),
    )


def test_equal_weight_for_first_centers():
    from bindingmt.water_probes import _group

    points = puw.quantity([[[0.0, 0, 0], [0.2, 0, 0], [1.5, 0, 0]]], 'angstrom')
    first, members = _group(points, '0.5 angstrom', [[1], [2], [3]])
    centers, sites = _group(first, '1.6 angstrom', members)
    assert members == [[1, 2], [3]] and sites == [[1, 2, 3]]
    np.testing.assert_allclose(
        puw.get_value(centers, to_unit='angstrom'), [[[0.8, 0, 0]]]
    )


@pytest.mark.parametrize('unit', ['nm', 'pm'])
def test_submitted_box_faces_after_unit_conversion(unit):
    from bindingmt.water_probes import _box_position

    box = dict(
        center=[83.64, 69.684, -10.124],
        size=[15.0, 15.0, 15.0],
        unit='angstrom',
        rounding_decimals=6,
    )
    for x, z, expected in [
        (87.73666666666665, -17.624000000000002, 'boundary'),
        (91.14000000000001, -7.874666666666666, 'boundary'),
        (76.14, -7.405, 'boundary'),
        (76.139999, -7.405, 'outside'),
        (76.140001, -7.405, 'inside'),
    ]:
        pt = puw.convert(puw.quantity([x, 70.0, z], 'angstrom'), to_unit=unit)
        assert _box_position(pt, box) == expected
    box['rounding_decimals'] = 2
    with pytest.raises(ArgumentError, match='submission precision'):
        _box_position(pt, box)


def test_mixed_runs_are_rejected(searches):
    a, b, changed, other = searches
    for pair, pattern in [
        ([a, reopen(a)], 'distinct seeds'),
        ([a, changed], 'Keep the receptor'),
        ([a, other], 'one prepared rigid'),
        ([a, b.rank_by('vina')], 'backend order'),
        ([a], 'two or more'),
        ([a, b.to_dict()], 'DockingResult'),
        ([a] * 465, 'clustering budget'),
    ]:
        with pytest.raises(ArgumentError, match=pattern):
            bmt.summarize_water_probes(pair)


@pytest.mark.parametrize(
    'field,value',
    [
        ('overlap_cutoff', -1),
        ('overlap_cutoff', '-0.1 nm'),
        ('overlap_cutoff', 0.5),
        ('site_cutoff', '1 ps'),
        ('site_cutoff', '0.1 angstrom'),
        ('site_cutoff', puw.quantity([1, 2], 'nm')),
        ('site_cutoff', puw.quantity(float('inf'), 'nm')),
    ],
)
def test_require_ordered_physical_lengths(searches, field, value):
    with pytest.raises(ArgumentError, match=field):
        bmt.summarize_water_probes(searches[:2], **{field: value})


@pytest.mark.parametrize(
    'change,reason',
    [
        ('missing', 'capture_backend_inputs'),
        ('bytes', 'capture_backend_inputs'),
        ('order', 'ligand order'),
        ('charge', 'neutral'),
        ('keys', 'neutral'),
        ('cpu', 'Keep the receptor'),
        ('box', 'Vina settings'),
        ('grid', 'Vina settings'),
        ('types', 'readback'),
        ('poses', 'pose count'),
        ('copied', 'readback'),
        ('model_order', 'readback'),
        ('atom_map', 'readback'),
        ('export', 'readback'),
        ('payload', 'readback'),
        ('trim', 'probe evidence'),
        ('labels', 'verified probe atom order'),
        ('energy', 'original rank'),
    ],
)
def test_require_consistent_evidence_for_all_poses(searches, change, reason):
    b = reopen(max(searches[:2], key=len))
    assert len(b) > 1
    a = next(r for r in searches[:2] if r.provenance['seed'] != b.provenance['seed'])
    p = b.provenance
    ligand = b.problem_info['partner']['value']
    read = p['backend_output']['pose_reading']['report']
    engine = p['backend_output']['engine_info']
    if change == 'missing':
        del p['backend_artifacts']['receptor']['content_base64']
    elif change == 'bytes':
        p['backend_artifacts']['partner']['content_base64'] = 'YQ=='
    elif change == 'order':
        b.top_pose.metadata['prepared_atom_indices'].reverse()
    elif change == 'charge':
        ligand['charges'][0] += 0.0001
    elif change == 'keys':
        b.top_pose.metadata['source_atom_keys'][0]['element'] = 'N'
    elif change == 'cpu':
        for protocol in [p['protocol'], b.protocol_info]:
            protocol['parameters']['cpu'] = 2
    elif change == 'box':
        engine['box_center'][1] += 0.1
    elif change == 'grid':
        engine['box_spacing'] = 0.5
    elif change == 'types':
        read['atom_ff_type'][0] = 'C'
    elif change == 'poses':
        read['n_input_structures'] -= 1
    elif change == 'copied':
        read['source_coordinates_reused'] = True
    elif change == 'model_order':
        read['input_structure_indices'].reverse()
    elif change == 'atom_map':
        read['pdbqt_to_output_atom_indices'].reverse()
    elif change == 'export':
        read['export_map']['output_to_source_atom_indices'].reverse()
    elif change == 'payload':
        read['export_map']['payload_sha256'] = '0' * 64
    elif change == 'trim':
        del read['n_output_atoms']
    elif change == 'labels':
        b[-1].metadata['source_atom_keys'][0]['atom_id'] = '7'
    elif change == 'energy':
        p['backend_output']['energies'][-1][0] += 1
    with pytest.raises(ArgumentError, match=reason):
        bmt.summarize_water_probes([a, b])


def test_select_probe_site_preserves_entire_member(searches, monkeypatch):
    monkeypatch.setitem(sys.modules, 'vina', None)
    a, b = searches[:2]
    options = dict(site_cutoff='24 angstrom')
    expected = bmt.select_water_probe_site([a, b], **options)
    assert expected == json.loads(json.dumps(expected, allow_nan=False))
    assert expected == bmt.select_water_probe_site([reopen(b), reopen(a)], **options)
    selected = expected['selected']
    assert selected['seed'] == 11 and selected['rank'] == 1 and selected['n_seeds'] == 2
    assert selected['pose_id'] == a.top_pose.pose_id
    coords = read(selected, 'coordinates')
    np.testing.assert_allclose(
        puw.get_value(coords, to_unit='angstrom'),
        puw.get_value(
            a.top_pose.coordinates[selected['pose_atom_indices'], :], to_unit='angstrom'
        ),
    )
    assert len(selected['pose_atom_indices']) == 3
    with puw.context(standard_units=['pm', 'fs']):
        actual = bmt.select_water_probe_site([a, b], site_cutoff='2.4 nm')
        assert actual['selected']['pose_id'] == selected['pose_id']
        absent = bmt.select_water_probe_site([a, b], min_seeds=3, **options)
    assert absent['status'] == 'abstained' and absent['selected'] is None
    assert all(not site['eligible_members'] for site in absent['sites'])


def test_probe_selection_checks_support_and_evidence(searches):
    a, b, c = searches[:3]
    for minimum in (0, 1, 2.0, True):
        with pytest.raises(ArgumentError):
            bmt.select_water_probe_site([a, b], min_seeds=minimum)
    for other in (a, c):
        with pytest.raises(ArgumentError):
            bmt.select_water_probe_site([a, other])


def test_record_selected_probe(searches, monkeypatch, tmp_path):
    rec = pytest.importorskip('recorda')
    monkeypatch.setenv('RECORDA_JOURNAL_DIR', str(tmp_path / 'owner'))
    options = dict(probe_results=searches[:2], min_seeds=3)
    native = bmt.select_water_probe_site(**options)
    assert not (tmp_path / 'owner').exists()
    actual, view = bmt.select_water_probe_site(**options, return_recorda=True)
    assert (
        native == actual
        and rec.inspect_operation(view.journal_path, view.operation_id) == view
    )
    root = view.operations[0]
    assert root['name'] == 'bindingmt.select_water_probe_site'
    assert root['outputs']['decision']['status'] == 'abstained'
    assert 'coordinates' not in json.dumps(root['outputs'])
    grouped = [
        op for op in view.operations if op['name'] == 'bindingmt.summarize_water_probes'
    ]
    assert len(grouped) == 1
    assert grouped[0]['parent_id'] == root['id']
    assert grouped[0]['outputs']['decision']['return_counts'] == [
        len(result) for result in searches[:2]
    ]


def test_restricted_region_counts_only_interior_seed_support(searches, monkeypatch):
    from bindingmt import water_probes

    results = [reopen(run) for run in searches[:2]]
    summary = bmt.summarize_water_probes(results, site_cutoff='24 angstrom')
    (site,) = summary['sites']
    assert site['n_seeds'] == 2
    # Isolate the selection decision from clustering. The second seed
    # touches the region face while increasing the full cluster count.
    summary['centers'] = water_probes._lengths(
        puw.quantity([[0, 0, 0]], 'angstrom'), 'centers'
    )
    for run, x in zip(results, [0.1, 1], strict=True):
        for pose in run:
            pose.coordinates[:] = puw.quantity([[x, 0, 0]] * 3, 'angstrom')
    monkeypatch.setattr(water_probes, '_summarize', lambda *a: summary)
    with puw.context(standard_units=['pm', 'fs']):
        box = bmt.BoxRegion(
            puw.quantity([0, 0, 0], 'pm'), puw.quantity([200] * 3, 'pm')
        )
        report = bmt.select_water_probe_site(results, selection_region=box)
    assert report['status'] == 'abstained'
    assert report['sites'][0]['in_region_seeds'] == [11]
    assert report['sites'][0]['eligible_members'] == 0
    assert bmt.select_water_probe_site(results)['status'] == 'selected'
    box = bmt.BoxRegion(puw.quantity([0, 0, 0], 'nm'), puw.quantity([0.3] * 3, 'nm'))
    recovered = bmt.select_water_probe_site(results, selection_region=box)
    assert recovered['sites'][0]['in_region_seeds'] == [11, 12]
    assert recovered['selected']['n_seeds'] == 2


def test_region_must_fit_validated_probe_box(searches):
    center = puw.quantity([0, 0, 0], 'angstrom')
    outside = bmt.BoxRegion(center, puw.quantity([11, 8, 8], 'angstrom'))
    for region in (outside, outside.to_dict()):
        with pytest.raises(ArgumentError, match='selection_region'):
            bmt.select_water_probe_site(searches[:2], selection_region=region)
