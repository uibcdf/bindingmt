"""Summarize repeated native water-probe searches in one fixed receptor frame."""

import base64
from copy import deepcopy

import molsysmt as msm
import numpy as np
import pyunitwizard as puw
from argdigest import arg_digest
from pyunitwizard.record import QuantityRecord

from bindingmt._private.recording import record_decision
from bindingmt._private.serialization import json_copy
from bindingmt._private.smonitor import ArgumentError, signal
from bindingmt.comparison import _same
from bindingmt.core.audit import audit_result
from bindingmt.core.results import DockingResult
from bindingmt.core.search_domain import BoxRegion
from bindingmt.engines.vina import VINA_BOX_DECIMALS, _vina_box
from bindingmt.evaluation import _digest
from bindingmt.preparation.charges import _values_digest
from bindingmt.water_docking import _vina_conditions


def _check(condition, reason):
    if not condition:
        raise ArgumentError(arg_name='probe_results', reason=reason)


def _oxygen_row(record):
    """Verify the declared probe against submitted bytes and the native readback."""
    partner = record['problem_info']['partner']['value']
    order = partner['pdbqt_atom_indices']
    _check(
        partner['n_atoms'] == 3
        and partner['torsion_dof'] == 0
        and sorted(partner['atom_types']) == ['HD', 'HD', 'OA']
        and _same(sorted(order), [0, 1, 2]),
        'Use one prepared rigid OA,HD,HD water probe.',
    )
    metadata = partner['metadata']
    projection = metadata['molecular_projection']
    provenance = record['provenance']
    output = provenance['backend_output']
    captured = provenance['backend_artifacts']['partner']
    text = (
        'pdbqt_text:'
        + base64.b64decode(captured['content_base64'], validate=True).decode()
    )
    tree = msm.form.string_pdbqt_text.get_torsion_tree(text)
    names, types, charges = msm.get(
        text, element='atom', atom_name=True, atom_ff_type=True, partial_charge=True
    )
    if puw.is_quantity(charges):
        charges = puw.get_value(charges, to_unit='elementary_charge')
    declared = [partner['charges'][i] for i in order]
    keys = record['poses'][0]['metadata']['source_atom_keys']
    _check(
        tree is not None
        and tree['torsdof'] == 0
        and not len(tree['branch_atom_pairs'])
        and list(types) == [partner['atom_types'][i] for i in order]
        and list(names) == [partner['atom_names'][i] for i in order]
        and [key['atom_name'] for key in keys] == list(names)
        and [key['atom_id'] for key in keys]
        == [projection['output_atom_ids'][i] for i in order]
        and [key['element'] for key in keys]
        == ['O' if t == 'OA' else 'H' for t in types]
        and _values_digest(partner['charges'])
        == metadata['charge_projection']['prepared_values_sha256']
        and abs(sum(declared)) <= 1e-6
        and np.allclose(charges, declared, atol=0.0005000001, rtol=0),
        'The captured probe must match one neutral prepared water and its atom identities.',
    )
    read = output['pose_reading']['report']
    export = read['export_map']
    _check(
        read['n_input_structures'] == len(record['poses']) == len(output['energies'])
        and export['payload_sha256'] == captured['sha256']
        and _same(export['output_to_source_atom_indices'], order)
        and export['output_atom_ids'] == tree['atom_ids'].tolist()
        and export['output_atom_names'] == list(names)
        and export['output_atom_ff_types'] == list(types)
        and np.array_equal(export['written_partial_charge'], charges)
        and read['n_source_atoms'] == read['n_output_atoms'] == 3
        and _same(read['pdbqt_to_output_atom_indices'], order)
        and _same(read['input_structure_indices'], list(range(len(record['poses']))))
        and read['source_coordinates_reused'] is False
        and read['atom_ff_type'] == list(types)
        and read['charge_unit'] == 'elementary_charge'
        and np.array_equal(read['partial_charge'], charges),
        'Check the probe atom types, charges and pose count in the MolSysMT readback.',
    )
    return list(types).index('OA')


