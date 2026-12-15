"""Stale editable versions or missing scientific capabilities block the pilot."""

from types import SimpleNamespace

from devtools.check_pilot_sources import check_sources, interface_capabilities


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


def test_pilot_detects_missing_interface_providers():
    openmm = SimpleNamespace(
        build_parameterized_system=object, verify_parameterized_system=object
    )
    msm = SimpleNamespace(
        third_party=SimpleNamespace(openmm=openmm),
        chemical_states=SimpleNamespace(get_peptide_termini=object),
        structure=SimpleNamespace(get_steric_overlaps=object),
        molecular_mechanics=SimpleNamespace(get_non_bonded_partition_energies=object),
    )
    assert check_sources({}, interface_capabilities(msm)) == []
    del openmm.verify_parameterized_system
    assert check_sources({}, interface_capabilities(msm)) == [
        ['model_identity', 'unavailable']
    ]
    msm.molecular_mechanics.get_non_bonded_partition_energies = None
    del msm.third_party, msm.chemical_states, msm.structure.get_steric_overlaps
    assert {k for k, v in interface_capabilities(msm).items() if not v} == {
        'steric_overlaps',
        'peptide_termini',
        'model_identity',
        'partition_energies',
        'parameterized_system',
    }
