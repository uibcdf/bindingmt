"""Compare native Vina searches that vary a declared set of rigid waters."""

import base64
from copy import deepcopy
from dataclasses import dataclass

import molsysmt as msm
import numpy as np
import pyunitwizard as puw
import smonitor
from argdigest import arg_digest

from bindingmt._private.serialization import json_copy
from bindingmt._private.smonitor import ArgumentError
from bindingmt.comparison import _assignment_policy, _require, _same
from bindingmt.core.audit import audit_result
from bindingmt.core.protocol import VinaProtocol
from bindingmt.core.results import DockingResult
from bindingmt.core.search_domain import BoxRegion
from bindingmt.engines.vina import _vina_box
from bindingmt.preparation._fixed_waters import project_fixed_waters
from bindingmt.preparation.charges import _values_digest


@dataclass
class _Receptor:
    system: object
    rows: list
    base: list
    sites: dict


def _triplet(values):
    return (
        isinstance(values, list)
        and len(values) == 3
        and all(type(i) is int and i >= 0 for i in values)
        and len(set(values)) == 3
    )


def _sites(metadata, types):
    """Recheck the saved extraction, projection and serial axes independently."""
    if 'fixed_waters' not in metadata:
        return {}, set()
    fixed = metadata['fixed_waters']
    recognition = fixed['recognition']
    _require(
        recognition['method'] == 'explicit_water_graph'
        and recognition['hydrogen_policy'] == 'indexed_atoms_only'
        and fixed['sites'],
        'Supply the original MolSysMT fixed-water decisions.',
    )
    projection = metadata['molecular_projection']
    seen_input = set()
    seen_rows = set()
    sites = {}
    requested = fixed['requested_atom_indices']
    _require(
        all(type(i) is int for i in requested) and requested == sorted(set(requested)),
        'Use the saved input water selection.',
    )
    requested = set(requested)
    for site in fixed['sites']:
        source = site['input_atom_indices']
        selected = site['selected_atom_indices']
        prepared = site['prepared_atom_indices']
        _require(
            _triplet(source)
            and _triplet(selected)
            and _triplet(prepared)
            and seen_input.isdisjoint(source)
            and seen_rows.isdisjoint(prepared)
            and requested.intersection(source) in ({source[0]}, set(source)),
            'Each water needs a distinct, complete O,H,H map and a matching selection.',
        )
        if 'oxygen_atom_id' in site:
            _require(
                site['oxygen_atom_id'] == projection['source_atom_ids'][selected[0]],
                'Water oxygen identity disagrees with the projection.',
            )
        sites[source[0]] = site
        seen_input.update(source)
        seen_rows.update(prepared)
    expected = deepcopy(fixed)
    project_fixed_waters(expected, projection, types)
    _require(
        _same(fixed, expected) and seen_input.issuperset(requested),
        'Water projection or PDBQT serials disagree with the saved selection.',
    )
    return sites, seen_rows


def _receptor(declaration, artifact):
    """Read the actual submitted rigid receptor using the molecular provider."""
    metadata = declaration['metadata']
    projection = metadata['molecular_projection']
    count = declaration['n_atoms']
    text = base64.b64decode(artifact['content_base64'], validate=True).decode()
    system = msm.convert('pdbqt_text:' + text, to_form='molsysmt.MolSys')

    def column(name):
        return msm.get(system, element='atom', **{name: True})

    types = declaration['atom_types']
    charges = column('partial_charge')
    if puw.is_quantity(charges):
        charges = puw.get_value(charges, to_unit='elementary_charge')
    _require(
        msm.get(system, n_atoms=True) == count == metadata['retained_n_atoms']
        and list(map(int, column('atom_id'))) == list(range(1, count + 1))
        and list(column('atom_name')) == declaration['atom_names']
        and list(column('group_name')) == declaration['group_names']
        and list(map(int, column('group_id'))) == declaration['group_ids']
        and list(column('atom_ff_type')) == types
        and len(declaration['charges']) == count
        and _values_digest(declaration['charges'])
        == metadata['charge_projection']['prepared_values_sha256']
        and np.allclose(charges, declaration['charges'], atol=0.0005000001, rtol=0)
        and _same(
            projection['output_to_source_atom_indices'],
            metadata['retained_atom_indices'],
        ),
        'The prepared receptor disagrees with its captured PDBQT or atom projection.',
    )
    sites, fixed = _sites(metadata, types)
    base = [i for i in range(count) if i not in fixed]
    _require(base, 'Use a nonempty base receptor.')
    # Preserve both the declared charge and the value rounded for Vina.
    rows = list(
        zip(
            projection['output_atom_ids'],
            declaration['atom_names'],
            declaration['group_names'],
            declaration['group_ids'],
            types,
            declaration['charges'],
            np.asarray(charges).tolist(),
            strict=True,
        )
    )
    return _Receptor(system, rows, base, sites)


