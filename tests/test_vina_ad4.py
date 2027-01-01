"""Control the Vina 1.2.7 AD4 adapter without launching a native search."""

import hashlib
import json
import sys
from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace

import molsysmt as msm
import numpy as np
import pytest
import pyunitwizard as puw
from depdigest.core import checker

import bindingmt as bmt
from bindingmt._private.smonitor import ArgumentError, CapabilityMismatchError

CARBON = (
    'ATOM      1  C   LIG A   1       1.000   2.000   3.000  1.00  0.00     0.125 C\n'
)
SITE = (
    'ATOM      7 WAT  LIG A   1       2.000   0.000  -1.000  1.00  0.00     0.000 W\n'
)
OXYGEN = (
    'ATOM      8  O   LIG A   1       1.250   0.500  -0.250  1.00  0.00    -0.125 OA\n'
)


def ligand(wet):
    return 'ROOT\n' + CARBON + (SITE if wet else '') + OXYGEN + 'ENDROOT\nTORSDOF 0\n'


def returned(wet):
    moved = ligand(wet).replace(SITE, SITE.replace('-1.000', '-2.000'))
    return 'MODEL 1\n' + moved + 'ENDMDL\n'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


@pytest.fixture
def setup(tmp_path, monkeypatch):
    rec = tmp_path / 'rec.pdbqt'
    rec.write_text(CARBON)
    prefix = tmp_path / 'rec[1]'
    grid = (
        'GRID_PARAMETER_FILE rec.gpf\nGRID_DATA_FILE rec.maps.fld\n'
        'MACROMOLECULE rec.pdbqt\nSPACING 0.5\n'
        'NELEMENTS 4 6 8\nCENTER 0 1 -2\n' + '-0.125\n' * 315
    )
    for label in ('C', 'OA', 'W', 'e', 'd'):
        (tmp_path / f'{prefix.name}.{label}.map').write_text(grid)
    expected = {p.name: digest(p) for p in tmp_path.iterdir()}
    partner = tmp_path / 'lig.pdbqt'
    configured = SimpleNamespace(
        prefix=prefix,
        rec=rec,
        partner=partner,
        expected=expected,
        calls=[],
        files=[],
        wet=False,
        corrupt=None,
    )
    original = checker.is_installed
    monkeypatch.setattr(
        checker, 'is_installed', lambda name: name == 'vina' or original(name)
    )

    class Engine:
        def __init__(self, **kw):
            assert kw == dict(sf_name='ad4', cpu=1, seed=123, verbosity=0)
            configured.calls.append('engine')

        def set_ligand_from_file(self, filename):
            path = Path(filename)
            configured.files.append(path)
            assert path != partner and path.read_text() == ligand(configured.wet)
            configured.calls.append('ligand')

        def load_maps(self, map_prefix_filename):
            path = Path(map_prefix_filename)
            assert path.parent != prefix.parent
            labels = {'C', 'OA', 'e', 'd'} | ({'W'} if configured.wet else set())
            maps = list(path.parent.glob('*.map'))
            assert {p.name for p in maps} == {
                f'{path.name}.{label}.map' for label in labels
            }
            for p in maps:
                assert (
                    digest(p) == expected[f'{prefix.name}.{p.name.split(".")[-2]}.map']
                )
            configured.files.extend(maps)
            configured.calls.append('maps')
            if configured.corrupt == 'load':
                raise RuntimeError('native load failure')

        def dock(self, exhaustiveness, n_poses):
            assert (exhaustiveness, n_poses) == (1, 2)
            configured.calls.append('search')

        def info(self):
            return dict(
                seed=123, scoring_function='ad4', weights=(1.0, 2.0), box_spacing=None
            )

        def energies(self, n_poses, energy_range):
            assert n_poses == 2 and energy_range == pytest.approx(3)
            return (
                [] if configured.corrupt == 'energy' else [[-3.0, -3.5, 0.1, 0.5, 0.1]]
            )

        def poses(self, n_poses, energy_range, coordinates_only):
            if coordinates_only:
                xyz = [[1.25, 0.5, -0.25], [1, 2, 3]]
                if configured.wet:
                    xyz.insert(0, [2, 0, -2])
                if configured.corrupt == 'coordinates':
                    xyz[0][0] += 1
                return np.array([xyz])
            raw = returned(configured.wet)
            if configured.corrupt == 'site':
                return raw.replace('7 WAT', '6 WAT')
            if configured.corrupt == 'charge':
                return raw.replace('-0.125', '-0.126')
            return raw

    monkeypatch.setitem(
        sys.modules, 'vina', SimpleNamespace(Vina=Engine, __version__='1.2.7')
    )
    return configured


def request_case(s, *, wet=False, center=(0, 1, -2), text=False, capture=True):
    s.wet = wet
    s.partner.write_text(ligand(wet))
    box = bmt.BoxRegion(
        center=puw.quantity(center, 'angstrom'),
        size=puw.quantity([2, 3, 4], 'angstrom'),
    )
    problem = bmt.DockingProblem(
        s.rec,
        'pdbqt_text:' + ligand(wet) if text else s.partner,
        box,
        metadata={'partner_state_id': 'ligand', 'receptor_state_id': 'receptor'},
    )
    protocol = bmt.VinaProtocol(
        scoring='ad4',
        cpu=1,
        seed=123,
        n_poses=2,
        exhaustiveness=1,
        energy_range='12.552 kJ/mol',
        capture_backend_inputs=capture,
    )
    backend = bmt.VinaBackend.from_autodock4_maps(
        s.prefix, expected_sha256=s.expected, hydrated=wet
    )
    return dict(problem=problem, protocol=protocol, backend=backend)


