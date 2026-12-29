"""Repeat the saved searches with increased Vina search effort and output cap."""

import argparse
import json
import re
from hashlib import sha256
from pathlib import Path

import bindingmt as bmt

HERE = Path(__file__).resolve().parent
BOOK = HERE.parents[3] / 'examples/binding_cases/water_probe.md'


def run(receptor, output):
    previous = json.loads((HERE / 'sites.json').read_text())
    common = previous['conditions']
    assert sha256(receptor.read_bytes()).hexdigest() == common['receptor_sha256']
    source = BOOK.read_bytes()
    assert (
        sha256(source).hexdigest()
        == '40932b89a802302a598eebdff834ae07d2af576b980971832efbae5d25432560'
    )
    block = re.findall(r'```python\n(.*?)\n```', source.decode(), re.S)[0]
    scope = {}
    exec(compile(block, str(BOOK), 'exec'), scope)
    problem = bmt.DockingProblem(
        receptor=receptor,
        partner=scope['probe'],
        search_domain=bmt.BoxRegion.from_dict(common['search_domain']),
        metadata={'receptor_state_id': common['receptor_state_id']},
    )
    output.mkdir()
    results = []
    for seed in previous['seeds']:
        protocol = bmt.VinaProtocol(
            cpu=1,
            seed=seed,
            exhaustiveness=20,
            n_poses=20,
            scoring='vina',
            capture_backend_inputs=True,
        )
        record = bmt.dock(problem, protocol).to_dict()
        for role in ('receptor', 'partner'):
            assert (
                record['provenance']['backend_artifacts'][role]['sha256']
                == common[role + '_sha256']
            )
        print(seed, len(record['poses']))
        text = json.dumps(record, allow_nan=False) + '\n'
        (output / f'probe-{seed}.json').write_text(text)
        results.append(bmt.DockingResult.from_dict(json.loads(text)))
    summary = bmt.summarize_water_probes(results)
    print('overlaps', summary['n_overlap_clusters'], 'sites', len(summary['sites']))
    print('seed counts', [s['n_seeds'] for s in summary['sites']])
    (output / 'expanded.json').write_text(json.dumps(summary, indent=2) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('receptor', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    run(args.receptor, args.output)
