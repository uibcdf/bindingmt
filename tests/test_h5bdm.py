"""File transport, independent receiving and failure controls for H5BDM 0.1."""

import gzip
import json
import shutil
import subprocess
import sys
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch

import h5py
import numpy as np
import pytest

import bindingmt as bmt
import bmt_test_support
from bindingmt._private.smonitor import ArgumentError, ViewerStateError

ROOT = Path(__file__).resolve().parents[1]
SUPPORT = Path(bmt_test_support.__file__).parent
DATA = SUPPORT / 'h5bdm_0_1'
if not DATA.is_dir():
    DATA = ROOT / 'devguide/validation/data/h5bdm_0_1'
SOURCE = SUPPORT / 'site_interface/source.h5msm'
if not SOURCE.is_file():
    SOURCE = ROOT / 'examples/site_interface/source.h5msm'
SITE_ROLES = ('site', 'region', 'contacts', 'burial', 'footprint')


@pytest.fixture
def inputs(tmp_path):
    expected = json.loads((DATA / 'fixture.json').read_text())
    native = tmp_path / 'inputs'
    native.mkdir()
    files = {}
    for role, entry in expected['files'].items():
        raw = gzip.decompress((DATA / entry['file']).read_bytes())
        assert sha256(raw).hexdigest() == entry['sha256']
        files[role] = native / Path(entry['file']).stem
        files[role].write_bytes(raw)
    files['source'] = native / 'source.h5msm'
    shutil.copyfile(SOURCE, files['source'])
    assert (
        sha256(files['source'].read_bytes()).hexdigest()
        == expected['site_interface']['source_sha256']
    )
    return native, files, expected


def write_docking(inputs, destination, **overrides):
    _, files, expected = inputs
    options = {
        'result_json': files['docking_result'],
        'complex_h5msm': files['complex'],
        'ligand_atom_indices': expected['docking']['ligand_atom_indices'],
        'pose_bindings': expected['docking']['poses'],
    }
    return bmt.h5bdm.write_docking(destination, **(options | overrides))


def write_site(inputs, destination, **overrides):
    _, files, expected = inputs
    settings = {
        'source_h5msm': files['source'],
        'records': {role: files[role] for role in SITE_ROLES},
        'structure_index': expected['site_interface']['structure_index'],
        'chemical_state_index': expected['site_interface']['chemical_state_index'],
        'experimental': True,
    }
    return bmt.h5bdm.write_site_interface(destination, **(settings | overrides))


@pytest.fixture
def reordered_complex(inputs):
    import molsysmt as msm

    _, files, expected = inputs
    result = bmt.DockingResult.from_dict(
        json.loads(files['docking_result'].read_bytes())
    )
    original = msm.h5msm.read(str(files['complex']))
    carrier = msm.extract(original, structure_indices=[1, 0])
    return result, carrier, expected['docking']['ligand_atom_indices']


def test_view_saved_docking_requests_one_explorer_from_studio(inputs, tmp_path):
    msv = pytest.importorskip('molsysviewer')
    archive = write_docking(inputs, tmp_path / 'saved.h5bdm')
    with msv.new_view() as view:
        view.set_workspace('core')
        with (
            patch.object(view, 'set_panel_mode', wraps=view.set_panel_mode) as mode,
            patch.object(view, 'set_workspace', wraps=view.set_workspace) as workspace,
            patch.object(
                view, 'set_workspace_panel', wraps=view.set_workspace_panel
            ) as panel,
        ):
            assert bmt.view(archive, view=view) is view
        panel.assert_called_once_with('explorer', workspace='bindingmt')
        workspace.assert_not_called()
        mode.assert_not_called()


def test_view_saved_docking_uses_the_verified_carrier_mapping(
    reordered_complex, tmp_path
):
    pytest.importorskip('molsysviewer')
    import molsysmt as msm
    import pyunitwizard as puw

    from molsysviewer_bindingmt import set_active_pose

    result, carrier, atoms = reordered_complex
    archive = bmt.h5bdm.write_docking_result(
        tmp_path / 'full.h5bdm',
        result,
        carrier,
        pose_to_structure={0: 1, 1: 0},
        ligand_atom_indices=atoms,
    )
    view = bmt.view(str(archive))
    panel = view.addons.resolve_panel_widget('bindingmt', 'explorer')
    try:
        panel.on_mount(view)
        assert view.player.index == 1 and panel.state['explorer']['active_index'] == 0
        assert not panel.state['explorer']['reference_available']
        assert view.regions.get('bindingmt:docked-ligand') is not None
        panel.handle_action(view, 'set_pose', {'index': 1})
        assert view.player.index == 0 and panel.state['explorer']['active_index'] == 1
        row = panel.state['explorer']['poses'][1]
        assert (row['pose_id'], row['rank']) == (result[1].pose_id, result[1].rank)
        assert {score['name']: score['value'] for score in row['scores']} == result[
            1
        ].scores
        a = msm.get(view.molsys, selection=atoms, structure_indices=0, coordinates=True)
        b = msm.get(carrier, selection=atoms, structure_indices=0, coordinates=True)
        np.testing.assert_array_equal(
            puw.get_value(a, to_unit='nm'), puw.get_value(b, to_unit='nm')
        )
        view.player.go_to_structure(1)
        assert panel.state['explorer']['active_index'] == 0

        partial = bmt.h5bdm.write_docking_result(
            tmp_path / 'partial.h5bdm',
            result,
            carrier,
            pose_to_structure={1: 0},
            ligand_atom_indices=atoms,
        )
        study = bmt.h5bdm.write_docking_study(
            tmp_path / 'study.h5bdm',
            snapshots={'full': archive, 'partial': partial},
        )
        with pytest.raises(ArgumentError, match='Select a docking entry by name'):
            bmt.view(study, view=view)
        with pytest.raises(ViewerStateError, match='pose position 1'):
            bmt.view(study, view=view, entry='partial', pose_rank=1)
        reference = msm.extract(carrier, selection=atoms, structure_indices=[0])
        assert bmt.view(study, view=view, entry='partial', reference=reference) is view
        state = panel.state['explorer']
        assert view.player.index == 0 and state['active_index'] == 1
        assert state['reference_available']
        assert [row['geometry_available'] for row in state['poses']] == [False, True]
        view.player.go_to_structure(1)
        assert panel.state['explorer']['active_index'] is None
        with pytest.raises(ViewerStateError, match='pose position 1'):
            set_active_pose(view, 1)
        view.load(carrier, label='caller', mode='replace')
        panel.handle_action(view, 'refresh', {})
        assert panel.state['explorer']['active_index'] is None
        with pytest.raises(ViewerStateError, match='pose position 2'):
            set_active_pose(view, 2)
        assert bmt.view(study, view=view, entry='full') is view
        assert view.player.index == 1 and panel.state['explorer']['active_index'] == 0
        assert not panel.state['explorer']['reference_available']
    finally:
        panel.close()
        view.close()


