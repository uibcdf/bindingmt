"""Check CCD heavy-atom maps without overwriting deposited chemistry."""

import json
import sys
from hashlib import sha256
from pathlib import Path

import molsysmt as msm
import numpy as np
import pyunitwizard as puw


def audit(folder, key, entry):
    code, _, name = key.split('/')
    raw = (folder / 'components' / (name + '.cif')).read_bytes()
    file = folder / 'crystals' / (code + '.cif')
    assert sha256(file.read_bytes()).hexdigest() == entry['sha256']
    system = msm.convert(str(file), to_form='molsysmt.MolSys', get_missing_bonds=False)
    ligand = entry['ligand_indices']
    result = {}
    for program in ('tables', 'CACTVS', 'OpenEye OEToolkits'):
        options = (
            dict(method='ccd_tables')
            if program == 'tables'
            else dict(method='ccd_canonical_descriptor', descriptor_program=program)
        )
        table = msm.physchem.get_chemical_template(
            name, source=raw, hydrogen_policy='stored_counts', **options
        )
        result[program] = assess(system, ligand, table, raw)
    return result


def assess(system, ligand, table, raw):
    result = dict(ccd_sha256=sha256(raw).hexdigest())
    assert result['ccd_sha256'] == table['report']['source']['definition_sha256']
    result['source_status'] = table['report']['status']
    result['source_issues'] = table['report']['issues']
    descriptor = table['report']['descriptor']
    if descriptor:
        result['descriptor'] = {
            key: descriptor[key]
            for key in (
                'n_graph_matches',
                'n_compatible_matches',
                'search_complete',
                'assignment_consensus_complete',
                'chemistry_conflicts',
                'stereo_disagreements',
            )
            if key in descriptor
        }
    template = table['template']
    if template is None:
        return dict(result, status='no_template')
    mapping = msm.topology.get_atom_name_correspondence(
        template, reference_molecular_system=system, reference_selection=ligand
    )
    result['template_to_deposit'] = mapping.tolist()
    if len(mapping) != len(ligand) or len(mapping) != msm.get(template, n_atoms=True):
        return dict(result, status='incomplete_map')
    assert sorted(mapping[:, 1]) == sorted(ligand)
    kwargs = dict(
        selection=ligand,
        template=template,
        atom_correspondence=mapping,
        template_provenance=table['template_provenance'],
        connectivity_policy='require_same_graph',
    )
    report = msm.physchem.assess_chemical_template(system, **kwargs)
    result.update(
        status=report['status'],
        coverage={k: report['coverage'][k] for k in ('graph', 'boundary', 'atom_map')},
        issues=report['issues'],
        n_assignments=len(report['assigned_fields']),
    )
    if result['source_status'] == 'constructed' and report['status'] == 'compatible':
        applied = msm.physchem.apply_chemical_template(system, **kwargs)
        assert not applied['report']['added_bonds']
        copy = applied['molecular_system']
        np.testing.assert_array_equal(
            puw.get_value(msm.get(system, coordinates=True), to_unit='nm'),
            puw.get_value(msm.get(copy, coordinates=True), to_unit='nm'),
        )
        assert not msm.physchem.assess_chemical_template(copy, **kwargs)[
            'assigned_fields'
        ]
        readiness = msm.physchem.get_chemical_readiness(copy, selection=ligand)
        result['copied_fields'] = {
            k: v['status'] for k, v in readiness['fields'].items()
        }
    return result


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep validation assertions enabled.')
    originals = json.loads(
        (Path(__file__).resolve().parent / 'intake.json').read_bytes()
    )
    report = {}
    for key, item in originals.items():
        row = audit(Path(sys.argv[1]), key, item)
        print(
            key,
            [(program, v['source_status'], v['status']) for program, v in row.items()],
        )
        report[key] = row
    Path(sys.argv[2]).write_text(
        json.dumps(
            report, indent=2, allow_nan=False, default=lambda item: item.tolist()
        )
        + '\n'
    )
