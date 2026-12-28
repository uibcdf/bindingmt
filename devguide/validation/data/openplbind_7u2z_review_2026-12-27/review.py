"""Explain the saved dry 7U2Z poses in the original frame without running Vina."""

import argparse
import runpy
import sys
from collections import Counter
from pathlib import Path

import molsysmt as msm
import numpy as np

import bindingmt as bmt

puw = msm.pyunitwizard
HERE = Path(__file__).resolve().parent
DRY = HERE.parent / 'openplbind_7u2z_2026-12-26/redock.py'
original = runpy.run_path(str(DRY))
read, sha = original['read'], original['sha']
CPU = dict(use_gpu=False, parallel=False, num_threads=1)
FLUOROPHENYL = {'F', 'C13', 'C14', 'C15', 'C16', 'C17', 'C18'}
WATER_SHA = '8d541a1e74ec3ab85dadaf64e991ce5f860d9171c6222874e7fd72446de363ff'
CONTROL_SHA = 'b720d05716633c9993198aa3f3df6d056380ecc6d41756f695445c350d77d852'
RESULT_SHA = '2a64294b9ecb23c2cb5c679fd82de426b4245738661b3f09548f2a3744ecd119'


def inventory(folder, expected):
    path = folder / 'SHA256SUMS'
    assert sha(path) == expected
    return {
        name: digest
        for digest, name in (
            line.split('  ', 1) for line in path.read_text().splitlines()
        )
    }


def heavy_positions(order, declaration):
    """The writer keeps one polar hydrogen on the original 45-atom axis."""
    assert order == declaration['metadata']['retained_atom_indices']
    assert len(order) == declaration['n_atoms'] == 26
    assert sorted(order) == [*range(25), 40]
    assert declaration['atom_names'][order.index(40)] == 'H41'
    return [order.index(i) for i in range(25)]


def load(root):
    controls = root / 'candidate-controls-3611a93c-20261226'
    results = root / 'candidate-results-3611a93c-20261226'
    control = inventory(controls, CONTROL_SHA)
    saved = inventory(results, RESULT_SHA)
    evaluation = read(results / 'evaluation.json', saved['evaluation.json'])
    receipt = read(results / 'readback/receipt.json', saved['readback/receipt.json'])
    assert receipt['original_exit'] == 1 and receipt['additional_searches'] == 0
    assert (
        receipt['searches'] == 1 and receipt['poses'] == len(evaluation['poses']) == 5
    )
    assert (
        receipt['result_sha256']
        == evaluation['result_sha256']
        == saved['search/result.json']
    )
    assert evaluation['recipe_sha256'] == sha(DRY)
    reuse = read(controls / 'run.json', control['run.json'])['reuse']
    assert sha(root / reuse['L7C.cif']) == evaluation['comparison']['ccd_sha256']
    assert evaluation['alignment'] == 'none' and evaluation['rmsd_unit'] == 'angstrom'
    assert evaluation['threshold'] == 2 and evaluation['contact_cutoff_angstrom'] == 4
    assert (
        evaluation['comparison']['complete']
        and evaluation['comparison']['matches'] == 1
    )
    record = read(results / 'search/result.json', receipt['result_sha256'])
    assert bmt.audit_result(record)['status'] == 'consistent'
    result = bmt.DockingResult.from_dict(record)
    assert result.to_dict() == record and len(result.poses) == receipt['poses']

    def input_json(name):
        return read(controls / 'inputs' / name, control['inputs/' + name])

    wet = read(HERE.parent / 'openplbind_7u2z_water_context_2026-11-26.json', WATER_SHA)
    (view,) = (v for v in wet['saved_views'] if v['role'] == 'assembly-2-observed')
    path = controls / 'inputs/observed.h5msm'
    assert sha(path) == view['sha256'] == control['inputs/observed.h5msm']
    assert view['atom_map_sha256'] == control['inputs/observed-axis.json']
    reference = msm.h5msm.read(str(path))
    axis = input_json('observed-axis.json')['output_to_original_atom_indices']
    assert len(set(axis)) == len(axis) == msm.get(reference, n_atoms=True) == 2878
    fixed = input_json('fixed-state.json')
    order = input_json('ligand-axis.json')
    declaration = input_json('ligand-prepared-declaration.json')
    positions = heavy_positions(order, declaration)
    assert positions == evaluation['ligand_positions']
    assert declaration['torsion_dof'] == 0
    assert declaration['state_id'] == evaluation['input_state_ids']['partner_state_id']
    assert [declaration['atom_names'][i] for i in positions] == list(
        msm.get(reference, element='atom', selection='chain_id=="E"', atom_name=True)
    )
    return reference, axis, fixed, wet, evaluation, result.poses


