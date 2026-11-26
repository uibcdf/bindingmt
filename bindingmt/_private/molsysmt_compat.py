"""Resolve the MolSysMT atom-map API across the current provider transition."""


def atom_map_owner():
    """Resolve the namespace of the available public composer."""
    import molsysmt as msm

    if hasattr(msm.element.atom, 'compose_atom_maps'):
        return msm.element.atom
    # BindingMT #41 tracks removal once its supported provider floor moves.
    return msm


def compose_atom_maps(reports):
    """Compose typed reports using the installed MolSysMT provider."""
    return atom_map_owner().compose_atom_maps(reports)
