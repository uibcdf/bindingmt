"""Check clean editable sources and the providers needed by a local pilot."""

import argparse
import json
import subprocess
import sys
from hashlib import file_digest
from importlib import import_module, metadata
from inspect import signature
from pathlib import Path


def source_record(name):
    from versioningit import get_version

    module = import_module(name)
    path = Path(module.__file__).resolve()
    root = path.parents[1]
    record = dict(
        path=str(path), build=module.__version__, distribution=metadata.version(name)
    )
    if not (root / '.git').exists() or not (root / 'pyproject.toml').is_file():
        return {**record, 'error': 'expected_editable_git_source'}

    def git(*args):
        return subprocess.check_output(
            ['git', '--no-optional-locks', '-C', str(root), *args], text=True
        ).strip()

    record.update(
        head=git('rev-parse', 'HEAD'),
        dirty=bool(git('status', '--porcelain')),
        source=get_version(project_dir=root, write=False, fallback=False),
    )
    if git('rev-parse', 'HEAD') != record['head']:
        record['error'] = 'source_changed'
    return record


def check_sources(sources, capabilities):
    reasons = []
    for name, r in sources.items():
        if 'error' in r:
            reasons.append([name, r['error']])
            continue
        if r['dirty']:
            reasons.append([name, 'dirty'])
        if r['build'] != r['source'] or r['distribution'] != r['source']:
            reasons.append([name, 'version_mismatch'])
    for name, available in capabilities.items():
        if not available:
            reasons.append([name, 'unavailable'])
    return reasons


def interface_capabilities(msm):
    """Require the provider paths exercised by the full interface pilot."""
    openmm = getattr(getattr(msm, 'third_party', None), 'openmm', None)
    operations = {
        'steric_overlaps': (msm.structure, 'get_steric_overlaps'),
        'peptide_termini': (
            getattr(msm, 'chemical_states', None),
            'get_peptide_termini',
        ),
        'parameterized_system': (openmm, 'build_parameterized_system'),
        'model_identity': (openmm, 'verify_parameterized_system'),
        'partition_energies': (
            msm.molecular_mechanics,
            'get_non_bonded_partition_energies',
        ),
    }
    return {
        key: callable(getattr(module, name, None))
        for key, (module, name) in operations.items()
    }


def viewer_capabilities(msm, viewer):
    """Exercise the public factory and the receiving form without a browser."""
    view_type = getattr(viewer, 'View', None)
    factory = getattr(viewer, 'new_view', None)
    checks = {
        'viewer_view': isinstance(view_type, type),
        'viewer_factory': callable(factory),
        'viewer_form': False,
    }
    if checks['viewer_view'] and checks['viewer_factory']:
        with factory() as view:
            checks['viewer_factory'] = isinstance(view, view_type)
            checks['viewer_form'] = msm.get_form(view) == 'molsysviewer.View'
    return checks


def accepts(module, operation, *parameters):
    function = getattr(module, operation, None)
    if not callable(function):
        return False
    try:
        return set(parameters) <= signature(function).parameters.keys()
    except (TypeError, ValueError):
        return False


def solvent_capabilities(msm):
    """Check the public operations used by the periodic L99A controls."""
    mm = msm.molecular_mechanics
    return {
        'solvent_build': accepts(
            mm, 'build_solvated_amber_model', 'random_seed', 'n_anions'
        ),
        'solvent_verification': callable(
            getattr(mm, 'verify_solvated_amber_model', None)
        ),
        'solvent_minimization': accepts(
            mm,
            'potential_energy_minimization',
            'prepared_model',
            'model_inputs',
            'mobile_selection',
            'platform_properties',
            'max_iterations',
            'force_tolerance',
            'history_stride',
            'return_report',
            'return_recorda',
        ),
    }


def pilot_capabilities(msm, profile):
    mm = msm.molecular_mechanics
    capabilities = {
        'amber_import': callable(getattr(mm, 'import_amber_model', None)),
        'parameter_inheritance': callable(
            getattr(mm, 'compare_amber_parameter_inheritance', None)
        ),
    }
    diagnostics = {}
    modules = ['openmm', 'parmed']
    if profile == 'solvent':
        modules.append('recorda')
        capabilities.update(solvent_capabilities(msm))
    elif profile == 'candidate':
        modules.extend(('unyt', 'vina'))
        capabilities.update(candidate_capabilities(msm))
        try:
            capabilities.update(viewer_capabilities(msm, import_module('molsysviewer')))
        except Exception as exc:
            # A broken optional installation must still produce a preflight report.
            capabilities['viewer'] = False
            diagnostics['viewer'] = f'{type(exc).__name__}: {exc}'
    else:
        raise ValueError(f'Unknown profile {profile!r}')
    for name in modules:
        try:
            import_module(name)
        except (ImportError, OSError) as exc:
            capabilities[name] = False
            diagnostics[name] = f'{type(exc).__name__}: {exc}'
        else:
            capabilities[name] = True
    return capabilities, diagnostics


def candidate_capabilities(msm):
    return {
        **interface_capabilities(msm),
        'merge_report': accepts(msm, 'merge', 'return_report'),
        'align_report': accepts(
            msm.structure, 'least_rmsd_align', 'selection_move', 'return_report'
        ),
        'fit_report': accepts(msm.structure, 'least_rmsd_fit', 'return_report'),
        'invariant_pairs': callable(
            getattr(msm.topology, 'get_invariant_sequence_pairs', None)
        ),
        'cell_list': accepts(msm.physchem, 'get_sasa', 'use_cell_list'),
        'grouped_energies': accepts(
            msm.molecular_mechanics, 'get_potential_energy', 'force_groups'
        ),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        '--profile', choices=('candidate', 'solvent'), default='candidate'
    )
    args = parser.parse_args()

    import molsysmt as msm

    sources = {name: source_record(name) for name in ('bindingmt', 'molsysmt')}
    if (
        Path(sources['bindingmt']['path'])
        != Path(__file__).resolve().parents[1] / 'bindingmt/__init__.py'
    ):
        sources['bindingmt']['error'] = 'different_bindingmt_checkout'
    native = Path(import_module('molsysmt._rust').__file__).resolve()
    with native.open('rb') as stream:
        sources['molsysmt']['native_sha256'] = file_digest(stream, 'sha256').hexdigest()
    sources['molsysmt']['native_path'] = str(native)
    capabilities, diagnostics = pilot_capabilities(msm, args.profile)
    reasons = check_sources(sources, capabilities)
    print(
        json.dumps(
            dict(
                python=sys.version,
                profile=args.profile,
                diagnostics=diagnostics,
                sources=sources,
                capabilities=capabilities,
                blockers=reasons,
            ),
            indent=2,
        )
    )
    return int(bool(reasons))


if __name__ == '__main__':
    raise SystemExit(main())
