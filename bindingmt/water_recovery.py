"""Within-method recovery of the same physical ligand across water controls."""

from collections import Counter
from collections.abc import Mapping
from hashlib import sha256

import molsysmt as msm
import numpy as np
import pyunitwizard as puw
from argdigest import arg_digest
from pyunitwizard.record import QuantityRecord

from bindingmt._private.recording import record_decision
from bindingmt._private.serialization import json_copy
from bindingmt._private.smonitor import ArgumentError, signal
from bindingmt.comparison import _same
from bindingmt.core.outcome import DockingOutcome
from bindingmt.core.results import DockingPose, DockingResult
from bindingmt.engines._vina_ad4 import _angstrom
from bindingmt.evaluation import _coordinates_record, _digest, evaluate_redocking
from bindingmt.water_docking import _arm, _changes, _native_protocol
from bindingmt.water_probes import _contains_box, select_water_probe_site
from bindingmt.water_sites import _checked_inputs


def _check(valid, reason):
    if not valid:
        raise ArgumentError(arg_name='water_pairs', reason=reason)


def _ad4(result, record, wet):
    """Read each raw MODEL again and compare its physical axis to the input."""
    ad4, _, xyz, physical = _checked_inputs(result, hydrated=wet)
    _native_protocol(record, ('ad4',))
    p = record['provenance']
    maps = ad4['maps']
    required = sorted(
        set(maps['ligand_types']) | {'d', 'e'} | ({'W'} if wet else set())
    )
    _check(
        sorted(maps['required_map_types']) == required
        and 'W' in maps['map_types']
        and all(
            np.allclose(
                _angstrom(maps['grid'], key), p['backend_box'][key], rtol=0, atol=1e-12
            )
            for key in ('center', 'size')
        ),
        'Use matching external grids including a reviewed W map.',
    )
    for pose, raw in zip(result, xyz, strict=True):
        saved = puw.get_value(pose.coordinates, to_unit='angstrom')
        _check(
            np.shape(saved) == raw.shape
            and np.allclose(saved, raw, atol=1e-10, rtol=0),
            'The physical poses disagree with the raw AD4 models.',
        )
    inventory = {
        k: v for k, v in maps.items() if k not in ('hydrated', 'required_map_types')
    }
    return dict(
        grid_inventory_sha256=_digest(inventory),
        receptor_sha256=p['backend_artifacts']['receptor']['sha256'],
        receptor_state_id=result.top_pose.receptor_state_id,
        physical_sha256=sha256(
            physical.removeprefix('pdbqt_text:').encode()
        ).hexdigest(),
    )


def _probe_selection(method, options):
    if method != 'predicted':
        if options is not None:
            raise ArgumentError(
                arg_name='probe_options', reason='Only predicted waters use probes.'
            )
        return None
    if (
        not options
        or 'probe_results' not in options
        or set(options)
        - {
            'probe_results',
            'min_seeds',
            'overlap_cutoff',
            'site_cutoff',
            'selection_region',
        }
    ):
        raise ArgumentError(
            arg_name='probe_options',
            reason='Supply the probe searches and optional selection thresholds.',
        )
    return select_water_probe_site(**options)


def _fixed(result, wet, selection):
    settings, partner, view, observation = _arm(result)
    _check(bool(view.sites) == wet, 'Compare a dry receptor to explicit fixed waters.')
    if selection is not None:
        conditions = selection['conditions']
        probe_box = conditions['backend_box']
        ligand_box = settings['backend_box']
        compatible = _same(ligand_box, probe_box) or (
            _same(selection.get('selection_box'), probe_box)
            and _contains_box(ligand_box, probe_box)
        )
        _check(
            settings['protocol']['parameters']['scoring'] == 'vina'
            and compatible
            and _same(settings['versions'], conditions['versions']),
            'Use matching Vina producer versions and the same box or an explicit probe region inside the ligand box.',
        )
        if wet:
            selected = selection['selected']
            _check(
                selected and len(view.sites) == 1,
                'Use exactly one selected probe water.',
            )
            expected = QuantityRecord.from_dict(selected['coordinates']).to_quantity(
                field='bindingmt.water_probe.coordinates', unit='angstrom'
            )
            (site,) = view.sites.values()
            indices = site['prepared_atom_indices']
            coords = msm.get(view.system, element='atom', coordinates=True)[
                0, indices, :
            ]
            _check(
                np.allclose(
                    puw.get_value(coords, to_unit='angstrom'),
                    puw.get_value(expected, to_unit='angstrom'),
                    rtol=0,
                    atol=0.0005000001,
                ),
                'The submitted O,H,H coordinates differ from the selected probe pose.',
            )
        else:
            _check(
                observation['receptor_sha256'] == conditions['receptor_sha256']
                and observation['receptor_state_id'] == conditions['receptor_state_id'],
                'The probe searches require this dry receptor.',
            )
    return dict(
        physical_sha256=settings['partner_sha256'],
        partner_declaration_sha256=_digest(partner),
        preparation_sha256=_digest(
            {
                k: settings[k]
                for k in (
                    'hydrogen_policy',
                    'base_selection',
                    'charge_policy',
                    'typing_policy',
                    'preparation_assessment',
                )
            }
        ),
    ), view


