"""Developer control for #110. Two CPU calculators receive the same heavy atoms."""

import argparse
import json
import subprocess
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path

import molsysmt as msm
import numpy as np
import pyunitwizard as puw
from replay import _heavy, _verify
from review_burial_sampling import _MANIFEST, _ROTATIONS, _read
from review_reference import _NON_TIM, _ROLES

import bindingmt as bmt

_ROSETTA = 'fc9354ee62a3fdf4d91a294e25b95203d791af83'
_RADII = 'a4aa3d045705495097eda25ffa9406d498def6c793f904af11a48795a89d2b52'
_EXTENSION = 'b65ef00221273f4f319c5473c08473d9d57a8ba3add7552524357d852e09354c'
_ROTATIONS_SC = dict(
    _ROTATIONS, quarter_z=np.array([[0.0, -1.0, 0.0], [1.0, 0.0, 0.0], [0.0, 0.0, 1.0]])
)
_DENSITIES = (5, 15, 30)
_SETTINGS = (
    'probe_angstrom',
    'dots_per_angstrom2',
    'trim_angstrom',
    'separator_angstrom',
    'weight',
    'distance_bin_angstrom',
    'normal_bin',
    'use_rosetta_radii',
)
_FIELDS = ('sc', 'trimmed_area_angstrom2', 'median_distance_angstrom')


def _digest(path):
    return sha256(path.read_bytes()).hexdigest()


def _versions(root, executable):
    import shape_complementarity as sc

    database = root / 'database/scoring/score_functions/sc/sc_radii.lib'
    assert _digest(database) == _RADII
    assert (
        subprocess.check_output(
            ['git', '-C', root, 'rev-parse', 'HEAD'], text=True
        ).strip()
        == _ROSETTA
    )
    assert version('shape-complementarity') == '0.2.0'
    assert _digest(Path(sc._core.__file__)) == _EXTENSION
    return dict(
        bindingmt=bmt.__version__,
        molsysmt=msm.__version__,
        molsysmt_native_sha256=_digest(Path(msm.__file__).parent / '_rust.abi3.so'),
        elastnetmt=version('elastnetmt'),
        sc_rs_wrapper='0.2.0',
        wrapper_extension_sha256=_EXTENSION,
        rosetta=_ROSETTA,
        control_sha256=_digest(executable),
        radii_file_sha256=_RADII,
    )


def _side(system, role):
    d = msm.get(
        system,
        element='atom',
        selection=_ROLES[role],
        atom_index=True,
        atom_name=True,
        group_index=True,
        group_name=True,
        chain_index=True,
        coordinates=True,
        output_type='dictionary',
    )
    xyz = np.asarray(
        puw.get_value(d.pop('coordinates'), to_unit='angstrom'), dtype=float
    )
    assert xyz.shape == (1, len(d['atom_index']), 3) and np.isfinite(xyz).all()
    axis = {k: list(map(int if k.endswith('_index') else str, v)) for k, v in d.items()}
    assert set(axis['chain_index']) == {'AB'.index(role)}
    return axis, (xyz[0].tolist(), axis['atom_name'], axis['group_name'])


def _submit(sides, axes):
    lines = []
    for role, (side, axis) in enumerate(zip(sides, axes, strict=True)):
        for xyz, name, residue, group in zip(*side, axis['group_index'], strict=True):
            assert (
                name.isalnum()
                and residue.isalnum()
                and max(len(name), len(residue)) <= 3
            )
            lines.append(
                f'{role} {group + 1} {residue} {name} ' + ' '.join(map(str, xyz))
            )
    return f'{len(lines)}\n' + '\n'.join(lines) + '\n'


