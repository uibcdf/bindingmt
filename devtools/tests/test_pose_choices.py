"""Check the search-only handoff and the separate, ordered private reference."""

import json
from base64 import b64encode
from hashlib import sha256

import pytest
import pyunitwizard as puw

from devtools.pose_choices import evaluate_choices, freeze_choices, search_ledger


def result(values):
    poses = [
        dict(
            pose_id=f'p{i}',
            rank=i,
            metadata={'pose_atom_order': 'verified_pdbqt_order'},
            coordinates=dict(unit='pm', value=[[v, 0, 0], [0, 0, 0]]),
        )
        for i, v in enumerate(values, 1)
    ]
    return dict(
        poses=poses,
        reference='sensitive',
        protocol_info=dict(
            parameters=dict(
                seed=123,
                cpu=1,
                scoring='vina',
                n_poses=2,
                exhaustiveness=8,
                energy_range={'value': 3, 'unit': 'kilocalorie / mole'},
            )
        ),
        provenance=dict(
            backend='vina',
            seed=123,
            preparation={
                r: dict(
                    metadata=dict(
                        preparation_workflow=dict(pdbqt_to_input_atom_indices=[9, 4])
                    )
                )
                for r in ('receptor', 'partner')
            },
            ranking_history=[
                dict(origin='backend', output_order=list(range(len(values))))
            ],
            backend_artifacts={
                r: dict(
                    sha256=sha256(r.encode()).hexdigest(),
                    content_base64=b64encode(r.encode()).decode(),
                )
                for r in ('receptor', 'partner')
            },
        ),
    )


def example():
    values = {'a': [200, 300], 'b': [300, 200], 'c': [0], 'd': [401], 'e': []}
    sources = {k: result(v) for k, v in values.items()}
    sources.update(f='not_admitted', g='failed')
    slots = [dict(search_id=k, seed=123) for k in sources]
    return slots, sources


def reference():
    return dict(
        pose_indices=[0],
        reference_indices=[75],
        coordinates=dict(unit='nm', value=[[0, 0, 0]]),
    )


def test_registered_inputs_and_protocol():
    slot = dict(search_id='case', seed=123)
    raw = result([100])
    data = {'case': raw}
    settings = dict(
        engine='vina',
        cpu=1,
        scoring='vina',
        n_poses=2,
        exhaustiveness=8,
        energy_range_kcal_per_mol=3,
    )
    with pytest.raises(ValueError, match='both prepared'):
        search_ledger([slot], data, protocol=settings)
    slot['input_sha256'] = {
        k: sha256(k.encode()).hexdigest() for k in ('partner', 'receptor')
    }
    assert (
        search_ledger([slot], data, protocol=settings)['searches'][0]['status']
        == 'returned'
    )
    for field in ('n_poses', 'exhaustiveness', 'energy_range_kcal_per_mol', 'cpu'):
        with pytest.raises(ValueError, match='registration'):
            search_ledger([slot], data, protocol=settings | {field: 10})
    raw['provenance']['backend_artifacts']['partner']['content_base64'] = ''
    with pytest.raises(ValueError, match='digest mismatch'):
        search_ledger([slot], data, protocol=settings)


def test_choice_report_reconciles_searches_failures_and_abstentions():
    slots, sources = example()
    panel = search_ledger(slots, sources)
    assert 'sensitive' not in json.dumps(panel)
    sources['a']['poses'][0]['coordinates']['value'][0][0] = 999
    choices = dict(a='p2', b='p2', c='p1', d=None, e=None, f=None, g=None)
    frozen = freeze_choices(panel, choices, 'control')
    choices['b'] = 'p1'
    refs = {k: reference() for k in 'abcd'}
    with puw.context(standard_units=['nm', 'ps']):
        report = evaluate_choices(panel, frozen, refs)
    assert report['submitted'] == 7
    assert report['opportunity'] == dict(
        first_at_risk=1, first_safe=1, later_only=1, no_recovery=2, unavailable=2
    )
    assert report['change'] == dict(
        gain=1, loss=1, abstained=1, kept_success=1, kept_miss=0, unavailable=3
    )
    assert report['rows'][0]['poses'][0]['rmsd'] == pytest.approx(2)
    assert [row['status'] for row in report['rows'][-3:]] == [
        'empty',
        'not_admitted',
        'failed',
    ]
    with puw.context(standard_units=['pm', 'fs']):
        assert evaluate_choices(panel, frozen, refs) == report


@pytest.mark.parametrize(
    'fault',
    [
        'missing',
        'duplicate',
        'rerank',
        'seed',
        'axes',
        'rank',
        'unit',
        'map',
        'pose',
        'reference',
        'after',
        'choice',
    ],
)
def test_refuse_bad_ledgers(fault):
    slots, sources = example()
    if fault == 'missing':
        slots.pop()
    if fault == 'duplicate':
        slots.append(slots[0])
    if fault == 'rerank':
        sources['a']['provenance']['ranking_history'][0]['output_order'].reverse()
    if fault == 'seed':
        slots[0]['seed'] = 999
    if fault == 'axes':
        sources['a']['provenance']['preparation']['partner']['metadata'][
            'preparation_workflow'
        ]['pdbqt_to_input_atom_indices'] = [1, 1]
    if fault == 'rank':
        sources['a']['poses'][1]['rank'] = 1
    if fault == 'unit':
        sources['a']['poses'][1]['coordinates']['value'] = [[1, 2, 3]]
    choices = dict.fromkeys(sources)
    if fault == 'pose':
        choices['a'] = 'absent'
    if fault == 'choice':
        del choices['g']
    refs = {k: reference() for k in 'abcd'}
    if fault == 'map':
        refs['b']['pose_indices'] = [2]
    if fault == 'reference':
        del refs['d']
    with pytest.raises(ValueError):
        panel = search_ledger(slots, sources)
        frozen = freeze_choices(panel, choices, 'policy')
        if fault == 'after':
            panel['searches'][0]['poses'].reverse()
        evaluate_choices(panel, frozen, refs)
