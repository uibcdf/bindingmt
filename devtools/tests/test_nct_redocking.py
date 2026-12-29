"""Replay the paired 1UW6 example on saved reports, without either optional engine."""

import re
import sys
from hashlib import sha256
from pathlib import Path

import pytest
import pyunitwizard as puw

import bindingmt as bmt
from bindingmt._private.smonitor import ArgumentError

ROOT = Path(__file__).resolve().parents[2]
FILES = ROOT / 'devguide/validation/data/nct_2026-12-28'
BOOK = ROOT / 'examples/binding_cases/paired_redocking.md'


def test_paired_recipe_and_measured_axes_without_vina(monkeypatch):
    monkeypatch.chdir(ROOT)
    monkeypatch.setitem(sys.modules, 'vina', None)
    assert (
        sha256((FILES / 'effort-1.json').read_bytes()).hexdigest()
        == 'd40c796f01a3c56be7157ce29c21dc7e60bf39d1590940e6359912731efb9609'
    )
    assert (
        sha256((FILES / 'effort-8.json').read_bytes()).hexdigest()
        == '11cb0e8b046b37c3aa4c01a0c3551502a94761a27446659094d0fe22b17e221b'
    )
    blocks = re.findall(r'```python\n(.*?)\n```', BOOK.read_text(), re.S)
    assert len(blocks) == 3
    scope = {}
    with puw.context(standard_units=['pm', 'fs']):
        for block in blocks:
            exec(compile(block, str(BOOK), 'exec'), scope)
    first, second = scope['paired'], scope['second']
    assert first['any_returned'] == dict(
        both=[], baseline_only=['123'], candidate_only=['124'], neither=['125']
    )
    assert second['any_returned'] == dict(
        both=['124'], baseline_only=[], candidate_only=[], neither=['123', '125']
    )
    references = set()
    for trial, comparison, total in [('runs', first, 11), ('more', second, 12)]:
        assert comparison['top_n'][0]['neither'] == ['123', '124', '125']
        assert comparison['top_n'][1] == dict(requested=2, **comparison['any_returned'])
        assert comparison['policy']['criterion']['cutoff'] == 2.0
        reports = [e for arm in scope[trial].values() for e in arm.values()]
        assert sum(e['n_poses'] for e in reports) == total
        for evaluation in reports:
            references.add(evaluation['reference']['snapshot_sha256'])
            info = evaluation['reference']['declared_info']
            assert (
                info['crystal_names'] == 'C6 N2 C9 C10 C7 C8 C2 C1 C3 N1 C4 C5'.split()
            )
            assert info['heavy_serials'] == list(range(1, 13))
            assert all(row['n_atoms'] == 12 for row in evaluation['poses'])
    assert len(references) == 1
    assert scope['runs']['hydrated']['124']['closest_pose']['rmsd'] == pytest.approx(
        0.333758, abs=1e-6
    )
    with pytest.raises(ArgumentError, match='method fixed'):
        bmt.compare_redocking(
            {**scope['runs']['dry'], '125': scope['more']['dry']['125']},
            scope['runs']['hydrated'],
        )