def distances(system, first, second, **kwargs):
    value = msm.structure.get_distances(
        system, selection=first, selection_2=second, pbc=False, **CPU, **kwargs
    )
    array = puw.get_value(value, to_unit='angstrom')
    assert len(array) == 1 and np.isfinite(array).all()
    return array[0]


def placement(placed, reference, ligand):
    """Separate center motion and residual displacement. Fit only for shape."""
    other = dict(molecular_system_2=reference)
    delta = distances(placed, ligand, ligand, pairs=True, **other)
    assert delta.shape == (len(ligand),)
    center = distances(
        placed, ligand, ligand, center_of_atoms=True, center_of_atoms_2=True, **other
    ).item()
    fit = msm.structure.get_least_rmsd(
        placed,
        selection=ligand,
        reference_molecular_system=reference,
        reference_selection=ligand,
        **CPU,
    )
    shape = float(puw.get_value(fit, to_unit='angstrom')[0])
    mean_square = float(np.mean(delta**2))
    centered_square = mean_square - center**2
    assert centered_square >= -1e-10 and 0 <= shape**2 <= centered_square + 1e-9
    return dict(
        rmsd=mean_square**0.5,
        center_shift=center,
        centered_rmsd=max(0.0, centered_square) ** 0.5,
        fitted_shape_rmsd=shape,
        atom_displacements=delta.tolist(),
    )


def fragment_report(placed, reference, ligand, names, displacement):
    """Describe two complementary atom sets without changing the recovery metric."""
    assert FLUOROPHENYL <= set(names) and len(names) == len(set(names)) == 25
    fragments = {}
    contributions = []
    for label, selected in [
        ('fluorophenyl', FLUOROPHENYL),
        ('other', set(names) - FLUOROPHENYL),
    ]:
        indices = [
            atom for atom, name in zip(ligand, names, strict=True) if name in selected
        ]
        value = msm.structure.get_rmsd(
            placed,
            selection=indices,
            reference_molecular_system=reference,
            reference_selection=indices,
            **CPU,
        )
        rmsd = float(puw.get_value(value, to_unit='angstrom')[0])
        fragments[label] = rmsd
        contributions.append(len(indices) * rmsd**2)
    total = sum(contributions)
    np.testing.assert_allclose(total, 25 * displacement['rmsd'] ** 2, rtol=0, atol=1e-8)
    fragments['fluorophenyl_fraction_squared_error'] = (
        contributions[0] / total if total else None
    )
    return fragments


def observations(reference, ligand, names, waters, ids, wet):
    """Read deposited atom metadata before overlaying any saved coordinates."""
    selected = {w['group_id'] for w in wet['near_waters']}
    result = {'b_factor_unit': 'angstrom**2'}
    for key, indices, labels in [('ligand', ligand, names), ('water', waters, ids)]:
        occ = msm.get(reference, element='atom', selection=indices, occupancy=True)
        b = msm.get(reference, element='atom', selection=indices, b_factor=True)
        values = puw.get_value(b, to_unit=result['b_factor_unit'])
        result[key] = {
            name: dict(occupancy=float(o), b_factor=float(f))
            for name, o, f in zip(labels, occ[0], values[0], strict=True)
            if key == 'ligand' or name in selected
        }
    return result


def contacts(observed, current, labels, receptor):
    """Count exact atom-pair changes on each side, before grouping."""
    partitions = (observed & current, observed - current, current - observed)
    columns = [
        Counter(labels[pair[0 if receptor else 1]] for pair in part)
        for part in partitions
    ]
    return {name: [c[name] for c in columns] for name in sorted(set().union(*columns))}


