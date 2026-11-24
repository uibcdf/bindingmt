"""Actual observations become separate, source-scoped hypotheses only explicitly."""

import builtins
import json
import socket
import subprocess
from copy import deepcopy
from pathlib import Path

import molsysmt as msm
import pytest
import pyunitwizard as puw
from argdigest import UnknownArgumentError

import bindingmt as bmt
from bindingmt._private.interface_records import _digest
from bmt_test_support import footprint_site_case
from bmt_test_support.footprint_site_case import declare, native_footprint
from bmt_test_support.pisa_case import RECORDS, source, verify_records

SITE_RECORDS = (
    Path(footprint_site_case.__file__).resolve().parents[1]
    / 'tests/data/site_footprint_compat/20261115'
)


def forbidden(*args, **kwargs):
    raise AssertionError('Interpretation attempted molecular/provider/asset work')


def block_optional_owners(monkeypatch):
    original = builtins.__import__

    def guard(name, *args, **kwargs):
        if name.split('.')[0] in {'topomt', 'pharmacophoremt', 'vina', 'molsysviewer'}:
            raise AssertionError('Interpretation imported an optional owner')
        return original(name, *args, **kwargs)

    monkeypatch.setattr(builtins, '__import__', guard)
    monkeypatch.setattr(subprocess, 'Popen', forbidden)
    monkeypatch.setattr(socket.socket, 'connect', forbidden)


def block_execution(monkeypatch):
    block_optional_owners(monkeypatch)
    for name in ('get', 'set', 'select', 'copy', 'convert', 'extract'):
        monkeypatch.setattr(msm, name, forbidden)
    monkeypatch.setattr(msm.h5msm, 'read', forbidden)
    monkeypatch.setattr(msm.structure, 'get_contacts', forbidden)


@pytest.mark.parametrize('remapped', [False, True])
@pytest.mark.parametrize('participant,expected', [('region', [2]), ('partner', [3])])
def test_actual_native_original_source_axis_and_direct_parent(
    remapped, participant, expected, monkeypatch, tmp_path
):
    original, interface, footprint = native_footprint(
        remapped=remapped, participant=participant
    )
    before = footprint.to_dict()
    parent = interface.to_dict()
    with monkeypatch.context() as patch:
        block_execution(patch)
        site = declare(footprint, name='Observed-members hypothesis')
        record = site.to_dict()
        assert record['format_version'] == '0.5'
        assert record['views'][0]['payload']['source_indices'] == expected
        assert record['definition']['scope']['source_structure_indices'] == [1]
        assert record['definition']['scope']['chemical_state_indices'] == [None]
        assert record['derivation']['parents'] == [
            {key: before[key] for key in ('record_id', 'content_sha256')}
        ]
        assert record['derivation']['kind'] == 'footprint_interpretation'
        assert site.record_id not in {footprint.record_id, interface.record_id}
        assert site.footprint_origin['record'] == before
        assert site.inspect()['binding_support'] == 'unknown'
        assert site.inspect()['evidence_count'] == 1
        assert site.inspect()['annotation_count'] == 0
        assert '1 attributed observations' in site.describe()
        assert (
            site.inspect()['footprint_origin']['current_assessment'] == 'not_performed'
        )
        assert site.inspect()['molecular_resolution'] == 'not_performed'
        site.save(tmp_path / 'S.json')
        assert (
            bmt.BindingSite.read(tmp_path / 'S.json', experimental=True).to_dict()
            == record
            == site.copy().to_dict()
        )
    # Molecular use is a separate fresh operation on the new declared hypothesis.
    region = site.resolve_region(original, structure_index=1)
    assert region['projection']['exported_target_atom_indices'] == expected
    box = site.to_search_domain(
        original, method='enclosing_box', padding='0.1 nm', structure_index=1
    )
    assert bmt.BoxRegion.from_dict(box.to_dict()).to_dict() == box.to_dict()
    assert footprint.to_dict() == before and interface.to_dict() == parent
    if remapped:
        assert before['calculation']['context']['structure_index'] == 0
        assert (
            before['footprint']['source_atom_indices']
            != before['footprint']['local_atom_indices']
        )


