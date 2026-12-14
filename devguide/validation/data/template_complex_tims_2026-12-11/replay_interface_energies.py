"""Reproduce P52270 fixed-geometry nonbonded attribution and explicit comparison."""

import argparse
import hashlib
import json
import math
import tarfile
import tempfile
from pathlib import Path

import molsysmt as msm
import numpy as np
import pyunitwizard as puw

import bindingmt as bmt

_ARCHIVE = 'c0d9cf1a16cd9542ee6269fd48ade1e432bda47c3073648a3eb512ffdc645801'
_ROLES = {'A': 'chain_index==0', 'B': 'chain_index==1'}
_TOTAL = 'total_kj_mol'


def _prepare(source, recipe):
    assert list(msm.get(source, element='chain', chain_id=True)) == ['A', 'B']
    assert recipe['forcefield'] == 'AMBER14' and recipe['solvent'] is None
    assert recipe['non_bonded_method'] == 'CutoffNonPeriodic'
    assert recipe['cutoff']['values'] == 1.0 and recipe['constraints'] is None
    model = msm.third_party.openmm.build_parameterized_system(
        source,
        {},
        forcefield='AMBER14',
        non_bonded_method='CutoffNonPeriodic',
        cutoff_distance='1 nm',
        constraints=None,
        rigid_water=False,
        remove_cm_motion=False,
    )
    meta = model['report']
    assert list(meta['recipe_files']) == recipe['recipe_files'] == ['amber14-all.xml']
    assert (
        meta['n_mapped_bonds']
        == recipe['n_mapped_bonds']
        == msm.get(source, n_bonds=True)
    )
    assert len(meta['omitted_atom_indices']) == len(recipe['omitted_atom_indices']) == 0
    mapping = meta['atom_map']
    np.testing.assert_array_equal(
        mapping['source_to_output_atom_indices'], recipe['source_to_particle']
    )
    np.testing.assert_array_equal(
        mapping['output_to_source_atom_indices'], recipe['particle_to_source']
    )
    return model


def _check_projection(source, stored, key):
    assert (
        stored['method']['cutoff_nm'] == 0.5
        and stored['method']['hydrogens'] == 'excluded'
    )
    expected = stored['models'][key]['contacts']['pairs']
    a, b = [
        msm.select(source, selection=f'{s} and atom_type!="H"') for s in _ROLES.values()
    ]
    (observed,) = msm.structure.get_contacts(
        source,
        selection=a,
        selection_2=b,
        threshold='5 angstrom',
        pbc=False,
        output_type='sorted pairs',
        output_indices='group',
        cell_list=True,
        use_gpu=False,
        parallel=False,
        num_threads=1,
    )
    np.testing.assert_array_equal(observed, expected)
    return expected


def _reference(source, model):
    context = msm.convert(
        model['system'],
        to_form='openmm.Context',
        coordinates=model['coordinates'],
        platform='Reference',
    )
    mapping = np.asarray(model['report']['atom_map']['source_to_output_atom_indices'])
    a, b = [mapping[msm.select(source, selection=s)].tolist() for s in _ROLES.values()]
    value = msm.molecular_mechanics.get_non_bonded_potential_energy(
        context,
        selection=a,
        selection_2=b,
        engine='OpenMM',
    )
    return np.asarray(puw.get_value(value, to_unit='kJ/mol')).item()


