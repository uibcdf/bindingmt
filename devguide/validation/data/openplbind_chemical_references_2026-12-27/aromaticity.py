"""Join MolSysMT #802 diagnostics to the saved XR7 contacts, without preparing a state."""

import argparse
import json
from collections import Counter
from hashlib import sha256
from pathlib import Path

import molsysmt as msm

import bindingmt as bmt

CCD = '5fe79981ba6e0d2c8c6607ff1ab057a21dfee96a258ae4901d58353201b564a1'
PREFLIGHT = 'cb17cf9a3d827a07c59176f981a78233e9c145c4fcf78e86a04896521490d896'
RECORDS = '3121e125362644d8390815bb829a9dec03a5f50a2863218f1e4e248bb6317104'


def disagreements(report):
    descriptor = report['descriptor']
    detail = descriptor.get('chemistry_conflicts')
    if detail is None or detail['witnesses_truncated']:
        raise ValueError('Need a complete MolSysMT #802 report for XR7')
    assert report['status'] == 'conflict' and descriptor['search_complete']
    assert (
        descriptor['n_graph_matches'] == 8 and descriptor['n_compatible_matches'] == 0
    )
    assert detail['matches_by_field'] == {'atom_is_aromatic': 8}
    rows = {}
    for witness in detail['witnesses']:
        row = witness['source_index']
        assert witness['axis'] == 'atom' and witness['field'] == 'atom_is_aromatic'
        assert witness['source_origin'] == 'ccd_table'
        assert witness['source_value'] is False
        assert witness['descriptor_value'] is witness['sanitized_ccd_value'] is True
        if row in rows or witness['n_matches'] != descriptor['n_graph_matches']:
            raise ValueError(
                'Expected a single witness per CCD row covering every match'
            )
        rows[row] = witness['source_atom_id']
    assert len(rows) == 8
    return rows


def compare(data):
    chemistry = data / 'openplbind-chemical-references-20261227'
    raw = (chemistry / 'XR7.cif').read_bytes()
    prior = (chemistry / '7la9.json').read_bytes()
    records = (data / 'openplbind-7la9-20261227/records.json').read_bytes()
    assert sha256(raw).hexdigest() == CCD and sha256(prior).hexdigest() == PREFLIGHT
    assert sha256(records).hexdigest() == RECORDS
    checked = json.loads(prior)
    original = json.loads(records)
    assert checked['records'] == RECORDS and checked['ligand']['ccd'] == CCD
    by_row = {a['ccd_row']: a for a in checked['ligand']['mapping']}
    assert len(by_row) == 61
    results = []
    for spec in checked['ligand']['descriptors']:
        report = msm.physchem.get_chemical_template(
            'XR7',
            source=raw,
            method='ccd_canonical_descriptor',
            descriptor_program=spec['program'],
            hydrogen_policy=spec['hydrogens'],
        )['report']
        assert report['descriptor']['program_version'] == spec['version']
        results.append(disagreements(report))
    assert len(results) == 4 and all(r == results[0] for r in results)

    counts = {}
    for k in ('C', 'E', 'dimer', 'waters', 'EDO', 'ions'):
        interface = bmt.BindingInterface.from_dict(
            original['interfaces'][k], experimental=True
        )
        calc = interface.contact_calculation
        assert calc['context']['source_id'] == original['source']['id']
        counts[k] = Counter(j for _, j in calc['local_pairs'])
    assert counts['dimer'] == counts['C'] + counts['E']
    rows = []
    for row, name in sorted(results[0].items()):
        r = by_row[row]
        j = r['assembly']
        observed = original['atoms'][j]
        assert name == r['name'] == observed['atom_name']
        assert observed['chain_id'] == 'R' and observed['index'] == r['source']
        rows.append(dict(**r, pairs={k: v[j] for k, v in counts.items()}))
    return rows


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data', type=Path)
    print(json.dumps(compare(parser.parse_args().data), allow_nan=False, indent=2))
