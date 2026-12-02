"""Compare single-point AMBER outputs and an OpenMM run with the frozen reference."""

import json
import re
import sys
from math import isclose
from pathlib import Path

import pyunitwizard as puw

HERE = Path(__file__).resolve().parent
MM_TERMS = ('BOND', 'ANGLE', 'DIHED', 'VDWAALS', 'EEL', '1-4 VDW', '1-4 EEL')
ROLES = ('complex', 'receptor', 'ligand')


def delta(rows, key):
    return rows['complex'][key] - rows['receptor'][key] - rows['ligand'][key]


def sander_terms(path):
    text = path.read_text().split('FINAL RESULTS')[1]
    pattern = (
        r'(1-4 VDW|1-4 EEL|EGB|BOND|ANGLE|DIHED|VDWAALS|EEL|RESTRAINT)\s*=\s*([-\d.]+)'
    )
    items = re.findall(pattern, text)
    raw = {k: float(v) for k, v in items}
    assert len(raw) == len(items) and set(raw) == {*MM_TERMS, 'EGB', 'RESTRAINT'}
    assert raw['RESTRAINT'] == 0.0
    return raw


def kj(kcal):
    return puw.get_value(
        puw.quantity(kcal, 'kcal/mol'), to_unit='kJ/mol', value_type=float
    )


def compare(openmm_path, sander_directory):
    limits = json.loads((HERE / 'prescription.json').read_text())[
        'absolute_tolerances_kJ_per_mol'
    ]
    reference = json.loads((HERE / 'openmm.json').read_text())
    run = json.loads(openmm_path.read_text())
    assert run['unit'] == reference['unit'] == 'kJ/mol'
    assert set(run['roles']) == set(ROLES)
    assert (
        run['complex_minus_receptor_minus_ligand'].keys()
        == reference['complex_minus_receptor_minus_ligand'].keys()
    )
    for role, row in run['roles'].items():
        assert row.keys() == reference['roles'][role].keys()
        for term, energy in row.items():
            assert isclose(
                energy,
                reference['roles'][role][term],
                rel_tol=0,
                abs_tol=limits['openmm_reference_replay_role'],
            ), (role, term)
    for term, energy in run['complex_minus_receptor_minus_ligand'].items():
        assert isclose(
            energy,
            reference['complex_minus_receptor_minus_ligand'][term],
            rel_tol=0,
            abs_tol=limits['openmm_reference_replay_difference'],
        ), term
    raw = {role: sander_terms(sander_directory / f'{role}.out') for role in ROLES}
    amber = {
        role: {'mm': kj(sum(terms[k] for k in MM_TERMS)), 'polar_gb': kj(terms['EGB'])}
        for role, terms in raw.items()
    }
    offsets = {
        role: {k: v - run['roles'][role][k] for k, v in row.items()}
        for role, row in amber.items()
    }
    amber_delta = {k: delta(amber, k) for k in ('mm', 'polar_gb')}
    delta_offsets = {k: v - delta(run['roles'], k) for k, v in amber_delta.items()}
    assert all(
        abs(offset) <= limits['sander_mm_and_polar_each_role']
        for row in offsets.values()
        for offset in row.values()
    )
    assert all(
        abs(v) <= limits['sander_mm_and_polar_each_difference']
        for v in delta_offsets.values()
    )
    residual = delta(run['roles'], 'mm') - run['independent_cross_pairs']['mm']
    torsion_delta = 0.0
    for role in ('receptor', 'ligand'):
        changed = run['changed_torsions'][role]
        for label, sign in (('complex', 1), ('partner', -1)):
            assert len(changed[label]) == 2 and all(
                row['improper'] for row in changed[label]
            )
            torsion_delta += sign * sum(
                row['energy_kJ_per_mol'] * row['multiplicity'] for row in changed[label]
            )
    pair_limit = limits['cross_pair_sum_delta_mm']
    assert abs(residual) > pair_limit and run['passes_cross_pair_check'] is False
    assert abs(residual - torsion_delta) <= pair_limit
    return {
        'amber_printed_kcal_per_mol': raw,
        'amber_kJ_per_mol': amber,
        'amber_signed_differences_kJ_per_mol': amber_delta,
        'amber_minus_openmm_kJ_per_mol': offsets,
        'amber_minus_openmm_signed_differences_kJ_per_mol': delta_offsets,
        'cross_pair_residual_kJ_per_mol': residual,
        'attributed_to_changed_torsions_kJ_per_mol': torsion_delta,
        'inherited_endpoint_disposition': 'reject_published_partners',
    }


if __name__ == '__main__':
    print(
        json.dumps(
            compare(*(Path(arg) for arg in sys.argv[1:])), indent=2, allow_nan=False
        )
    )
