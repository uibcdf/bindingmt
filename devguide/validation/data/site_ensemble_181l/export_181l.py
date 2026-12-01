"""Prepare and independently receive the archived 181L site ensemble for #103."""

import argparse
import json
import shutil
from hashlib import file_digest
from pathlib import Path

import molsysmt as msm
import numpy as np
from molsysmt import pyunitwizard as puw

from bindingmt import BindingSite

PILOT_SHA256 = '5cf38a554024a54a7fdf316bc62ea42a9fbef968936d1273fb445e78a1348cfe'
SCHEMA = 'bindingmt.dev.site_ensemble_181l@1'
ATOL_NM = 1e-13


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha256(path):
    with path.open('rb') as handle:
        return file_digest(handle, 'sha256').hexdigest()


def read(path):
    return json.loads(path.read_text())


def json_value(value):
    if hasattr(value, 'tolist'):
        return value.tolist()
    raise TypeError(f'Unsupported provider record value {type(value).__name__}')


def write(path, value):
    with path.open('x') as stream:
        json.dump(value, stream, default=json_value, indent=2, allow_nan=False)
        stream.write('\n')


def package_file(root, filename, expected):
    require(
        Path(filename).name == filename and filename not in ('', '.', '..'),
        f'Expected a sibling file, received {filename!r}',
    )
    path = root / filename
    require(
        path.is_file() and not path.is_symlink(), f'Missing or external file {filename}'
    )
    require(sha256(path) == expected, f'Checksum mismatch for {filename}')
    return path


def pilot_record(root, *, verify_files=True):
    report = read(package_file(root, 'report.json', PILOT_SHA256))
    require(
        report['schema'] == 'elastnetmt.example.181l_site_pilot@1',
        'Unknown pilot schema',
    )
    if verify_files:
        for name, digest in report['files'].items():
            package_file(root, name, digest)
    return report


def coordinates(system, **selection):
    return np.asarray(
        puw.get_value(msm.get(system, coordinates=True, **selection), to_unit='nm')
    )


def atom_map(source_count, output_to_source):
    values = np.asarray(output_to_source, dtype=np.int64)
    require(
        len(set(values)) == len(values)
        and np.all((values >= 0) & (values < source_count)),
        'Invalid archived source-to-receptor atom correspondence',
    )
    inverse = np.full(source_count, -1, dtype=np.int64)
    inverse[values] = np.arange(len(values))
    return dict(
        schema='molsysmt.atom_map@1',
        n_source_atoms=source_count,
        n_output_atoms=len(values),
        source_to_output_atom_indices=inverse,
        output_to_source_atom_indices=values,
    )


def terminal_and_template(receptor):
    result = msm.build.add_missing_terminal_cappings(
        receptor,
        engine='MolSysMT',
        keep_ids=True,
        attribute_policy='intersection',
        return_report=True,
    )
    completed = result['molecular_system']
    terminal = result['report']
    generated = terminal['generated_atom_indices']
    require(
        list(msm.get(completed, element='atom', selection=generated, atom_name=True))
        == ['OXT'],
        'The archived 181L model declares one generated terminal oxygen',
    )
    residues = msm.get(completed, element='group', group_name=True)
    template = msm.physchem.get_peptide_chemical_template(
        ['HIE' if name == 'HIS' else name for name in residues],
        n_terminal_state='ammonium',
        c_terminal_state='carboxylate',
        disulfide_group_pairs=None,
    )
    pairs = np.concatenate(
        [
            msm.topology.get_atom_name_correspondence(
                template['template'],
                selection=f'group_index=={index}',
                reference_molecular_system=completed,
                reference_selection=f'group_index=={index}',
            )
            for index in range(len(residues))
        ]
    )
    applied = msm.physchem.apply_chemical_template(
        completed,
        template['template'],
        pairs,
        template['template_provenance'],
        connectivity_policy='require_same_graph',
    )
    return applied['molecular_system'], [terminal, applied['report']]


def save_attribution(path):
    from importlib.metadata import version

    try:
        import ackredit
    except ImportError:
        write(path, {'status': 'unavailable'})
        return

    packages = {
        'BindingMT': version('bindingmt'),
        'MolSysMT': msm.__version__,
        'RDKit': version('rdkit'),
    }
    try:
        with (
            ackredit.session('181L ensemble preparation'),
            ackredit.capture('181L receptor') as credit,
        ):
            for package, package_version in packages.items():
                identifier = f'software:{package.lower()}:{package_version}'
                ackredit.register_item(
                    id=identifier,
                    type='software',
                    title=package,
                    version=package_version,
                )
                ackredit.track_item(identifier, roles=['executed_software'])
        record = {'status': 'captured', 'references': credit.attribution.to_dict()}
    except Exception as error:
        record = {
            'status': 'failed',
            'error': type(error).__name__,
            'reason': str(error),
        }
    write(path, record)


