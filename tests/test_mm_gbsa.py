"""Receive and reopen the frozen three-frame OBC2/ACE control through the public API."""

import json
import shutil
import subprocess
import sys
from hashlib import sha256
from math import inf, nextafter
from pathlib import Path
from statistics import mean, stdev

import numpy as np
import pytest

import bindingmt as bmt
from bindingmt.exceptions import CapabilityMismatchError
from bindingmt.free_energy import (
    MMGBSAResult,
    estimate_mm_gbsa,
    validate_mm_gbsa_preparation,
)

DATA = Path(__file__).resolve().parents[1] / 'devguide/validation/data'
INPUTS = DATA / 'free_energy_reported_2026-12-02/inputs'
RECEIPT = DATA / 'free_energy_openmm_2026-12-01/receipt.json'
ROLES = ('complex', 'receptor', 'ligand')
TERMS = ('mm', 'gbsa', 'total')


def topology_paths(directory):
    return {role: directory / f'{role}.xml' for role in ROLES}


def rehash(record):
    body = {key: value for key, value in record.items() if key != 'content_sha256'}
    canonical = json.dumps(body, sort_keys=True, separators=(',', ':')).encode()
    record['content_sha256'] = sha256(canonical).hexdigest()


def test_estimator_requires_public_inheritance_check(monkeypatch):
    import molsysmt as msm

    monkeypatch.setattr(
        msm.molecular_mechanics,
        'import_amber_model',
        lambda *_args, **_kwargs: None,
        raising=False,
    )
    monkeypatch.delattr(
        msm.molecular_mechanics, 'compare_amber_parameter_inheritance', raising=False
    )
    preparation = json.loads((INPUTS / 'preparation.json').read_text())
    preparation['model_format'] = 'amber_prmtop'
    with pytest.raises(CapabilityMismatchError, match='parameter inheritance'):
        estimate_mm_gbsa(
            INPUTS / 'carrier.h5msm',
            topologies=topology_paths(INPUTS),
            preparation=preparation,
            structure_indices=[0],
            experimental=True,
        )


@pytest.fixture
def arguments():
    manifest = json.loads((INPUTS / 'preparation.json').read_text())
    content = RECEIPT.read_bytes()
    ref = manifest['evidence_refs']['model']
    assert sha256(content).hexdigest() == ref['sha256']
    report = json.loads(content)['synthetic']
    structures = [2, 1, 0]
    frames = []
    for index in structures:
        energies = report['frames'][index]['system_energies_kj_per_mol']
        frames.append(
            {
                'structure_index': index,
                'chemical_state_index': 0,
                'systems': {
                    role: {'unit': 'kJ/mol', **terms}
                    for role, terms in energies.items()
                },
            }
        )
    return dict(
        preparation=manifest,
        structure_indices=structures,
        frames=frames,
        evaluator={
            'name': 'OpenMM',
            'platform': report['platform'],
            'version': report['openmm'],
            'energy_ref': ref,
        },
        population=report['fixture'],
        experimental=True,
    )


def test_signed_components_reversed_frames_and_relocation(arguments, tmp_path):
    arguments['frames'][0]['pose_ref'] = {'id': 'source-pose', 'sha256': 'ab' * 32}
    result = MMGBSAResult.from_components(**arguments)
    record = result.to_dict()
    expected = json.loads(RECEIPT.read_text())['synthetic']['frames'][::-1]
    assert [row['structure_index'] for row in record['frames']] == [2, 1, 0]
    assert record['origin'] == 'reported_components'
    assert record['producer'] == {'name': 'BindingMT', 'version': bmt.__version__}
    assert record['endpoint']['standard_state_correction'] == 'omitted'
    assert record['frames'][0]['pose_ref'] == arguments['frames'][0]['pose_ref']
    for term in TERMS:
        values = [frame['delta_kj_per_mol'][term] for frame in expected]
        assert [
            frame['difference'][term] for frame in record['frames']
        ] == pytest.approx(values, abs=1e-12)
        assert record['summary']['mean'][term] == pytest.approx(mean(values), abs=1e-12)
        assert record['summary']['sample_standard_deviation'][term] == pytest.approx(
            stdev(values), abs=1e-12
        )
    assert record['summary']['uncertainty_of_mean'] == 'unassessed'

    new = tmp_path / 'moved'
    shutil.copytree(INPUTS, new)
    models = topology_paths(new)
    verification = result.verify_inputs(new / 'carrier.h5msm', topologies=models)
    assert verification == {
        'preparation_sha256': record['preparation_sha256'],
        'structure_indices': [2, 1, 0],
        'chemical_state_index': 0,
        'carrier_atom_indices': {'complex': [1, 0], 'receptor': [1], 'ligand': [0]},
    }
    with pytest.raises(bmt.exceptions.ArgumentError, match='receptor'):
        result.verify_inputs(
            new / 'carrier.h5msm', topologies={**models, 'receptor': models['ligand']}
        )
    with pytest.raises(FileNotFoundError):
        result.verify_inputs(new / 'missing.h5msm', topologies=models)
    arguments['preparation']['atom_maps'].clear()
    assert result.copy().to_dict() == record


