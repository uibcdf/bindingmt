"""Test bounded Leu164 motions on detached 7LA9 models with the XR7 site fixed."""

import argparse
import json
import runpy
from hashlib import sha256
from pathlib import Path

import molsysmt as msm
import numpy as np

import bindingmt as bmt
from bindingmt import pyunitwizard as puw

PARENT = Path(__file__).resolve().parents[1] / 'openplbind_xr7_model_2026-12-27'
ENDS = runpy.run_path(str(PARENT / 'boundaries.py'))
CASE = ENDS['CASE']
RECEIPT = 'ad4b7c0a2c3d732f65d21235a20d8d406a6542a58d95ec6c2ae1814a27f8a2ea'
MODELS = {
    'tp-phi-60': 'dc5334c054bfb8cb809c95231c829e12e37f319a17b0fa6cdb7f438046e6ff34',
    'tp-phi-120': '826041a5535cb7beb2e03f4ba19739480abcb54d3b44e6447ab272d75216377f',
    'tp-caps': '024e9f7bbc230a5c04debf7815c701612b04a3a68f68984a68911c4bddc78f1a',
}
# Zero-based output positions on these three pinned assemblies only.
QUARTETS = {
    'C1': [887, 888, 891, 894],
    'E2': [1789, 1792, 1793, 1794],
    'E1': [1788, 1789, 1792, 1793],
}
MOBILE = {'C1': [892, 893, 894], 'E2': [1794, 1795], 'E1': [1793, 1794, 1795]}
TARGETS = {'C': (890, 894), 'E': (1794, 1796)}
ACE = {(1, 11), (901, 912), (902, 912)}
STEPS = (-20, -15, -10, -5, -2, 2, 5, 10, 15, 20)


def witnesses(screen):
    pairs = {tuple(sorted(w['atom_indices'])) for w in screen['witnesses']}
    if (
        len(pairs) != len(screen['witnesses'])
        or len(pairs) != screen['n_overlaps']
        or screen['n_pairs_unassessed']
        or screen.get('witnesses_truncated', False)
    ):
        raise ValueError('Incomplete or repeated overlap witnesses')
    return pairs


def sensitivity(system, heavy, primary):
    """Post-hoc threshold check, never used to rank trials."""
    result = msm.structure.get_steric_overlaps(
        system,
        selection=heavy,
        selection_2='all',
        structure_index=0,
        radius_definition='vdw',
        overlap_threshold=puw.quantity(0.35, 'angstrom'),
        exclude_bonded_within=3,
        include_hydrogens=False,
        pbc=False,
        max_witnesses=100,
    )
    assert witnesses(primary) <= witnesses(result)
    for field in ('n_pairs_evaluated', 'n_pairs_excluded', 'max_overlap_nm'):
        assert result[field] == primary[field]
    return {k: result[k] for k in ('overlap_threshold_nm', 'n_overlaps', 'witnesses')}


def choose(trials, chain):
    """Admit only removal of this witness, with the other chain unchanged."""
    others = set(TARGETS.values()) - {TARGETS[chain]}
    eligible = []
    for row in trials:
        if row['axis'][0] == chain and witnesses(row['screen']) == others:
            shift = row['degrees']
            key = (
                len(row['observed_moved']),
                max(row['displacements_A']),
                abs(shift),
                shift,
            )
            eligible.append((key, row['axis'], shift))
    if not eligible:
        raise ValueError(f'No eligible trial for chain {chain}')
    _, axis, shift = min(eligible)
    return {axis: shift}


def coordinates(system):
    return puw.get_value(CASE['atom'](system, 'coordinates'), to_unit='nm')


def check_motion(before, after, shifts):
    changed = np.flatnonzero(np.any(before != after, axis=(0, 2))).tolist()
    allowed = sorted(i for axis in shifts for i in MOBILE[axis])
    if changed != allowed or not np.isfinite(after).all():
        raise ValueError('Unexpected Leu164 movement or nonfinite coordinates')
    return changed


def shift_model(base, shifts):
    return msm.structure.shift_dihedral_angles(
        base,
        dihedral_quartets=[QUARTETS[k] for k in shifts],
        shifts=puw.quantity(list(shifts.values()), 'degree'),
        structure_indices=0,
        pbc=False,
        in_place=False,
    )


def angles(system):
    measured = msm.structure.get_dihedral_angles(
        system,
        dihedral_quartets=list(QUARTETS.values()),
        structure_indices=0,
        pbc=False,
        use_gpu=False,
    )
    return dict(
        zip(
            QUARTETS, puw.get_value(measured, to_unit='degree')[0].tolist(), strict=True
        )
    )


