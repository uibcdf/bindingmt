"""Owner-codec and correspondence checks for the first H5BDM profiles."""

from numbers import Integral

import numpy as np
import pyunitwizard as puw

from bindingmt._private.h5bdm_io import (
    DOCKING_PARTIAL,
    DOCKING_PROFILES,
    KINDS,
    SITE_INTERFACE,
    _text,
    _token,
    fields,
)
from bindingmt._private.interface_records import _require
from bindingmt.core.results import _atom_key, _molecular_atom_keys

POSE_FIELDS = {
    'pose_index',
    'pose_id',
    'structure_index',
    'chemical_state_index',
    'atom_indices',
}
SITE_FIELDS = {'structure_index', 'chemical_state_index'}


def _position(value):
    return type(value) is int and value >= 0


def _indices(values):
    return (
        isinstance(values, list)
        and bool(values)
        and all(_position(value) for value in values)
        and len(set(values)) == len(values)
    )


def _native_index(value):
    return isinstance(value, Integral) and not isinstance(value, bool) and value >= 0


def bindings_from_system(result, system, pose_to_structure, atom_indices):
    """Build binding declarations from explicit positions and native state indexes."""
    import molsysmt as msm
    from molsysmt.native import MolSys

    _require(
        isinstance(system, MolSys),
        'molecular_system',
        'Supply an existing native MolSys.',
    )
    _require(
        bool(pose_to_structure)
        and all(
            _native_index(position) and position < len(result) and _native_index(frame)
            for position, frame in pose_to_structure.items()
        ),
        'pose_to_structure',
        'Map at least one existing zero-based pose position to a structure position.',
    )
    positions = sorted((int(i), int(frame)) for i, frame in pose_to_structure.items())
    frames = {frame for _, frame in positions}
    n_structures = msm.get(system, n_structures=True)
    _require(
        isinstance(n_structures, Integral)
        and len(frames) == len(positions)
        and max(frames) < n_structures,
        'pose_to_structure',
        'Use distinct structure positions within the molecular system.',
    )
    states = msm.get(system, structure_chemical_state_index=True)
    _require(
        states is not None
        and len(states) == n_structures
        and all(_native_index(states[frame]) for frame in frames),
        'molecular_system',
        'Each associated structure needs a known chemical state.',
    )
    return [
        {
            'pose_index': position,
            'pose_id': result[position].pose_id,
            'structure_index': frame,
            'chemical_state_index': int(states[frame]),
            'atom_indices': list(atom_indices),
        }
        for position, frame in positions
    ]


def check_bindings(profile, bindings):
    if profile == SITE_INTERFACE:
        fields(bindings, SITE_FIELDS, 'bindings')
        _require(
            all(_position(value) for value in bindings.values()),
            'bindings',
            'Use nonnegative site structure and chemical-state positions.',
        )
        return

    required = {'ligand_atom_indices', 'poses'}
    if profile == DOCKING_PARTIAL:
        required.add('result_pose_count')
    fields(bindings, required, 'bindings')
    ligand, poses = bindings['ligand_atom_indices'], bindings['poses']
    _require(
        _indices(ligand) and isinstance(poses, list) and bool(poses),
        'bindings',
        'Declare the complex ligand selection and at least one pose binding.',
    )
    count = len(poses)
    if profile == DOCKING_PARTIAL:
        count = bindings['result_pose_count']
        _require(
            _position(count) and count > len(poses),
            'bindings',
            'Partial pose coverage requires fewer bindings than the original pose count.',
        )
    ligand = set(ligand)
    previous = -1
    for row in poses:
        fields(row, POSE_FIELDS, 'bindings')
        position = row['pose_index']
        _require(
            _position(position)
            and previous < position < count
            and _text(row['pose_id'])
            and _position(row['structure_index'])
            and _position(row['chemical_state_index'])
            and _indices(row['atom_indices'])
            and set(row['atom_indices']) == ligand,
            'bindings',
            'Bind each pose in result order to its structure, state and ordered ligand map.',
        )
        previous = position
    for field in ('pose_id', 'structure_index'):
        _require(
            len({row[field] for row in poses}) == len(poses),
            'bindings',
            f'Use distinct values for {field!r} across poses.',
        )


