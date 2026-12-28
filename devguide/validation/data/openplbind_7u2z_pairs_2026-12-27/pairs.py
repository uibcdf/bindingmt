"""Run or independently replay the four registered 7U2Z seed pairs."""

import argparse
import json
import runpy
import sys
from base64 import b64decode
from collections import Counter
from contextlib import nullcontext
from hashlib import file_digest
from pathlib import Path
from unittest.mock import patch

import molsysmt as msm
import numpy as np
import pyunitwizard as puw

import bindingmt as bmt


def sha(path):
    with path.open('rb') as stream:
        return file_digest(stream, 'sha256').hexdigest()


HERE = Path(__file__).resolve().parent
PLAN = HERE.parent / 'openplbind_7u2z_shell_2026-12-27/paired.md'
PILOT = HERE.parent / 'openplbind_7u2z_2026-12-26/redock.py'
REGISTRATION = '36e68a850e9087bbffad344adf7c0a75e25a8e376083da8f215ff0f600e6354c'
if (
    not __debug__
    or sha(PILOT) != 'f854e22b70e37fb33f07c3a7080f98d25adccb08be3e40ee8c18fe8c0afdb0ac'
):
    raise RuntimeError('Require assertions and the frozen pilot evaluator.')
pilot = runpy.run_path(str(PILOT))
read, save = pilot['read'], pilot['save']
STATES = {'dry': '7U2Z-dry-receptor', 'wet': '7U2Z-three-waters'}
ORDER = {
    7127: ['dry', 'wet'],
    7128: ['wet', 'dry'],
    7129: ['dry', 'wet'],
    7130: ['wet', 'dry'],
}
MAPS = dict(
    center=[-81.397, -4.8755, 33.086],
    box_size=[20.356, 24.993, 26.144],
    spacing=0.375,
    force_even_voxels=False,
)
CALLS = dict(
    compute_vina_maps=MAPS,
    dock=dict(exhaustiveness=2, n_poses=5, min_rmsd=1.0, max_evals=0),
    energies=dict(n_poses=5, energy_range=3.0),
)


def checked_inputs(data, inputs):
    assert sha(PLAN) == REGISTRATION
    controls = data / 'candidate-controls-3611a93c-20261226'
    shell = data / 'openplbind-7u2z-shell-20261227'
    assert (
        sha(controls / 'SHA256SUMS')
        == 'b720d05716633c9993198aa3f3df6d056380ecc6d41756f695445c350d77d852'
    )
    assert (
        sha(shell / 'SHA256SUMS')
        == '1ea541ecac583da0629f816d55449cd51d21768e61ba86fc37e7c02b29602745'
    )
    listing = controls / 'evidence/inputs-recheck.log'
    assert (
        f'{sha(listing)}  evidence/inputs-recheck.log'
        in (controls / 'SHA256SUMS').read_text().splitlines()
    )
    expected = dict(line.split() for line in listing.read_text().splitlines())
    assert len(expected) == 30
    for name, digest in expected.items():
        assert sha(inputs / name) == digest, name
    wet = shell / 'evidence/confirmed/shell.pdbqt'
    report = read(
        wet.with_name('report.json'),
        '46c6855c5932a9a5dc83fd7dc107d463018af8504ede943e8df7d011b87b816e',
    )
    assert sha(wet) == report['wet_sha256']
    plan, box, _, source = pilot['registration'](inputs)
    assert report['dry_sha256'] == plan['receptor_pdbqt_sha256']
    for digest in (
        sha(wet),
        sha(inputs / 'plan.json'),
        sha(inputs / 'receptor.pdbqt'),
        sha(inputs / 'ligand.pdbqt'),
    ):
        assert digest in PLAN.read_text()
    example = pilot['docking_problem'](inputs, box, source)
    assert example.metadata == {
        'receptor_state_id': STATES['dry'],
        'partner_state_id': '7U2Z-dry-ligand',
    }
    files = {
        'dry': inputs / 'receptor.pdbqt',
        'wet': wet,
        'partner': inputs / 'ligand.pdbqt',
    }
    reference = pilot['evaluate'](inputs)
    frozen = read(
        controls / 'reference.json',
        '5d03e713f1847f2baed2eda70d62d9e10ea27866d5fe341a43485cd24faaa6d9',
    )
    for key in (
        'reference_pairs',
        'reference_group_pairs',
        'ligand_positions',
        'threshold',
        'contact_cutoff_angstrom',
    ):
        assert reference[key] == frozen[key]
    for key in ('matches', 'complete', 'cip', 'correspondence_digest', 'graph_digest'):
        assert reference['comparison'][key] == frozen['comparison'][key]
    return plan, box, source, files, reference, expected


