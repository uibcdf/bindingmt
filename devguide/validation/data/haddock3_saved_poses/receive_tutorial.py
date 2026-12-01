"""Pack and independently verify two saved HADDOCK3 tutorial complexes."""

import argparse
import gzip
import json
import re
from hashlib import file_digest, sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import molsysmt as msm
import numpy as np
from molsysmt import pyunitwizard as puw

import bindingmt as bmt
from bindingmt.core.results import _molecular_atom_keys

TUTORIAL = 'https://www.bonvinlab.org/education/HADDOCK3/HADDOCK3-protein-peptide/'
ZIP_URL = 'https://surfdrive.surf.nl/public.php/dav/files/3GE8k07b8EtuVK8'
ZIP_SHA256 = 'c097e496fd55b93cd7e148fe4cf868e7ceae1a819fd911c3ae8a1338ad3b0d38'
RUN = 'HADDOCK3-protein-peptide/runs/run1'
STAGE = '03_flexref'
MODELS = ('flexref_1.pdb', 'flexref_2.pdb')
SCHEMA = 'bindingmt.dev.haddock3_saved_pose_receiving@1'
CPU = {'num_threads': 1, 'parallel': False, 'use_gpu': False}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha_file(path):
    with path.open('rb') as stream:
        return file_digest(stream, 'sha256').hexdigest()


def write_json(path, record):
    with path.open('x', encoding='utf-8') as stream:
        json.dump(record, stream, indent=2, allow_nan=False)
        stream.write('\n')


def pdb_geometry(raw):
    """Independently check the admitted single-model PDB columns."""
    lines = [
        line
        for line in raw.decode('ascii').splitlines()
        if line.startswith(('ATOM  ', 'HETATM'))
    ]
    keys = [
        (
            line[6:11].strip(),
            line[12:16].strip(),
            line[21],
            line[22:27].strip(),
            line[17:20].strip(),
        )
        for line in lines
    ]
    require(
        len(keys) == 993
        and len(set(keys)) == len(keys)
        and all(line[16] == ' ' for line in lines),
        'The native pose must have 993 unique atom addresses and no alternate locations.',
    )
    xyz = np.asarray([[float(line[i : i + 8]) for i in (30, 38, 46)] for line in lines])
    return keys, puw.get_value(puw.quantity(xyz, 'angstrom'), to_unit='nm')


def carrier_identities(system):
    columns = msm.get(
        system,
        element='atom',
        atom_id=True,
        atom_name=True,
        chain_id=True,
        group_id=True,
        group_name=True,
    )
    return list(zip(*columns, strict=True))


def coordinates_nm(system):
    return puw.get_value(msm.get(system, coordinates=True), to_unit='nm')


def participants(keys):
    require({key[2] for key in keys} == {'A', 'B'}, 'Unexpected participant chains.')
    groups = {
        role: [index for index, key in enumerate(keys) if key[2] == chain]
        for role, chain in (('receptor', 'A'), ('peptide', 'B'))
    }
    require(
        [len(atoms) for atoms in groups.values()] == [849, 144], 'Wrong atom inventory.'
    )
    return groups


def read_model(archive, directory, name, index, stage_rows):
    member = f'{RUN}/{STAGE}/{name}.gz'
    raw_gz = archive.read(member)
    raw_pdb = gzip.decompress(raw_gz)
    keys, xyz = pdb_geometry(raw_pdb)
    pdb = directory / name
    pdb.write_bytes(raw_pdb)
    native = directory / f'{name}.gz'
    native.write_bytes(raw_gz)
    system = msm.convert(pdb, to_form='molsysmt.MolSys', get_missing_bonds=False)
    require(
        carrier_identities(system) == keys,
        f'Imported atom addresses differ for {name}.',
    )
    require(
        np.array_equal(coordinates_nm(system)[0], xyz),
        f'Imported coordinates differ for {name}.',
    )

    row = stage_rows[name]
    pose_id = f'run1/{STAGE}/{name}'
    evidence = {
        'pose_id': pose_id,
        'stage': STAGE,
        'model_name': name,
        'stage_input_model': row['ori_name'],
        'stage_score': row['score'],
        'stage_seed': row['seed'],
        'archive_member': member,
        'native_asset_role': f'native_model_{index + 1}',
        'native_pdb_gz_sha256': sha256(raw_gz).hexdigest(),
        'native_pdb_sha256': sha256(raw_pdb).hexdigest(),
    }
    return system, evidence, native