@pytest.mark.parametrize(
    'wet,text,unit', [(False, False, 'nm'), (True, False, 'nm'), (True, True, 'pm')]
)
def test_fixed_inputs_and_physical_rows(setup, wet, text, unit, monkeypatch):
    if wet and not hasattr(msm.form.string_pdbqt_text, 'read_hydrated_poses'):
        pytest.skip('Requires the MolSysMT hydrated reader')
    with puw.context(standard_units=[unit, 'fs' if unit == 'pm' else 'ps']):
        args = request_case(setup, wet=wet, text=text)
        result = bmt.dock(**args)
        assert setup.calls == ['engine', 'ligand', 'maps', 'search']
        assert not any(p.exists() for p in setup.files)
        assert setup.rec.exists() and setup.partner.exists()
        assert len(result) == 1
        pose = result[0]
        np.testing.assert_allclose(
            puw.get_value(pose.coordinates, to_unit='angstrom'),
            [[1, 2, 3], [1.25, 0.5, -0.25]],
        )
        assert pose.scores == dict(ad4=-3.0, inter=-3.5, intra=0.1, torsion=0.5)
        context = pose.score_definitions['ad4']['context']
        assert context['grid_spacing'] == {'value': 0.5, 'unit': 'angstrom'}
        assert context['backend_box']['size'] == [2, 3, 4]
        output = result.provenance['backend_output']
        assert output['energy_columns'][-1] == 'unbound'
        assert 'compute_vina_maps' not in output['resolved_calls']
        assert (
            Path(output['resolved_calls']['load_maps']['map_prefix_filename']).parent
            == setup.files[0].parent
        )
        evidence = output['autodock4']
        assert evidence['maps']['sha256'] == setup.expected
        assert evidence['maps']['hydrated'] is wet
        assert ('W' in evidence['staged_map_types']) is wet
        assert evidence['raw_pdbqt'] == returned(wet)
        if wet:
            assert evidence['input_projection']['physical_atom_index_to_input_row'] == [
                0,
                2,
            ]
            assert evidence['output_projection']['poses'][0]['sites'][0]['serial'] == 7
            assert evidence['output_projection']['poses'][0]['sites'][0][
                'coordinates_nm'
            ] == pytest.approx([0.2, 0, -0.2])
        else:
            assert evidence['input_projection'] is evidence['output_projection'] is None
        record = json.loads(json.dumps(result.to_dict(), allow_nan=False))
        monkeypatch.setitem(sys.modules, 'vina', None)
        report = bmt.audit_result(record)
        assert report['status'] == 'consistent', [
            c for c in report['checks'] if c['status'] != 'consistent'
        ]
        assert len(bmt.DockingResult.from_dict(record)) == 1
        for field in ('raw_pdbqt', 'maps', 'output_projection', 'staged_map_types'):
            bad = deepcopy(record)
            bad['provenance']['backend_output']['autodock4'][field] = 'changed'
            assert bmt.audit_result(bad)['status'] == 'inconsistent'


@pytest.mark.parametrize(
    'fault', ['missing', 'hash', 'new', 'center', 'receptor', 'ligand', 'version']
)
def test_refuse_before_execution(setup, fault, monkeypatch):
    args = request_case(setup, center=(0, 1, 0) if fault == 'center' else (0, 1, -2))
    path = setup.prefix.with_name(setup.prefix.name + '.OA.map')
    if fault == 'missing':
        path.unlink()
    if fault == 'hash':
        path.write_bytes(path.read_bytes().replace(b'-0.125', b'-0.135'))
        setup.expected[path.name] = digest(path)
    if fault == 'new':
        path.with_name(setup.prefix.name + '.NA.map').write_bytes(path.read_bytes())
    if fault == 'receptor':
        setup.rec.write_text(OXYGEN)
    if fault == 'ligand':
        setup.partner.write_text(ligand(False).replace('0.125', '0.150'))
    if fault == 'version':
        monkeypatch.setattr(sys.modules['vina'], '__version__', '9.0.0')
    with pytest.raises(ArgumentError):
        bmt.dock(**args)
    assert not setup.calls


@pytest.mark.parametrize('fault', ['charge', 'coordinates', 'energy', 'load', 'site'])
def test_refuse_contradictory_returned_evidence_and_cleanup(setup, fault):
    if fault == 'site' and not hasattr(
        msm.form.string_pdbqt_text, 'read_hydrated_poses'
    ):
        pytest.skip('Requires the MolSysMT hydrated reader')
    args = request_case(setup, wet=fault == 'site')
    setup.corrupt = fault
    with pytest.raises(RuntimeError if fault == 'load' else ArgumentError):
        bmt.dock(**args)
    assert setup.calls and not any(p.exists() for p in setup.files)


def test_external_map_backend_is_docking_only(setup):
    args = request_case(setup)
    assert 'scoring_ad4' in args['backend'].capabilities
    assert 'pose_scoring' not in args['backend'].capabilities
    with pytest.raises(CapabilityMismatchError):
        bmt.score(**args)
    with pytest.raises(CapabilityMismatchError):
        bmt.dock(**dict(args, protocol=bmt.VinaProtocol()))
    with pytest.raises(ArgumentError, match='positive energy'):
        bmt.dock(
            **dict(
                args,
                protocol=bmt.VinaProtocol(
                    scoring='ad4', cpu=1, energy_range='0 kcal/mol'
                ),
            )
        )
    with pytest.raises(ArgumentError, match='receptor PDBQT file'):
        bmt.dock(
            **dict(
                args,
                problem=bmt.DockingProblem(
                    'pdbqt_text:' + CARBON, setup.partner, args['problem'].search_domain
                ),
            )
        )
    for expected in (None, {}, {'rec.pdbqt': 'bad'}):
        with pytest.raises(ArgumentError):
            bmt.VinaBackend.from_autodock4_maps(setup.prefix, expected_sha256=expected)
    assert not setup.calls


