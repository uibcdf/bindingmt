"""Re-export the frozen 181L pilot and replay its PharmacophoreMT decisions by ID."""

import argparse
import json
from pathlib import Path
from shutil import copyfile, copytree

import bindingmt as bmt
from bindingmt._private.site_carrier import file_sha256

PILOT_MANIFEST = 'baf7081d32dcaad8ece04c0da434b1e42bd15aeb0e8147fe5aecb63e0b456217'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def write(path, value):
    with path.open('x', encoding='utf-8') as stream:
        json.dump(value, stream, indent=2, allow_nan=False)
        stream.write('\n')


def repack(pilot, destination):
    old_manifest = pilot / 'ensemble.json'
    assert file_sha256(old_manifest) == PILOT_MANIFEST
    old = read(old_manifest)
    site = bmt.BindingSite.read(pilot / 'site.json', experimental=True)
    assert file_sha256(pilot / 'site.json') == old['site_sha256']
    occurrences = []
    # Place the reference second to make a mistaken position-zero policy observable.
    for index in (1, 0, 2, 3):
        member = old['members'][index]
        folder = pilot / member['directory']
        occurrence_file = folder / 'occurrence.json'
        assert file_sha256(occurrence_file) == member['occurrence_sha256']
        occurrence = read(occurrence_file)
        for name in ('region.json', 'attribution.json'):
            assert file_sha256(folder / name) == occurrence['files'][name]
        occurrences.append(
            {
                'occurrence_id': occurrence['occurrence_id'],
                'receptor_h5msm': folder / 'receptor.h5msm',
                'receptor_sha256': occurrence['files']['receptor.h5msm'],
                'region': read(folder / 'region.json'),
                'provider_region': {
                    'path': folder / 'provider-region.json',
                    'sha256': member['provider_region_sha256'],
                },
                'metadata': {
                    'attribution': read(folder / 'attribution.json'),
                    'archived_ancestry': {
                        'parent': occurrence['archive_parent'],
                        'generation': occurrence['archive_generation'],
                    },
                    'accessibility': occurrence['accessibility'],
                    'original_preparation_sha256': occurrence['files'][
                        'preparation.json'
                    ],
                },
            }
        )
    saved = old['site_to_receptor']
    transform = {
        key: saved[key] for key in ('rotation', 'translation', 'relative_landmarks')
    }
    transform['tolerance'] = {'value': 1e-13, 'unit': 'nm'}
    return bmt.export_site_ensemble(
        destination,
        site=site,
        occurrences=occurrences,
        reference_occurrence_id=saved['reference_occurrence_id'],
        site_to_receptor=transform,
        experimental=True,
        metadata={'origin_ligands': old['origin_ligands'], 'sampling': old['sampling']},
    )


def replay(package, source, output):
    from devtools.run_l99a_screen import _execute_bound_cohort

    output.mkdir()
    # Copy the verified package into a different directory before adding the
    # archived queries used only for this replay.
    queries = output / 'relocated-package'
    copytree(package, queries)
    manifest = queries / 'ensemble.json'
    digest = file_sha256(package / manifest.name)
    exported = bmt.read_site_ensemble(
        manifest, manifest_sha256=digest, experimental=True
    )
    reference = exported['reference_occurrence_id']
    members = {member['id']: member for member in exported['members']}
    assert exported['members'][0]['id'] != reference
    assert list(members) == [f'{reference[:-1]}{i}' for i in (1, 0, 2, 3)]

    source_queries = source / '181l-binding-site-ensemble'
    cohort = read(source / 'cohort.json')
    plan = read(source / 'plan.json')
    assert cohort['reference_occurrence_id'] == reference
    for row in cohort['query_slots']:
        identity = row['receptor_occurrence']['id']
        row['receptor_occurrence'] = members[identity]
        for role in ('region', 'query'):
            filename = row[f'{role}_file']
            archived = source_queries / filename
            assert file_sha256(archived) == row[f'{role}_sha256']
            copyfile(archived, queries / filename)
    cohort_path = output / 'cohort.json'
    write(cohort_path, cohort)
    ledger = _execute_bound_cohort(
        cohort,
        file_sha256(cohort_path),
        plan,
        source,
        queries,
        output / 'executed',
        wall_seconds=30,
    )
    observed = read(ledger)
    prior = read(source / 'full/native-decisions.json')
    assert observed['compounds'] == prior['compounds']
    decisions = next(iter(observed['compounds'].values()))
    assert {name: len(value) for name, value in decisions.items()} == {
        'static': 96,
        'ensemble': 96,
    }
    write(
        output / 'receipt.json',
        {
            'manifest_sha256': digest,
            'reference_occurrence_id': reference,
            'exported_ids': list(members),
            'query_slot_ids': [
                row['receptor_occurrence']['id'] for row in cohort['query_slots']
            ],
            'local_axes': {
                key: [row['structure_index'], row['chemical_state_index']]
                for key, row in exported['occurrences'].items()
            },
            'decisions_per_arm': {
                name: len(value) for name, value in decisions.items()
            },
            'same_decisions_as_archived': True,
            'prior_ledger_sha256': file_sha256(source / 'full/native-decisions.json'),
            'replayed_ledger_sha256': file_sha256(ledger),
        },
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    pack = commands.add_parser('repack')
    pack.add_argument('pilot', type=Path)
    pack.add_argument('destination', type=Path)
    control = commands.add_parser('replay')
    control.add_argument('package', type=Path)
    control.add_argument('source', type=Path)
    control.add_argument('output', type=Path)
    args = parser.parse_args()
    if args.command == 'repack':
        print(repack(args.pilot, args.destination))
    else:
        replay(args.package, args.source, args.output)


if __name__ == '__main__':
    main()
