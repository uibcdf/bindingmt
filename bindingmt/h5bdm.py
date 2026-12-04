"""Read and write portable, experimental BindingMT study snapshots."""

import json
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory

from argdigest import arg_digest
from depdigest import dep_digest

from bindingmt._private.h5bdm_io import (
    DEFAULT_WRITE_VERSION,
    DOCKING,
    DOCKING_PARTIAL,
    DOCKING_PROFILES,
    DOCKING_STUDY,
    KINDS,
    MAX_MANIFEST_BYTES,
    MOLECULAR_ROLE,
    SITE_INTERFACE,
    _digest,
    _text,
    _token,
    check_h5msm,
    copy_payload,
    decode_json,
    publication,
    read_manifest,
    require_new_destination,
    schema_version,
    verified_blocks,
)
from bindingmt._private.h5bdm_profiles import (
    _position,
    bindings_from_system,
    check_bindings,
    docking_study_entries,
    verify_docking_result,
    verify_pose,
    verify_site_context,
)
from bindingmt._private.interface_records import _require
from bindingmt._private.serialization import json_copy
from bindingmt._private.smonitor import signal
from bindingmt._version import __version__
from bindingmt.core import (
    BindingInterface,
    BindingSite,
    ContactFootprint,
    DockingResult,
)
from bindingmt.interactions import PoseInteractions, bind_interactions

__all__ = [
    'Asset',
    'Study',
    'read',
    'write_docking',
    'write_docking_result',
    'write_docking_study',
    'write_pose_interactions',
    'write_site_interface',
]

_CONFIG = 'bindingmt._argdigest'
_MAX_RECORD_BYTES = 64 * 1024 * 1024
_SITE_READERS = {
    'site': BindingSite.from_dict,
    'region': BindingSite.region_from_dict,
    'contacts': BindingInterface.from_dict,
    'burial': BindingInterface.from_dict,
    'footprint': ContactFootprint.from_dict,
}


@dataclass(frozen=True)
class Asset:
    """Optional original bytes from a named owner format."""

    path: str | Path
    kind: str
    schema_version: str | None = None