def _search(result):
    record = result.to_dict()
    _check(
        audit_result(record)['status'] == 'consistent',
        'Use consistent native results with capture_backend_inputs=True.',
    )
    settings = _vina_conditions(record, allow_external_receptor=True)
    protocol = deepcopy(settings['protocol'])
    params = protocol['parameters']
    seed = params.pop('seed')
    settings['protocol'] = protocol
    provenance = record['provenance']
    receptor = record['poses'][0]['receptor_state_id']
    _check(
        receptor and params['scoring'] == 'vina' and len(result) <= params['n_poses'],
        'Choose a labeled rigid receptor and ordinary Vina scoring.',
    )
    settings.update(
        receptor_state_id=receptor,
        receptor_sha256=provenance['backend_artifacts']['receptor']['sha256'],
    )
    row = _oxygen_row(record)
    first = record['poses'][0]['metadata']
    energies = provenance['backend_output']['energies']
    points = []
    observations = []
    for i, (pose, item) in enumerate(zip(result, record['poses'], strict=True)):
        meta = item['metadata']
        _check(
            item['rank'] == i + 1
            and item['pose_id'] == f'pose_{i + 1}'
            and item['receptor_state_id'] == receptor
            and item['partner_state_id'] == settings['partner_state_id']
            and item['scores']['vina'] == energies[i][0]
            and meta['pose_atom_order'] == 'verified_pdbqt_order'
            and _same(meta['prepared_atom_indices'], first['prepared_atom_indices'])
            and _same(meta['selected_atom_indices'], meta['prepared_atom_indices'])
            and _same(meta['source_atom_keys'], first['source_atom_keys'])
            and len(item['coordinates']['value']) == 3,
            'Every pose needs its original rank, score and verified probe atom order.',
        )
        points.append(puw.get_value(pose.coordinates, to_unit='nm')[row].tolist())
        observations.append({'seed': seed, 'pose_id': item['pose_id']})
    return settings, record['problem_info']['partner'], seed, points, observations


def _group(points, cutoff, members):
    distances = msm.structure.get_distances(
        points, pbc=False, num_threads=1, use_gpu=False
    )[0]
    grouped = msm.structure.get_distance_clusters(
        distances, cutoff_distance=cutoff, method='single_linkage'
    )
    offsets = grouped['cluster_offsets']
    axis = grouped['member_indices']
    groups = [
        axis[i:j].tolist() for i, j in zip(offsets[:-1], offsets[1:], strict=True)
    ]
    centers = msm.structure.get_center(points, selection=groups, num_threads=1)
    return centers, [[item for i in group for item in members[i]] for group in groups]


def _lengths(values, field):
    return QuantityRecord.from_quantity(
        puw.convert(values, to_unit='angstrom'), field='bindingmt.water_probe.' + field
    ).to_dict()


def _box_position(point, box):
    """Compare a site to the submitted Vina box at the adapter's Å precision."""
    _check(
        box['unit'] == 'angstrom' and box['rounding_decimals'] == VINA_BOX_DECIMALS,
        'Use the recorded Vina box and its submission precision.',
    )
    xyz = puw.get_value(point, to_unit='angstrom')
    margins = np.asarray(box['size']) / 2 - np.abs(xyz - box['center'])
    closest = round(float(np.min(margins)), VINA_BOX_DECIMALS)
    if closest == 0:
        return 'boundary'
    return 'inside' if closest > 0 else 'outside'


def _submitted_region(region):
    center, size = _vina_box(region)
    return dict(
        center=center, size=size, unit='angstrom', rounding_decimals=VINA_BOX_DECIMALS
    )


def _contains_box(outer, inner):
    """Check containment at Vina's recorded submission precision."""
    margin = (np.asarray(outer['size']) - inner['size']) / 2 - np.abs(
        np.asarray(outer['center']) - inner['center']
    )
    return bool(np.all(np.round(margin, VINA_BOX_DECIMALS) >= 0))


