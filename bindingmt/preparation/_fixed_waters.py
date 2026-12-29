"""Keep explicitly requested MolSysMT water sites in a rigid Vina receptor."""

import molsysmt as msm

from bindingmt._private.smonitor import ArgumentError
from bindingmt.preparation._molsys import (
    detached_provider_report,
    preparation_indices,
    resolve_one_structure,
)


def select_with_fixed_waters(molecular_system, selection, fixed_waters):
    """Resolve both selections before extraction can change the chemical graph."""
    source, base = resolve_one_structure(molecular_system, selection)
    requested = set(preparation_indices(source, fixed_waters, 'fixed_waters'))

    recognition = msm.physchem.get_water_sites(
        source, structure_indices=0, chemical_state='structure'
    )
    receptor = set(base)
    waters = []
    covered = set()
    for site in recognition['water_atom_indices'].tolist():
        if not receptor.isdisjoint(site):
            raise ArgumentError(
                arg_name='selection',
                reason='Exclude all water atoms from the base receptor when using fixed_waters.',
            )
        match = requested.intersection(site)
        if match == {site[0]} or len(match) == 3:
            waters.append(site)
            covered.update(match)
    if covered != requested:
        raise ArgumentError(
            arg_name='fixed_waters',
            reason=(
                'Select only the oxygen or all three atoms of each neutral water '
                'recognized by MolSysMT. Supply both indexed hydrogens in the input.'
            ),
        )

    # The existing projection and preparation maps start at the extracted input.
    indices = sorted(receptor.union(*waters))
    selected = {atom: i for i, atom in enumerate(indices)}
    sites = [
        dict(input_atom_indices=site, selected_atom_indices=[selected[i] for i in site])
        for site in waters
    ]
    oxygens = [site[0] for site in waters]
    for field in ('chain_id', 'group_id', 'group_index', 'atom_id'):
        if msm.has_attribute(source, field):
            values = msm.get(source, element='atom', selection=oxygens, **{field: True})
            for site, value in zip(sites, values, strict=True):
                site['oxygen_' + field] = value

    record = detached_provider_report(
        {
            'selection': fixed_waters
            if isinstance(fixed_waters, str)
            else sorted(requested),
            'requested_atom_indices': sorted(requested),
            'recognition': {
                key: recognition[key]
                for key in (
                    'method',
                    'hydrogen_policy',
                    'chemical_state_index',
                    'software',
                    'attribution',
                )
            },
            'sites': sites,
        }
    )
    base_selection = selection if isinstance(selection, str) else sorted(receptor)
    return msm.extract(source, selection=indices), base_selection, record


def project_fixed_waters(record, projection, atom_types):
    """Check the prepared triplets and record their rigid PDBQT row identities."""
    to_output = projection['source_to_output_atom_indices']
    to_selected = projection['output_to_source_atom_indices']
    for site in record['sites']:
        selected = site['selected_atom_indices']
        prepared = [to_output[i] for i in selected]
        if (
            any(i < 0 or i >= len(atom_types) for i in prepared)
            or [to_selected[i] for i in prepared] != selected
            or [atom_types[i] for i in prepared] != ['OA', 'HD', 'HD']
        ):
            raise ArgumentError(
                arg_name='fixed_waters',
                reason='Each fixed water must retain one OA and two HD atoms in the prepared receptor.',
            )
        site['prepared_atom_indices'] = prepared
        site['pdbqt_serials'] = [i + 1 for i in prepared]