def _rosetta(root, executable, request, density, counts, separated):
    reply = subprocess.run(
        [executable],
        input=f'{density} {request}',
        cwd=root / 'database',
        text=True,
        capture_output=True,
        timeout=85,
    )
    if reply.returncode not in (0, 5):
        reply.check_returncode()
    lines = reply.stdout.splitlines()
    settings = dict(zip(_SETTINGS, map(float, lines[0].split()), strict=True))
    assert list(settings.values()) == [1.7, density, 1.5, 8.0, 0.5, 0.02, 0.02, 0.0]
    radii = list(map(float, lines[1].split()))
    assert len(radii) == sum(counts) and all(0 < x < 3 for x in radii)
    if reply.returncode == 5:
        if not separated or lines[2] != '0 0':
            reply.check_returncode()
        return radii, dict(
            status='empty_patch',
            settings=settings,
            dot_counts=[0, 0],
            diagnostic=reply.stderr.strip(),
        )
    assert len(lines) == 5 and not separated
    total = dict(zip(_FIELDS, map(float, lines[2].split()), strict=True))
    partners = []
    for line, n in zip(lines[3:], counts, strict=True):
        atoms, dots, trimmed, *values = line.split()
        assert int(atoms) == n and int(dots) >= int(trimmed) > 0
        partners.append(
            dict(
                atoms=int(atoms),
                dots=int(dots),
                trimmed_dots=int(trimmed),
                **dict(zip(_FIELDS, map(float, values), strict=True)),
            )
        )
    for k in _FIELDS:
        divisor = 1 if k == 'trimmed_area_angstrom2' else 2
        np.testing.assert_allclose(
            total[k], sum(x[k] for x in partners) / divisor, rtol=1e-6
        )
    return radii, dict(
        status='evaluated', settings=settings, partners=partners, **total
    )


def _wrapper(sides, counts, separated):
    import shape_complementarity as sc

    try:
        result = sc.compute_sc(*sides[0], *sides[1], parallel=False)
    except ValueError as error:
        if not separated:
            raise
        return dict(status='provider_error', diagnostic=str(error))
    assert not separated and [result.atoms_a, result.atoms_b] == counts
    return dict(
        status='evaluated',
        reported_atoms=counts,
        sc=result.sc,
        median_distance_angstrom=result.median_distance,
        trimmed_area_angstrom2=result.trimmed_area,
    )


def _contacts(system, cutoff):
    return msm.structure.get_contacts(
        system,
        selection=_ROLES['A'],
        selection_2=_ROLES['B'],
        output_type='pairs',
        output_indices='atom',
        threshold=cutoff,
        pbc=False,
        use_gpu=False,
        parallel=False,
        num_threads=1,
        cell_list=False,
    )[0]


def _measure(system, case, order, root, executable, expected):
    assert msm.get(system, n_structures=True) == 1
    assert msm.get(system, n_chemical_states=True) == 1
    assert list(
        msm.get(system, structure_indices=[0], structure_chemical_state_index=True)
    ) == [0]
    assert not len(msm.select(system, selection='atom_type == "H"'))
    data = [_side(system, role) for role in order]
    axes, sides = zip(*data, strict=True)
    counts = [len(side[0]) for side in sides]
    assert counts == [expected['AB'.index(role)] for role in order]
    assert sorted(axes[0]['atom_index'] + axes[1]['atom_index']) == list(
        range(sum(counts))
    )
    request = _submit(sides, axes)
    separated = case == 'separated'
    overlaps = msm.structure.get_steric_overlaps(
        system,
        _ROLES['A'],
        _ROLES['B'],
        include_hydrogens=False,
        overlap_threshold='0.04 nm',
        max_witnesses=0,
    )
    assert overlaps['status'] == 'evaluated'
    if separated:
        assert not len(_contacts(system, '0.8 nm'))
    cpp = []
    fixed = None
    for density in _DENSITIES:
        radii, result = _rosetta(root, executable, request, density, counts, separated)
        if fixed is not None:
            assert radii == fixed
        else:
            fixed = radii
        cpp.append(result)
    wrapper = _wrapper(sides, counts, separated)
    print(
        case,
        wrapper.get('sc'),
        [run.get('sc') for run in cpp],
        overlaps['n_overlaps'],
        flush=True,
    )
    return (
        dict(
            order=order,
            submitted_atoms=counts,
            ordered_input_sha256=sha256(request.encode()).hexdigest(),
            steric_overlaps_004nm=overlaps['n_overlaps'],
            no_pairs_within_08nm=True if separated else None,
            wrapper=wrapper,
            rosetta=cpp,
        ),
        dict(zip(order, axes, strict=True)),
        fixed,
    )