def test_changes_during_copy_never_reach_vina(setup, monkeypatch):
    from bindingmt.engines import _vina_ad4

    copyfile = _vina_ad4.copyfile
    copied = []

    def changed(source, destination):
        copyfile(source, destination)
        copied.append(destination)
        destination.write_bytes(b'changed grid')

    monkeypatch.setattr(_vina_ad4, 'copyfile', changed)
    with pytest.raises(ArgumentError, match='changed while staging'):
        bmt.dock(**request_case(setup))
    assert setup.calls == ['engine']
    assert copied and not any(p.exists() for p in copied)


def test_reader_required_only_for_hydrated_docking(setup, monkeypatch):
    monkeypatch.delattr(
        msm.form.string_pdbqt_text, 'read_hydrated_poses', raising=False
    )
    with pytest.raises(ArgumentError, match='read_hydrated_poses'):
        bmt.dock(**request_case(setup, wet=True))
    assert not setup.calls
    result = bmt.dock(**request_case(setup, capture=False))
    assert bmt.audit_result(result.to_dict())['status'] == 'incomplete'
    assert 'content_base64' not in result.provenance['backend_artifacts']['partner']


def test_w_map_required_even_with_matching_dry_inventory(setup):
    if not hasattr(msm.form.string_pdbqt_text, 'read_hydrated_poses'):
        pytest.skip('Requires the MolSysMT hydrated reader')
    name = setup.prefix.name + '.W.map'
    (setup.prefix.parent / name).unlink()
    del setup.expected[name]
    with pytest.raises(ArgumentError, match='Missing required maps'):
        bmt.dock(**request_case(setup, wet=True))
    assert not setup.calls
    assert len(bmt.dock(**request_case(setup))) == 1


@pytest.fixture
def water_case(setup, tmp_path, monkeypatch):
    if not hasattr(msm.form.string_pdbqt_text, 'read_hydrated_poses'):
        pytest.skip('Requires the MolSysMT hydrated reader')
    import bindingmt.water_sites as sites

    script = tmp_path / 'dry script.py'
    script.write_text('raise AssertionError("must never be executed")')
    monkeypatch.setattr(sites, '_DRY_SHA256', digest(script))
    grid = setup.prefix.with_name(setup.prefix.name + '.W.map')
    return dict(dry_script=script, water_map=grid, timeout_seconds=9)


@pytest.fixture
def classified(setup, water_case, monkeypatch):
    import subprocess

    record = bmt.dock(**request_case(setup, wet=True)).to_dict()
    result = bmt.DockingResult.from_dict(deepcopy(record))
    monkeypatch.setitem(sys.modules, 'vina', None)
    paths = []

    def command(args, *, cwd, **kwargs):
        paths.append(cwd)
        assert args == [
            sys.executable,
            '-I',
            '-B',
            'dry.py',
            '-d',
            '-F',
            '-r',
            'receptor.pdbqt',
            '-m',
            'W.map',
            '-i',
            'poses.pdbqt',
        ]
        assert kwargs == dict(
            check=True, timeout=9, capture_output=True, stdin=subprocess.DEVNULL
        )
        assert digest(cwd / 'W.map') == digest(water_case['water_map'])
        assert digest(cwd / 'dry.py') == digest(water_case['dry_script'])
        assert digest(cwd / 'receptor.pdbqt') == digest(setup.rec)
        assert (cwd / 'poses.pdbqt').read_text() == returned(True)
        (cwd / 'poses_DRY_SCORED.pdbqt').write_text(
            'MODEL 1\nREMARK  WEAK   water ( score: -0.50 )\nENDMDL\n'
        )
        (cwd / 'poses_ADT_WEAK.pdb').write_text(SITE.replace('-1.000', '-2.000'))
        (cwd / 'poses_ADT_STRONG.pdb').write_bytes(b'')
        for role in ('lig', 'rec'):
            (cwd / f'DEBUG_{role}_overlap.pdb').write_text('MODEL\nENDMDL\n')
        return subprocess.CompletedProcess(
            args,
            0,
            b'[ filtered pose contains 1 waters ]\nGrid range: 1.00 [ +/- 3 points : 1.12 ]  in getpoints, best: -0.50 \t [ Water  WEAK  ( -0.50 )  +  ]\n',
            b'',
        )

    monkeypatch.setattr(subprocess, 'run', command)
    with puw.context(standard_units=['pm', 'fs']):
        report = bmt.classify_water_sites(result, **water_case)
    assert len(paths) == 1 and not paths[0].exists()
    return record, result, report


def test_classify_reopened_sites_without_vina(classified):
    record, result, report = classified
    assert json.loads(json.dumps(report, allow_nan=False)) == report
    assert report['counts'] == {'retained': 1, 'displaced': 0, 'unresolved': 0}
    assert report['coordinate_unit'] == 'nm'
    (pose,) = report['poses']
    assert (pose['pose_id'], pose['model_id'], pose['rank']) == ('pose_1', '1', 1)
    (site,) = pose['sites']
    assert (site['input_row_index'], site['serial']) == (1, 7)
    assert site['coordinates_nm'] == pytest.approx([0.2, 0, -0.2])
    assert site['provider_label'] == 'WEAK' and not site['overlap_name_eligible']
    site['coordinates_nm'][0] = 999
    assert result.to_dict() == record


@pytest.fixture
def crystal(tmp_path):
    path = tmp_path / 'crystal.pdb'
    path.write_text(
        'ATOM      1  O   ALA A   1       2.000   0.000  -2.000  1.00 10.00           O  \n'
        'HETATM    2  O   HOH A   2       2.500   0.000  -2.000  1.00 10.00           O  \n'
        'HETATM    3  O   HOH A   3       2.000   4.000  -2.000  1.00 10.00           O  \n'
        'END\n'
    )
    return msm.convert(str(path), to_form='molsysmt.MolSys')