class Study:
    """An open snapshot. Use :func:`read` in a with block to close it explicitly."""

    def __init__(self, path):
        import h5py

        self._stored = h5py.File(path, 'r')
        try:
            self._format_version, self._manifest = read_manifest(self._stored)
            self._entries = {}
            if self.profile == DOCKING_STUDY:
                self._entries = docking_study_entries(self._manifest)
            else:
                check_bindings(self.profile, self._manifest['bindings'])
        except BaseException:
            self.close()
            raise

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()

    def close(self):
        """Close the archive handle. Returned records and systems remain usable."""
        self._stored.close()

    @property
    def profile(self):
        """Name of the stored content profile."""
        return self._manifest['profile']

    @property
    def format_version(self):
        """H5BDM format revision recorded in the file."""
        return self._format_version

    @property
    def manifest(self):
        """Detached inventory and declarations. No payload data are read."""
        return json_copy(self._manifest, 'manifest')

    @property
    def entry_names(self):
        """Named docking entries in stored order, or an empty tuple."""
        return tuple(self._entries)

    def _snapshot(self, entry):
        if entry is None:
            _require(
                self.profile != DOCKING_STUDY,
                'entry',
                'Select a docking entry by name from study.entry_names.',
            )
            return self._manifest
        _require(
            isinstance(entry, str) and entry in self._entries,
            'entry',
            f'Docking entry {entry!r} is unavailable in this study.',
        )
        return self._entries[entry]

    def _asset_role(self, role, entry):
        if entry is None:
            return role
        roles = self._snapshot(entry)['assets']
        _require(
            role in roles,
            'role',
            f'Asset {role!r} is unavailable in entry {entry!r}.',
        )
        return roles[role]

    def _asset(self, role):
        _require(bool(self._stored), 'path', 'The study is closed.')
        assets = self._manifest['assets']
        _require(
            isinstance(role, str) and role in assets,
            'role',
            f'Asset {role!r} is unavailable in this study.',
        )
        return assets[role]

    def _blocks(self, role):
        asset = self._asset(role)
        yield from verified_blocks(self._stored['assets'][role], asset, role)

    def _record(self, role):
        asset = self._asset(role)
        _require(
            asset['bytes'] <= _MAX_RECORD_BYTES,
            'role',
            'This profile admits JSON records up to 64 MiB.',
        )
        record = decode_json(b''.join(self._blocks(role)), role)
        _require(
            isinstance(record, dict)
            and schema_version(record) == asset['schema_version'],
            'role',
            f'The native version for {role!r} differs from its inventory.',
        )
        return record

    @signal(tags=['api', 'h5bdm', 'extract'])
    @arg_digest(config=_CONFIG)
    def extract_asset(self, role, destination, *, entry=None):
        """Verify and recover original bytes by study or entry asset role."""
        role = self._asset_role(role, entry)
        self._asset(role)
        with publication(destination) as staged, staged.open('xb') as target:
            for block in self._blocks(role):
                target.write(block)
        return Path(destination)

    @signal(tags=['api', 'h5bdm', 'docking'])
    @arg_digest(config=_CONFIG)
    def read_docking_result(self, *, entry=None):
        """Return the detached result for a standalone snapshot or named entry."""
        snapshot = self._snapshot(entry)
        _require(
            snapshot['profile'] in DOCKING_PROFILES, 'profile', 'Open a docking study.'
        )
        return DockingResult.from_dict(
            self._record(self._asset_role('docking_result', entry))
        )

    @signal(tags=['api', 'h5bdm', 'molecular_system'])
    @arg_digest(config=_CONFIG)
    def read_molecular_system(self, role=None, *, entry=None):
        """Read an embedded H5MSM 1.0, defaulting to the primary molecular role."""
        import molsysmt as msm

        if role is None:
            role = MOLECULAR_ROLE[self._snapshot(entry)['profile']]
        role = self._asset_role(role, entry)
        asset = self._asset(role)
        _require(
            asset['kind'] == 'h5msm' and asset['schema_version'] == '1.0',
            'role',
            'Select an embedded H5MSM 1.0 asset.',
        )
        with TemporaryDirectory(prefix='bindingmt-h5bdm-reader-') as directory:
            carrier = Path(directory) / 'carrier.h5msm'
            with carrier.open('xb') as target:
                for block in self._blocks(role):
                    target.write(block)
            check_h5msm(carrier)
            return msm.h5msm.read(str(carrier))

    @signal(tags=['api', 'h5bdm', 'pose_binding'])
    @arg_digest(config=_CONFIG)
    def verify_pose_binding(self, pose_index, *, entry=None):
        """Check the mapped ligand on an original zero-based pose position."""
        return self.verify_pose_bindings([pose_index], entry=entry)[0]

    @signal(tags=['api', 'h5bdm', 'pose_bindings'])
    @arg_digest(config=_CONFIG)
    def verify_pose_bindings(self, pose_indices=None, *, entry=None):
        """Check all saved bindings or an ordered selection with one carrier read."""
        return self._read_verified_docking(pose_indices, entry=entry)[2]

    def _read_verified_docking(self, pose_indices=None, *, entry=None):
        """Read the result and verify its bindings against the carrier returned here."""
        result = self.read_docking_result(entry=entry)
        bindings = self._snapshot(entry)['bindings']
        verify_docking_result(result, bindings)
        rows = bindings['poses']
        if pose_indices is not None:
            _require(
                isinstance(pose_indices, (list, tuple))
                and all(_position(i) and i < len(result) for i in pose_indices),
                'pose_indices',
                'Use existing zero-based pose positions in a list or tuple.',
            )
            by_position = {row['pose_index']: row for row in rows}
            rows = []
            for index in pose_indices:
                _require(
                    index in by_position,
                    'pose_indices',
                    f'Pose position {index} has no saved structure binding.',
                )
                rows.append(by_position[index])
        system = self.read_molecular_system(entry=entry)
        checked = [verify_pose(result, system, json_copy(row, 'pose')) for row in rows]
        return result, system, checked

    def _read_saved_interactions(self, result, system, bindings, *, entry):
        """Rebuild the selected entry's optional association from verified inputs."""
        field = 'source_association'
        if field not in self._snapshot(entry)['assets']:
            return None
        role = self._asset_role(field, entry)
        _require(
            self._asset(role)['kind'] == 'pose_association' and len(bindings) == 1,
            field,
            'A saved interaction association must identify one verified pose binding.',
        )
        association = self._record(role)
        tolerance = association.pop('coordinate_tolerance', None)
        names = association.pop('analysis_names', None)
        _require(
            isinstance(tolerance, dict)
            and set(tolerance) == {'value', 'unit'}
            and type(tolerance['value']) in (int, float)
            and tolerance['unit'] == 'angstrom'
            and isinstance(names, list)
            and all(isinstance(name, str) for name in names),
            field,
            'Supply the saved coordinate tolerance and named analysis inventory.',
        )

        import pyunitwizard as puw

        (row,) = bindings
        binding = bind_interactions(
            result,
            system,
            pose_index=row['pose_index'],
            pose_atom_indices=row['atom_indices'],
            partner_state_id=row['partner_state_id'],
            receptor_state_id=row['receptor_state_id'],
            assume_aligned=association.get('assume_aligned') is True,
            coordinate_tolerance=puw.quantity(tolerance['value'], tolerance['unit']),
        )
        restored = binding.association
        del restored['coordinate_tolerance'], restored['analysis_names']
        _require(
            json.dumps(association, sort_keys=True)
            == json.dumps(restored, sort_keys=True)
            and sorted(names) == sorted(binding.analysis_names),
            field,
            'The saved association disagrees with the verified pose binding or analysis coverage.',
        )
        return binding

    @signal(tags=['api', 'h5bdm', 'site_interface'])
    @arg_digest(config=_CONFIG)
    def read_site_record(self, role, *, experimental=False):
        """Read one detached owner record without opening a molecular system."""
        _require(
            self.profile == SITE_INTERFACE, 'profile', 'Open a site-interface study.'
        )
        _require(
            role in _SITE_READERS, 'role', 'Choose a site or interface record role.'
        )
        _require(experimental is True, 'experimental', 'Opt in with experimental=True.')
        return _SITE_READERS[role](self._record(role), experimental=True)

    @signal(tags=['api', 'h5bdm', 'site_context'])
    @arg_digest(config=_CONFIG)
    def verify_site_context(self, *, experimental=False):
        """Check the saved records against their bundled original molecular context."""
        _require(
            self.profile == SITE_INTERFACE, 'profile', 'Open a site-interface study.'
        )
        records = {
            role: self.read_site_record(role, experimental=experimental)
            for role in _SITE_READERS
        }
        return verify_site_context(
            records,
            self.read_molecular_system(),
            self._manifest['assets']['source']['sha256'],
            self._manifest['bindings'],
        )


