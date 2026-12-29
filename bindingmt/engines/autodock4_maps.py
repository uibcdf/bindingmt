"""Read-only checks on external AutoGrid4 files for Vina 1.2.7."""

import hashlib
import math
import re
from pathlib import Path, PureWindowsPath

import pyunitwizard as puw
from argdigest import arg_digest
from pyunitwizard.record import QuantityRecord

from bindingmt._private.interface_records import _require
from bindingmt._private.smonitor import ArgumentError, signal

# File suffixes read by Vina 1.2.7 ad4cache. W is a generated site.
_LIGAND_MAPS = frozenset(
    'C A N O P S H F I NA OA SA HD Mg Mn Zn Ca Fe Cl Br Si At'.split()
)
_HEADERS = (
    ('GRID_PARAMETER_FILE', 1),
    ('GRID_DATA_FILE', 1),
    ('MACROMOLECULE', 1),
    ('SPACING', 1),
    ('NELEMENTS', 3),
    ('CENTER', 3),
)
_NUMBER = re.compile(rb'[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?')


def _header(stream, digest, name):
    fields = {}
    for key, width in _HEADERS:
        line = stream.readline()
        digest.update(line)
        # Vina splits these lines on literal spaces, including empty fields.
        tokens = line.rstrip(b' \r\n').split(b' ')
        _require(
            len(tokens) == width + 1
            and tokens[0] == key.encode()
            and all(re.fullmatch(rb'[!-~]+', token) for token in tokens[1:]),
            'map_prefix',
            f'{name} needs a valid {key} header.',
        )
        fields[key] = tokens[1:]

    (spacing,) = fields['SPACING']
    center = fields['CENTER']
    counts = fields['NELEMENTS']
    _require(
        all(
            _NUMBER.fullmatch(v) and math.isfinite(float(v)) for v in (spacing, *center)
        )
        and float(spacing) > 0,
        'map_prefix',
        f'{name} needs positive SPACING and a finite CENTER.',
    )
    _require(
        all(
            v.isdigit()
            and len(v) <= 10
            and 0 < int(v) <= 2147483647
            and int(v) % 2 == 0
            for v in counts
        ),
        'map_prefix',
        f'{name} needs three positive even NELEMENTS counts.',
    )
    return (
        tuple(fields[key][0].decode() for key, _ in _HEADERS[:3]),
        float(spacing),
        tuple(map(int, counts)),
        tuple(map(float, center)),
    )


def _read_map(path, receptor_name, reference):
    """Inspect and hash the same byte stream without allocating a grid."""
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        header = _header(stream, digest, path.name)
        files, _, counts, _ = header
        _require(
            PureWindowsPath(files[2]).name == receptor_name,
            'receptor_pdbqt',
            f'{path.name} names a different MACROMOLECULE.',
        )
        _require(
            reference is None or reference == header,
            'map_prefix',
            f'{path.name} differs in grid geometry or source declarations.',
        )
        expected = math.prod(n + 1 for n in counts)
        found = 0
        for found, line in enumerate(stream, 1):
            token = line.strip()
            if (
                found > expected
                or not _NUMBER.fullmatch(token)
                or not math.isfinite(float(token))
            ):
                raise ArgumentError(
                    arg_name='map_prefix',
                    reason=f'{path.name} has an invalid or extra sample at line {found + 6}.',
                )
            digest.update(line)
        _require(
            found == expected,
            'map_prefix',
            f'{path.name} has {found} samples. Expected {expected}.',
        )
    return header, digest.hexdigest()


def _grid_record(header):
    files, spacing, counts, center = header
    size = [n * spacing for n in counts]
    _require(
        all(
            math.isfinite(length)
            and -math.inf
            < origin - length / 2
            < origin
            < origin + length / 2
            < math.inf
            for length, origin in zip(size, center, strict=True)
        ),
        'map_prefix',
        'Use a grid with representable extents.',
    )

    def length(field, value):
        return QuantityRecord.from_quantity(
            puw.quantity(value, 'angstrom'), field='bindingmt.autodock4.' + field
        ).to_dict()

    return {
        'grid_parameter_file': files[0],
        'grid_data_file': files[1],
        'macromolecule': files[2],
        'center': length('center', list(center)),
        'spacing': length('spacing', spacing),
        'size': length('size', size),
        'nelements': list(counts),
        'shape': [n + 1 for n in counts],
        'samples_per_map': math.prod(n + 1 for n in counts),
    }


