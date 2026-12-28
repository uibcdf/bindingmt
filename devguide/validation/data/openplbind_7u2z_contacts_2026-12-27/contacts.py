"""Revisit the eight registered rank-one 7U2Z poses without importing Vina."""

import argparse
import json
import runpy
import sys
from hashlib import sha256
from pathlib import Path

import molsysmt as msm
import numpy as np

import bindingmt as bmt
from bindingmt import pyunitwizard as puw

ROOT = Path(__file__).resolve().parent.parent
PAIRS = ROOT / 'openplbind_7u2z_pairs_2026-12-27/pairs.py'
REVIEW = ROOT / 'openplbind_7u2z_review_2026-12-27/review.py'
RECEIPT = '4fee4c4eeb680dd5dc6e2a56a7e61b9940215acf65a57f531ee127d52425ef85'
if not __debug__ or (
    sha256(PAIRS.read_bytes()).hexdigest()
    != '3b25fb37cc8e8da0175671f8bfea11ea34aa7427f2e5201843d71e4ede371007'
    or sha256(REVIEW.read_bytes()).hexdigest()
    != 'cfba8918a550618c8b0bdc2bddb96cd1c7fdfd254cf2471e7df07e085f4cab78'
):
    raise RuntimeError('Require assertions and the original paired and pilot scripts.')
case = runpy.run_path(str(PAIRS))
prior = runpy.run_path(str(REVIEW))
read, sha = case['read'], case['sha']


def outcomes(reference, dry, wet):
    """Classify original contacts per seed before pooling any counts."""
    return dict(
        both=reference & dry & wet,
        restored=(reference & wet) - dry,
        lost=(reference & dry) - wet,
        neither=reference - dry - wet,
    )


def ranked_pose(study, key, entry, request):
    raw = read(study / 'search' / key / 'result.json', entry['sha256'])
    result = bmt.DockingResult.from_dict(raw)
    assert result.to_dict() == raw and bmt.audit_result(raw)['status'] == 'consistent'
    assert result.provenance['seed'] == request['seed']
    assert len(result.poses) == len(entry['poses']) and entry['searches'] == 1
    pose, measured = result.poses[0], entry['poses'][0]
    assert pose.rank == measured['rank'] == 1
    assert pose.pose_id == measured['pose_id'] == 'pose_1'
    assert pose.receptor_state_id == request['ids']['receptor_state_id']
    assert pose.partner_state_id == request['ids']['partner_state_id']
    return pose, measured