def test_screen_saved_water_sites(classified):
    record, result, report = classified
    original = deepcopy(report)
    with puw.context(standard_units=['pm', 'fs']):
        screen = bmt.screen_water_sites(
            result, report, overlap_cutoff='203 pm', contact_cutoff='0.35 nm'
        )
    assert json.loads(json.dumps(screen, allow_nan=False)) == screen
    assert screen['ad4_sha256'] == report['ad4_sha256']
    assert screen['overlap_cutoff']['values'] == pytest.approx(2.03)
    assert screen['contact_cutoff']['values'] == pytest.approx(3.5)
    (pose,) = screen['poses']
    assert (pose['pose_id'], pose['rank'], pose['model_id']) == ('pose_1', 1, '1')
    (site,) = pose['sites']
    assert site['serial'] == 7 and site['provider_label'] == 'WEAK'
    assert not site['overlap_name_eligible'] and site['overlaps'] == ['ligand']
    assert not site['near_both'] and not site['bridge_candidate']
    assert site['nearest_receptor_n_or_o'] is None
    assert site['nearest_receptor']['atom_type'] == 'C'
    close = site['nearest_ligand']
    assert close == site['nearest_ligand_n_or_o']
    assert (close['atom_index'], close['atom_id'], close['atom_type']) == (1, '8', 'O')
    assert close['distance']['values'] == pytest.approx(3.875**0.5)
    close['distance']['values'] = 0
    assert result.to_dict() == record and report == original
    report['poses'][0]['sites'][0]['coordinates_nm'][0] = 999
    with pytest.raises(ArgumentError):
        bmt.screen_water_sites(result, report)


@pytest.mark.parametrize(
    'options',
    [
        dict(contact_cutoff='3 ps'),
        dict(contact_cutoff='-1 nm'),
        dict(contact_cutoff=3.5),
        dict(contact_cutoff='1 angstrom', overlap_cutoff='2 angstrom'),
        dict(overlap_cutoff=puw.quantity([2, 3], 'angstrom')),
        dict(overlap_cutoff='nan angstrom'),
    ],
)
def test_refuse_water_screen_cutoffs(classified, options):
    _, result, report = classified
    with pytest.raises(ArgumentError):
        bmt.screen_water_sites(result, report, **options)


def test_evaluation_recording_is_optional(classified, crystal, monkeypatch):
    from bindingmt import water_evaluation
    from bindingmt._private import recording
    from bindingmt._private.smonitor import LibraryNotFoundError

    _, result, report = classified
    monkeypatch.setitem(sys.modules, 'recorda', None)
    args = (result, report, crystal)
    expected = bmt.evaluate_water_sites(*args, selection=[1])
    assert expected['poses'][0]['matches']
    monkeypatch.setattr(
        water_evaluation, '_evaluate', lambda *a: pytest.fail('Unexpected work')
    )
    for invalid in (1, None, 'yes'):
        with pytest.raises(ArgumentError):
            bmt.evaluate_water_sites(*args, selection=[1], return_recorda=invalid)
    monkeypatch.setattr(recording, '_recording_provider', lambda: object())
    with pytest.raises(LibraryNotFoundError):
        bmt.evaluate_water_sites(*args, selection=[1], return_recorda=True)


def test_record_water_evaluation(classified, crystal, monkeypatch, tmp_path):
    rec = pytest.importorskip('recorda')
    from bindingmt import water_evaluation

    _, result, report = classified
    native = water_evaluation._evaluate
    calls = []

    def count(*args):
        calls.append(1)
        return native(*args)

    monkeypatch.setattr(water_evaluation, '_evaluate', count)
    monkeypatch.setenv('RECORDA_JOURNAL_DIR', str(tmp_path / 'own'))

    def invoke(selection, cutoff='60 pm', **options):
        return bmt.evaluate_water_sites(
            result,
            report,
            crystal,
            selection=selection,
            site_cutoff=cutoff,
            reference_info={'frame': 'private-frame-id'},
            **options,
        )

    with puw.context(standard_units=['pm', 'fs']):
        expected = invoke([2, 1])
        assert not (tmp_path / 'own').exists()
        actual, view = invoke([2, 1], return_recorda=True)
    assert expected == actual and len(calls) == 2
    assert rec.inspect_operation(view.journal_path, view.operation_id) == view
    root = view.operations[0]
    assert root['name'] == 'bindingmt.evaluate_water_sites'
    assert root['parameters']['site_cutoff_angstrom'] == pytest.approx(0.6)
    summary = root['outputs']['decision']
    assert summary['site_occurrences'] == dict(
        retained=1, matches=1, unmatched=0, missed=1
    )
    assert summary['reference_oxygens'] == 2
    assert summary['classification_sha256'] == expected['classification_sha256']
    assert 'private-frame-id' not in view.journal_path.read_text()
    with rec.session('caller', path=tmp_path / 'borrowed'):
        with rec.call('before'):
            pass
        empty, absent = invoke('atom_name=="missing"', return_recorda=True)
        _, miss = invoke([1], '0.1 angstrom', return_recorda=True)
        with rec.call('after'):
            pass
    assert not {'before', 'after'}.intersection(op['name'] for op in absent.operations)
    assert empty['poses'][0]['status'] == 'no_reference'
    summary = absent.operations[0]['outputs']['decision']
    assert summary['reference_status'] == {'no_reference': 1}
    assert summary['site_occurrences'] == dict(
        retained=1, matches=None, unmatched=None, missed=None
    )
    assert miss.operations[0]['outputs']['decision']['site_occurrences'] == dict(
        retained=1, matches=0, unmatched=1, missed=1
    )
    with rec.session(
        'ignored',
        path=tmp_path / 'ignored',
        capture_policy=rec.CapturePolicy(profiles=['other']),
    ):
        _, view = invoke([1], return_recorda=True)
        assert view.status == 'excluded_by_policy'
    with rec.session(
        'limited',
        path=tmp_path / 'limited',
        capture_policy=rec.CapturePolicy(outputs=False),
    ):
        _, view = invoke([1], return_recorda=True)
        assert not view.operations[0]['outputs']
    with rec.session('failed', path=tmp_path / 'rejection'):
        with pytest.raises(ArgumentError):
            invoke([0], return_recorda=True)
    failed = rec.inspect(tmp_path / 'rejection').operations[0]
    assert failed['outputs']['rejection']['argument'] == 'selection'
    assert len(calls) == 7


