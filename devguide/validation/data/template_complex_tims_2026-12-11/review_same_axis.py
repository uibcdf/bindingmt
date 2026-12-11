"""Check coordinate-only comparison against supplied TIMs dimers without placements."""

import argparse
import json
from pathlib import Path

import molsysmt as msm
import numpy as np
from replay import _coordinates, _verify
from review_interfaces import read_models

import bindingmt as bmt

_MANIFEST = 'a886d9692bea6c38b2e39504bebf296144cf6a96a745691ca88fbea9c8c104dc'
_SITES = [36, 96, 97, 99, 119, 120, 307, 367, 368, 370, 390, 391]


def _rigid(folder, case):
    sums = (folder / 'SHA256SUMS').read_bytes()
    _verify(sums, _MANIFEST, 'rigid proposals')
    hashes = {
        name: digest
        for digest, name in (row.split() for row in sums.decode().splitlines())
    }

    def checked(filename):
        name = f'{case}/{filename}'
        path = folder / name
        _verify(path.read_bytes(), hashes[name], name)
        return path

    # The report locates the input files. Its metrics stay out of the comparison.
    report = json.loads(checked('report.json').read_text())
    proposals = {
        f'attempt-{c["attempt"]}': msm.h5msm.read(
            str(checked(f'attempt-{c["attempt"]}.h5msm'))
        )
        for c in report['candidates']
    }
    return proposals, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    parser.add_argument('case', choices=('A0A1I7VC25', 'E0SA87'))
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--rigid', type=Path)
    source.add_argument('--sample-rotamers', action='store_true')
    args = parser.parse_args()
    base = read_models(args.archive)[args.case]
    original = _coordinates(base).copy()
    if args.sample_rotamers:
        if args.case != 'A0A1I7VC25':
            parser.error('The 12-site rotamer control is specific to A0A1I7VC25.')
        generated = msm.build.sample_side_chain_rotamers(
            base,
            group_indices=_SITES,
            move_existing=True,
            max_attempts=32,
            max_candidates=3,
            overlap_threshold='0.04 nm',
            include_hydrogens=False,
        )
        proposals = {
            f'rotamer-{i}': pose
            for i, pose in enumerate(generated['molecular_systems'])
        }
        assert len(proposals) == 3
    else:
        proposals, report = _rigid(args.rigid, args.case)
    systems = {'original': base, **proposals}
    result = bmt.compare_interface_models(
        {k: dict(molecular_system=s) for k, s in systems.items()},
        reference_id='original',
        same_axis_chain_ids=('A', 'B'),
        cutoff='5 angstrom',
        max_dense_pairs=5_000_000,
    )
    np.testing.assert_array_equal(_coordinates(base), original)
    assert result == json.loads(json.dumps(result, allow_nan=False))
    assert result['schema_version'] == '0.2'
    summary = result['all_models']
    assert summary['evaluated_ids'] == list(systems) and not summary['template_ids']
    count = {'E0SA87': 103, 'A0A1I7VC25': 86}[args.case]
    assert len(result['models']['original']['contacts']['pairs']) == count
    print(
        args.case,
        'intersection and union',
        len(summary['intersection']),
        len(summary['union']),
    )
    for i, key in enumerate(proposals):
        assert not np.array_equal(_coordinates(proposals[key]), original)
        row = result['models'][key]
        change = row['vs_reference']
        assert row['contacts']['coverage'] == 'complete' and not change['unassessable']
        assert change['retention']['denominator'] == count
        assert len(change['lost']) + len(change['shared']) == count
        rmsds = []
        for name in ('B_after_fit_A', 'A_after_fit_B'):
            fit = row['orientation'][name]
            assert fit['status'] == 'evaluated'
            for axis in ('fit_atom_pairs', 'measured_atom_pairs'):
                assert fit[axis] and all(a == b for a, b in fit[axis])
            rmsds.append(fit['rmsd_nm'])
        if args.sample_rotamers:
            assert change['retention']['value'] == 1 and not change['gained']
            np.testing.assert_allclose(rmsds, 0, rtol=0, atol=1e-10)
        else:
            expected = {
                ('A0A1I7VC25', 'attempt-2'): (0.05, 0.05),
                ('A0A1I7VC25', 'attempt-9'): (0.05, 0.05),
                ('E0SA87', 'attempt-8'): (0.04779150309, 0.07775390254),
                ('E0SA87', 'attempt-1'): (0.05, 0.05),
            }
            np.testing.assert_allclose(
                rmsds, expected[args.case, key], rtol=0, atol=1e-10
            )
            trial = report['candidates'][i]
            assert change['retention'] == trial['retention']
            assert row['contacts']['pairs'] == trial['contacts']['group_pairs']
            assert (
                result['models']['original']['contacts']['pairs']
                == report['baseline']['group_pairs']
            )
        print(
            key,
            'shared lost gained',
            *(len(change[k]) for k in ('shared', 'lost', 'gained')),
            'B after A and A after B in nm',
            *rmsds,
            flush=True,
        )


if __name__ == '__main__':
    main()
