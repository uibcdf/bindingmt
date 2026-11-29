"""Byte transport for BindingMT's experimental HDF5 snapshots."""

import json
import os
import re
from contextlib import contextmanager
from hashlib import sha256
from pathlib import Path
from stat import S_ISREG
from tempfile import TemporaryDirectory

import numpy as np

from bindingmt._private.interface_records import _require, _unique_object
from bindingmt._private.serialization import json_copy
from bindingmt._private.smonitor import ArgumentError

DEFAULT_WRITE_VERSION = '0.1'
BLOCK_SIZE = 1024 * 1024
MAX_MANIFEST_BYTES = 4 * BLOCK_SIZE

DOCKING = 'docking'
DOCKING_PARTIAL = 'docking_partial'
DOCKING_PROFILES = (DOCKING, DOCKING_PARTIAL)
DOCKING_STUDY = 'docking_study'
SITE_INTERFACE = 'site_interface'
MOLECULAR_ROLE = {
    DOCKING: 'complex',
    DOCKING_PARTIAL: 'complex',
    SITE_INTERFACE: 'source',
}
_DOCKING_KINDS = {'docking_result': 'docking_result', 'complex': 'h5msm'}
KINDS = {
    DOCKING: _DOCKING_KINDS,
    DOCKING_PARTIAL: _DOCKING_KINDS,
    SITE_INTERFACE: {
        'source': 'h5msm',
        'site': 'binding_site',
        'region': 'site_region',
        'contacts': 'binding_interface',
        'burial': 'binding_interface',
        'footprint': 'contact_footprint',
    },
    DOCKING_STUDY: {},
}


def decode_json(data, field):
    try:
        record = json.loads(data.decode('utf-8'), object_pairs_hook=_unique_object)
        return json_copy(record, field)
    except (ValueError, RecursionError) as error:
        raise ArgumentError(
            arg_name=field, reason='Supply a finite UTF-8 JSON record.'
        ) from error


def schema_version(record):
    return record.get('format_version', record.get('schema_version'))


def _token(value):
    return isinstance(value, str) and bool(re.fullmatch(r'[a-z][a-z0-9_]*', value))


def _text(value):
    return isinstance(value, str) and bool(value.strip())


def _digest(value):
    return isinstance(value, str) and bool(re.fullmatch(r'[0-9a-f]{64}', value))


def fields(record, required, field):
    _require(
        isinstance(record, dict) and set(record) == required,
        field,
        f'Expected fields {", ".join(sorted(required))}.',
    )


def _hard_link(group, name):
    import h5py

    _require(
        isinstance(group.get(name, getlink=True), h5py.HardLink),
        'path',
        f'Expected a local HDF5 object for {name!r}.',
    )
    return group[name]


def _is_resident(dataset):
    return not dataset.is_virtual and not dataset.external


def _byte_dataset(group, name):
    import h5py

    dataset = _hard_link(group, name)
    _require(
        isinstance(dataset, h5py.Dataset)
        and dataset.ndim == 1
        and dataset.dtype == np.dtype('uint8'),
        'path',
        f'Expected a one-dimensional uint8 dataset for {name!r}.',
    )
    _require(
        _is_resident(dataset), 'path', f'Expected locally stored bytes at {name!r}.'
    )
    return dataset


def _read_manifest_01(stored):
    import h5py

    dataset = _byte_dataset(stored, 'manifest')
    _require(0 < dataset.size <= MAX_MANIFEST_BYTES, 'path', 'Invalid manifest size.')
    manifest = decode_json(dataset[:].tobytes(), 'manifest')
    fields(manifest, {'profile', 'producer', 'assets', 'bindings'}, 'manifest')
    profile = manifest['profile']
    _require(_token(profile), 'manifest', 'Declare a valid H5BDM profile identifier.')
    supported = ', '.join(KINDS)
    _require(
        profile in KINDS,
        'manifest',
        f'Unsupported H5BDM profile {profile!r}. Supported profiles: {supported}.',
    )
    _require(
        _text(manifest['producer']), 'manifest', 'Declare a BindingMT producer version.'
    )
    assets = _hard_link(stored, 'assets')
    inventory = manifest['assets']
    _require(
        isinstance(assets, h5py.Group)
        and isinstance(inventory, dict)
        and set(inventory) == set(assets)
        and KINDS[profile].keys() <= inventory.keys(),
        'manifest',
        'The inventory must match the stored assets and include the required roles.',
    )
    for role, entry in inventory.items():
        _require(_token(role), 'manifest', 'Use a simple asset identifier.')
        fields(entry, {'kind', 'schema_version', 'bytes', 'sha256'}, 'manifest')
        dataset = _byte_dataset(assets, role)
        _require(
            _token(entry['kind'])
            and (entry['schema_version'] is None or _text(entry['schema_version']))
            and type(entry['bytes']) is int
            and entry['bytes'] == dataset.size
            and _digest(entry['sha256']),
            'manifest',
            f'Invalid inventory entry for {role!r}.',
        )
        if role in KINDS[profile]:
            _require(
                entry['kind'] == KINDS[profile][role]
                and _text(entry['schema_version']),
                'manifest',
                f'Invalid required payload declaration for {role!r}.',
            )
    return manifest


