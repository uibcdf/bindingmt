"""Check one 7QC5 protein–AQI witness per site and operation from the saved review."""

import runpy
from pathlib import Path

import pytest

SCRIPT = (
    Path(__file__).resolve().parents[2]
    / 'devguide/validation/data/openplbind_7qc5_2026-12-27/reference.py'
)
case = runpy.run_path(str(SCRIPT))


@pytest.fixture
def exchange():
    # Subset of the native assembly report. Each key is an output chain ID.
    mapping = {
        'A': {'operator': '1', 'pairs': [[42, 42]]},
        'G': {'operator': '2', 'pairs': [[42, 2112]]},
        'B': {'operator': '1', 'pairs': [[938, 938]]},
        'H': {'operator': '2', 'pairs': [[938, 3008]]},
        'C': {'operator': '1', 'pairs': [[1793, 1793]]},
        'I': {'operator': '2', 'pairs': [[1793, 3863]]},
        'D': {'operator': '1', 'pairs': [[1832, 1832]]},
        'J': {'operator': '2', 'pairs': [[1832, 3902]]},
    }
    pairs = {
        'C': [[42, 1793]],
        'I': [[2112, 3863]],
        'D': [[938, 1832]],
        'J': [[3008, 3902]],
    }
    return mapping, pairs


def test_exchanging_both_partners_keeps_exact_contacts(exchange):
    case['check_exchange'](*exchange)


@pytest.mark.parametrize('replaced', [[42, 3863], [2112, 1793], [3008, 3902]])
def test_equal_counts_cannot_substitute_a_different_placement(exchange, replaced):
    mapping, pairs = exchange
    pairs['I'] = [replaced]
    with pytest.raises(ValueError, match='Contact identities'):
        case['check_exchange'](mapping, pairs)


def test_missing_copy_is_distinct_from_a_contact_loss(exchange):
    mapping, pairs = exchange
    del mapping['I']
    with pytest.raises(ValueError, match='Missing symmetry mate'):
        case['check_exchange'](mapping, pairs)


def test_duplicate_operator_cannot_replace_the_second_copy(exchange):
    mapping, pairs = exchange
    mapping['I']['operator'] = '1'
    with pytest.raises(ValueError, match='Duplicate source atom'):
        case['check_exchange'](mapping, pairs)


def test_reject_changed_structure_before_import(tmp_path):
    (tmp_path / '7QC5.cif').write_text('data_7QC5\n')
    with pytest.raises(ValueError, match='Unexpected digest'):
        case['capture'](tmp_path)


def test_reject_changed_original_inventory(tmp_path):
    (tmp_path / 'previous.json').write_text('{}')
    with pytest.raises(ValueError, match='Unexpected digest'):
        case['previous'](tmp_path)
