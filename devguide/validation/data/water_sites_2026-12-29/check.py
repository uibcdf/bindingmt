"""Check the public recipe, real processor controls and provider-only recording."""

import json
import os
import re
import sys
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

import molsysmt as msm
import pyunitwizard as puw
from pyunitwizard.record import QuantityRecord

import bindingmt as bmt
from bindingmt.water_sites import _run

ROOT = Path(__file__).resolve().parents[4]
BOOK = ROOT / 'examples/binding_cases/water_sites.md'
RAW = 'dd6621344aaded47e8e8d9f77816077ac0b6325a5726cd4dd0b5d2cfb51648c5'
SCORED = '8608b17c1bc8a703beb07680200689bb70827a610b03c965e4c6bcc72c52b36b'
SCRIPT = 'ed6b77ab827aacbe7b8424f26ff1adfc5cd7b6a4dec1ad700827ec9e6b2e5a7c'
READER = 'molsysmt.form.string_pdbqt_text.read_hydrated_poses'


def recipe():
    parts = re.findall(r'```python\n(.*?)\n```', BOOK.read_text(), re.S)
    assert len(parts) == 3
    workspace = {}
    for cell in parts:
        exec(compile(cell, str(BOOK), 'exec'), workspace)
    result, report = workspace['result'], workspace['report']
    assert bmt.audit_result(result.to_dict())['status'] == 'consistent'
    assert report['script_sha256'] == SCRIPT
    assert (report['raw_sha256'], report['scored_sha256']) == (RAW, SCORED)
    assert report['counts'] == dict(retained=3, displaced=1, unresolved=0)
    observed = []
    raw = result.provenance['backend_output']['autodock4']['output_projection']
    for pose, model in zip(report['poses'], raw['poses'], strict=True):
        assert pose['pose_id'] == 'pose_' + model['model_id']
        for site, original in zip(pose['sites'], model['sites'], strict=True):
            assert all(site[k] == v for k, v in original.items())
            assert not site['overlap_name_eligible']
            q = QuantityRecord.from_dict(site['map_affinity']).to_quantity(
                field='bindingmt.autodock4.water_affinity', unit='kcal/mol'
            )
            observed.append(
                (
                    pose['model_id'],
                    site['serial'],
                    site['provider_label'],
                    float(puw.get_value(q, to_unit='kcal/mol')),
                )
            )
    assert observed == [
        ('1', 13, 'STRONG', -0.92),
        ('1', 15, 'WEAK', -0.33),
        ('2', 13, 'WEAK', -0.42),
        ('2', 15, 'DISPLC', -0.20),
    ]
    return result, report


def artificial_control(script):
    """Challenge the pinned processor with a nonphysical name and grid test."""
    block = """MODEL 1
ROOT
ATOM      1  C   LIG A   1      -3.000   0.000   0.000  1.00  0.00     0.000 C
ATOM      2  W   LIG A   1      -3.000   0.000   0.000  1.00  0.00     0.000 W
ATOM      3  W   LIG A   1       3.000   0.000   0.000  1.00  0.00     0.000 W
ATOM      4 WAT  LIG A   1      -3.000   0.000   0.000  1.00  0.00     0.000 W
ATOM      5 WAT  LIG A   1       8.000   0.000   0.000  1.00  0.00     0.000 W
ATOM      6 WAT  LIG A   1      -6.400   0.000   0.000  1.00  0.00     0.000 W
ENDROOT
TORSDOF 0
ENDMDL
"""
    model = msm.form.string_pdbqt_text.read_hydrated_poses('pdbqt_text:' + block)[
        'report'
    ]['poses'][0]
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        payload = script.read_bytes()
        if sha256(payload).hexdigest() != SCRIPT:
            raise ValueError('Unexpected dry.py revision')
        (folder / 'dry.py').write_bytes(payload)
        (folder / 'receptor.pdbqt').write_text(
            'ATOM      1  C   ALA A   1       3.000   0.000   0.000  1.00  0.00     0.000 C\n'
        )
        (folder / 'W.map').write_text(
            'GRID_PARAMETER_FILE rec.gpf\nGRID_DATA_FILE rec.maps.fld\n'
            'MACROMOLECULE receptor.pdbqt\nSPACING 1.0\nNELEMENTS 12 12 12\nCENTER 0 0 0\n'
            + '-0.75\n'
            * 13**3
        )
        sites, _, _ = _run(folder, block.encode(), model, 30)
    observed = [(s['serial'], s['reason'], s['status']) for s in sites]
    print('Artificial control', observed)
    assert observed == [
        (2, 'ligand_overlap', 'unresolved'),
        (3, 'receptor_overlap', 'unresolved'),
        (4, 'water_map', 'retained'),
        (5, 'outside_map', 'unresolved'),
        (6, 'no_grid_sample', 'unresolved'),
    ]


