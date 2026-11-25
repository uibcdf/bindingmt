"""BindingMT receiving of the exact owner-admitted saved pocket."""

import hashlib
import json
import os
import subprocess
import sys
from dataclasses import replace
from pathlib import Path
from zipfile import ZipFile

import molsysmt as msm
import numpy as np
import pytest
import pyunitwizard as puw

import bindingmt as bmt
from bindingmt._private.interface_records import _digest
from bmt_test_support.pdbqt_fixtures import MINIMAL_LIG_PDBQT

ARCHIVE = (
    Path(__file__).resolve().parents[2]
    / 'topomt/devguide/pocketeer/evidence/pocketeer_saved_output_public_receptor_20261106.zip'
)
ARCHIVE_SHA = 'a795eb8778f861ddff39e1cfc86284b87c6c819b1b53b788ffb33865a413f1cb'


@pytest.fixture(scope='module')
def original(tmp_path_factory):
    topomt = pytest.importorskip('topomt')
    archive = Path(os.environ.get('BINDINGMT_TOPOMT_POCKET_ARCHIVE', ARCHIVE))
    if not archive.is_file():
        pytest.skip('The exact TopoMT #73 owner archive is not available.')
    assert hashlib.sha256(archive.read_bytes()).hexdigest() == ARCHIVE_SHA
    folder = tmp_path_factory.mktemp('original-pocket')
    paths = [folder / name for name in ('source.h5msm', 'original.zip')]
    with ZipFile(archive) as frozen:
        for path in paths:
            path.write_bytes(frozen.read(f'structural-control/{path.name}'))
    source_file, bundle = paths
    source = msm.h5msm.read(str(source_file))
    output = topomt.load_provider_output(bundle, molecular_system=source)
    yield source, bundle, output
    assert hashlib.sha256(archive.read_bytes()).hexdigest() == ARCHIVE_SHA
    assert hashlib.sha256(source_file.read_bytes()).hexdigest() == (
        '6312e2b0b3c25f08df22302f380c4cd52dfdf98a8becb3d2796515b91e2d0ca8'
    )
    assert hashlib.sha256(bundle.read_bytes()).hexdigest() == (
        '3b926b3f780ced981b1e5b17d060aa65b9b292b2ac9063837dbc9092123df042'
    )


def declare(output):
    return bmt.BindingSite.from_topomt(
        output,
        finding_id='pocketeer:0',
        source={'owner': 'Topography control', 'id': 'original-source'},
        claim='A candidate region over these reported members',
        reason='Test the original saved correspondence',
    )


def enclose(site, source, **options):
    return site.to_search_domain(
        source, method='enclosing_box', padding='0.1 nm', **options
    )