_MANIFEST_READERS = {'0.1': _read_manifest_01}


def read_manifest(stored):
    """Return the on-disk revision and the manifest admitted by its reader."""
    file_type = stored.attrs.get('type')
    _require(
        isinstance(file_type, str) and file_type == 'h5bdm',
        'path',
        "Expected H5BDM file type 'h5bdm'.",
    )
    version = stored.attrs.get('version')
    supported = ', '.join(_MANIFEST_READERS)
    _require(
        isinstance(version, str) and re.fullmatch(r'[0-9]+\.[0-9]+', version),
        'path',
        f'Malformed H5BDM version. Expected a major.minor string. '
        f'Supported versions: {supported}.',
    )
    reader = _MANIFEST_READERS.get(version)
    _require(
        reader is not None,
        'path',
        f'Unsupported H5BDM version {version!r}. Supported versions: {supported}.',
    )
    return version, reader(stored)


def check_h5msm(path):
    """Check the native carrier's version and ensure its HDF5 storage is resident."""
    import h5py

    with h5py.File(path, 'r') as stored:
        for key, expected in (('type', 'h5msm'), ('version', '1.0')):
            value = stored.attrs.get(key)
            _require(
                isinstance(value, str) and value == expected,
                'path',
                'The molecular carrier must be H5MSM 1.0.',
            )

        def first_nonlocal(name, link):
            if not isinstance(link, h5py.HardLink):
                return name
            item = stored[name]
            if isinstance(item, h5py.Dataset) and not _is_resident(item):
                return name
            return None

        nonlocal_name = stored.visititems_links(first_nonlocal)
        _require(
            nonlocal_name is None,
            'path',
            f'Expected a local H5MSM object for {nonlocal_name!r}.',
        )


def verified_blocks(dataset, entry, role):
    digest = sha256()
    for start in range(0, dataset.size, BLOCK_SIZE):
        block = dataset[start : start + BLOCK_SIZE].tobytes()
        digest.update(block)
        yield block
    _require(
        digest.hexdigest() == entry['sha256'], 'role', f'SHA-256 mismatch for {role!r}.'
    )


def copy_payload(assets, role, source):
    """Copy through bounded slices and hash the exact bytes sent to HDF5."""
    digest = sha256()
    source = Path(source)
    _require(S_ISREG(source.stat().st_mode), 'assets', 'Supply a regular native file.')
    changed = f'The source for {role!r} changed while it was being copied.'
    with source.open('rb') as stream:
        before = os.fstat(stream.fileno())
        dataset = assets.create_dataset(role, (before.st_size,), dtype='uint8')
        offset = 0
        for block in iter(lambda: stream.read(BLOCK_SIZE), b''):
            end = offset + len(block)
            _require(end <= before.st_size, 'assets', changed)
            dataset[offset:end] = np.frombuffer(block, dtype='uint8')
            digest.update(block)
            offset = end
        after = os.fstat(stream.fileno())
        _require(
            offset == before.st_size
            and (after.st_size, after.st_mtime_ns, after.st_ctime_ns)
            == (before.st_size, before.st_mtime_ns, before.st_ctime_ns),
            'assets',
            changed,
        )
    return offset, digest.hexdigest()


def require_new_destination(path):
    """Return the path after checking for an existing file or link."""
    target = Path(path)
    if os.path.lexists(target):
        raise FileExistsError(f'Destination already exists: {target}')
    return target


@contextmanager
def publication(path):
    """Stage beside the target, then publish exclusively with a hard link."""
    target = require_new_destination(path)
    with TemporaryDirectory(prefix='.bindingmt-h5bdm-', dir=target.parent) as directory:
        staged = Path(directory) / 'payload'
        yield staged
        os.link(staged, target)