def _search(result, seed, wet, method, selection):
    record = result.to_dict()
    p = record['provenance']
    output = p['backend_output']
    engine = output['engine_info']
    calls = output['resolved_calls']
    protocol = record['protocol_info']
    settings = protocol['parameters'].copy()
    _check(
        settings.pop('seed') == seed
        and 0 < len(result) <= settings['n_poses']
        and len(result) == len(output['energies']),
        'Use the registered seed and the complete returned pose population.',
    )
    scoring = settings['scoring']
    top = record['poses'][0]
    for i, pose in enumerate(record['poses']):
        _check(
            pose['rank'] == i + 1
            and pose['pose_id'] == f'pose_{i + 1}'
            and pose['scores'][scoring] == output['energies'][i][0]
            and all(
                pose[key] == top[key]
                for key in ('receptor_state_id', 'partner_state_id')
            )
            and _same(
                pose['metadata'].get('source_atom_keys'),
                top['metadata'].get('source_atom_keys'),
            )
            and len(pose['coordinates']['value']) == len(top['coordinates']['value']),
            'Keep native pose order, atom identities, states and scores.',
        )
    if method == 'hydrated':
        shared = _ad4(result, record, wet)
        view = None
    else:
        shared, view = _fixed(result, wet, selection)
    common = dict(
        **shared,
        settings=settings,
        versions={
            key: p[key]
            for key in ('backend_version', 'bindingmt_version', 'molsysmt_version')
        },
        backend_box=p['backend_box'],
        domain_sha256=_digest(p['search_domain']),
        dock=calls['dock'],
        energies=calls['energies'],
        computed_maps=calls.get('compute_vina_maps'),
        weights=list(engine['weights']),
        no_refine=engine.get('no_refine'),
        box_even_elements=engine.get('box_even_elements'),
        partner_state_id=top['partner_state_id'],
        atom_keys_sha256=_digest(top['metadata'].get('source_atom_keys')),
    )
    inputs = dict(
        receptor_sha256=p['backend_artifacts']['receptor']['sha256'],
        partner_sha256=p['backend_artifacts']['partner']['sha256'],
        receptor_state_id=top['receptor_state_id'],
        receptor_declaration_sha256=_digest(record['problem_info']['receptor']['value'])
        if view is not None
        else None,
    )
    return common, inputs, view


def _resolve(item, seed):
    if isinstance(item, DockingOutcome):
        declared = item.protocol_info.get('parameters', {}).get('seed')
        _check(declared in (None, seed), 'The outcome declares another seed.')
        if item.status == 'failure':
            return None, dict(status='failed', error=item.error)
        item = item.result
    if item is None:
        return None, dict(status='unavailable')
    _check(
        isinstance(item, DockingResult),
        'Supply a result, outcome or None for each arm.',
    )
    if not len(item):
        _check(
            item.provenance.get('seed', seed) == seed,
            'The empty result declares another seed.',
        )
        return None, dict(status='empty', n_poses=0)
    return item, None


def _measure(result, indices, reference, cutoff, cap):
    _check(
        max(indices) < result.top_pose.n_atoms,
        'Check the physical ligand atom indices.',
    )
    poses = [
        DockingPose(
            pose.coordinates[list(indices), :],
            pose_id=pose.pose_id,
            rank=pose.rank,
            partner_state_id=pose.partner_state_id,
            receptor_state_id=pose.receptor_state_id,
        )
        for pose in result
    ]
    report = evaluate_redocking(
        DockingResult(poses), reference, rmsd_cutoff=cutoff, top_n=(1,)
    )

    def compact(row):
        return {
            key: row[key]
            for key in ('pose_id', 'rank', 'rmsd', 'recovered', 'coordinates_sha256')
        }

    return dict(
        status='evaluated',
        n_poses=len(result),
        short=len(result) < cap,
        first=compact(report['first_pose']),
        best=compact(report['closest_pose']),
        result_sha256=_digest(result.to_dict()),
    )


def _tally(rows):
    complete = [row for row in rows if row['paired']]
    counts = dict(
        planned=len(rows), paired=len(complete), unpaired=len(rows) - len(complete)
    )
    for role in ('dry', 'water'):
        counts[role] = dict(
            status=dict(Counter(row[role]['status'] for row in rows)),
            short=sum(row[role].get('short', False) for row in rows),
        )
    for position in ('first', 'best'):
        table = dict(both=0, dry_only=0, water_only=0, neither=0)
        for row in complete:
            dry, water = (row[role][position]['recovered'] for role in ('dry', 'water'))
            key = (
                ('both' if water else 'dry_only')
                if dry
                else ('water_only' if water else 'neither')
            )
            table[key] += 1
        counts[position] = table
    return counts


