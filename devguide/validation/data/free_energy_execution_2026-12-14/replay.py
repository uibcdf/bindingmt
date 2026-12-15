"""Replay the two query modes on one selected OpenMM platform via BindingMT."""

import argparse
import json
from hashlib import sha256
from math import fsum
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter
from zipfile import ZipFile

from bindingmt.free_energy import MMGBSAResult, estimate_mm_gbsa

DATA = Path(__file__).resolve().parents[1]
ROLES = ('complex', 'receptor', 'ligand')
TERMS = ('mm', 'gbsa', 'total')
ORDER = [3, 0, 2, 1]


def extract(name, expected, files, target):
    path = DATA / f'free_energy_lysozyme_{name}_2026-12-02' / f'{name}.zip'
    if sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(path)
    with ZipFile(path) as archive:
        for file in files:
            archive.extract(file, target)


def run(folder, output, device_index):
    paths = {role: folder / f'{role}.prmtop' for role in ROLES}
    extract(
        'positive',
        '4eb20c74b158587f86264d52338f933a5b80e9bd320f67abd69c1eb9c21eb462',
        [path.name for path in paths.values()],
        folder,
    )
    extract(
        'relaxation',
        '13e6694a0e5a73ad086b7744608d850ea42775f5486db7a38416efc404784725',
        ['series.h5msm', 'preparation.json', 'reference-frames.json'],
        folder,
    )
    carrier = folder / 'series.h5msm'
    preparation = json.loads((folder / 'preparation.json').read_bytes())
    reference = json.loads((folder / 'reference-frames.json').read_bytes())
    if reference['unit'] != 'kJ/mol' or reference['platform'] != 'Reference':
        raise ValueError('Wrong reference profile.')
    gold = {row['structure_index']: row['roles'] for row in reference['structures']}
    platform = 'Reference' if device_index is None else 'CUDA'
    role_limit, signed_limit = (1e-6, 1e-6) if platform == 'Reference' else (0.03, 0.01)
    output.mkdir()
    rows = []
    for mode in ('decomposed', 'grouped'):
        start = perf_counter()
        result = estimate_mm_gbsa(
            carrier,
            topologies=paths,
            preparation=preparation,
            structure_indices=ORDER,
            population='p-xylene minimization checkpoints, state 0',
            experimental=True,
            platform=platform,
            device_index=device_index,
            energy_query=mode,
        )
        elapsed = perf_counter() - start
        path = output / f'{mode}.json'
        result.save(path)
        reopened = MMGBSAResult.read(path, experimental=True)
        reopened.verify_inputs(carrier, topologies=paths)
        record = reopened.to_dict()
        if (
            record != result.to_dict()
            or record['format_version'] != '0.3'
            or record['evaluator']['platform'] != platform
            or record['evaluator']['energy_query'] != mode
            or record['structure_indices'] != ORDER
        ):
            raise ValueError('Unexpected execution or detached result.')
        role_errors, signed_errors = [], []
        for row in record['frames']:
            roles = gold[row['structure_index']]
            for term in TERMS:
                role_errors.extend(
                    abs(row['systems'][role][term] - roles[role][term])
                    for role in ROLES
                )
                signed = fsum(
                    (
                        roles['complex'][term],
                        -roles['receptor'][term],
                        -roles['ligand'][term],
                    )
                )
                signed_errors.append(abs(row['difference'][term] - signed))
        receipt = {
            'platform': platform,
            'energy_query': mode,
            'elapsed_seconds': elapsed,
            'endpoint_sha256': sha256(path.read_bytes()).hexdigest(),
            'errors': {
                'unit': 'kJ/mol',
                'max_role': max(role_errors),
                'max_signed': max(signed_errors),
                'role_limit': role_limit,
                'signed_limit': signed_limit,
            },
            'passed': max(role_errors) <= role_limit
            and max(signed_errors) <= signed_limit,
        }
        print(json.dumps(receipt), flush=True)
        rows.append(receipt)
    (output / 'receipt.json').write_text(
        json.dumps(rows, allow_nan=False, indent=2) + '\n'
    )
    if not all(row['passed'] for row in rows):
        raise ValueError('Reference comparison outside the declared limits.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument(
        '--device-index', type=int, help='Use CUDA double on this logical device.'
    )
    args = parser.parse_args()
    with TemporaryDirectory() as scratch:
        run(Path(scratch), args.output, args.device_index)