def request(seed, arm, plan, box, files):
    protocol = bmt.VinaProtocol(**{**plan['protocol'], 'seed': seed})
    ids = dict(receptor_state_id=STATES[arm], partner_state_id='7U2Z-dry-ligand')
    problem = bmt.DockingProblem(
        receptor=str(files[arm]),
        partner=str(files['partner']),
        search_domain=box,
        metadata=ids,
    )
    record = dict(
        seed=seed,
        arm=arm,
        ids=ids,
        protocol=protocol.to_dict(),
        box=box.to_dict(),
        receptor=sha(files[arm]),
        partner=sha(files['partner']),
    )
    return problem, protocol, record


def verify(data, req, files):
    result = bmt.DockingResult.from_dict(data)
    assert result.to_dict() == data
    assert bmt.audit_result(data)['status'] == (
        'consistent' if result.poses else 'incomplete'
    )
    p = result.provenance
    assert p['backend'] == 'vina' and p['backend_version'] == '1.2.7'
    assert p['seed'] == req['seed'] and p['protocol'] == req['protocol']
    assert p['search_domain'] == req['box'] and p['ranking_policy'] == dict(
        score_name='vina', ascending=True
    )
    for role, key in [('receptor', req['arm']), ('partner', 'partner')]:
        artifact = p['backend_artifacts'][role]
        assert artifact['sha256'] == req[role] == sha(files[key])
        assert (
            b64decode(artifact['content_base64'], validate=True)
            == files[key].read_bytes()
        )
    native = p['backend_output']
    assert native['resolved_calls'] == CALLS and native['energy_unit'] == 'kcal/mol'
    assert native['engine_info']['seed'] == req['seed'] and len(result.poses) <= 5
    order = []
    for i, (pose, row) in enumerate(
        zip(result.poses, native['energies'], strict=True), 1
    ):
        assert (pose.rank, pose.pose_id) == (i, f'pose_{i}')
        assert pose.receptor_state_id == req['ids']['receptor_state_id']
        assert pose.partner_state_id == req['ids']['partner_state_id']
        assert pose.metadata['pose_atom_order'] == 'verified_pdbqt_order'
        assert len(row) == 5 and np.isfinite(row).all()
        assert [pose.scores[k] for k in ('vina', 'inter', 'intra', 'torsion')] == row[
            :4
        ]
        order.append(dict(pose_id=pose.pose_id, rank=i, value=row[0], **req['ids']))
    if order:
        (history,) = p['ranking_history']
        assert history['origin'] == 'backend' and history['input_order'] == order
        assert history['output_order'] == list(range(len(order)))
        assert history['score_name'] == 'vina' and history['ascending']
    return result


