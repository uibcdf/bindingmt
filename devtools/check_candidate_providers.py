"""Check the eight staged providers of the BindingMT site and viewer candidate.

Run from the source or wheel interpreter. The expected versions and digests
come from the clean, pinned provider metadata step, never the running imports.
"""

import argparse
import json
from hashlib import sha256
from importlib import import_module, metadata
from pathlib import Path

PROVIDERS = (
    'ackredit',
    'argdigest',
    'depdigest',
    'pharmacophoremt',
    'pyunitwizard',
    'recorda',
    'smonitor',
    'topomt',
)


def inspect_provider(name, expected):
    module = import_module(name)
    distribution = metadata.distribution(name)
    path = Path(module.__file__).resolve()
    root = Path(distribution.locate_file('')).resolve()
    # Recorda declares its version directly in its initializer.
    version_file = path if name == 'recorda' else path.with_name('_version.py')
    observed = {
        'module': getattr(module, '__version__', None),
        'distribution': distribution.version,
        'version_file_sha256': sha256(version_file.read_bytes()).hexdigest(),
        'metadata_sha256': sha256(
            (distribution.read_text('METADATA') or '').encode()
        ).hexdigest(),
    }
    errors = []
    if path != root / name / '__init__.py':
        errors.append('different_distribution_root')
    for key in ('module', 'distribution'):
        if observed[key] != expected['version']:
            errors.append(key + '_version')
    for key in ('version_file_sha256', 'metadata_sha256'):
        if observed[key] != expected[key]:
            errors.append(key)
    return {**observed, 'errors': errors}


def check_providers(pins):
    if set(pins) != set(PROVIDERS):
        raise ValueError('Expected exactly the eight staged BindingMT providers')
    results = {}
    for name in PROVIDERS:
        try:
            results[name] = inspect_provider(name, pins[name])
        except Exception as exc:
            # An unusable optional provider must not hide the other mismatches.
            results[name] = {'errors': [f'{type(exc).__name__}: {exc}']}
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pins', type=Path)
    args = parser.parse_args()
    results = check_providers(json.loads(args.pins.read_bytes()))
    print(json.dumps(results, indent=2))
    return int(any(row['errors'] for row in results.values()))


if __name__ == '__main__':
    raise SystemExit(main())
