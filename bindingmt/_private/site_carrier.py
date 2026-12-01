"""Native receptor checks shared by the portable BindingSite exports."""

from hashlib import file_digest
from numbers import Integral

from bindingmt._private.interface_records import _require


def file_sha256(path):
    with path.open('rb') as stream:
        return file_digest(stream, 'sha256').hexdigest()


def inspect_site_carrier(path, structure_index, region):
    """Read a receptor and check the projection's stored target axes."""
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
    if region is not None:
        target = region['observations']['target']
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
    return system, int(state)
