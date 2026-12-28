"""Compare six fixed 7LA9 receptor geometries with the same mapped protein site."""

import argparse
import json
import runpy
from collections import Counter
from pathlib import Path

import molsysmt as msm
import numpy as np

import bindingmt as bmt
from bindingmt import pyunitwizard as puw

CASE = runpy.run_path(str(Path(__file__).with_name('model.py')))
PROTEIN = 'group_type=="amino acid"'


def verify_pairs(original, current, forward):
    expected = Counter((int(forward[i]), int(forward[j])) for i, j in original)
    if Counter(map(tuple, current)) != expected:
        raise ValueError('Changed 7LA9 contact identities or multiplicities')


def measure_contacts(
    system, label, forward, new_heavy, ligand, pairs, original_protein
):
    protein = msm.select(system, PROTEIN)
    receptor = np.union1d(forward[original_protein], new_heavy)
    assert set(protein).issubset(set(receptor))
    contacts = bmt.calculate_interface_contacts(
        system,
        participants=dict(protein=receptor, ligand=forward[ligand]),
        cutoff=puw.quantity(4, 'angstrom'),
        structure_index=0,
        source_id='BindingMT:7LA9:derived:' + label,
        max_dense_pairs=len(receptor) * len(ligand),
    )
    actual = contacts.contact_calculation['local_pairs']
    verify_pairs(pairs, actual, forward)
    return len(actual)


def minima(system, generated, ligand, site):
    answer = {}
    for label, other in [('ligand', ligand), ('site', site)]:
        indices = np.sort(other)
        pairs, d = msm.structure.get_minimum_distances(
            system,
            selection=generated,
            selection_2=indices,
            structure_indices=0,
            pbc=False,
        )
        i, j = pairs[0]
        answer[label] = dict(
            atoms=[int(generated[i]), int(indices[j])],
            value=round(float(puw.get_value(d, to_unit='angstrom')[0]), 6),
            unit='angstrom',
        )
    return answer


def screen(system, generated):
    check = msm.structure.get_steric_overlaps(
        system,
        selection=generated,
        selection_2='all',
        structure_index=0,
        radius_definition='vdw',
        overlap_threshold=puw.quantity(0.4, 'angstrom'),
        exclude_bonded_within=3,
        include_hydrogens=False,
        pbc=False,
        max_witnesses=100,
    )
    if check['n_pairs_unassessed'] or check['witnesses_truncated']:
        raise ValueError('Incomplete steric evidence')
    result = {
        k: check[k]
        for k in (
            'n_pairs_evaluated',
            'n_pairs_excluded',
            'n_pairs_unassessed',
            'n_overlaps',
            'max_overlap_nm',
            'witnesses',
        )
    }
    result.update(
        unit='nm', radius_definition='vdw', threshold=check['overlap_threshold_nm']
    )
    return result


def rotate_acetyls(rec, target):
    """Change the modelled Thr60 phi by moving only the two terminal ACE groups."""

    def index(chain, group, name):
        (i,) = msm.select(
            rec, f'chain_id=="{chain}" and {group} and atom_name=="{name}"'
        )
        return int(i)

    reverse_phi = [
        [index(ch, 'group_id=="60"', n) for n in ('C', 'CA', 'N')]
        + [index(ch, 'group_name=="ACE"', 'C')]
        for ch in ('C', 'E')
    ]
    changed = msm.structure.set_dihedral_angles(
        rec,
        dihedral_quartets=reverse_phi,
        angles=puw.quantity(target, 'degree'),
        structure_indices=0,
        pbc=False,
    )
    angles = msm.structure.get_dihedral_angles(
        changed,
        dihedral_quartets=reverse_phi,
        structure_indices=0,
        pbc=False,
        use_gpu=False,
    )
    np.testing.assert_allclose(
        puw.get_value(angles, to_unit='degree'), target, atol=5e-6, rtol=0
    )
    before, after = [
        puw.get_value(msm.get(m, coordinates=True), to_unit='nm')
        for m in (rec, changed)
    ]
    moved = np.flatnonzero(np.any(before != after, axis=(0, 2)))
    ace = msm.select(rec, 'group_name=="ACE"')
    assert len(ace) == 12
    np.testing.assert_array_equal(moved, ace)
    return changed


