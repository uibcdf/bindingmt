"""Author actual emitted Site 0.5 controls once; preserve the original producers."""

import hashlib
import json
import subprocess
from pathlib import Path

import bindingmt as bmt
from bmt_test_support.footprint_site_case import declare, example_data, native_footprint
from bmt_test_support.pisa_case import RECORDS, verify_records


def build(destination):
    root = Path(__file__).resolve().parents[1]
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=False)
    for label, remapped in [('native', False), ('mapped', True)]:
        _, interface, footprint = native_footprint(remapped=remapped)
        interface.save(destination / f'I-{label}.json')
        footprint.save(destination / f'F-{label}.json')
        declare(footprint).save(destination / f'S-{label}.json')
    original = verify_records()
    for name in ['A', 'B', 'mixed']:
        footprint = bmt.ContactFootprint.read(
            RECORDS / f'F-{name}.json', experimental=True
        )
        site = declare(footprint)
        site.save(destination / f'S-reported-{name}.json')
        if name == 'mixed':
            site.with_definition(
                claim='A revised hypothesis over these same observed members',
                criterion={'kind': 'caller_interpretation'},
                reason='Retain original observations while revising their interpretation',
            ).save(destination / 'S-revised.json')
    manifest = {
        'scope': 'Actual public emitted experimental Site 0.5 records and native parents; no new original PISA execution or biological claim.',
        'bindingmt_base': subprocess.check_output(
            ['git', 'rev-parse', 'HEAD'], cwd=root, text=True
        ).strip(),
        'bindingmt_runtime_sha256': {
            str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted((root / 'bindingmt').rglob('*.py'))
        },
        'molsysmt_source': subprocess.check_output(
            ['git', 'rev-parse', 'HEAD'], cwd=root.parent / 'molsysmt', text=True
        ).strip(),
        'authoring_program_sha256': hashlib.sha256(
            Path(__file__).read_bytes()
        ).hexdigest(),
        'case_helper_sha256': hashlib.sha256(
            (root / 'bmt_test_support/footprint_site_case.py').read_bytes()
        ).hexdigest(),
        'original_native_input_sha256': hashlib.sha256(
            (example_data() / 'source.h5msm').read_bytes()
        ).hexdigest(),
        'original_reported_manifest_sha256': hashlib.sha256(
            (RECORDS / 'manifest.json').read_bytes()
        ).hexdigest(),
        'original_reported_files': original['files'],
        'independent_expectations': {
            'native_source_members': [2],
            'mapped_source_members': [2],
            'mapped_local_members': [0],
            'source_structure': 1,
            'mapped_local_structure': 0,
            'new_source_state': None,
        },
        'files': {
            p.name: hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(destination.glob('*.json'))
        },
        'producer_state': 'Recorded base plus exact actual runtime/author/helper bytes; new source is uncommitted at production time.',
    }
    (destination / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    return manifest
