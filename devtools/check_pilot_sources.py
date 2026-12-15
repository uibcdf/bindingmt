"""Check the editable BindingMT and MolSysMT sources before a pilot run."""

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


def main():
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
    capabilities = {
        **interface_capabilities(msm),
        'merge_report': 'return_report' in signature(msm.merge).parameters,
        'align_report': {'selection_move', 'return_report'}
        <= signature(msm.structure.least_rmsd_align).parameters.keys(),
        'fit_report': 'return_report'
        in signature(msm.structure.least_rmsd_fit).parameters,
        'invariant_pairs': callable(
            getattr(msm.topology, 'get_invariant_sequence_pairs', None)
        ),
        'cell_list': 'use_cell_list' in signature(msm.physchem.get_sasa).parameters,
        'amber_import': callable(
            getattr(msm.molecular_mechanics, 'import_amber_model', None)
        ),
        'grouped_energies': 'force_groups'
        in signature(msm.molecular_mechanics.get_potential_energy).parameters,
        'parameter_inheritance': callable(
            getattr(
                msm.molecular_mechanics, 'compare_amber_parameter_inheritance', None
            )
        ),
    }
    for name in ('openmm', 'unyt', 'vina'):
        try:
            import_module(name)
        except (ImportError, OSError):
            capabilities[name] = False
        else:
            capabilities[name] = True
    reasons = check_sources(sources, capabilities)
    print(
        json.dumps(
            dict(
                python=sys.version,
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
