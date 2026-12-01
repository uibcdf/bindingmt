"""Reproduce a saved row's evaluation and verify a relocated H5BDM snapshot."""

import argparse
import json
import shutil
import sys
from pathlib import Path

import molsysmt as msm
import numpy as np
from registered_search import artifact, evaluate, open_artifact, prepared_problem, read

import bindingmt as bmt


def pack(registration, row, result_path, evaluation_path, output):
    result = bmt.DockingResult.from_dict(read(result_path))
    assert len(result), 'Only a result with mapped poses has a molecular carrier.'
    case = registration['cases'][row['case']]
    problem = prepared_problem(case, row['arm'])
    receptor = problem.receptor.to_molecular_system()
    saved_axis = read(open_artifact(case['writer_map'][row['arm']]))[
        'output_to_source_atom_indices'
    ]
    n_receptor = msm.get(receptor, n_atoms=True)
    atom_indices = [n_receptor + index for index in saved_axis]
    carrier = None
    for pose in result.poses:
        assert pose.metadata['prepared_atom_indices'] == saved_axis
        ligand = pose.to_molecular_system(problem.partner)
        frame = msm.merge([receptor, ligand], keep_ids=True)
        if carrier is None:
            carrier = frame
        else:
            msm.append_structures(
                carrier, frame, attribute_policy='strict', in_place=True
            )
    states = msm.get(carrier, structure_chemical_state_index=True)
    assert len(states) == len(result) and all(
        isinstance(state, (int, np.integer)) for state in states
    )
    native = output / 'complex.h5msm'
    msm.h5msm.write(carrier, native, format_version='1.0')
    bindings = [
        dict(
            pose_index=index,
            pose_id=pose.pose_id,
            structure_index=index,
            chemical_state_index=int(states[index]),
            atom_indices=atom_indices,
        )
        for index, pose in enumerate(result.poses)
    ]
    snapshot = output / 'docking.h5bdm'
    bmt.h5bdm.write_docking(
        snapshot,
        result_json=result_path,
        complex_h5msm=native,
        ligand_atom_indices=atom_indices,
        pose_bindings=bindings,
        expected_sha256={
            'docking_result': artifact(result_path)['sha256'],
            'complex': artifact(native)['sha256'],
        },
    )
    relocated = output / 'relocated'
    relocated.mkdir()
    relocated_path = relocated / snapshot.name
    shutil.copyfile(snapshot, relocated_path)
    assert artifact(relocated_path)['sha256'] == artifact(snapshot)['sha256']
    return {
        'canonical_result': artifact(result_path),
        'canonical_evaluation': artifact(evaluation_path),
        'carrier': artifact(native),
        'original_h5bdm': artifact(snapshot),
        'relocated_h5bdm': artifact(relocated_path),
        'bindings': bindings,
    }


def replay(registration, row, pack_record, output):
    original = pack_record['canonical_result']
    located = pack_record['relocated_h5bdm']
    snapshot = Path(located['path'])
    artifact(snapshot, located['sha256'])
    recovered = output / 'result.json'
    with bmt.h5bdm.read(snapshot) as archive:
        archive.extract_asset('docking_result', recovered)
        verified = archive.verify_pose_bindings()
        assert len(verified) == len(pack_record['bindings'])
        for expected, measured in zip(pack_record['bindings'], verified, strict=True):
            assert {key: measured[key] for key in expected} == expected
            assert measured['verified_scope'] == 'ligand'
    artifact(recovered, original['sha256'])
    evaluate(registration, row, recovered, output)
    exact = artifact(
        output / 'redocking.json', pack_record['canonical_evaluation']['sha256']
    )
    assert not any(name == 'vina' or name.startswith('vina.') for name in sys.modules)
    return {
        'result': artifact(recovered),
        'evaluation': exact,
        'verified_bindings': verified,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('pack', 'replay'))
    parser.add_argument('registration', type=Path)
    parser.add_argument('index', type=int)
    parser.add_argument('input', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    registration = read(args.registration)
    row = registration['rows'][args.index]
    args.output.mkdir()
    if args.action == 'pack':
        record = pack(
            registration,
            row,
            args.input / 'result.json',
            args.input / 'redocking.json',
            args.output,
        )
    else:
        record = replay(registration, row, read(args.input), args.output)
    path = args.output / 'receipt.json'
    with path.open('x') as stream:
        json.dump(record, stream, indent=2)
        stream.write('\n')


if __name__ == '__main__':
    main()
