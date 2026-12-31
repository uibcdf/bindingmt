"""Reopen four previously classified captures with the Vina module disabled."""

import gzip
import json
import sys
from pathlib import Path

sys.modules['vina'] = None
import bindingmt as bmt  # noqa: E402


def read(path):
    data = path.read_bytes()
    return json.loads(gzip.decompress(data) if path.suffix == '.gz' else data)


def replay(data):
    ie = data / 'iep-transfer-20261229'
    sc = data / 'water-screen-20261231/results'
    runs = {
        '1UW6-123': dict(
            result=bmt.DockingResult.from_dict(
                read(data / 'ad4-adapter-20261229/results/hydrated.json.gz')
            ),
            classification=read(data / 'water-sites-20261229/results/sites.json'),
            screen=read(sc / '1UW6-123.json'),
        )
    }
    ligand = read(ie / 'analysis/ligand.json')['hydrated']
    for seed in ('123', '124', '125'):
        name = '1IEP-' + seed
        runs[name] = dict(
            result=bmt.DockingResult.from_dict(
                read(ie / f'results/hydrated-{seed}.json.gz')
            ),
            classification=read(ie / f'analysis/classification-{seed}.json'),
            screen=read(sc / f'{name}.json'),
            evaluation=read(ie / f'analysis/water-{seed}.json'),
            ligand_evaluation=ligand[seed],
        )
    result = bmt.compare_water_docking(runs)
    for key, row in result['runs'].items():
        print(key, row['counts'], [m['ligand'] for m in row['poses']])
    return result


if __name__ == '__main__':
    Path(sys.argv[2]).write_text(
        json.dumps(replay(Path(sys.argv[1])), indent=2, allow_nan=False) + '\n'
    )
