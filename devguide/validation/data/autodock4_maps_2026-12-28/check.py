"""Replay the two cookbook examples and check the external engine on pinned inputs."""

import argparse
import json
import re
import runpy
from contextlib import chdir
from hashlib import sha256
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory

import numpy as np
import pyunitwizard as puw
from pyunitwizard.record import QuantityRecord

import bindingmt as bmt

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
BOOKS = ROOT / 'examples/binding_cases'


def run_cells(name, scope):
    path = BOOKS / name
    blocks = re.findall(r'```python\n(.*?)\n```', path.read_text(), re.S)
    assert len(blocks) == 3
    for block in blocks:
        exec(compile(block, str(path), 'exec'), scope)


def save(path, record):
    path.write_text(json.dumps(record, indent=2, allow_nan=False) + '\n')


def replay(output):
    output.mkdir()
    scope = {}
    run_cells('autodock4_maps.md', scope)
    report = scope['report']
    assert report['sha256_status'] == 'matched' and len(report['map_types']) == 18
    assert report['grid']['shape'] == [41, 41, 41]
    assert report['grid']['samples_per_map'] == 68921
    assert [
        puw.get_value(scope['grid_length'](k), to_unit='angstrom').tolist()
        for k in ('center', 'size')
    ] == [[83.64, 69.684, -10.124], [15.0, 15.0, 15.0]]
    save(output / 'maps.json', report)

    # Use an isolated copy. The earlier driver writes probe.pdbqt in its cwd.
    with TemporaryDirectory(dir=output) as tmp:
        work = Path(tmp)
        for name in report['sha256']:
            copyfile(scope['folder'] / name, work / name)
        partner = '1uw6_ligand.pdbqt'
        copyfile(scope['folder'] / partner, work / partner)
        assert sha256((work / partner).read_bytes()).hexdigest() == (
            'd4f80a938e3348c537d98770d7b65ec20908025275c55b24c61448e97565d5ac'
        )
        verified = bmt.validate_autodock4_maps(
            work / report['map_prefix'],
            receptor_pdbqt=work / report['receptor_pdbqt'],
            ligand_types=report['ligand_types'],
            hydrated=True,
            expected_sha256=scope['expected'],
        )
        assert verified == report
        with chdir(work):
            driver = HERE.parent / 'hydrated_vina_2026-12-28/native.py'
            runpy.run_path(str(driver))['run']()
            assert sha256(Path('probe.pdbqt').read_bytes()).hexdigest() == (
                'dd6621344aaded47e8e8d9f77816077ac0b6325a5726cd4dd0b5d2cfb51648c5'
            )
    print('External AD4 output matches the original 1UW6 engine check.')

    run_cells('water_probe.md', scope)
    observations = scope['observations']
    counts = []
    for text in scope['records']:
        record = json.loads(text)
        prov = record['provenance']
        assert (
            prov['backend_artifacts']['receptor']['sha256']
            == report['sha256'][report['receptor_pdbqt']]
        )
        assert bmt.audit_result(record)['status'] == 'consistent'
        (output / f'probe-{prov["seed"]}.json').write_text(text + '\n')
        counts.append(len(record['poses']))
    groups = [[list(observations[i]) for i in group] for group in scope['members']]
    assert sorted(i for group in scope['members'] for i in group) == list(
        range(len(observations))
    )
    all_seeds = sum(len({seed for seed, _ in group}) == 3 for group in groups)
    assert counts == [2, 5, 4] and all_seeds == 2
    assert scope['distances'].shape == (7, 7)
    points = scope['points'][0]
    assert (
        points.shape == (6, 3)
        and np.isfinite(puw.get_value(points, to_unit='nm')).all()
    )
    save(
        output / 'candidates.json',
        dict(
            scope='single_water_probe_smoke_test',
            poses_per_search=counts,
            member_seed_and_pose=groups,
            centers=QuantityRecord.from_quantity(
                points, field='bindingmt.water_probe.centers'
            ).to_dict(),
            cutoffs=QuantityRecord.from_quantity(
                puw.quantity([0.5, 1.6], 'angstrom'),
                field='bindingmt.water_probe.cutoffs',
            ).to_dict(),
        ),
    )
    print(
        'Probe counts',
        counts,
        'final centers',
        len(groups),
        'all three seeds',
        all_seeds,
    )


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('output', type=Path)
    replay(parser.parse_args().output.resolve())