def test_evaluate_saved_water_sites(classified, crystal):
    record, result, report = classified
    original = deepcopy(report)
    with puw.context(standard_units=['pm', 'fs']):
        comparison = bmt.evaluate_water_sites(
            result,
            report,
            crystal,
            selection=[2, 1],
            site_cutoff='60 pm',
            reference_info={'frame': 'deposited'},
        )
    assert json.loads(json.dumps(comparison, allow_nan=False)) == comparison
    assert comparison['ad4_sha256'] == report['ad4_sha256']
    assert comparison['oxygen_indices'] == [2, 1]
    assert comparison['reference_info'] == {'frame': 'deposited'}
    assert comparison['site_cutoff']['values'] == pytest.approx(0.6)
    np.testing.assert_allclose(
        comparison['oxygen_coordinates']['values'], [[2, 4, -2], [2.5, 0, -2]]
    )
    (pose,) = comparison['poses']
    assert pose['status'] == 'compared'
    assert pose['pose_id'] == 'pose_1' and pose['rank'] == 1
    assert pose['matches'] == [{'serial': 7, 'oxygen_index': 1}]
    assert pose['retained_serials'] == [7]
    assert pose['nearest_distances']['values'] == pytest.approx([0.5])
    assert pose['nearest_oxygen_indices'] == [1]
    assert pose['unmatched_serials'] == [] and pose['missed_oxygen_indices'] == [2]
    assert result.to_dict() == record and report == original
    empty = bmt.evaluate_water_sites(
        result, report, crystal, selection='atom_name=="missing"'
    )
    assert empty['oxygen_indices'] == [] and empty['oxygen_coordinates'] is None
    (unknown,) = empty['poses']
    assert unknown['status'] == 'no_reference'
    assert unknown['unmatched_serials'] is unknown['missed_oxygen_indices'] is None


@pytest.mark.parametrize(
    'fault',
    [
        'serial',
        'coordinates_nm',
        'status',
        'provider_label',
        'map_affinity',
        'overlap_name_eligible',
        'ad4_sha256',
        'counts',
        'rank',
        'input_sha256',
        'protein',
        'duplicate',
        'time',
    ],
)
def test_refuse_water_evaluation_mismatch(classified, crystal, fault):
    _, result, report = classified
    pose = report['poses'][0]
    site = pose['sites'][0]
    if fault in site:
        site[fault] = 'changed'
    elif fault in pose:
        pose[fault] = 'changed'
    elif fault in report:
        report[fault] = 'changed'
    selection = {'protein': [0], 'duplicate': [1, 1]}.get(fault, [1])
    with pytest.raises(ArgumentError):
        bmt.evaluate_water_sites(
            result,
            report,
            crystal,
            selection=selection,
            site_cutoff='1 ps' if fault == 'time' else '1 angstrom',
        )


@pytest.mark.parametrize(
    'fault,expected',
    [
        ('dry', 'hydrated AD4'),
        ('missing', 'capture_backend_inputs'),
        ('map', 'W map differs'),
        ('script', 'reviewed AutoDock'),
        ('water', 'fixed waters'),
        ('site', 'Generated sites'),
        ('coordinates', 'Physical pose'),
        ('timeout', 'timeout_seconds'),
        ('bad_path', 'dry_script'),
    ],
)
def test_refuse_water_classification_before_launch(
    setup, water_case, fault, expected, monkeypatch
):
    import subprocess

    from bindingmt._private.interface_records import _digest

    if fault == 'water':
        setup.rec.write_text(CARBON.replace('LIG', 'HOH'))
        setup.expected[setup.rec.name] = digest(setup.rec)
    result = bmt.dock(
        **request_case(setup, wet=fault != 'dry', capture=fault != 'missing')
    )
    if fault == 'map':
        water_case['water_map'].write_text('altered')
    if fault == 'script':
        water_case['dry_script'].write_bytes(b'')
    if fault == 'timeout':
        water_case['timeout_seconds'] = 0
    if fault == 'bad_path':
        water_case['dry_script'] = None
    if fault == 'site':
        data = result.provenance['backend_output']['autodock4']
        data['output_projection']['poses'][0]['sites'][0]['serial'] = 8
        data['content_sha256'] = _digest(data)
    if fault == 'coordinates':
        record = result.to_dict()
        record['poses'][0]['coordinates']['value'][0][0] += 1
        result = bmt.DockingResult.from_dict(record)
    monkeypatch.setattr(subprocess, 'run', lambda *a, **k: pytest.fail('ran dry.py'))
    with pytest.raises(ArgumentError, match=expected):
        bmt.classify_water_sites(result, **water_case)


@pytest.mark.parametrize('error', ['exit', 'timeout', 'missing_output'])
def test_processing_failure_is_not_displacement(setup, water_case, monkeypatch, error):
    import subprocess

    result = bmt.dock(**request_case(setup, wet=True))
    paths = []

    def fail(args, *, cwd, **kw):
        paths.append(cwd)
        if error == 'exit':
            raise subprocess.CalledProcessError(1, args)
        if error == 'timeout':
            raise subprocess.TimeoutExpired(args, kw['timeout'])
        return subprocess.CompletedProcess(args, 0, b'', b'')

    monkeypatch.setattr(subprocess, 'run', fail)
    with pytest.raises(
        {
            'exit': subprocess.CalledProcessError,
            'timeout': subprocess.TimeoutExpired,
            'missing_output': bmt.exceptions.WaterSiteOutputError,
        }[error]
    ):
        bmt.classify_water_sites(result, **water_case)
    assert len(paths) == 1 and not paths[0].exists()