@signal(tags=['api', 'docking', 'validation'])
@arg_digest(config='bindingmt._argdigest')
def validate_autodock4_maps(
    map_prefix: str | Path,
    *,
    receptor_pdbqt: str | Path,
    ligand_types: list[str] | tuple[str, ...],
    hydrated: bool = False,
    expected_sha256=None,
) -> dict:
    """Check a local AutoGrid4 map set for a declared Vina 1.2.7 search.

    Supply the filename prefix without the type and ``.map``, the receptor
    PDBQT path and the physical ligand's AutoDock4 atom types. Repeated
    labels are allowed. Set ``hydrated=True`` to require the additional W
    map. Electrostatic (e) and desolvation (d) maps are always required.

    All matching map files must share six header declarations and contain
    exactly one finite value at each grid point. Return a detached JSON
    report with length records in angstroms and SHA-256 by basename.
    With ``expected_sha256``, require the entire receptor and map inventory
    to match a trusted reference. Without it the digests record current
    bytes only. Header names cannot prove how the maps were generated.

    Invalid evidence raises ArgumentError. No molecular typing, ligand
    parsing, map generation or engine invocation takes place.
    """
    unsupported = set(ligand_types) - _LIGAND_MAPS
    _require(
        not unsupported,
        'ligand_types',
        f'Unsupported physical ligand types {sorted(unsupported)}. Request W with hydrated=True.',
    )
    _require(
        map_prefix.name and map_prefix.parent.is_dir(),
        'map_prefix',
        'Supply a map prefix in an existing directory.',
    )
    _require(
        receptor_pdbqt.is_file() and receptor_pdbqt.stat().st_size > 0,
        'receptor_pdbqt',
        'Supply a nonempty receptor PDBQT file.',
    )
    # Treat the prefix literally. Never resolve or open paths from a header.
    pattern = re.compile(re.escape(map_prefix.name) + r'\.([A-Za-z0-9]+)\.map')
    maps = {
        match[1]: path
        for path in map_prefix.parent.iterdir()
        if (match := pattern.fullmatch(path.name))
    }
    required = {'e', 'd', *ligand_types}
    if hydrated:
        required.add('W')
    missing = required - maps.keys()
    _require(not missing, 'map_prefix', f'Missing required maps {sorted(missing)}.')
    _require(
        all(
            path.is_file() and path.name != receptor_pdbqt.name
            for path in maps.values()
        ),
        'map_prefix',
        'Each map needs a distinct regular file name separate from the receptor.',
    )
    names = {receptor_pdbqt.name, *(path.name for path in maps.values())}
    if expected_sha256 is not None:
        _require(
            set(expected_sha256) == names,
            'expected_sha256',
            'The expected inventory must match the receptor and all maps by filename.',
        )

    with receptor_pdbqt.open('rb') as stream:
        hashes = {
            receptor_pdbqt.name: hashlib.file_digest(stream, 'sha256').hexdigest()
        }
    reference = None
    for label in sorted(maps):
        path = maps[label]
        reference, hashes[path.name] = _read_map(path, receptor_pdbqt.name, reference)
    if expected_sha256 is not None:
        for name, digest in hashes.items():
            _require(
                isinstance(expected_sha256[name], str)
                and expected_sha256[name] == digest,
                'expected_sha256',
                f'SHA-256 mismatch for {name}.',
            )
    return {
        'schema_version': '1.0',
        'scope': 'autodock4_maps',
        'map_prefix': map_prefix.name,
        'receptor_pdbqt': receptor_pdbqt.name,
        'ligand_types': ligand_types,
        'hydrated': hydrated,
        'required_map_types': sorted(required),
        'map_types': sorted(maps),
        'grid': _grid_record(reference),
        'sha256': hashes,
        'sha256_status': 'recorded' if expected_sha256 is None else 'matched',
    }
