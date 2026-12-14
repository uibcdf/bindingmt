"""Reference-free concordance on explicit query axes of two assigned partners."""

from collections.abc import Mapping
from math import isfinite

import pyunitwizard as puw
from argdigest import arg_digest

from bindingmt._private.interface_contacts import CUTOFF_FIELD, length_values
from bindingmt._private.interface_records import _digest, _require
from bindingmt._private.serialization import json_copy
from bindingmt._private.smonitor import signal
from bindingmt.contacts import calculate_interface_contacts
from bindingmt.template_complex import _BACKBONE_NAMES, _finite_positions

_ROLES = ('A', 'B')
_IDENTITY_FIELDS = (
    'atom_index',
    'atom_id',
    'atom_name',
    'atom_type',
    'group_index',
    'group_id',
    'group_name',
    'group_type',
    'chain_index',
    'molecule_index',
    'formal_charge',
)
_BOND_FIELDS = ('bonded_atom_pairs', 'bond_type', 'bond_order')


def _rows(pairs):
    return [list(pair) for pair in sorted(pairs)]


def _check(condition, reason):
    _require(condition, 'models', reason)


def _mapping(rows):
    _check(
        isinstance(rows, list)
        and all(
            isinstance(row, list)
            and len(row) == 2
            and all(type(i) is int and i >= 0 for i in row)
            for row in rows
        ),
        'Supply pairs of nonnegative original and output indices.',
    )
    by_output = {dst: src for src, dst in rows}
    _check(
        len(by_output) == len(rows) == len(set(by_output.values())),
        'Each copy map must be one-to-one.',
    )
    return by_output


def _chain(msm, system, row, template=False):
    prefix = 'template' if template else 'output'
    idx = row.get(prefix + '_chain_index')
    labels = msm.get(system, element='chain', chain_id=True)
    _check(
        type(idx) is int
        and 0 <= idx < len(labels)
        and labels[idx] == row.get(prefix + '_chain_id'),
        'Chain assignment differs from the supplied molecular system.',
    )
    return f'chain_index == {idx}'


def _axes(msm, system, row, template):
    selector = _chain(msm, system, row, template)
    data = msm.get(
        system,
        element='atom',
        selection=selector,
        atom_index=True,
        atom_name=True,
        group_index=True,
        group_name=True,
        output_type='dictionary',
    )
    heavy = list(
        map(int, msm.select(system, selection=selector + ' and atom_type != "H"'))
    )
    fit = row.get('fit')
    _check(
        isinstance(fit, dict) and fit.get('status') == 'ok',
        'Require a successful fit per placed copy.',
    )
    if row.get('anchor_evidence') is not None:
        evidence = row['anchor_evidence']
        _check(
            isinstance(evidence, dict)
            and isinstance(evidence.get('proof'), dict)
            and evidence['proof'].get('status') == 'evaluated'
            and isinstance(evidence.get('used_group_pairs'), list)
            and evidence['used_group_pairs'] == fit.get('group_correspondence')
            and isinstance(evidence.get('requested_atom_pairs'), list)
            and evidence['requested_atom_pairs'] == fit.get('atom_correspondence'),
            'The fitted anchors disagree with placement evidence.',
        )
    maps = fit if template else row['maps']
    groups = _mapping(maps.get('group_correspondence' if template else 'group'))
    atoms = _mapping(maps.get('atom_correspondence' if template else 'atom'))
    _check(
        groups.keys() <= set(data['group_index'])
        and atoms.keys() <= set(data['atom_index']),
        'Mapped atoms and groups must belong to the assigned chain.',
    )
    if not template:
        _check(
            len(atoms) == len(data['atom_index']), 'Map every atom of the output chain.'
        )
    return _indexed_axis(data, heavy, groups, atoms)


def _indexed_axis(data, heavy, groups, atoms, *, excluded_groups=()):
    backbone = {}
    backbone_count = 0
    labels = {}
    heavy_set = set(heavy)
    for atom, g, name, res in zip(
        data['atom_index'],
        data['group_index'],
        data['atom_name'],
        data['group_name'],
        strict=True,
    ):
        anchor = g not in excluded_groups and name in _BACKBONE_NAMES
        if atom in heavy_set and anchor:
            backbone_count += 1
        if atom not in heavy_set or g not in groups:
            continue
        group = groups[g]
        labels[group] = str(res)
        if anchor and atom in atoms:
            key = atoms[atom]
            backbone[key] = (int(atom), group, str(name))
    unmapped = sorted(
        {
            int(g)
            for atom, g in zip(data['atom_index'], data['group_index'], strict=True)
            if atom in heavy_set and g not in groups
        }
    )
    return dict(
        heavy=heavy,
        groups=groups,
        labels=labels,
        backbone=backbone,
        backbone_count=backbone_count,
        unmapped=unmapped,
    )


