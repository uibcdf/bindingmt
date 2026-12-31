"""Check the producer without private targets, a receiver checkout or a binary."""

import json
import runpy
from hashlib import sha256
from pathlib import Path

import pytest

from devtools.blind_handoff import write_outcomes, write_searches

SCRIPT = (
    Path(__file__).resolve().parents[2]
    / 'devguide/validation/data/docking_followup_2026-12-31/blind_example.py'
)
CONTROL = runpy.run_path(str(SCRIPT))
PLAN = CONTROL['REGISTRATION']


def _digest(path):
    return sha256(path.read_bytes()).hexdigest()


def _save(path, data):
    path.write_text(json.dumps(data))
    return _digest(path)


def _choices(table):
    rows = json.loads(table.read_bytes())['slots']
    answers = []
    for query in rows:
        selected = None
        if query['status'] == 'returned':
            selected = dict(
                first=1, center=0, directional=None if query['donors'] is None else 0
            )
        answers.append(
            dict(
                search_id=query['search_id'],
                status=query['status'],
                heavy_ids=query.get('heavy_ids'),
                poses=[
                    dict(pose_id=p['pose_id'], rank=p['rank'])
                    for p in query.get('poses', [])
                ],
                choices=selected,
            )
        )
    return dict(registration=_digest(PLAN), search_sha256=_digest(table), slots=answers)


@pytest.mark.parametrize('unit,scale', [('nm', 0.1), ('angstrom', 1)])
def test_only_send_written_heavy_positions_and_approved_donors(tmp_path, unit, scale):
    sources, reviewed, refs = CONTROL['example']()
    public, selected, private, outcomes = [
        tmp_path / x for x in ('table', 'policy', 'native', 'outcome')
    ]
    for source in sources.values():
        if type(source) is dict:
            source['private'] = 'never release this'
    assert write_searches(PLAN, sources, reviewed, public, unit=unit) == _digest(public)
    query = json.loads(public.read_bytes())['slots']
    assert len(query) == 18
    assert list(sources) == [x['search_id'] for x in query]
    assert 'never release' not in public.read_text()
    assert query[0]['heavy_ids'] == ['L1', 'L0']
    assert query[0]['elements'] == ['O', 'C']
    assert query[0]['poses'][1]['xyz'][1] == pytest.approx([3 * scale, 0, scale])
    assert query[0]['donors'][0]['xyz'][1] == pytest.approx([scale, 0, 0])
    assert query[6]['donors'] is None and query[9]['donors'] == []
    assert [query[k]['status'] for k in [10, 11, 12, 15]] == [
        'empty',
        'engine_failed',
        'preparation_failed',
        'unavailable',
    ]
    assert all(set(r) == {'search_id', 'status'} for r in query[10:])
    digest = _save(selected, _choices(public))
    _save(private, refs)
    assert write_outcomes(
        PLAN, sources, reviewed, public, selected, digest, private, outcomes, unit=unit
    ) == _digest(outcomes)
    results = json.loads(outcomes.read_bytes())['slots']
    assert [r['rmsd_angstrom'] for r in results[0]['poses']] == pytest.approx([5, 0])
    assert all(r['rmsd_angstrom'] is None for r in results[8]['poses'])
    assert all(r['heavy_ids'] is None and not r['poses'] for r in results[10:])
    assert all('xyz' not in str(r) for r in results)
    with pytest.raises(FileExistsError):
        write_searches(PLAN, sources, reviewed, public, unit=unit)


@pytest.mark.parametrize(
    'fault',
    ['slots', 'file', 'box', 'element', 'donor', 'duplicate', 'unit', 'unknown'],
)
def test_check_maps_and_protocol_before_writing(tmp_path, fault):
    sources, reviewed, _ = CONTROL['example']()
    row = next(iter(reviewed.values()))
    key = next(iter(sources))
    plan = PLAN
    if fault == 'file':
        plan = tmp_path / 'slots'
        plan.write_bytes(PLAN.read_bytes() + b' ')
    if fault == 'slots':
        del sources[key]
    if fault == 'box':
        row['backend_box']['center'][1] = 0.5
    if fault == 'element':
        row['partner_elements']['0'] = 'W'
    if fault == 'donor':
        row['donors'][0]['hydrogen_index'] = 99
    if fault == 'duplicate':
        row['donors'] *= 2
    if fault == 'unknown':
        sources[key] = 'excluded'
    output = tmp_path / 'out'
    with pytest.raises(ValueError):
        write_searches(
            plan, sources, reviewed, output, unit='pm' if fault == 'unit' else 'nm'
        )
    assert not output.exists()