def prepare(pilot, frame, output):
    from elastnetmt import SampledConformations

    report = pilot_record(pilot)
    require(0 <= frame < len(report['structures']), 'Unknown archived frame')
    original = report['structures'][frame]
    require(
        original['structure_index'] == frame and original['coverage'] == 'complete',
        'Expected a completely mapped archived occurrence',
    )
    site = BindingSite.from_dict(read(pilot / report['site']), experimental=True)
    site_record = site.to_dict()
    archived_region = BindingSite.region_from_dict(
        read(pilot / original['region']), experimental=True
    )
    require(
        archived_region['definition_ref']['content_sha256']
        == site_record['content_sha256'],
        'Archived region belongs to a different site',
    )
    pdb = Path(msm.systems['T4 lysozyme L99A']['181l.pdb'])
    require(
        sha256(pdb) == report['source']['sha256'], 'Observed source checksum mismatch'
    )
    source = msm.convert(pdb, to_form='molsysmt.MolSys')
    sample = SampledConformations.load(pilot / report['ensemble'])
    system = sample.molecular_system
    source_indices = np.asarray(sample.atom_indices, dtype=np.int64)
    np.testing.assert_array_equal(
        coordinates(source)[:, source_indices], coordinates(system, structure_indices=0)
    )
    require(
        original['parent'] == sample.parents[frame]
        and original['generation'] == sample.generations[frame],
        'Archived proposal lineage differs from the pilot report',
    )
    protein = np.asarray(msm.select(system, selection="molecule_type=='protein'"))
    initial = atom_map(msm.get(source, n_atoms=True), source_indices[protein])
    receptor = msm.extract(system, selection=protein, structure_indices=frame)
    output.mkdir()
    fixed, operations = terminal_and_template(receptor)
    expanded = msm.build.add_missing_hydrogens(
        fixed,
        mode='fixed_chemical_state',
        pH=None,
        engine='RDKit',
        return_report=True,
        attribute_policy='strict',
    )
    prepared = expanded['molecular_system']
    operations.append(expanded['report'])
    mapping = msm.element.atom.compose_atom_maps(
        [initial, operations[0], operations[-1]]
    )
    inverse = np.asarray(mapping['source_to_output_atom_indices'])
    np.testing.assert_array_equal(
        coordinates(prepared)[:, inverse[source_indices[protein]]],
        coordinates(system, selection=protein, structure_indices=frame),
    )
    region = site.resolve_region(
        source,
        target=prepared,
        atom_map=mapping,
        structure_correspondence=[report['source']['structure_index']],
        structure_index=report['source']['structure_index'],
        target_structure_index=0,
        chemical_state='structure',
        expansion='source_members',
    )
    projection = region['projection']
    members = np.asarray(projection['exported_target_atom_indices'], dtype=np.int64)
    previous_members = archived_region['projection']['exported_target_atom_indices']
    np.testing.assert_array_equal(members, inverse[source_indices[previous_members]])
    np.testing.assert_array_equal(
        coordinates(prepared)[:, members],
        coordinates(system, selection=previous_members, structure_indices=frame),
    )
    require(
        projection['coverage'] == 'complete'
        and msm.get(prepared, connectivity_completeness=True) == 'complete',
        'A prepared receptor and its site need complete coverage',
    )
    msm.h5msm.write(prepared, output / 'receptor.h5msm', format_version='1.0')
    save_attribution(output / 'attribution.json')
    write(output / 'region.json', dict(region))
    write(
        output / 'preparation.json',
        {'operations': operations, 'source_to_prepared': mapping},
    )
    (state,) = msm.get(prepared, structure_chemical_state_index=True)
    write(
        output / 'occurrence.json',
        {
            'occurrence_id': f'{site_record["record_id"]}/{frame}',
            'source_structure_index': report['source']['structure_index'],
            'archive_structure_index': frame,
            'archive_parent': original['parent'],
            'archive_generation': original['generation'],
            'structure_index': 0,
            'chemical_state_index': int(state),
            'role': 'reference' if frame == 0 else 'sampled',
            'preparation_status': 'accepted',
            'mapping_status': projection['coverage'],
            'accessibility': 'unassessed',
            'receptor_atoms': msm.get(prepared, n_atoms=True),
            'ordered_site_atom_indices': members,
            'ordered_observed_source_atom_indices': np.asarray(
                mapping['output_to_source_atom_indices']
            )[members],
            'site_coordinates_nm': coordinates(prepared)[:, members][0],
            'files': {
                name: sha256(output / name)
                for name in (
                    'receptor.h5msm',
                    'region.json',
                    'preparation.json',
                    'attribution.json',
                )
            },
        },
    )