@pytest.mark.parametrize('covered', [[0, 1], [1]])
def test_write_docking_result_uses_explicit_structure_positions(
    reordered_complex, tmp_path, covered
):
    import molsysmt as msm

    result, system, atoms = reordered_complex
    original = result.to_dict()
    original_structures = list(msm.get(system, structure_id=True))
    mapping = {np.int64(i): np.int64(1 - i) for i in reversed(covered)}
    archive = bmt.h5bdm.write_docking_result(
        tmp_path / 'mapped.h5bdm',
        result,
        system,
        pose_to_structure=mapping,
        ligand_atom_indices=atoms,
    )
    assert archive == tmp_path / 'mapped.h5bdm'
    assert result.to_dict() == original
    assert list(msm.get(system, structure_id=True)) == original_structures
    with h5py.File(archive, 'r') as stored:
        assert stored.attrs['version'] == '0.1'
    with bmt.h5bdm.read(archive) as study:
        assert study.format_version == '0.1'
        expected_profile = 'docking' if len(covered) == 2 else 'docking_partial'
        assert study.profile == expected_profile
        assert study.read_docking_result().to_dict() == original
        rows = study.verify_pose_bindings()
        assert [row['pose_index'] for row in rows] == covered
        assert [row['structure_index'] for row in rows] == [1 - i for i in covered]
        assert [row['chemical_state_index'] for row in rows] == [0] * len(covered)
        assert [row['atom_indices'] for row in rows] == [atoms] * len(covered)
        if len(covered) == 1:
            with pytest.raises(
                ArgumentError, match='Pose position 0 has no saved structure'
            ):
                study.verify_pose_binding(0)
        else:
            observed = study.verify_pose_bindings([1, 0, 1])
            assert [row['structure_index'] for row in observed] == [0, 1, 0]
        carrier = study.read_molecular_system()
        assert list(msm.get(carrier, structure_id=True)) == ['pose_2', 'pose_1']
    assert not list(tmp_path.glob('.bindingmt-h5bdm-*'))


def test_write_docking_result_accepts_verified_native_order(
    reordered_complex, tmp_path
):
    result, system, atoms = reordered_complex
    for pose in result:
        pose.metadata['pose_atom_order'] = 'verified_native_order'

    archive = bmt.h5bdm.write_docking_result(
        tmp_path / 'native-order.h5bdm',
        result,
        system,
        pose_to_structure={0: 1, 1: 0},
        ligand_atom_indices=atoms,
    )

    with bmt.h5bdm.read(archive) as study:
        assert study.read_docking_result()[0].metadata['pose_atom_order'] == (
            'verified_native_order'
        )
        assert [row['structure_index'] for row in study.verify_pose_bindings()] == [
            1,
            0,
        ]


@pytest.mark.parametrize(
    'mapping,reason',
    [
        ({}, 'Map at least one existing'),
        ({True: 0}, 'Map at least one existing'),
        ({0: False}, 'Map at least one existing'),
        ({2: 0}, 'Map at least one existing'),
        ({0: 2}, 'Use distinct structure positions'),
        ({0: 1, 1: 1}, 'Use distinct structure positions'),
        ({0: 0, 1: 1}, 'Mapped ligand coordinates differ'),
    ],
)
def test_write_docking_result_refuses_incorrect_mappings(
    reordered_complex, tmp_path, mapping, reason
):
    result, system, atoms = reordered_complex
    archive = tmp_path / 'wrong.h5bdm'
    with pytest.raises(ArgumentError, match=reason):
        bmt.h5bdm.write_docking_result(
            archive,
            result,
            system,
            pose_to_structure=mapping,
            ligand_atom_indices=atoms,
        )
    assert not archive.exists()
    assert not list(tmp_path.glob('.bindingmt-h5bdm-*'))


@pytest.fixture
def analysed_pose(inputs):
    import molsysmt as msm

    _, files, expected = inputs
    row = expected['docking']['poses'][1]
    result = json.loads(files['docking_result'].read_bytes())
    source = msm.h5msm.read(str(files['complex']))
    carrier = msm.extract(source, structure_indices=[row['structure_index']])
    carrier.interactions = {
        name: msm.Interactions.from_records(
            [],
            n_atoms=6,
            n_structures=1,
            evaluated_structure_indices=coverage,
            method='H5BDM authoring control',
        )
        for name, coverage in (('evaluated_empty', [0]), ('unevaluated', []))
    }
    return result, carrier, row


