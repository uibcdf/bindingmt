"""Recover one frozen panel assembly and verify its full observed atom axis."""

import argparse
import gzip
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import molsysmt as msm
import numpy as np
from molsysmt import _rust
from molsysmt import pyunitwizard as puw

DATA = Path(__file__).resolve().parent.parent
CASES = {
    '1STP': ('BTN', 121, '300', 16, [0, 2, 4, 6], 1001, 4, 71, 0.42),
    '1HSG': ('MK1', 198, '902', 45, [0, 1], 1686, 1, 0, 1.0),
}
OCCUPANCY_FIX = '172888f653dd834ab004f603bcbc979722f736f6'
ATOM_LABELS = ('atom_name', 'atom_type', 'group_id', 'group_name', 'chain_name')


def digest(data):
    return hashlib.sha256(data).hexdigest()


def array_digest(values):
    return digest(np.ascontiguousarray(values, dtype='<f8').tobytes())


def open_frozen(folder, filename, manifest_key, decoded_key):
    root = DATA / folder
    manifest = json.loads((root / 'manifest.json').read_text())
    record = next(item for item in manifest[manifest_key] if item['path'] == filename)
    path = root / filename
    compressed = path.read_bytes()
    assert digest(compressed) == record['sha256'], path
    decoded = gzip.decompress(compressed)
    assert digest(decoded) == record[decoded_key], path
    return path, decoded, record


def get(system, **kwargs):
    return msm.get(system, get_missing_bonds=False, **kwargs)


def coordinates(system):
    return puw.get_value(
        get(system, coordinates=True, structure_indices=0), to_unit='nm'
    )


def labels(system, selection='all'):
    return get(
        system,
        element='atom',
        selection=selection,
        output_type='dictionary',
        **dict.fromkeys(ATOM_LABELS, True),
    )


