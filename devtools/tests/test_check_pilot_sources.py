"""Stale editable versions or missing scientific capabilities block the pilot."""

from contextlib import nullcontext
from types import SimpleNamespace

from devtools import check_pilot_sources as pilot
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


def test_factory_must_create_a_view_with_the_current_molecular_form():
    class View(nullcontext):
        def __init__(self):
            super().__init__(self)
            self.closed = False

        def __exit__(self, *exc):
            self.closed = True

    view = View()
    msm = SimpleNamespace(get_form=lambda target: 'molsysviewer.View')
    viewer = SimpleNamespace(View=View, new_view=lambda: view)
    assert check_sources({}, pilot.viewer_capabilities(msm, viewer)) == []
    assert view.closed
    msm.get_form = lambda target: 'molsysviewer.Viewer'
    viewer.new_view = View
    assert check_sources({}, pilot.viewer_capabilities(msm, viewer)) == [
        ['viewer_form', 'unavailable']
    ]
    viewer.new_view = lambda: nullcontext(object())
    assert not pilot.viewer_capabilities(msm, viewer)['viewer_factory']
    del viewer.View
    assert not pilot.viewer_capabilities(msm, viewer)['viewer_view']


def test_candidate_preserves_other_diagnostics_when_viewer_is_broken(monkeypatch):
    def load(name):
        if name == 'molsysviewer':
            raise ImportError('missing viewer')
        if name == 'vina':
            raise OSError('missing shared library')

    monkeypatch.setattr(pilot, 'import_module', load)
    monkeypatch.setattr(pilot, 'candidate_capabilities', lambda msm: {})
    msm = SimpleNamespace(molecular_mechanics=SimpleNamespace())
    caps, errors = pilot.pilot_capabilities(msm, 'candidate')
    assert not caps['viewer'] and not caps['vina']
    assert errors == {
        'viewer': 'ImportError: missing viewer',
        'vina': 'OSError: missing shared library',
    }
    assert caps['unyt'] and caps['openmm'] and caps['parmed']


def test_solvent_requires_the_local_minimizer_but_no_docking_or_viewer(monkeypatch):
    def build(*, random_seed, n_anions):
        raise AssertionError('A preflight must not build the periodic model.')

    def minimize(
        *,
        prepared_model,
        model_inputs,
        mobile_selection,
        platform_properties,
        max_iterations,
        force_tolerance,
        history_stride,
        return_report,
        return_recorda,
    ):
        raise AssertionError('A preflight must not start the optimizer.')

    mm = SimpleNamespace(
        import_amber_model=object,
        compare_amber_parameter_inheritance=object,
        build_solvated_amber_model=build,
        verify_solvated_amber_model=object,
        potential_energy_minimization=minimize,
    )
    msm = SimpleNamespace(molecular_mechanics=mm)
    imports = []
    monkeypatch.setattr(pilot, 'import_module', imports.append)
    caps, errors = pilot.pilot_capabilities(msm, 'solvent')
    assert not errors and not check_sources({}, caps)
    assert set(imports) == {'openmm', 'parmed', 'recorda'}
    mm.potential_energy_minimization = lambda mobile_selection: None
    del mm.verify_solvated_amber_model
    assert check_sources({}, pilot.solvent_capabilities(msm)) == [
        ['solvent_verification', 'unavailable'],
        ['solvent_minimization', 'unavailable'],
    ]