def test_original_pocket_to_site_and_problem(original, tmp_path):
    source, bundle, output = original
    original_pocket = output.pockets[0]
    site = declare(output)
    root = site.topomt_origin['observation']
    assert root['run_id'] == output.run.run_id and root['attribution'] is None
    assert root['metadata'] == output.run.metadata
    assert root['members'] == list(original_pocket.atom_indices)
    assert len(root['members']) == 84
    assert [
        len(root['geometries'][name]['points'])
        for name in ('member_atoms', 'lining_atoms', 'alpha_spheres')
    ] == [84, 32, 44]
    assert root['geometries']['alpha_spheres']['unit'] == 'nm'
    assert (
        root['sphere_source_atoms']
        == original_pocket.fields['alpha_sphere_defining_atom_indices']
    )
    assert root['measurements']['volume']['original_unit'] == 'angstroms**3'
    assert (
        root['measurements']['volume']['definition']
        == original_pocket.measurements['volume'].definition
    )
    assert (
        root['measurements']['score']['original_value']
        == original_pocket.measurements['score'].original_value
    )
    assert site.inspect()['binding_support'] == 'unknown'
    assert site.definition['scope']['source_structure_indices'] == [1]
    assert site.definition['scope']['chemical_state_indices'] == [0]

    filename = tmp_path / 'site.json'
    site.save(filename)
    saved = bmt.BindingSite.read(filename, experimental=True)
    assert saved.to_dict() == site.to_dict()
    box = enclose(saved, source, bundle_file=bundle)
    assert box.derivation['format_version'] == '0.2'
    assert (
        box.derivation['region']['projection']['exported_target_atom_indices']
        == root['members']
    )
    points = np.asarray(root['geometries']['member_atoms']['points'])
    lower, upper = points.min(axis=0), points.max(axis=0)
    assert puw.get_value(box.center, to_unit='nm') == pytest.approx((lower + upper) / 2)
    assert puw.get_value(box.lengths, to_unit='nm') == pytest.approx(
        upper - lower + 0.2
    )
    assert box.derivation['assurance']['current_finding'] == 'not_assessed'

    problem = bmt.DockingProblem(
        source, MINIMAL_LIG_PDBQT, box, receptor_structure_index=1
    )
    receipt = problem.search_domain_application
    assert receipt['source_structure_index'] == 1
    assert receipt['normalized_structure_index'] == 0
    assert receipt['support_source_atom_indices'] == root['members']
    exported = box.to_backend_box(problem=problem, unit='nm')
    assert exported['lengths'] == pytest.approx(upper - lower + 0.2)
    restored = bmt.DockingProblem.from_dict(
        problem.to_dict(), receptor=source, partner=MINIMAL_LIG_PDBQT
    )
    assert restored.to_dict() == problem.to_dict()
    carrier = bmt.DockingResult([], problem_info=problem.to_dict())
    result = bmt.DockingResult.from_dict(carrier.to_dict())
    assert result.problem_info['search_domain_application'] == receipt
    assert original_pocket.atom_indices == tuple(root['members'])

    box_file = tmp_path / 'box.json'
    box_file.write_text(json.dumps(box.to_dict()))
    program = """
import json
import sys
from importlib.abc import MetaPathFinder
from pathlib import Path

class BlockOwner(MetaPathFinder):
    def find_spec(self, fullname, path, target=None):
        if fullname.split('.')[0] in {'topomt', 'pocketeer', 'vina'}:
            raise AssertionError(f'Offline read imported {fullname}')

sys.meta_path.insert(0, BlockOwner())
import bindingmt as bmt
import molsysmt as msm

def forbidden(*args, **kwargs):
    raise AssertionError('Offline read performed molecular work')

msm.get = msm.select = msm.convert = forbidden
site = bmt.BindingSite.read(sys.argv[1], experimental=True)
assert len(site.topomt_origin['observation']['members']) == 84
record = json.loads(Path(sys.argv[2]).read_text())
assert bmt.BoxRegion.from_dict(record).to_dict() == record
"""
    child = subprocess.run(
        [sys.executable, '-I', '-B', '-c', program, str(filename), str(box_file)],
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert child.returncode == 0, child.stderr


def test_topomt_enclosure_rechecks_full_source(original):
    source, bundle, output = original
    site = declare(output)
    with pytest.raises(bmt.exceptions.ArgumentError, match='original provider bundle'):
        enclose(site, source)
    with pytest.raises(bmt.exceptions.CapabilityMismatchError):
        enclose(site, source, bundle_file=bundle, assurance_scope='current_finding')
    changed = msm.copy(source)
    assert 45 not in site.topomt_origin['observation']['members']
    move_nonmember(changed)
    with pytest.raises(ValueError, match='coordinates'):
        enclose(site, changed, bundle_file=bundle)


def test_mapped_preparation_problem_roundtrip_requires_its_live_receptor(original):
    source, bundle, output = original
    box = enclose(declare(output), source, bundle_file=bundle)
    normalized = msm.extract(source, structure_indices=[1])
    axis = list(range(msm.get(normalized, n_atoms=True)))
    prefix = {
        'schema': 'molsysmt.atom_map@1',
        'n_source_atoms': len(axis),
        'n_output_atoms': len(axis),
        'source_to_output_atom_indices': axis,
        'output_to_source_atom_indices': axis,
    }
    prepared = bmt.PreparedReceptor(
        'roundtrip-control',
        ['C'],
        ['LIG'],
        [1],
        msm.get(normalized, selection=[0], coordinates=True)[0],
        ['C'],
        [0.0],
        source_molsys=msm.extract(normalized, selection=[0]),
    )
    options = {'receptor_structure_index': 1, 'prepared_receptor': prepared}
    with pytest.raises(bmt.exceptions.ArgumentError, match='together'):
        bmt.DockingProblem(source, MINIMAL_LIG_PDBQT, box, **options)
    problem = bmt.DockingProblem(
        source, MINIMAL_LIG_PDBQT, box, receptor_preparation_map=prefix, **options
    )
    prefix['source_to_output_atom_indices'][0] = 2
    assert problem.receptor_preparation_map['source_to_output_atom_indices'][0] == 0
    record = problem.to_dict()
    restored = bmt.DockingProblem.from_dict(
        record,
        receptor=source,
        partner=MINIMAL_LIG_PDBQT,
        prepared_receptor=prepared,
    )
    assert restored.to_dict() == record
    with pytest.raises(
        bmt.exceptions.ArgumentError, match='original live prepared receptor'
    ):
        bmt.DockingProblem.from_dict(record, receptor=source, partner=MINIMAL_LIG_PDBQT)
    prepared.state_id = 'different-prepared-state'
    with pytest.raises(
        bmt.exceptions.ArgumentError, match='differs from the recorded input'
    ):
        bmt.DockingProblem.from_dict(
            record,
            receptor=source,
            partner=MINIMAL_LIG_PDBQT,
            prepared_receptor=prepared,
        )


def move_nonmember(source):
    # The archived detector used this atom, which is outside the Site membership.
    points = msm.get(source, selection=[45], structure_indices=[1], coordinates=True)
    coordinates = np.asarray(puw.get_value(points, to_unit='nm')) + [0.1, 0, 0]
    msm.set(
        source,
        selection=[45],
        structure_indices=1,
        coordinates=puw.quantity(coordinates, 'nm'),
    )


@pytest.mark.parametrize('checkpoint', ['problem', 'backend_box'])
def test_changed_nonmember_after_placement_refuses_box_use(original, checkpoint):
    source, bundle, output = original
    source = msm.copy(source)
    site = declare(output)
    assert 45 not in site.topomt_origin['observation']['members']
    box = enclose(site, source, bundle_file=bundle)

    if checkpoint == 'problem':
        move_nonmember(source)
        with pytest.raises(bmt.exceptions.ArgumentError, match='original source frame'):
            bmt.DockingProblem(
                source, MINIMAL_LIG_PDBQT, box, receptor_structure_index=1
            )
    else:
        problem = bmt.DockingProblem(
            source, MINIMAL_LIG_PDBQT, box, receptor_structure_index=1
        )
        move_nonmember(source)
        with pytest.raises(bmt.exceptions.ArgumentError, match='original source frame'):
            box.to_backend_box(problem=problem)


def test_previous_topomt_box_recipe_remains_readable_but_needs_recapture(original):
    source, bundle, output = original
    value = enclose(declare(output), source, bundle_file=bundle).to_dict()
    recipe = value['derivation']
    recipe['format_version'] = '0.1'
    del recipe['positions']['source_frame_sha256']
    recipe['content_sha256'] = _digest(recipe)

    historical = bmt.BoxRegion.from_dict(value)
    assert historical.to_dict() == value
    with pytest.raises(
        bmt.exceptions.ArgumentError, match='Recapture the original source frame'
    ):
        bmt.DockingProblem(
            source, MINIMAL_LIG_PDBQT, historical, receptor_structure_index=1
        )


@pytest.mark.parametrize(
    'original_units,reading_units',
    [(['nm', 'ps'], ['pm', 'fs']), (['pm', 'fs'], ['nm', 'ps'])],
)
def test_source_frame_witness_is_independent_of_application_units(
    original, original_units, reading_units
):
    source, bundle, output = original
    with puw.context(standard_units=original_units):
        box = enclose(declare(output), source, bundle_file=bundle)
        record = json.dumps(box.to_dict())
        expected_lengths = puw.get_value(box.lengths, to_unit='nm')
    with puw.context(standard_units=reading_units):
        restored = bmt.BoxRegion.from_dict(json.loads(record))
        problem = bmt.DockingProblem(
            source, MINIMAL_LIG_PDBQT, restored, receptor_structure_index=1
        )
        assert restored.to_backend_box(problem=problem, unit='nm')[
            'lengths'
        ] == pytest.approx(expected_lengths)


@pytest.mark.parametrize(
    'indices,message', [(None, 'unavailable'), ((), 'evaluated-empty')]
)
def test_topomt_unmapped_and_empty_stay_distinct(original, indices, message):
    output = original[2]
    modified = replace(
        output, records=(replace(output.pockets[0], atom_indices=indices),)
    )
    with pytest.raises(bmt.exceptions.ArgumentError, match=message):
        declare(modified)


@pytest.mark.parametrize(
    'field', ['members', 'sphere_source_atoms', 'scope', 'unit', 'radii']
)
def test_saved_topomt_origin_refuses_inconsistent_records(original, field):
    site = declare(original[2]).with_definition(
        claim='Review the same members',
        criterion={'kind': 'revision'},
        reason='Refine the claim',
    )
    record = site.to_dict()
    assert bmt.BindingSite.from_dict(record, experimental=True).to_dict() == record
    origin = record['topomt_origin']['observation']
    if field == 'members':
        record['views'][0]['payload']['source_indices'].reverse()
    elif field == 'sphere_source_atoms':
        origin[field][0].reverse()
    elif field == 'scope':
        for entry in (record['views'][0], record['definition']):
            entry['scope']['source_structure_indices'] = [0]
    elif field == 'unit':
        origin['geometries']['alpha_spheres']['unit'] = 'angstrom'
    else:
        origin['geometries']['alpha_spheres']['radii'][0] += 1.0
    record['content_sha256'] = _digest(record)
    with pytest.raises(bmt.exceptions.ArgumentError):
        bmt.BindingSite.from_dict(record, experimental=True)