def assemble(pilot, frames, output):
    from elastnetmt import SampledConformations

    report = pilot_record(pilot)
    sample = SampledConformations.load(pilot / report['ensemble'])
    output.mkdir()
    shutil.copyfile(pilot / report['site'], output / 'site.json')
    shutil.copyfile(pilot / 'report.json', output / 'provider-report.json')
    shutil.copyfile(pilot / report['ensemble'], output / 'provider-ensemble.npz')
    members = []
    for index in range(len(report['structures'])):
        name = f'receptor-{index:03d}'
        source = frames / name
        row = read(source / 'occurrence.json')
        require(
            row['archive_structure_index'] == index,
            'Archived frames must remain in order',
        )
        for filename, digest in row['files'].items():
            package_file(source, filename, digest)
        shutil.copytree(source, output / name)
        original = report['structures'][index]['region']
        shutil.copyfile(pilot / original, output / name / 'provider-region.json')
        members.append(
            {
                'directory': name,
                'occurrence_sha256': sha256(source / 'occurrence.json'),
                'provider_region_sha256': report['files'][original],
                'structure_id': f'{row["occurrence_id"]}/structure',
                'chemical_state_id': '181L-explicit-HIE-ammonium-carboxylate',
            }
        )

    reference = read(frames / members[0]['directory'] / 'occurrence.json')
    absolute = puw.quantity(np.asarray(reference['site_coordinates_nm'])[None], 'nm')
    center = msm.structure.get_center(absolute, weights=None)
    origin = np.asarray(puw.get_value(center, to_unit='nm')).reshape(3)
    relative = msm.structure.translate(
        absolute, translation=puw.quantity(-origin, 'nm')
    )
    write(
        output / 'ensemble.json',
        {
            'schema': SCHEMA,
            'site_sha256': sha256(output / 'site.json'),
            'provider_report_sha256': PILOT_SHA256,
            'origin_ligands': ['181L:BNZ'],
            'sampling': {
                'source': 'archived ElastNetMT pilot',
                'reference_slot': 0,
                'source_ensemble_sha256': report['files'][report['ensemble']],
                'parameters': sample.parameters,
                'parents': sample.parents,
                'generations': sample.generations,
            },
            'members': members,
            'site_to_receptor': {
                'reference_occurrence_id': reference['occurrence_id'],
                'coordinate_convention': 'active rotation, row vectors times R transpose then translated',
                'alignment': 'common archived 181L Cartesian axes preserved',
                'origin_method': 'uniform centroid of the ordered observed reference site heavy atoms',
                'rotation': np.eye(3),
                'translation': {'value': origin, 'unit': 'nm'},
                'relative_landmarks': {
                    'value': puw.get_value(relative, to_unit='nm')[0],
                    'unit': 'nm',
                },
            },
        },
    )