def water_screen(placed, waters, ligand, ids, names, matrix):
    """Overlay the deposited oxygens without changing the dry receptor."""
    report = msm.structure.get_steric_overlaps(
        placed,
        selection=waters,
        selection_2=ligand,
        structure_index=0,
        radius_definition='vdw',
        overlap_threshold=puw.quantity(0.04, 'nm'),
        include_hydrogens=False,
        exclude_bonded_within=0,
        pbc=False,
        max_witnesses=matrix.size,
    )
    assert report['length_unit'] == 'nm' and report['comparison'] == '>='
    assert report['overlap_threshold_nm'] == 0.04 and report['status'] == 'evaluated'
    assert report['n_pairs_evaluated'] == matrix.size == 1675
    assert report['n_pairs_excluded'] == report['n_pairs_unassessed'] == 0
    assert not report['witnesses_truncated']
    flagged = []
    for witness in report['witnesses']:
        a, b = witness['atom_indices']
        i, j = waters.index(a), ligand.index(b)
        distance = puw.quantity(witness['distance_nm'], report['length_unit'])
        np.testing.assert_allclose(
            puw.get_value(distance, to_unit='angstrom'), matrix[i, j], rtol=0, atol=1e-8
        )
        flagged.append((ids[i], names[j]))
    assert len(set(flagged)) == len(flagged) == report['n_overlaps']
    return dict(
        length_unit=report['length_unit'],
        threshold=report['overlap_threshold_nm'],
        tolerance=report['comparison_tolerance_nm'],
        assessed=report['n_pairs_evaluated'],
        maximum=report['max_overlap_nm'],
        pairs=sorted(flagged),
    )


def water_report(placed, ligand, waters, names, ids, gln_distances, wet):
    matrix = distances(placed, waters, ligand)
    assert matrix.shape == (67, 25)
    nearest = matrix.argmin(axis=1)
    oxygen = matrix[:, names.index('O')]
    limits = wet['joint_oxygen_cutoff_angstrom']
    assert limits == 3.5 and wet['ligand_shell_cutoff_angstrom'] == 4.0
    original_shell = {w['group_id'] for w in wet['near_waters']}
    return dict(
        screen=water_screen(placed, waters, ligand, ids, names, matrix),
        shell=[ids[i] for i, d in enumerate(matrix.min(axis=1)) if d <= 4.0],
        joint=[
            ids[i]
            for i in np.flatnonzero((oxygen <= limits) & (gln_distances <= limits))
        ],
        original_waters={
            name: dict(
                nearest=names[nearest[i]],
                minimum=float(matrix[i, nearest[i]]),
                carboxamide=float(oxygen[i]),
                gln185=float(gln_distances[i]),
            )
            for i, name in enumerate(ids)
            if name in original_shell
        },
    )


def check_waters(row, wet):
    assert set(row['shell']) == {'501', '556', '565'} and not row['joint']
    for item in wet['near_waters']:
        witness = row['original_waters'][item['group_id']]
        assert witness['nearest'] == item['nearest_ligand_atom']
        np.testing.assert_allclose(
            [witness['minimum'], witness['carboxamide'], witness['gln185']],
            [
                item['minimum_ligand_distance_angstrom'],
                item['distance_to_carboxamide_oxygen_angstrom'],
                item['distance_to_gln185_backbone_oxygen_angstrom'],
            ],
            atol=1e-8,
            rtol=0,
        )


