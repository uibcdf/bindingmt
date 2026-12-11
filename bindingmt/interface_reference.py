"""Mapped assessment of one binary protein interface against an external reference."""

from argdigest import arg_digest

from bindingmt._private.interface_context import admit_axes
from bindingmt._private.interface_records import _require
from bindingmt._private.serialization import json_copy
from bindingmt._private.smonitor import signal
from bindingmt.contacts import calculate_interface_contacts
from bindingmt.interface_models import _ROLES, _fit_and_measure, _orientation, _rows
from bindingmt.template_complex import _BACKBONE_NAMES


def _inventory(msm, system, selections, source_id):
    _require(set(selections) == set(_ROLES), 'participants', 'Select roles A and B.')
    _, axes, _ = admit_axes(
        msm, system, {k: selections[k] for k in _ROLES}, 0, source_id
    )
    _require(
        msm.get(system, n_structures=True) == 1,
        'molecular_system',
        'Supply one Cartesian structure.',
    )
    labels = msm.get(system, element='chain', chain_id=True)
    roles = {}
    groups = {}
    for role, selected in zip(_ROLES, axes, strict=True):
        chains = set(
            msm.get(system, element='atom', selection=selected, chain_index=True)
        )
        _require(
            len(chains) == 1, 'participants', 'Each role must identify a single chain.'
        )
        chain = int(chains.pop())
        heavy = list(
            map(
                int,
                msm.select(
                    system, selection=f'chain_index == {chain} and atom_type != "H"'
                ),
            )
        )
        _require(
            heavy and set(heavy) <= set(selected),
            'participants',
            'Include all heavy atoms of each protein chain.',
        )
        data = msm.get(
            system,
            element='atom',
            selection=heavy,
            atom_index=True,
            atom_name=True,
            group_index=True,
            group_name=True,
            group_type=True,
            output_type='dictionary',
        )
        _require(
            set(data['group_type']) == {'amino acid'},
            'participants',
            'Supply protein chains with amino acid groups only.',
        )
        for atom, name, index, residue in zip(
            data['atom_index'],
            data['atom_name'],
            data['group_index'],
            data['group_name'],
            strict=True,
        ):
            group = groups.setdefault(
                int(index), dict(role=role, name=str(residue), atoms={})
            )
            _require(
                group['role'] == role and name not in group['atoms'],
                'participants',
                'Resolve duplicate atom names or group assignments before assessment.',
            )
            group['atoms'][str(name)] = int(atom)
        roles[role] = dict(
            chain_index=chain,
            chain_id=str(labels[chain]),
            heavy_atom_indices=heavy,
            group_indices=sorted(set(map(int, data['group_index']))),
        )
    return dict(source_id=source_id, roles=roles), groups


def _check(condition, reason):
    _require(condition, 'assignments', reason)


def _map(name, assignment, model, native):
    _check(
        isinstance(assignment, dict)
        and set(assignment) == {'group_pairs', 'provenance'},
        'Each assignment needs group_pairs and provenance.',
    )
    source = assignment['provenance']
    _check(
        isinstance(source, str) and source.strip(),
        'Identify the source of the supplied correspondence.',
    )
    rows = assignment['group_pairs']
    _check(
        isinstance(rows, list)
        and all(
            isinstance(p, list) and len(p) == 2 and all(type(i) is int for i in p)
            for p in rows
        ),
        'Use explicit [model group, reference group] integer pairs.',
    )
    _check(
        len(rows) == len(dict(rows)) == len({j for _, j in rows}),
        'Group correspondence must be one-to-one.',
    )
    roles = dict(zip(_ROLES, _ROLES if name == 'fixed' else reversed(_ROLES)))
    missing = []
    pairs = {k: [] for k in _ROLES}
    for i, j in rows:
        _check(
            i in model and j in native and roles[model[i]['role']] == native[j]['role'],
            'A group pair falls outside its assigned chains.',
        )
        _check(model[i]['name'] == native[j]['name'], 'Map identical residues only.')
        left, right = model[i]['atoms'], native[j]['atoms']
        absent_model = sorted((right.keys() | set(_BACKBONE_NAMES)) - left.keys())
        absent_ref = sorted((left.keys() | set(_BACKBONE_NAMES)) - right.keys())
        if absent_model or absent_ref:
            missing.append(
                dict(group_pair=[i, j], model=absent_model, reference=absent_ref)
            )
        for atom in _BACKBONE_NAMES:
            if atom in left and atom in right:
                pairs[native[j]['role']].append([left[atom], right[atom]])
    coverage = dict(
        unmapped_model_groups=sorted(model.keys() - {i for i, _ in rows}),
        unmapped_reference_groups=sorted(native.keys() - {j for _, j in rows}),
        missing_heavy_atoms=missing,
    )
    return dict(
        **assignment,
        model_to_reference_roles=roles,
        coverage=coverage,
        backbone_atom_pairs=pairs,
    )


