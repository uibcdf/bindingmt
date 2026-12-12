"""Scalar check of the atom-only driver against a local upstream unit fixture."""

import argparse
import json
from pathlib import Path

from compare_shape import _digest, _rosetta, _side, _submit, _versions
from replay import _heavy


def check(root, executable):
    folder = root / 'source/test/core/scoring'
    fixture = folder / 'sc_NNQQNY.pdb'
    files = {p.name: _digest(p) for p in (fixture, folder / 'sc.cxxtest.hh')}
    assert files == {
        'sc_NNQQNY.pdb': 'b56cbed7cadb6e1b8875cb03abda409a5aa784a0b7b5ca5b676278be59c587ba',
        'sc.cxxtest.hh': 'f58a46ba8c15bd2bbea1e942c594cb7b4a16bb86dc075095cfd0c407133e4ac2',
    }
    versions = _versions(root, executable)
    native = _heavy(fixture)
    axes, sides = zip(*[_side(native, k) for k in 'AB'], strict=True)
    submitted = [len(side[0]) for side in sides]
    assert submitted == [270, 270]
    request = _submit(sides, axes)
    _, quick = _rosetta(root, executable, request, 5, submitted, False)
    _, standard = _rosetta(root, executable, request, 15, submitted, False)
    return dict(
        files=files,
        versions=versions,
        submitted_atoms=submitted,
        expected_atoms=[271, 271],
        atom_counts_agree=submitted == [271, 271],
        scalar_checks=dict(
            quick=abs(quick['sc'] - 0.720340) < 0.001,
            standard=abs(standard['sc'] - 0.714775) < 0.001,
            area=abs(standard['trimmed_area_angstrom2'] - 950.14) < 1,
            distance=abs(standard['median_distance_angstrom'] - 0.5008) < 0.001,
        ),
        quick=quick,
        standard=standard,
    )


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('executable', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError(
            'Run without Python optimization so that all checks execute.'
        )
    result = check(args.root.resolve(), args.executable.resolve())
    with args.output.open('x') as output:
        json.dump(result, output, indent=2, sort_keys=True, allow_nan=False)
        output.write('\n')
    print(result['scalar_checks'], 'atom counts agree', result['atom_counts_agree'])
