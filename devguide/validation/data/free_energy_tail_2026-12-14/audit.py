"""Recheck the four archived hydrogen relaxations and their fixed axes."""

import argparse
import json
from hashlib import sha256
from pathlib import Path

import molsysmt as msm
import numpy as np


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read(folder, relaxed, count):
    manifest = json.loads((folder / 'preparation.json').read_text())
    result = json.loads((relaxed / 'relaxation.json').read_text())
    report = result['report']
    start = folder / 'carrier.h5msm'
    end = relaxed / 'hydrogens.h5msm'
    require(
        result['source_file_sha256'] == digest(folder / 'preparation.json')
        and digest(start) == manifest['input_sha256']['carrier']
        and digest(end) == result['carrier_sha256'],
        'Wrong receipt or coordinates.',
    )
    require(
        report['converged']
        and report['iterations'] <= report['max_iterations']
        and report['force_rms']['unit'] == report['force_tolerance']['unit']
        and 0 <= report['force_rms']['value'] <= report['force_tolerance']['value']
        and report['final_energy']['unit'] == report['initial_energy']['unit']
        and report['final_energy']['value'] <= report['initial_energy']['value'],
        'Hydrogen relaxation failed.',
    )
    systems = [msm.h5msm.read(str(p)) for p in (start, end)]
    fixed = msm.select(systems[0], selection='atom_type!="H"')
    mobile = msm.select(systems[0], selection='atom_type=="H"')
    require(
        list(fixed) == report['fixed_particle_indices']
        and list(mobile) == report['mobile_atom_indices']
        and len(fixed) == result['n_fixed']
        and len(mobile) == result['n_mobile'],
        'Changed fixed or mobile population.',
    )
    puw = msm.pyunitwizard
    xyz = [
        puw.get_value(msm.get(s, element='atom', coordinates=True), to_unit='nm')[0]
        for s in systems
    ]
    require(
        np.array_equal(xyz[0][fixed], xyz[1][fixed])
        and not np.array_equal(xyz[0][mobile], xyz[1][mobile]),
        'Unexpected displacement.',
    )
    labels = msm.get(systems[1], element='group', group_name=True)
    require(
        len(labels) == count + 1
        and labels[count - 1] == ('LYS' if count == 162 else 'LEU'),
        'Wrong terminus.',
    )
    model = msm.molecular_mechanics.import_amber_model(
        systems[1],
        folder / 'complex.prmtop',
        manifest['atom_maps']['complex'],
        structure_indices=[0],
    )
    require(
        model['report']
        == json.loads((folder / 'models.json').read_text())['imports']['complex'],
        'Wrong parent on the new coordinates.',
    )
    row = dict(
        iterations=report['iterations'],
        force_rms=report['force_rms'],
        heavy=len(fixed),
        hydrogen=len(mobile),
        contacts={},
    )
    selections = {
        'Lys162': ('group_index==161', 'all'),
        'interface': (f'group_index<{count}', f'group_index=={count}'),
    }
    if count == 164:
        selections['added'] = ('group_index in [162,163]', 'all')
        distances = msm.structure.get_distances(
            systems[1],
            selection='group_index in [162,163] and atom_type!="H"',
            selection_2='group_index==164 and atom_type!="H"',
            pbc=False,
            use_gpu=False,
        )
        row['minimum_tail_ligand_nm'] = float(
            np.min(puw.get_value(distances, to_unit='nm'))
        )
    for name, (first, second) in selections.items():
        counts = []
        for key, s in zip(('before', 'after'), systems, strict=True):
            contacts = msm.structure.get_steric_overlaps(
                s,
                first,
                second,
                exclude_bonded_within=3,
                include_hydrogens=True,
                overlap_threshold='0.04 nm',
                max_witnesses=20,
            )
            require(
                contacts['status'] == 'evaluated'
                and contacts['n_pairs_unassessed'] == 0,
                'Incomplete coverage.',
            )
            if name != 'Lys162' or count == 162:
                prior = result[key]['interface' if name == 'interface' else 'end']
                changed = [
                    k
                    for k in contacts.keys() | prior.keys()
                    if contacts.get(k) != prior.get(k)
                ]
                require(
                    not changed, f'Steric evidence changed on readback in {changed}.'
                )
            counts.append(contacts['n_overlaps'])
        row['contacts'][name] = counts
    return row


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('observed', type=Path)
    parser.add_argument('receipt', type=Path)
    args = parser.parse_args()
    summary = {}
    for label, n, parents in (
        ('observed', 162, args.observed),
        ('full', 164, args.receipt / 'parents'),
    ):
        summary[label] = {}
        for pdb in ('181L', '187L'):
            summary[label][pdb] = read(
                parents / pdb, args.receipt / 'hydrogen' / label / pdb, n
            )
    print(json.dumps(summary, indent=2, allow_nan=False))
