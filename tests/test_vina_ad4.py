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
