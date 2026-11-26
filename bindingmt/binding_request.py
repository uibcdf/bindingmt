"""Sequence-first binding requests exchanged before provider execution."""

import json
import re
from dataclasses import dataclass
from hashlib import file_digest
from numbers import Integral
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory

from argdigest import arg_digest

from bindingmt._private.interface_records import _require
from bindingmt._private.serialization import json_copy
from bindingmt._private.site_records import keys
from bindingmt._private.smonitor import ArgumentError, signal
from bindingmt.core.site import BindingSite

_FORMAT = 'bindingmt.binding_request'
_VERSION = '0.1'
_CARRIER = 'receptor.h5msm'
_AMINO_ACIDS = frozenset('ACDEFGHIKLMNPQRSTVWY')


def _peptide_record(sequence, chemistry):
    _require(
        isinstance(sequence, str) and bool(sequence) and set(sequence) <= _AMINO_ACIDS,
        'peptide_sequence',
        'Supply a nonempty uppercase sequence of canonical residues, excluding caps.',
    )
    chemistry = json_copy(chemistry, 'peptide_chemistry')
    keys(
        chemistry,
        {'n_terminal', 'c_terminal', 'nominal_ph', 'stereochemistry', 'formal_charge'},
        'peptide_chemistry',
    )
    _require(
        chemistry['n_terminal'] == 'acetyl'
        and chemistry['c_terminal'] == 'primary_amide'
        and chemistry['stereochemistry'] == 'canonical_l',
        'peptide_chemistry',
        'Request 0.1 admits N-acetyl, C-terminal primary amide and canonical L chemistry.',
    )
    _require(
        type(chemistry['nominal_ph']) in (int, float),
        'peptide_chemistry',
        'Declare finite numeric nominal pH.',
    )
    charge = chemistry['formal_charge']
    keys(charge, {'unit', 'side_chain_overrides', 'expected_total'}, 'formal_charge')
    overrides = charge['side_chain_overrides']
    _require(
        charge['unit'] == 'e' and isinstance(overrides, list),
        'formal_charge',
        'Use elementary charge e and an ordered list of side-chain overrides.',
    )
    positions = set()
    total = 0
    for row in overrides:
        keys(row, {'position', 'value'}, 'side_chain_overrides')
        position = row['position']
        _require(
            type(position) is int
            and 1 <= position <= len(sequence)
            and position not in positions
            and type(row['value']) is int,
            'side_chain_overrides',
            'Use distinct one-based sequence positions and integer formal charges.',
        )
        positions.add(position)
        total += row['value']
    _require(
        type(charge['expected_total']) is int and charge['expected_total'] == total,
        'formal_charge',
        'The expected charge must equal the sum of the declared side-chain charges.',
    )
    return {'sequence': sequence, 'chemistry': chemistry}


def _site_record(site, receptor_digest, structure_index):
    if site is None:
        return None
    keys(site, {'target_sha256', 'record'}, 'site_region')
    _require(
        site['target_sha256'] == receptor_digest,
        'site_region',
        'The site target digest differs from the receptor SHA-256.',
    )
    region = BindingSite.region_from_dict(site['record'], experimental=True)
    projection = region['projection']
    _require(
        projection['coverage'] == 'complete'
        and bool(projection['exported_target_atom_indices'])
        and projection['axes']['target_structure_index'] == structure_index,
        'site_region',
        'Supply a complete nonempty projection on the selected receptor structure.',
    )
    return {'target_sha256': receptor_digest, 'record': region}


def _sha256(path):
    with path.open('rb') as stream:
        return file_digest(stream, 'sha256').hexdigest()


