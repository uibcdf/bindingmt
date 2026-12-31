"""Compare retained AD4 sites with selected observed water oxygen positions."""

from collections import Counter
from numbers import Integral

import molsysmt as msm
import numpy as np
import pyunitwizard as puw
from argdigest import arg_digest
from pyunitwizard.record import QuantityRecord, RecordError

from bindingmt import water_sites as _sites
from bindingmt._private.interface_records import _digest, _require
from bindingmt._private.recording import record_decision
from bindingmt._private.serialization import json_copy
from bindingmt._private.smonitor import ArgumentError, signal
from bindingmt.core.results import DockingResult


def _checked_classification(result, report):
    """Check the stored projection and decisions without rerunning a processor."""
    evidence, receptor, coordinates, physical = _sites._checked_inputs(result)
    maps = evidence['maps']
    projection = evidence['output_projection']
    _require(
        report['scope'] == 'autodock4_water_sites'
        and report['schema_version'] == '1.0'
        and report['script_sha256'] == _sites._DRY_SHA256
        and report['arguments'] == list(_sites._COMMAND)
        and report['ad4_sha256'] == evidence['content_sha256']
        and report['raw_sha256'] == evidence['raw_sha256']
        and report['water_map_sha256'] == maps['sha256'][maps['map_prefix'] + '.W.map']
        and report['receptor_sha256'] == maps['sha256'][maps['receptor_pdbqt']]
        and report['coordinate_unit'] == projection['coordinate_unit'] == 'nm'
        and len(report['poses']) == len(projection['poses']) == len(result),
        'classification',
        'Supply the complete classification for this AD4 result.',
    )
    counts = Counter()
    models = _sites._models(result, evidence, coordinates)
    for (pose, model, block), classified in zip(models, report['poses'], strict=True):
        _require(
            model['model_id'] == classified['model_id']
            and _sites._sha256(block) == classified['input_sha256']
            and pose.pose_id == classified['pose_id']
            and pose.rank == classified['rank']
            and pose.receptor_state_id == classified['receptor_state_id']
            and pose.partner_state_id == classified['partner_state_id']
            and len(model['sites']) == len(classified['sites']) > 0,
            'classification',
            'Model, pose or site count mismatch.',
        )
        for original, decision in zip(model['sites'], classified['sites'], strict=True):
            _require(
                all(decision[k] == v for k, v in original.items()),
                'classification',
                'A generated site differs from the original projection.',
            )
            status = decision['status']
            label = decision['provider_label']
            reason = decision['reason']
            eligible = _sites._overlap_eligible(original)
            _require(
                decision['overlap_name_eligible'] is eligible,
                'classification',
                'Overlap eligibility disagrees with the input name.',
            )
            if status == 'unresolved':
                valid = decision['map_affinity'] is None and (
                    (
                        eligible
                        and reason in ('ligand_overlap', 'receptor_overlap')
                        and label is None
                    )
                    or (
                        reason in ('outside_map', 'no_grid_sample')
                        and label == 'DISPLC'
                    )
                )
            else:
                affinity = QuantityRecord.from_dict(
                    decision['map_affinity']
                ).to_quantity(
                    field='bindingmt.autodock4.water_affinity', unit='kcal/mol'
                )
                valid = (
                    np.shape(puw.get_value(affinity)) == ()
                    and reason == 'water_map'
                    and (
                        (status == 'retained' and label in ('STRONG', 'WEAK'))
                        or (status == 'displaced' and label == 'DISPLC')
                    )
                )
            _require(valid, 'classification', 'Inconsistent water classification.')
            counts[status] += 1
    _require(
        report['counts']
        == {key: counts[key] for key in ('retained', 'displaced', 'unresolved')},
        'classification',
        'Water decision counts disagree with the rows.',
    )
    return receptor, physical