@pytest.mark.parametrize('name', ['F-A.json', 'F-B.json', 'F-mixed.json'])
@pytest.mark.parametrize(
    'form,units',
    [('pint', ['nm', 'ps']), ('pint', ['pm', 'fs']), ('unyt', ['pm', 'fs'])],
)
def test_actual_owner_derived_corpus_stays_exact_without_optional_imports(
    name, form, units, monkeypatch, tmp_path
):
    verify_records()
    raw = (RECORDS / name).read_bytes()
    with puw.context(default_form=form, default_parser='pint', standard_units=units):
        before = puw.configure.report()
        block_execution(monkeypatch)
        footprint = bmt.ContactFootprint.read(RECORDS / name, experimental=True)
        site = declare(footprint)
        assert site.footprint_origin['record'] == json.loads(raw)
        assert (
            site.views[0]['payload']['source_indices'] == footprint.source_atom_indices
        )
        assert site.inspect()['definition_scope']['source_structure_indices'] == [0]
        assert site.inspect()['definition_scope']['chemical_state_indices'] == [None]
        assert (
            site.inspect()['footprint_origin']['historical_context']
            == footprint.summary()['context']
        )
        site.save(tmp_path / 'S.json')
        assert (
            bmt.BindingSite.read(tmp_path / 'S.json', experimental=True).to_dict()
            == site.to_dict()
        )
        assert puw.configure.report() == before
    assert (RECORDS / name).read_bytes() == raw


@pytest.mark.parametrize(
    'label,participant,center_nm,lengths_nm',
    [
        ('A', 'A', [0.045, 0.045, 0.555], [0.53, 0.29, 1.31]),
        ('B', 'B', [0.070, 0.430, 0.555], [0.34, 0.34, 1.31]),
        ('mixed', 'A', [0.045, 0.045, 0.555], [0.53, 0.29, 1.31]),
    ],
)
def test_saved_reported_site_applies_to_original_native_source(
    label, participant, center_nm, lengths_nm, monkeypatch
):
    # These bounds come from the original PDB coordinates and independent axes.
    expected = verify_records()['independent_expectations']['other_bonds'][participant]
    path = SITE_RECORDS / f'S-reported-{label}.json'
    original = path.read_bytes()
    system = source()
    with monkeypatch.context() as patch:
        block_optional_owners(patch)
        monkeypatch.setattr(msm.structure, 'get_contacts', forbidden)
        site = bmt.BindingSite.read(path, experimental=True)

        region = site.resolve_region(system, structure_index=0)
        assert region['projection']['exported_target_atom_indices'] == expected
        assert region['definition_ref'] == site.definition_ref
        box = site.to_search_domain(
            system, method='enclosing_box', structure_index=0, padding='0.1 nm'
        )
        assert puw.get_value(box.center, to_unit='nm') == pytest.approx(center_nm)
        assert puw.get_value(box.lengths, to_unit='nm') == pytest.approx(lengths_nm)
        assert box.derivation['assurance']['current_finding'] == 'not_assessed'

    block_execution(monkeypatch)
    assert bmt.BindingSite.region_from_dict(region, experimental=True) == region
    assert bmt.BoxRegion.from_dict(box.to_dict()).to_dict() == box.to_dict()
    assert site.to_dict() == json.loads(original)
    assert path.read_bytes() == original


def test_native_and_reported_empty_observations_cannot_create_an_observed_site(
    monkeypatch,
):
    _, _, native = native_footprint(structure=2)
    reported = bmt.ContactFootprint.read(RECORDS / 'F-empty.json', experimental=True)
    block_execution(monkeypatch)
    for footprint in [native, reported]:
        before = footprint.to_dict()
        with pytest.raises(bmt.exceptions.ArgumentError) as caught:
            declare(footprint)
        assert caught.value.extra['arg_name'] == 'footprint'
        assert footprint.to_dict() == before


