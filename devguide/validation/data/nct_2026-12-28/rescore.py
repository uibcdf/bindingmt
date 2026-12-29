"""Capture fixed 1UW6 physical-ligand scores without reading the crystal outcomes."""

import argparse
import gzip
import json
from pathlib import Path

import molsysmt as msm
import numpy as np
import pyunitwizard as puw
from check import RAW_SHA, angstrom, result, xyz
from sample import MAPS, MODES, PREVIOUS, SEEDS, digest, inputs

import bindingmt as bmt
from bindingmt.comparison import _evaluation
from bindingmt.evaluation import _coordinates_record, _digest


def fixed_pose(template, coords, heavy):
    axis = list(range(13))
    projection = msm.form.string_pdbqt_text.project_coordinates(
        template, coords, [[i, i] for i in axis], discard_remarks=True
    )
    report = projection['report']
    for key in ('output_to_source_atom_indices', 'output_to_coordinate_atom_indices'):
        assert report[key] == axis
    ligand = projection['molecular_system']
    np.testing.assert_allclose(
        angstrom(xyz(ligand))[0], angstrom(coords), atol=1e-10, rtol=0
    )
    np.testing.assert_array_equal(angstrom(coords)[:12], angstrom(heavy.coordinates))
    pose = bmt.DockingPose(
        coords,
        pose_id=heavy.pose_id,
        rank=heavy.rank,
        receptor_state_id='1uw6',
        partner_state_id='nct',
    )
    return ligand, pose, report


def score_case(path, mode, seed, reference, domain, prepared, methods, captures):
    baseline, physical, incoming = prepared
    heavy = result(path, mode, seed, physical, incoming, baseline)
    text = 'pdbqt_text:' + path.read_bytes().decode()
    if mode == 'hydrated':
        text = msm.form.string_pdbqt_text.read_hydrated_poses(text)[
            'physical_pdbqt_text'
        ]
    observations = []
    for model, coords in zip(heavy, xyz(text), strict=True):
        ligand, pose, report = fixed_pose(physical, coords, model)
        assert report['source_payload']['sha256'] == incoming['physical_sha256']
        problem = bmt.DockingProblem(
            str(reference),
            ligand,
            domain,
            metadata={'receptor_state_id': '1uw6', 'partner_state_id': 'nct'},
        )
        observation = {
            'pose_id': pose.pose_id,
            'coordinates_sha256': _digest(
                _coordinates_record(model.coordinates, 'result')
            ),
            'partner_sha256': report['output_payload']['sha256'],
            'lig_inter': {},
        }
        evidence = {'projection': report, 'evaluations': {}}
        for method in ('vina', 'vinardo'):
            protocol = bmt.VinaProtocol(
                scoring=method, cpu=1, seed=123, capture_backend_inputs=True
            )
            scored = bmt.score(problem, protocol, pose=pose, score_name=method)
            key = f'{method}.lig_inter'
            record, entry, definition, audit = _evaluation(scored, key, pose.rank)
            assert audit['status'] == 'consistent'
            assert scored.pose_id == pose.pose_id and scored.rank == pose.rank
            np.testing.assert_array_equal(
                angstrom(scored.coordinates), angstrom(coords)
            )
            context = definition['context'].copy()
            assert context.pop('partner_sha256') == observation['partner_sha256']
            assert context['receptor_sha256'] == digest(reference)
            assert definition['method'] == f'AutoDock Vina/{method}'
            common = {
                **definition,
                'context': context,
                'producer': {
                    k: entry[k]
                    for k in (
                        'backend',
                        'backend_version',
                        'bindingmt_version',
                        'molsysmt_version',
                        'applied_parameters',
                    )
                },
            }
            assert _digest(methods.setdefault(method, common)) == _digest(common)
            evidence['evaluations'][method] = record
            observation['lig_inter'][method] = scored.scores[key]
        with (captures / f'{pose.pose_id}.json.gz').open('xb') as stream:
            stream.write(
                gzip.compress(json.dumps(evidence, allow_nan=False).encode(), mtime=0)
            )
        observations.append(observation)
        print(pose.pose_id, observation['lig_inter'], flush=True)
    return {'raw_sha256': digest(path), 'poses': observations}


def rescore(reference, archive, output):
    sites = PREVIOUS / 'sites.json'
    assert (
        digest(sites)
        == 'cdeeb5003152fc668edf2b83b565910169bf813ca2cec955a18b4c395bbf1612'
    )
    domain = bmt.BoxRegion.from_dict(
        json.loads(sites.read_bytes())['conditions']['search_domain']
    )
    prepared = inputs(reference)
    receptor = reference / '1uw6_receptor.pdbqt'
    assert digest(receptor) == json.loads(MAPS.read_bytes())['sha256'][receptor.name]
    methods, efforts = {}, {}
    output.mkdir()
    for effort, folder in ((1, 'raw'), (8, 'raw8')):
        raw = archive / folder
        assert digest(raw / 'hashes.json') == RAW_SHA[effort]
        hashes = json.loads((raw / 'hashes.json').read_bytes())
        captures = output / str(effort)
        captures.mkdir()
        prepared[0]['search']['exhaustiveness'] = effort
        arms = efforts[str(effort)] = {}
        for mode in MODES:
            cases = arms[mode] = {}
            for seed in SEEDS:
                path = raw / f'{mode}-{seed}.pdbqt'
                assert digest(path) == hashes[path.name]
                cases[str(seed)] = score_case(
                    path, mode, seed, receptor, domain, prepared, methods, captures
                )
    data = {
        'physical_template_sha256': prepared[2]['physical_sha256'],
        'methods': methods,
        'efforts': efforts,
    }
    (output / 'fixed.json').write_text(
        json.dumps(data, indent=2, allow_nan=False) + '\n'
    )


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('reference', type=Path)
    parser.add_argument('archive', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError('Run with validation assertions enabled.')
    with puw.context(standard_units=['nm', 'ps']):
        rescore(args.reference, args.archive, args.output)