def _contacts(msm, system, rows, source_id, cutoff, budget, *, template=False):
    _check(
        msm.get_form(system) == 'molsysmt.MolSys'
        and msm.get(system, n_structures=True) == 1,
        'Supply one native structure per model and template.',
    )
    axes = [_axes(msm, system, row, template) for row in rows]
    basis = 'fitted_groups' if template else 'copy_maps'
    return _contact_record(system, axes, source_id, cutoff, budget, basis), axes


def _contact_record(system, axes, source_id, cutoff, budget, basis):
    interface = calculate_interface_contacts(
        system,
        participants={name: axis['heavy'] for name, axis in zip(_ROLES, axes)},
        structure_index=0,
        source_id=source_id,
        cutoff=cutoff,
        max_dense_pairs=budget,
    )
    calc = interface.contact_calculation
    a, b = [axis['groups'] for axis in axes]
    mapped = {(a[i], b[j]) for i, j in calc['group_pairs'] if i in a and j in b}
    coverage = [set(axis['labels']) for axis in axes]
    record = dict(
        pairs=_rows(mapped),
        mapped_groups=[sorted(s) for s in coverage],
        unmapped_groups=[axis['unmapped'] for axis in axes],
        coverage='partial' if any(axis['unmapped'] for axis in axes) else 'complete',
        mapping_basis=basis,
        unmapped_contact_pairs=[
            p for p in calc['group_pairs'] if p[0] not in a or p[1] not in b
        ],
        source_id=source_id,
        context=calc['context'],
        cutoff=calc['cutoff'],
        resources=calc['resources'],
        original_group_pairs=calc['group_pairs'],
        heavy_atom_indices=[axis['heavy'] for axis in axes],
    )
    return record


def _terminal_caps(msm, system, data):
    """Link each original cap group to exactly one MolSysMT-assessed endpoint."""
    ends = msm.chemical_states.get_peptide_termini(
        system, chemical_state='structure', structure_indices=[0], on_ambiguous='report'
    )
    if len(ends['chains']) != 2 or any(
        row['status'] != 'assessed' for row in ends['chains']
    ):
        return None
    # The two endpoint sets may share a group in a capped single-residue chain.
    pending = {
        (int(g), end.upper())
        for end in ('n', 'c')
        for g in ends[f'{end}_capped_group_indices']
    }
    caps = {
        g
        for g, kind in zip(data['group_index'], data['group_type'], strict=True)
        if kind == 'terminal capping'
    }
    if len(caps) != len(pending):
        return None
    groups = dict(zip(data['atom_index'], data['group_index'], strict=True))
    names = dict(zip(data['atom_index'], data['atom_name'], strict=True))
    labels = dict(zip(data['group_index'], data['group_name'], strict=True))
    bonds = msm.get(system, element='bond', bonded_atom_pairs=True, chemical_state=0)
    if bonds is None:
        return None
    attached = {}
    for i, j in bonds:
        if groups[i] == groups[j] or (groups[i] not in caps and groups[j] not in caps):
            continue
        if groups[j] in caps:
            i, j = j, i
        cap, target = groups[i], groups[j]
        endpoint = (target, names[j])
        if cap in attached or endpoint not in pending:
            return None
        pending.remove(endpoint)
        attached[cap] = dict(
            group_index=cap,
            group_name=labels[cap],
            attached_group_index=target,
            end=names[j],
            atom_pair=[int(i), int(j)],
        )
    return None if pending else attached