def docking_study_entries(manifest):
    """Validate the named entries and index their local roles and bindings."""
    bindings = manifest['bindings']
    fields(bindings, {'entries'}, 'bindings')
    entries = bindings['entries']
    _require(
        isinstance(entries, list) and bool(entries),
        'bindings',
        'Declare at least one named docking entry.',
    )
    indexed = {}
    used = set()
    inventory = manifest['assets']
    for entry in entries:
        fields(entry, {'name', 'profile', 'producer', 'assets', 'bindings'}, 'bindings')
        name, profile, roles = entry['name'], entry['profile'], entry['assets']
        _require(
            _text(name) and name not in indexed,
            'bindings',
            'Use distinct, nonempty docking entry names.',
        )
        _require(
            profile in DOCKING_PROFILES and _text(entry['producer']),
            'bindings',
            f'Declare a docking profile and its original producer for {name!r}.',
        )
        required = KINDS[profile]
        _require(
            isinstance(roles, dict) and required.keys() <= roles.keys(),
            'bindings',
            f'Declare the required asset roles for {name!r}.',
        )
        for role, asset in roles.items():
            _require(
                _token(role)
                and _token(asset)
                and asset in inventory
                and asset not in used,
                'bindings',
                f'Bind {role!r} in {name!r} to its own inventoried asset.',
            )
            if role in required:
                _require(
                    inventory[asset]['kind'] == required[role]
                    and _text(inventory[asset]['schema_version']),
                    'bindings',
                    f'Invalid required payload declaration for {role!r} in {name!r}.',
                )
            used.add(asset)
        check_bindings(profile, entry['bindings'])
        indexed[name] = entry
    return indexed


def _checked_frame(system, frame, state):
    import molsysmt as msm

    n_atoms, n_frames, n_states = msm.get(
        system, n_atoms=True, n_structures=True, n_chemical_states=True
    )
    _require(
        all(isinstance(count, Integral) for count in (n_atoms, n_frames, n_states))
        and n_atoms > 0
        and frame < n_frames
        and state < n_states,
        'bindings',
        'The declared structure and chemical state must exist in the carrier.',
    )
    (observed,) = msm.get(
        system, structure_indices=[frame], structure_chemical_state_index=True
    )
    _require(
        isinstance(observed, Integral) and observed == state,
        'bindings',
        'The carrier structure has a different chemical state.',
    )
    return n_atoms


def verify_docking_result(result, bindings):
    rows = bindings['poses']
    count = bindings.get('result_pose_count', len(rows))
    poses = (result[row['pose_index']] for row in rows)
    _require(
        len(result) == count
        and all(
            pose.pose_id == row['pose_id']
            and _text(pose.partner_state_id)
            and _text(pose.receptor_state_id)
            for row, pose in zip(rows, poses)
        ),
        'bindings',
        'Match the original pose count, positions, IDs and known participant states.'
        if 'result_pose_count' in bindings
        else 'Cover the original poses in order and preserve their known participant states.',
    )