def compare(data, output):
    system, saved, ligand, pairs = CASE['observation'](data)
    site = bmt.BindingSite.from_dict(saved['site'], experimental=True)
    footprint = site.views[0]['payload']['source_indices']
    assert sorted(footprint) == sorted({i for i, _ in pairs})
    assert len(footprint) == 60 and len(pairs) == 115
    original_protein = msm.select(system, PROTEIN)
    assert len(original_protein) == 1767
    inferred = msm.build.infer_covalent_bonds(
        system,
        selection=PROTEIN,
        structure_indices=0,
        chemical_state=0,
        return_report=True,
    )
    assert inferred['report']['n_added_bonds'] == 208
    opts = dict(
        selection=PROTEIN,
        engine='MolSysMT',
        return_report=True,
        attribute_policy=CASE['PRESERVE'],
    )
    attempt = msm.build.add_missing_heavy_atoms(
        inferred['molecular_system'], side_chain_method='rotamer', **opts
    )
    repair = attempt['report']
    fixed = attempt['molecular_system']
    assert not repair['unassessed'] and len(repair['generated_atom_indices']) == 11
    assert not msm.build.get_missing_heavy_atoms(fixed, selection=PROTEIN)
    (leu,) = msm.select(
        fixed,
        'chain_id=="C" and group_name=="LEU" and group_id=="164"',
        element='group',
    )
    trial = msm.build.sample_side_chain_rotamers(
        fixed,
        [int(leu)],
        move_existing=True,
        max_attempts=32,
        max_candidates=3,
        radius_definition='vdw',
        overlap_threshold=puw.quantity(0.4, 'angstrom'),
        include_hydrogens=False,
    )
    report = trial['report']
    assert (
        report['search_complete'] and report['attempts'] == report['search_size'] == 8
    )
    assert set(report['mobile_atom_indices']) <= set(repair['generated_atom_indices'])
    best = report['candidates'][0]
    assert best['chirality_preserved'] and best['bond_lengths_preserved']
    assert best['rotamers'][0]['rotamer'] == 'tp'
    alternate = trial['molecular_systems'][0]
    variants = {}

    def measure(label, model, ends):
        links = msm.element.atom.compose_atom_maps([repair, ends])
        forward = links['source_to_output_atom_indices']
        inverse = links['output_to_source_atom_indices']
        assert len(forward) == 1920 and min(forward) >= 0
        np.testing.assert_array_equal(inverse[forward], np.arange(1920))
        reopened = CASE['reopen'](model, output / (label + '.h5msm'))
        np.testing.assert_allclose(
            puw.get_value(msm.get(reopened, coordinates=True), to_unit='nm'),
            puw.get_value(msm.get(model, coordinates=True), to_unit='nm'),
            rtol=0,
            atol=1e-12,
        )
        CASE['check_observed_fields'](system, reopened, forward)
        for key in ('atom_name', 'atom_type', 'chain_id', 'group_name', 'group_id'):
            old, new = [
                np.asarray(msm.get(obj, element='atom', **{key: True}))
                for obj in (system, reopened)
            ]
            np.testing.assert_array_equal(old, new[forward])
        elements = msm.get(reopened, element='atom', atom_type=True)
        heavy = np.array(
            [int(i) for i in np.flatnonzero(inverse < 0) if elements[i] != 'H']
        )
        end_heavy = np.intersect1d(heavy, ends['generated_atom_indices'])
        assert len(heavy) == len(end_heavy) + 11 and len(end_heavy) in (2, 10)
        variants[label] = dict(
            observed_to_output=forward.tolist(),
            n_added=int(sum(inverse < 0)),
            heavy_added=heavy.tolist(),
            ends=end_heavy.tolist(),
            unassessed=ends['unassessed'],
            contacts=measure_contacts(
                reopened, label, forward, heavy, ligand, pairs, original_protein
            ),
            nearest=minima(reopened, heavy, forward[ligand], forward[footprint]),
            nearest_end=minima(
                reopened, end_heavy, forward[ligand], forward[footprint]
            ),
            overlaps=screen(reopened, heavy),
        )

    for tag, source in [('initial', fixed), ('tp', alternate)]:
        for name, n, c in [('oxt', None, None), ('caps', 'ACE', 'NME')]:
            completion = msm.build.add_missing_terminal_cappings(
                source, N_terminal=n, C_terminal=c, pH=7.4, **opts
            )
            rec = completion['molecular_system']
            ends = completion['report']
            assert not ends['complete_chemical_state_assigned']
            # No backbone H is observed at Thr60 on either chain.
            expected = (
                []
                if n
                else [
                    dict(
                        group_index=i,
                        reason='terminal H placement requires observed N, H and CA anchors',
                    )
                    for i in (0, 105)
                ]
            )
            assert ends['unassessed'] == expected, ends['unassessed']
            label = tag + '-' + name
            measure(label, rec, ends)
            if label == 'tp-caps':
                for target in (-60, -120):
                    measure(f'tp-phi{target}', rotate_acetyls(rec, target), ends)
    assert len(variants) == 6
    return dict(
        rotamer_library=report['rotamer_reference_sha256'],
        rotamers=report['attempts'],
        selected=best['rotamers'],
        variants=variants,
    )


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    args.output.mkdir()
    print(json.dumps(compare(args.data, args.output), indent=2, allow_nan=False))
