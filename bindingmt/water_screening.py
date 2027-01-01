"""Check predicted W sites against the captured physical partners."""

import molsysmt as msm
import numpy as np
import pyunitwizard as puw
from argdigest import arg_digest

from bindingmt._private.interface_records import _digest, _require
from bindingmt._private.recording import record_decision
from bindingmt._private.serialization import json_copy
from bindingmt._private.smonitor import signal
from bindingmt.core.results import DockingResult
from bindingmt.water_evaluation import _length, _validated_classification


def _axis(text):
    """Identify partners by their PDBQT row and serial, even when IDs repeat."""
    # Select on a geometry-only copy. The audited PDBQT retains the tree.
    system = msm.convert(text, to_form='molsysmt.MolSys', discard_torsion_tree=True)
    elements, ids = msm.get(system, element='atom', atom_type=True, atom_id=True)
    _require(
        elements is not None
        and ids is not None
        and len(elements) == len(ids) > 0
        and all(isinstance(e, str) and e for e in elements)
        and all(i is not None for i in ids),
        'result',
        'Need physical atom types and identifiers for each partner.',
    )
    heavy = list(
        map(int, msm.select(system, selection='not atom_type in ["H", "D", "T"]'))
    )
    _require(heavy, 'result', 'Each physical partner must have a heavy atom.')
    n_or_o = list(map(int, msm.select(system, selection='atom_type in ["N", "O"]')))
    return dict(heavy=heavy, n_or_o=n_or_o, elements=elements, ids=ids)


def _nearest(sites, axis, coords, kind):
    indices = axis[kind]
    if not indices:
        return [None] * sites.shape[1], np.full(sites.shape[1], np.inf)
    positions, distances = msm.structure.get_minimum_distances(
        sites,
        molecular_system_2=coords[:, indices, :],
        as_entity=False,
        pbc=False,
    )
    d = puw.get_value(distances, to_unit='angstrom')[0]
    _require(np.isfinite(d).all(), 'result', 'Partner distances must be finite.')
    nearest = [indices[k] for k in positions[0]]
    return [
        dict(
            atom_index=i,
            atom_id=str(axis['ids'][i]),
            atom_type=str(axis['elements'][i]),
            distance=_length(distances[0, j], 'distance'),
        )
        for j, i in enumerate(nearest)
    ], d


def _screen(pose, receptor, ligand, overlap_cutoff, contact_cutoff):
    retained = [s for s in pose['sites'] if s['status'] == 'retained']
    summary = {
        k: pose[k]
        for k in (
            'pose_id',
            'model_id',
            'rank',
            'receptor_state_id',
            'partner_state_id',
        )
    }
    summary['sites'] = []
    if not retained:
        return summary
    points = puw.quantity([[s['coordinates_nm'] for s in retained]], 'nm')
    adjacent = msm.structure.get_contacts(
        points,
        threshold=overlap_cutoff,
        pbc=False,
        use_gpu=False,
        num_threads=1,
    )[0]
    close = float(puw.get_value(overlap_cutoff, to_unit='angstrom'))
    contact = float(puw.get_value(contact_cutoff, to_unit='angstrom'))
    rec, rec_distance = _nearest(points, *receptor, 'heavy')
    lig, lig_distance = _nearest(points, *ligand, 'heavy')
    rec_no, rec_no_distance = _nearest(points, *receptor, 'n_or_o')
    lig_no, lig_no_distance = _nearest(points, *ligand, 'n_or_o')
    for i, site in enumerate(retained):
        other = [retained[j]['serial'] for j in np.flatnonzero(adjacent[i]) if j != i]
        # Preserve the two endpoint comparisons in the reviewed dry.py.
        overlap = []
        if lig_distance[i] < close:
            overlap.append('ligand')
        if rec_distance[i] <= close:
            overlap.append('receptor')
        if other:
            overlap.append('retained_site')
        both = bool(rec_no_distance[i] <= contact and lig_no_distance[i] <= contact)
        summary['sites'].append(
            dict(
                serial=site['serial'],
                provider_label=site['provider_label'],
                overlap_name_eligible=site['overlap_name_eligible'],
                nearest_receptor=rec[i],
                nearest_ligand=lig[i],
                nearest_receptor_n_or_o=rec_no[i],
                nearest_ligand_n_or_o=lig_no[i],
                overlapping_serials=other,
                overlaps=overlap,
                near_both=both,
                bridge_candidate=both and not overlap,
            )
        )
    return summary