@pytest.mark.parametrize(
    'field,value',
    [
        ('claim', None),
        ('claim', ''),
        ('claim', 3),
        ('reason', None),
        ('reason', ' '),
        ('reason', True),
        ('source', {'owner': 'caller', 'id': 'different'}),
    ],
)
def test_interpretation_and_source_are_explicit(field, value, monkeypatch):
    footprint = bmt.ContactFootprint.read(RECORDS / 'F-A.json', experimental=True)
    block_execution(monkeypatch)
    with pytest.raises(bmt.exceptions.ArgumentError):
        declare(footprint, **{field: value})


def test_unadmitted_scope_override_cannot_broaden_the_observation():
    footprint = bmt.ContactFootprint.read(RECORDS / 'F-A.json', experimental=True)
    with pytest.raises(UnknownArgumentError):
        declare(footprint, structure_indices=[0, 1])


def test_revision_retains_original_interpretation_and_never_rewrites_footprint(
    monkeypatch,
):
    footprint = bmt.ContactFootprint.read(RECORDS / 'F-mixed.json', experimental=True)
    before = footprint.to_dict()
    original = declare(footprint)
    origin = original.footprint_origin
    block_execution(monkeypatch)
    revised = original.with_definition(
        claim='A revised hypothesis over the same observed members',
        criterion={'kind': 'caller_interpretation'},
        reason='Explicitly revise the interpretation, retaining original evidence',
    )
    annotated = revised.with_evidence(
        key='note',
        source={'owner': 'caller', 'id': 'note'},
        observation={'text': 'A separate annotation'},
        attribution={'author': 'caller'},
    )
    assert annotated.footprint_origin == revised.footprint_origin == origin
    assert annotated.inspect()['evidence_count'] == 2
    assert annotated.inspect()['annotation_count'] == 1
    assert (
        revised.to_dict()['derivation']['parents'][0]['record_id'] == original.record_id
    )
    assert (
        annotated.to_dict()['derivation']['parents'][0]['record_id']
        == revised.record_id
    )
    assert (
        original.footprint_origin['interpretation']['claim']
        != revised.to_dict()['definition']['claim']
    )
    detached = annotated.footprint_origin
    detached['record']['footprint']['source_atom_indices'].clear()
    assert annotated.footprint_origin == origin and footprint.to_dict() == before


@pytest.mark.parametrize(
    'mutation',
    [
        'no_origin',
        'bad_origin',
        'empty',
        'member',
        'local_axis',
        'source',
        'scope',
        'state',
        'parent',
        'reason',
        'claim',
        'criterion',
        'old_version',
        'bool_member',
    ],
)
def test_resealed_contradictory_site_origins_refuse(mutation):
    footprint = bmt.ContactFootprint.read(RECORDS / 'F-A.json', experimental=True)
    record = declare(footprint).to_dict()
    if mutation == 'no_origin':
        del record['footprint_origin']
    elif mutation == 'bad_origin':
        record['footprint_origin'] = None
    elif mutation == 'empty':
        record['footprint_origin']['record'] = bmt.ContactFootprint.read(
            RECORDS / 'F-empty.json', experimental=True
        ).to_dict()
    elif mutation == 'member':
        record['views'][0]['payload']['source_indices'][0] = 4
    elif mutation == 'local_axis':
        record['views'][0]['payload']['index_space'] = 'local_atom_index'
    elif mutation == 'source':
        record['context']['source']['id'] = 'different'
    elif mutation == 'scope':
        record['definition']['scope']['source_structure_indices'] = [1]
        record['views'][0]['scope']['source_structure_indices'] = [1]
    elif mutation == 'state':
        record['definition']['scope']['chemical_state_indices'] = [0]
        record['views'][0]['scope']['chemical_state_indices'] = [0]
    elif mutation == 'parent':
        record['derivation']['parents'][0]['content_sha256'] = 'a' * 64
    elif mutation == 'reason':
        record['derivation']['reason'] = 'different'
    elif mutation == 'claim':
        record['definition']['claim'] = 'different'
    elif mutation == 'criterion':
        record['definition']['criterion']['footprint_ref']['record_id'] = 'different'
    elif mutation == 'old_version':
        record['format_version'] = '0.2'
    else:
        record['views'][0]['payload']['source_indices'][0] = False
    record['content_sha256'] = _digest(record)
    before = deepcopy(record)
    with pytest.raises(bmt.exceptions.ArgumentError):
        bmt.BindingSite.from_dict(record, experimental=True)
    assert record == before