def _inspect_carrier(path, structure_index, site):
    import molsysmt as msm

    system = msm.h5msm.read(str(path))
    n_atoms, n_structures, n_groups, n_states = msm.get(
        system, n_atoms=True, n_structures=True, n_groups=True, n_chemical_states=True
    )
    _require(
        n_atoms > 0 and 0 <= structure_index < n_structures,
        'receptor_structure_index',
        'Select an existing structure of a nonempty receptor.',
    )
    (state,) = msm.get(
        system, structure_indices=[structure_index], structure_chemical_state_index=True
    )
    _require(
        isinstance(state, Integral)
        and not isinstance(state, bool)
        and 0 <= state < n_states,
        'receptor_h5msm',
        'The selected receptor structure needs a known chemical state.',
    )
    if site is not None:
        target = site['record']['observations']['target']
        _require(
            (
                target['n_atoms'],
                target['n_structures'],
                target['n_groups'],
                target['n_chemical_states'],
                target['chemical_state_index'],
            )
            == (n_atoms, n_structures, n_groups, n_states, state),
            'site_region',
            'The projection target axes or chemical state differ from the receptor.',
        )
        parents = msm.get(
            system,
            element='atom',
            group_index=True,
            structure_indices=[structure_index],
            chemical_state='structure',
        )
        parents = [
            int(i) if isinstance(i, Integral) and not isinstance(i, bool) else -1
            for i in parents
        ]
        _require(
            parents == target['atom_group_indices'],
            'site_region',
            'The projection target atom-to-group membership differs from the receptor.',
        )
    return int(state)


def _request_record(record):
    keys(record, {'format', 'format_version', 'receptor', 'peptide', 'site'}, 'record')
    _require(
        record['format'] == _FORMAT and record['format_version'] == _VERSION,
        'record',
        'Use a BindingMT binding request 0.1 manifest.',
    )
    receptor = record['receptor']
    keys(
        receptor,
        {'path', 'sha256', 'structure_index', 'chemical_state_index'},
        'receptor',
    )
    _require(
        receptor['path'] == _CARRIER
        and isinstance(receptor['sha256'], str)
        and re.fullmatch('[0-9a-f]{64}', receptor['sha256']) is not None,
        'receptor',
        'Declare the relative receptor.h5msm file and its SHA-256.',
    )
    for field in ('structure_index', 'chemical_state_index'):
        _require(
            type(receptor[field]) is int and receptor[field] >= 0,
            field,
            'Use a nonnegative integer index.',
        )
    peptide = record['peptide']
    keys(peptide, {'sequence', 'chemistry'}, 'peptide')
    peptide = _peptide_record(peptide['sequence'], peptide['chemistry'])
    site = _site_record(record['site'], receptor['sha256'], receptor['structure_index'])
    _require(
        site is None
        or site['record']['observations']['target']['chemical_state_index']
        == receptor['chemical_state_index'],
        'site_region',
        'The projection and manifest must declare the same receptor chemical state.',
    )
    return {
        'format': _FORMAT,
        'format_version': _VERSION,
        'receptor': dict(receptor),
        'peptide': peptide,
        'site': site,
    }


def _unique_fields(pairs):
    fields = dict(pairs)
    _require(len(fields) == len(pairs), 'record', 'Use each JSON field at most once.')
    return fields


