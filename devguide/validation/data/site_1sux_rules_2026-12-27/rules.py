"""Check two published site criteria on the pinned 1SUX/BTS observation."""

import argparse
import json
import runpy
from collections import Counter
from hashlib import sha256
from pathlib import Path

import molsysmt as msm

from bindingmt import pyunitwizard as puw

FIRST = Path(__file__).resolve().parent.parent / 'site_1sux_2026-12-27/compare.py'
if not __debug__ or sha256(FIRST.read_bytes()).hexdigest() != (
    '5bbd101f0e97254fe5ab6a895d4ff099556d0c7b9bc41f046dee12c805df5441'
):
    raise RuntimeError('Require assertions and the original 1SUX comparison.')
case = runpy.run_path(str(FIRST))
RECORDS = '7ec5688d620204b5c48a4daccbd3d5e317c1c9dd5fb011d494c8efd51cf6c1b7'
SUMMARY = '85fb40d687570d87657c266c214dcb4806acad2e291439189b6a5e60fe049381'


def read(path, digest):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != digest:
        raise ValueError(f'Unexpected input digest for {path.name}')
    return json.loads(raw)


def strict_witnesses(screen):
    """An inclusive screen can witness the strict rule only away from equality."""
    assert screen['length_unit'] == 'nm' and screen['comparison'] == '>='
    assert screen['status'] == 'evaluated'
    assert not screen['witnesses_truncated']
    assert screen['n_pairs_unassessed'] == screen['n_pairs_excluded'] == 0
    assert len(screen['witnesses']) == screen['n_overlaps']
    edge = screen['overlap_threshold_nm']
    if any(
        item['overlap_nm'] <= edge + screen['comparison_tolerance_nm']
        for item in screen['witnesses']
    ):
        raise ValueError(
            'Strict membership is ambiguous at the inclusive screen boundary.'
        )
    return screen['witnesses']


def measure(receipt, reference):
    ref = read(reference, case['SOURCE'])
    bundle = read(receipt / 'records.json', RECORDS)
    saved = read(receipt / 'summary.json', SUMMARY)
    assert case['summarize'](bundle, ref) == saved
    path = Path(msm.__file__).parent / 'data/pdb/1sux.pdb'
    assert sha256(path.read_bytes()).hexdigest() == case['PDB']
    system = msm.convert(str(path), to_form='molsysmt.MolSys', get_missing_bonds=False)
    axes = bundle['contacts']['protein-4.5']['analyses']['contacts']['calculation']
    groups = msm.get(system, element='atom', group_index=True)
    names = msm.get(system, element='atom', atom_name=True)
    elements = msm.get(system, element='atom', atom_type=True)
    assert set(elements) == {'C', 'N', 'O', 'S'}
    protein = msm.select(system, 'group_type=="amino acid"')
    ligand = msm.select(system, 'group_name=="BTS"')
    for role, axis in [('protein', protein), ('ligand', ligand)]:
        previous = axes['participants'][role]
        assert list(axis) == previous['local_atom_indices']
        assert [int(groups[i]) for i in axis] == previous['group_indices']
    assert (len(protein), len(ligand)) == (3818, 17)
    # Reproduce the full heavy-atom ROAD membership on the same two axes.
    (pairs,) = msm.structure.get_contacts(
        system,
        selection=protein,
        selection_2=ligand,
        structure_indices=[0],
        threshold=puw.quantity(4.5, 'angstrom'),
        output_type='pairs',
        output_indices='atom',
        pbc=False,
        use_gpu=False,
        cell_list=False,
        parallel=False,
        num_threads=1,
    )
    assert sorted(map(tuple, pairs)) == sorted(map(tuple, axes['local_pairs']))
    road = Counter(int(groups[i]) for i, _ in pairs)

    def screen(first):
        result = msm.structure.get_steric_overlaps(
            system,
            selection=first,
            selection_2=ligand,
            structure_index=0,
            radius_definition='vdw',
            overlap_threshold=puw.quantity(-0.5, 'angstrom'),
            include_hydrogens=False,
            exclude_bonded_within=0,
            pbc=False,
        )
        assert result['n_pairs_evaluated'] == len(first) * len(ligand)
        assert result['overlap_threshold_nm'] == -0.05
        return result

    full = screen(protein)
    passing = {tuple(w['atom_indices']) for w in strict_witnesses(full)}
    assert len(passing) == full['n_overlaps']
    qualified = Counter(int(groups[i]) for i, _ in passing)
    radii = msm.physchem.get_atomic_radius(system, definition='vdw')
    values = puw.get_value(radii, to_unit='angstrom')
    table = sorted(
        {
            (element, round(float(r), 6))
            for element, r in zip(elements, values, strict=True)
        }
    )
    assert len(table) == len(set(elements))
    # The largest possible radius cutoff lies inside the ROAD search.
    assert max(r for _, r in table) * 2 + 0.5 < 4.5
    assert set(road) == set(saved['sites']['road']['groups'])
    assert set(qualified) <= set(road)
    rows = []
    for group in sorted(road):
        residue = [i for i in protein if groups[i] == group]
        pair, distance = msm.structure.get_minimum_distances(
            system,
            selection=residue,
            selection_2=ligand,
            structure_indices=[0],
            pbc=False,
        )
        left, right = pair[0]
        i, j = int(residue[left]), int(ligand[right])
        # Test the closest pair itself, independently of other passing pairs.
        closest = (i, j) in passing
        assert closest == (group in qualified)
        local = screen(residue)
        assert {tuple(w['atom_indices']) for w in strict_witnesses(local)} == {
            p for p in passing if groups[p[0]] == group
        }
        maximum = puw.quantity(local['max_overlap_nm'], local['length_unit'])
        rows.append(
            dict(
                group=group,
                residue=bundle['labels'][group][:3],
                road_pairs=road[group],
                radius_pairs=qualified[group],
                closest_atoms=[i, j],
                atom_names=[names[i], names[j]],
                elements=[elements[i], elements[j]],
                closest_passes=closest,
                distance=round(
                    float(puw.get_value(distance, to_unit='angstrom')[0]), 6
                ),
                max_signed_overlap=round(
                    float(puw.get_value(maximum, to_unit='angstrom')), 6
                ),
            )
        )
    assert sorted(qualified) == sorted(saved['sites']['q_biolip']['groups'])
    return dict(
        pdb=case['PDB'],
        reference=case['SOURCE'],
        records=RECORDS,
        ligand=ref['ligand'],
        frame=0,
        length_unit='angstrom',
        elemental_radii=dict(table),
        radius_margin=0.5,
        road_cutoff=4.5,
        assessed=full['n_pairs_evaluated'],
        road_pairs=len(pairs),
        radius_pairs=len(passing),
        radius_atom_pairs=sorted(map(list, passing)),
        residues=rows,
    )


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('receipt', type=Path)
    parser.add_argument('comparison', type=Path)
    args = parser.parse_args()
    print(json.dumps(measure(args.receipt, args.comparison), indent=2, allow_nan=False))