def _contacts(system, record, budget):
    calculation = calculate_interface_contacts(
        system,
        participants={k: v['heavy_atom_indices'] for k, v in record['roles'].items()},
        cutoff='0.5 nm',
        source_id=record['source_id'],
        structure_index=0,
        max_dense_pairs=budget,
    ).contact_calculation
    record.update(
        context=calculation['context'], contact_pairs=sorted(calculation['group_pairs'])
    )


def _fnat(model, native, row):
    mapping = dict(row['group_pairs'])
    reverse = row['model_to_reference_roles']['A'] == 'B'
    projected = set()
    unmapped = []
    for i, j in model['contact_pairs']:
        if i not in mapping or j not in mapping:
            unmapped.append([i, j])
        else:
            pair = (mapping[i], mapping[j])
            projected.add(pair[::-1] if reverse else pair)
    expected = {tuple(p) for p in native['contact_pairs']}
    found = expected & projected
    coverage = row['coverage']
    unknown = set(coverage['unmapped_reference_groups'])
    unknown.update(
        r['group_pair'][1] for r in coverage['missing_heavy_atoms'] if r['model']
    )
    uncertain = {p for p in expected - found if unknown.intersection(p)}
    assessed = len(expected) - len(uncertain)
    if not assessed:
        status = 'undefined'
        reason = 'no_assessable_contacts' if expected else 'no_native_contacts'
    elif uncertain:
        status, reason = 'partial', 'incomplete_coverage'
    else:
        status, reason = 'evaluated', None
    return dict(
        status=status,
        reason=reason,
        value=len(found) / len(expected) if assessed else None,
        numerator=len(found),
        denominator=len(expected),
        n_assessable=assessed,
        recovered=_rows(found),
        lost=_rows(expected - found - uncertain),
        unassessable=_rows(uncertain),
        unmapped_model_contacts=unmapped,
        projected_model_contacts=_rows(projected),
    )


def _measure(msm, system, reference, row, native_groups, patch):
    # Keys are reference roles, including for an exchanged model.
    pairs = [row['backbone_atom_pairs'][role] for role in _ROLES]
    row['partner_rmsd'] = {
        f'{_ROLES[1 - i]}_after_fit_{role}': _orientation(
            msm, system, reference, pairs, i
        )
        for i, role in enumerate(_ROLES)
    }
    atoms = {a for j in patch for a in native_groups[j]['atoms'].values()}
    interface = [[p for p in side if p[1] in atoms] for side in pairs]
    both = interface[0] + interface[1]
    if all(interface):
        irmsd = _fit_and_measure(
            msm, system, reference, both, both, 'interface', 'interface'
        )
    else:
        irmsd = dict(
            status='undefined',
            reason='no_reference_patch' if not patch else 'unmapped_interface_side',
            fit_atom_pairs=both,
            measured_atom_pairs=both,
            rmsd_nm=None,
        )
    row['interface_rmsd'] = irmsd
    metrics = [row['fnat'], irmsd, *row['partner_rmsd'].values()]
    row['status'] = (
        'evaluated'
        if not any(row['coverage'].values())
        and all(m['status'] == 'evaluated' for m in metrics)
        else 'partial'
    )


