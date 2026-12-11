"""Stale editable versions or missing scientific capabilities block the pilot."""

from devtools.check_pilot_sources import check_sources


def test_source_versions_and_capabilities():
    base = dict(source='0.5.0', distribution='0.5.0', build='0.5.0', dirty=False)
    assert check_sources({'bindingmt': base}, {'merge_report': True}) == []
    for key in ('build', 'distribution'):
        assert check_sources({'bindingmt': {**base, key: '0.4.0'}}, {}) == [
            ['bindingmt', 'version_mismatch']
        ]
    assert check_sources(
        {'bindingmt': dict(base, dirty=True), 'molsysmt': dict(error='source_changed')},
        {'fit_report': False},
    ) == [
        ['bindingmt', 'dirty'],
        ['molsysmt', 'source_changed'],
        ['fit_report', 'unavailable'],
    ]