def test_water_comparison(classified, crystal):
    record, result, report = classified
    case = dict(result=result, classification=report)
    groups = {'wet': case}

    def compare():
        out = bmt.compare_water_docking(groups)
        assert json.loads(json.dumps(out, allow_nan=False)) == out
        return out['runs']['wet']

    row = compare()
    assert row['counts']['matches'] is None and row['evaluation_sha256'] is None
    case['screen'] = bmt.screen_water_sites(result, report)
    case['evaluation'] = bmt.evaluate_water_sites(
        result, report, crystal, selection='atom_name=="missing"'
    )
    assert compare()['poses'][0]['reference_status'] == 'no_reference'
    case['evaluation'] = bmt.evaluate_water_sites(
        result, report, crystal, selection=[2, 1], site_cutoff='0.1 angstrom'
    )
    assert compare()['poses'][0]['sites'][0]['matched'] is False
    case['evaluation'] = bmt.evaluate_water_sites(
        result, report, crystal, selection=[2, 1], site_cutoff='60 pm'
    )
    with puw.context(standard_units=['pm', 'fs']):
        row = compare()
    assert row['counts']['matches'] == 1 and row['counts']['overlapping'] == 1
    pose = row['poses'][0]
    assert pose['sites'][0]['oxygen_index'] == 1 and pose['missed_oxygen_indices'] == [
        2
    ]
    assert pose['ligand'] is None
    pose['sites'].clear()
    assert result.to_dict() == record and compare()['poses'][0]['sites']


@pytest.mark.parametrize(
    'fault', ['empty', 'duplicate', 'screen', 'matches', 'axis', 'ligand', 'unknown']
)
def test_mixed_water_comparison(classified, crystal, fault):
    _, result, report = classified
    case = dict(
        result=result,
        classification=report,
        screen=bmt.screen_water_sites(result, report),
        evaluation=bmt.evaluate_water_sites(result, report, crystal, selection=[2, 1]),
    )
    groups = {'wet': case}
    if fault == 'empty':
        groups.clear()
    elif fault == 'duplicate':
        groups['again'] = case
    elif fault == 'screen':
        case['screen']['poses'][0]['sites'][0]['overlaps'] = []
    elif fault == 'matches':
        case['evaluation']['poses'][0]['matches'] = []
    elif fault == 'axis':
        case['evaluation']['oxygen_indices'] = [1, 1]
    elif fault == 'ligand':
        case['ligand_evaluation'] = report
    else:
        case['weights'] = 1
    with pytest.raises(ArgumentError):
        bmt.compare_water_docking(groups)


def test_classification_requires_boolean_before_work(
    classified, water_case, monkeypatch
):
    from bindingmt import water_sites
    from bindingmt._private import recording
    from bindingmt._private.smonitor import LibraryNotFoundError

    _, result, report = classified
    monkeypatch.setitem(sys.modules, 'recorda', None)
    assert bmt.classify_water_sites(result, **water_case) == report
    monkeypatch.setattr(
        water_sites, '_classify', lambda *a: pytest.fail('Unexpected work')
    )
    for invalid in (1, None, 'yes'):
        with pytest.raises(ArgumentError):
            bmt.classify_water_sites(result, **water_case, return_recorda=invalid)
    monkeypatch.setattr(recording, '_recording_provider', lambda: object())
    with pytest.raises(LibraryNotFoundError):
        bmt.classify_water_sites(result, **water_case, return_recorda=True)


def test_record_water_decision(classified, water_case, monkeypatch, tmp_path):
    rec = pytest.importorskip('recorda')
    from bindingmt import water_sites

    _, result, report = classified
    native = water_sites._run
    calls = []

    def count(*args):
        calls.append(1)
        return native(*args)

    monkeypatch.setattr(water_sites, '_run', count)
    monkeypatch.setenv('RECORDA_JOURNAL_DIR', str(tmp_path / 'own'))

    def invoke(**kwargs):
        return bmt.classify_water_sites(result, **water_case, **kwargs)

    assert invoke() == report and not (tmp_path / 'own').exists()
    value, view = invoke(return_recorda=True)
    assert value == report and view.status == 'succeeded' and len(calls) == 2
    assert rec.inspect_operation(view.journal_path, view.operation_id) == view
    root = view.operations[0]
    assert root['name'] == 'bindingmt.classify_water_sites'
    assert root['outputs']['decision']['counts'] == report['counts']
    assert root['parameters']['timeout_seconds_per_pose'] == 9
    assert root['inputs']['declared_raw_sha256'] == report['raw_sha256']
    assert str(water_case['water_map']) not in view.journal_path.read_text()
    path = tmp_path / 'shared.jsonl'
    with rec.session('shared', path=path):
        with rec.call('before'):
            pass
        assert invoke(return_recorda=False) == report
        value, view = invoke(return_recorda=True)
        with rec.call('after'):
            pass
    assert value == report and len(calls) == 4
    assert rec.inspect_operation(path, view.operation_id) == view
    assert all(
        op['name'].startswith(('bindingmt.', 'molsysmt.')) for op in view.operations
    )
    assert (
        len(
            [
                op
                for op in rec.inspect(path).operations
                if op['name'] == 'bindingmt.classify_water_sites'
            ]
        )
        == 2
    )
    with rec.session(
        'excluded',
        path=tmp_path / 'excluded',
        capture_policy=rec.CapturePolicy(profiles=['other']),
    ):
        value, view = invoke(return_recorda=True)
    assert (
        value == report
        and view.operation_id is None
        and view.operations == []
        and view.status == 'excluded_by_policy'
    )
    with rec.session(
        'limited',
        path=tmp_path / 'limited',
        capture_policy=rec.CapturePolicy(inputs=False, parameters=False, outputs=False),
    ):
        value, view = invoke(return_recorda=True)
    assert value == report and all(
        view.operations[0][key] == {} for key in ('inputs', 'parameters', 'outputs')
    )
    assert len(calls) == 6
    with rec.session('refused', path=tmp_path / 'refused'):
        with pytest.raises(ArgumentError) as error:
            bmt.classify_water_sites(
                result,
                **dict(water_case, water_map=water_case['dry_script']),
                return_recorda=True,
            )
    assert error.value.extra['arg_name'] == 'water_map' and len(calls) == 6
    root = rec.inspect(tmp_path / 'refused').operations[0]
    assert root['outputs']['rejection']['error_type'] == 'ArgumentError'


