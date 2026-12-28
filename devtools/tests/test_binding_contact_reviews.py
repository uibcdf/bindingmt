"""Exercise contact accounting and the published rule's strict boundary."""

import runpy
from pathlib import Path

import molsysmt as msm
import pytest
from molsysmt.native import MolSys, Structures

from bindingmt import pyunitwizard as puw

DATA = Path(__file__).resolve().parents[2] / 'devguide/validation/data'
rules = runpy.run_path(str(DATA / 'site_1sux_rules_2026-12-27/rules.py'))
poses = runpy.run_path(str(DATA / 'openplbind_7u2z_contacts_2026-12-27/contacts.py'))
distances = runpy.run_path(
    str(DATA / 'openplbind_7u2z_contacts_2026-12-27/distances.py')
)


def test_observed_contacts_are_partitioned_by_pair_identity():
    reference = {(0, 5), (1, 6), (2, 7), (3, 8)}
    dry = {(0, 5), (1, 6), (2, 8)}
    wet = {(0, 5), (2, 7), (2, 8)}
    assert poses['outcomes'](reference, dry, wet) == {
        'both': {(0, 5)},
        'restored': {(2, 7)},
        'lost': {(1, 6)},
        'neither': {(3, 8)},
    }


def test_stale_pose_rejected_before_interpretation(tmp_path):
    target = tmp_path / 'search/7127-dry'
    target.mkdir(parents=True)
    (target / 'result.json').write_text('{}')
    with pytest.raises(ValueError, match='Unexpected input digest'):
        poses['ranked_pose'](tmp_path, '7127-dry', {'sha256': '0' * 64}, {})


def test_changed_site_source_rejected_before_projection(tmp_path):
    reference = tmp_path / 'comparison.json'
    reference.write_text('{}')
    with pytest.raises(ValueError, match='Unexpected input digest'):
        rules['measure'](tmp_path, reference)


def test_distances_reject_a_different_contact_catalog(tmp_path):
    catalog = tmp_path / 'contacts.json'
    catalog.write_text('{"observed_pairs": []}')
    with pytest.raises(ValueError, match='Unexpected input digest'):
        distances['measure'](tmp_path, catalog)


@pytest.mark.parametrize('unit', ['nm', 'pm'])
def test_radius_screen_must_prove_strict_membership(unit):
    system = MolSys(n_atoms=4, n_groups=2)
    msm.set(system, element='atom', group_index=[0, 1, 1, 1], atom_type=['C'] * 4)
    system.structures = Structures(
        coordinates=puw.quantity(
            [[[0, 0, 0], [3.89, 0, 0], [3.90, 0, 0], [3.91, 0, 0]]], 'angstrom'
        )
    )
    with puw.context(standard_units=[unit, 'ps']):
        policy = puw.configure.report()

        def screen(indices, limit=100):
            return msm.structure.get_steric_overlaps(
                system,
                selection=[0],
                selection_2=indices,
                overlap_threshold=puw.quantity(-0.5, 'angstrom'),
                radius_definition='vdw',
                max_witnesses=limit,
                include_hydrogens=False,
                exclude_bonded_within=0,
                pbc=False,
            )

        witnesses = rules['strict_witnesses'](screen([1, 3]))
        assert [item['atom_indices'] for item in witnesses] == [[0, 1]]
        with pytest.raises(ValueError, match='ambiguous'):
            rules['strict_witnesses'](screen([1, 2, 3]))
        with pytest.raises(AssertionError):
            rules['strict_witnesses'](screen([1, 2], 1))
        assert puw.configure.report() == policy