def _compare(pairs, method, reference, indices, cutoff, options):
    if not puw.is_quantity(reference) or not puw.check(
        reference, dimensionality={'[L]': 1}
    ):
        raise ArgumentError(
            arg_name='reference', reason='Supply one positional coordinate quantity.'
        )
    target = _coordinates_record(reference, 'reference')
    if len(target['value']) != len(indices):
        raise ArgumentError(
            arg_name='reference', reason='Supply one XYZ row per selected ligand atom.'
        )
    _check(
        pairs and all(type(k) is int and k > 0 for k in pairs),
        'Register positive integer seeds.',
    )
    selection = _probe_selection(method, options)
    rows, inputs, views = [], {}, {}
    common = None
    for seed in sorted(pairs):
        pair = pairs[seed]
        _check(
            isinstance(pair, Mapping) and set(pair) == {'dry', 'water'},
            'Declare dry and water arms for every seed. Use None for unavailable searches.',
        )
        row = dict(seed=seed)
        for role in ('dry', 'water'):
            result, missing = _resolve(pair[role], seed)
            if missing is not None:
                row[role] = missing
                continue
            conditions, arm, view = _search(
                result, seed, role == 'water', method, selection
            )
            if common is None:
                common = conditions
            for key in common:
                _check(
                    _same(common[key], conditions[key]),
                    f'Incompatible searches for {key}.',
                )
            _check(
                _same(inputs.setdefault(role, arm), arm),
                f'The captured {role} inputs differ across seeds.',
            )
            if view is not None:
                views.setdefault(role, view)
            row[role] = _measure(
                result, indices, reference, cutoff, common['settings']['n_poses']
            )
        row['paired'] = all(row[r]['status'] == 'evaluated' for r in ('dry', 'water'))
        rows.append(row)
    changes = _changes(views['dry'], views['water']) if len(views) == 2 else None
    return json_copy(
        dict(
            schema_version='1.0',
            scope='water_docking_recovery',
            water_method=method,
            conditions=common,
            inputs=inputs,
            water_oxygen_indices=changes,
            probe_selection_sha256=_digest(selection) if selection else None,
            probe_status=selection['status'] if selection else None,
            criterion=dict(
                metric='positional_rmsd',
                unit='angstrom',
                alignment='none',
                symmetry_correction='none',
                comparison='<=',
                cutoff=float(puw.get_value(cutoff, to_unit='angstrom')),
                pose_atom_indices=list(indices),
                reference_sha256=_digest(target),
            ),
            counts=_tally(rows),
            seeds=rows,
        ),
        'water_pairs',
    )


@signal(tags=['api', 'analysis', 'docking'])
@arg_digest(config='bindingmt._argdigest')
def compare_water_recovery(
    water_pairs: Mapping,
    reference,
    *,
    water_method: str,
    pose_atom_indices,
    rmsd_cutoff,
    probe_options: Mapping | None = None,
    return_recorda: bool = False,
) -> dict | tuple:
    """Compare one water intervention with its matched dry control across seeds.

    Map positive integer seeds to mappings with exactly dry and water entries.
    Supply captured native DockingResult objects, DockingOutcome objects or
    None for unavailable searches. Keep one case, protocol and intervention
    per call. Failed, empty and unavailable arms retain their slots. Only
    complete pairs enter the first and best recovery counts. Short nonempty
    returns count, with their actual population.

    For 'fixed', use the same modeled source and explicitly chosen waters.
    For 'predicted', supply probe_options with probe_results and any thresholds
    for select_water_probe_site. The single submitted water must reproduce
    that selection on the dry receptor. Use the same search box for both
    partners, or supply selection_region equal to the submitted probe box
    and contained within the ligand box. For 'hydrated', use AD4 dry and W
    searches from the same complete external inventory, with identical
    physical ligand PDBQT. No cross-method energy comparison is performed.

    Supply an ordered sequence of unique zero-based physical pose_atom_indices
    and matching reference coordinate lengths in one receptor frame. The caller
    owns this correspondence and the origin of fixed waters. Measure positional
    RMSD without fitting or symmetry. Use an inclusive length rmsd_cutoff.
    Incompatible evidence raises ArgumentError. With return_recorda=True
    also return the operation record with counts and a report digest.
    """

    def compare():
        try:
            return _compare(
                water_pairs,
                water_method,
                reference,
                pose_atom_indices,
                rmsd_cutoff,
                probe_options,
            )
        except (KeyError, IndexError, AttributeError, TypeError, ValueError) as exc:
            raise ArgumentError(
                arg_name='water_pairs',
                reason='Incomplete or malformed water search evidence.',
            ) from exc

    return record_decision(
        'compare_water_recovery',
        'water_docking_recovery',
        return_recorda,
        compare,
        lambda report: dict(counts=report['counts'], report_sha256=_digest(report)),
        inputs=lambda: dict(seeds=len(water_pairs), atoms=len(pose_atom_indices)),
        parameters=dict(
            water_method=water_method,
            rmsd_cutoff_angstrom=float(puw.get_value(rmsd_cutoff, to_unit='angstrom')),
        ),
    )