def verify(root, expected_sha):
    manifest = read(package_file(root, 'ensemble.json', expected_sha))
    require(manifest['schema'] == SCHEMA, 'Unknown ensemble schema')
    site = BindingSite.from_dict(
        read(package_file(root, 'site.json', manifest['site_sha256'])),
        experimental=True,
    ).to_dict()
    report = read(package_file(root, 'provider-report.json', PILOT_SHA256))
    require(
        manifest['provider_report_sha256'] == PILOT_SHA256, 'Incorrect pilot provenance'
    )
    expected_ensemble = report['files'][report['ensemble']]
    require(
        manifest['sampling']['source_ensemble_sha256'] == expected_ensemble,
        'Incorrect source ensemble identity',
    )
    package_file(root, 'provider-ensemble.npz', expected_ensemble)
    require(
        len(manifest['members']) == len(report['structures']),
        'Missing archived occurrence',
    )
    placements = []
    for index, member in enumerate(manifest['members']):
        directory = root / f'receptor-{index:03d}'
        require(
            member['directory'] == directory.name and not directory.is_symlink(),
            'Invalid receptor location',
        )
        row = read(
            package_file(directory, 'occurrence.json', member['occurrence_sha256'])
        )
        original = report['structures'][index]
        require(
            row['archive_structure_index'] == index
            and row['occurrence_id'] == f'{site["record_id"]}/{index}'
            and member['structure_id'] == f'{row["occurrence_id"]}/structure'
            and member['chemical_state_id'] == '181L-explicit-HIE-ammonium-carboxylate'
            and row['archive_parent']
            == manifest['sampling']['parents'][index]
            == original['parent']
            and row['archive_generation']
            == manifest['sampling']['generations'][index]
            == original['generation']
            and row['preparation_status'] == 'accepted'
            and row['accessibility'] == 'unassessed',
            f'Incorrect occurrence identity for slot {index}',
        )
        expected_region = report['files'][original['region']]
        require(
            member['provider_region_sha256'] == expected_region,
            'Incorrect archived region',
        )
        archived_region = BindingSite.region_from_dict(
            read(package_file(directory, 'provider-region.json', expected_region)),
            experimental=True,
        )
        files = {
            name: package_file(directory, name, digest)
            for name, digest in row['files'].items()
        }
        region = BindingSite.region_from_dict(
            read(files['region.json']), experimental=True
        )
        projection = region['projection']
        require(
            region['definition_ref']['content_sha256'] == site['content_sha256']
            and projection['axes']['target_structure_index'] == row['structure_index']
            and projection['axes']['chemical_state_index']
            == row['chemical_state_index']
            and projection['coverage'] == row['mapping_status'] == 'complete',
            'Region is not bound to the occurrence site, structure and state',
        )
        molecule = msm.h5msm.read(files['receptor.h5msm'])
        (state,) = msm.get(
            molecule,
            structure_indices=row['structure_index'],
            structure_chemical_state_index=True,
        )
        require(
            state == row['chemical_state_index']
            and msm.get(molecule, n_atoms=True) == row['receptor_atoms']
            and msm.get(molecule, connectivity_completeness=True) == 'complete',
            'Saved receptor differs from the declared chemical state or atom axis',
        )
        parents = msm.get(molecule, element='atom', group_index=True)
        np.testing.assert_array_equal(
            parents, region['observations']['target']['atom_group_indices']
        )
        indices = row['ordered_site_atom_indices']
        np.testing.assert_array_equal(
            indices, projection['exported_target_atom_indices']
        )
        map_record = read(files['preparation.json'])['source_to_prepared']
        np.testing.assert_array_equal(
            np.asarray(map_record['output_to_source_atom_indices'])[indices],
            row['ordered_observed_source_atom_indices'],
        )
        archived_indices = [
            atom
            for group in archived_region['projection']['entries']
            for atom in group['output_source_atom_indices']
        ]
        np.testing.assert_array_equal(
            archived_indices, row['ordered_observed_source_atom_indices']
        )
        points = coordinates(
            molecule, selection=indices, structure_indices=row['structure_index']
        )[0]
        np.testing.assert_array_equal(points, row['site_coordinates_nm'])
        placements.append(points)

    require(len(placements) == len(report['structures']), 'Missing archived occurrence')
    transform = manifest['site_to_receptor']
    require(
        transform['reference_occurrence_id'] == f'{site["record_id"]}/0',
        'Incorrect reference anchor',
    )
    relative = puw.quantity(
        np.asarray(transform['relative_landmarks']['value']),
        transform['relative_landmarks']['unit'],
    )
    target = msm.structure.rotate(relative, rotation=np.asarray(transform['rotation']))
    shift = transform['translation']
    target = msm.structure.translate(
        target, translation=puw.quantity(shift['value'], shift['unit'])
    )
    np.testing.assert_allclose(
        puw.get_value(target, to_unit='nm'), placements[0], rtol=0, atol=ATOL_NM
    )
    rmsds = msm.structure.get_rmsd(
        puw.quantity(np.asarray(placements), 'nm'),
        reference_molecular_system=puw.quantity(np.asarray(placements[:1]), 'nm'),
    )
    return {
        'manifest_sha256': expected_sha,
        'reopened_occurrences': len(placements),
        'mapped_site_atoms': len(placements[0]),
        'site_rmsd_nm': puw.get_value(rmsds, to_unit='nm'),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    preparation = commands.add_parser('prepare')
    preparation.add_argument('pilot', type=Path)
    preparation.add_argument('frame', type=int)
    preparation.add_argument('output', type=Path)
    assembly = commands.add_parser('assemble')
    assembly.add_argument('pilot', type=Path)
    assembly.add_argument('frames', type=Path)
    assembly.add_argument('output', type=Path)
    check = commands.add_parser('verify')
    check.add_argument('package', type=Path)
    check.add_argument('manifest_sha256')
    args = parser.parse_args()
    if args.command == 'prepare':
        prepare(args.pilot, args.frame, args.output)
    elif args.command == 'assemble':
        assemble(args.pilot, args.frames, args.output)
    else:
        print(
            json.dumps(verify(args.package, args.manifest_sha256), default=json_value)
        )


if __name__ == '__main__':
    main()