def associate(result, carrier, row, *, singleton=False):
    result = bmt.DockingResult.from_dict(result)
    position = row['pose_index']
    pose = result[position]
    if singleton:
        result = bmt.DockingResult(
            [pose],
            problem_info=result.problem_info,
            protocol_info=result.protocol_info,
            provenance=result.provenance,
        )
        position = 0
    return bmt.bind_interactions(
        result,
        carrier,
        pose_index=position,
        pose_atom_indices=row['atom_indices'],
        partner_state_id=pose.partner_state_id,
        receptor_state_id=pose.receptor_state_id,
        assume_aligned=True,
    )


@pytest.mark.parametrize('singleton', [True, False])
def test_write_pose_interactions_keeps_result_binding_and_native_analyses(
    analysed_pose, tmp_path, singleton
):
    binding = associate(*analysed_pose, singleton=singleton)
    association = binding.association
    original_result = binding.result.to_dict()
    archive = bmt.h5bdm.write_pose_interactions(tmp_path / 'bound.h5bdm', binding)
    with bmt.h5bdm.read(archive) as study:
        assert study.profile == ('docking' if singleton else 'docking_partial')
        assert study.read_docking_result().to_dict() == original_result
        (checked,) = study.verify_pose_bindings()
        assert checked['pose_index'] == (0 if singleton else 1)
        assert checked['pose_id'] == 'pose_2'
        assert checked['structure_index'] == 0
        assert checked['chemical_state_index'] == 0
        assert checked['atom_indices'] == association['pose_atom_indices']
        metadata = study.extract_asset(
            'source_association', tmp_path / 'association.json'
        )
        assert json.loads(metadata.read_bytes()) == association
        restored = study.read_molecular_system()
    assert list(
        restored.interactions['evaluated_empty'].evaluated_structure_indices
    ) == [0]
    assert list(restored.interactions['unevaluated'].evaluated_structure_indices) == []
    assert binding.result.to_dict() == original_result
    assert binding.association == association
    assert not list(tmp_path.glob('.bindingmt-h5bdm-*'))


def test_view_reopens_saved_interactions_and_clears_owned_overlays(
    analysed_pose, inputs, tmp_path
):
    pytest.importorskip('molsysviewer')
    import molsysmt as msm

    from molsysviewer_bindingmt import ensure_runtime

    binding = associate(*analysed_pose)
    archived = bmt.h5bdm.write_pose_interactions(tmp_path / 'bound.h5bdm', binding)
    ordinary = write_docking(inputs, tmp_path / 'ordinary.h5bdm')
    study = bmt.h5bdm.write_docking_study(
        tmp_path / 'study.h5bdm', snapshots={'ordinary': ordinary, 'analysed': archived}
    )
    archived.unlink()
    view = bmt.view(study, entry='analysed')
    panel = view.addons.resolve_panel_widget('bindingmt', 'explorer')
    try:
        panel.on_mount(view)
        runtime = ensure_runtime(view)
        layers = tuple(runtime.interaction_layers)
        assert len(layers) == 2
        assert runtime.interaction_binding.association == binding.association
        assert runtime.result.to_dict() == binding.result.to_dict()
        state = panel.state['explorer']
        assert view.player.index == 0 and state['active_index'] == 1
        assert [row['geometry_available'] for row in state['poses']] == [False, True]
        assert {
            row['name']: (row['evaluated'], row['n_occurrences'])
            for row in state['interaction_analyses']
        } == {'evaluated_empty': (True, 0), 'unevaluated': (False, 0)}
        assert bmt.view(study, entry='ordinary', view=view) is view
        assert runtime.interaction_binding is None and not runtime.interaction_layers
        assert all(view.interactions.get(layer.tag) is None for layer in layers)
        assert not panel.state['explorer'].get('interaction_analyses')
        reference = msm.extract(
            binding.to_molecular_system(),
            selection=binding.association['pose_atom_indices'],
        )
        assert bmt.view(study, entry='analysed', view=view, reference=reference) is view
        assert runtime.interaction_binding is None
        assert panel.state['explorer']['reference_available']
        assert not view.interactions.analyses()
        assert len(binding.analysis_names) == 2
    finally:
        panel.close()
        view.close()


def test_view_refuses_a_saved_association_that_disagrees_with_the_binding(
    analysed_pose, tmp_path
):
    pytest.importorskip('molsysviewer')
    from molsysviewer_bindingmt import ensure_runtime

    binding = associate(*analysed_pose)
    original = bmt.h5bdm.write_pose_interactions(tmp_path / 'original.h5bdm', binding)
    with bmt.h5bdm.read(original) as study:
        result = study.extract_asset('docking_result', tmp_path / 'result.json')
        carrier = study.extract_asset('complex', tmp_path / 'complex.h5msm')
        bindings = study.manifest['bindings']
    changed = tmp_path / 'association.json'
    changed.write_text(json.dumps(binding.association | {'pose_index': 0}))
    invalid = bmt.h5bdm.write_docking(
        tmp_path / 'invalid.h5bdm',
        result_json=result,
        complex_h5msm=carrier,
        pose_bindings=bindings['poses'],
        ligand_atom_indices=bindings['ligand_atom_indices'],
        pose_coverage='partial',
        assets={'source_association': bmt.h5bdm.Asset(changed, 'pose_association')},
    )
    view = bmt.view(original)
    try:
        runtime = ensure_runtime(view)
        system, layers = view.molsys, tuple(runtime.interaction_layers)
        with pytest.raises(ArgumentError, match='association disagrees'):
            bmt.view(invalid, view=view)
        assert view.molsys is system and tuple(runtime.interaction_layers) == layers
        assert runtime.active_pose_index == 1
    finally:
        view.close()