def test_comparison_ligand_is_bound_to_coordinates(classified):
    _, result, report = classified
    ligand = bmt.evaluate_redocking(
        result, result[0].coordinates, rmsd_cutoff='2 angstrom'
    )
    group = dict(result=result, classification=report, ligand_evaluation=ligand)
    saved = bmt.compare_water_docking({'control': group})['runs']['control']
    assert saved['poses'][0]['ligand']['rmsd_angstrom'] == pytest.approx(0)
    assert saved['ligand_reference_sha256'] == ligand['reference']['snapshot_sha256']
    for row in (ligand['poses'][0], ligand['first_pose'], ligand['closest_pose']):
        row['rmsd'] = 0.4
    with pytest.raises(ArgumentError):
        bmt.compare_water_docking({'altered': group})


def test_comparison_capture_keeps_missing_distinct(
    classified, crystal, tmp_path, monkeypatch
):
    rec = pytest.importorskip('recorda')
    from bindingmt import water_comparison

    _, result, report = classified
    run = dict(result=result, classification=report)
    runs = {'private-name': run}
    monkeypatch.setenv('RECORDA_JOURNAL_DIR', str(tmp_path / 'private'))
    expected = bmt.compare_water_docking(runs)
    assert not (tmp_path / 'private').exists()
    screen = water_comparison.screen_water_sites
    calls = []

    def count(*args, **kwargs):
        calls.append(1)
        return screen(*args, **kwargs)

    monkeypatch.setattr(water_comparison, 'screen_water_sites', count)
    out, view = bmt.compare_water_docking(runs, return_recorda=True)
    assert view.operations[0]['parameters']['overlap_cutoff_angstrom'] == pytest.approx(
        2.03
    )
    assert view.operations[0]['parameters']['contact_cutoff_angstrom'] == pytest.approx(
        3.5
    )
    assert expected == out and len(calls) == 1
    assert rec.inspect_operation(view.journal_path, view.operation_id) == view
    root = view.operations[0]
    assert root['name'] == 'bindingmt.compare_water_docking'
    assert (
        sum(o['name'] == 'bindingmt.screen_water_sites' for o in view.operations) == 1
    )
    assert 'private-name' not in json.dumps(root)
    summary = root['outputs']['decision']
    assert summary['reference_status'] == {'not_supplied': 1}
    assert summary['site_occurrences']['matches'] is None
    run['evaluation'] = bmt.evaluate_water_sites(
        result, report, crystal, selection=[2, 1], site_cutoff='0.1 angstrom'
    )
    with rec.session('caller', path=tmp_path / 'shared'):
        with rec.call('before'):
            pass
        ordinary = bmt.compare_water_docking(runs)
        out, view = bmt.compare_water_docking(runs, return_recorda=True)
        with rec.call('after'):
            pass
    assert ordinary == out and len(calls) == 3
    assert rec.inspect_operation(view.journal_path, view.operation_id) == view
    assert not {'before', 'after'}.intersection(op['name'] for op in view.operations)
    summary = view.operations[0]['outputs']['decision']
    assert summary['reference_status'] == {'compared': 1}
    assert summary['site_occurrences']['matches'] == 0
    with rec.session(
        'ignored',
        path=tmp_path / 'ignored',
        capture_policy=rec.CapturePolicy(profiles=['different']),
    ):
        out, view = bmt.compare_water_docking(runs, return_recorda=True)
        assert out == ordinary and view.status == 'excluded_by_policy'
    with rec.session(
        'limited',
        path=tmp_path / 'limited',
        capture_policy=rec.CapturePolicy(outputs=False),
    ):
        out, view = bmt.compare_water_docking(runs, return_recorda=True)
        assert out == ordinary and not view.operations[0]['outputs']
    with rec.session('failed', path=tmp_path / 'rejected'):
        with pytest.raises(ArgumentError):
            bmt.compare_water_docking({}, return_recorda=True)
    assert (
        rec.inspect(tmp_path / 'rejected').operations[0]['outputs']['rejection'][
            'argument'
        ]
        == 'water_runs'
    )


