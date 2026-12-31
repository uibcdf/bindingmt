"""Measure displacements of an explicitly mapped ligand scaffold."""

import molsysmt as msm
import numpy as np
import pyunitwizard as puw
from argdigest import arg_digest
from pyunitwizard.record import QuantityRecord

from bindingmt._private.interface_records import _digest, _require
from bindingmt._private.recording import record_decision
from bindingmt._private.serialization import json_copy
from bindingmt._private.smonitor import signal
from bindingmt.core.results import DockingPose
from bindingmt.evaluation import _coordinates_record


def _length(value, name):
    return QuantityRecord.from_quantity(
        puw.convert(value, to_unit='angstrom'), field='bindingmt.core_motion.' + name
    ).to_dict()


def _decision(report):
    return dict(
        pairs=len(report['pose_atom_indices']),
        ordered_map_sha256=_digest(
            {k: report[k] for k in ('pose_atom_indices', 'reference_atom_indices')}
        ),
        rmsd=report['rmsd'],
        maximum=report['maximum'],
        maximum_position=report['maximum_position'],
        report_sha256=_digest(report),
        omitted=['coordinates', 'displacements', 'atom_indices', 'reference_info'],
    )


@signal(tags=['api', 'analysis', 'docking'])
@arg_digest(config='bindingmt._argdigest')
def evaluate_core_motion(
    pose: DockingPose,
    reference,
    *,
    pose_atom_indices,
    reference_atom_indices,
    reference_id,
    core_treatment,
    reference_info=None,
    return_recorda: bool = False,
) -> dict | tuple:
    """Measure positional RMS and maximum motion of a declared docking core.

    Supply one named pose and one length quantity of shape (N,3) or (1,N,3)
    in the same receptor frame. The two ordered lists pair zero-based pose
    and reference rows. Their chemical correspondence belongs to the caller.
    Use core_treatment='fixed', 'restrained' or 'free' to record the actual
    protocol. Motion alone cannot establish how a pose was generated.

    The detached report records coordinates by digest, ordered distances,
    RMS and the first maximum on the supplied axis in angstroms. No fit,
    imaging, symmetry permutation or accept/reject threshold is applied.

    With return_recorda=True, return (report, operation_record). The
    optional summary omits the individual displacements and coordinates.
    """
    return record_decision(
        'evaluate_core_motion',
        'docking_core_motion',
        return_recorda,
        lambda: _measure(
            pose,
            reference,
            pose_atom_indices,
            reference_atom_indices,
            reference_id,
            core_treatment,
            reference_info,
        ),
        _decision,
        inputs=lambda: dict(
            axes='ordered_pose_and_reference', correspondence='caller_declared'
        ),
        parameters=dict(
            provider='molsysmt.structure',
            method='paired_positional_displacements',
            core_treatment=core_treatment
            if core_treatment in ('fixed', 'restrained', 'free')
            else None,
            alignment='none',
            pbc=False,
        ),
    )


def _measure(
    pose,
    reference,
    pose_atom_indices,
    reference_atom_indices,
    reference_id,
    core_treatment,
    reference_info,
):
    _require(
        isinstance(pose, DockingPose)
        and isinstance(pose.pose_id, str)
        and pose.pose_id.strip(),
        'pose',
        'Use a named DockingPose.',
    )
    _require(
        reference_id and reference_id.strip(),
        'reference_id',
        'Identify the reference frame.',
    )
    _require(
        core_treatment in ('fixed', 'restrained', 'free'),
        'core_treatment',
        'Declare the applied core treatment.',
    )
    _require(
        puw.is_quantity(reference) and puw.check(reference, dimensionality={'[L]': 1}),
        'reference',
        'Supply coordinates with length units.',
    )
    source = _coordinates_record(reference, 'reference')
    partner = _coordinates_record(pose.coordinates, 'pose')
    _require(
        len(reference_atom_indices) == len(pose_atom_indices)
        and max(reference_atom_indices) < len(source['value']),
        'reference_atom_indices',
        'Pair each pose index with one reference row in range.',
    )
    _require(
        max(pose_atom_indices) < pose.n_atoms,
        'pose_atom_indices',
        'Pose atom index out of range.',
    )

    def select(record, indices):
        return puw.quantity(
            np.asarray(record['value'])[None, list(indices), :], record['unit']
        )

    x = select(partner, pose_atom_indices)
    y = select(source, reference_atom_indices)
    distances = msm.structure.get_distances(
        x, molecular_system_2=y, pairs=True, pbc=False
    )[0]
    rms = msm.structure.get_rmsd(x, reference_molecular_system=y)[0]
    values = puw.get_value(distances, to_unit='angstrom')
    _require(
        np.shape(values) == (len(pose_atom_indices),)
        and np.isfinite(values).all()
        and np.isfinite(puw.get_value(rms)),
        'pose',
        'Expected a finite displacement per mapped atom.',
    )
    position = int(np.argmax(values))
    return json_copy(
        dict(
            schema_version='1.0',
            scope='docking_core_motion',
            pose_id=pose.pose_id,
            rank=pose.rank,
            partner_state_id=pose.partner_state_id,
            receptor_state_id=pose.receptor_state_id,
            pose_coordinates_sha256=_digest(partner),
            reference_id=reference_id,
            reference_info=reference_info,
            reference_coordinates_sha256=_digest(source),
            core_treatment=core_treatment,
            correspondence='caller_declared',
            alignment='none',
            pbc=False,
            pose_atom_indices=list(pose_atom_indices),
            reference_atom_indices=list(reference_atom_indices),
            displacements=_length(distances, 'displacements'),
            rmsd=_length(rms, 'rmsd'),
            maximum=_length(distances[position], 'maximum'),
            maximum_position=position,
        ),
        'core_motion',
    )