def _identity(msm, system, chain_ids):
    """Read the complete original atom axis, including atoms outside the score."""
    if system is None:
        return None, 'missing_geometry'
    _check(msm.get_form(system) == 'molsysmt.MolSys', 'Supply native MolSys copies.')
    if system.topology is None:
        return None, 'missing_identity'
    if system.structures is None or system.structures.coordinates is None:
        return None, 'missing_geometry'
    if msm.get(system, n_structures=True) != 1:
        return None, 'requires_single_structure'
    if system.chemical_states is None or msm.get(system, n_chemical_states=True) != 1:
        return None, 'requires_single_state'
    state = msm.get(system, structure_indices=[0], structure_chemical_state_index=True)
    if state is None or list(state) != [0]:
        return None, 'missing_chemical_state'
    labels = msm.get(system, element='chain', chain_id=True)
    if labels is None or list(labels) != chain_ids:
        return None, 'chain_order_mismatch'
    if not _finite_positions(msm, system):
        return None, 'missing_geometry'
    data = msm.get(
        system,
        element='atom',
        structure_indices=[0],
        chemical_state='structure',
        output_type='dictionary',
        **dict.fromkeys(_IDENTITY_FIELDS, True),
    )
    if any(
        data[k] is None or any(v is None or not str(v).strip() for v in data[k])
        for k in _IDENTITY_FIELDS
        if k not in ('formal_charge', 'molecule_index')
    ):
        return None, 'missing_identity'
    if not set(data['group_type']) <= {'amino acid', 'terminal capping'}:
        return None, 'requires_protein_chains'
    if set(data['chain_index']) != {0, 1}:
        return None, 'missing_partner'
    names = set(zip(data['group_index'], data['atom_name'], strict=True))
    if len(names) != len(data['atom_index']):
        return None, 'ambiguous_atom_names'
    if 'terminal capping' in data['group_type']:
        if not hasattr(msm.chemical_states, 'get_peptide_termini'):
            return None, 'terminal_recognition_unavailable'
        caps = _terminal_caps(msm, system, data)
        if caps is None:
            return None, 'invalid_terminal_attachment'
        data['caps'] = caps
    return data, None


def _same_axis_records(msm, models, reference_id, chain_ids, cutoff, budget):
    """Only coordinates can change. Never infer a placement or a chain exchange."""
    _require(
        isinstance(chain_ids, (list, tuple))
        and len(chain_ids) == 2
        and all(isinstance(label, str) and label.strip() for label in chain_ids)
        and chain_ids[0] != chain_ids[1],
        'same_axis_chain_ids',
        'Name two distinct chain IDs in original index order.',
    )
    labels = list(chain_ids)
    _check(
        all(
            isinstance(entry, Mapping) and set(entry) == {'molecular_system'}
            for entry in models.values()
        ),
        'Same-axis entries must contain only molecular_system.',
    )
    reference = models[reference_id]['molecular_system']
    original, reason = _identity(msm, reference, labels)
    _require(reason is None, 'reference_id', f'Invalid same-axis baseline: {reason}.')
    axes, records = {}, {}
    for key, entry in models.items():
        system = entry['molecular_system']
        record = records[key] = dict(
            status='unavailable',
            reason=None,
            template=None,
            swapped=False,
            contacts=None,
            orientation=None,
            vs_reference=None,
        )
        data, reason = (
            (original, None) if key == reference_id else _identity(msm, system, labels)
        )
        if reason:
            record['reason'] = dict(code=reason)
            continue
        changed = [
            field for field in _IDENTITY_FIELDS if data[field] != original[field]
        ]
        if not changed and key != reference_id:
            bonds = msm.compare(
                system,
                reference,
                output_type='dictionary',
                include_none=True,
                **dict.fromkeys(_BOND_FIELDS, True),
            )
            changed = [field for field in _BOND_FIELDS if not bonds[field]]
        if changed:
            record['reason'] = dict(code='axis_mismatch', fields=changed)
            continue
        current, roles = [], {}
        for index, role in enumerate(_ROLES):
            selector = f'chain_index == {index}'
            heavy = list(
                map(
                    int,
                    msm.select(
                        system,
                        selection=selector + ' and not atom_type in ["H","D","T"]',
                    ),
                )
            )
            _check(heavy, 'Each protein chain needs heavy atoms.')
            atoms = {int(i): int(i) for i in msm.select(system, selection=selector)}
            groups = {
                int(i): int(i)
                for i in msm.select(system, element='group', selection=selector)
            }
            caps = data.get('caps', {})
            current.append(
                _indexed_axis(data, heavy, groups, atoms, excluded_groups=caps)
            )
            roles[role] = dict(
                chain_index=index,
                chain_id=labels[index],
                maps=dict(atom=_rows(atoms.items()), group=_rows(groups.items())),
            )
            if caps:
                roles[role]['terminal_caps'] = [caps[g] for g in groups if g in caps]
        contacts = _contact_record(system, current, key, cutoff, budget, 'same_axis')
        axes[key] = current
        record.update(status='evaluated', roles=roles, contacts=contacts)
    return records, axes


def _seen(record, pair):
    return all(i in index for i, index in zip(pair, record['mapped_groups']))


