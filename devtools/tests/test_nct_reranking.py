"""Replay the cookbook on two budgets with all native scoring disabled."""

import json
import re
import sys
from hashlib import sha256
from pathlib import Path

import pytest

import bindingmt as bmt
from bindingmt._private.smonitor import ArgumentError

ROOT = Path(__file__).resolve().parents[2]
FILES = ROOT / 'devguide/validation/data/nct_2026-12-28'
BOOK = ROOT / 'examples/binding_cases/reranking.md'


def test_score_orders_and_recovery(monkeypatch):
    monkeypatch.chdir(ROOT)
    monkeypatch.setitem(sys.modules, 'vina', None)
    monkeypatch.setattr(bmt, 'score', lambda *a, **kw: pytest.fail())
    raw = (FILES / 'fixed.json').read_bytes()
    assert (
        sha256(raw).hexdigest()
        == 'bd147ac21de458edf9f9fbc20d29615d95039d1080dc501dcb62dd8f8e4ff71c'
    )
    blocks = re.findall(r'```python\n(.*?)\n```', BOOK.read_text(), re.S)
    assert len(blocks) == 3
    scope = {}
    for block in blocks:
        exec(compile(block, str(BOOK), 'exec'), scope)
    assert len(scope['results']) == 8
    for mode, effort, hit, worse in (
        ('dry', '1', '123', ['125']),
        ('dry', '8', '124', ['123', '125']),
        ('hydrated', '1', '124', []),
        ('hydrated', '8', '124', []),
    ):
        vina, vinardo = (
            scope['results'][effort, mode, method] for method in ('vina', 'vinardo')
        )
        assert vina['pairs'] == vinardo['pairs']
        assert vina['top_n'] == vinardo['top_n']
        assert vina['first_rmsd_change']['higher'] == worse
        assert vina['first_rmsd_change']['lower'] == [hit]
        first, two = vina['top_n']
        assert first['candidate_only'] == [hit]
        assert first['both'] == first['baseline_only'] == []
        assert two == dict(requested=2, **vina['any_returned'])
        assert two['both'] == [hit]
        assert two['candidate_only'] == two['baseline_only'] == []
        assert sum(p['baseline']['n_poses'] for p in vina['pairs']) == (
            5 if (mode, effort) == ('hydrated', '1') else 6
        )
    # Same textual IDs and case sizes appear at both budgets.
    dry = json.loads((FILES / 'effort-8.json').read_bytes())['dry']
    with pytest.raises(ArgumentError, match='coordinate digest'):
        bmt.evaluate_reranking(
            dry, scope['plans']['1', 'dry', 'vina'], ranking_method='wrong effort'
        )