def _decision(report):
    sites = [site for pose in report['poses'] for site in pose['sites']]
    return dict(
        poses=len(report['poses']),
        site_occurrences=dict(
            retained=len(sites),
            overlapping=sum(bool(site['overlaps']) for site in sites),
            near_both=sum(site['near_both'] for site in sites),
            bridge_candidates=sum(site['bridge_candidate'] for site in sites),
        ),
        classification_sha256=report['classification_sha256'],
        report_sha256=_digest(report),
        omitted=['coordinates', 'atom_ids', 'pose_ids', 'site_rows'],
    )


@signal(tags=['api', 'analysis', 'docking'])
@arg_digest(config='bindingmt._argdigest')
def screen_water_sites(
    result: DockingResult,
    classification: dict,
    *,
    overlap_cutoff='2.03 angstrom',
    contact_cutoff='3.5 angstrom',
    return_recorda: bool = False,
) -> dict | tuple:
    """Inspect retained AD4 site geometry in each captured Vina model.

    Use a live or reopened result and its original classify_water_sites
    report. All retained W sites are screened regardless of atom name.
    MolSysMT finds nearest heavy atoms and nearest N/O atoms in each
    physical partner without fitting or periodic wrapping. Indices start
    at zero on the captured receptor or physical ligand axis. Atom IDs
    refer to the corresponding PDBQT file. Distances are in angstroms.

    A ligand overlap uses distance < overlap_cutoff. For the receptor
    and other retained sites the comparison is inclusive. Any site with
    an N or O on both sides within the inclusive contact_cutoff and no
    overlap is a geometric bridge candidate. The screen assigns neither
    hydrogen bonds nor occupancy. It never changes ranks or map labels.

    Both cutoffs require finite nonnegative scalar lengths with the
    contact cutoff at least the overlap cutoff. Invalid evidence raises
    ArgumentError. No engine, original map or processor is needed.

    With return_recorda=True also return an operation record with the
    cutoffs, report digests and occurrence counts across poses. A site
    with several clashes counts once in the overlapping total.
    """
    return record_decision(
        'screen_water_sites',
        'autodock4_water_site_geometry',
        return_recorda,
        lambda: _geometry(result, classification, overlap_cutoff, contact_cutoff),
        _decision,
        inputs=lambda: dict(sites='retained', partners='captured_physical'),
        parameters=dict(
            provider='molsysmt.structure',
            pbc=False,
            tie_policy='first_local_position',
            overlap_cutoff_angstrom=float(
                puw.get_value(overlap_cutoff, to_unit='angstrom')
            ),
            contact_cutoff_angstrom=float(
                puw.get_value(contact_cutoff, to_unit='angstrom')
            ),
        ),
    )


def _geometry(result, classification, overlap_cutoff, contact_cutoff):
    _require(
        puw.get_value(contact_cutoff, to_unit='angstrom')
        >= puw.get_value(overlap_cutoff, to_unit='angstrom'),
        'contact_cutoff',
        'Use a contact cutoff at least as large as the overlap cutoff.',
    )
    report, receptor, physical = _validated_classification(result, classification)
    receptor_text = 'pdbqt_text:' + receptor.decode()
    fixed = (
        _axis(receptor_text),
        msm.get(receptor_text, element='atom', coordinates=True),
    )
    ligand = _axis(physical)
    poses = {p.pose_id: p for p in result}
    observations = [
        _screen(
            p,
            fixed,
            (ligand, poses[p['pose_id']].coordinates[None, :, :]),
            overlap_cutoff,
            contact_cutoff,
        )
        for p in report['poses']
    ]
    return json_copy(
        dict(
            schema_version='1.0',
            scope='autodock4_water_site_geometry',
            ad4_sha256=report['ad4_sha256'],
            classification_sha256=_digest(report),
            overlap_cutoff=_length(overlap_cutoff, 'overlap_cutoff'),
            contact_cutoff=_length(contact_cutoff, 'contact_cutoff'),
            pbc=False,
            tie_policy='first_local_position',
            poses=observations,
        ),
        'screen',
    )