@pytest.mark.parametrize(
    'error',
    [
        MemoryError('controlled'),
        OSError(12, 'controlled'),
        KeyboardInterrupt('controlled'),
        SystemExit(2),
    ],
)
def test_original_reader_resource_and_process_failures_keep_identity(
    error, monkeypatch
):
    footprint = bmt.ContactFootprint.read(RECORDS / 'F-A.json', experimental=True)

    def fail(*args, **kwargs):
        raise error

    monkeypatch.setattr(bmt.ContactFootprint, 'from_dict', fail)
    before = footprint.to_dict()
    with pytest.raises(type(error)) as caught:
        declare(footprint)
    assert caught.value is error and footprint.to_dict() == before


def test_sorted_json_opt_in_and_exclusive_save_preserve_typed_origin(tmp_path):
    footprint = bmt.ContactFootprint.read(RECORDS / 'F-A.json', experimental=True)
    site = declare(footprint)
    path = tmp_path / 'S.json'
    site.save(path)
    raw = path.read_bytes()
    with pytest.raises(FileExistsError):
        site.save(path)
    assert path.read_bytes() == raw
    with pytest.raises(bmt.exceptions.ArgumentError):
        bmt.BindingSite.read(path)
    path.write_text(json.dumps(site.to_dict(), sort_keys=True))
    assert bmt.BindingSite.read(path, experimental=True).to_dict() == site.to_dict()


def test_larger_unqualified_origin_is_refused_without_losing_it():
    _, _, footprint = native_footprint()
    record = footprint.to_dict()
    # Explicitly derived software-size control; no original producer relabelling.
    record['calculation']['context']['authored_size_control'] = 'x' * (2 * 1024**2)
    record['content_sha256'] = _digest(record)
    larger = bmt.ContactFootprint.from_dict(record, experimental=True)
    before = larger.to_dict()
    with pytest.raises(bmt.exceptions.ArgumentError):
        declare(larger)
    assert larger.to_dict() == before


@pytest.mark.parametrize(
    'label',
    ['native', 'mapped', 'reported-A', 'reported-B', 'reported-mixed', 'revised'],
)
@pytest.mark.parametrize(
    'form,units',
    [('pint', ['nm', 'ps']), ('pint', ['pm', 'fs']), ('unyt', ['pm', 'fs'])],
)
def test_frozen_actual_site_records_read_with_exact_original_origin(
    label, form, units, monkeypatch, tmp_path
):
    expected = json.loads((SITE_RECORDS / f'S-{label}.json').read_text())
    with puw.context(default_form=form, default_parser='pint', standard_units=units):
        policy = puw.configure.report()
        block_execution(monkeypatch)
        site = bmt.BindingSite.read(SITE_RECORDS / f'S-{label}.json', experimental=True)
        assert site.to_dict() == expected == site.copy().to_dict()
        if label in ('native', 'mapped'):
            assert site.views[0]['payload']['source_indices'] == [2]
            assert site.footprint_origin['record'] == json.loads(
                (SITE_RECORDS / f'F-{label}.json').read_text()
            )
        else:
            original_label = 'mixed' if label == 'revised' else label.split('-', 1)[1]
            assert site.footprint_origin['record'] == json.loads(
                (RECORDS / f'F-{original_label}.json').read_text()
            )
        site.save(tmp_path / 'S.json')
        assert (
            bmt.BindingSite.read(tmp_path / 'S.json', experimental=True).to_dict()
            == expected
        )
        assert puw.configure.report() == policy