def review(root):
    reference, axis, fixed, wet, previous, poses = load(root)

    def select(query):
        return list(map(int, msm.select(reference, query)))

    protein = select('chain_id=="B" and group_type=="amino acid"')
    ligand = select('chain_id=="E"')
    tyr = select('chain_id=="B" and group_id=="216" and group_name=="TYR"')
    waters = select('chain_id=="H" and group_name=="HOH" and atom_name=="O"')
    gln = select(
        'chain_id=="B" and group_id=="185" and group_name=="GLN" and atom_name=="O"'
    )
    assert (len(protein), len(ligand), len(waters), len(gln)) == (2785, 25, 67, 1)
    assert [axis[i] for i in ligand] == fixed['ligand_to_original_axis']
    assert axis[gln[0]] == wet['gln185_backbone_oxygen']['atom_index']

    def column(field):
        return list(msm.get(reference, element='atom', **{field: True}))

    atoms, groups, group_names, ids = map(
        column, ('atom_name', 'group_index', 'group_name', 'group_id')
    )
    labels = {axis[i]: f'{group_names[i]}{ids[i]}' for i in protein}
    ligand_labels = {axis[i]: atoms[i] for i in ligand}
    names = list(ligand_labels.values())
    assert (
        len(set(names)) == 25
        and axis[ligand[names.index('O')]] == wet['carboxamide_oxygen']['atom_index']
    )
    tyr_names = [atoms[i] for i in tyr]
    assert tyr_names == fixed['hypothesis']['observed_tyr216_atom_names']
    water_ids = [str(ids[i]) for i in waters]
    assert len(set(water_ids)) == 67
    for w in wet['near_waters']:
        assert axis[waters[water_ids.index(w['group_id'])]] == w['atom_index']
    gln_distances = distances(reference, waters, gln)[:, 0]
    deposited = observations(reference, ligand, names, waters, water_ids, wet)
    observed = set(map(tuple, previous['reference_pairs']))
    reference_groups = set(map(tuple, previous['reference_group_pairs']))
    assert len(observed) == 45 and len(reference_groups) == 11

    def inspect(placed, expected, expected_groups):
        pairs, residues, screen = original['geometry'](
            placed, protein, ligand, axis, groups, 4.0
        )
        assert pairs == expected and residues == expected_groups
        assert screen['n_overlaps'] == 0
        tyr_matrix = distances(placed, tyr, ligand)
        a, b = np.unravel_index(tyr_matrix.argmin(), tyr_matrix.shape)
        oh = tyr_matrix[tyr_names.index('OH')]
        displacement = placement(placed, reference, ligand)
        return dict(
            placement=displacement,
            fragment_rmsd=fragment_report(
                placed, reference, ligand, names, displacement
            ),
            residue_contacts=contacts(observed, pairs, labels, True),
            ligand_contacts=contacts(observed, pairs, ligand_labels, False),
            water=water_report(
                placed, ligand, waters, names, water_ids, gln_distances, wet
            ),
            tyr216=dict(
                nearest=[tyr_names[a], names[b]],
                minimum=float(tyr_matrix[a, b]),
                hydroxyl_minimum=float(oh.min()),
                hydroxyl_nearest=names[oh.argmin()],
            ),
        )

    baseline = inspect(msm.copy(reference), observed, reference_groups)
    assert baseline['placement']['rmsd'] == 0
    check_waters(baseline['water'], wet)
    rows = []
    for rank, (pose, outcome) in enumerate(
        zip(poses, previous['poses'], strict=True), 1
    ):
        assert (
            rank == pose.rank == outcome['rank'] and pose.pose_id == outcome['pose_id']
        )
        coords = puw.get_value(pose.coordinates, to_unit='angstrom')
        assert coords.shape == (26, 3) and np.isfinite(coords).all()
        placed = msm.copy(reference)
        msm.set(
            placed,
            selection=ligand,
            structure_indices=[0],
            coordinates=puw.quantity(
                coords[previous['ligand_positions']][None, :, :], 'angstrom'
            ),
        )
        pairs = set(map(tuple, outcome['direct_pairs']))
        residues = set(map(tuple, outcome['direct_groups']))
        row = inspect(placed, pairs, residues)
        rmsd = row['placement']['rmsd']
        np.testing.assert_allclose(
            [outcome['positional_rmsd'], outcome['symmetry_rmsd']],
            rmsd,
            atol=1e-8,
            rtol=0,
        )
        assert (rmsd <= previous['threshold']) == outcome['recovered']
        assert len(pairs & observed) == outcome['recovered_pairs']
        assert len(residues & reference_groups) == outcome['recovered_groups']
        rows.append(dict(rank=rank, pose_id=pose.pose_id, **row))
    assert 'vina' not in sys.modules
    return dict(
        pdb='7U2Z',
        original_searches=1,
        new_searches=0,
        length_unit='angstrom',
        contact_columns=['retained', 'lost', 'gained'],
        ligand_axis=names,
        deposited=deposited,
        observed=baseline,
        poses=rows,
    )


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('local_data', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    original['save'](args.output, review(args.local_data))