def build(source_zip, destination):
    require(sha_file(source_zip) == ZIP_SHA256, 'The tutorial ZIP bytes differ.')
    with TemporaryDirectory(prefix='bmt-haddock3-tutorial-') as temporary:
        work = Path(temporary)
        with ZipFile(source_zip) as archive:
            log = archive.read(f'{RUN}/log')
            version = re.search(rb'Starting HADDOCK3 v([^ ]+)', log)
            require(
                version is not None, 'The original run log needs a producer version.'
            )
            producer = version[1].decode('ascii')
            index_bytes = archive.read(f'{RUN}/{STAGE}/io.json')
            # Read fields only. The upstream JSON also contains jsonpickle type tags.
            native_rows = json.loads(index_bytes)['output']
            stage_rows = {row['file_name']: row for row in native_rows}
            require(
                len(native_rows) == len(stage_rows) == 999,
                'Unexpected native stage inventory.',
            )
            models = [
                read_model(archive, work, name, index, stage_rows)
                for index, name in enumerate(MODELS)
            ]

        systems = [item[0] for item in models]
        keys = carrier_identities(systems[0])
        require(
            carrier_identities(systems[1]) == keys,
            'The poses need a common ordered atom axis.',
        )
        maps = participants(keys)
        # Reverse the stored structure order to exercise explicit pose bindings.
        carrier = systems[1].copy()
        carrier.append_structures(systems[0])
        carrier_path = work / 'complex.h5msm'
        msm.h5msm.write(carrier, carrier_path, format_version='1.0')
        states = list(msm.get(carrier, structure_chemical_state_index=True))
        poses, bindings, assets = [], [], {}
        for index, (system, evidence, native) in enumerate(models):
            frame = 1 - index
            evidence['carrier_structure_index'] = frame
            evidence['carrier_chemical_state_index'] = int(states[frame])
            peptide_keys = _molecular_atom_keys(system, atom_indices=maps['peptide'])
            poses.append(
                bmt.DockingPose(
                    coordinates=puw.quantity(
                        coordinates_nm(system)[0, maps['peptide']], 'nm'
                    ),
                    scores={'haddock': evidence['stage_score']},
                    pose_id=evidence['pose_id'],
                    receptor_state_id=f'{evidence["pose_id"]}:chain-A:geometry',
                    partner_state_id=f'{evidence["pose_id"]}:chain-B:geometry',
                    metadata={
                        'pose_atom_order': 'verified_native_order',
                        'source_atom_keys': peptide_keys,
                        'native_pose': evidence,
                    },
                )
            )
            bindings.append(
                {
                    'pose_index': index,
                    'pose_id': evidence['pose_id'],
                    'structure_index': frame,
                    'chemical_state_index': int(states[frame]),
                    'atom_indices': maps['peptide'],
                }
            )
            assets[evidence['native_asset_role']] = bmt.h5bdm.Asset(native, 'pdb_gzip')

        report = {
            'schema': SCHEMA,
            'tutorial': TUTORIAL,
            'source_archive': {'url': ZIP_URL, 'sha256': ZIP_SHA256},
            'producer': {'name': 'HADDOCK3', 'version': producer},
            'stage_index': {
                'member': f'{RUN}/{STAGE}/io.json',
                'sha256': sha256(index_bytes).hexdigest(),
                'stage_output_models': len(native_rows),
            },
            'run_log_sha256': sha256(log).hexdigest(),
            'atom_maps': {
                role: {
                    'native_pdb_atom_indices': indices,
                    'carrier_atom_indices': indices,
                }
                for role, indices in maps.items()
            },
            'poses': [item[1] for item in models],
            'scope': 'two archived flexref geometries and native scores; state IDs identify geometry',
        }
        report_path = work / 'native_pose_evidence.json'
        write_json(report_path, report)
        assets['native_pose_evidence'] = bmt.h5bdm.Asset(report_path, 'json')
        result = bmt.DockingResult(
            poses,
            protocol_info={'stage': STAGE},
            provenance={
                'backend': 'haddock3',
                'backend_version': producer,
                'origin': 'archived_tutorial',
                'source_archive_sha256': ZIP_SHA256,
                'score_origin': f'{RUN}/{STAGE}/io.json',
            },
        )
        result_path = work / 'docking_result.json'
        write_json(result_path, result.to_dict())
        bmt.h5bdm.write_docking(
            destination,
            result_json=result_path,
            complex_h5msm=carrier_path,
            ligand_atom_indices=maps['peptide'],
            pose_bindings=bindings,
            assets=assets,
        )