def test_new_interpreter_version_does_not_relabel_original_footprint(monkeypatch):
    footprint = bmt.ContactFootprint.read(RECORDS / 'F-A.json', experimental=True)
    before = footprint.to_dict()
    monkeypatch.setattr(bmt, '__version__', 'controlled-new-interpreter')
    site = declare(footprint)
    assert (
        site.to_dict()['producer']['bindingmt_version'] == 'controlled-new-interpreter'
    )
    assert site.footprint_origin['record'] == before == footprint.to_dict()


def test_revised_site_cannot_reuse_its_original_footprint_identity():
    footprint = bmt.ContactFootprint.read(RECORDS / 'F-A.json', experimental=True)
    site = declare(footprint).with_definition(
        claim='Revised interpretation',
        criterion={'kind': 'caller_interpretation'},
        reason='Keep the contact origin while revising its interpretation',
    )
    record = site.to_dict()
    record['record_id'] = footprint.record_id
    record['content_sha256'] = _digest(record)
    with pytest.raises(bmt.exceptions.ArgumentError):
        bmt.BindingSite.from_dict(record, experimental=True)


@pytest.mark.parametrize(
    'site_file,interface_path',
    [
        ('S-native.json', SITE_RECORDS / 'I-native.json'),
        ('S-reported-A.json', RECORDS / 'I-positive.json'),
    ],
)
@pytest.mark.parametrize('ancestor_kind', ['footprint', 'interface'])
@pytest.mark.parametrize(
    'operation,field',
    [
        ('interpretation', 'record_id'),
        ('revision', 'record_id'),
        ('annotation', 'record_id'),
        ('revision', 'derivation'),
        ('annotation', 'derivation'),
        ('annotation', 'evidence'),
    ],
)
def test_site_05_rejects_known_non_site_lineage(
    site_file, interface_path, ancestor_kind, operation, field, monkeypatch
):
    site = bmt.BindingSite.read(SITE_RECORDS / site_file, experimental=True)
    reference_fields = ('record_id', 'content_sha256')
    footprint = site.footprint_origin['record']
    interface = json.loads(interface_path.read_text())
    assert interface['record_id'] == footprint['parent_record_id']
    ancestor = footprint if ancestor_kind == 'footprint' else interface
    reference = {key: ancestor[key] for key in reference_fields}
    if operation == 'revision':
        site = site.with_definition(
            claim='Revised interpretation',
            criterion={'kind': 'caller_interpretation'},
            reason='Reassess the same contact evidence',
        )
    elif operation == 'annotation':
        site = site.with_evidence(
            key='note',
            source={'owner': 'caller', 'id': 'note'},
            observation={'text': 'An independent annotation'},
            attribution={'author': 'caller'},
        )

    block_execution(monkeypatch)
    record = site.to_dict()
    restored = bmt.BindingSite.from_dict(record, experimental=True)
    assert restored.to_dict() == record
    if field == 'record_id':
        record['record_id'] = ancestor['record_id']
    elif field == 'derivation':
        record['derivation']['parents'] = [reference]
    else:
        record['evidence'][0]['original_claim_ref'] = {
            **reference,
            'definition_key': 'definition',
        }
    # An existing self-reference check takes precedence on the first interpretation.
    invalid_field = (
        'reference'
        if record['derivation']['parents'][0]['record_id'] == record['record_id']
        else field
    )
    record['content_sha256'] = _digest(record)
    before = deepcopy(record)
    with pytest.raises(bmt.exceptions.ArgumentError) as caught:
        bmt.BindingSite.from_dict(record, experimental=True)
    assert caught.value.extra['arg_name'] == invalid_field
    assert record == before