def _validated_classification(result, classification):
    """Bind a detached report to its captured receptor, ligand and raw poses."""
    report = json_copy(classification, 'classification')
    try:
        receptor, physical = _checked_classification(result, report)
    except (
        KeyError,
        IndexError,
        AttributeError,
        TypeError,
        ValueError,
        RecordError,
    ) as exc:
        raise ArgumentError(
            arg_name='classification', reason='Incomplete AD4 site evidence.'
        ) from exc
    return report, receptor, physical


def _length(quantity, name):
    return QuantityRecord.from_quantity(
        puw.convert(quantity, to_unit='angstrom'),
        field='bindingmt.water_sites.' + name,
    ).to_dict()


def _reference(reference, selection):
    system = msm.convert(reference, to_form='molsysmt.MolSys')
    _require(
        msm.get(system, n_structures=True) == 1,
        'reference',
        'Supply one structure in the receptor frame.',
    )
    indices = msm.select(system, selection=selection, structure_indices=0)
    n_atoms = msm.get(system, n_atoms=True)
    _require(
        all(
            isinstance(i, Integral) and not isinstance(i, bool) and 0 <= i < n_atoms
            for i in indices
        )
        and len(set(indices)) == len(indices),
        'selection',
        'Select distinct oxygen indices.',
    )
    ids = list(map(int, indices))
    if not ids:
        return [], None
    elements, groups = msm.get(
        system, element='atom', selection=ids, atom_type=True, group_name=True
    )
    _require(
        elements is not None
        and groups is not None
        and len(elements) == len(groups) == len(ids)
        and all(e == 'O' for e in elements)
        and all(
            isinstance(n, str) and msm.element.group.water.is_water(n.upper())
            for n in groups
        ),
        'selection',
        'Select only oxygen atoms of named water groups.',
    )
    coords = msm.get(system, element='atom', selection=ids, coordinates=True)
    values = puw.get_value(coords, to_unit='angstrom')
    _require(
        np.shape(values) == (1, len(ids), 3) and np.isfinite(values).all(),
        'reference',
        'Supply finite oxygen coordinates in a single frame.',
    )
    return ids, coords


def _compare(pose, ids, reference, cutoff):
    retained = [s for s in pose['sites'] if s['status'] == 'retained']
    serials = [s['serial'] for s in retained]
    summary = dict(
        pose_id=pose['pose_id'],
        model_id=pose['model_id'],
        rank=pose['rank'],
        partner_state_id=pose['partner_state_id'],
        receptor_state_id=pose['receptor_state_id'],
        retained_serials=serials,
        nearest_oxygen_indices=[],
        nearest_distances=None,
        matches=[],
        unmatched_serials=None,
        missed_oxygen_indices=None,
    )
    if not ids:
        return dict(summary, status='no_reference')
    if not retained:
        return dict(
            summary, status='compared', unmatched_serials=[], missed_oxygen_indices=ids
        )
    sites = puw.quantity([[s['coordinates_nm'] for s in retained]], 'nm')
    options = dict(molecular_system_2=reference, pbc=False)
    nearest, d = msm.structure.get_minimum_distances(sites, as_entity=False, **options)
    reverse, _ = msm.structure.get_minimum_distances(
        sites, as_entity_2=False, **options
    )
    distances = puw.get_value(d, to_unit='angstrom')[0]
    _require(
        np.isfinite(distances).all(), 'classification', 'Non-finite site distances.'
    )
    pairs = [
        (i, int(j))
        for i, j in enumerate(nearest[0])
        if reverse[0, j] == i and distances[i] <= cutoff
    ]
    used = {i for i, _ in pairs}
    matched = {j for _, j in pairs}
    return dict(
        summary,
        status='compared',
        nearest_oxygen_indices=[ids[j] for j in nearest[0]],
        nearest_distances=_length(d[0], 'nearest_distances'),
        matches=[dict(serial=serials[i], oxygen_index=ids[j]) for i, j in pairs],
        unmatched_serials=[s for i, s in enumerate(serials) if i not in used],
        missed_oxygen_indices=[idx for j, idx in enumerate(ids) if j not in matched],
    )


