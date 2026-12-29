"""External-map docking for the Vina 1.2.7 Python adapter."""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory

import molsysmt as msm
import numpy as np
import pyunitwizard as puw
from pyunitwizard.record import QuantityRecord

from bindingmt._private.interface_records import _require
from bindingmt.engines.autodock4_maps import validate_autodock4_maps
from bindingmt.preparation._molsys import detached_provider_report


def _sha256(payload):
    return hashlib.sha256(payload).hexdigest()


def _angstrom(grid, key):
    quantity = QuantityRecord.from_dict(grid[key]).to_quantity(
        field=f'bindingmt.autodock4.{key}', unit='angstrom'
    )
    return puw.get_value(quantity, to_unit='angstrom')


def _physical_ligand(payload, hydrated):
    text = 'pdbqt_text:' + payload.decode('utf-8')
    if not hydrated:
        return text, None
    reader = getattr(msm.form.string_pdbqt_text, 'read_hydrated_poses', None)
    _require(
        callable(reader),
        'hydrated',
        'Hydrated AD4 requires MolSysMT read_hydrated_poses.',
    )
    projection = reader(text)
    physical = projection['physical_pdbqt_text']
    report = detached_provider_report(projection['report'])
    _require(
        report['schema_version'] == 'molsysmt.pdbqt_hydrated_poses@1'
        and report['source_sha256'] == _sha256(payload)
        and report['physical_sha256']
        == _sha256(physical.removeprefix('pdbqt_text:').encode()),
        'problem.partner',
        'The hydrated projection must identify the original and physical PDBQT.',
    )
    return physical, report


def _identity(text):
    tree = msm.form.string_pdbqt_text.get_torsion_tree(text)
    _require(
        tree is not None, 'problem.partner', 'Supply an explicit ligand torsion tree.'
    )
    identity = {'tree': detached_provider_report(tree)}
    for field in ('atom_id', 'atom_name', 'atom_ff_type', 'partial_charge'):
        values = msm.get(text, element='atom', **{field: True})
        if field == 'partial_charge' and puw.is_quantity(values):
            values = puw.get_value(values, to_unit='elementary_charge')
        identity[field] = np.asarray(values).tolist()
    return identity


def _site_identity(pose):
    # Both coordinates_nm and the original pdbqt_line change during docking.
    fields = (
        'input_row_index',
        'serial',
        'atom_name',
        'atom_ff_type',
        'fragment_index',
        'branch_serials',
    )
    return [tuple(site[key] for key in fields) for site in pose['sites']]


def read_poses(staged, raw):
    """Read the physical axis and reconstruct the full axis for the numeric check."""
    evidence = staged['autodock4']
    incoming = evidence['input_projection']
    physical, report = _physical_ligand(raw.encode(), incoming is not None)
    _require(
        _identity(physical) == staged['physical_identity'],
        'problem.partner',
        'AD4 changed ligand identity, charge, atom order or torsion tree.',
    )
    xyz = np.asarray(
        puw.get_value(
            msm.get(physical, element='atom', coordinates=True), to_unit='angstrom'
        )
    )
    labels = [str(i + 1) for i in range(len(xyz))]
    model_ids = msm.get(physical, structure_id=True)
    _require(
        model_ids is not None and list(model_ids) == labels,
        'problem.partner',
        'Expected consecutive Vina MODEL labels in result order.',
    )
    evidence.update(
        raw_pdbqt=raw, raw_sha256=_sha256(raw.encode()), output_projection=report
    )
    if report is None:
        return xyz, xyz
    _require(
        all(
            report[field] == incoming[field]
            for field in (
                'input_row_serials',
                'physical_atom_serials',
                'physical_atom_index_to_input_row',
                'input_row_to_physical_atom_index',
            )
        )
        and [p['model_id'] for p in report['poses']] == labels
        and all(
            _site_identity(p) == _site_identity(incoming['poses'][0])
            for p in report['poses']
        ),
        'problem.partner',
        'AD4 changed physical or generated W identities, order or branches.',
    )
    full = np.full((len(xyz), len(report['input_row_serials']), 3), np.nan)
    full[:, report['physical_atom_index_to_input_row']] = xyz
    for i, pose in enumerate(report['poses']):
        for site in pose['sites']:
            full[i, site['input_row_index']] = puw.get_value(
                puw.quantity(site['coordinates_nm'], report['coordinate_unit']),
                to_unit='angstrom',
            )
    return xyz, full


