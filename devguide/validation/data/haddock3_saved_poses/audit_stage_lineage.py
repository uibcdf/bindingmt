"""Trace submitted, prepared, native and saved atom axes for the two tutorial poses."""

import argparse
import csv
import gzip
import io
import json
import re
from collections import Counter
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import gemmi
import molsysmt as msm
import numpy as np
from molsysmt import pyunitwizard as puw
from receive_tutorial import (
    MODELS,
    RUN,
    STAGE,
    ZIP_SHA256,
    require,
    sha_file,
    write_json,
)

import bindingmt as bmt

SCHEMA = 'bindingmt.dev.haddock3_tutorial_stage_lineage@1'
H5BDM_SHA256 = '42357ca1c57157b4472f3238c64a16697d8e25b9408c1675a9bf1ba701bd175c'
POSE_IDS = tuple(f'run1/{STAGE}/{name}' for name in MODELS)
PARTNERS = (
    ('receptor', 'A', 'AF_MDM2_26_109.pdb', 'AF_MDM2_26_109_1'),
    ('peptide', 'B', 'peptide_ens.pdb', 'peptide_ens_1'),
)


def native_bytes(archive, name):
    member = f'{RUN}/{name}'
    original = archive.read(member)
    raw = gzip.decompress(original) if name.endswith('.gz') else original
    record = {
        'archive_member': member,
        'archive_member_sha256': sha256(original).hexdigest(),
        'uncompressed_sha256': sha256(raw).hexdigest(),
    }
    return raw, record


def pdb_atoms(raw, model_number=1):
    structure = gemmi.read_pdb_string(raw.decode('ascii'))
    matches = [model for model in structure if model.num == model_number]
    require(len(matches) == 1, f'Expected one PDB model numbered {model_number}.')
    keys, positions = [], []
    for chain in matches[0]:
        for residue in chain:
            for atom in residue:
                require(atom.altloc == '\0', 'Unexpected alternate atom location.')
                keys.append(
                    (
                        chain.name,
                        str(residue.seqid),
                        residue.name,
                        atom.name,
                        atom.element.name,
                    )
                )
                positions.append((atom.pos.x, atom.pos.y, atom.pos.z))
    require(len(keys) == len(set(keys)), 'Repeated PDB atom identities.')
    return keys, puw.get_value(
        puw.quantity(np.asarray(positions), 'angstrom'), to_unit='nm'
    )


def parents(raw, name):
    text = raw.decode('ascii')
    require(
        text.splitlines()[0] == f'REMARK FILENAME="{name}"',
        'Native model name mismatch.',
    )
    rows = re.findall(
        r'^REMARK initial structure ([0-9]+) - (\S+)\s*$', text, re.MULTILINE
    )
    require(
        rows and [index for index, _ in rows] == [str(i + 1) for i in range(len(rows))],
        'Missing or unordered native parent declarations.',
    )
    return [path for _, path in rows]


def match_atoms(source, target):
    require(len(source) == len(set(source)), 'Repeated source atom identities.')
    lookup = {key: index for index, key in enumerate(target)}
    require(len(target) == len(lookup), 'Repeated target atom identities.')
    forward = [lookup.get(key, -1) for key in source]
    reverse = [-1] * len(target)
    for i, output in enumerate(forward):
        if output >= 0:
            reverse[output] = i
    return {
        'schema': 'molsysmt.atom_map@1',
        'n_source_atoms': len(source),
        'n_output_atoms': len(target),
        'source_to_output_atom_indices': forward,
        'output_to_source_atom_indices': reverse,
    }


def map_summary(source, target, atom_map):
    forward = atom_map['source_to_output_atom_indices']
    reverse = atom_map['output_to_source_atom_indices']
    omitted = Counter(
        key[-1] for key, index in zip(source, forward, strict=True) if index < 0
    )
    unmatched = Counter(
        key[-1] for key, index in zip(target, reverse, strict=True) if index < 0
    )
    return {
        'matched': sum(index >= 0 for index in forward),
        'source_unmatched_by_element': dict(omitted),
        'target_unmatched_by_element': dict(unmatched),
    }


def exact_map(source, target):
    atom_map = match_atoms(source, target)
    require(
        len(source) == len(target)
        and -1 not in atom_map['source_to_output_atom_indices'],
        'An atom is missing from a declared complete stage correspondence.',
    )
    return atom_map