def test_energy_unit_and_single_structure(arguments):
    arguments['frames'] = arguments['frames'][-1:]
    arguments['structure_indices'] = np.array([0], dtype=np.int64)
    frame = arguments['frames'][0]
    for block in frame['systems'].values():
        for term in TERMS:
            block[term] /= 4.184
        block['unit'] = 'kcal/mol'
    with bmt.pyunitwizard.context(standard_units=['kcal/mol']):
        record = MMGBSAResult.from_components(**arguments).to_dict()
    assert record['frames'][0]['difference']['unit'] == 'kJ/mol'
    assert record['summary']['mean']['total'] == pytest.approx(
        -0.8532106050778481, abs=1e-12
    )
    assert record['summary']['sample_standard_deviation'] is None


def test_cancellation_exposes_inconsistent_reported_total(arguments):
    systems = arguments['frames'][0]['systems']
    for role, mm in zip(ROLES, [1e12, 1e12, 0.0]):
        systems[role] = {'unit': 'kJ/mol', 'mm': mm, 'gbsa': 0.0, 'total': mm}
    systems['complex']['total'] += 0.25
    with pytest.raises(
        bmt.exceptions.ArgumentError, match='independently subtracted total'
    ):
        MMGBSAResult.from_components(**arguments)


def test_preparation_must_declare_the_qualified_profile(arguments):
    arguments['preparation']['endpoint_profile'] = 'OBC1'
    with pytest.raises(bmt.exceptions.ArgumentError, match='OBC2/ACE'):
        MMGBSAResult.from_components(**arguments)


def test_live_molsysmt_components_match_frozen_reference(arguments):
    import molsysmt as msm

    mm = pytest.importorskip('openmm')
    models = topology_paths(INPUTS)
    admission = validate_mm_gbsa_preparation(
        INPUTS / 'carrier.h5msm',
        topologies=models,
        preparation=arguments['preparation'],
        structure_indices=arguments['structure_indices'],
        experimental=True,
    )
    source = msm.h5msm.read(str(INPUTS / 'carrier.h5msm'))
    contexts = {
        role: msm.convert(
            mm.XmlSerializer.deserialize(path.read_text()),
            to_form='openmm.Context',
            platform='Reference',
        )
        for role, path in models.items()
    }
    frozen = json.loads(RECEIPT.read_text())['synthetic']['frames']
    for frame in arguments['frames']:
        index = frame['structure_index']
        for role, context in contexts.items():
            xyz = msm.get(
                source,
                element='atom',
                selection=admission['carrier_atom_indices'][role],
                structure_indices=[index],
                coordinates=True,
            )
            msm.set(context, element='atom', coordinates=xyz)
            terms = msm.molecular_mechanics.get_potential_energy(
                context, decomposition=True
            )
            total = msm.molecular_mechanics.get_potential_energy(context)
            energies = {
                'mm': terms['NonbondedForce'],
                'gbsa': terms['GBSAOBCForce'],
                'total': total,
            }
            values = {
                term: bmt.pyunitwizard.get_value(
                    value, to_unit='kJ/mol', value_type=float
                )
                for term, value in energies.items()
            }
            assert values == pytest.approx(
                frozen[index]['system_energies_kj_per_mol'][role], rel=0, abs=2e-6
            )
            frame['systems'][role] = {'unit': 'kJ/mol', **values}
    live_bytes = json.dumps(
        arguments['frames'], sort_keys=True, allow_nan=False
    ).encode()
    arguments['evaluator'] = {
        'name': 'MolSysMT / OpenMM',
        'version': f'{msm.__version__} / {mm.__version__}',
        'platform': 'Reference',
        'energy_ref': {
            'id': 'live component rows',
            'sha256': sha256(live_bytes).hexdigest(),
        },
    }
    endpoint = MMGBSAResult.from_components(**arguments).to_dict()
    for frame in endpoint['frames']:
        expected = frozen[frame['structure_index']]['delta_kj_per_mol']
        assert {term: frame['difference'][term] for term in TERMS} == pytest.approx(
            expected, rel=0, abs=2e-6
        )


