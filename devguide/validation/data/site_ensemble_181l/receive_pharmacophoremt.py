"""Independently check the exported receptors through PharmacophoreMT."""

import argparse
import subprocess
from pathlib import Path

import ackredit
import molsysmt as msm
import numpy as np
import pharmacophoremt as phmt
from export_181l import (
    ATOL_NM,
    package_file,
    pilot_record,
    read,
    require,
    verify,
    write,
)
from molsysmt import pyunitwizard as puw
from pharmacophoremt.io import load_json
from pharmacophoremt.modeler import get_excluded_volume_sites, get_features


def nm(value):
    return np.asarray(puw.get_value(value, to_unit='nm'))


def receive(package, digest, pilot):
    export = verify(package, digest)
    manifest = read(package / 'ensemble.json')
    archived = pilot_record(pilot)
    rows = []
    with (
        ackredit.session('181L exported receptor receiving'),
        ackredit.capture('181L receptor exclusions') as credit,
        phmt.attribution(),
    ):
        for index, member in enumerate(manifest['members']):
            directory = package / member['directory']
            occurrence = read(
                package_file(directory, 'occurrence.json', member['occurrence_sha256'])
            )
            files = occurrence['files']
            system = msm.h5msm.read(
                package_file(directory, 'receptor.h5msm', files['receptor.h5msm'])
            )
            state = occurrence['chemical_state_index']
            frame = occurrence['structure_index']
            indices = occurrence['ordered_site_atom_indices']
            inventory = get_features(
                system,
                selection=indices,
                structure_index=frame,
                chemical_state=state,
                features=['included volume'],
            )
            recreated = get_excluded_volume_sites(
                inventory, radius=archived['exclusion_radius']
            )
            original = archived['structures'][index]
            query_name = original['query']
            query = load_json(
                package_file(pilot, query_name, archived['files'][query_name])
            )
            volumes = query.metadata['excluded_volumes']
            expected = [
                query.interaction_sites[i] for i in volumes['global_site_indices']
            ]
            actual = recreated['interaction_sites']
            require(
                len(actual) == len(expected) == len(indices),
                'Incorrect exclusion population',
            )
            for new, old, target_atom, source_atom in zip(
                actual,
                expected,
                indices,
                occurrence['ordered_observed_source_atom_indices'],
                strict=True,
            ):
                require(
                    new.metadata['atom_indices'] == [target_atom]
                    and old.metadata['atom_indices'] == [source_atom]
                    and new.metadata['structure_index'] == frame
                    and old.metadata['structure_index']
                    == occurrence['archive_structure_index'],
                    'An exclusion has lost its source or target correspondence',
                )
                np.testing.assert_allclose(
                    nm(new.center), nm(old.center), rtol=0, atol=ATOL_NM
                )
                np.testing.assert_array_equal(nm(new.radius), nm(old.radius))
            rows.append(
                {
                    'occurrence_id': occurrence['occurrence_id'],
                    'archive_structure_index': index,
                    'structure_index': frame,
                    'chemical_state_index': state,
                    'exclusions': len(actual),
                    'archived_query_sha256': archived['files'][query_name],
                    'prepared_receptor_sha256': files['receptor.h5msm'],
                }
            )
    source = Path(phmt.__file__).resolve().parents[1]
    commit = subprocess.check_output(
        ['git', '-C', str(source), 'rev-parse', 'HEAD'], text=True
    ).strip()
    return export | {
        'pharmacophoremt_version': phmt.__version__,
        'pharmacophoremt_commit': commit,
        'receptors': rows,
        'ackredit': credit.attribution.to_dict(),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('package', type=Path)
    parser.add_argument('manifest_sha256')
    parser.add_argument('archived_pilot', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    write(args.output, receive(args.package, args.manifest_sha256, args.archived_pilot))


if __name__ == '__main__':
    main()