def test_write_pose_interactions_keeps_exact_coordinate_admission(
    analysed_pose, tmp_path
):
    import pyunitwizard as puw

    result, carrier, row = analysed_pose
    coordinate = result['poses'][row['pose_index']]['coordinates']
    step = puw.get_value(puw.quantity(2e-14, 'nm'), to_unit=coordinate['unit'])
    coordinate['value'][0][0] += float(step)
    binding = associate(result, carrier, row)
    target = tmp_path / 'inexact.h5bdm'
    with pytest.raises(ArgumentError, match='Mapped ligand coordinates differ'):
        bmt.h5bdm.write_pose_interactions(target, binding)
    assert not target.exists()
    assert not list(tmp_path.glob('.bindingmt-h5bdm-*'))


def test_write_pose_interactions_cleans_partial_provider_write(
    analysed_pose, tmp_path, monkeypatch
):
    import molsysmt as msm

    binding = associate(*analysed_pose)
    writes = []

    def write_failure(system, path, *, format_version):
        assert format_version == '1.0'
        writes.append(Path(path))
        writes[-1].write_bytes(b'partial molecular file')
        raise OSError('Provider stopped after a partial write')

    monkeypatch.setattr(msm.h5msm, 'write', write_failure)
    target = tmp_path / 'study.h5bdm'
    target.write_bytes(b'keep existing output')
    with pytest.raises(FileExistsError):
        bmt.h5bdm.write_pose_interactions(target, binding)
    assert not writes
    assert target.read_bytes() == b'keep existing output'
    target.unlink()

    with pytest.raises(OSError, match='Provider stopped'):
        bmt.h5bdm.write_pose_interactions(target, binding)
    assert len(writes) == 1
    assert not writes[0].exists()
    assert not target.exists()
    assert not list(tmp_path.glob('.bindingmt-h5bdm-*'))


def test_write_pose_interactions_refuses_unknown_state_before_provider_write(
    analysed_pose, tmp_path, monkeypatch
):
    import molsysmt as msm

    binding = associate(*analysed_pose)
    original_get = msm.get

    def get(source, **kwargs):
        if kwargs.get('structure_chemical_state_index'):
            return [None]
        return original_get(source, **kwargs)

    def forbidden(*args, **kwargs):
        raise AssertionError('Asked the provider to write an unknown chemical state.')

    monkeypatch.setattr(msm, 'get', get)
    monkeypatch.setattr(msm.h5msm, 'write', forbidden)
    target = tmp_path / 'unresolved.h5bdm'
    with pytest.raises(ArgumentError, match='needs a known chemical state'):
        bmt.h5bdm.write_pose_interactions(target, binding)
    assert not target.exists()
    assert not list(tmp_path.glob('.bindingmt-h5bdm-*'))


def test_partial_coverage_keeps_original_positions_and_result(
    inputs, tmp_path, monkeypatch
):
    _, files, expected = inputs
    bound = expected['docking']['poses'][1]
    archive = write_docking(
        inputs,
        tmp_path / 'partial.h5bdm',
        pose_coverage='partial',
        pose_bindings=[bound],
    )
    with bmt.h5bdm.read(archive) as study:
        assert study.profile == 'docking_partial'
        assert study.format_version == '0.1'
        bindings = study.manifest['bindings']
        assert bindings['result_pose_count'] == 2
        assert bindings['poses'] == [bound]
        result = study.read_docking_result()
        raw = files['docking_result'].read_bytes()
        assert (
            result.to_dict() == bmt.DockingResult.from_dict(json.loads(raw)).to_dict()
        )
        assert (
            study.extract_asset(
                'docking_result', tmp_path / 'recovered.json'
            ).read_bytes()
            == raw
        )
        assert [row['pose_index'] for row in study.verify_pose_bindings()] == [1]
        assert [row['pose_index'] for row in study.verify_pose_bindings([1, 1])] == [
            1,
            1,
        ]
        checked = study.verify_pose_binding(1)
        assert checked['pose_id'] == 'pose_2'
        assert checked['structure_index'] == bound['structure_index']
        assert checked['verified_scope'] == 'ligand'

        def forbidden(*args, **kwargs):
            raise AssertionError(
                'An unavailable pose should be refused before native reading.'
            )

        monkeypatch.setattr(study, 'read_molecular_system', forbidden)
        with pytest.raises(
            ArgumentError, match='Pose position 0 has no saved structure'
        ):
            study.verify_pose_bindings([1, 0])
        with pytest.raises(ArgumentError, match='existing zero-based pose positions'):
            study.verify_pose_binding(2)
        assert result[0].scores['vina'] == -0.332


@pytest.mark.parametrize(
    'case,reason',
    [
        ('empty', 'at least one pose binding'),
        ('all', 'fewer bindings than the original pose count'),
        ('out_of_range', 'Bind each pose in result order'),
        ('wrong_id', 'Match the original pose count, positions, IDs'),
        ('unknown_coverage', 'Choose .* pose coverage'),
    ],
)
def test_writer_refuses_invalid_partial_binding_declarations(
    inputs, tmp_path, case, reason
):
    _, _, expected = inputs
    rows = expected['docking']['poses']
    subset = [dict(rows[1])]
    coverage = 'partial'
    if case == 'empty':
        subset = []
    elif case == 'all':
        subset = rows
    elif case == 'out_of_range':
        subset[0]['pose_index'] = len(rows)
    elif case == 'wrong_id':
        subset[0]['pose_id'] = rows[0]['pose_id']
    elif case == 'unknown_coverage':
        coverage = 'unknown'
    path = tmp_path / 'invalid.h5bdm'
    with pytest.raises(ArgumentError, match=reason):
        write_docking(inputs, path, pose_coverage=coverage, pose_bindings=subset)
    assert not path.exists()
    assert not list(tmp_path.glob('.bindingmt-h5bdm-*'))


