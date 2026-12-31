"""Reconcile per-pose AD4 decisions, geometry and optional reference outcomes."""

from collections import Counter
from collections.abc import Mapping
from math import isfinite

import numpy as np
import pyunitwizard as puw
from argdigest import arg_digest
from pyunitwizard.record import QuantityRecord, RecordError

from bindingmt._private.interface_records import _digest, _require
from bindingmt._private.recording import record_decision
from bindingmt._private.serialization import json_copy
from bindingmt._private.smonitor import ArgumentError, signal
from bindingmt.aggregation import _validate_evaluation
from bindingmt.core.results import DockingPose, DockingResult
from bindingmt.evaluation import _coordinates_record
from bindingmt.water_evaluation import _compare, _length
from bindingmt.water_screening import screen_water_sites


def _check(ok, reason):
    _require(ok, 'water_runs', reason)


def _quantity(report, key):
    return QuantityRecord.from_dict(report[key]).to_quantity(
        field='bindingmt.water_sites.' + key, unit='angstrom'
    )


def _same_report(saved, expected):
    """Keep decisions exact. Unit conversion may round measured lengths."""
    if type(saved) is not type(expected):
        return False
    if isinstance(expected, dict):
        if saved.keys() != expected.keys():
            return False
        if 'manifest' in expected:
            if expected['manifest'] != saved['manifest']:
                return False
            field = expected['manifest']['field']
            measured = QuantityRecord.from_dict(saved).to_quantity(
                field=field, unit='angstrom'
            )
            return np.allclose(
                puw.get_value(measured, to_unit='angstrom'),
                expected['values'],
                rtol=1e-12,
                atol=1e-12,
            )
        return all(_same_report(saved[k], v) for k, v in expected.items())
    if isinstance(expected, list):
        return len(saved) == len(expected) and all(
            _same_report(a, b) for a, b in zip(saved, expected)
        )
    return saved == expected


def _references(classified, geometry, reference):
    if reference is None:
        return {}
    _check(
        reference['schema_version'] == '1.0'
        and reference['scope'] == 'autodock4_water_site_evaluation'
        and reference['method'] == 'mutual_nearest'
        and reference['tie_policy'] == 'first_local_position'
        and reference['pbc'] is False
        and all(
            reference[k] == geometry[k] for k in ('ad4_sha256', 'classification_sha256')
        ),
        'Use the oxygen comparison belonging to this classification.',
    )
    ids = reference['oxygen_indices']
    _check(
        isinstance(ids, list)
        and all(type(i) is int and i >= 0 for i in ids)
        and len(set(ids)) == len(ids),
        'Invalid oxygen axis.',
    )
    cutoff = puw.get_value(_quantity(reference, 'site_cutoff'), to_unit='angstrom')
    _check(
        np.shape(cutoff) == () and isfinite(cutoff) and cutoff >= 0,
        'Invalid match cutoff.',
    )
    coords = None
    if ids:
        coords = _quantity(reference, 'oxygen_coordinates')[None, :, :]
        _check(coords.shape == (1, len(ids), 3), 'Invalid oxygen coordinates.')
    else:
        _check(
            reference['oxygen_coordinates'] is None, 'Unexpected oxygen coordinates.'
        )
    rows = {}
    for pose, saved in zip(classified['poses'], reference['poses'], strict=True):
        expected = _compare(pose, ids, coords, float(cutoff))
        _check(
            _same_report(saved, expected),
            'Oxygen matches disagree with the saved positions.',
        )
        rows[pose['pose_id']] = saved
    return rows


def _ligand_rows(name, result, classified, evaluation):
    if evaluation is None:
        return {}
    report, _ = _validate_evaluation(evaluation, name)
    _check(
        report['reference']['kind'] == 'coordinates',
        'Hydrated poses require an explicit positional ligand reference.',
    )
    target = puw.quantity(report['reference']['coordinates']['value'], 'angstrom')
    info = report['context']['problem_info']
    if 'raw_sha256' in info:
        _check(
            info['raw_sha256'] == classified['raw_sha256'], 'Ligand capture mismatch.'
        )
    indices = info.get('physical_indices')
    rows = {}
    for pose, row in zip(result, report['poses'], strict=True):
        coords = pose.coordinates
        if indices is not None:
            _check(
                isinstance(indices, list)
                and indices
                and all(type(i) is int and 0 <= i < pose.n_atoms for i in indices)
                and len(set(indices)) == len(indices),
                'Invalid physical ligand projection.',
            )
            coords = coords[indices, :]
        _check(
            all(
                row[k] == getattr(pose, k)
                for k in ('pose_id', 'rank', 'receptor_state_id', 'partner_state_id')
            )
            and row['n_atoms'] == len(coords)
            and row['coordinates_sha256']
            == _digest(_coordinates_record(coords, 'water_runs')),
            'Ligand evaluation and pose population disagree.',
        )
        value = puw.get_value(DockingPose(coords).get_rmsd(target), to_unit='angstrom')
        _check(
            np.isclose(value, row['rmsd'], rtol=1e-12, atol=1e-12),
            'Ligand RMSD disagrees with the supplied reference.',
        )
        rows[pose.pose_id] = dict(rmsd_angstrom=row['rmsd'], recovered=row['recovered'])
    return rows