@signal(tags=['api', 'h5bdm', 'read'])
@arg_digest(config=_CONFIG)
@dep_digest('h5py')
def read(path):
    """Open an experimental H5BDM 0.1 file as a read-only context manager."""
    return Study(Path(path))


def _staged_record(dataset, role):
    _require(dataset.size <= _MAX_RECORD_BYTES, role, 'The JSON record exceeds 64 MiB.')
    record = decode_json(dataset[:].tobytes(), role)
    _require(isinstance(record, dict), role, 'Supply a native JSON record.')
    return record


def _pack(staged, profile, sources, bindings, expected_sha256):
    import h5py

    manifest = {
        'profile': profile,
        'producer': __version__,
        'assets': {},
        'bindings': bindings,
    }
    with h5py.File(staged, 'x') as stored:
        stored.attrs['type'] = 'h5bdm'
        stored.attrs['version'] = DEFAULT_WRITE_VERSION
        group = stored.create_group('assets')
        for role, asset in sources.items():
            size, digest = copy_payload(group, role, asset.path)
            _require(
                expected_sha256.get(role, digest) == digest,
                'expected_sha256',
                f'The actual bytes for {role!r} differ from the expected SHA-256.',
            )
            version = asset.schema_version
            if profile == SITE_INTERFACE and role in _SITE_READERS:
                version = schema_version(_staged_record(group[role], role))
            if profile == DOCKING_PARTIAL and role == 'docking_result':
                original = _staged_record(group[role], role).get('poses')
                _require(
                    isinstance(original, list), role, 'Supply the original pose list.'
                )
                bindings['result_pose_count'] = len(original)
                check_bindings(profile, bindings)
            manifest['assets'][role] = {
                'kind': asset.kind,
                'schema_version': version,
                'bytes': size,
                'sha256': digest,
            }
        data = json.dumps(manifest, ensure_ascii=False, allow_nan=False).encode()
        _require(
            len(data) <= MAX_MANIFEST_BYTES, 'bindings', 'The manifest exceeds 4 MiB.'
        )
        group = stored.create_dataset('manifest', (len(data),), dtype='uint8')
        group[:] = memoryview(data)


