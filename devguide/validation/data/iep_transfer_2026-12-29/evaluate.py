"""Replay frozen 1IEP captures without Vina and cross-check every water pair."""

import argparse
import gzip
import json
import os
import re
import sys
from pathlib import Path

import molsysmt as msm
import numpy as np
import pyunitwizard as puw
from freeze import HERE, angstrom, digest, register, xyz
from sample import PROTOCOL, registration

import bindingmt as bmt

FROZEN = '14573d9c5eb9d782c92f2a84baa4259a482ec224006c1c405854baea8b4526ad'
BOOK = HERE.parents[3] / 'examples/binding_cases/evaluate_water_sites.md'


def write(path, record):
    with path.open('x') as output:
        json.dump(record, output, indent=2, allow_nan=False)
        output.write('\n')


def verified_result(path, plan, seed, arm):
    source = json.loads(gzip.decompress(path.read_bytes()))
    assert bmt.audit_result(source)['status'] == 'consistent'
    result = bmt.DockingResult.from_dict(source)
    protocol = plan['protocol']
    settings = bmt.VinaProtocol(seed=seed, **protocol['settings'])
    assert result.protocol_info == settings.to_dict()
    assert len(result) <= protocol['settings']['n_poses']
    p = result.provenance
    assert (
        p['backend'] == 'vina' and p['backend_version'] == protocol['backend_version']
    )
    assert p['backend_box'] == plan['box'] and p['seed'] == seed
    assert p['elapsed_seconds'] > 0 and len(p['ranking_history']) == 1
    ad4 = p['backend_output']['autodock4']
    wet = arm == 'hydrated'
    maps = dict(plan['maps'], hydrated=wet, sha256_status='matched')
    if not wet:
        maps['required_map_types'] = [t for t in maps['required_map_types'] if t != 'W']
    assert ad4['maps'] == maps
    assert ad4['staged_map_types'] == [t for t in maps['map_types'] if wet or t != 'W']
    artifacts = p['backend_artifacts']
    assert artifacts['receptor']['sha256'] == maps['sha256'][maps['receptor_pdbqt']]
    physical = plan['ligand']['physical_sha256']
    if wet:
        assert ad4['input_projection']['physical_sha256'] == physical
    assert artifacts['partner']['sha256'] == (
        plan['input_sha256']['hydrated.pdbqt'] if wet else physical
    )
    for i, pose in enumerate(result, 1):
        assert pose.pose_id == f'pose_{i}' and pose.rank == i
        assert pose.n_atoms == len(plan['ligand']['physical_serials'])
    return result


def ligand_evaluation(result, plan, seed, arm, crystal, info):
    ligand = plan['ligand']
    protocol = plan['protocol']
    indices = ligand['heavy_indices']
    p = result.provenance
    # A positional measurement view of the raw order, without inventing
    # scores or a second search on the projected atoms.
    poses = [
        bmt.DockingPose(
            pose.coordinates[indices, :],
            pose_id=pose.pose_id,
            rank=pose.rank,
            receptor_state_id=pose.receptor_state_id,
            partner_state_id=pose.partner_state_id,
        )
        for pose in result
    ]
    view = bmt.DockingResult(
        poses,
        problem_info=dict(
            raw_sha256=p['backend_output']['autodock4']['raw_sha256'],
            physical_indices=indices,
            registration=PROTOCOL,
        ),
        protocol_info=dict(seed=seed, **protocol['settings']),
        provenance=dict(
            backend=p['backend'],
            backend_version=p['backend_version'],
            preparation=dict(
                arm=arm, assessment='unassessed', scope='physical_heavy_atoms'
            ),
            backend_artifacts=p['backend_artifacts'],
        ),
    )
    axis = ligand['reference_indices']
    return bmt.evaluate_redocking(
        view,
        xyz(crystal)[0, axis, :],
        rmsd_cutoff=protocol['rmsd_cutoff'],
        top_n=tuple(protocol['top_n']),
        reference_info=dict(info, ligand=ligand['identity'], atom_indices=axis),
    )


def check_pairs(pose, comparison, crystal, indices, cutoff):
    retained = [s for s in pose['sites'] if s['status'] == 'retained']
    serials = [s['serial'] for s in retained]
    assert serials == comparison['retained_serials']
    expected = []
    if retained:
        # Independent reduction of the full MolSysMT matrix, querying the
        # original reference instead of the evaluator's extracted coordinates.
        sites = puw.quantity([[s['coordinates_nm'] for s in retained]], 'nm')
        matrix = angstrom(
            msm.structure.get_distances(
                sites,
                molecular_system_2=crystal,
                selection_2=indices,
                pbc=False,
                use_gpu=False,
                num_threads=1,
            )
        )[0]
        nearest = matrix.argmin(axis=1)
        assert comparison['nearest_oxygen_indices'] == [indices[j] for j in nearest]
        np.testing.assert_allclose(
            comparison['nearest_distances']['values'],
            matrix.min(axis=1),
            rtol=0,
            atol=1e-10,
        )
        for i, j in enumerate(nearest):
            if matrix[:, j].argmin() == i and matrix[i, j] <= cutoff:
                expected.append(dict(serial=serials[i], oxygen_index=indices[j]))
    assert comparison['matches'] == expected
    assert comparison['missed_oxygen_indices'] == [
        j for j in indices if not any(p['oxygen_index'] == j for p in expected)
    ]
    assert comparison['unmatched_serials'] == [
        s for s in serials if not any(p['serial'] == s for p in expected)
    ]