@pytest.mark.parametrize(
    'error',
    [
        'missing',
        'order',
        'state',
        'duplicate',
        'empty',
        'unit',
        'sum',
        'nonfinite',
        'bool',
        'opt_in',
        'pose',
    ],
)
def test_inconsistent_energy_inputs(arguments, error):
    first = arguments['frames'][0]
    if error == 'missing':
        del first['systems']['ligand']
    elif error == 'order':
        arguments['frames'].reverse()
    elif error == 'state':
        first['chemical_state_index'] = 1
    elif error == 'duplicate':
        arguments['structure_indices'] = [2, 2, 0]
    elif error == 'empty':
        arguments.update(structure_indices=[], frames=[])
    elif error == 'unit':
        first['systems']['complex']['unit'] = 'nm'
    elif error == 'sum':
        first['systems']['complex']['total'] += 1
    elif error == 'nonfinite':
        first['systems']['complex']['mm'] = float('nan')
    elif error == 'bool':
        first['systems']['receptor']['mm'] = False
    elif error == 'pose':
        first['pose_ref'] = {'id': 'source', 'sha256': 'unknown'}
    else:
        arguments['experimental'] = False
    with pytest.raises(bmt.exceptions.ArgumentError):
        MMGBSAResult.from_components(**arguments)


@pytest.mark.parametrize(
    'error', ['overlap', 'unmapped_particle', 'frame', 'state', 'carrier_digest']
)
def test_preparation_checks(arguments, error):
    manifest = arguments['preparation']
    structures = [2, 0]
    if error == 'overlap':
        manifest['atom_maps']['receptor'] = manifest['atom_maps']['ligand']
    elif error == 'unmapped_particle':
        manifest['atom_maps']['complex'].update(
            output_to_source_atom_indices=[1, -1], source_to_output_atom_indices=[-1, 0]
        )
    elif error == 'frame':
        structures = [3]
    elif error == 'state':
        manifest['chemical_state_index'] = 1
    else:
        manifest['input_sha256']['carrier'] = 'ab' * 32
    with pytest.raises(bmt.exceptions.ArgumentError):
        validate_mm_gbsa_preparation(
            INPUTS / 'carrier.h5msm',
            topologies=topology_paths(INPUTS),
            preparation=manifest,
            structure_indices=structures,
            experimental=True,
        )


def test_modified_carrier_states_and_coordinates(arguments, tmp_path):
    import molsysmt as msm

    manifest = arguments['preparation']
    source = msm.h5msm.read(str(INPUTS / 'carrier.h5msm'))
    other = source.chemical_states.append_state()
    msm.set(source, structure_indices=[1], structure_chemical_state_index=[other])
    xyz = np.zeros((1, 2, 3))
    xyz[0, 1, 0] = np.nan
    msm.set(
        source,
        element='atom',
        structure_indices=[2],
        coordinates=bmt.pyunitwizard.quantity(xyz, 'nm'),
    )
    changed = tmp_path / 'changed.h5msm'
    msm.h5msm.write(source, changed, format_version='1.0')
    manifest['input_sha256']['carrier'] = sha256(changed.read_bytes()).hexdigest()
    for structures, message in [
        ([0, 1], 'chemical state'),
        ([0, 2], 'finite positions'),
    ]:
        with pytest.raises(bmt.exceptions.ArgumentError, match=message):
            validate_mm_gbsa_preparation(
                changed,
                topologies=topology_paths(INPUTS),
                preparation=manifest,
                structure_indices=structures,
                experimental=True,
            )


@pytest.mark.parametrize(
    'field', ['difference', 'summary', 'unit', 'preparation', 'entropy', 'axis']
)
def test_rehashed_inconsistent_record(arguments, field):
    record = MMGBSAResult.from_components(**arguments).to_dict()
    if field == 'difference':
        record['frames'][0]['difference']['gbsa'] += 1
    elif field == 'summary':
        record['summary']['sample_standard_deviation']['total'] = False
    elif field == 'unit':
        record['frames'][0]['systems']['complex']['unit'] = 'kilojoule/mole'
    elif field == 'preparation':
        record['preparation_sha256'] = 'ab' * 32
    elif field == 'entropy':
        record['endpoint']['solute_entropy'] = 'included'
    else:
        record['structure_indices'].reverse()
    rehash(record)
    with pytest.raises(bmt.exceptions.ArgumentError):
        MMGBSAResult.from_dict(record, experimental=True)


def test_reader_preserves_original_roundoff_and_digest(arguments):
    record = MMGBSAResult.from_components(**arguments).to_dict()
    record['producer']['version'] = '0.5.0.dev1'
    average = record['summary']['mean']
    average['total'] = nextafter(average['total'], inf)
    rehash(record)
    assert MMGBSAResult.from_dict(record, experimental=True).to_dict() == record


def test_read_first_archived_endpoint():
    path = INPUTS.parent / 'endpoint.json'
    report = MMGBSAResult.read(path, experimental=True).to_dict()
    assert (
        report['content_sha256']
        == 'b8f783940040851840894817e954d130582e7c93d6487d2b1184f015f6998200'
    )
    assert report['producer'] == {'name': 'BindingMT', 'version': '0.4.0+3.gf0ce7e8a'}
    assert report['structure_indices'] == [2, 1, 0]
    assert report['summary']['mean']['total'] == pytest.approx(
        -0.3794156893894088, abs=1e-14
    )