@signal(tags=['api', 'docking', 'analysis'])
@arg_digest(config='bindingmt._argdigest')
def summarize_water_probes(
    probe_results: list[DockingResult] | tuple[DockingResult, ...],
    *,
    overlap_cutoff='0.5 angstrom',
    site_cutoff='1.6 angstrom',
    return_recorda: bool = False,
) -> dict | tuple:
    """Group oxygen positions from repeated single-water Vina searches.

    Supply at least two captured, unreranked Vina 1.2.7 results with distinct
    positive seeds. Keep the rigid receptor, validated water probe, box and
    other settings fixed. Use an explicit receptor state ID. Saved results
    need no engine or original files. The caller establishes water chemistry
    before preparation. PDBQT alone cannot establish a chemical graph.

    MolSysMT applies single linkage twice without fitting or periodicity.
    First, average all returned oxygen positions within each overlap cluster.
    Then average those centers with equal weight within each site. Supply
    ordered, non-negative scalar lengths. The combined population must fit
    the MolSysMT default distance-clustering budget (up to 464 poses).

    The JSON report includes angstrom quantity records, zero-based site
    indices, contributing seeds and every (seed, pose_id) pair. Each site's
    box_position uses the minimum signed margin to the submitted box faces
    rounded to six decimals in angstroms. All positions are retained.
    Ordering follows increasing seed and backend rank. Recurrence alone
    cannot establish occupancy. Inconsistent evidence raises ArgumentError.
    With return_recorda=True, also return a record of the grouped population.
    """
    return record_decision(
        'summarize_water_probes',
        'water_probe_grouping',
        return_recorda,
        lambda: _summarize(probe_results, overlap_cutoff, site_cutoff),
        lambda report: dict(
            searches=len(report['seeds']),
            return_counts=report['poses_per_search'],
            overlap_clusters=report['n_overlap_clusters'],
            sites=len(report['sites']),
            report_sha256=_digest(report),
        ),
        inputs=lambda: dict(searches=len(probe_results)),
        parameters=dict(
            provider='molsysmt.structure',
            method='two_pass_single_linkage',
            pbc=False,
            overlap_cutoff_angstrom=float(
                puw.get_value(overlap_cutoff, to_unit='angstrom')
            ),
            site_cutoff_angstrom=float(puw.get_value(site_cutoff, to_unit='angstrom')),
        ),
    )


def _summarize(probe_results, overlap_cutoff, site_cutoff):
    cutoffs = [
        float(puw.get_value(q, to_unit='angstrom'))
        for q in (overlap_cutoff, site_cutoff)
    ]
    if cutoffs[0] > cutoffs[1]:
        raise ArgumentError(
            arg_name='site_cutoff',
            reason='Use a length at least as large as overlap_cutoff.',
        )
    runs = {}
    try:
        for result in probe_results:
            settings, ligand, seed, xyz, observations = _search(result)
            _check(seed not in runs, 'Use distinct seeds across probe results.')
            if not runs:
                common, partner = settings, ligand
            else:
                _check(
                    _same(common, settings) and _same(partner, ligand),
                    'Keep the receptor, probe, box, versions and settings fixed across seeds.',
                )
            runs[seed] = xyz, observations
    except (KeyError, IndexError, TypeError, ValueError, AttributeError) as exc:
        raise ArgumentError(
            arg_name='probe_results',
            reason='Incomplete or malformed water probe evidence.',
        ) from exc

    seeds = sorted(runs)
    coordinates = [point for seed in seeds for point in runs[seed][0]]
    members = [[member] for seed in seeds for member in runs[seed][1]]
    points = puw.quantity([coordinates], 'nm')
    first, groups = _group(points, overlap_cutoff, members)
    centers, grouped = _group(first, site_cutoff, groups)
    sites = []
    for i, group in enumerate(grouped):
        group.sort(key=lambda item: (item['seed'], int(item['pose_id'].split('_')[1])))
        contributing = sorted({m['seed'] for m in group})
        sites.append(
            dict(
                site_index=i,
                box_position=_box_position(centers[0, i], common['backend_box']),
                seeds=contributing,
                n_seeds=len(contributing),
                n_poses=len(group),
                members=group,
            )
        )
    return json_copy(
        dict(
            schema_version='1.0',
            scope='water_probe_sites',
            conditions=common,
            seeds=seeds,
            poses_per_search=[len(runs[seed][0]) for seed in seeds],
            method='two_pass_single_linkage',
            cutoffs=_lengths(puw.quantity(cutoffs, 'angstrom'), 'cutoffs'),
            centers=_lengths(centers[0], 'centers'),
            n_overlap_clusters=len(groups),
            sites=sites,
        ),
        'probe_results',
    )