def _merge(pose, screen, reference, ligand):
    measured = reference is not None and reference['status'] == 'compared'
    matches = (
        {m['serial']: m['oxygen_index'] for m in reference['matches']}
        if measured
        else {}
    )
    geometry = {s['serial']: s for s in screen['sites']}
    rows = []
    for decision in pose['sites']:
        serial = decision['serial']
        site = geometry.get(serial)
        rows.append(
            dict(
                serial=serial,
                status=decision['status'],
                reason=decision['reason'],
                provider_label=decision['provider_label'],
                coordinates_nm=decision['coordinates_nm'],
                overlaps=site['overlaps'] if site else None,
                overlapping_serials=site['overlapping_serials'] if site else None,
                bridge_candidate=site['bridge_candidate'] if site else None,
                matched=serial in matches if measured and site else None,
                oxygen_index=matches.get(serial),
            )
        )
    return dict(
        pose_id=pose['pose_id'],
        rank=pose['rank'],
        model_id=pose['model_id'],
        receptor_state_id=pose['receptor_state_id'],
        partner_state_id=pose['partner_state_id'],
        reference_status=reference['status'] if reference else 'not_supplied',
        n_matches=len(matches) if measured else None,
        missed_oxygen_indices=reference['missed_oxygen_indices'] if measured else None,
        n_overlapping=sum(bool(r['overlaps']) for r in rows),
        n_candidates=sum(r['bridge_candidate'] is True for r in rows),
        ligand=ligand,
        sites=rows,
    )


def _run(name, run, overlap, contact):
    _check(
        isinstance(run, Mapping)
        and {'result', 'classification'}
        <= set(run)
        <= {'result', 'classification', 'screen', 'evaluation', 'ligand_evaluation'},
        'Supply a result, classification and optional screen, evaluation and ligand_evaluation.',
    )
    result = run['result']
    _check(
        isinstance(result, DockingResult), 'Reopen the captured DockingResult first.'
    )
    classified = json_copy(run['classification'], 'classification')
    geometry = screen_water_sites(
        result, classified, overlap_cutoff=overlap, contact_cutoff=contact
    )
    if 'screen' in run:
        _check(
            _same_report(json_copy(run['screen'], 'screen'), geometry),
            'Saved screen or thresholds disagree with the result.',
        )
    reference = json_copy(run.get('evaluation'), 'evaluation')
    observed = _references(classified, geometry, reference)
    ligand = json_copy(run.get('ligand_evaluation'), 'ligand_evaluation')
    rmsds = _ligand_rows(name, result, classified, ligand)
    poses = [
        _merge(p, g, observed.get(p['pose_id']), rmsds.get(p['pose_id']))
        for p, g in zip(classified['poses'], geometry['poses'], strict=True)
    ]
    p = result.provenance
    protocol = p['protocol']['parameters']
    seed = p['seed']
    _check(
        type(seed) is int and seed == protocol['seed'] and seed > 0,
        'Require a recorded positive seed.',
    )
    measured = any(row['n_matches'] is not None for row in poses)
    return dict(
        seed=seed,
        ad4_sha256=classified['ad4_sha256'],
        classification_sha256=geometry['classification_sha256'],
        screen_sha256=_digest(run.get('screen', geometry)),
        evaluation_sha256=_digest(reference) if reference else None,
        ligand_evaluation_sha256=_digest(ligand) if ligand else None,
        receptor_sha256=classified['receptor_sha256'],
        partner_sha256=p['backend_artifacts']['partner']['sha256'],
        protocol=protocol,
        requested=protocol['n_poses'],
        returned=len(poses),
        site_cutoff=reference['site_cutoff'] if reference else None,
        oxygen_indices=reference['oxygen_indices'] if reference else None,
        reference_info=reference['reference_info'] if reference else None,
        ligand_reference_sha256=ligand['reference']['snapshot_sha256']
        if ligand
        else None,
        physical_indices=ligand['context']['problem_info'].get('physical_indices')
        if ligand
        else None,
        ligand_criterion=ligand['criterion'] if ligand else None,
        counts=dict(
            classified['counts'],
            overlapping=sum(row['n_overlapping'] for row in poses),
            candidates=sum(row['n_candidates'] for row in poses),
            matches=sum(row['n_matches'] for row in poses) if measured else None,
        ),
        poses=poses,
    )


