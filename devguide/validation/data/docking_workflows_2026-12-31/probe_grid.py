"""Vary Vina effort and the pose cap independently on one frozen probe."""

import argparse
import base64
import gzip
import importlib.util
import json
import re
import sys
from hashlib import sha256
from itertools import product
from pathlib import Path

import molsysmt as msm
import pyunitwizard as puw
from pyunitwizard.record import QuantityRecord

import bindingmt as bmt

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / 'water_probes_2026-12-28'
BOOK = HERE.parents[3] / 'examples/binding_cases/water_probe.md'
SEEDS = (123, 124, 125)
GRID = tuple(product((1, 20), (5, 20)))
PROBE = 'f4c99e0855527d2f5b55ce8fd606c1bef204aa6292eb29343936f3ce613124ae'


def search(receptor, output):
    source = BOOK.read_bytes()
    assert (
        sha256(source).hexdigest()
        == '40932b89a802302a598eebdff834ae07d2af576b980971832efbae5d25432560'
    )
    common = json.loads((OLD / 'sites.json').read_bytes())['conditions']
    assert sha256(receptor.read_bytes()).hexdigest() == common['receptor_sha256']
    ns = {}
    block = re.findall(r'```python\n(.*?)\n```', source.decode(), re.S)[0]
    exec(compile(block, str(BOOK), 'exec'), ns)
    # The current producer identifies itself in the metadata remarks.
    raw = (
        receptor.parents[5] / 'ad4-maps-20261228/searches/probe-123.json'
    ).read_bytes()
    assert (
        sha256(raw).hexdigest()
        == '8ec3bcc70a3b35eedbf720d6c902e7a7b66d2893b550e6e6ed4ce0b6f4d39739'
    )
    record = json.loads(raw)
    original = base64.b64decode(
        record['provenance']['backend_artifacts']['partner']['content_base64']
    )
    fresh = ns['probe'].to_pdbqt().encode()
    assert fresh[fresh.index(b'ROOT\n') :] == original[original.index(b'ROOT\n') :]
    print('fresh SHA-256', sha256(fresh).hexdigest())
    assert all(
        line.startswith(b'REMARK ')
        for line in fresh[: fresh.index(b'ROOT\n')].splitlines()
    )
    assert all(
        line.startswith(b'REMARK ')
        for line in original[: original.index(b'ROOT\n')].splitlines()
    )
    assert (
        original.replace(
            common['versions']['molsysmt_version'].encode(), msm.__version__.encode()
        )
        == fresh
    )
    assert sha256(fresh).hexdigest() == PROBE
    common['partner_sha256'] = PROBE
    probe = ns['probe']
    problem = bmt.DockingProblem(
        receptor=receptor,
        partner=probe,
        search_domain=bmt.BoxRegion.from_dict(common['search_domain']),
        metadata={'receptor_state_id': common['receptor_state_id']},
    )
    output.mkdir()
    for effort, cap in GRID:
        for seed in SEEDS:
            path = output / f'{effort}-{cap}-{seed}.json.gz'
            protocol = bmt.VinaProtocol(
                cpu=1,
                seed=seed,
                exhaustiveness=effort,
                n_poses=cap,
                scoring='vina',
                capture_backend_inputs=True,
            )
            result = bmt.dock(problem, protocol)
            for role in ('receptor', 'partner'):
                assert (
                    result.provenance['backend_artifacts'][role]['sha256']
                    == common[role + '_sha256']
                )
            path.write_bytes(
                gzip.compress(
                    json.dumps(result.to_dict(), allow_nan=False).encode(), mtime=0
                )
            )
            print(path.name, len(result), result.provenance['elapsed_seconds'])


def references(receptor, pdb, common):
    spec = importlib.util.spec_from_file_location('probe_references', OLD / 'check.py')
    old = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(old)
    assert sha256(receptor.read_bytes()).hexdigest() == common['receptor_sha256']
    ref = msm.convert(str(receptor), to_form='molsysmt.MolSys')
    box = bmt.BoxRegion.from_dict(common['search_domain'])
    anchors = {
        label: i
        for i, (label, d) in enumerate(
            zip(old.labels(ref), old.radial(ref, box.center), strict=True)
        )
        if label[-1] == 'CA' and d <= 10
    }
    assert len(anchors) == 24
    structures = {}
    for code, (digest, ligand) in old.FILES.items():
        path = pdb / (code + '.pdb')
        assert sha256(path.read_bytes()).hexdigest() == digest
        system, ids, info = old.crystal(
            path, ligand, ref, anchors, box, common['backend_box']
        )
        assert (
            info['waters']
            == json.loads((OLD / 'crystals.json').read_text())['models'][code]['waters']
        )
        structures[code] = (system, ids)
    return old.comparison, structures


def analyze(receptor, pdb, saved):
    sys.modules['vina'] = None
    common = json.loads((OLD / 'sites.json').read_bytes())['conditions']
    compare, models = references(receptor, pdb, common)
    observations = []
    common['partner_sha256'] = PROBE
    for effort, cap in GRID:
        results = []
        for seed in SEEDS:
            data = json.loads(
                gzip.decompress((saved / f'{effort}-{cap}-{seed}.json.gz').read_bytes())
            )
            result = bmt.DockingResult.from_dict(data)
            params = result.protocol_info['parameters']
            assert (params['exhaustiveness'], params['n_poses'], params['seed']) == (
                effort,
                cap,
                seed,
            )
            results.append(result)
        report = bmt.summarize_water_probes(results)
        for key in ('receptor_sha256', 'partner_sha256', 'backend_box'):
            assert report['conditions'][key] == common[key]
        centers = QuantityRecord.from_dict(report['centers']).to_quantity(
            field='bindingmt.water_probe.centers', unit='angstrom'
        )
        matches = {}
        for code, (system, ids) in models.items():
            row = compare(
                centers[None, :, :], system, ids, puw.quantity(1.5, 'angstrom')
            )
            matches[code] = dict(
                oxygens=[ids[p['water']] for p in row['matches']] if ids else None,
                unmatched=row['unmatched_sites'],
                missed=row['unmatched_waters'],
            )
        item = dict(
            exhaustiveness=effort,
            cap=cap,
            seeds=SEEDS,
            returned=[len(r) for r in results],
            sites=len(report['sites']),
            all_seeds=sum(s['n_seeds'] == 3 for s in report['sites']),
            matches=matches,
        )
        print(item)
        observations.append(item)
    return observations


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep validation assertions enabled.')
    parser = argparse.ArgumentParser()
    parser.add_argument('receptor', type=Path)
    parser.add_argument('pdb', type=Path)
    parser.add_argument('saved', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--search', action='store_true')
    args = parser.parse_args()
    if args.search:
        search(args.receptor, args.saved)
    measured = analyze(args.receptor, args.pdb, args.saved)
    args.output.write_text(json.dumps(measured, indent=2) + '\n')
