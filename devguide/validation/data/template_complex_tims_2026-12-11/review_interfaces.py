"""Offline Praxis interface checks on the two retained TIMs hypotheses."""

import argparse
import json
from hashlib import sha256
from pathlib import Path
from tarfile import open as open_tar
from tempfile import TemporaryDirectory
from time import perf_counter

import molsysmt as msm
import numpy as np

import bindingmt as bmt

_ARCHIVE = '4a10cc1a945da759aa70ea1028b59d0c33c8cc2cc750b6c46847f8bd9e268845'
_CASES = {'A0A1I7VC25': '1TPD', 'E0SA87': '2JK2'}


def read_models(path):
    assert sha256(path.read_bytes()).hexdigest() == _ARCHIVE
    models = {}
    with TemporaryDirectory() as tmp, open_tar(path) as archive:
        for model, template in _CASES.items():
            name = f'{model}_{template}.h5msm'
            target = Path(tmp) / name
            target.write_bytes(archive.extractfile(f'revision/{name}').read())
            models[model] = msm.h5msm.read(str(target))
    return models


def burial(model, candidate, compare):
    assert len(msm.select(candidate, selection='atom_type == "H"')) == 0
    baseline = None
    for cells in [False, True] if compare else [True]:
        start = perf_counter()
        interface = bmt.calculate_interface_burial(
            candidate,
            participants={'A': 'chain_id=="A"', 'B': 'chain_id=="B"'},
            source_id=model,
            structure_index=0,
            probe_radius='1.4 angstrom',
            n_sphere_points=240,
            hydrogen_policy='as_supplied',
            use_cell_list=cells,
            max_surface_evaluations=6_400_000_000,
        )
        seconds = perf_counter() - start
        c = interface.surface_calculation
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / 'surface.json'
            interface.save(path)
            restored = bmt.BindingInterface.read(path, experimental=True)
            assert restored.to_dict() == interface.to_dict()
            restored.check_burial_context(candidate, source_id=model)
        if baseline is not None:
            for key in (
                'participants',
                'totals',
                'numerical',
                'context',
                'probe_radius',
            ):
                assert c[key] == baseline[key], key
        expected = {'A0A1I7VC25': 13.06758654, 'E0SA87': 14.75206951}[model]
        mean_side = float(
            bmt.pyunitwizard.get_value(
                interface.burial_areas['mean_side'], to_unit='nm**2'
            )
        )
        np.testing.assert_allclose(mean_side, expected, rtol=0, atol=5e-9)
        mean_angstrom2 = float(
            bmt.pyunitwizard.get_value(
                restored.burial_areas['mean_side'], to_unit='angstrom**2'
            )
        )
        np.testing.assert_allclose(
            mean_angstrom2,
            {'A0A1I7VC25': 1306.75865, 'E0SA87': 1475.20695}[model],
            rtol=0,
            atol=5e-6,
        )
        baseline = c
        print(
            json.dumps(
                dict(
                    model=model,
                    cells=cells,
                    seconds=seconds,
                    mean_side_nm2=mean_side,
                    mean_side_angstrom2=mean_angstrom2,
                    resources=c['resources'],
                )
            ),
            flush=True,
        )


def check_comparisons(result, inputs, retained, mono):
    method = result['method']
    assert method['distance_unit'] == 'nm' and method['hydrogens'] == 'excluded'
    np.testing.assert_allclose(method['cutoff_nm'], 0.5, rtol=0, atol=1e-12)
    assert method['orientation_atom_names'] == ['N', 'CA', 'C', 'O']
    backbone = msm.select(mono, selection='atom_name in ["N","CA","C","O"]')
    models = result['models']
    assert result['reference_id'] == retained
    baseline = models[retained]['contacts']['pairs']
    for key, ids in [('all_models', list(inputs)), ('subset', [retained])]:
        summary = result[key]
        assert summary['model_ids'] == summary['evaluated_ids'] == ids
        assert [s['pair'] for s in summary['support']] == summary['union']
        for s in summary['support']:
            present = [k for k in ids if s['pair'] in models[k]['contacts']['pairs']]
            assert s['present_ids'] == present and s['n_present'] == len(present)
            assert s['n_assessable'] == len(ids) and not s['unassessable_ids']
    assert result['subset']['intersection'] == result['subset']['union'] == baseline
    reference = inputs[retained]['placement']['placements']
    for tag, row in models.items():
        diff = row['vs_reference']
        assert row['contacts']['coverage'] == 'complete' and not diff['unassessable']
        assert len(diff['shared']) + len(diff['lost']) == len(baseline)
        assert len(diff['shared']) + len(diff['gained']) == len(
            row['contacts']['pairs']
        )
        assert not row['swapped']
        placements = inputs[tag]['placement']['placements']
        expected = {}
        for i, role in enumerate(('A', 'B')):
            assigned = row['roles'][role]
            assert assigned['copy_id'] == f'copy-{i}'
            assert all(placements[i][k] == v for k, v in assigned.items())
            source = dict(placements[i]['maps']['atom'])
            target = dict(reference[i]['maps']['atom'])
            expected[role] = [[source[a], target[a]] for a in backbone]
        for fit, measure in [('A', 'B'), ('B', 'A')]:
            direction = row['orientation'][f'{measure}_after_fit_{fit}']
            assert direction['status'] == 'evaluated'
            assert direction['transform']['length_unit'] == 'nm'
            assert (
                direction['fitted_role'] == fit
                and direction['measured_role'] == measure
            )
            assert direction['fit_atom_pairs'] == expected[fit]
            assert direction['measured_atom_pairs'] == expected[measure]


