"""Compare the same solvent oxygen to both partners of the observed 7LA9 site."""

import argparse
import json
import runpy
from pathlib import Path

import molsysmt as msm
import numpy as np
from pyunitwizard.record import QuantityRecord

import bindingmt as bmt
from bindingmt import pyunitwizard as puw

HERE = Path(__file__).resolve().parent
REF = runpy.run_path(str(HERE.parent / 'openplbind_7la9_2026-12-27/reference.py'))
RECORDS = '3121e125362644d8390815bb829a9dec03a5f50a2863218f1e4e248bb6317104'
CUTOFFS = (3.0, 3.2, 3.5, 4.0)
ROLES = ('protein', 'ligand')


def edges(calculation, reverse=False):
    """Read saved contact lengths in Å and orient each pair solvent-first."""
    context = calculation['context']
    assert context['source_id'] == REF['SOURCE']['id']
    assert context['structure_index'] == context['structure_chemical_state_index'] == 0
    assert not context['pbc'] and calculation['group_coverage'] == 'complete'
    values = REF['angstrom'](calculation, 'distances')
    pairs = {}
    for (i, j), d in zip(calculation['local_pairs'], values, strict=True):
        key = (j, i) if reverse else (i, j)
        if key in pairs:
            raise ValueError('Repeated contact in the 7LA9 interface')
        pairs[key] = float(d)
    return pairs


def verify_edges(expected, current):
    if expected.keys() != current.keys():
        raise ValueError('Changed contact partners in the 7LA9 frame')
    for key, value in expected.items():
        if not np.isclose(current[key], value, rtol=0, atol=1e-9):
            raise ValueError('Changed 7LA9 contact distance')


def compare_oxygens(groups, protein, ligand):
    """Count groups by shared oxygen and by the less restrictive group-only rule."""
    left = {i for i, _ in protein}
    right = {i for i, _ in ligand}
    if not right.issubset(groups):
        raise ValueError('An XR7 contact falls outside the ten saved solvent groups')
    same = sorted(left & right)
    protein_groups = {groups[i] for i in left if i in groups}
    ligand_groups = {groups[i] for i in right}
    return dict(
        shared_oxygen=same,
        shared_groups=sorted({groups[i] for i in same}),
        group_only_rule=sorted(protein_groups & ligand_groups),
    )


def contact(system, first, second, cutoff):
    first_role, axis = first
    second_role, other = second
    interface = bmt.calculate_interface_contacts(
        system,
        participants={first_role: axis, second_role: other},
        cutoff=puw.quantity(cutoff, 'angstrom'),
        structure_index=0,
        source_id=REF['SOURCE']['id'],
        max_dense_pairs=len(axis) * len(other),
    )
    return interface.to_dict()


def read(record, cutoff):
    calc = bmt.BindingInterface.from_dict(record, experimental=True).contact_calculation
    assert np.isclose(REF['angstrom'](calc, 'cutoff'), cutoff, rtol=0, atol=1e-12)
    return calc


def portable_distances(values):
    quantity = puw.quantity(np.round(values, 6), 'angstrom')
    return QuantityRecord.from_quantity(
        quantity, field='7LA9.solvent.distances'
    ).to_dict()


def direct_membership(atoms, partners, direct):
    """Separate same-atom coverage from other atoms in a contacting group."""
    direct_groups = {atoms[i]['group_index'] for i in direct}
    return {
        str(i): dict(
            atom=i in direct,
            group=atoms[i]['group_index'] in direct_groups,
        )
        for i in sorted(partners)
    }


