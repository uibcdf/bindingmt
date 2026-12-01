"""Build and verify the occurrence-keyed 181L accessibility controls for #103.

Use the frozen ElastNetMT calibration recipe on PYTHONPATH and the archived
TopoMT checkout supplying both the runtime and the independent shell records.
"""

import argparse
import shutil
from pathlib import Path

import molsysmt as msm
import numpy as np
from export_181l import (
    atom_map,
    coordinates,
    package_file,
    read,
    require,
    sha256,
    terminal_and_template,
    write,
)
from molsysmt import pyunitwizard as puw

import bindingmt as bmt

CRYSTALS = {
    '4W52': '29636d4be96bd30079007ffd65835fc351bf751238e701068d1b4d924aaf8a22',
    '4W57': '55ee1bcfd699f64de606218d29051c9bc52a3fd5bb2c8ae71dfd39301f9cb56b',
    '4W59': '68f2201175011369f351763125d4451ecc9f2ffa17e2b3572d80a79b7c3ad2c0',
}
PILOT_MANIFEST = 'cc7e82af3bbcb009f3c4ae837e899b5c7f3782e3c7928b19f285430863d8f571'
REFERENCE_PDB = '77018feaaa65bb22dea47c784e8c059b0ccc09cd6dc7442b79cce83f3170985f'
TOPO_REVISION = 'a67834f32021136a5a554333ba4debffc1dfaac2'
TOPO_FILES = f'https://git.uibcdf.org/MolI/topomt/src/commit/{TOPO_REVISION}'
CALIBRATION_REVISION = '3198456551b9c4ac5c7a4e363a35861ae06e1d3e'
CALIBRATION_SHA256 = '021c21901c9c4c016789fd69209e7c28f19a98e620be059c1b97372fcda8a252'
SYNTHETIC_FILES = 'docs/content/benchlab/synthetic'
SHELLS = (
    (
        'closed_shell',
        'native_study_v1',
        '2cd156c8b30adf1729f3c5479dba75e6a4853f781f390eef008e9a0ea0176e58',
        'certified_wall',
        'origin_free_and_enclosed',
    ),
    (
        'shell_with_opening',
        'shell_with_opening_v1',
        'df6017ba5798caac2fb1b73251f16c37dc2592aa53e67f4a558ef7cc79407835',
        'open_at_water_probe',
        'origin_free_and_exterior_connected',
    ),
)


def protein_identities(system):
    from cavity_calibration_181l import _PROTEIN

    selected = msm.select(system, selection=_PROTEIN)
    fields = msm.get(
        system,
        element='atom',
        selection=selected,
        chain_id=True,
        group_id=True,
        group_name=True,
        atom_name=True,
        atom_type=True,
    )
    identities = dict(zip(zip(*fields, strict=True), map(int, selected), strict=True))
    require(len(identities) == len(selected), 'Protein atom identities must be unique')
    return identities


def project(site, reference, target, pairs, *, coverage_policy='require_complete'):
    forward = np.full(msm.get(reference, n_atoms=True), -1, dtype=np.int64)
    inverse = np.full(msm.get(target, n_atoms=True), -1, dtype=np.int64)
    for source_index, target_index in pairs:
        forward[source_index] = target_index
        inverse[target_index] = source_index
    return site.resolve_region(
        reference,
        target=target,
        atom_map={
            'schema': 'molsysmt.atom_map@1',
            'n_source_atoms': len(forward),
            'n_output_atoms': len(inverse),
            'source_to_output_atom_indices': forward,
            'output_to_source_atom_indices': inverse,
        },
        structure_index=0,
        target_structure_index=0,
        structure_correspondence=[0],
        chemical_state='structure',
        expansion='source_members',
        coverage_policy=coverage_policy,
    )


def missing_correspondence(site, reference, target, pairs, omitted):
    from bindingmt._private.smonitor import ArgumentError

    reduced = [(i, j) for i, j in pairs if i != omitted]
    try:
        project(site, reference, target, reduced)
    except ArgumentError as error:
        require('Complete coverage refuses' in str(error), str(error))
    else:
        raise ValueError('The complete projection accepted a missing site atom')
    partial = project(
        site,
        reference,
        target,
        reduced,
        coverage_policy='allow_partial',
    )['projection']
    require(partial['coverage'] == 'partial', 'Expected an explicitly partial site')
    require(
        len(partial['exported_target_atom_indices']) == 34
        and [
            atom
            for entry in partial['entries']
            for atom in entry['missing_source_atom_indices']
        ]
        == [omitted],
        'The map control must omit exactly one known member',
    )
    return {
        'expected_projection': 'refused_under_require_complete',
        'partial_coverage': partial['coverage'],
        'partial_site_atoms': len(partial['exported_target_atom_indices']),
        'omitted_181l_atom_index': omitted,
        'physical_access': 'unassessed',
    }


