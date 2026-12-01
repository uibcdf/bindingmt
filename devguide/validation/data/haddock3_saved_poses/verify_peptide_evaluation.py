"""Exercise PeptideMT's documented geometry on the two-pose H5BDM example."""

import argparse
import gzip
import json
from hashlib import file_digest, sha256
from pathlib import Path
from tempfile import TemporaryDirectory

import gemmi
import molsysmt as msm
import numpy as np
from molsysmt import pyunitwizard as puw

import bindingmt as bmt

STAGE = '03_flexref'
NAMES = tuple(f'flexref_{i}.pdb' for i in (1, 2))
POSE_IDS = tuple(f'run1/{STAGE}/{name}' for name in NAMES)
BACKBONE = ('N', 'CA', 'C', 'O')
CPU = {'num_threads': 1, 'parallel': False, 'use_gpu': False}
TOLERANCE_NM = 1e-6


def require(condition, message):
    if not condition:
        raise ValueError(message)


def gemmi_coordinates(pdb):
    structure = gemmi.read_pdb_string(pdb)
    require(len(structure) == 1, 'Expected one model in the embedded native PDB.')
    keys, coordinates = [], []
    for chain in structure[0]:
        for residue in chain:
            for atom in residue:
                keys.append(
                    (
                        str(atom.serial),
                        atom.name,
                        chain.name,
                        str(residue.seqid).strip(),
                        residue.name,
                    )
                )
                coordinates.append((atom.pos.x, atom.pos.y, atom.pos.z))
    require(
        len(keys) == 993 and len(set(keys)) == len(keys),
        'Invalid native atom inventory.',
    )
    return keys, puw.get_value(
        puw.quantity(np.asarray(coordinates), 'angstrom'), to_unit='nm'
    )


def evaluation_axis(keys, chain, residues, names):
    selected = [
        ((residue, name), index)
        for index, (_, name, chain_id, residue, _) in enumerate(keys)
        if chain_id == chain and name in names
    ]
    by_address = dict(selected)
    addresses = [(str(residue), name) for residue in residues for name in names]
    require(
        len(selected) == len(by_address) == len(addresses)
        and by_address.keys() == set(addresses),
        f'Incomplete or unexpected evaluation coverage in chain {chain}.',
    )
    return [by_address[address] for address in addresses]


def svd_comparison(moving, reference, anchors):
    anchor_moving, anchor_reference = moving[anchors], reference[anchors]
    center_moving, center_reference = (
        anchor_moving.mean(axis=0),
        anchor_reference.mean(axis=0),
    )
    left, _, right = np.linalg.svd(
        (anchor_moving - center_moving).T @ (anchor_reference - center_reference)
    )
    if np.linalg.det(left @ right) < 0:
        left[:, -1] *= -1
    aligned = (moving - center_moving) @ (left @ right) + center_reference
    return aligned - reference