@dep_digest('h5py')
def _write(path, profile, required, bindings, assets, expected_sha256):
    if profile in (DOCKING, SITE_INTERFACE):
        check_bindings(profile, bindings)
    sources = {
        role: Asset(
            source, KINDS[profile][role], '1.0' if role not in _SITE_READERS else None
        )
        for role, source in required.items()
    }
    if assets:
        for role, asset in assets.items():
            _require(
                _token(role)
                and role not in sources
                and isinstance(asset, Asset)
                and _token(asset.kind)
                and (asset.schema_version is None or _text(asset.schema_version)),
                'assets',
                'Use distinct optional roles with Asset declarations.',
            )
            sources[role] = asset
    expected = {} if expected_sha256 is None else dict(expected_sha256)
    _require(
        expected.keys() <= sources.keys()
        and all(_digest(value) for value in expected.values()),
        'expected_sha256',
        'Declare lowercase SHA-256 digests for supplied asset roles.',
    )
    with publication(path) as staged:
        _pack(staged, profile, sources, bindings, expected)
        with read(staged) as study:
            if profile == SITE_INTERFACE:
                study.verify_site_context(experimental=True)
            elif profile == DOCKING_STUDY:
                for entry in study.entry_names:
                    study.verify_pose_bindings(entry=entry)
            else:
                study.verify_pose_bindings()
            for role in sources.keys() - required.keys():
                for _ in study._blocks(role):
                    pass
    return Path(path)


@signal(tags=['api', 'h5bdm', 'write_docking'])
@arg_digest(config=_CONFIG)
def write_docking(
    path,
    *,
    result_json,
    complex_h5msm,
    ligand_atom_indices,
    pose_bindings,
    pose_coverage='complete',
    assets=None,
    expected_sha256=None,
):
    """Pack the original result, carrier and explicit input-to-pose mappings.

    Supply the ligand selection on the complex's common atom axis from the
    carrier construction. Each ordered binding declares pose_index, pose_id,
    structure_index, chemical_state_index and atom_indices.
    Set pose_coverage='partial' for a proper subset of the original positions.
    """
    _require(
        isinstance(pose_bindings, (list, tuple)),
        'pose_bindings',
        'Supply the pose declarations as an ordered list or tuple.',
    )
    _require(
        pose_coverage in ('complete', 'partial'),
        'pose_coverage',
        "Choose 'complete' or 'partial' pose coverage.",
    )
    bindings = json_copy(
        {
            'ligand_atom_indices': list(ligand_atom_indices),
            'poses': list(pose_bindings),
        },
        'bindings',
    )
    required = {'docking_result': result_json, 'complex': complex_h5msm}
    profile = DOCKING if pose_coverage == 'complete' else DOCKING_PARTIAL
    return _write(path, profile, required, bindings, assets, expected_sha256)


def _write_docking_objects(
    target, result, system, pose_to_structure, atom_indices, *, association=None
):
    import molsysmt as msm

    bindings = bindings_from_system(result, system, pose_to_structure, atom_indices)
    if association is not None:
        bindings[0]['pose_id'] = association['pose_id']
    coverage = 'complete' if len(bindings) == len(result) else 'partial'
    with TemporaryDirectory(
        prefix='.bindingmt-h5bdm-source-', dir=target.parent
    ) as directory:
        location = Path(directory)
        carrier_file = location / 'complex.h5msm'
        msm.h5msm.write(system, str(carrier_file), format_version='1.0')
        del system
        result_file = location / 'result.json'
        with result_file.open('x', encoding='utf-8') as stream:
            json.dump(result.to_dict(), stream, allow_nan=False)
        del result
        assets = {}
        if association is not None:
            association_file = location / 'association.json'
            with association_file.open('x', encoding='utf-8') as stream:
                json.dump(association, stream, allow_nan=False)
            assets['source_association'] = Asset(association_file, 'pose_association')
        return write_docking(
            target,
            result_json=result_file,
            complex_h5msm=carrier_file,
            ligand_atom_indices=atom_indices,
            pose_bindings=bindings,
            pose_coverage=coverage,
            assets=assets,
        )