def preparation_control(receptor):
    from molsysmt._private.smonitor import StructuralInconsistencyError

    repair = msm.build.add_missing_heavy_atoms(
        receptor,
        engine='MolSysMT',
        return_report=True,
        side_chain_method='rotamer',
    )
    completed = repair['molecular_system']
    require(
        not msm.build.get_missing_heavy_atoms(completed), 'Heavy atom repair incomplete'
    )
    normalized = msm.physchem.normalize_aromatic_bond_orders(completed)
    try:
        terminal_and_template(normalized['molecular_system'])
    except StructuralInconsistencyError as error:
        require('explicit_assignment_conflict' in str(error), str(error))
        return {
            'expected_admission': 'refused',
            'policy': 'exact fixed-state peptide template after aromatic normalization',
            'reason': str(error),
            'generated_missing_heavy_atoms': len(
                repair['report']['generated_atom_indices']
            ),
            'readiness': 'geometry_only',
        }
    raise ValueError('Expected a refusal from this pinned chemistry preparation')


def crystal_control(
    pdb_id, raw, aligned, reference, site, reference_order, anchor, root
):
    import topomt
    from cavity_calibration_181l import _PROTEIN, _measure_topography

    folder = root / pdb_id
    folder.mkdir()
    selection = np.asarray(msm.select(aligned, selection=_PROTEIN))
    observed = msm.extract(aligned, selection=selection)
    deposit_map = atom_map(msm.get(raw, n_atoms=True), selection)
    np.testing.assert_array_equal(
        coordinates(aligned)[:, selection], coordinates(observed)
    )
    obs_ids = protein_identities(observed)
    pairs = [
        (index, obs_ids[key])
        for key, index in protein_identities(reference).items()
        if key in obs_ids
    ]
    region = project(site, reference, observed, pairs)
    projection = region['projection']
    ordered = projection['exported_target_atom_indices']
    require(
        projection['coverage'] == 'complete' and len(ordered) == 35,
        'Site must map 35 atoms',
    )
    lookup = dict(pairs)
    np.testing.assert_array_equal(ordered, [lookup[index] for index in reference_order])

    topo = _measure_topography(topomt, aligned, 0, anchor)
    probes = []
    expected_links = {'4W52': 0, '4W59': 1}[pdb_id]
    for radius, row in zip((0.14, 0.10), topo['probes'], strict=True):
        require(
            row['status'] == 'mapped'
            and row['anchor_is_in_resident_support']
            and np.isclose(row['probe_radius']['values'], radius, rtol=0, atol=1e-15)
            and row['dfnd_exterior_link_count'] == expected_links
            and row['physical_boundary']['status'] == 'unresolved',
            f'Unexpected topography for {pdb_id} at {radius} nm',
        )
        probes.append(
            {
                'probe_radius': {'value': radius, 'unit': 'nm'},
                'dfnd_exterior_link_count': expected_links,
                'physical_access': 'unresolved',
                'physical_boundary': row['physical_boundary'],
            }
        )
    gate = preparation_control(observed)
    msm.h5msm.write(observed, folder / 'observed.h5msm', format_version='1.0')
    np.testing.assert_array_equal(
        coordinates(msm.h5msm.read(folder / 'observed.h5msm')), coordinates(observed)
    )
    write(folder / 'region.json', dict(region))
    write(folder / 'deposit_atom_map.json', deposit_map)
    write(folder / 'topography.json', topo)

    return (
        {
            'kind': 'crystal_geometry',
            'pdb_id': pdb_id,
            'deposited_ligand_ccd_id': {'4W52': 'BNZ', '4W59': '3GZ'}[pdb_id],
            'conformation': {'4W52': 'closed', '4W59': 'open'}[pdb_id],
            'source': {
                'url': f'https://files.rcsb.org/download/{pdb_id}.cif',
                'sha256': CRYSTALS[pdb_id],
                'atom_axis': 'full MolSysMT mmCIF conversion with chain A alternate location A',
                'structure_index': 0,
            },
            'structure_index': projection['axes']['target_structure_index'],
            'chemical_state_index': projection['axes']['chemical_state_index'],
            'mapped_heavy_atoms': len(selection),
            'ordered_181l_source_atom_indices': reference_order,
            'ordered_observed_atom_indices': ordered,
            'ordered_deposit_atom_indices': selection[np.asarray(ordered)],
            'expected': {'probes': probes, 'mapping': 'complete', 'preparation': gate},
            'files': {
                str(path.relative_to(root)): sha256(path)
                for path in sorted(folder.iterdir())
            },
        },
        observed,
        pairs,
    )


