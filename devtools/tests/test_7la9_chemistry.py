"""Offline controls for the two OpenPLBind chemical reference checks."""

import runpy
from pathlib import Path

import pytest

SCRIPTS = (
    Path(__file__).resolve().parents[2]
    / 'devguide/validation/data/openplbind_chemical_references_2026-12-27'
)
xr7 = runpy.run_path(str(SCRIPTS / 'preflight.py'))
l7c = runpy.run_path(str(SCRIPTS / 'l7c.py'))


@pytest.fixture
def two_chain_window():
    # Synthetic atom indices for the final two groups of C and first two of E.
    chains = [[103, 104], [105, 106]]
    links = dict(
        group_pairs=[[103, 104], [105, 106]], bonded_atom_pairs=[[2, 7], [13, 18]]
    )
    return chains, links, [[18, 13], [2, 7]]


def test_check_inference_allows_reordering_of_undirected_edges(two_chain_window):
    xr7['check_links'](*two_chain_window)


@pytest.mark.parametrize('replacement', [[104, 105], [106, 105], [103, 104]])
def test_same_link_count_can_hide_a_break_or_cross_chain_join(
    two_chain_window, replacement
):
    chains, links, added = two_chain_window
    links['group_pairs'][1] = replacement
    with pytest.raises(ValueError, match='observed chains'):
        xr7['check_links'](chains, links, added)


@pytest.mark.parametrize('replacement', [[], [[2, 7], [2, 7]], [[2, 7], [13, 19]]])
def test_inference_must_retain_each_candidate_atom_pair(two_chain_window, replacement):
    chains, links, _ = two_chain_window
    with pytest.raises(ValueError, match='Inferred bonds'):
        xr7['check_links'](chains, links, replacement)


def test_reject_other_component_before_inspecting_the_assembly():
    with pytest.raises(ValueError, match='Unexpected XR7'):
        xr7['component'](b'data_L7C\n', None, [], [])


def test_reject_altered_original_site_before_rebuilding(tmp_path):
    (tmp_path / 'records.json').write_text('{}')
    with pytest.raises(ValueError, match='Unexpected digest'):
        xr7['measure'](tmp_path, tmp_path / 'XR7.cif')


def test_l7c_check_preserves_existing_files(tmp_path):
    original = tmp_path / 'ligand-fixed-state.h5msm'
    original.write_bytes(b'original')
    with pytest.raises(FileExistsError):
        l7c['prepare'](tmp_path, original)
    assert original.read_bytes() == b'original'


def test_reject_changed_l7c_reference_before_loading(tmp_path):
    (tmp_path / 'L7C.cif').write_text('data_L7C\n')
    with pytest.raises(ValueError, match='Changed 7U2Z input'):
        l7c['prepare'](tmp_path, tmp_path / 'test.h5msm')