def _match_atoms(first, second, indices, other_indices, label):
    reason = f'The {label} must have identical ordered atoms, types, charges and coordinates.'
    _require(
        _same(
            [first.rows[i] for i in indices], [second.rows[i] for i in other_indices]
        ),
        reason,
    )
    rmsd = msm.structure.get_rmsd(
        first.system,
        selection=indices,
        reference_molecular_system=second.system,
        reference_selection=other_indices,
    )
    _require(float(puw.get_value(rmsd[0], to_unit='angstrom')) == 0.0, reason)


def _native_protocol(record, allowed_scoring):
    """Check settings common to computed and external Vina grids."""
    provenance = record['provenance']
    problem = record['problem_info']
    protocol = VinaProtocol.from_dict(record['protocol_info'])
    scoring = protocol.scoring
    output = provenance['backend_output']
    engine = output['engine_info']
    calls = output['resolved_calls']
    history = provenance['ranking_history']
    top = record['poses'][0]
    _require(
        provenance['backend'] == 'vina'
        and provenance['backend_version'] == '1.2.7'
        and output['format'] == 'vina_python_docking@1'
        and scoring in allowed_scoring
        and scoring == engine['scoring_function']
        and protocol.capture_backend_inputs
        and _same(protocol.to_dict(), provenance['protocol'])
        and len(history) == 1
        and history[0]['origin'] == 'backend'
        and history[0]['score_name'] == scoring
        and history[0]['ascending']
        and top['rank'] == 1
        and top['scores'][scoring] == output['energies'][0][0]
        and output['energy_unit'] == 'kcal/mol'
        and output['energy_columns'][0] == 'total',
        'Supply original Vina 1.2.7 results in backend order with the expected scoring.',
    )
    _require(
        protocol.seed is not None
        and protocol.seed > 0
        and protocol.seed == provenance['seed'] == engine['seed']
        and protocol.cpu > 0,
        'Set an explicit positive seed and CPU count for both searches.',
    )
    domain = problem['search_domain']
    _require(
        domain['type'] == 'BoxRegion'
        and _same(domain, provenance['search_domain'])
        and problem['constraints'] == []
        and problem['search_guidance'] == [],
        'Supply the original unconstrained BoxRegion.',
    )
    center, size = _vina_box(BoxRegion.from_dict(domain))
    box = provenance['backend_box']
    context = top['metadata']['score_definitions'][scoring]['context']
    _require(
        box['unit'] == 'angstrom'
        and center == box['center']
        and size == box['size']
        and context['weights'] == list(engine['weights'])
        and calls['dock']['exhaustiveness'] == protocol.exhaustiveness
        and calls['dock']['n_poses'] == calls['energies']['n_poses'] == protocol.n_poses
        and calls['energies']['energy_range']
        == float(puw.get_value(protocol.energy_range, to_unit='kcal/mol')),
        'The recorded Vina settings disagree with the protocol, box or score.',
    )
    return protocol


def _vina_conditions(record, *, allow_external_receptor=False):
    """Check computed maps and supplied preparations."""
    scoring = _native_protocol(record, ('vina', 'vinardo')).scoring
    provenance = record['provenance']
    problem = record['problem_info']
    domain = problem['search_domain']
    box = provenance['backend_box']
    output = provenance['backend_output']
    engine = output['engine_info']
    calls = output['resolved_calls']
    maps = calls['compute_vina_maps']
    top = record['poses'][0]
    context = top['metadata']['score_definitions'][scoring]['context']
    _require(
        box['center'] == maps['center'] == engine['box_center']
        and box['size'] == maps['box_size'] == engine['box_size']
        and engine['flex_receptor'] is None
        and context['grid_spacing'] == {'value': maps['spacing'], 'unit': 'angstrom'}
        and maps['spacing'] == engine['box_spacing'],
        'The recorded Vina settings disagree with the computed grid.',
    )
    for role in ('partner', 'receptor'):
        prep = provenance['preparation'][role]
        if (
            role == 'receptor'
            and allow_external_receptor
            and problem[role]['type'] == 'string'
        ):
            _require(
                prep['mode'] == 'provided'
                and prep['metadata'] is None
                and prep['state_id'] is None
                and problem['metadata']['receptor_state_id']
                == top['receptor_state_id'],
                'Give the external receptor a matching receptor_state_id.',
            )
            continue
        _require(
            prep['mode'] == 'provided'
            and problem[role]['type'] == 'object'
            and prep['state_id']
            == problem[role]['value']['state_id']
            == top[role + '_state_id']
            and _same(prep['metadata'], problem[role]['value']['metadata']),
            'Use the original prepared ligand and receptor with matching preparation records.',
        )
    ligand = problem['partner']['value']
    partner = provenance['backend_artifacts']['partner']
    _require(
        top['metadata']['pose_atom_order'] == 'verified_pdbqt_order'
        and engine['ligands'] == [base64.b64decode(partner['content_base64']).decode()]
        and _same(
            top['metadata']['prepared_atom_indices'], ligand['pdbqt_atom_indices']
        )
        and len(top['coordinates']['value']) == ligand['n_atoms'],
        'Use the verified prepared ligand order.',
    )
    return {
        'versions': {
            k: provenance[k]
            for k in ('backend_version', 'bindingmt_version', 'molsysmt_version')
        },
        'protocol': provenance['protocol'],
        'search_domain': domain,
        'backend_box': box,
        'resolved_calls': calls,
        'no_refine': engine['no_refine'],
        'box_even_elements': engine['box_even_elements'],
        'weights': context['weights'],
        'preparation_assessment': context['preparation_assessment'],
        'partner_sha256': context['partner_sha256'],
        'partner_state_id': ligand['state_id'],
    }