@dataclass(frozen=True)
class ExternalMaps:
    prefix: Path
    expected: dict
    hydrated: bool

    def __post_init__(self):
        _require(
            self.expected
            and all(
                isinstance(name, str)
                and isinstance(digest, str)
                and re.fullmatch('[0-9a-f]{64}', digest)
                for name, digest in self.expected.items()
            ),
            'expected_sha256',
            'Supply the complete reviewed receptor and map SHA-256 inventory.',
        )

    def validate_problem(self, problem):
        inputs = problem.to_dict()['molecular_inputs']
        _require(
            problem.prepared_receptor is None
            and all(v['form'] == 'backend:pdbqt' for v in inputs.values())
            and inputs['receptor']['source_fingerprint']['kind'] == 'file',
            'problem',
            'External AD4 maps require a receptor PDBQT file and a prepared PDBQT ligand.',
        )

    def prepare(self, problem, staged, center, size):
        """Verify ligand types and the exact receptor, grid geometry and inventory."""
        inputs = problem.to_dict()['molecular_inputs']
        for role in ('receptor', 'partner'):
            source = inputs[role]['source_fingerprint']
            if source['kind'] == 'file':
                _require(
                    source['sha256'] == staged['artifacts'][role]['sha256'],
                    f'problem.{role}',
                    'The PDBQT file changed after problem construction.',
                )
        physical, report = _physical_ligand(staged['partner_pdbqt'], self.hydrated)
        _require(
            msm.get(physical, n_structures=True) == 1
            and msm.get(physical, structure_id=True) is None,
            'problem.partner',
            'Use a single prepared AD4 ligand.',
        )
        identity = _identity(physical)
        maps = validate_autodock4_maps(
            self.prefix,
            receptor_pdbqt=problem.receptor,
            ligand_types=identity['atom_ff_type'],
            hydrated=self.hydrated,
            expected_sha256=self.expected,
        )
        _require(
            maps['sha256'][maps['receptor_pdbqt']]
            == staged['artifacts']['receptor']['sha256'],
            'problem.receptor',
            'Staged receptor differs from the validated map reference.',
        )
        grid = maps['grid']
        _require(
            all(
                np.allclose(_angstrom(grid, key), values, rtol=0, atol=1e-12)
                for key, values in (('center', center), ('size', size))
            ),
            'problem.search_domain',
            'The submitted box must match the external AD4 grid.',
        )
        staged['physical_identity'] = identity
        staged['autodock4'] = {
            'maps': maps,
            'staged_map_types': [
                label for label in maps['map_types'] if self.hydrated or label != 'W'
            ],
            'input_projection': report,
            'output_projection': None,
            'raw_pdbqt': '',
            'raw_sha256': _sha256(b''),
        }
        return float(_angstrom(grid, 'spacing'))

    def load(self, engine, staged):
        """Give load_maps only checked files under a literal, glob-free basename."""
        evidence = staged['autodock4']
        with TemporaryDirectory() as directory:
            folder = Path(directory)
            for label in evidence['staged_map_types']:
                name = f'{self.prefix.name}.{label}.map'
                path = folder / f'grid.{label}.map'
                copyfile(self.prefix.parent / name, path)
                with path.open('rb') as stream:
                    _require(
                        hashlib.file_digest(stream, 'sha256').hexdigest()
                        == self.expected[name],
                        'map_prefix',
                        f'{name} changed while staging AD4 maps.',
                    )
            ligand = folder / 'partner.pdbqt'
            ligand.write_bytes(staged['partner_pdbqt'])
            engine.set_ligand_from_file(str(ligand))
            prefix = str(folder / 'grid')
            engine.load_maps(map_prefix_filename=prefix)
            return {'load_maps': {'map_prefix_filename': prefix}}