def test_partial_manifest_coverage_claim_is_checked_against_original_result(
    inputs, tmp_path
):
    _, _, expected = inputs
    archive = write_docking(
        inputs,
        tmp_path / 'partial.h5bdm',
        pose_coverage='partial',
        pose_bindings=[expected['docking']['poses'][1]],
    )
    with h5py.File(archive, 'r+') as stored:
        manifest = json.loads(stored['manifest'][:].tobytes())
        manifest['bindings']['result_pose_count'] = 3
        del stored['manifest']
        stored.create_dataset(
            'manifest', data=np.frombuffer(json.dumps(manifest).encode(), dtype='uint8')
        )
    with bmt.h5bdm.read(archive) as study:
        assert study.manifest['bindings']['result_pose_count'] == 3
        assert len(study.read_docking_result()) == 2
        with pytest.raises(ArgumentError, match='Match the original pose count'):
            study.verify_pose_bindings()


def test_named_docking_study_preserves_independent_bindings_and_bytes(
    inputs, reordered_complex, tmp_path
):
    native, _, expected = inputs
    result, system, atoms = reordered_complex
    submitted = native / 'submitted.pdbqt'
    submitted.write_bytes(b'Original submitted ligand bytes\n')
    ledger = native / 'outcomes.json'
    ledger.write_bytes(b'{"items": ["success", "refusal", "success"]}\n')
    digest = sha256(ledger.read_bytes()).hexdigest()
    snapshots = {
        'full-run': write_docking(
            inputs,
            native / 'full.h5bdm',
            assets={'submitted_ligand': bmt.h5bdm.Asset(submitted, 'pdbqt')},
        ),
        'partial-run': bmt.h5bdm.write_docking_result(
            native / 'partial.h5bdm',
            result,
            system,
            pose_to_structure={0: 1},
            ligand_atom_indices=atoms,
        ),
    }
    originals = {}
    for name, path in snapshots.items():
        with bmt.h5bdm.read(path) as study:
            assert study.entry_names == ()
            originals[name] = study.manifest
    archive = bmt.h5bdm.write_docking_study(
        tmp_path / 'study.h5bdm',
        snapshots=snapshots,
        assets={'outcome_ledger': bmt.h5bdm.Asset(ledger, 'outcome_ledger')},
        expected_sha256={'outcome_ledger': digest},
    )
    receiver = tmp_path / 'receiver'
    receiver.mkdir()
    relocated = archive.rename(receiver / archive.name)
    shutil.rmtree(native)

    with bmt.h5bdm.read(relocated) as study:
        assert (study.format_version, study.profile) == ('0.1', 'docking_study')
        assert study.entry_names == tuple(snapshots)
        with pytest.raises(ArgumentError, match='Select a docking entry by name'):
            study.read_docking_result()
        with pytest.raises(ArgumentError, match='Select a docking entry by name'):
            study.read_molecular_system()
        with pytest.raises(
            ArgumentError, match="Docking entry 'unknown' is unavailable"
        ):
            study.read_docking_result(entry='unknown')
        for name, frame in (
            ('full-run', expected['docking']['poses'][0]['structure_index']),
            ('partial-run', 1),
        ):
            assert study.read_docking_result(entry=name).to_dict() == result.to_dict()
            first = study.verify_pose_binding(0, entry=name)
            assert first['pose_id'] == 'pose_1'
            assert first['structure_index'] == frame
        assert len(study.verify_pose_bindings(entry='full-run')) == 2
        assert len(study.verify_pose_bindings(entry='partial-run')) == 1
        with pytest.raises(
            ArgumentError, match='Pose position 1 has no saved structure'
        ):
            study.verify_pose_binding(1, entry='partial-run')
        manifest = study.manifest
        for entry in manifest['bindings']['entries']:
            name = entry['name']
            original = originals[name]
            for field in ('profile', 'producer', 'bindings'):
                assert entry[field] == original[field]
            assert entry['assets'].keys() == original['assets'].keys()
            for role, asset in entry['assets'].items():
                assert manifest['assets'][asset] == original['assets'][role]
                payload = study.extract_asset(role, receiver / asset, entry=name)
                assert (
                    sha256(payload.read_bytes()).hexdigest()
                    == original['assets'][role]['sha256']
                )
        restored = study.extract_asset('outcome_ledger', receiver / ledger.name)
        assert sha256(restored.read_bytes()).hexdigest() == digest


def test_study_writer_refuses_incorrect_source_associations(inputs, tmp_path):
    original = write_docking(inputs, tmp_path / 'original.h5bdm')
    crossed = tmp_path / 'crossed.h5bdm'
    shutil.copyfile(original, crossed)
    with h5py.File(crossed, 'r+') as stored:
        manifest = json.loads(stored['manifest'][:].tobytes())
        first, second = manifest['bindings']['poses']
        first['structure_index'], second['structure_index'] = (
            second['structure_index'],
            first['structure_index'],
        )
        del stored['manifest']
        stored.create_dataset(
            'manifest', data=np.frombuffer(json.dumps(manifest).encode(), dtype='uint8')
        )
    target = tmp_path / 'study.h5bdm'
    with pytest.raises(ArgumentError, match='coordinates'):
        bmt.h5bdm.write_docking_study(
            target, snapshots={'correct': original, 'incorrect': crossed}
        )
    assert not target.exists()
    assert not list(tmp_path.glob('.bindingmt-h5bdm-*'))


