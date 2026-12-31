"""Check the independent AD4 water screen, including its paired cutoffs."""

import pytest
import pyunitwizard as puw

from bindingmt.water_screening import _axis, _screen


def partner(x, element):
    # A hydrogen closer than the two tied, heavy atoms must not win.
    text = 'pdbqt_text:' + ''.join(
        f'ATOM  {i:5d}  {e}   LIG A   1    {coord:8.3f}   0.000   0.000  1.00  0.00     0.000 {ff}\n'
        for i, e, coord, ff in (
            (1, 'H', 0, 'HD'),
            (2, element, x, element),
            (3, element, x, element),
        )
    )
    coords = puw.quantity([[[0, 0, 0], [x, 0, 0], [x, 0, 0]]], 'angstrom')
    return _axis(text), coords


def example(*retained, receptor_x=-3, ligand_x=3, element='N'):
    pose = dict(
        pose_id='pose_2',
        model_id='2',
        rank=2,
        receptor_state_id='A',
        partner_state_id='B',
        sites=[
            dict(serial=1, status='unresolved', coordinates_nm=[0, 0, 0]),
            dict(serial=2, status='displaced', coordinates_nm=[0, 0, 0]),
            *[
                dict(
                    serial=i,
                    status='retained',
                    coordinates_nm=[0, y, 0],
                    overlap_name_eligible=False,
                    provider_label='STRONG',
                )
                for i, y in enumerate(retained, start=3)
            ],
        ],
    )
    return _screen(
        pose,
        partner(receptor_x, element),
        partner(ligand_x, 'N'),
        puw.quantity(2.0, 'angstrom'),
        puw.quantity(3.5, 'angstrom'),
    )


def test_empty_and_ineligible_sites_keep_model():
    result = example()
    assert not result['sites'] and result['model_id'] == '2'


def test_contacts_and_overlap_endpoints():
    (site,) = example(0, receptor_x=-3.5, ligand_x=2)['sites']
    assert site['overlaps'] == [] and site['bridge_candidate']
    atom = site['nearest_receptor']
    assert atom['atom_index'] == 1 and atom['atom_id'] == '2'
    assert atom['distance']['values'] == pytest.approx(3.5)
    (site,) = example(0, receptor_x=-2, ligand_x=1.99)['sites']
    assert site['overlaps'] == ['ligand', 'receptor']
    assert site['near_both'] and not site['bridge_candidate']


@pytest.mark.parametrize('options', [dict(receptor_x=-3.51), dict(element='C')])
def test_contacts_require_nitrogen_or_oxygen_on_both_sides(options):
    (site,) = example(0, **options)['sites']
    assert site['overlaps'] == [] and not site['near_both']
    assert not site['bridge_candidate']


@pytest.mark.parametrize('separation', [0, 0.2])
def test_retained_sites_can_conflict_with_each_other(separation):
    first, other, far = example(0, separation, 1)['sites']
    assert first['overlapping_serials'] == [4]
    assert other['overlapping_serials'] == [3]
    assert first['overlaps'] == other['overlaps'] == ['retained_site']
    assert first['near_both'] and not first['bridge_candidate']
    assert far['overlapping_serials'] == [] and not far['near_both']
