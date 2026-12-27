"""Exercise the receipt comparisons independently of the outer inventory hashes."""

import argparse
import json
import runpy
from pathlib import Path
from shutil import copytree
from tempfile import TemporaryDirectory
from xml.etree import ElementTree

CHECK = runpy.run_path(str(Path(__file__).with_name('verify.py')))


def duplicate_case(raw):
    tree = ElementTree.fromstring(raw)
    first, second, *_ = tree.iter('testcase')
    second.set('name', first.get('name'))
    return ElementTree.tostring(tree)


def replace_field(*keys, value):
    def alter(raw):
        doc = json.loads(raw)
        parent = doc
        for key in keys[:-1]:
            parent = parent[key]
        parent[keys[-1]] = value
        return json.dumps(doc).encode()

    return alter


def check_refusals(root):
    CHECK['verify'](root)
    review = root / CHECK['REVIEW']
    run = CHECK['read'](review / 'run.json')
    prior = root / CHECK['LAB']['SOURCE']
    candidate = root / CHECK['INTEGRATED']['FIX'] / 'evidence'
    pins = CHECK['read'](candidate / 'pins.json')
    with TemporaryDirectory() as temp:
        evidence = copytree(review / 'evidence', Path(temp) / 'evidence')

        def tests():
            CHECK['check_tests'](candidate, evidence, run['sdk'])

        def studies():
            CHECK['check_studies'](evidence, pins)

        def reference():
            CHECK['check_reference'](
                evidence,
                prior,
                run['parents'][prior.name],
                pins['bindingmt']['version'],
            )

        def reject(check, name, change):
            path = evidence / name
            raw = path.read_bytes()
            path.write_bytes(change(raw))
            try:
                check()
            except AssertionError:
                pass
            else:
                raise AssertionError(f'Accepted changed {name}')
            finally:
                path.write_bytes(raw)

        reject(tests, 'source.xml', duplicate_case)
        reject(
            tests,
            'wheel-cases.json',
            replace_field('origins', 'bindingmt', value='source/bindingmt/__init__.py'),
        )
        reject(tests, 'wheel.jsonl', lambda _: (evidence / 'h5.jsonl').read_bytes())
        reject(tests, 'h5-cases.json', replace_field('files', value=718))
        reject(
            studies,
            'extended.json',
            replace_field('received', 'E1', 'vina_fixed', 'values', 0, value=-6),
        )
        reject(
            studies,
            'extended.json',
            replace_field(
                'received', 'E2', 'outcomes', 1, 'api_status', value='success'
            ),
        )
        reject(
            studies,
            'extended.json',
            replace_field('received', 'E3', 'positional_matrix_nm', 0, 1, value=0),
        )
        reject(
            studies,
            '1iep.json',
            replace_field('checks', 'reference', 'near_native', value=0),
        )
        reject(studies, '1iep.json', replace_field('new_searches', value=1))
        reject(
            reference,
            'received/gb/endpoint.json',
            replace_field('structure_indices', 0, value=1),
        )
        reject(
            reference,
            'source-gb/comparison.json',
            replace_field('negative_contexts_created', value=1),
        )
        tests()
        studies()
        reference()
        print('Rejected 11 altered records and verified the restored copies.')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Verification requires assertions.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('local_data', type=Path)
    check_refusals(parser.parse_args().local_data.resolve())