def test_per_target_reference_files_wait_for_verified_choices(tmp_path):
    sources, reviewed, refs = CONTROL['example']()
    public, selected, private, single, split = [
        tmp_path / name for name in ('table', 'choices', 'private', 'single', 'split')
    ]
    write_searches(PLAN, sources, reviewed, public)
    digest = _save(selected, _choices(public))
    files = {key: tmp_path / key.split('/')[0] for key in reviewed}
    args = PLAN, sources, reviewed, public, selected
    with pytest.raises(ValueError, match='digest'):
        write_outcomes(*args, 'unverified', files, split)
    with pytest.raises(ValueError, match='one file'):
        write_outcomes(*args, digest, {}, split)
    for slot in json.loads(PLAN.read_bytes())['slots']:
        search = slot['search_id']
        if search in refs:
            path = files[slot['key']]
            if not path.exists():
                _save(path, refs[search])
            refs[search] = json.loads(path.read_bytes())
    _save(private, refs)
    assert write_outcomes(*args, digest, private, single) == write_outcomes(
        *args, digest, files, split
    )
    assert single.read_bytes() == split.read_bytes()


@pytest.mark.parametrize('role', ['receptor', 'partner'])
@pytest.mark.parametrize('changed', ['replay', 'preflight'])
def test_reject_map_drift_even_with_identical_files(tmp_path, role, changed):
    sources, reviewed, _ = CONTROL['example']()
    target = next(iter(reviewed))
    first, second, *_ = sources.values()
    if changed == 'replay':
        second['provenance']['preparation'][role]['metadata']['preparation_workflow'][
            'pdbqt_to_input_atom_indices'
        ].reverse()
    else:
        maps = {
            k: list(
                v['metadata']['preparation_workflow']['pdbqt_to_input_atom_indices']
            )
            for k, v in first['provenance']['preparation'].items()
        }
        maps[role].reverse()
        reviewed[target]['input_indices'] = maps
    with pytest.raises(ValueError, match='writer map'):
        write_searches(PLAN, sources, reviewed, tmp_path / 'table')
    assert not (tmp_path / 'table').exists()


@pytest.mark.parametrize('fault', ['length', 'mixed_roles', 'parent', 'bool_rank'])
def test_check_donor_geometry_and_rank_types(tmp_path, fault):
    sources, reviewed, _ = CONTROL['example']()
    donors = next(iter(reviewed.values()))['donors']
    if fault == 'length':
        donors[0]['coordinates']['unit'] = 'angstrom'
    elif fault == 'mixed_roles':
        donors.append(dict(donors[0], heavy_index=4, hydrogen_index=9))
    elif fault == 'parent':
        for item in sources.values():
            if isinstance(item, dict):
                item['provenance']['preparation']['receptor']['metadata'][
                    'preparation_workflow'
                ]['pdbqt_to_input_atom_indices'].append(11)
        donors.append(dict(donors[0], hydrogen_index=11, element='O'))
    else:
        next(iter(sources.values()))['poses'][0]['rank'] = True
    with pytest.raises(ValueError):
        write_searches(PLAN, sources, reviewed, tmp_path / 'table')
    assert not (tmp_path / 'table').exists()


@pytest.mark.parametrize(
    'fault',
    [
        'digest',
        'bool_rank',
        'no_donors',
        'order',
        'rank',
        'signature',
        'empty',
        'replaced',
        'axis',
        'reference',
        'extra',
    ],
)
def test_verify_commitment_before_opening_private_ledger(tmp_path, fault):
    sources, reviewed, refs = CONTROL['example']()
    public, selected, private, outcomes = [
        tmp_path / x for x in ('table', 'choices', 'private', 'outcome')
    ]
    write_searches(PLAN, sources, reviewed, public)
    reply = _choices(public)
    if fault == 'order':
        reply['slots'].reverse()
    if fault == 'rank':
        reply['slots'][0]['poses'][0]['rank'] = 2
    if fault == 'bool_rank':
        reply['slots'][0]['poses'][0]['rank'] = True
    if fault == 'no_donors':
        reply['slots'][6]['choices']['directional'] = 0
    if fault == 'signature':
        reply['registration'] = 'invalid'
    if fault == 'empty':
        reply['slots'][1]['choices'] = None
    if fault == 'replaced':
        public.write_bytes(public.read_bytes() + b' ')
    digest = _save(selected, reply)
    if fault == 'digest':
        digest = 'uncommitted'
    if fault in ('axis', 'reference', 'extra'):
        names = list(refs)
        if fault == 'axis':
            refs[names[0]]['pose_indices'] = [2, 0]
        if fault == 'reference':
            refs[names[1]]['reference_indices'].reverse()
        if fault == 'extra':
            refs['alien'] = None
        _save(private, refs)
    with pytest.raises(ValueError):
        write_outcomes(
            PLAN, sources, reviewed, public, selected, digest, private, outcomes
        )
    assert not outcomes.exists()