def _difference(base, other):
    left, right = ({tuple(p) for p in c['pairs']} for c in (base, other))
    missing = {
        pair for pair in left | right if not (_seen(base, pair) and _seen(other, pair))
    }
    return dict(
        shared=_rows(left & right),
        gained=_rows(right - left - missing),
        lost=_rows(left - right - missing),
        unassessable=_rows(missing),
    )


def _summary(records, ids, source_ids=None):
    evaluated = [k for k in ids if records[k]['status'] == 'evaluated']
    skipped = [k for k in ids if k not in evaluated]
    templates = {
        k: records[k]['template']
        for k in evaluated
        if records[k]['template'] is not None
    }
    projected = {k: {tuple(p) for p in c['pairs']} for k, c in templates.items()}
    pairs = {k: {tuple(p) for p in records[k]['contacts']['pairs']} for k in evaluated}
    union = set().union(*pairs.values())
    common = set.intersection(*pairs.values()) if pairs else None
    support = []
    for pair in sorted(union):
        observed = [k for k in evaluated if pair in pairs[k]]
        unknown = [k for k in evaluated if not _seen(records[k]['contacts'], pair)]
        sources = [k for k, c in templates.items() if _seen(c, pair)]
        support.append(
            dict(
                pair=list(pair),
                present_ids=observed,
                unassessable_ids=unknown,
                template_present_ids=[k for k in sources if pair in projected[k]],
                template_assessable_ids=sources,
                n_present=len(observed),
                n_assessable=len(evaluated) - len(unknown),
            )
        )
        if source_ids is not None:
            support[-1].update(
                present_source_ids=list(dict.fromkeys(source_ids[k] for k in observed)),
                assessable_source_ids=list(
                    dict.fromkeys(source_ids[k] for k in evaluated if k not in unknown)
                ),
            )
    return dict(
        model_ids=list(ids),
        evaluated_ids=evaluated,
        unavailable_ids=skipped,
        template_ids=list(templates),
        partial_map_ids=[
            k for k in evaluated if records[k]['contacts']['coverage'] == 'partial'
        ],
        intersection=None if common is None else _rows(common),
        union=_rows(union) if pairs else None,
        support=support,
    )


def _validate_axes(axes, reference_axes):
    for side, ref in zip(axes, reference_axes):
        labels = side['labels']
        _check(
            all(
                labels[i] == ref['labels'][i]
                for i in labels.keys() & ref['labels'].keys()
            ),
            'Mapped query residues must retain their identity.',
        )
        a, b = side['backbone'], ref['backbone']
        _check(
            all(a[k][1:] == b[k][1:] for k in a.keys() & b.keys()),
            'Mapped backbone atoms must retain group and name.',
        )


def _paired_axes(axes, reference_axes):
    """Join already checked backbone identities in original query order."""
    paired = []
    for side, ref in zip(axes, reference_axes, strict=True):
        a, b = side['backbone'], ref['backbone']
        paired.append([[a[k][0], b[k][0]] for k in sorted(a.keys() & b.keys())])
    return paired


def _orientation(msm, system, reference, pairs, side):
    return _fit_and_measure(
        msm,
        system,
        reference,
        pairs[side],
        pairs[1 - side],
        _ROLES[side],
        _ROLES[1 - side],
    )


def _fit_and_measure(
    msm, system, reference, anchors, measured, fitted_role, measured_role
):
    result = dict(
        fitted_role=fitted_role,
        measured_role=measured_role,
        fit_atom_pairs=anchors,
        measured_atom_pairs=measured,
        status='undefined',
        reason=None,
        rmsd_nm=None,
    )
    if len(anchors) < 3 or not measured:
        result['reason'] = 'insufficient_mapped_backbone'
        return result
    fit = msm.structure.least_rmsd_fit(
        system,
        selection='all',
        selection_fit=[i for i, j in anchors],
        structure_indices=[0],
        reference_molecular_system=reference,
        reference_selection_fit=[j for i, j in anchors],
        reference_structure_index=0,
        return_report=True,
        use_gpu=False,
        precision='double',
    )
    report = fit['report']
    if report['status'] == 'rejected':
        result['reason'] = report['reason']
        return result
    _check(
        report['status'] == 'ok'
        and report['atom_correspondence'] == anchors
        and set(report['moving_atom_indices'])
        == set(range(msm.get(system, n_atoms=True))),
        'Require the exact mapped fit and joint motion of both copies.',
    )
    rmsd = msm.structure.get_rmsd(
        fit['molecular_system'],
        selection=[i for i, j in measured],
        structure_indices=[0],
        reference_molecular_system=reference,
        reference_selection=[j for i, j in measured],
        reference_structure_index=0,
        use_gpu=False,
        parallel=False,
        num_threads=1,
    )
    value = float(puw.get_value(rmsd, to_unit='nm')[0])
    _check(isfinite(value) and value >= 0, 'Require a finite partner RMSD.')
    result.update(status='evaluated', rmsd_nm=value, transform=report['transforms'][0])
    return result