def saved_pose_inputs(path, expected):
    require(sha_file(path) == expected, 'Saved carrier digest mismatch.')
    with (
        bmt.h5bdm.read(path) as study,
        TemporaryDirectory(prefix='bmt-haddock3-lineage-') as scratch,
    ):
        folder = Path(scratch)
        evidence = json.loads(
            study.extract_asset(
                'native_pose_evidence', folder / 'evidence.json'
            ).read_bytes()
        )
        native = {
            row['pose_id']: study.extract_asset(
                row['native_asset_role'], folder / row['model_name']
            ).read_bytes()
            for row in evidence['poses']
            if row['pose_id'] in POSE_IDS and row['model_name'] in MODELS
        }
        bindings = {row['pose_id']: row for row in study.verify_pose_bindings([1, 0])}
        require(
            set(native) == set(bindings) == set(POSE_IDS),
            'Unexpected saved pose identities.',
        )
        carrier = study.read_molecular_system()
        columns = msm.get(
            carrier,
            element='atom',
            chain_id=True,
            group_id=True,
            group_name=True,
            atom_name=True,
            atom_type=True,
        )
        keys = list(zip(*columns, strict=True))
        xyz = puw.get_value(msm.get(carrier, coordinates=True), to_unit='nm')
    return native, bindings, keys, xyz


def input_partners(archive, trace, prepared_names):
    index, index_record = native_bytes(archive, '00_topoaa/io.json')
    output_rows = json.loads(index)['output']
    rows = {
        row['file_name']: row for partner in output_rows for row in partner.values()
    }
    participants = {}
    for role_index, (role, chain, submitted_name, split_name) in enumerate(PARTNERS):
        prepared_name = prepared_names[role_index]
        native_row = rows[prepared_name]
        psf_name = trace[f'00_topo{role_index + 1}']
        require(
            native_row['ori_name'] == split_name, 'Wrong source conformer in topoaa.'
        )
        require(
            native_row['topology']['file_name'] == psf_name,
            'Conflicting native PSF references.',
        )
        submitted, submitted_file = native_bytes(
            archive, f'data/00_topoaa/{submitted_name}'
        )
        chosen, chosen_file = native_bytes(archive, f'00_topoaa/{split_name}.pdb.gz')
        prepared, prepared_file = native_bytes(archive, f'00_topoaa/{prepared_name}.gz')
        _, psf_file = native_bytes(archive, f'00_topoaa/{psf_name}.gz')
        submitted_keys, submitted_xyz = pdb_atoms(submitted)
        split_keys, split_xyz = pdb_atoms(chosen)
        prepared_keys, _ = pdb_atoms(prepared)
        for keys in (submitted_keys, split_keys, prepared_keys):
            require({key[0] for key in keys} == {chain}, 'Input chain changed.')
        split_map = exact_map(submitted_keys, split_keys)
        require(
            np.array_equal(
                submitted_xyz, split_xyz[split_map['source_to_output_atom_indices']]
            ),
            f'Split coordinates differ from the submitted {role}.',
        )
        preparation_map = match_atoms(split_keys, prepared_keys)
        summary = map_summary(split_keys, prepared_keys, preparation_map)
        differences = (
            summary['source_unmatched_by_element']
            | summary['target_unmatched_by_element']
        )
        require(
            differences.keys() <= {'H'},
            'An observed heavy atom lacks preparation correspondence.',
        )
        participants[role] = (
            {
                'chain': chain,
                'submitted': submitted_file | {'pdb_model_number': 1},
                'topoaa_split_input': chosen_file,
                'topoaa_prepared': prepared_file,
                'topoaa_topology': psf_file,
                'submitted_to_split': split_map,
                'split_to_prepared': preparation_map,
                'preparation_coverage': summary,
                'identity_partial': bool(differences),
            },
            submitted_keys,
            prepared_keys,
        )
    return participants, index_record


def pose_maps(participants, rigid_keys, flex_keys, saved_keys):
    by_role = {}
    for role, (record, submitted, prepared) in participants.items():
        chain_id = record['chain']
        axes = [
            [index for index, key in enumerate(keys) if key[0] == chain_id]
            for keys in (rigid_keys, flex_keys, saved_keys)
        ]
        rigid, flex, saved = [
            [keys[index] for index in axis]
            for keys, axis in zip(
                (rigid_keys, flex_keys, saved_keys), axes, strict=True
            )
        ]
        edges = {
            'prepared_to_rigidbody': exact_map(prepared, rigid),
            'rigidbody_to_flexref': exact_map(rigid, flex),
            'flexref_to_h5msm': exact_map(flex, saved),
        }
        chain = msm.element.atom.compose_atom_maps(
            [record['submitted_to_split'], record['split_to_prepared'], *edges.values()]
        )
        composed = {
            field: value.tolist() if hasattr(value, 'tolist') else value
            for field, value in chain.items()
            if field in record['submitted_to_split']
        }
        for source_index, target_index in enumerate(
            composed['source_to_output_atom_indices']
        ):
            if target_index >= 0:
                require(
                    submitted[source_index] == saved[target_index],
                    'Invalid composed identity.',
                )
        by_role[role] = {
            'rigidbody_atom_indices': axes[0],
            'flexref_atom_indices': axes[1],
            'h5msm_atom_indices': axes[2],
            'maps_in_participant_order': edges | {'submitted_to_h5msm': composed},
            'submitted_to_h5msm_coverage': map_summary(submitted, saved, composed),
        }
    return by_role