@signal(tags=['api', 'h5bdm', 'write_docking_result'])
@arg_digest(config=_CONFIG)
def write_docking_result(
    path,
    result: DockingResult,
    molecular_system,
    *,
    pose_to_structure,
    ligand_atom_indices,
) -> Path:
    """Save a result and its mapped MolSys complex directly from objects.

    Map original zero-based pose positions to distinct complex structures.
    The ordered ligand atom map is shared by the selected poses. The writer
    retains the full result, including poses outside the mapped subset.
    """
    target = require_new_destination(path)
    return _write_docking_objects(
        target, result, molecular_system, pose_to_structure, ligand_atom_indices
    )


@signal(tags=['api', 'h5bdm', 'write_pose_interactions'])
@arg_digest(config=_CONFIG)
def write_pose_interactions(path, pose_interactions: PoseInteractions) -> Path:
    """Save a complete result and its one associated analysed structure.

    The original result positions and recorded analyses are preserved.
    The saved binding requires exact mapped coordinates and a known state.
    A result with other poses uses the partial docking profile.
    """
    target = require_new_destination(path)
    association = pose_interactions.association
    return _write_docking_objects(
        target,
        pose_interactions.result,
        pose_interactions.to_molecular_system(),
        {association['pose_index']: association['structure_index']},
        association['pose_atom_indices'],
        association=association,
    )


@signal(tags=['api', 'h5bdm', 'write_docking_study'])
@arg_digest(config=_CONFIG)
def write_docking_study(path, *, snapshots, assets=None, expected_sha256=None) -> Path:
    """Pack named docking snapshots with independent results and carriers.

    Pass a mapping of entry names to standalone H5BDM docking paths in the
    desired order. Optional study-level assets can preserve the original
    outcome ledger and other audit bytes.
    """
    _require(
        bool(snapshots)
        and all(
            _text(name) and isinstance(source, (str, Path)) and str(source)
            for name, source in snapshots.items()
        ),
        'snapshots',
        'Map at least one nonempty entry name to a docking snapshot path.',
    )
    target = require_new_destination(path)
    sources = dict(assets or {})
    expected = dict(expected_sha256 or {})
    _require(
        expected.keys() <= sources.keys(),
        'expected_sha256',
        'Use study-level asset roles for the supplied digests.',
    )
    entries = []
    with TemporaryDirectory(
        prefix='.bindingmt-h5bdm-source-', dir=target.parent
    ) as directory:
        for index, (name, source) in enumerate(snapshots.items()):
            with read(source) as snapshot:
                _require(
                    snapshot.profile in DOCKING_PROFILES,
                    'snapshots',
                    f'Supply a standalone docking snapshot for {name!r}.',
                )
                manifest = snapshot.manifest
                roles = {}
                for role, declaration in manifest['assets'].items():
                    stored_role = f'entry_{index}_{role}'
                    _require(
                        stored_role not in sources,
                        'assets',
                        f'The asset role {stored_role!r} is already in use.',
                    )
                    payload = snapshot.extract_asset(
                        role, Path(directory) / stored_role
                    )
                    roles[role] = stored_role
                    sources[stored_role] = Asset(
                        payload, declaration['kind'], declaration['schema_version']
                    )
                    expected[stored_role] = declaration['sha256']
                entries.append(
                    {
                        'name': name,
                        'profile': manifest['profile'],
                        'producer': manifest['producer'],
                        'assets': roles,
                        'bindings': manifest['bindings'],
                    }
                )
        return _write(
            target, DOCKING_STUDY, {}, {'entries': entries}, sources, expected
        )


@signal(tags=['api', 'h5bdm', 'write_site_interface'])
@arg_digest(config=_CONFIG)
def write_site_interface(
    path,
    *,
    source_h5msm,
    records,
    structure_index,
    chemical_state_index,
    experimental=False,
    assets=None,
    expected_sha256=None,
):
    """Pack an original frozen site, region, contact, burial and footprint study."""
    _require(experimental is True, 'experimental', 'Opt in with experimental=True.')
    _require(
        isinstance(records, Mapping) and records.keys() == _SITE_READERS.keys(),
        'records',
        'Supply the five native site-interface JSON paths keyed by role.',
    )
    required = {'source': source_h5msm, **records}
    bindings = {
        'structure_index': structure_index,
        'chemical_state_index': chemical_state_index,
    }
    return _write(path, SITE_INTERFACE, required, bindings, assets, expected_sha256)