def distances(system, pairs):
    values = msm.structure.get_distances(
        system,
        selection=pairs[:, 0],
        selection_2=pairs[:, 1],
        pairs=True,
        structure_indices=0,
        pbc=False,
        use_gpu=False,
    )
    return puw.get_value(values, to_unit='angstrom')[0]


def measure(base, model, shifts, heavy, reference):
    moved = check_motion(reference['coordinates'], coordinates(model), shifts)
    displacements = msm.structure.get_distances(
        base,
        selection=moved,
        molecular_system_2=model,
        selection_2=moved,
        structure_indices=0,
        structure_indices_2=0,
        pairs=True,
        pbc=False,
        use_gpu=False,
    )
    shifts_A = puw.get_value(displacements, to_unit='angstrom')[0]
    assert np.isfinite(shifts_A).all() and (shifts_A > 0).all()
    actual = angles(model)
    for key, start in reference['angles'].items():
        diff = (actual[key] - start - shifts.get(key, 0) + 180) % 360 - 180
        assert abs(diff) < 1e-5
    np.testing.assert_allclose(
        distances(model, reference['bonds']), reference['lengths'], atol=1e-6, rtol=0
    )
    result = ENDS['screen'](model, heavy)
    assert (result['n_pairs_evaluated'], result['n_pairs_excluded']) == (46196, 88)
    return dict(
        moved=moved,
        observed_moved=[i for i in moved if i in MOBILE['E1']],
        displacements_A=shifts_A.tolist(),
        dihedrals_deg=actual,
        target_distances_A=distances(model, np.array(list(TARGETS.values()))).tolist(),
        screen=result,
    )


def starting_point(inputs, name, row, original, footprint, ligand):
    path = inputs / 'protein' / f'{name}.h5msm'
    if sha256(path.read_bytes()).hexdigest() != MODELS[name]:
        raise ValueError(f'Unexpected model for {name}')
    base = msm.h5msm.read(str(path))
    forward = np.asarray(row['observed_to_output'])
    generated = np.asarray(row['heavy_added'])
    assert len(np.unique(forward)) == len(forward) == 1920 and len(generated) == 21
    CASE['check_observed_fields'](original, base, forward)
    assert not set(generated).intersection(forward)
    assert set(MOBILE['C1']).issubset(generated) and set(MOBILE['E1']).issubset(forward)
    mobile = MOBILE['C1'] + MOBILE['E1']
    assert not set(mobile).intersection(forward[np.union1d(footprint, ligand)])
    for chain in ('C', 'E'):
        ix = msm.select(
            base, f'chain_id=="{chain}" and group_name=="LEU" and group_id=="164"'
        )
        names = np.asarray(CASE['atom'](base, 'atom_name'))[ix]
        atoms = dict(zip(names, ix, strict=True))
        assert [atoms[k] for k in ('N', 'CA', 'CB', 'CG')] == QUARTETS[chain + '1']
        assert sorted(atoms[k] for k in ('CG', 'CD1', 'CD2')) == MOBILE[chain + '1']
        if chain == 'E':
            assert [atoms[k] for k in ('CA', 'CB', 'CG', 'CD1')] == QUARTETS['E2']
    heavy = np.union1d(generated, MOBILE['E1'])
    check = ENDS['screen'](base, heavy)
    expected = set(TARGETS.values()) | (ACE if name == 'tp-caps' else set())
    assert witnesses(row['overlaps']) == witnesses(check) == expected
    bonds = np.asarray(msm.get(base, element='bond', bonded_atom_pairs=True))
    local = bonds[np.isin(bonds, mobile).any(axis=1)]
    assert local.shape == (6, 2)
    reference = dict(
        coordinates=coordinates(base).copy(),
        angles=angles(base),
        bonds=local,
        lengths=distances(base, local),
    )
    return (
        base,
        forward,
        heavy,
        reference,
        dict(
            dihedrals_deg=reference['angles'],
            screen=check,
            heavy_screened=heavy.tolist(),
            local_bonds=local.tolist(),
            bond_lengths_A=reference['lengths'].tolist(),
            target_distances_A=distances(
                base, np.array(list(TARGETS.values()))
            ).tolist(),
        ),
    )


def observation_labels(model, observed, forward):
    """Remove experimental annotations only for coordinates replaced in this copy."""
    if not observed:
        return []
    sources = {index: i for i, index in enumerate(forward)}
    occ = CASE['atom'](model, 'occupancy')
    b = puw.get_value(CASE['atom'](model, 'b_factor'), to_unit='angstrom**2')
    rows = [
        dict(
            output=i,
            original=sources[i],
            occupancy=float(occ[0, i]),
            b_factor_A2=float(b[0, i]),
        )
        for i in observed
    ]
    missing = np.full((1, len(observed)), np.nan)
    msm.set(
        model,
        element='atom',
        selection=observed,
        structure_indices=0,
        occupancy=missing,
        b_factor=puw.quantity(missing, 'nm**2'),
    )
    return rows