def test_open_refuses_a_carrier_asset_shared_between_named_entries(inputs, tmp_path):
    snapshot = write_docking(inputs, tmp_path / 'original.h5bdm')
    archive = bmt.h5bdm.write_docking_study(
        tmp_path / 'study.h5bdm', snapshots={'first': snapshot, 'second': snapshot}
    )
    with h5py.File(archive, 'r+') as stored:
        manifest = json.loads(stored['manifest'][:].tobytes())
        first, second = manifest['bindings']['entries']
        second['assets']['complex'] = first['assets']['complex']
        del stored['manifest']
        stored.create_dataset(
            'manifest', data=np.frombuffer(json.dumps(manifest).encode(), dtype='uint8')
        )
    with pytest.raises(ArgumentError, match="Bind 'complex' in 'second' to its own"):
        bmt.h5bdm.read(archive)


def test_relocated_studies_have_independent_readers(inputs, tmp_path):
    native, files, expected = inputs
    before = {
        role: sha256(path.read_bytes()).hexdigest() for role, path in files.items()
    }
    dock = write_docking(inputs, native / 'docking.h5bdm')
    site = write_site(inputs, native / 'site.h5bdm')
    assert {
        role: sha256(path.read_bytes()).hexdigest() for role, path in files.items()
    } == before
    output = tmp_path / 'relocated'
    output.mkdir()
    for path in (dock, site):
        shutil.copyfile(path, output / path.name)
    shutil.rmtree(native)
    reader = """
import json
import sys
from hashlib import sha256
from pathlib import Path
import numpy as np
import pyunitwizard as puw
import bindingmt as bmt
import molsysmt as msm

expected, hashes = json.loads(sys.argv[1])
assert set(path.name for path in Path.cwd().iterdir()) == {'docking.h5bdm', 'site.h5bdm'}
policy = puw.configure.report()
with bmt.h5bdm.read('docking.h5bdm') as study:
    assert study.profile == 'docking'
    result = study.read_docking_result()
    dock = expected['docking']
    order = dock['selection']
    aligned = study.verify_pose_bindings(order)
    assert [row['pose_id'] for row in aligned] == dock['pose_ids']
    assert all(row['verified_scope'] == 'ligand' for row in aligned)
    assert [result.poses[i].scores['vina'] for i in order] == dock['scores']
    assert [result.poses[i].rank for i in order] == dock['ranks']
    carrier = study.read_molecular_system()
    for role in study.manifest['assets']:
        extracted = study.extract_asset(role, role)
        assert sha256(extracted.read_bytes()).hexdigest() == hashes[role]
        extracted.unlink()
assert msm.get(carrier, n_atoms=True) == 6
for row, i in zip(aligned, order):
    coords = carrier.structures.get_coordinates(
        indices=[3,4,5], structure_indices=[row['structure_index']]
    )
    np.testing.assert_array_equal(
        puw.get_value(coords, to_unit='nm')[0],
        puw.get_value(result.poses[i].coordinates, to_unit='nm'),
    )
with bmt.h5bdm.read('site.h5bdm') as study:
    checked = study.verify_site_context(experimental=True)
    assert checked == expected['site_interface']
    assert study.read_site_record('contacts', experimental=True).contact_calculation['local_pairs'] == [[2, 3]]
    assert study.read_site_record('footprint', experimental=True).source_atom_indices == [2]
    for role in study.manifest['assets']:
        extracted = study.extract_asset(role, role)
        assert sha256(extracted.read_bytes()).hexdigest() == hashes[role]
        extracted.unlink()
assert puw.configure.report() == policy
assert 'vina' not in sys.modules
"""
    run = subprocess.run(
        [
            sys.executable,
            '-I',
            '-B',
            '-c',
            reader,
            json.dumps([expected, before]),
        ],
        cwd=output,
        capture_output=True,
        text=True,
        check=False,
    )
    assert run.returncode == 0, run.stderr
    assert sorted(p.name for p in output.iterdir()) == ['docking.h5bdm', 'site.h5bdm']


def test_pose_binding_preserves_native_coordinate_precision_after_policy_change(
    inputs, tmp_path
):
    import pyunitwizard as puw

    archive = write_docking(inputs, tmp_path / 'pose-coordinates.h5bdm')
    with puw.context(standard_units=['pm', 'fs']):
        policy = puw.configure.report()
        with bmt.h5bdm.read(archive) as study:
            rows = study.verify_pose_bindings()
        assert puw.configure.report() == policy
    assert [row['pose_index'] for row in rows] == [0, 1]