@signal(tags=['api', 'docking', 'analysis'])
@arg_digest(config='bindingmt._argdigest')
def select_water_probe_site(
    probe_results: list[DockingResult] | tuple[DockingResult, ...],
    *,
    min_seeds: int = 2,
    overlap_cutoff='0.5 angstrom',
    site_cutoff='1.6 angstrom',
    selection_region: BoxRegion | None = None,
    return_recorda: bool = False,
) -> dict | tuple:
    """Select one complete rigid probe pose for a fixed-water control.

    Recheck the searches with summarize_water_probes. Require at least
    min_seeds distinct searches in a site and both its center and a member
    oxygen strictly inside the submitted box. Order eligible members by
    decreasing site support, then ascending native rank, seed and site index.
    The returned angstrom quantity record follows O,H,H order, retaining H
    order from the pose. No coordinates are averaged to create a molecule.

    With selection_region, require a BoxRegion within the original search
    box in the same receptor frame. Group the full population as before,
    then require the site center and member oxygen strictly inside the
    selection region. Only in-region members contribute distinct seed
    support. Record the region declaration and eligible seeds per site.

    A null selection means abstention. This recurrence rule establishes
    neither occupancy nor hydrogen orientation accuracy. The caller supplies
    matching water chemistry and a shared frame for receptor preparation.
    With return_recorda=True also return the compact operation record.
    """
    return record_decision(
        'select_water_probe_site',
        'water_probe_selection',
        return_recorda,
        lambda: _select(
            probe_results, min_seeds, overlap_cutoff, site_cutoff, selection_region
        ),
        lambda report: dict(
            status=report['status'],
            sites=len(report['sites']),
            eligible_sites=sum(bool(s['eligible_members']) for s in report['sites']),
            report_sha256=_digest(report),
        ),
        inputs=lambda: dict(searches=len(probe_results)),
        parameters=dict(
            min_seeds=min_seeds,
            region_restricted=selection_region is not None,
            overlap_cutoff_angstrom=float(
                puw.get_value(overlap_cutoff, to_unit='angstrom')
            ),
            site_cutoff_angstrom=float(puw.get_value(site_cutoff, to_unit='angstrom')),
        ),
    )


def _select(results, minimum, overlap, cutoff, region):
    summary = summarize_water_probes(
        results, overlap_cutoff=overlap, site_cutoff=cutoff
    )
    conditions = summary['conditions']
    submitted = conditions['backend_box']
    region_box = _submitted_region(region) if region is not None else submitted
    if not _contains_box(submitted, region_box):
        raise ArgumentError(
            arg_name='selection_region',
            reason='The selection region must be contained within the submitted probe box.',
        )
    box_centers = (
        QuantityRecord.from_dict(summary['centers']).to_quantity(
            field='bindingmt.water_probe.centers', unit='angstrom'
        )
        if region is not None
        else None
    )
    members = {}
    for result in results:
        seed = result.provenance['seed']
        probe = result.problem_info['partner']['value']
        order = probe['pdbqt_atom_indices']
        rows = sorted(range(3), key=lambda i: probe['atom_types'][order[i]] != 'OA')
        for pose in result:
            members[seed, pose.pose_id] = pose, rows
    sites = []
    candidates = []
    for site in summary['sites']:
        index = site['site_index']
        position = (
            _box_position(box_centers[index], region_box)
            if box_centers is not None
            else site['box_position']
        )
        eligible = []
        if position == 'inside' and site['box_position'] == 'inside':
            for member in site['members']:
                seed = member['seed']
                pose, rows = members[seed, member['pose_id']]
                oxygen = pose.coordinates[rows[0]]
                if _box_position(oxygen, region_box) == 'inside':
                    eligible.append((pose.rank, seed))
        seeds = sorted({seed for _, seed in eligible})
        # Preserve the original support rule for unrestricted saved analyses.
        support = len(seeds) if region is not None else site['n_seeds']
        passes = support >= minimum
        if passes:
            candidates.extend((-support, rank, seed, index) for rank, seed in eligible)
        row = dict(
            site_index=index,
            n_seeds=site['n_seeds'],
            box_position=site['box_position'],
            eligible_members=len(eligible) if passes else 0,
        )
        if region is not None:
            row.update(region_position=position, in_region_seeds=seeds)
        sites.append(row)
    selected = None
    if candidates:
        negative, rank, seed, index = min(candidates)
        pose, rows = members[seed, f'pose_{rank}']
        selected = dict(
            site_index=index,
            n_seeds=-negative,
            seed=seed,
            pose_id=pose.pose_id,
            rank=rank,
            pose_atom_indices=rows,
            coordinates=_lengths(pose.coordinates[rows, :], 'coordinates'),
        )
    restriction = {}
    if region is not None:
        restriction = dict(selection_region=region.to_dict(), selection_box=region_box)
    return json_copy(
        dict(
            schema_version='1.0',
            scope='water_probe_selection',
            status='selected' if selected else 'abstained',
            selected=selected,
            rule='most_seeds_then_rank_seed_site',
            min_seeds=minimum,
            summary_sha256=_digest(summary),
            seeds=summary['seeds'],
            sites=sites,
            conditions=conditions,
            cutoffs=summary['cutoffs'],
            **restriction,
        ),
        'probe_results',
    )
