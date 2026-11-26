import os
import subprocess
import sys
from importlib import import_module
from pathlib import Path


def test_devguide_records_and_generated_indexes_are_valid():
    root = Path(__file__).resolve().parents[1]
    # This child checks source-only developer tools. Runtime imports in the
    # installed test process keep their independent isolation/origin checks.
    env = os.environ.copy()
    env.pop('PYTHONSAFEPATH', None)
    result = subprocess.run(
        [sys.executable, 'devtools/devguide_index.py', '--check'],
        cwd=root,
        capture_output=True,
        text=True,
        env=env,
    )

    assert result.returncode == 0, result.stdout + result.stderr


def test_issue_index_preserves_tracker_and_report_ownership(monkeypatch):
    root = Path(__file__).resolve().parents[1]
    monkeypatch.syspath_prepend(str(root / 'devtools'))
    index = import_module('devguide_index')
    reports = import_module('devguide_reports')
    forgejo_issue = 'https://git.uibcdf.org/MolI/bindingmt/issues/100'
    related = 'https://git.uibcdf.org/MolI/peptidemt/issues/19'
    fields = {
        'summary': 'Example proposal',
        'issue': forgejo_issue,
        'status': 'blocked',
        'opened': '2026-11-26',
        'verification': 'inspected',
        'area': ['validation'],
        'blocked_by': [related],
    }
    report = reports.Report(root / 'devguide/example.md', fields, 'proposal', False)

    assert reports.validate_report(report) == []
    assert index._issue_link(forgejo_issue) == f'[#100]({forgejo_issue})'
    assert index._issue_link('uibcdf/bindingmt#100') == (
        '[#100](https://github.com/uibcdf/bindingmt/issues/100)'
    )

    fields['issue'] = related
    assert any(
        'must identify a BindingMT issue' in error
        for error in reports.validate_report(report)
    )