def shell_control(topomt_root, root, case, reference_dir, ref_sha, test, outcome):
    folder = root / case
    folder.mkdir()
    artifacts = Path(SYNTHETIC_FILES) / case / 'artifacts'
    ref_relative = artifacts / reference_dir / 'system_reference.json'
    input_relative = artifacts / f'{case}_v1' / 'input.json'
    reference = package_file(
        topomt_root / ref_relative.parent, 'system_reference.json', ref_sha
    )
    report = read(reference)
    input_path = package_file(
        topomt_root / input_relative.parent, 'input.json', report['input_sha256']
    )
    (experiment,) = (row for row in report['experiments'] if row['id'] == test)
    require(
        report['reference_checks'] == 'passed'
        and experiment['expectation'] == outcome
        and experiment['origin_free'] is True
        and experiment['probe_radius']['values'] == 1.4
        and experiment['probe_radius']['manifest']['unit'] == 'angstrom',
        f'Unexpected physical certificate for {case}',
    )
    for path in (input_path, reference):
        shutil.copyfile(path, folder / path.name)
    return {
        'kind': 'certified_synthetic_geometry',
        'source': f'{TOPO_FILES}/{ref_relative}',
        'expected': {
            'probe_radius': {'value': 0.14, 'unit': 'nm'},
            'physical_access': outcome,
            'certificate': test,
            'origin': {'value': [0, 0, 0], 'unit': 'nm'},
        },
        'files': {
            f'{case}/input.json': report['input_sha256'],
            f'{case}/system_reference.json': ref_sha,
        },
    }