def _decision(report):
    poses = report['poses']
    compared = [p for p in poses if p['status'] == 'compared']

    def occurrences(field):
        if not compared:
            return None
        return sum(len(p[field]) for p in compared)

    return dict(
        poses=len(poses),
        reference_oxygens=len(report['oxygen_indices']),
        reference_status=dict(Counter(p['status'] for p in poses)),
        site_occurrences=dict(
            retained=sum(len(p['retained_serials']) for p in poses),
            matches=occurrences('matches'),
            unmatched=occurrences('unmatched_serials'),
            missed=occurrences('missed_oxygen_indices'),
        ),
        classification_sha256=report['classification_sha256'],
        report_sha256=_digest(report),
        omitted=['coordinates', 'selection', 'reference_info', 'pose_ids', 'site_rows'],
    )


@signal(tags=['api', 'analysis', 'docking'])
@arg_digest(config='bindingmt._argdigest')
def evaluate_water_sites(
    result: DockingResult,
    classification: dict,
    reference,
    *,
    selection,
    site_cutoff='1.5 angstrom',
    reference_info=None,
    return_recorda: bool = False,
) -> dict | tuple:
    """Compare retained W sites with observed water oxygens for each raw pose.

    Use the captured hydrated AD4 result, its classify_water_sites report
    and one structure in the same receptor frame. Select only named water
    oxygens through MolSysMT. Their zero-based reference atom indices and
    the original W serials identify the two populations. No fit, periodic
    wrapping, receptor alignment, engine execution or reranking occurs.

    Report mutual nearest neighbors within the inclusive length cutoff.
    Ties use the first local position. Distances follow retained_serials.
    An empty reference is unevaluable. With no retained sites every selected
    oxygen is missed. Sites marked unresolved or displaced are excluded.

    The detached JSON report records the resolved selection, coordinates
    and optional caller declaration reference_info. The caller owns frame
    correspondence and input authenticity. Inconsistent evidence raises
    ArgumentError. Provider errors propagate.

    With return_recorda=True, return (report, operation_record). The
    decision counts occurrences across poses. Match, unmatched and missed
    totals are null if no pose was compared. The summary omits coordinates,
    selection, reference metadata and individual sites.
    """
    return record_decision(
        'evaluate_water_sites',
        'autodock4_water_site_evaluation',
        return_recorda,
        lambda: _evaluate(
            result, classification, reference, selection, site_cutoff, reference_info
        ),
        _decision,
        inputs=lambda: dict(reference='selected_water_oxygens', sites='retained'),
        parameters=dict(
            method='mutual_nearest',
            tie_policy='first_local_position',
            provider='molsysmt.structure',
            pbc=False,
            site_cutoff_angstrom=float(puw.get_value(site_cutoff, to_unit='angstrom')),
        ),
    )


def _evaluate(
    result, classification, reference, selection, site_cutoff, reference_info
):
    report, _, _ = _validated_classification(result, classification)
    info = json_copy(reference_info, 'reference_info')
    ids, coords = _reference(reference, selection)
    limit = float(puw.get_value(site_cutoff, to_unit='angstrom'))
    return json_copy(
        dict(
            schema_version='1.0',
            scope='autodock4_water_site_evaluation',
            ad4_sha256=report['ad4_sha256'],
            classification_sha256=_digest(report),
            reference_info=info,
            oxygen_indices=ids,
            oxygen_coordinates=_length(coords[0], 'oxygen_coordinates')
            if ids
            else None,
            method='mutual_nearest',
            tie_policy='first_local_position',
            pbc=False,
            site_cutoff=_length(site_cutoff, 'site_cutoff'),
            poses=[_compare(p, ids, coords, limit) for p in report['poses']],
        ),
        'evaluation',
    )