@pytest.mark.parametrize(
    'change,reason',
    [
        ('wrong_map', 'ordered ligand map'),
        ('wrong_participant', 'coordinates differ'),
        ('wrong_keys', 'identities differ'),
        ('wrong_atom', 'one existing ligand atom'),
        ('wrong_frame', 'structure and chemical state'),
        ('wrong_state', 'structure and chemical state'),
        ('float_index', 'ordered ligand map'),
        ('bool_index', 'ordered ligand map'),
        ('incomplete', 'Cover the original poses'),
        ('duplicate_pose', 'pose_id'),
    ],
)
def test_docking_refuses_wrong_bindings_without_publishing(
    inputs, tmp_path, change, reason
):
    native, _, expected = inputs
    ligand = [3, 4, 5]
    rows = expected['docking']['poses']
    if change == 'wrong_map':
        rows[0]['atom_indices'] = [0, 1, 2]
    if change == 'wrong_participant':
        ligand = [0, 1, 2]
        for row in rows:
            row['atom_indices'] = ligand
    if change == 'wrong_keys':
        rows[0]['atom_indices'] = [4, 3, 5]
    if change == 'wrong_atom':
        ligand = [3, 4, 6]
        for row in rows:
            row['atom_indices'] = ligand
    if change == 'wrong_frame':
        rows[0]['structure_index'] = 2
    if change == 'wrong_state':
        rows[0]['chemical_state_index'] = 1
    if change == 'float_index':
        rows[0]['structure_index'] = 0.0
    if change == 'bool_index':
        rows[0]['chemical_state_index'] = False
    if change == 'incomplete':
        rows.pop()
    if change == 'duplicate_pose':
        rows[1]['pose_id'] = rows[0]['pose_id']
    with pytest.raises(ArgumentError, match=reason):
        write_docking(inputs, tmp_path / 'bad.h5bdm', ligand_atom_indices=ligand)
    assert list(tmp_path.iterdir()) == [native]


def test_existing_destination_and_exclusive_publish_race(inputs, tmp_path, monkeypatch):
    import os

    archive = tmp_path / 'same.h5bdm'
    archive.write_bytes(b'existing')
    with pytest.raises(FileExistsError):
        write_docking(inputs, archive)
    assert archive.read_bytes() == b'existing'
    archive.unlink()
    link = os.link
    observed = []

    def finish_other_writer(first, target):
        monkeypatch.setattr(os, 'link', link)
        observed.append(write_docking(inputs, target))
        link(first, target)

    monkeypatch.setattr(os, 'link', finish_other_writer)
    with pytest.raises(FileExistsError):
        write_docking(inputs, archive)
    assert observed == [archive]
    with bmt.h5bdm.read(archive) as study:
        assert len(study.read_docking_result()) == 2
        assert (
            study.manifest['assets']['docking_result']['sha256']
            == sha256(inputs[1]['docking_result'].read_bytes()).hexdigest()
        )
    assert not list(tmp_path.glob('.bindingmt-h5bdm-*'))


def test_optional_bytes_corruption_only_blocks_the_requested_asset(inputs, tmp_path):
    original = tmp_path / 'audit.dat'
    original.write_bytes(b'opaque-audit-data' * (2**17))
    kind = bmt.h5bdm.Asset(original, 'other_owner_record', '999')
    with pytest.raises(ArgumentError, match='expected SHA-256'):
        write_docking(
            inputs,
            tmp_path / 'changed.h5bdm',
            assets={'audit': kind},
            expected_sha256={'audit': '0' * 64},
        )
    archive = write_docking(inputs, tmp_path / 'optional.h5bdm', assets={'audit': kind})
    with bmt.h5bdm.read(archive) as study:
        assert (
            study.extract_asset('audit', tmp_path / 'copy').read_bytes()
            == original.read_bytes()
        )
        assert 'ligand' not in study.manifest['assets']
        with pytest.raises(ArgumentError, match='unavailable'):
            study.extract_asset('ligand', tmp_path / 'missing')
    with h5py.File(archive, 'r+') as stored:
        stored['assets/audit'][-1] ^= 1
    with bmt.h5bdm.read(archive) as study:
        assert study.manifest['assets']['audit']['schema_version'] == '999'
        with pytest.raises(ArgumentError, match='SHA-256'):
            study.extract_asset('audit', tmp_path / 'damaged')
        assert len(study.read_docking_result()) == 2
    assert not (tmp_path / 'damaged').exists()
    assert not (tmp_path / 'missing').exists()
    assert not (tmp_path / 'changed.h5bdm').exists()
    assert not list(tmp_path.glob('.bindingmt-h5bdm-*'))


def test_writer_refuses_a_source_changed_during_copy(inputs, tmp_path, monkeypatch):
    original_create = h5py.Group.create_dataset
    source = inputs[1]['complex']
    before = source.read_bytes()

    def change_after_extent_is_declared(self, name, *args, **kwargs):
        if name == 'complex':
            with source.open('ab') as stream:
                stream.write(b'changed')
        return original_create(self, name, *args, **kwargs)

    monkeypatch.setattr(h5py.Group, 'create_dataset', change_after_extent_is_declared)
    archive = tmp_path / 'racing-input.h5bdm'
    with pytest.raises(ArgumentError, match='changed while it was being copied'):
        write_docking(inputs, archive)
    assert source.read_bytes() == before + b'changed'
    assert not archive.exists()
    assert not list(tmp_path.glob('.bindingmt-h5bdm-*'))


@pytest.mark.parametrize(
    ('attributes', 'diagnostic'),
    [
        ({'type': 'h5msm', 'version': '1.0'}, "Expected H5BDM file type 'h5bdm'."),
        ({'type': 'h5bdm'}, 'Malformed H5BDM version.'),
        ({'type': 'h5bdm', 'version': 1}, 'Malformed H5BDM version.'),
        ({'type': 'h5bdm', 'version': '0.1.0'}, 'Malformed H5BDM version.'),
        (
            {'type': 'h5bdm', 'version': '9.0'},
            "Unsupported H5BDM version '9.0'. Supported versions: 0.1.",
        ),
    ],
)
def test_open_diagnoses_header_before_reading_manifest(
    tmp_path, attributes, diagnostic
):
    archive = tmp_path / 'header-only.h5bdm'
    with h5py.File(archive, 'x') as stored:
        for key, value in attributes.items():
            stored.attrs[key] = value
    with pytest.raises(ArgumentError) as caught:
        bmt.h5bdm.read(archive)
    assert diagnostic in str(caught.value)