def test_record_water_screen(classified, monkeypatch, tmp_path):
    rec = pytest.importorskip('recorda')
    from bindingmt import water_screening

    _, result, report = classified
    monkeypatch.setenv('RECORDA_JOURNAL_DIR', str(tmp_path / 'private'))
    native = water_screening._geometry
    calls = []

    def count(*args):
        calls.append(1)
        return native(*args)

    monkeypatch.setattr(water_screening, '_geometry', count)
    with puw.context(standard_units=['pm', 'fs']):
        kwargs = dict(overlap_cutoff='203 pm', contact_cutoff='0.35 nm')
        expected = bmt.screen_water_sites(result, report, **kwargs)
        assert not (tmp_path / 'private').exists()
        actual, view = bmt.screen_water_sites(
            result, report, return_recorda=True, **kwargs
        )
    assert expected == actual and len(calls) == 2
    assert rec.inspect_operation(view.journal_path, view.operation_id) == view
    root = view.operations[0]
    assert root['name'] == 'bindingmt.screen_water_sites'
    assert root['parameters']['overlap_cutoff_angstrom'] == pytest.approx(2.03)
    assert root['parameters']['contact_cutoff_angstrom'] == pytest.approx(3.5)
    summary = root['outputs']['decision']
    assert summary['classification_sha256'] == expected['classification_sha256']
    assert summary['site_occurrences']['retained'] == 1
    assert 'nearest_ligand' not in json.dumps(root)
    with rec.session('parent', path=tmp_path / 'shared'):
        with rec.call('before'):
            pass
        _, borrowed = bmt.screen_water_sites(result, report, return_recorda=True)
    assert 'before' not in [op['name'] for op in borrowed.operations]
    with rec.session('failure', path=tmp_path / 'rejection'):
        with pytest.raises(ArgumentError):
            bmt.screen_water_sites(
                result, report, contact_cutoff='1 angstrom', return_recorda=True
            )
    assert (
        rec.inspect(tmp_path / 'rejection').operations[0]['outputs']['rejection'][
            'argument'
        ]
        == 'contact_cutoff'
    )


@pytest.fixture
def recovery_pair(setup, monkeypatch):
    if not hasattr(msm.form.string_pdbqt_text, 'read_hydrated_poses'):
        pytest.skip('Requires the MolSysMT hydrated reader')
    dry = bmt.dock(**request_case(setup, wet=False))
    wet = bmt.dock(**request_case(setup, wet=True))
    monkeypatch.setitem(sys.modules, 'vina', None)
    return dict(
        water_pairs={123: dict(dry=dry, water=wet)},
        water_method='hydrated',
        reference=puw.quantity([[100, 200, 300]], 'pm'),
        pose_atom_indices=[0],
        rmsd_cutoff='1 pm',
    )


def test_compare_hydrated_physical_ligand(recovery_pair):
    with puw.context(standard_units=['pm', 'fs']):
        result = bmt.compare_water_recovery(**recovery_pair)
    assert result['counts']['first'] == dict(
        both=1, dry_only=0, water_only=0, neither=0
    )
    assert result['counts']['best'] == result['counts']['first']
    assert result['counts']['dry']['short'] == result['counts']['water']['short'] == 1
    assert (
        result['conditions']['physical_sha256']
        == result['inputs']['dry']['partner_sha256']
    )
    assert result['seeds'][0]['dry']['first']['rmsd'] == pytest.approx(0)
    assert 'energy' not in result['seeds'][0]['water']
    assert result == json.loads(json.dumps(result, allow_nan=False))


def test_record_hydrated_recovery(recovery_pair, monkeypatch, tmp_path):
    rec = pytest.importorskip('recorda')
    monkeypatch.setenv('RECORDA_JOURNAL_DIR', str(tmp_path / 'private'))
    kwargs = dict(recovery_pair, return_recorda=True)
    result, view = bmt.compare_water_recovery(**kwargs)
    assert rec.inspect_operation(view.journal_path, view.operation_id) == view
    root = view.operations[0]
    assert root['outputs']['decision']['counts'] == result['counts']
    assert 'partner_sha256' not in json.dumps(root)
    with rec.session(
        'limited',
        path=tmp_path / 'limited',
        capture_policy=rec.CapturePolicy(outputs=False),
    ):
        native, view = bmt.compare_water_recovery(**kwargs)
        assert native == result and not view.operations[0]['outputs']


@pytest.mark.parametrize(
    'fault', ['grid', 'seed', 'raw', 'pose', 'rank', 'swapped', 'protocol']
)
def test_reject_ad4_pair_mismatches(recovery_pair, fault):
    pair = recovery_pair['water_pairs'][123]
    wet = pair['water']
    out = wet.provenance['backend_output']
    if fault == 'grid':
        out['autodock4']['maps']['grid']['spacing'] = None
    elif fault == 'seed':
        out['engine_info']['seed'] = 321
    elif fault == 'raw':
        out['autodock4']['raw_pdbqt'] += ' '
    elif fault == 'pose':
        wet.top_pose.coordinates[0, 0] += puw.quantity(1, 'angstrom')
    elif fault == 'rank':
        wet.top_pose.rank = 2
    elif fault == 'swapped':
        pair['water'], pair['dry'] = pair['dry'], pair['water']
    else:
        wet.protocol_info['parameters']['exhaustiveness'] = 2
    with pytest.raises(ArgumentError):
        bmt.compare_water_recovery(**recovery_pair)


def test_screen_recording_is_optional_and_respects_policy(
    classified, monkeypatch, tmp_path
):
    rec = pytest.importorskip('recorda')
    from bindingmt._private import recording
    from bindingmt._private.smonitor import LibraryNotFoundError

    _, result, report = classified
    expected = bmt.screen_water_sites(result, report)
    for label, policy in [
        ('ignored', rec.CapturePolicy(profiles=['other'])),
        ('limited', rec.CapturePolicy(outputs=False)),
    ]:
        with rec.session('owner', path=tmp_path / label, capture_policy=policy):
            out, view = bmt.screen_water_sites(result, report, return_recorda=True)
            assert out == expected
            if label == 'ignored':
                assert view.status == 'excluded_by_policy'
            else:
                assert not view.operations[0]['outputs']
    monkeypatch.setitem(sys.modules, 'recorda', None)
    assert bmt.screen_water_sites(result, report) == expected
    monkeypatch.setattr(recording, '_recording_provider', lambda: object())
    with pytest.raises(LibraryNotFoundError):
        bmt.screen_water_sites(result, report, return_recorda=True)
    with pytest.raises(ArgumentError):
        bmt.screen_water_sites(result, report, return_recorda=1)