def sites(result, inputs, script, plan, crystal, info, destination, seed):
    indices = [w['atom_index'] for w in plan['waters']]
    cutoff = plan['protocol']['water_cutoff']
    report = bmt.classify_water_sites(
        result, dry_script=script, water_map=inputs / '1iep_receptor.W.map'
    )
    write(destination / f'classification-{seed}.json', report)
    measured = bmt.evaluate_water_sites(
        result,
        report,
        crystal,
        selection=indices,
        site_cutoff=cutoff,
        reference_info=info,
    )
    assert measured['oxygen_indices'] == indices
    assert report['script_sha256'] == plan['dry_script_sha256']
    summaries = []
    for annotated, matched in zip(report['poses'], measured['poses'], strict=True):
        rows = annotated['sites']
        assert [s['serial'] for s in rows] == plan['ligand']['generated_serials']
        check_pairs(
            annotated, matched, crystal, indices, float(angstrom(puw.quantity(cutoff)))
        )
        summaries.append(
            dict(
                pose_id=annotated['pose_id'],
                nearest_angstrom=(matched['nearest_distances'] or {}).get('values', []),
                overlap_eligible=[
                    s['serial'] for s in rows if s['overlap_name_eligible']
                ],
                labels=[s['provider_label'] for s in rows],
                unresolved=[
                    dict(serial=s['serial'], reason=s['reason'])
                    for s in rows
                    if s['status'] == 'unresolved'
                ],
                **{
                    k: matched[k]
                    for k in (
                        'retained_serials',
                        'nearest_oxygen_indices',
                        'matches',
                        'unmatched_serials',
                        'missed_oxygen_indices',
                    )
                },
            )
        )
    write(destination / f'water-{seed}.json', measured)
    return dict(counts=report['counts'], poses=summaries)


def cookbook(archive, destination):
    os.environ['IEP_ARCHIVE'] = str(archive)
    os.environ['IEP_ANALYSIS'] = str(destination)
    cells = re.findall(r'```python\n(.*?)\n```', BOOK.read_text(), re.S)
    assert len(cells) == 3
    workspace = {}
    for cell in cells:
        exec(compile(cell, str(BOOK), 'exec'), workspace)
    assert workspace['evaluation'] == json.loads(
        (destination / 'water-123.json').read_bytes()
    )


def replay(archive, script, destination):
    sys.modules['vina'] = None
    manifest = archive / 'frozen.sha256'
    assert digest(manifest) == FROZEN
    for row in manifest.read_text().splitlines():
        checksum, name = row.split('  ')
        assert digest(archive / name) == checksum
        if name.startswith('locked/'):
            assert digest(HERE / Path(name).name) == checksum
    plan = registration()
    protocol = plan['protocol']
    inputs, results = archive / 'inputs', archive / 'results'
    assert register(inputs) == plan and digest(script) == plan['dry_script_sha256']
    crystal = msm.convert(str(inputs / '1iep.pdb'), to_form='molsysmt.MolSys')
    info = dict(entry=plan['entry'], sha256=plan['input_sha256']['1iep.pdb'])
    destination.mkdir()
    outcomes = [
        row.split() for row in (results / 'status.txt').read_text().splitlines()
    ]
    order = [(s, a) for s in protocol['seeds'] for a in protocol['arms']]
    assert [(int(s), a) for a, s, _ in outcomes] == order
    cases = {arm: {} for arm in protocol['arms']}
    observations = []
    for (seed, arm), (_, _, status) in zip(order, outcomes, strict=True):
        row = dict(seed=seed, arm=arm, exit_status=int(status))
        observations.append(row)
        if status != '0':
            continue
        path = results / f'{arm}-{seed}.json.gz'
        result = verified_result(path, plan, seed, arm)
        snapshot = result.to_dict()
        p = result.provenance
        evaluation = ligand_evaluation(result, plan, seed, arm, crystal, info)
        cases[arm][str(seed)] = evaluation
        row.update(
            sha256=digest(path),
            raw_sha256=p['backend_output']['autodock4']['raw_sha256'],
            seconds=p['elapsed_seconds'],
            returned=len(result),
            rmsd_angstrom=[r['rmsd'] for r in evaluation['poses']],
        )
        if arm == 'hydrated' and len(result):
            row['water'] = sites(
                result, inputs, script, plan, crystal, info, destination, seed
            )
        assert snapshot == result.to_dict()
        print(arm, seed, row['rmsd_angstrom'], row.get('water', {}).get('counts'))
    write(destination / 'ligand.json', cases)
    paired = [s for s in cases['dry'] if s in cases['hydrated']]
    incomplete = [s for s in protocol['seeds'] if str(s) not in paired]
    summary = dict(
        protocol_sha256=PROTOCOL, searches=observations, incomplete_seeds=incomplete
    )
    if paired:
        comparison = bmt.compare_redocking(
            *[{s: cases[arm][s] for s in paired} for arm in protocol['arms']]
        )
        write(destination / 'paired.json', comparison)
        summary.update(
            n_pairs=len(paired),
            top_n=comparison['top_n'],
            any_returned=comparison['any_returned'],
        )
    write(destination / 'observations.json', summary)
    if (destination / 'water-123.json').exists():
        cookbook(archive, destination)
    assert sys.modules['vina'] is None


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep validation assertions enabled.')
    parser = argparse.ArgumentParser()
    parser.add_argument('archive', type=Path)
    parser.add_argument('dry_script', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    replay(
        args.archive.resolve(), args.dry_script.resolve(), args.destination.resolve()
    )