def audit(source, carrier_path, destination, expected_h5bdm):
    require(sha_file(source) == ZIP_SHA256, 'Tutorial ZIP digest mismatch.')
    native, bindings, saved_keys, saved_xyz = saved_pose_inputs(
        carrier_path, expected_h5bdm
    )
    with ZipFile(source) as archive:
        trace, trace_file = native_bytes(archive, 'traceback/traceback.tsv')
        traces = {
            row[STAGE]: row
            for row in csv.DictReader(
                io.StringIO(trace.decode('ascii')), delimiter='\t'
            )
            if row[STAGE] in MODELS
        }
        index, flex_index = native_bytes(archive, f'{STAGE}/io.json')
        model_index = {row['file_name']: row for row in json.loads(index)['output']}
        poses = {}
        common_inputs = None
        for name, pose_id in zip(MODELS, POSE_IDS, strict=True):
            row = traces[name]
            rigid_name = row['01_rigidbody']
            require(
                model_index[name]['ori_name'] == rigid_name,
                'Traceback and flexref index disagree.',
            )
            rigid, rigid_file = native_bytes(archive, f'01_rigidbody/{rigid_name}.gz')
            flex, flex_file = native_bytes(archive, f'{STAGE}/{name}.gz')
            require(
                parents(flex, name) == [f'../01_rigidbody/{rigid_name}'],
                'Wrong flexref parent.',
            )
            initial = parents(rigid, rigid_name)
            require(
                initial
                == [
                    f'../00_topoaa/{row[f"00_topo{i}"].removesuffix(".psf")}.pdb'
                    for i in (1, 2)
                ],
                'Traceback and rigidbody coordinate parent names disagree.',
            )
            prepared_names = [Path(path).name for path in initial]
            if common_inputs is None:
                common_inputs, topo_index = input_partners(archive, row, prepared_names)
            else:
                require(
                    prepared_names
                    == [
                        Path(record['topoaa_prepared']['archive_member']).stem
                        for record, _, _ in common_inputs.values()
                    ],
                    'The two poses must share the topology preparation in this sample.',
                )
            require(
                sha256(native[pose_id]).hexdigest()
                == flex_file['archive_member_sha256'],
                'Embedded and archived native PDB gzip bytes differ.',
            )
            rigid_keys, _ = pdb_atoms(rigid)
            flex_keys, flex_xyz = pdb_atoms(flex)
            frame = bindings[pose_id]['structure_index']
            mapped_partners = pose_maps(
                common_inputs, rigid_keys, flex_keys, saved_keys
            )
            for role, entry in mapped_partners.items():
                indices = entry['h5msm_atom_indices']
                exact = entry['maps_in_participant_order']['flexref_to_h5msm'][
                    'source_to_output_atom_indices'
                ]
                source_order = entry['flexref_atom_indices']
                require(
                    np.array_equal(
                        flex_xyz[source_order],
                        saved_xyz[frame, [indices[i] for i in exact]],
                    ),
                    f'Saved {role} coordinates differ from {pose_id}.',
                )
                require(
                    role != 'peptide' or indices == bindings[pose_id]['atom_indices'],
                    'The H5BDM peptide binding differs from the composed axis.',
                )
            poses[pose_id] = {
                'rigidbody': rigid_file,
                'flexref': flex_file,
                'native_traceback_ranks': {
                    'rigidbody': int(row['01_rigidbody_rank']),
                    'flexref': int(row['03_flexref_rank']),
                },
                'h5msm_structure_index': frame,
                'h5msm_chemical_state_index': bindings[pose_id]['chemical_state_index'],
                'participants': mapped_partners,
            }

        write_json(
            destination,
            {
                'schema': SCHEMA,
                'source_zip_sha256': ZIP_SHA256,
                'h5bdm_sha256': expected_h5bdm,
                'traceback': trace_file,
                'topoaa_stage_index': topo_index,
                'flexref_stage_index': flex_index,
                'scope': 'Exact atom identities for two archived tutorial poses, with unmapped hydrogens retained by index.',
                'mapping_index_space': 'zero-based per participant except for explicit rigidbody, flexref and H5MSM axis lists',
                'inputs': {
                    role: record for role, (record, _, _) in common_inputs.items()
                },
                'by_pose_id': poses,
            },
        )


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source_zip', type=Path)
    parser.add_argument('example_h5bdm', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--h5bdm-sha256', default=H5BDM_SHA256)
    args = parser.parse_args()
    audit(args.source_zip, args.example_h5bdm, args.output, args.h5bdm_sha256)
