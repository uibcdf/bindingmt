"""Check shared units and application authority in fresh processes."""

import subprocess
import sys

import pytest


@pytest.mark.parametrize(
    'mode', ['fresh', 'existing_pint', 'application_pint', 'application_unyt']
)
@pytest.mark.parametrize('first_package', ['bindingmt', 'molsysmt'])
def test_import_preserves_registry_and_application_authority(mode, first_package):
    program = r"""
import sys
import warnings
from importlib import import_module
from math import isclose

import pyunitwizard as puw

mode, first_package = sys.argv[1:]
second_package = 'molsysmt' if first_package == 'bindingmt' else 'bindingmt'
keys = ('default_form', 'default_parser', 'standard_units', 'provenance')

def policy():
    report = puw.configure.report()
    return {key: report[key] for key in keys}

assert not puw.configure.has_active_policy()
before = None
if mode == 'existing_pint':
    puw.quantity(1, 'nm')
    assert not puw.configure.has_active_policy()
    assert 'pint' in puw.configure.report()['loaded_libraries']
elif mode.startswith('application_'):
    puw.configure.set_default_form(mode.removeprefix('application_'))
    puw.configure.set_default_parser('pint')
    puw.configure.set_standard_units(['pm', 'fs'], provenance='application')
    before = policy()

assert first_package not in sys.modules and second_package not in sys.modules
with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter('always')
    import_module(first_package)
    after_first = policy()
    first_warning_count = len(caught)
    import_module(second_package)

# Older MolSysMT versions attempt to configure the cache on their own import.
# Scope the diagnostic check to BindingMT while checking policy in both orders.
bindingmt_warnings = (caught[:first_warning_count] if first_package == 'bindingmt'
                      else caught[first_warning_count:])
assert not any('registry has been built' in str(w.message) for w in bindingmt_warnings)
assert policy() == after_first

bmt_config = import_module('bindingmt._pyunitwizard')
msm_config = import_module('molsysmt._pyunitwizard')
assert bmt_config.STANDARD_UNITS == msm_config.STANDARD_UNITS
if before is None:
    before = dict(default_form='pint', default_parser='pint',
                  standard_units=msm_config.STANDARD_UNITS, provenance=first_package)
assert after_first == before, (after_first, before)

assert isclose(float(puw.get_value(puw.quantity(1, 'nm'), to_unit='pm')), 1000, rel_tol=8*sys.float_info.epsilon)
assert isclose(float(puw.get_value(puw.quantity(1000, 'pm'), to_unit='nm')), 1, rel_tol=8*sys.float_info.epsilon)
"""
    result = subprocess.run(
        [sys.executable, '-B', '-c', program, mode, first_package],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, (result.stdout, result.stderr)