def measurements(inputs, source, control):
    """Reuse the pilot protein axis, exact chemical graph and correspondence."""
    fixed = read(inputs / 'fixed-state.json')
    assembly = msm.h5msm.read(str(inputs / 'observed.h5msm'))
    axis = read(inputs / 'observed-axis.json')['output_to_original_atom_indices']
    ligand = [axis.index(i) for i in fixed['ligand_to_original_axis']]
    receptor = list(
        map(int, msm.select(assembly, 'chain_id=="B" and group_type=="amino acid"'))
    )
    groups = msm.get(assembly, element='atom', group_index=True)
    pairs = set(map(tuple, control['reference_pairs']))
    assert len(receptor) == 2785 and len(pairs) == 45
    template = msm.h5msm.read(str(inputs / 'ligand-fixed-state.h5msm'))
    baseline = np.column_stack([np.arange(25)] * 2)
    reference = pilot['comparison_ligand'](inputs, fixed, source, template, baseline)
    probe = msm.copy(reference)

    def compare(mappings):
        return msm.structure.get_symmetry_corrected_rmsd(
            probe,
            selection='all',
            reference_molecular_system=reference,
            baseline_atom_correspondence=baseline,
            correspondences=mappings,
            max_matches=256,
            parallel=False,
            num_threads=1,
        )

    mappings = compare(None)['correspondences']
    assert (
        mappings['search_complete']
        and mappings['correspondence_digest']
        == control['comparison']['correspondence_digest']
    )
    np.testing.assert_array_equal(mappings['atom_correspondences'], baseline[None])

    def measure(pose):
        xyz = puw.get_value(pose.coordinates, to_unit='angstrom')
        assert xyz.shape == (26, 3) and np.isfinite(xyz).all()
        coords = puw.quantity(xyz[control['ligand_positions']][None], 'angstrom')
        msm.set(probe, coordinates=coords, structure_indices=[0])
        pilot['check_cip'](probe, spatial=True)
        value = compare(mappings)
        assert value['alignment'] == value['periodic_imaging'] == 'none'
        rmsd = float(puw.get_value(value['rmsd'], to_unit='angstrom')[0])
        raw = float(puw.get_value(value['raw_rmsd'], to_unit='angstrom')[0])
        assert 0 <= rmsd and abs(rmsd - raw) < 1e-9
        msm.set(assembly, selection=ligand, structure_indices=[0], coordinates=coords)
        current, _, _ = pilot['geometry'](assembly, receptor, ligand, axis, groups, 4.0)
        return dict(
            rank=pose.rank,
            pose_id=pose.pose_id,
            rmsd_angstrom=rmsd,
            recovered=rmsd <= control['threshold'],
            retained=len(current & pairs),
            contacts=len(current),
            direct_pairs=[list(row) for row in sorted(current)],
        )

    return measure


def summarize(rows):
    assert [p['rank'] for p in rows] == list(range(1, len(rows) + 1))
    best = min(rows, key=lambda p: p['rmsd_angstrom'], default=None)
    return dict(
        poses=rows,
        first=rows[0]['recovered'] if rows else None,
        any_returned=any(p['recovered'] for p in rows),
        best_rank=best['rank'] if best else None,
        minimum_angstrom=best['rmsd_angstrom'] if best else None,
    )


def tally(arms):
    counts = Counter(dict(dry=0, wet=0, both=0, neither=0))
    for seed in ORDER:
        d, w = [arms[f'{seed}-{key}']['any_returned'] for key in STATES]
        counts[
            {
                (True, True): 'both',
                (False, False): 'neither',
                (True, False): 'dry',
                (False, True): 'wet',
            }[d, w]
        ] += 1
    return dict(counts)


def echo_backend(files, req):
    """Supply the unchanged rigid ligand and placeholders to the public adapter."""
    ligand = files['partner'].read_text()
    mol = msm.convert(
        'pdbqt_text:' + ligand, to_form='molsysmt.MolSys', discard_torsion_tree=True
    )
    coords = puw.get_value(msm.get(mol, coordinates=True), to_unit='angstrom')

    class Echo:
        def __init__(self, **kwargs):
            assert kwargs['seed'] == req['seed'] and kwargs['cpu'] == 1

        def set_receptor(self, rigid_pdbqt_filename):
            assert (
                Path(rigid_pdbqt_filename).read_bytes()
                == files[req['arm']].read_bytes()
            )

        def set_ligand_from_file(self, filename):
            assert Path(filename).read_text() == ligand

        def set_ligand_from_string(self, text):
            assert text == ligand

        def compute_vina_maps(
            self, center, box_size, spacing=0.375, force_even_voxels=False
        ):
            assert center == MAPS['center'] and box_size == MAPS['box_size']

        def dock(self, exhaustiveness, n_poses, min_rmsd=1.0, max_evals=0):
            assert exhaustiveness == 2 and n_poses == 5

        def poses(self, n_poses, energy_range, coordinates_only):
            return coords if coordinates_only else ligand

        def energies(self, n_poses, energy_range):
            return np.zeros((1, 5))

        def info(self):
            return dict(weights=(1.0,), box_spacing=0.375, seed=req['seed'])

    return patch('vina.Vina', Echo)