def check_copy(base, model, observed):
    for key in (
        'atom_id',
        'atom_name',
        'atom_type',
        'group_id',
        'group_name',
        'chain_id',
    ):
        np.testing.assert_array_equal(CASE['atom'](base, key), CASE['atom'](model, key))
    np.testing.assert_array_equal(
        *[msm.get(s, element='bond', bonded_atom_pairs=True) for s in (base, model)]
    )
    for key in ('occupancy', 'b_factor'):
        old, new = [CASE['atom'](s, key) for s in (base, model)]
        if key == 'b_factor':
            old, new = [puw.get_value(v, to_unit='nm**2') for v in (old, new)]
        expected = old.copy()
        assert np.isfinite(expected[:, observed]).all()
        expected[:, observed] = np.nan
        np.testing.assert_allclose(new, expected, atol=1e-12, rtol=0, equal_nan=True)


def compare(data, output):
    original, saved, ligand, pairs = CASE['observation'](data)
    footprint = bmt.BindingSite.from_dict(saved['site'], experimental=True).views[0][
        'payload'
    ]['source_indices']
    assert sorted(footprint) == sorted({i for i, _ in pairs})
    assert len(footprint) == 60 and len(pairs) == 115
    protein = msm.select(original, ENDS['PROTEIN'])
    inputs = data / 'openplbind-xr7-model-20261227'
    variants = CASE['REFERENCE']['checked'](inputs / 'protein.json', RECEIPT)[
        'variants'
    ]
    starts, trials, models = {}, [], {}
    for name in ('tp-phi-60', 'tp-phi-120', 'tp-caps'):
        row = variants[name]
        base, forward, heavy, reference, starts[name] = starting_point(
            inputs, name, row, original, footprint, ligand
        )

        def contacts(system, tag, forward=forward, row=row):
            return ENDS['measure_contacts'](
                system,
                tag,
                forward,
                np.array(row['heavy_added']),
                ligand,
                pairs,
                protein,
            )

        starts[name]['contacts'] = contacts(base, name)
        starts[name]['sensitivity'] = sensitivity(base, heavy, starts[name]['screen'])
        if name == 'tp-phi-60':
            for axis in QUARTETS:
                for degrees in STEPS:
                    shifts = {axis: degrees}
                    model = shift_model(base, shifts)
                    trial = measure(base, model, shifts, heavy, reference)
                    trial.update(
                        axis=axis,
                        degrees=degrees,
                        contacts=contacts(model, f'{axis}-{degrees}'),
                    )
                    trials.append(trial)
            c_only = choose(trials, 'C')
            joint = c_only | choose(trials, 'E')
        plans = {'joint': joint}
        if name == 'tp-phi-60':
            plans['generated'] = c_only
        if name != 'tp-caps':
            plans['sensitivity'] = {'C1': 10, 'E2': 10}
        for kind, shifts in plans.items():
            label = f'{name}-{kind}'
            model = shift_model(base, shifts)
            observed = [
                i for axis in shifts if axis.startswith('E') for i in MOBILE[axis]
            ]
            previous = observation_labels(model, observed, forward)
            reopened = CASE['reopen'](model, output / f'{label}.h5msm')
            np.testing.assert_allclose(
                coordinates(reopened), coordinates(model), atol=1e-12, rtol=0
            )
            check_copy(base, reopened, observed)
            result = measure(base, reopened, shifts, heavy, reference)
            result.update(
                shifts_deg=shifts,
                replaced_observations=previous,
                contacts=contacts(reopened, label),
                sensitivity=sensitivity(reopened, heavy, result['screen']),
            )
            assert result['observed_moved'] == observed
            expected = witnesses(starts[name]['screen']) - {
                TARGETS[key[0]] for key in shifts
            }
            assert witnesses(result['screen']) == expected
            models[label] = result
        np.testing.assert_array_equal(coordinates(base), reference['coordinates'])
        CASE['check_observed_fields'](original, base, forward)
    assert len(trials) == 30 and len(models) == 6
    return dict(
        target_pairs=TARGETS,
        quartets=QUARTETS,
        starts=starts,
        trials=trials,
        models=models,
    )


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    args.output.mkdir()
    report = compare(args.data, args.output)
    (args.output / 'comparison.json').write_text(
        json.dumps(report, indent=2, allow_nan=False) + '\n'
    )