def _models(ids, models, field):
    _require(
        isinstance(ids, (tuple, list))
        and all(isinstance(k, str) and k in models for k in ids)
        and len(ids) == len(set(ids)),
        field,
        'Supply distinct known model IDs.',
    )
    return list(ids)


def _placed_records(msm, models, swaps, cutoff, max_dense_pairs):
    records = {}
    axes = {}
    for key, entry in models.items():
        _check(
            isinstance(entry, Mapping)
            and 'placement' in entry
            and set(entry) <= {'placement', 'molecular_system', 'template'},
            'Supply model geometry and placement.',
        )
        placement = json_copy(entry['placement'], 'placement')
        _check(
            isinstance(placement, dict)
            and placement.get('schema_version') in ('0.1', '0.2')
            and placement.get('status') in ('placed', 'failed', 'indeterminate'),
            'Supply a supported placement report.',
        )
        system = entry.get('molecular_system')
        record = records[key] = dict(
            hypothesis_id=placement.get('hypothesis_id'),
            placement_sha256=_digest(placement),
            status=placement['status'],
            reason=placement.get('reason'),
            swapped=key in swaps,
        )
        if placement['status'] != 'placed':
            _check(
                system is None and record['reason'] is not None,
                'A rejected placement must have a reason and no geometry.',
            )
            continue
        if system is None:
            record.update(status='unavailable', reason={'code': 'missing_geometry'})
            continue
        rows = placement.get('placements')
        _check(
            isinstance(rows, list)
            and len(rows) == 2
            and all(
                isinstance(r, dict)
                and r.get('partner_index') == i
                and r.get('copy_id') == f'copy-{i}'
                and all(
                    field in r
                    for field in (
                        'template_chain_id',
                        'template_chain_index',
                        'output_chain_id',
                        'output_chain_index',
                    )
                )
                and isinstance(r.get('maps'), dict)
                for i, r in enumerate(rows)
            ),
            'Supply two distinct ordered placement occurrences.',
        )
        _check(
            msm.get_form(system) == 'molsysmt.MolSys'
            and msm.get(system, n_chains=True) == 2
            and rows[0]['output_chain_index'] != rows[1]['output_chain_index']
            and rows[0]['template_chain_index'] != rows[1]['template_chain_index'],
            'Require the two mapped chains of one placed complex.',
        )
        if key in swaps:
            rows = rows[::-1]
        record['roles'] = {
            role: {
                k: row[k]
                for k in (
                    'copy_id',
                    'partner_index',
                    'template_chain_index',
                    'template_chain_id',
                    'output_chain_index',
                    'output_chain_id',
                    'maps',
                )
            }
            for role, row in zip(_ROLES, rows)
        }
        contacts, axes[key] = _contacts(msm, system, rows, key, cutoff, max_dense_pairs)
        record.update(status='evaluated', contacts=contacts, template=None)
        if entry.get('template') is not None:
            projected, template_axes = _contacts(
                msm,
                entry['template'],
                rows,
                key + '/template',
                cutoff,
                max_dense_pairs,
                template=True,
            )
            _validate_axes(template_axes, axes[key])
            projected['atom_maps'] = [row['fit']['atom_correspondence'] for row in rows]
            projected['group_maps'] = [
                row['fit']['group_correspondence'] for row in rows
            ]
            projected['model_vs_template'] = _difference(projected, contacts)
            record['template'] = projected
    return records, axes