def test_detached_read_without_engine(arguments, tmp_path):
    result = MMGBSAResult.from_components(**arguments)
    path = tmp_path / 'endpoint.json'
    result.save(path)
    with pytest.raises(FileExistsError):
        result.save(path)
    with pytest.raises(bmt.exceptions.ArgumentError):
        MMGBSAResult.read(path)
    check = """
import importlib.abc
import sys
from pathlib import Path

class MissingOpenMM(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        if fullname.split('.')[0] in ('openmm', 'simtk'):
            raise ModuleNotFoundError(fullname, name=fullname)

sys.meta_path.insert(0, MissingOpenMM())
sys.path.insert(0, sys.argv[1])
from bindingmt.free_energy import MMGBSAResult
snapshot = MMGBSAResult.read('endpoint.json', experimental=True)
assert snapshot.record_id == sys.argv[2]
assert snapshot.to_dict()['structure_indices'] == [2, 1, 0]
assert 'openmm' not in sys.modules
"""
    root = Path(bmt.__file__).resolve().parent.parent
    subprocess.run(
        [sys.executable, '-I', '-B', '-c', check, str(root), result.record_id],
        check=True,
        cwd=tmp_path,
    )
    path.write_text('{"format": 1, "format": 2}')
    with pytest.raises(bmt.exceptions.ArgumentError, match='Duplicate'):
        MMGBSAResult.read(path, experimental=True)


@pytest.fixture
def evaluated_amber(tmp_path):
    from zipfile import ZipFile

    control = DATA / 'free_energy_lysozyme_relaxation_2026-12-02'
    with ZipFile(control / 'live-endpoint.zip') as archive:
        result = json.loads(archive.read('source/endpoint.json'))
    with ZipFile(control / 'relaxation.zip') as archive:
        carrier = tmp_path / 'series.h5msm'
        carrier.write_bytes(archive.read(carrier.name))
    paths = {role: tmp_path / f'{role}.prmtop' for role in ROLES}
    with ZipFile(
        DATA / 'free_energy_lysozyme_positive_2026-12-02/positive.zip'
    ) as archive:
        for path in paths.values():
            path.write_bytes(archive.read(path.name))
    return result, carrier, paths


@pytest.mark.parametrize('changed', ['map', 'digest'])
def test_evaluated_amber_rejects_rehashed_map_conflict(evaluated_amber, changed):
    record, _, _ = evaluated_amber
    MMGBSAResult(record, experimental=True)
    if changed == 'map':
        mapping = record['preparation']['atom_maps']['ligand']
        output = mapping['output_to_source_atom_indices']
        reverse = mapping['source_to_output_atom_indices']
        i, j = output[:2]
        output[:2] = [j, i]
        reverse[i], reverse[j] = 1, 0
        record['preparation_sha256'] = sha256(
            json.dumps(
                record['preparation'], sort_keys=True, separators=(',', ':')
            ).encode()
        ).hexdigest()
    else:
        record['amber_evidence']['models']['ligand']['atom_map_sha256'] = '3' * 64
    rehash(record)
    with pytest.raises(bmt.exceptions.ArgumentError, match='ordered ligand map'):
        MMGBSAResult(record, experimental=True)


def test_evaluated_amber_reimports_three_models_without_scoring(
    evaluated_amber, monkeypatch
):
    import molsysmt as msm

    record, carrier, paths = evaluated_amber

    def no_scoring(*args, **kwargs):
        pytest.fail('Verifying evidence must not evaluate energies')

    monkeypatch.setattr(msm.molecular_mechanics, 'get_potential_energy', no_scoring)
    obj = MMGBSAResult(record, experimental=True)
    admission = obj.verify_inputs(carrier, topologies=paths)
    assert admission['structure_indices'] == record['structure_indices']
    record['amber_evidence']['models']['ligand']['system_sha256'] = '3' * 64
    rehash(record)
    altered = MMGBSAResult(record, experimental=True)
    with pytest.raises(bmt.exceptions.ArgumentError, match='reimported ligand'):
        altered.verify_inputs(carrier, topologies=paths)


def test_evaluated_amber_reference_frame(evaluated_amber):
    record, carrier, paths = evaluated_amber
    result = estimate_mm_gbsa(
        carrier,
        topologies=paths,
        preparation=record['preparation'],
        structure_indices=record['structure_indices'][:1],
        experimental=True,
    )
    actual = result.to_dict()['frames'][0]
    for role in ROLES:
        for term in TERMS:
            assert actual['systems'][role][term] == pytest.approx(
                record['frames'][0]['systems'][role][term], rel=0, abs=1e-6
            )