def _measure(data, path, variant, seed):
    path.write_bytes(data['min/modelo.h5msm'])
    stage = json.loads(data['min/etapa.json'])
    assert hashlib.sha256(path.read_bytes()).hexdigest() == stage['sha256']
    parent = json.loads(data['H/etapa.json'])
    source = msm.h5msm.read(str(path))
    model = _prepare(source, json.loads(data['min/provider.json']))
    pairs = _check_projection(
        source, json.loads(data['min/comparison.json']), stage['decision']['source_id']
    )
    options = dict(
        model=model,
        participants=_ROLES,
        source_id='sha256:' + parent['parent_sha256'],
        max_group_pairs=70000,
    )
    row = bmt.measure_interface_energies(source, **options, group_pairs=pairs)
    assert row['status'] == 'evaluated' and row['group_pairs'] == pairs
    assert row['model_identity']['status'] == 'verified'
    assert row['coverage']['n_hydrogens'] == parent['hydrogens'] == 3922
    assert row['coverage']['n_group_pairs'] == 251**2
    assert row['coverage']['n_pairs'] == 15100996
    assert all(
        row['coverage'][field] == 0
        for field in ('n_excluded', 'n_modified', 'n_unassessed')
    )
    assert row['provider']['recipe']['reaction_field_dielectric'] == 78.3
    if (variant, seed) == ('fine', 1732):
        assert row['coverage']['n_evaluated'] == 28728
        assert math.isclose(
            row['reported_totals'][_TOTAL], -503.0989515759, abs_tol=1e-5, rel_tol=0
        )
        assert math.isclose(
            row['remainder'][_TOTAL], -83.0849330930, abs_tol=1e-5, rel_tol=0
        )
        complete = bmt.measure_interface_energies(source, **options)
        assert complete['totals'] == row['totals'] and complete['sides'] == row['sides']
        assert len(complete['group_pairs']) == 251**2
        for term, values in complete['energies'].items():
            by_pair = dict(
                zip(map(tuple, complete['group_pairs']), values, strict=True)
            )
            assert row['energies'][term] == [by_pair[tuple(p)] for p in pairs]
    reference = _reference(source, model)
    total = row['totals'][_TOTAL]
    assert math.isclose(reference, total, abs_tol=1e-5, rel_tol=0)
    print(
        variant,
        seed,
        len(pairs),
        row['reported_totals'][_TOTAL],
        row['remainder'][_TOTAL],
        total,
        reference,
        abs(total - reference),
        flush=True,
    )
    return json.loads(json.dumps(row, allow_nan=False))


def _compare(reports):
    maps = {
        run: {
            s['name']: [[g['group_index'], g['group_index']] for g in s['groups']]
            for s in row['sides']
        }
        for run, row in reports.items()
    }
    comparison = bmt.compare_interface_energies(
        reports, group_maps=maps, max_group_pairs=70000
    )
    (series,) = comparison['strata']
    assert len(series['run_ids']) == 4 and len(series['source_ids']) == 2
    for i, pair in enumerate(series['group_pairs']):
        assessed = []
        for run, row in reports.items():
            actual = series['energies'][run][_TOTAL][i]
            if pair in row['group_pairs']:
                assert actual == row['energies'][_TOTAL][row['group_pairs'].index(pair)]
                assessed.append(run)
            else:
                assert actual is None
        assert series['n_assessed'][i] == len(assessed)
        assert series['n_assessed_sources'][i] == len(
            {reports[k]['source_id'] for k in assessed}
        )
    assert all(side['n_assessed'] == [4] * 251 for side in series['sides'])
    assert len(series['group_pairs']) == 164 and series['n_assessed'].count(4) == 15
    assert series['sign_disagreement'][_TOTAL].count(True) == 5
    print(
        'union',
        len(series['group_pairs']),
        'assessed in all',
        series['n_assessed'].count(4),
        'sign disagreement',
        series['sign_disagreement'][_TOTAL].count(True),
    )
    return comparison


def main():
    if not __debug__:
        raise RuntimeError('Run with assertions enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    with args.archive.open('rb') as stream:
        assert hashlib.file_digest(stream, 'sha256').hexdigest() == _ARCHIVE
    cases = {
        (variant, seed): ('./fine/' if variant == 'fine' else './')
        + f'runs/P52270/{variant}/{seed}/'
        for variant in ('fine', 'small')
        for seed in (1732, 732)
    }
    needed = {
        root + name
        for root in cases.values()
        for name in (
            'min/modelo.h5msm',
            'min/etapa.json',
            'H/etapa.json',
            'min/provider.json',
            'min/comparison.json',
        )
    }
    with tarfile.open(args.archive, mode='r|gz') as bundle:
        files = {
            member.name: bundle.extractfile(member).read()
            for member in bundle
            if member.isfile() and member.name in needed
        }
    assert files.keys() == needed
    with tempfile.TemporaryDirectory() as directory:
        reports = {
            f'{variant}-{seed}': _measure(
                {
                    key.removeprefix(root): value
                    for key, value in files.items()
                    if key.startswith(root)
                },
                Path(directory) / f'{variant}-{seed}.h5msm',
                variant,
                seed,
            )
            for (variant, seed), root in cases.items()
        }
    result = dict(
        archive_sha256=_ARCHIVE, reports=reports, comparison=_compare(reports)
    )
    if args.output:
        with args.output.open('x') as stream:
            json.dump(result, stream, allow_nan=False)


if __name__ == '__main__':
    main()