def verify(path, expected):
    with path.open('rb') as stream:
        actual = file_digest(stream, 'sha256').hexdigest()
    require(actual == expected, 'The received H5BDM digest differs.')
    with (
        bmt.h5bdm.read(path) as study,
        TemporaryDirectory(prefix='bmt-peptide-receive-') as scratch,
    ):
        folder = Path(scratch)
        evidence = json.loads(
            study.extract_asset(
                'native_pose_evidence', folder / 'evidence.json'
            ).read_bytes()
        )
        require(
            evidence['producer'] == {'name': 'HADDOCK3', 'version': '2025.5.0'},
            'Unexpected native producer.',
        )
        by_pose = {record['pose_id']: record for record in evidence['poses']}
        result = {pose.pose_id: pose for pose in study.read_docking_result()}
        require(
            len(evidence['poses']) == len(POSE_IDS)
            and set(by_pose) == set(result) == set(POSE_IDS),
            'Unexpected pose population.',
        )
        rows = study.verify_pose_bindings([1, 0])
        require(
            [row['pose_id'] for row in rows] == list(reversed(POSE_IDS)),
            'Wrong pose IDs.',
        )
        carrier = study.read_molecular_system()
        carrier_keys = list(
            zip(
                *msm.get(
                    carrier,
                    element='atom',
                    atom_id=True,
                    atom_name=True,
                    chain_id=True,
                    group_id=True,
                    group_name=True,
                ),
                strict=True,
            )
        )
        carrier_coordinates = puw.get_value(
            msm.get(carrier, coordinates=True), to_unit='nm'
        )
        native_coordinates, local_frames, max_errors = {}, {}, {}
        for row in rows:
            pose_id = row['pose_id']
            model = by_pose[pose_id]
            require(
                model['stage'] == STAGE
                and model['model_name'] == NAMES[row['pose_index']]
                and result[pose_id].metadata['native_pose'] == model
                and result[pose_id].scores['haddock'] == model['stage_score']
                and row['structure_index'] == model['carrier_structure_index']
                and row['chemical_state_index']
                == model['carrier_chemical_state_index'],
                f'Stage or local frame/state differs for {pose_id}.',
            )
            native = study.extract_asset(
                model['native_asset_role'], folder / NAMES[row['pose_index']]
            )
            compressed = native.read_bytes()
            require(
                sha256(compressed).hexdigest() == model['native_pdb_gz_sha256'],
                'Native compressed PDB digest differs.',
            )
            raw = gzip.decompress(compressed)
            require(
                sha256(raw).hexdigest() == model['native_pdb_sha256'],
                'Native PDB digest differs.',
            )
            keys, xyz = gemmi_coordinates(raw.decode('ascii'))
            frame = row['structure_index']
            aligned = np.empty_like(xyz)
            role_errors = {}
            for role, chain, number in (('receptor', 'A', 849), ('peptide', 'B', 144)):
                mapping = evidence['atom_maps'][role]
                original = mapping['native_pdb_atom_indices']
                assigned = mapping['carrier_atom_indices']
                require(
                    original == [i for i, key in enumerate(keys) if key[2] == chain]
                    and assigned
                    == [i for i, key in enumerate(carrier_keys) if key[2] == chain]
                    and len(assigned) == number,
                    f'Invalid {role} correspondence for {pose_id}.',
                )
                require(
                    [keys[i] for i in original] == [carrier_keys[i] for i in assigned],
                    f'Changed {role} identities for {pose_id}.',
                )
                aligned[assigned] = xyz[original]
                error = float(
                    np.max(
                        np.abs(aligned[assigned] - carrier_coordinates[frame, assigned])
                    )
                )
                require(error <= 1e-12, f'Changed {role} coordinates for {pose_id}.')
                role_errors[role] = error
            native_coordinates[pose_id] = aligned
            local_frames[pose_id] = frame
            max_errors[pose_id] = role_errors

    reference, moving = POSE_IDS
    anchors = evaluation_axis(carrier_keys, 'A', range(26, 110), ('CA',))
    backbone = evaluation_axis(carrier_keys, 'B', range(1, 16), BACKBONE)
    fitted = msm.structure.least_rmsd_fit(
        carrier,
        structure_indices=[local_frames[moving]],
        selection_fit=anchors,
        reference_molecular_system=carrier,
        reference_selection_fit=anchors,
        reference_structure_index=local_frames[reference],
        precision='double',
        **CPU,
    )
    difference = svd_comparison(
        native_coordinates[moving], native_coordinates[reference], anchors
    )
    measurements = {}
    for role, indices in (('receptor_ca', anchors), ('peptide_backbone', backbone)):
        rmsd = msm.structure.get_rmsd(
            fitted,
            selection=indices,
            reference_molecular_system=carrier,
            reference_selection=indices,
            reference_structure_index=local_frames[reference],
            **CPU,
        )
        owner_value = float(puw.get_value(rmsd, to_unit='nm')[0])
        independent_value = float(
            np.sqrt(np.mean(np.sum(difference[indices] ** 2, axis=1)))
        )
        require(
            abs(owner_value - independent_value) <= TOLERANCE_NM,
            f'Independent and MolSysMT {role} RMSD differ.',
        )
        measurements[role] = {
            'atoms': len(indices),
            'molsysmt_rmsd_nm': owner_value,
            'independent_pdb_svd_rmsd_nm': independent_value,
        }

    return {
        'h5bdm_sha256': actual,
        'moving_pose_id': moving,
        'reference_pose_id': reference,
        'local_frames_by_pose_id': local_frames,
        'gemmi_version': gemmi.__version__,
        'max_coordinate_error_nm': max_errors,
        'measurements': measurements,
        'numerical_tolerance_nm': TOLERANCE_NM,
    }


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('path', type=Path)
    parser.add_argument('--sha256', required=True)
    args = parser.parse_args()
    print(json.dumps(verify(args.path, args.sha256), indent=2, allow_nan=False))