def test_open_diagnoses_unsupported_profile(tmp_path):
    archive = tmp_path / 'profile.h5bdm'
    manifest = {'profile': 'future', 'producer': 'test', 'assets': {}, 'bindings': {}}
    with h5py.File(archive, 'x') as stored:
        stored.attrs['type'] = 'h5bdm'
        stored.attrs['version'] = '0.1'
        stored.create_dataset(
            'manifest', data=np.frombuffer(json.dumps(manifest).encode(), dtype='uint8')
        )
    with pytest.raises(ArgumentError) as caught:
        bmt.h5bdm.read(archive)
    assert "Unsupported H5BDM profile 'future'." in str(caught.value)
    assert (
        'Supported profiles: docking, docking_partial, site_interface, docking_study.'
        in str(caught.value)
    )


@pytest.mark.parametrize(
    'change', ['duplicate', 'required', 'soft', 'external', 'vds', 'raw']
)
def test_open_refuses_invalid_inventory(inputs, tmp_path, change):
    archive = write_docking(inputs, tmp_path / 'bad.h5bdm')
    with h5py.File(archive, 'r+') as stored:
        if change == 'duplicate':
            manifest = stored['manifest'][:].tobytes()
            del stored['manifest']
            stored.create_dataset(
                'manifest',
                data=np.frombuffer(
                    b'{"profile":"docking",' + manifest[1:],
                    dtype='uint8',
                ),
            )
        else:
            assets = stored['assets']
            size = assets['complex'].size
            del assets['complex']
            if change == 'soft':
                assets['complex'] = h5py.SoftLink('/assets/docking_result')
            elif change == 'external':
                assets['complex'] = h5py.ExternalLink('elsewhere.h5', '/data')
            elif change == 'vds':
                layout = h5py.VirtualLayout(shape=(size,), dtype='uint8')
                layout[:] = h5py.VirtualSource('elsewhere.h5', 'data', shape=(size,))
                assets.create_virtual_dataset('complex', layout)
            elif change == 'raw':
                assets.create_dataset(
                    'complex',
                    (size,),
                    dtype='uint8',
                    external=[('elsewhere.raw', 0, size)],
                )
    with pytest.raises(ArgumentError):
        bmt.h5bdm.read(archive)


def test_asset_digest_failure_preserves_other_reads_and_releases_scratch(
    inputs, tmp_path, monkeypatch
):
    import tempfile

    monkeypatch.setattr(tempfile, 'tempdir', str(tmp_path))
    archive = write_docking(inputs, tmp_path / 'bad.h5bdm')
    with h5py.File(archive, 'r+') as stored:
        stored['assets/complex'][-1] ^= 1
    with bmt.h5bdm.read(archive) as study:
        assert len(study.read_docking_result()) == 2
        with pytest.raises(ArgumentError, match='SHA-256'):
            study.read_molecular_system()
    assert not list(tmp_path.glob('bindingmt-h5bdm-reader-*'))


def test_carrier_with_nonlocal_storage_is_refused_before_owner_read(
    inputs, tmp_path, monkeypatch
):
    import molsysmt as msm

    def forbidden(*args, **kwargs):
        raise AssertionError('Nonlocal carrier reached the native molecular reader.')

    carrier = inputs[1]['complex']
    with h5py.File(carrier, 'r+') as stored:
        stored['outside'] = h5py.ExternalLink('absent.h5', '/data')
    monkeypatch.setattr(msm.h5msm, 'read', forbidden)
    archive = tmp_path / 'bad.h5bdm'
    with pytest.raises(ArgumentError, match='local H5MSM object'):
        write_docking(inputs, archive)
    assert not archive.exists()
    assert not list(tmp_path.glob('.bindingmt-h5bdm-*'))


def test_changed_ligand_coordinates_with_known_atom_keys_are_refused(inputs, tmp_path):
    import molsysmt as msm
    import pyunitwizard as puw

    original = inputs[1]['complex']
    carrier = msm.h5msm.read(str(original))
    carrier.structures.set_coordinates(
        indices=[3],
        structure_indices=[0],
        value=puw.quantity([[[5.0, 0.0, 0.0]]], 'nm'),
    )
    changed = tmp_path / 'changed.h5msm'
    msm.h5msm.write(carrier, str(changed), format_version='1.0')
    archive = tmp_path / 'wrong.h5bdm'
    with pytest.raises(ArgumentError, match='coordinates differ'):
        write_docking(inputs, archive, complex_h5msm=changed)
    assert not archive.exists()


def test_historical_site_read_and_molecular_refusals(inputs, tmp_path, monkeypatch):
    import molsysmt as msm

    with pytest.raises(ArgumentError, match='chemical state'):
        write_site(inputs, tmp_path / 'wrong.h5bdm', chemical_state_index=0)
    with pytest.raises(ArgumentError, match='structure and chemical state'):
        write_site(inputs, tmp_path / 'wrong.h5bdm', source_h5msm=inputs[1]['complex'])
    archive = write_site(inputs, tmp_path / 'site.h5bdm')
    assert not (tmp_path / 'wrong.h5bdm').exists()

    def forbidden(*args, **kwargs):
        raise AssertionError('A historical read queried molecular data.')

    monkeypatch.setattr(msm.h5msm, 'read', forbidden)
    with bmt.h5bdm.read(archive) as study:
        with pytest.raises(ArgumentError, match='experimental=True'):
            study.read_site_record('site')
        site = study.read_site_record('site', experimental=True)
    assert site.record_id == inputs[2]['site_interface']['record_ids']['site']