@dataclass(frozen=True, init=False, repr=False)
class BindingRequest:
    """Detached declaration for a portable sequence-first binding request."""

    _json: str
    _manifest_path: Path

    @arg_digest(config='bindingmt._argdigest')
    def __init__(self, record, path):
        object.__setattr__(
            self, '_json', json.dumps(_request_record(record), allow_nan=False)
        )
        object.__setattr__(self, '_manifest_path', Path(path).absolute())

    @classmethod
    @signal(tags=['api', 'binding_request', 'read'])
    @arg_digest(config='bindingmt._argdigest')
    def read(cls, path):
        """Read request.json and admit its declarations and site record."""
        path = Path(path)
        _require(
            not path.is_symlink(),
            'path',
            'Supply the manifest in its package directory.',
        )
        try:
            record = json.loads(
                path.read_text(encoding='utf-8'), object_pairs_hook=_unique_fields
            )
        except (ValueError, RecursionError) as error:
            raise ArgumentError(
                arg_name='path', reason='Use a valid request JSON manifest.'
            ) from error
        return cls(record, path)

    def to_dict(self):
        """Return a detached copy of the admitted manifest."""
        return json.loads(self._json)

    @property
    def receptor(self):
        """Return the declared relative path, digest, structure and state."""
        return self.to_dict()['receptor']

    @property
    def peptide_sequence(self):
        return self.to_dict()['peptide']['sequence']

    @property
    def peptide_chemistry(self):
        return self.to_dict()['peptide']['chemistry']

    @property
    def site_region(self):
        """Return the admitted site-region record, or None for an absent site."""
        site = self.to_dict()['site']
        return None if site is None else site['record']

    @signal(tags=['api', 'binding_request', 'validate_carrier'])
    def validate_carrier(self) -> Path:
        """Check the packaged H5MSM and return its path."""
        record = self.to_dict()
        receptor = record['receptor']
        path = self._manifest_path.parent / receptor['path']
        _require(
            path.is_file() and not path.is_symlink(),
            'receptor_h5msm',
            'Supply the receptor file inside the request package.',
        )
        _require(
            _sha256(path) == receptor['sha256'],
            'receptor_h5msm',
            'The receptor SHA-256 differs from the manifest.',
        )
        state = _inspect_carrier(path, receptor['structure_index'], record['site'])
        _require(
            state == receptor['chemical_state_index'],
            'receptor_h5msm',
            'The receptor structure does not have the declared chemical state.',
        )
        _require(
            _sha256(path) == receptor['sha256'],
            'receptor_h5msm',
            'The receptor changed during validation.',
        )
        return path


@signal(tags=['api', 'binding_request', 'export'])
@arg_digest(config='bindingmt._argdigest')
def export_binding_request(
    destination,
    *,
    receptor_h5msm,
    receptor_structure_index,
    peptide_sequence,
    peptide_chemistry,
    site_region=None,
) -> Path:
    """Export a new request directory and return its request.json path.

    For a supplied site, pass a mapping with ``target_sha256`` and the
    ``record`` returned by :meth:`BindingSite.resolve_region`. ``None`` records
    an absent site. Chemistry fields declare the peptide model for inspection.
    """
    peptide = _peptide_record(peptide_sequence, peptide_chemistry)
    _require(
        type(receptor_structure_index) is int and receptor_structure_index >= 0,
        'receptor_structure_index',
        'Use a nonnegative integer index.',
    )
    _require(
        receptor_h5msm.is_file(), 'receptor_h5msm', 'Supply a receptor H5MSM file.'
    )
    with TemporaryDirectory(
        prefix='.binding-request-', dir=destination.parent
    ) as scratch:
        staged_carrier = Path(scratch) / _CARRIER
        copyfile(receptor_h5msm, staged_carrier)
        digest = _sha256(staged_carrier)
        _require(
            _sha256(receptor_h5msm) == digest,
            'receptor_h5msm',
            'The source receptor changed during copying.',
        )
        site = _site_record(site_region, digest, receptor_structure_index)
        state = _inspect_carrier(staged_carrier, receptor_structure_index, site)
        record = {
            'format': _FORMAT,
            'format_version': _VERSION,
            'receptor': {
                'path': _CARRIER,
                'sha256': digest,
                'structure_index': receptor_structure_index,
                'chemical_state_index': state,
            },
            'peptide': peptide,
            'site': site,
        }
        staged_manifest = Path(scratch) / 'request.json'
        staged_manifest.write_text(
            json.dumps(record, allow_nan=False, indent=2) + '\n', encoding='utf-8'
        )
        destination.mkdir()
        carrier = destination / _CARRIER
        manifest = destination / staged_manifest.name
        try:
            staged_carrier.rename(carrier)
            staged_manifest.rename(manifest)
        finally:
            # The manifest marks completion. Roll back an interrupted publication.
            if staged_manifest.exists():
                if not staged_carrier.exists():
                    carrier.unlink()
                destination.rmdir()
    return manifest
