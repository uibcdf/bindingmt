"""Check the evidence needed to link CCD disagreements to the 7LA9 footprint."""

import runpy
from pathlib import Path

import pytest

SCRIPTS = (
    Path(__file__).resolve().parents[2]
    / 'devguide/validation/data/openplbind_chemical_references_2026-12-27'
)
case802 = runpy.run_path(str(SCRIPTS / 'aromaticity.py'))


@pytest.mark.parametrize('detail', [None, {'witnesses_truncated': True}])
def test_absent_or_partial_diagnostics_cannot_identify_affected_contacts(detail):
    report = {'descriptor': {'chemistry_conflicts': detail}}
    with pytest.raises(ValueError, match='complete MolSysMT'):
        case802['disagreements'](report)


def test_one_mapping_cannot_speak_for_all_eight():
    detail = {
        'witnesses_truncated': False,
        'matches_by_field': {'atom_is_aromatic': 8},
        'witnesses': [
            dict(
                axis='atom',
                field='atom_is_aromatic',
                source_index=3,
                source_atom_id='C04',
                source_origin='ccd_table',
                source_value=False,
                descriptor_value=True,
                sanitized_ccd_value=True,
                n_matches=1,
            )
        ],
    }
    descriptor = dict(
        chemistry_conflicts=detail,
        search_complete=True,
        n_graph_matches=8,
        n_compatible_matches=0,
    )
    with pytest.raises(ValueError, match='every match'):
        case802['disagreements'](dict(descriptor=descriptor, status='conflict'))