def run(data, inputs, workspace, action):
    replay = action.startswith('read-')
    phase = action.removeprefix('read-')
    echo = phase == 'echo'
    base = workspace / phase
    if not replay:
        base.mkdir()
    plan, box, source, files, reference, expected = checked_inputs(data, inputs)
    identity = dict(
        registration=REGISTRATION,
        producer=sha(Path(__file__)),
        pilot=sha(PILOT),
        environment=sha(workspace / 'environment.json'),
        inputs=expected,
    )
    requests = {}
    for seed, arms in ORDER.items():
        for arm in arms:
            requests[f'{seed}-{arm}'] = request(seed, arm, plan, box, files)
    identity['requests'] = {key: args[2] for key, args in requests.items()}
    runtime = source['engine_runtime']
    identity['engine'] = dict(
        vina='1.2.7',
        vina_extension_sha256=runtime['vina_extension_sha256'],
        mapped_boost_sha256=runtime['mapped_boost_sha256'],
    )
    ticket = base / 'requests.json'
    if not echo:
        assert read(workspace / 'echo/requests.json') == identity
        proof = read(workspace / 'read-echo.json')
        assert proof['mode'] == 'echo' and proof['searches'] == 0
        assert proof['requests_sha256'] == sha(workspace / 'echo/requests.json')
        assert list(proof['arms']) == list(requests)
        for name, entry in proof['arms'].items():
            assert entry['first'] and entry['sha256'] == sha(
                workspace / 'echo' / name / 'result.json'
            )
    if replay:
        assert read(ticket) == identity
    else:
        assert pilot['verify_engine'](source) == identity['engine']
        save(ticket, identity)
        assert read(ticket) == identity
    measure = measurements(inputs, source, reference)
    outcomes = {}
    for name, (problem, protocol, req) in requests.items():
        folder = base / name
        path = folder / 'result.json'
        if not replay:
            folder.mkdir()
            save(folder / 'requested.json', req)
            with echo_backend(files, req) if echo else nullcontext():
                raw = bmt.dock(problem, protocol=protocol).to_dict()
            save(path, raw)
            assert read(path) == json.loads(json.dumps(raw, allow_nan=False))
        assert read(folder / 'requested.json') == req
        digest = sha(path)
        result = verify(read(path), req, files)
        assert (
            path.read_text()
            == json.dumps(result.to_dict(), indent=2, allow_nan=False) + '\n'
        )
        row = summarize([measure(p) for p in result.poses])
        if echo:
            assert len(row['poses']) == 1 and row['minimum_angstrom'] < 0.001
        row.update(sha256=digest, searches=int(not echo))
        receipt = folder / 'receipt.json'
        if not replay:
            save(receipt, row)
        assert read(receipt) == row
        outcomes[name] = row
        print(
            action,
            name,
            len(row['poses']),
            row['minimum_angstrom'],
            row['best_rank'],
            flush=True,
        )
    if replay:
        assert 'vina' not in sys.modules
        save(
            workspace / (action + '.json'),
            dict(
                mode=phase,
                requests_sha256=sha(ticket),
                searches=sum(r['searches'] for r in outcomes.values()),
                additional_searches=0,
                arms=outcomes,
                counts=None if echo else tally(outcomes),
            ),
        )


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        'action', choices=['echo', 'read-echo', 'search', 'read-search']
    )
    parser.add_argument('local_data', type=Path)
    parser.add_argument('inputs', type=Path)
    parser.add_argument('workspace', type=Path)
    args = parser.parse_args()
    run(args.local_data, args.inputs, args.workspace, args.action)