def analyze(data, output):
    saved = REF['checked'](data / 'records.json', RECORDS)
    src, assembly = REF['recipe']['read_assembly'](data / '7LA9.cif')
    system = assembly['molecular_system']
    atoms = REF['map_atoms'](src, system, assembly['report'])
    assert saved['source'] == REF['SOURCE'] and atoms == saved['atoms']

    original = {
        k: read(saved['interfaces'][k], 4.0)
        for k in ('waters', 'EDO', 'environment', 'dimer')
    }
    baseline = {k: edges(v, reverse=k == 'environment') for k, v in original.items()}
    assert [len(baseline[k]) for k in ('waters', 'EDO', 'environment', 'dimer')] == [
        14,
        8,
        62,
        115,
    ]
    solvent = REF['solvent_axis'](
        atoms, {k: v['local_pairs'] for k, v in original.items()}
    )
    assert (
        len(solvent) == 13
        and solvent
        == original['environment']['participants']['solvent']['local_atom_indices']
    )
    site = bmt.BindingSite.from_dict(saved['site'], experimental=True)
    footprint = site.views[0]['payload']['source_indices']
    assert (
        sorted(footprint) == sorted({i for i, _ in baseline['dimer']})
        and len(footprint) == 60
    )

    protein = msm.select(system, 'group_type=="amino acid"')
    ligand = msm.select(system, 'chain_id=="R" and group_name=="XR7"')
    assert len(protein) == 1767 and len(ligand) == 61
    oxygens = msm.select(
        system, '(group_type=="water" or group_name=="EDO") and atom_type=="O"'
    )
    assert (
        len(oxygens) == 81
        and sum(atoms[i]['group_type'] == 'water' for i in oxygens) == 73
    )
    groups = {int(i): atoms[i]['group_index'] for i in oxygens if i in solvent}
    assert len(groups) == 11 and len(set(groups.values())) == 10
    assert {i for i, g in groups.items() if g == 652} == {1843, 1845}
    nitrogen_or_oxygen = msm.select(system, 'atom_type=="N" or atom_type=="O"')
    axes = {
        k: np.intersect1d(v, nitrogen_or_oxygen).tolist()
        for k, v in [('protein', protein), ('ligand', ligand)]
    }
    assert [len(axes[k]) for k in ROLES] == [598, 15]

    raw = dict(
        direct=contact(system, ('protein', protein), ('ligand', ligand), 4.0),
        solvent=[
            {
                role: contact(system, ('solvent', oxygens), (role, axes[role]), limit)
                for role in ROLES
            }
            for limit in CUTOFFS
        ],
    )
    with output.open('x') as file:
        json.dump(raw, file, allow_nan=False, separators=(',', ':'))
    raw = json.loads(output.read_text())
    verify_edges(baseline['dimer'], edges(read(raw['direct'], 4.0)))

    # The environment record has protein first. Both ligand records have solvent first.
    expected = {
        'protein': baseline['environment'],
        'ligand': baseline['waters'] | baseline['EDO'],
    }
    links = {
        k: {
            pair: d
            for pair, d in values.items()
            if pair[0] in groups and pair[1] in axes[k]
        }
        for k, values in expected.items()
    }
    screens = []
    for limit, records in zip(CUTOFFS, raw['solvent'], strict=True):
        sides = {}
        for role in ROLES:
            calculation = read(records[role], limit)
            participants = calculation['participants']
            assert participants['solvent']['local_atom_indices'] == list(oxygens)
            assert participants[role]['local_atom_indices'] == axes[role]
            sides[role] = edges(calculation)
            # Only check the saved distances here. MolSysMT supplies membership each time.
            verify_edges(
                {pair: d for pair, d in links[role].items() if d <= limit},
                {pair: d for pair, d in sides[role].items() if pair[0] in groups},
            )
        result = compare_oxygens(groups, **sides)
        result['pair_counts_all_81'] = {k: len(v) for k, v in sides.items()}
        result['pair_rows'] = {
            k: [j for j, pair in enumerate(sorted(links[k])) if pair in sides[k]]
            for k in ROLES
        }
        screens.append(result)

    # Follow-up on the saved contacts. Preserve the original 60-atom site.
    direct = {}
    neighbors = {}
    closest = {}
    indices = set(groups)
    for column, role in enumerate(ROLES):
        pairs = sorted(links[role])
        partners = {j for _, j in pairs}
        direct[role] = direct_membership(
            atoms, partners, {pair[column] for pair in baseline['dimer']}
        )
        indices.update(partners)
        neighbors[role] = dict(
            pairs=pairs, distances=portable_distances([links[role][p] for p in pairs])
        )
        edo = {
            p: d for p, d in expected[role].items() if atoms[p[0]]['group_index'] == 652
        }
        nearest = min(edo, key=edo.get)
        closest[role] = dict(pair=nearest, distances=portable_distances([edo[nearest]]))
        indices.update(nearest)
    elements = msm.get(system, element='atom', atom_type=True)
    return dict(
        source=REF['SOURCE'],
        frame=0,
        records_sha256=RECORDS,
        site_size=len(footprint),
        direct_pairs=len(baseline['dimer']),
        oxygen_indices=sorted(groups),
        partner_sizes={k: len(v) for k, v in axes.items()},
        atoms={str(i): atoms[i] for i in sorted(indices)},
        elements={str(i): str(elements[i]) for i in sorted(indices)},
        direct_membership=direct,
        closest_edo_all_heavy=closest,
        contacts=neighbors,
        cutoffs=QuantityRecord.from_quantity(
            puw.quantity(np.asarray(CUTOFFS), 'angstrom'), field='7LA9.solvent.cutoffs'
        ).to_dict(),
        screens=screens,
    )


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    args.output.mkdir()
    result = analyze(args.data, args.output / 'interfaces.json')
    (args.output / 'solvent.json').write_text(
        json.dumps(result, indent=2, allow_nan=False) + '\n'
    )