def verify(path):
    with (
        bmt.h5bdm.read(path) as study,
        TemporaryDirectory(prefix='bmt-haddock3-receive-') as temp,
    ):
        directory = Path(temp)
        report_file = study.extract_asset(
            'native_pose_evidence', directory / 'evidence.json'
        )
        report = json.loads(report_file.read_text(encoding='utf-8'))
        require(report['schema'] == SCHEMA, 'Unexpected native pose evidence schema.')
        result = study.read_docking_result()
        carrier = study.read_molecular_system()
        keys = carrier_identities(carrier)
        maps = participants(keys)
        xyz = coordinates_nm(carrier)
        rows = study.verify_pose_bindings([1, 0])
        for pose, binding in zip(reversed(result.poses), rows, strict=True):
            index = binding['pose_index']
            evidence = report['poses'][index]
            name = MODELS[index]
            require(
                pose.pose_id
                == binding['pose_id']
                == evidence['pose_id']
                == f'run1/{STAGE}/{name}'
                and pose.metadata['native_pose'] == evidence
                and evidence['model_name'] == name
                and evidence['stage'] == STAGE
                and evidence['archive_member'] == f'{RUN}/{STAGE}/{name}.gz'
                and evidence['native_asset_role'] == f'native_model_{index + 1}'
                and pose.scores['haddock'] == evidence['stage_score']
                and binding['structure_index'] == evidence['carrier_structure_index']
                and binding['chemical_state_index']
                == evidence['carrier_chemical_state_index'],
                'Pose, stage, native score, or carrier binding differs.',
            )
            native = study.extract_asset(
                evidence['native_asset_role'],
                directory / f'{evidence["model_name"]}.gz',
            )
            require(
                sha_file(native) == evidence['native_pdb_gz_sha256'],
                'Native gzip bytes differ.',
            )
            raw = gzip.decompress(native.read_bytes())
            require(
                sha256(raw).hexdigest() == evidence['native_pdb_sha256'],
                'Native PDB bytes differ.',
            )
            require(
                f'REMARK FILENAME="{evidence["model_name"]}"'
                == raw.decode('ascii').splitlines()[0],
                'Native PDB model name differs.',
            )
            score = re.search(rb'^REMARK HADDOCK score: (.+)$', raw, re.MULTILINE)
            require(
                score is not None
                and np.isclose(
                    float(score[1]), evidence['stage_score'], rtol=0, atol=0.00005
                ),
                'Native PDB score disagrees with the stage index.',
            )
            native_keys, native_xyz = pdb_geometry(raw)
            for role, indices in maps.items():
                atom_map = report['atom_maps'][role]
                original, target = (
                    atom_map['native_pdb_atom_indices'],
                    atom_map['carrier_atom_indices'],
                )
                require(original == target == indices, f'The {role} atom map differs.')
                require(
                    [native_keys[atom] for atom in original]
                    == [keys[atom] for atom in target],
                    f'The {role} atom addresses differ.',
                )
                require(
                    np.array_equal(
                        native_xyz[original], xyz[binding['structure_index'], target]
                    ),
                    f'The {role} coordinates differ from the native PDB.',
                )

    receptor_ca = [atom for atom in maps['receptor'] if keys[atom][1] == 'CA']
    peptide_backbone = [
        atom for atom in maps['peptide'] if keys[atom][1] in ('N', 'CA', 'C', 'O')
    ]
    require(
        len(receptor_ca) == 84 and len(peptide_backbone) == 60,
        'Unexpected evaluation coverage.',
    )
    fit = msm.structure.least_rmsd_fit(
        carrier,
        structure_indices=[0],
        selection_fit=receptor_ca,
        reference_molecular_system=carrier,
        reference_selection_fit=receptor_ca,
        reference_structure_index=1,
        precision='double',
        **CPU,
    )
    rmsd = msm.structure.get_rmsd(
        fit,
        selection=peptide_backbone,
        reference_molecular_system=carrier,
        reference_selection=peptide_backbone,
        reference_structure_index=1,
        **CPU,
    )
    ref_rmsd = msm.structure.get_rmsd(
        fit,
        selection=receptor_ca,
        reference_molecular_system=carrier,
        reference_selection=receptor_ca,
        reference_structure_index=1,
        **CPU,
    )
    return {
        'h5bdm_sha256': sha_file(path),
        'poses': report['poses'],
        'receptor_atoms': len(maps['receptor']),
        'peptide_atoms': len(maps['peptide']),
        'evaluation': {
            'scope': 'tutorial pose 2 compared to tutorial pose 1 after receptor fit',
            'receptor_fit_atoms': len(receptor_ca),
            'peptide_backbone_atoms': len(peptide_backbone),
            'peptide_backbone_rmsd_nm': float(puw.get_value(rmsd, to_unit='nm')[0]),
            'receptor_ca_rmsd_nm': float(puw.get_value(ref_rmsd, to_unit='nm')[0]),
        },
    }


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='operation', required=True)
    writer = commands.add_parser('build')
    writer.add_argument('source', type=Path)
    writer.add_argument('destination', type=Path)
    reader = commands.add_parser('verify')
    reader.add_argument('path', type=Path)
    args = parser.parse_args()
    if args.operation == 'build':
        build(args.source, args.destination)
    else:
        print(json.dumps(verify(args.path), indent=2, allow_nan=False))
