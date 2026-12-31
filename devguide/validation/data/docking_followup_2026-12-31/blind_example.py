"""Exercise the pinned #214 receiver using artificial searches only."""

import json
import subprocess
import sys
from base64 import b64encode
from hashlib import sha256
from pathlib import Path

from devtools.blind_handoff import write_outcomes, write_searches

ROOT = Path(__file__).resolve().parent
REGISTRATION = ROOT.parent / 'docking_workflows_2026-12-31/slots.json'
READER_SHA256 = '7caede73cd638641d31bf298e402c8a05cd0d9343b66bbb453ce442cf07a4f87'


def _input(key, role):
    stub = (key + role).encode()
    return dict(
        content_base64=b64encode(stub).decode(), sha256=sha256(stub).hexdigest()
    )


def _result(slot, values):
    # A small double of the fields read from a captured result.to_dict().
    key, seed = slot['key'], slot['seed']
    artifacts = {role: _input(key, role) for role in ('receptor', 'partner')}
    axes = dict(receptor=[9, 4], partner=[1, 2, 0])
    prep = {
        role: dict(
            metadata=dict(preparation_workflow=dict(pdbqt_to_input_atom_indices=axis))
        )
        for role, axis in axes.items()
    }
    params = dict(
        cpu=1,
        exhaustiveness=8,
        n_poses=2,
        energy_range=dict(value=3, unit='kilocalorie / mole'),
        seed=seed,
        scoring='vina',
    )
    poses = [
        dict(
            pose_id=f'id-{r}',
            rank=r,
            metadata=dict(pose_atom_order='verified_pdbqt_order'),
            coordinates=dict(unit='pm', value=[[x, 0, 0], [x, 100, 0], [x, 0, 100]]),
        )
        for r, x in enumerate(values, 1)
    ]
    return dict(
        protocol_info=dict(parameters=params),
        poses=poses,
        provenance=dict(
            backend='vina',
            seed=seed,
            preparation=prep,
            backend_artifacts=artifacts,
            backend_box=dict(center=[0, 0, 0], size=[20, 20, 20], unit='angstrom'),
            ranking_history=[
                dict(origin='backend', output_order=list(range(len(poses))))
            ],
        ),
    )


def example():
    slots = json.loads(REGISTRATION.read_bytes())['slots']
    sources = dict.fromkeys([s['search_id'] for s in slots], 'not_admitted')
    inventories = {}
    references = {}
    # Coordinates in pm. Repeat states, maps and references across a target's seeds.
    series = [
        [800, 300],
        [300, 800],
        [300],
        [800, 300],
        [800],
        [250, 300],
        [300],
        [800],
        [700, 300],
        [300],
        [],
    ]
    for i, values in enumerate(series):
        slot = slots[i]
        name, key = slot['search_id'], slot['key']
        source = _result(slot, values)
        sources[name] = source
        donors = [
            dict(
                heavy_index=9,
                hydrogen_index=4,
                element='N',
                coordinates=dict(unit='nm', value=[[0, 0, 0], [0.1, 0, 0]]),
            )
        ]
        if i >= 6:
            donors = None if i < 9 else []
        inventories[key] = dict(
            input_sha256={
                role: _input(key, role)['sha256'] for role in ('receptor', 'partner')
            },
            partner_elements={'0': 'C', '1': 'O', '2': 'H'},
            donors=donors,
            backend_box=dict(center=[0, 0, 0], size=[20, 20, 20], unit='angstrom'),
        )
        if values:
            x = 8 if 3 <= i < 6 else 3
            references[name] = (
                None
                if i == 8
                else dict(
                    pose_indices=[0, 2],
                    reference_indices=[22, 10],
                    coordinates=dict(unit='angstrom', value=[[x, 0, 0], [x, 0, 1]]),
                )
            )
    sources[slots[11]['search_id']] = 'failed'
    for s in slots[12:15]:
        sources[s['search_id']] = 'preparation_failed'
    return sources, inventories, references


def run(reader, root, unit):
    assert sha256(reader.read_bytes()).hexdigest() == READER_SHA256
    root.mkdir()
    public, selected, private, outcome, comparison = [
        root / (k + '.json')
        for k in ('searches', 'choices', 'private', 'outcomes', 'comparison')
    ]
    sources, reviewed, refs = example()
    first = write_searches(REGISTRATION, sources, reviewed, public, unit=unit)

    def invoke(command, path, *extras):
        call = [
            sys.executable,
            '-I',
            '-B',
            str(reader),
            command,
            str(REGISTRATION),
            str(public),
            str(path),
            *map(str, extras),
        ]
        raw = subprocess.check_output(call, cwd=root, text=True)
        digest = raw.strip().splitlines()[-1]
        assert digest == sha256(path.read_bytes()).hexdigest()
        return digest

    digest = invoke('choose', selected)
    (root / 'choice.sha256').write_text(digest + '\n')
    private.write_text(json.dumps(refs, allow_nan=False) + '\n')
    second = write_outcomes(
        REGISTRATION,
        sources,
        reviewed,
        public,
        selected,
        digest,
        private,
        outcome,
        unit=unit,
    )
    last = invoke(
        'evaluate',
        comparison,
        '--choices',
        selected,
        '--digest',
        digest,
        '--outcomes',
        outcome,
    )
    report = json.loads(comparison.read_bytes())
    assert len(report['rows']) == 18
    assert report['opportunities'] == dict(
        first_at_risk=2, first_safe=4, later_only=1, none=2, unavailable=9
    )
    for rule in ['center', 'directional']:
        assert report['rules'][rule]['gain'] == report['rules'][rule]['loss'] == 1
    return dict(
        searches=first,
        choices=digest,
        outcomes=second,
        comparison=last,
        opportunities=report['opportunities'],
        rules=report['rules'],
    )


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep assertions enabled.')
    reader, out = map(Path, sys.argv[1:])
    out.mkdir()
    reports = {u: run(reader, out / u, u) for u in ['nm', 'angstrom']}
    assert reports['nm']['comparison'] == reports['angstrom']['comparison']
    assert reports['nm']['outcomes'] == reports['angstrom']['outcomes']
    (out / 'summary.json').write_text(json.dumps(reports, indent=2) + '\n')
    print(reports['nm'])