@signal(tags=['api', 'interface', 'reference'])
@arg_digest(config='bindingmt._argdigest')
def assess_interface_against_reference(
    molecular_system,
    reference,
    *,
    participants,
    reference_participants,
    source_id,
    reference_id,
    assignments,
    max_dense_pairs=65536,
):
    """Measure one model against an independently supplied two-chain reference.

    Select complete protein chains A and B in each single-frame MolSys. Supply
    fixed and/or swapped assignments with provenance and explicit original
    [model group, reference group] pairs for identical residues. Roles in the
    RMSD records refer to the reference. The caller establishes independence,
    equivalence of exchangeable copies and the intended chemical representation.

    Fnat counts recovered heavy-atom contacts over all native contacts within
    0.5 nm. Fit the common N/CA/C/O atoms on the 1 nm native interface jointly,
    and report partner RMSD in both directions. Return detached JSON per
    assignment without selecting a winner, computing DockQ or admitting a pose.
    """
    import molsysmt as msm

    from bindingmt import __version__

    _check(
        assignments and set(assignments) <= {'fixed', 'swapped'},
        'Declare fixed and/or swapped mappings.',
    )
    model, left = _inventory(msm, molecular_system, participants, source_id)
    native, right = _inventory(msm, reference, reference_participants, reference_id)
    comparisons = {
        k: _map(k, v, left, right)
        for k, v in json_copy(assignments, 'assignments').items()
    }
    report = dict(
        schema_version='0.1',
        method=dict(
            name='bindingmt.mapped_reference_interface@1',
            bindingmt_version=__version__,
            molsysmt_version=msm.__version__,
            distance_unit='nm',
            contact_cutoff_nm=0.5,
            interface_cutoff_nm=1.0,
            threshold_relation='<=',
            hydrogens='excluded',
            pbc=False,
            atom_names=list(_BACKBONE_NAMES),
            fit='molsysmt.structure.least_rmsd_fit',
            rmsd='molsysmt.structure.get_rmsd',
            contacts='molsysmt.structure.get_contacts',
            fnat_denominator='all_reference_contacts',
            interface_fit='both_reference_patch_sides',
            partner_fit='opposite_reference_role',
            max_dense_pairs=max_dense_pairs,
        ),
        model=model,
        reference=native,
        assignments=comparisons,
    )
    for record in (model, native):
        a, b = record['roles'].values()
        record['dense_pairs'] = len(a['heavy_atom_indices']) * len(
            b['heavy_atom_indices']
        )
    if max(model['dense_pairs'], native['dense_pairs']) > max_dense_pairs:
        report.update(status='unevaluated', reason='max_dense_pairs_exceeded')
        return json_copy(report, 'report')
    _contacts(molecular_system, model, max_dense_pairs)
    _contacts(reference, native, max_dense_pairs)
    a, b = native['roles'].values()
    (contacts,) = msm.structure.get_contacts(
        reference,
        selection=a['heavy_atom_indices'],
        selection_2=b['heavy_atom_indices'],
        structure_indices=[0],
        threshold='1 nm',
        pbc=False,
        output_type='pairs',
        output_indices='group',
        cell_list=False,
        use_gpu=False,
        parallel=False,
        num_threads=1,
    )
    patch = sorted({int(j) for pair in contacts for j in pair})
    native['interface_groups'] = patch
    for row in comparisons.values():
        row['fnat'] = _fnat(model, native, row)
        _measure(msm, molecular_system, reference, row, right, patch)
    complete = all(row['status'] == 'evaluated' for row in comparisons.values())
    report.update(status='evaluated' if complete else 'partial', reason=None)
    return json_copy(report, 'report')