def _decision(report):
    runs = report['runs']
    references = Counter()
    counts = Counter()
    ligand_poses = 0
    for run in runs.values():
        for key, value in run['counts'].items():
            if value is not None:
                counts[key] += value
        for pose in run['poses']:
            references[pose['reference_status']] += 1
            ligand_poses += pose['ligand'] is not None
    if not references['compared']:
        counts['matches'] = None
    return dict(
        runs=len(runs),
        poses=sum(references.values()),
        reference_status=dict(references),
        ligand_poses=ligand_poses,
        site_occurrences=dict(counts),
        report_sha256=_digest(report),
        omitted=['run_names', 'pose_ids', 'coordinates', 'reference_info', 'site_rows'],
    )


@signal(tags=['api', 'analysis', 'docking'])
@arg_digest(config='bindingmt._argdigest')
def compare_water_docking(
    water_runs,
    *,
    overlap_cutoff='2.03 angstrom',
    contact_cutoff='3.5 angstrom',
    return_recorda: bool = False,
) -> dict | tuple:
    """Compare captured hydrated AD4 searches by name, seed, model and W serial.

    Map each nonempty run name to a reopened result and classification.
    Optional screen and evaluation reports must describe that same capture.
    Geometry is recomputed with the common overlap and contact cutoffs.
    Supply a separate positional ligand_evaluation from evaluate_redocking on the
    physical ligand or an ordered subset declared by problem_info.physical_indices.

    Returns detached JSON with one row per generated site, including unresolved
    decisions. Null matches indicate missing observations or an excluded site.
    An observed miss is false. Counts refer to occurrences within each run.
    No Vina, upstream processor, reranking or averaging across targets occurs.
    Input authenticity and scientific comparability remain caller decisions.

    With return_recorda=True, return (report, operation_record). The
    optional summary counts occurrences and missing references separately.
    """
    return record_decision(
        'compare_water_docking',
        'autodock4_water_docking_comparison',
        return_recorda,
        lambda: _compare_runs(water_runs, overlap_cutoff, contact_cutoff),
        _decision,
        inputs=lambda: dict(supplied_runs=len(water_runs)),
        parameters=dict(
            method='screen_and_reconcile',
            geometry_provider='molsysmt.structure',
            axes='run_seed_pose_model_serial',
            overlap_cutoff_angstrom=float(
                puw.get_value(overlap_cutoff, to_unit='angstrom')
            ),
            contact_cutoff_angstrom=float(
                puw.get_value(contact_cutoff, to_unit='angstrom')
            ),
        ),
    )


def _compare_runs(water_runs, overlap_cutoff, contact_cutoff):
    _check(water_runs, 'Supply at least one run.')
    rows = {}
    seen = set()
    for name, run in water_runs.items():
        _check(isinstance(name, str) and name.strip(), 'Use nonempty run names.')
        try:
            row = _run(name, run, overlap_cutoff, contact_cutoff)
        except (
            KeyError,
            AttributeError,
            ValueError,
            IndexError,
            TypeError,
            RecordError,
        ) as exc:
            raise ArgumentError(
                arg_name='water_runs', reason=f'Incomplete evidence for {name!r}.'
            ) from exc
        key = (row['ad4_sha256'], row['seed'])
        _check(key not in seen, 'Do not count the same seeded capture twice.')
        seen.add(key)
        rows[name] = row
    return json_copy(
        dict(
            schema_version='1.0',
            scope='autodock4_water_docking_comparison',
            overlap_cutoff=_length(overlap_cutoff, 'overlap_cutoff'),
            contact_cutoff=_length(contact_cutoff, 'contact_cutoff'),
            runs=rows,
        ),
        'comparison',
    )