def git(root, *args):
    return subprocess.check_output(['git', '-C', str(root), *args], text=True).strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case', choices=CASES)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    args.output.mkdir()

    provider_root = Path(msm.__file__).resolve().parents[1]
    provider_commit = git(provider_root, 'rev-parse', 'HEAD')
    git(provider_root, 'merge-base', '--is-ancestor', OCCUPANCY_FIX, provider_commit)
    assert not git(provider_root, 'status', '--porcelain', '--untracked-files=no')
    extension = Path(_rust.__file__).resolve()
    (
        ligand,
        target_group,
        author_id,
        heavy_atoms,
        chains,
        count,
        copies,
        nonunit,
        minimum,
    ) = CASES[args.case]
    path, _, frozen = open_frozen(
        'panel_admission_2026-11-04', f'{args.case}.pdb.gz', 'records', 'content_sha256'
    )
    source = msm.convert(path, to_form='molsysmt.MolSys', get_missing_bonds=False)
    ops = get(source, bioassembly=True)['1']
    source_occupancy = np.asarray(get(source, occupancy=True, structure_indices=0))
    assert source_occupancy.shape == (1, count)
    assert np.count_nonzero(source_occupancy != 1.0) == nonunit
    np.testing.assert_allclose(source_occupancy.min(), minimum, rtol=0, atol=1e-7)
    source_xyz = coordinates(source).copy()
    source_labels = labels(source)
    chain_sets = ops['chain_indices']
    if np.ndim(chain_sets[0]) == 0:
        chain_sets = [chain_sets]
    for chain_set in chain_sets:
        chosen = msm.select(
            source, selection=f'chain_index in {list(map(int, chain_set))}'
        )
        np.testing.assert_array_equal(chosen, np.arange(count))

    operations = [
        {
            'index': index,
            'rotation': rotation.tolist(),
            'translation_nm': puw.get_value(translation, to_unit='nm').tolist(),
            'assembly_atom_range': [index * count, (index + 1) * count],
            'source_atom_range': [0, count],
        }
        for index, (rotation, translation) in enumerate(
            zip(ops['rotations'], ops['translations'], strict=True)
        )
    ]
    assert len(operations) == copies
    assembly = msm.build.make_bioassembly(source, bioassembly='1', structure_indices=0)
    path = args.output / 'observed.h5msm'
    observed = {}
    for boundary, system in (('assembly', assembly), ('readback', None)):
        if system is None:
            msm.h5msm.write(assembly, path, format_version='1.0')
            system = msm.h5msm.read(path)
        xyz = coordinates(system)
        occupancy = get(system, occupancy=True, structure_indices=0)
        np.testing.assert_array_equal(occupancy, np.tile(source_occupancy, (1, copies)))
        current_labels = labels(system)
        for attr in ATOM_LABELS:
            np.testing.assert_array_equal(
                current_labels[attr], np.tile(source_labels[attr], copies)
            )
        for op in operations:
            start, stop = op['assembly_atom_range']
            expected = source_xyz @ np.asarray(op['rotation']).T + op['translation_nm']
            np.testing.assert_allclose(xyz[:, start:stop], expected, rtol=0, atol=1e-12)
        groups = msm.select(
            system, selection=f'group_name=="{ligand}"', element='group'
        )
        assert list(groups) == [
            target_group + i * (206 if copies == 4 else 326) for i in range(copies)
        ]
        group_selection = f'group_index=={target_group}'
        target = msm.select(system, selection=group_selection)
        assert len(target) == heavy_atoms
        assert (
            str(
                get(system, element='group', selection=group_selection, group_id=True)[
                    0
                ]
            )
            == author_id
        )
        assert 'H' not in np.asarray(current_labels['atom_type'])[target]
        protein = msm.select(system, selection='group_type=="amino acid"')
        np.testing.assert_array_equal(
            np.unique(get(system, element='atom', selection=protein, chain_index=True)),
            chains,
        )
        observed[boundary] = {
            'occupancy_sha256_f64le': array_digest(occupancy),
            'coordinates_nm_sha256_f64le': array_digest(xyz),
            'target_atom_indices': list(map(int, target)),
            'target_atom_names': np.asarray(current_labels['atom_name'])[
                target
            ].tolist(),
            'target_coordinates_nm_sha256_f64le': array_digest(xyz[:, target]),
            'target_group_index': target_group,
            'target_author_id': author_id,
            'all_ligand_group_indices': list(map(int, groups)),
            'protein_chain_indices': chains,
            'protein_atoms': len(protein),
        }
    assert observed['assembly'] == observed['readback']
    np.testing.assert_array_equal(coordinates(source), source_xyz)
    np.testing.assert_array_equal(
        get(source, occupancy=True, structure_indices=0), source_occupancy
    )
    receipt = {
        'case': args.case,
        'owner_issue': 'https://git.uibcdf.org/MolI/bindingmt/issues/8',
        'source': frozen,
        'source_atoms': count,
        'source_groups': int(get(source, n_groups=True)),
        'source_occupancy_sha256_f64le': array_digest(source_occupancy),
        'source_occupancy_nonunit': nonunit,
        'source_occupancy_minimum': float(source_occupancy.min()),
        'assembly': '1',
        'structure_index': 0,
        'assembly_atoms': count * copies,
        'operations': operations,
        'verified_atom_labels': ATOM_LABELS,
        'operator_coordinates_nm_atol': 1e-12,
        'verified': observed['readback'],
        'observed_h5msm_sha256': digest(path.read_bytes()),
        'producer_sha256': digest(Path(__file__).read_bytes()),
        'bindingmt_base_commit': git(DATA, 'rev-parse', 'HEAD'),
        'molsysmt_commit': provider_commit,
        'molsysmt_module': str(Path(msm.__file__).resolve()),
        'molsysmt_extension': str(extension),
        'molsysmt_extension_sha256': digest(extension.read_bytes()),
        'python': sys.version,
        'pyunitwizard_module': str(Path(puw.__file__).resolve()),
        'units': 'Pint, nm/ps',
    }
    (args.output / 'observed.json').write_text(json.dumps(receipt, indent=2) + '\n')
    print(args.case, count * copies, observed['readback']['occupancy_sha256_f64le'])


if __name__ == '__main__':
    main()