def _conditions(record):
    settings = _vina_conditions(record)
    metadata = record['problem_info']['receptor']['value']['metadata']
    return {
        **settings,
        'base_selection': metadata['selection'],
        'hydrogen_policy': metadata['hydrogen_policy'],
        'charge_policy': _assignment_policy(metadata['partial_charge_assignment']),
        'typing_policy': _assignment_policy(metadata['atom_type_assignment']),
    }


def _arm(result):
    record = result.to_dict()
    _require(
        audit_result(record)['status'] == 'consistent',
        'Supply complete, consistent results obtained with capture_backend_inputs=True.',
    )
    conditions = _conditions(record)
    top = record['poses'][0]
    receptor = record['problem_info']['receptor']['value']
    artifact = record['provenance']['backend_artifacts']['receptor']
    view = _receptor(receptor, artifact)
    scoring = conditions['protocol']['parameters']['scoring']
    observation = {
        'receptor_state_id': receptor['state_id'],
        'receptor_sha256': artifact['sha256'],
        'sites': list(view.sites.values()),
        'n_poses': len(result),
        'pose_id': top['pose_id'],
        'score': {'name': scoring, 'value': top['scores'][scoring], 'unit': 'kcal/mol'},
    }
    return conditions, record['problem_info']['partner'], view, observation


def _changes(first, second):
    _match_atoms(first, second, first.base, second.base, 'base receptor')
    left, right = first.sites, second.sites
    common = sorted(left.keys() & right.keys())
    _require(
        left.keys() != right.keys(),
        'Select different fixed waters for the two searches.',
    )
    removed = sorted(left.keys() - right.keys())
    added = sorted(right.keys() - left.keys())
    for oxygen in common:
        a, b = left[oxygen], right[oxygen]
        _require(
            _same(a['input_atom_indices'], b['input_atom_indices'])
            and _same(
                {k: v for k, v in a.items() if k.startswith('oxygen_')},
                {k: v for k, v in b.items() if k.startswith('oxygen_')},
            ),
            'Shared water identities must match on the modeled input.',
        )
        _match_atoms(
            first,
            second,
            a['prepared_atom_indices'],
            b['prepared_atom_indices'],
            'shared water',
        )
    _require(
        {i for o in removed for i in left[o]['input_atom_indices']}.isdisjoint(
            i for o in added for i in right[o]['input_atom_indices']
        ),
        'The two water selections overlap on incompatible input atoms.',
    )
    return {'added': added, 'removed': removed, 'shared': common}


@smonitor.signal(tags=['api', 'analysis', 'comparison'])
@arg_digest(config='bindingmt._argdigest')
def compare_fixed_water_docking(
    result: DockingResult, other_result: DockingResult
) -> dict:
    """Compare two native docking results from one modeled receptor source.

    Prepare both receptors with the same base selection, vary only
    ``fixed_waters``, and use one prepared ligand, BoxRegion and VinaProtocol
    with explicit positive seed, CPU count and ``capture_backend_inputs=True``.
    Both results may be reopened from JSON. A mismatch raises ArgumentError.

    The detached report describes the change from result to other_result.
    Water keys are zero-based oxygen indices on the common input. The RMSD
    covers the verified prepared ligand atoms in the top poses, including
    retained H, without alignment or symmetry correction. Each native score
    stays with its own receptor. No new searches or scoring are performed.
    """
    try:
        conditions, ligand, first, before = _arm(result)
        other, partner, second, after = _arm(other_result)
        for key, value in conditions.items():
            _require(
                _same(value, other[key]), f'Different docking conditions for {key}.'
            )
        _require(
            _same(ligand, partner)
            and _same(
                result.top_pose.metadata['source_atom_keys'],
                other_result.top_pose.metadata['source_atom_keys'],
            ),
            'Use the same prepared ligand and verified atom identities.',
        )
        _require(
            before['receptor_sha256'] != after['receptor_sha256'],
            'Use two distinct captured receptor inputs.',
        )
        changes = _changes(first, second)
    except (KeyError, IndexError, AttributeError, TypeError, ValueError) as exc:
        raise ArgumentError(
            arg_name='comparison',
            reason='Incomplete or malformed fixed-water docking evidence.',
        ) from exc

    rmsd = result.top_pose.get_rmsd(other_result.top_pose)
    return json_copy(
        {
            'schema_version': '1.0',
            'scope': 'fixed_water_docking',
            'conditions': conditions,
            'base_n_atoms': len(first.base),
            'before': before,
            'after': after,
            'water_oxygen_indices': changes,
            'top_pose_rmsd': {
                'value': float(puw.get_value(rmsd, to_unit='angstrom')),
                'unit': 'angstrom',
            },
        },
        'comparison',
    )