def concordance(path, shared, models):
    from replay import _coordinates, _heavy, _verify
    from replay_invariant import _MODELS, _TEMPLATES

    for name, retained in _CASES.items():
        with open_tar(path) as archive:
            review = json.load(archive.extractfile(f'revision/{name}.review.json'))
        inputs = {}
        source = shared / f'{name}.cif'
        _verify(source.read_bytes(), _MODELS[name], source)
        mono = _heavy(source)
        for row, (tag, filename, digest) in zip(
            review['hypotheses'], _TEMPLATES, strict=True
        ):
            assert row['structure_ref'] == 'pdb:' + tag
            source = shared / filename
            _verify(source.read_bytes(), digest, source)
            template = _heavy(source)
            candidate, report = bmt.model_complex_from_template(
                [mono, mono],
                template,
                ['A', 'B'],
                anchor_policy='invariant',
                hypothesis_id=row['hypothesis_id'],
                return_report=True,
            )
            assert report['status'] == 'placed'
            for before, now in zip(
                row['placement']['placements'], report['placements'], strict=True
            ):
                assert before['maps'] == now['maps']
                assert (
                    before['fit']['atom_correspondence']
                    == now['fit']['atom_correspondence']
                )
            if tag == retained:
                np.testing.assert_allclose(
                    _coordinates(candidate),
                    _coordinates(models[name]),
                    rtol=0,
                    atol=1e-12,
                )
                candidate = models[name]
            inputs[tag] = dict(
                molecular_system=candidate,
                placement=row['placement'],
                template=template,
            )
        result = bmt.compare_interface_models(
            inputs,
            reference_id=retained,
            cutoff='5 angstrom',
            subset_ids=[retained],
            max_dense_pairs=4_400_000,
        )
        assert json.loads(json.dumps(result, allow_nan=False)) == result
        check_comparisons(result, inputs, retained, mono)
        all_rows = result['all_models']
        observed = [len(row['contacts']['pairs']) for row in result['models'].values()]
        assert observed == [r['interface_residue_pairs'] for r in review['hypotheses']]
        counts = (len(all_rows['intersection']), len(all_rows['union']))
        assert counts == {'E0SA87': (70, 147), 'A0A1I7VC25': (77, 130)}[name]
        expected = {
            'A0A1I7VC25': ([0.0, 0.19679005, 0.19814841], [26, 27, 78]),
            'E0SA87': ([0.50256850, 0.24762214, 0.0], [10, 13, 44]),
        }
        rmsd, shared_pairs = expected[name]
        np.testing.assert_allclose(
            [
                v['orientation']['B_after_fit_A']['rmsd_nm']
                for v in result['models'].values()
            ],
            rmsd,
            rtol=0,
            atol=1e-7,
        )
        assert [
            len(v['template']['model_vs_template']['shared'])
            for v in result['models'].values()
        ] == shared_pairs
        print(name, observed, counts, flush=True)
        for tag, row in result['models'].items():
            print(
                tag,
                'nm',
                row['orientation']['B_after_fit_A']['rmsd_nm'],
                row['orientation']['A_after_fit_B']['rmsd_nm'],
                'template shared',
                len(row['template']['model_vs_template']['shared']),
                flush=True,
            )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    parser.add_argument('--brute', choices=list(_CASES))
    parser.add_argument('--compare', type=Path)
    args = parser.parse_args()
    models = read_models(args.archive)
    if args.compare:
        concordance(args.archive, args.compare, models)
        return
    for name, system in models.items():
        if args.brute is None or name == args.brute:
            burial(name, system, args.brute is not None)


if __name__ == '__main__':
    main()