def recording(result, expected, options):
    """Inspect provider calls inside a caller-owned operation, never a native parent."""
    import recorda

    print('Recorda', recorda.__file__, recorda.__version__)
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / 'caller.jsonl'
        with recorda.session('review', path=path):
            with recorda.call('review.before'):
                pass
            with recorda.call(
                'review.classify', profile='study', return_recorda=True
            ) as parent:
                observed = bmt.classify_water_sites(result, **options)
                parent.output('rows', sum(observed['counts'].values()))
            with recorda.call('review.after'):
                pass
        assert observed == expected
        view = recorda.inspect_operation(path, parent.operation_id)
        assert view == parent.record and view.status == 'succeeded'
        assert view.operations[0]['name'] == 'review.classify'
        children = view.operations[1:]
        assert all(op['name'].startswith('molsysmt.') for op in children)
        readers = [op for op in children if op['name'] == READER]
        assert len(readers) == 2
        for child in readers:
            reopened = recorda.inspect_operation(path, child['id'])
            assert (
                child['parent_id'] == parent.operation_id
                and reopened.status == 'succeeded'
            )
            assert reopened.operations[0] == child
        source = readers[-1]['outputs']['hydrated_pdbqt']
        assert source['source_sha256'] == RAW and source['n_output_structures'] == 2
        assert source['n_physical_atoms'] == 13 and source['n_sites_per_structure'] == 2
        print(
            'Reopened',
            len(children),
            'provider calls including',
            len(readers),
            'projections',
        )

        path = Path(tmp) / 'filtered.jsonl'
        policy = recorda.CapturePolicy(profiles=['molecular_conversion'], outputs=False)
        with recorda.session('rejection', path=path, capture_policy=policy):
            with recorda.call(
                'review.excluded', profile='study', return_recorda=True
            ) as excluded:
                try:
                    bmt.classify_water_sites(
                        result, **dict(options, water_map=options['dry_script'])
                    )
                except bmt.exceptions.ArgumentError as error:
                    assert error.extra['arg_name'] == 'water_map'
                else:
                    raise AssertionError('Changed map accepted')
        assert (
            excluded.record.status == 'excluded_by_policy'
            and excluded.operation_id is None
        )
        ops = recorda.inspect(path).operations
        assert len([op for op in ops if op['name'] == READER]) == 2
        assert all(op['status'] == 'succeeded' and op['outputs'] == {} for op in ops)
        print(
            'Rejected map after successful filtered provider calls. No native parent.'
        )


def main(folder):
    sys.modules['vina'] = None
    result, report = recipe()
    script = Path(os.environ['AD4_DRY_SCRIPT'])
    options = dict(
        dry_script=script,
        water_map=Path(os.environ['AD4_EXAMPLE']) / '1uw6_receptor.W.map',
    )
    original = result.to_dict()
    artificial_control(script)
    recording(result, report, options)
    reversed_order = bmt.classify_water_sites(
        result.rank_by('ad4', ascending=False), **options
    )
    assert [(p['pose_id'], p['rank']) for p in reversed_order['poses']] == [
        ('pose_1', 2),
        ('pose_2', 1),
    ]
    assert [p['sites'] for p in report['poses']] == [
        p['sites'] for p in reversed_order['poses']
    ]
    assert result.to_dict() == original
    folder.mkdir()
    (folder / 'sites.json').write_text(
        json.dumps(report, indent=2, allow_nan=False) + '\n'
    )
    print('Verified', report['scored_sha256'], 'without Vina')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep validation assertions enabled.')
    main(Path(sys.argv[1]))