def measure(data):
    study = data / 'openplbind-7u2z-pairs-20261227/study'
    record = read(study / 'read-search.json', RECEIPT)
    ticket = read(study / 'search/requests.json', record['requests_sha256'])
    assert ticket['registration'] == sha(case['PLAN']) == case['REGISTRATION']
    assert ticket['producer'] == sha(PAIRS)
    order = [f'{s}-{a}' for s, arms in case['ORDER'].items() for a in arms]
    assert list(record['arms']) == list(ticket['requests']) == order
    controls = data / 'candidate-controls-3611a93c-20261226'
    frozen = read(
        controls / 'reference.json',
        '5d03e713f1847f2baed2eda70d62d9e10ea27866d5fe341a43485cd24faaa6d9',
    )
    assert frozen['comparison']['matches'] == 1 and frozen['comparison']['complete']
    assert frozen['contact_cutoff_angstrom'] == 4
    original = set(map(tuple, frozen['reference_pairs']))
    assert len(original) == 45

    def checked(name):
        path = controls / 'inputs' / name
        if sha(path) != ticket['inputs'][name]:
            raise ValueError(f'Unexpected original input {name}')
        return path

    system = msm.h5msm.read(str(checked('observed.h5msm')))
    axis = read(checked('observed-axis.json'))['output_to_original_atom_indices']
    assert len(set(axis)) == len(axis) == msm.get(system, n_atoms=True) == 2878
    protein = msm.select(system, 'chain_id=="B" and group_type=="amino acid"')
    ligand = msm.select(system, 'chain_id=="E"')
    waters = msm.select(
        system, 'chain_id=="H" and group_name=="HOH" and atom_name=="O"'
    )
    assert (len(protein), len(ligand), len(waters)) == (2785, 25, 67)
    assert [axis[i] for i in ligand] == read(checked('fixed-state.json'))[
        'ligand_to_original_axis'
    ]
    declaration = read(checked('ligand-prepared-declaration.json'))
    positions = prior['heavy_positions'](read(checked('ligand-axis.json')), declaration)
    assert positions == frozen['ligand_positions']
    atoms = msm.get(system, element='atom', atom_name=True)
    ids = msm.get(system, element='atom', group_id=True)
    residues = msm.get(system, element='atom', group_name=True)
    names = [atoms[i] for i in ligand]
    assert names == [declaration['atom_names'][i] for i in positions]
    fragment = [i for i in ligand if atoms[i] in prior['FLUOROPHENYL']]
    rest = [i for i in ligand if i not in fragment]
    assert len(fragment) == 7 and len(set(names)) == 25
    labels = {axis[i]: f'{residues[i]}{ids[i]}.{atoms[i]}' for i in protein}
    partners = {axis[i]: atoms[i] for i in ligand}

    def contacts(placed):
        (pairs,) = msm.structure.get_contacts(
            placed,
            selection=protein,
            selection_2=ligand,
            structure_indices=[0],
            threshold=puw.quantity(4, 'angstrom'),
            output_type='pairs',
            output_indices='atom',
            cell_list=False,
            pbc=False,
            **prior['CPU'],
        )
        return {(axis[i], axis[j]) for i, j in pairs}

    assert contacts(system) == original
    rows, by_arm = {}, {}
    for key in order:
        request = ticket['requests'][key]
        assert key == f'{request["seed"]}-{request["arm"]}'
        pose, first = ranked_pose(study, key, record['arms'][key], request)
        xyz = puw.get_value(pose.coordinates, to_unit='angstrom')
        assert xyz.shape == (26, 3) and np.isfinite(xyz).all()
        placed = msm.copy(system)
        msm.set(
            placed,
            selection=ligand,
            structure_indices=[0],
            coordinates=puw.quantity(xyz[positions][None], 'angstrom'),
        )
        current = contacts(placed)
        assert sorted(map(list, current)) == first['direct_pairs']
        assert len(current & original) == first['retained']
        by_arm[key] = current
        rmsd = {}
        for label, indices in [
            ('all', ligand),
            ('fluorophenyl', fragment),
            ('other', rest),
        ]:
            distance = msm.structure.get_rmsd(
                placed,
                selection=indices,
                reference_molecular_system=system,
                reference_selection=indices,
                **prior['CPU'],
            )
            rmsd[label] = float(puw.get_value(distance, to_unit='angstrom')[0])
        np.testing.assert_allclose(
            rmsd['all'], first['rmsd_angstrom'], atol=1e-8, rtol=0
        )
        movement = prior['distances'](
            placed, ligand, ligand, molecular_system_2=system, pairs=True
        )
        matrix = prior['distances'](placed, waters, ligand)
        water_ids = [str(ids[i]) for i in waters]
        screen = prior['water_screen'](placed, waters, ligand, water_ids, names, matrix)
        rows[key] = dict(
            rmsd={k: round(v, 6) for k, v in rmsd.items()},
            displacement={
                k: round(float(v), 6) for k, v in zip(names, movement, strict=True)
            },
            retained=len(original & current),
            extra=len(current - original),
            water_overlaps=screen['pairs'],
            fluorine_to_oxygen={
                water: round(float(matrix[water_ids.index(water), names.index('F')]), 6)
                for water in ('556', '565')
            },
        )
    blocks = {}
    for seed in case['ORDER']:
        partition = outcomes(original, by_arm[f'{seed}-dry'], by_arm[f'{seed}-wet'])
        blocks[str(seed)] = {k: sorted(map(list, v)) for k, v in partition.items()}
    catalog = [
        dict(
            pair=[a, b],
            protein=labels[a],
            ligand=partners[b],
            dry=[s for s in case['ORDER'] if (a, b) in by_arm[f'{s}-dry']],
            wet=[s for s in case['ORDER'] if (a, b) in by_arm[f'{s}-wet']],
        )
        for a, b in sorted(original)
    ]
    return dict(
        paired_receipt=RECEIPT,
        rank=1,
        additional_searches=0,
        length_unit='angstrom',
        contact_cutoff=4,
        water_overlap_threshold=0.4,
        arms=rows,
        per_seed=blocks,
        observed_pairs=catalog,
    )


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('local_data', type=Path)
    args = parser.parse_args()
    result = measure(args.local_data)
    assert 'vina' not in sys.modules
    print(json.dumps(result, indent=2, allow_nan=False))