def build(crystals, pilot, topomt_root, root):
    import cavity_calibration_181l as calibration
    import topomt

    require(
        sha256(Path(calibration.__file__)) == CALIBRATION_SHA256,
        'Use the pinned ElastNetMT calibration recipe',
    )
    require(
        Path(topomt.__file__).resolve().is_relative_to(topomt_root.resolve()),
        'Load TopoMT from the archive that supplies the references',
    )
    root.mkdir()
    reference_bundle = bmt.read_site_ensemble(
        pilot / 'ensemble.json',
        manifest_sha256=PILOT_MANIFEST,
        experimental=True,
    )
    site = bmt.BindingSite.read(pilot / 'site.json', experimental=True)
    reference_id = reference_bundle['reference_occurrence_id']
    reference_order = reference_bundle['occurrences'][reference_id][
        'ordered_observed_source_atom_indices'
    ]
    pdb = Path(msm.systems['T4 lysozyme L99A']['181l.pdb'])
    require(sha256(pdb) == REFERENCE_PDB, 'Unexpected 181L reference revision')
    reference = msm.convert(pdb, to_form='molsysmt.MolSys')
    loaded = {}
    for pdb_id, digest in CRYSTALS.items():
        package_file(crystals, f'{pdb_id}.cif', digest)
        loaded[pdb_id] = calibration._load_crystal(crystals, pdb_id)[0]

    ca_maps = {
        key: calibration._calpha_map(system)
        for key, system in {'181L': reference, **loaded}.items()
    }
    common = sorted(set.intersection(*(set(ca) for ca in ca_maps.values())))
    core = [key for key in common if key[0] not in range(107, 116)]
    require(len(core) == 151, 'Unexpected alignment core')
    anchor = np.asarray(
        puw.get_value(
            msm.structure.get_center(
                reference,
                selection='group_name=="BNZ"',
                structure_indices=0,
                num_threads=1,
                parallel=False,
            )[0],
            to_unit='nm',
        )
    ).reshape(3)

    controls = {}
    for pdb_id in ('4W52', '4W59'):
        observed = loaded[pdb_id]
        aligned = msm.structure.least_rmsd_fit(
            observed,
            selection_fit=[ca_maps[pdb_id][key] for key in core],
            reference_molecular_system=reference,
            reference_selection_fit=[ca_maps['181L'][key] for key in core],
            precision='double',
            **calibration._CPU,
        )
        occurrence_id = f'181l-accessibility/{pdb_id}/A/0'
        row, receptor, pairs = crystal_control(
            pdb_id,
            observed,
            aligned,
            reference,
            site,
            reference_order,
            anchor,
            root,
        )
        controls[occurrence_id] = row
        if pdb_id == '4W52':
            controls[f'{occurrence_id}/missing-member'] = {
                'kind': 'correspondence_refusal',
                'parent_occurrence_id': occurrence_id,
                'expected': missing_correspondence(
                    site, reference, receptor, pairs, reference_order[0]
                ),
            }
    for shell in SHELLS:
        controls[f'topomt/{shell[0]}/origin'] = shell_control(topomt_root, root, *shell)

    write(
        root / 'expected_accessibility.json',
        {
            'schema': 'bindingmt.dev.181l_accessibility_controls@1',
            'scope': 'development controls for preflight; no held-out compound outcomes',
            'reference_occurrence_id': reference_id,
            'reference_ensemble_manifest_sha256': PILOT_MANIFEST,
            'site_definition_sha256': site.to_dict()['content_sha256'],
            'alignment': {
                'reference_pdb_sha256': REFERENCE_PDB,
                'core_residues': [key[0] for key in core],
                'held_out_f_helix': list(range(107, 116)),
                'alignment_only_source': {
                    'url': 'https://files.rcsb.org/download/4W57.cif',
                    'sha256': CRYSTALS['4W57'],
                },
                'topography_anchor': {
                    'kind': 'observed_181l_benzene_centroid',
                    'value': anchor,
                    'unit': 'nm',
                },
                'placement_transform': 'reference ensemble manifest site_to_receptor',
            },
            'topomt_revision': TOPO_REVISION,
            'elastnetmt_calibration_revision': CALIBRATION_REVISION,
            'elastnetmt_calibration_sha256': CALIBRATION_SHA256,
            'by_occurrence_id': controls,
        },
    )


def verify(root, digest):
    manifest = read(package_file(root, 'expected_accessibility.json', digest))
    for occurrence_id, row in manifest['by_occurrence_id'].items():
        for relative, expected in row.get('files', {}).items():
            path = root / relative
            package_file(path.parent, path.name, expected)
        if row['kind'] != 'crystal_geometry':
            continue
        folder = root / row['pdb_id']
        observed = msm.h5msm.read(folder / 'observed.h5msm')
        region = bmt.BindingSite.region_from_dict(
            read(folder / 'region.json'), experimental=True
        )
        projection = region['projection']
        ordered = row['ordered_observed_atom_indices']
        require(
            projection['coverage'] == 'complete', f'{occurrence_id}: incomplete map'
        )
        require(
            projection['exported_target_atom_indices'] == ordered,
            f'{occurrence_id}: reordered site',
        )
        require(
            projection['axes']['chemical_state_index'] == row['chemical_state_index']
            and list(msm.get(observed, structure_chemical_state_index=True))
            == [row['chemical_state_index']],
            f'{occurrence_id}: changed local chemical state',
        )
        deposit = read(folder / 'deposit_atom_map.json')[
            'output_to_source_atom_indices'
        ]
        require(
            len(deposit) == row['mapped_heavy_atoms'] == msm.get(observed, n_atoms=True)
            and [deposit[index] for index in ordered]
            == row['ordered_deposit_atom_indices'],
            f'{occurrence_id}: changed deposited atom identities',
        )
        require(
            np.isfinite(coordinates(observed)[0, ordered]).all(),
            f'{occurrence_id}: nonfinite site',
        )


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='operation', required=True)
    command = commands.add_parser('build')
    for name in ('crystals', 'pilot', 'topomt_root', 'root'):
        command.add_argument(name, type=Path)
    command = commands.add_parser('verify')
    command.add_argument('root', type=Path)
    command.add_argument('digest')
    args = parser.parse_args()
    if args.operation == 'build':
        build(args.crystals, args.pilot, args.topomt_root, args.root)
    else:
        verify(args.root, args.digest)