def _cases(source, orientation, series, frame):
    from probe_shape import _move

    if source == '1tcd':
        system, _ = _read(series)
        yield f'1TCD/{frame}', msm.extract(system, structure_indices=[frame]), 'AB', {}
        return
    path = Path(msm.__file__).parent / 'data/pdb/1ycr.pdb'
    _verify(path.read_bytes(), _NON_TIM, path)
    native = _heavy(path)
    yield 'native', native, 'AB', {}
    for key, shift in [('small', [0.01, -0.02, 0.0]), ('large', [0.1, -0.2, 0.0])]:
        yield key, _move(native, shift, _ROLES['B']), 'AB', dict(translate_B_nm=shift)
    if orientation == 'original':
        yield 'exchanged', native, 'BA', {}
        shift = [1.0, -0.5, 0.25]
        yield (
            'translation',
            _move(native, shift, 'all'),
            'AB',
            dict(translate_AB_nm=shift),
        )
        shift = [12.0, 0.0, 0.0]
        yield (
            'separated',
            _move(native, shift, _ROLES['B']),
            'AB',
            dict(translate_B_nm=shift),
        )
        i, j = min(map(tuple, _contacts(native, '0.5 nm')))
        coords = puw.get_value(msm.get(native, coordinates=True), to_unit='nm')[0]
        shift = (coords[i] - coords[j] + [0.01, 0.0, 0.0]).tolist()
        yield (
            'overlap',
            _move(native, shift, _ROLES['B']),
            'AB',
            dict(translate_B_nm=shift, forced_pair=[int(i), int(j)]),
        )


def compare(source, orientation, root, executable, series, frame):
    rotation = _ROTATIONS_SC[orientation]
    np.testing.assert_allclose(rotation.T @ rotation, np.eye(3), rtol=0, atol=1e-14)
    assert abs(np.linalg.det(rotation) - 1) < 1e-14
    expected = [705, 113] if source == '1ycr' else [1925, 1925]
    report = dict(
        source=source,
        orientation=orientation,
        rotation=rotation.tolist(),
        versions=_versions(root, executable),
        source_pdb_sha256=_NON_TIM if source == '1ycr' else None,
        series_manifest_sha256=_MANIFEST if source == '1tcd' else None,
        chemical_state_index=0,
        hydrogens='excluded',
        measurements={},
    )
    for key, system, order, motion in _cases(source, orientation, series, frame):
        if orientation != 'original':
            system = msm.structure.rotate(system, rotation=rotation)
        result, axes, radii = _measure(system, key, order, root, executable, expected)
        if order == 'BA':
            radii = radii[expected[1] :] + radii[: expected[1]]
        assert report.setdefault('axes', axes) == axes
        assert report.setdefault('rosetta_radii_angstrom_AB', radii) == radii
        report['measurements'][key] = dict(motion_before_rotation=motion, **result)
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', choices=('1ycr', '1tcd'))
    parser.add_argument('orientation', choices=_ROTATIONS_SC)
    parser.add_argument('--frame', type=int, choices=(0, 1, 2))
    for field in ('root', 'executable', 'series', 'output'):
        parser.add_argument(field, type=Path)
    args = parser.parse_args()
    if (args.source == '1tcd') != (args.frame is not None):
        parser.error('Supply --frame only and always for 1tcd.')
    if not __debug__:
        raise RuntimeError(
            'Run without Python optimization so that all checks execute.'
        )
    record = compare(
        args.source,
        args.orientation,
        args.root.resolve(),
        args.executable.resolve(),
        args.series,
        args.frame,
    )
    with args.output.open('x') as stream:
        json.dump(
            record, stream, sort_keys=True, allow_nan=False, separators=(',', ':')
        )
        stream.write('\n')