def _series(
    msm,
    models,
    reference_id,
    cutoff,
    subset_ids,
    swap_ids,
    max_dense_pairs,
    same_axis_chain_ids,
    source_ids=None,
):
    """Prepare each model and optional template once for either comparison layout."""
    from bindingmt import __version__

    _check(
        all(isinstance(k, str) and k.strip() for k in models),
        'Use nonempty string model IDs.',
    )
    _require(reference_id in models, 'reference_id', 'Name a model in this series.')
    swaps = _models(swap_ids, models, 'swap_ids')
    subset = None if subset_ids is None else _models(subset_ids, models, 'subset_ids')
    same_axis = same_axis_chain_ids is not None
    if same_axis:
        _require(not swaps, 'swap_ids', 'Same-axis copies cannot exchange partners.')
        records, axes = _same_axis_records(
            msm, models, reference_id, same_axis_chain_ids, cutoff, max_dense_pairs
        )
    else:
        records, axes = _placed_records(msm, models, swaps, cutoff, max_dense_pairs)
    _require(
        reference_id in axes, 'reference_id', 'A comparison needs a placed baseline.'
    )
    base = records[reference_id]['contacts']
    report = dict(
        schema_version='0.2' if same_axis else '0.1',
        method=dict(
            name='mapped_interface_concordance',
            bindingmt_version=__version__,
            molsysmt_version=msm.__version__,
            distance_unit='nm',
            cutoff_nm=float(length_values(base['cutoff'], CUTOFF_FIELD)),
            hydrogens='excluded',
            orientation_atom_names=list(_BACKBONE_NAMES),
            pbc=False,
            fit='molsysmt.structure.least_rmsd_fit',
            rmsd='molsysmt.structure.get_rmsd',
            contacts='bindingmt.calculate_interface_contacts',
            max_dense_pairs=max_dense_pairs,
        ),
        reference_id=reference_id,
        models=records,
        all_models=_summary(records, list(models), source_ids),
        subset=None if subset is None else _summary(records, subset, source_ids),
    )
    if same_axis:
        report['method'].update(
            mapping_basis='same_axis',
            same_axis_chain_ids=list(same_axis_chain_ids),
            identity_fields=list(_IDENTITY_FIELDS),
            bond_fields=list(_BOND_FIELDS),
        )
    return report, axes


def _compare_pair(msm, models, records, axes, base_id, candidate_id, same_axis):
    base = records[base_id]['contacts']
    difference = _difference(base, records[candidate_id]['contacts'])
    if same_axis:
        n = len(difference['shared'])
        total = len(base['pairs'])
        difference['retention'] = dict(
            numerator=n, denominator=total, value=n / total if total else None
        )
    pairs = _paired_axes(axes[candidate_id], axes[base_id])
    orientation = {
        f'{role}_after_fit_{_ROLES[1 - i]}': _orientation(
            msm,
            models[candidate_id]['molecular_system'],
            models[base_id]['molecular_system'],
            pairs,
            1 - i,
        )
        for i, role in enumerate(_ROLES)
    }
    return difference, orientation


@signal(tags=['api', 'interface', 'comparison'])
@arg_digest(config='bindingmt._argdigest')
def compare_interface_models(
    models,
    *,
    reference_id,
    cutoff,
    subset_ids=None,
    swap_ids=(),
    max_dense_pairs=65536,
    same_axis_chain_ids=None,
):
    """Compare mapped heavy-atom contacts and relative orientation on two query axes.

    Supply a mapping of model IDs to molecular_system and placement (a report
    from model_complex_from_template), optionally with its template. Each
    partner must refer to the same original group and atom indices throughout
    the series. Chain assignment follows placement order unless explicitly
    reversed for a model in swap_ids. The caller certifies equivalence.
    A rejected placement has no molecular system and stays outside coverage.

    For coordinate-only copies of a supplied two-chain protein complex, set
    same_axis_chain_ids to the distinct chain IDs in index order and include
    only molecular_system per entry. This mode checks the full original atom
    and group identities and stored connectivity. A mismatch makes a proposal
    unavailable. The baseline must be valid. No swaps are permitted.
    Terminal caps recognized by MolSysMT retain their heavy contacts and
    original maps. Only amino acids contribute to backbone fits and RMSDs.

    reference_id names the internal baseline. Contact pairs are original
    zero-based group indices in A,B order. The two RMSDs in nm use common
    N/CA/C/O atoms after moving both partners with the opposite partner's fit.
    subset_ids requests a separate summary without altering the baseline.
    Return detached JSON. No model is admitted or statistically weighted here.
    """
    import molsysmt as msm

    report, axes = _series(
        msm,
        models,
        reference_id,
        cutoff,
        subset_ids,
        swap_ids,
        max_dense_pairs,
        same_axis_chain_ids,
    )
    records = report['models']
    for key in axes:
        _validate_axes(axes[key], axes[reference_id])
        record = records[key]
        record['vs_reference'], record['orientation'] = _compare_pair(
            msm,
            models,
            records,
            axes,
            reference_id,
            key,
            same_axis_chain_ids is not None,
        )
    return json_copy(report, 'report')