def verify_pose(result, system, row):
    pose = result[row['pose_index']]
    frame, state = row['structure_index'], row['chemical_state_index']
    n_atoms = _checked_frame(system, frame, state)
    atom_indices = row['atom_indices']
    _require(
        len(atom_indices) == pose.n_atoms and max(atom_indices) < n_atoms,
        'bindings',
        'The map must contain one existing ligand atom per saved pose atom.',
    )
    keys = _molecular_atom_keys(
        system, atom_indices=atom_indices, structure_index=frame
    )
    _require(
        list(map(_atom_key, keys)) == list(map(_atom_key, pose._verified_atom_keys())),
        'bindings',
        'Ordered ligand identities differ from the recorded pose.',
    )
    # Preserve both storage precision and the explicitly mapped atom order.
    coordinates = system.structures.get_coordinates(
        indices=atom_indices, structure_indices=[frame]
    )
    _require(
        coordinates is not None, 'bindings', 'The mapped structure needs coordinates.'
    )
    values = np.asarray(puw.get_value(coordinates, to_unit='nm'))
    expected = np.asarray(puw.get_value(pose.coordinates, to_unit='nm'))
    _require(
        values.shape == (1, len(atom_indices), 3)
        and np.array_equal(values[0], expected),
        'bindings',
        'Mapped ligand coordinates differ from the recorded pose in nanometers.',
    )
    return {
        **row,
        'partner_state_id': pose.partner_state_id,
        'receptor_state_id': pose.receptor_state_id,
        'verified_scope': 'ligand',
    }


def verify_site_context(records, system, carrier_sha256, bindings):
    import molsysmt as msm

    from bindingmt._private.interface_annotations import _check_source

    frame, state = bindings['structure_index'], bindings['chemical_state_index']
    n_atoms = _checked_frame(system, frame, state)
    site = records['site']
    source = site.to_dict()['context']['source']
    region = records['region']
    projection = region['projection']
    _require(
        source.get('revision') == carrier_sha256 and region['site'] == site.to_dict(),
        'site',
        'The saved site and region must identify the exact source carrier and site.',
    )
    _require(
        projection['axes']['source_structure_index'] == frame
        and projection['axes']['target_structure_index'] == frame
        and projection['axes']['chemical_state_index'] == state
        and projection['coverage'] == 'complete',
        'region',
        'Use a complete projection on the original structure and state.',
    )
    resolved = site.resolve_region(
        system,
        structure_index=frame,
        view=projection['view_key'],
        expansion=projection['expansion'],
    )
    _require(
        all(region[key] == resolved[key] for key in ('projection', 'observations')),
        'region',
        'The original region scope and maps differ on the embedded source.',
    )

    contacts, burial, footprint = (
        records[k] for k in ('contacts', 'burial', 'footprint')
    )
    contact_calc, burial_calc = contacts.contact_calculation, burial.surface_calculation
    _require(
        contact_calc is not None and burial_calc is not None,
        'records',
        'Supply the native contact and burial characterizations.',
    )
    for calculation in (contact_calc, burial_calc):
        context = calculation['context']
        _require(
            context['source_id'] == source['id']
            and context['structure_index'] == context['source_structure_index'] == frame
            and context['structure_chemical_state_index'] == state,
            'records',
            'The characterizations must use the original source, structure and state.',
        )
        _require(
            all(
                participant['local_atom_indices'] == participant['source_atom_indices']
                and max(participant['local_atom_indices']) < n_atoms
                for participant in calculation['participants'].values()
            ),
            'records',
            'Use the original atom axes within the source carrier.',
        )
    contact_axes = [
        p['local_atom_indices'] for p in contact_calc['participants'].values()
    ]
    burial_axes = [
        p['local_atom_indices'] for p in burial_calc['participants'].values()
    ]
    _require(
        sorted(contact_axes) == sorted(burial_axes)
        and projection['exported_target_atom_indices'] in contact_axes,
        'records',
        'The interface observations must share participants with the saved region.',
    )
    footprint_record = footprint.to_dict()
    _require(
        footprint_record['parent_record_id'] == contacts.record_id
        and footprint_record.get('calculation') == contact_calc,
        'footprint',
        'The footprint must derive from the embedded contact characterization.',
    )
    _check_source(
        msm,
        system,
        contact_calc,
        {'structure_index': frame, 'chemical_state_index': state, 'n_atoms': n_atoms},
    )
    burial.check_burial_context(system, source_id=source['id'])
    return {
        **bindings,
        'source_sha256': carrier_sha256,
        'record_ids': {
            role: record['record_id'] if role == 'region' else record.record_id
            for role, record in records.items()
        },
    }
