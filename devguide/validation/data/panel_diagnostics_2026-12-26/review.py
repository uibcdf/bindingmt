"""Diagnose coverage, ordering and interpartner overlaps in the frozen Vina panel."""

import argparse
import json
from hashlib import file_digest
from pathlib import Path

import molsysmt as msm
import numpy as np

import bindingmt as bmt

MANIFEST = 'cf682006e41f620f65c9c85ef645102a74f235fb4ef39b47f758f20b9768a189'
puw = msm.pyunitwizard


def sha(path):
    with path.open('rb') as stream:
        return file_digest(stream, 'sha256').hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def outcome(flags):
    if not any(flags):
        return 'absent_from_returned_set'
    return 'first' if flags[0] else 'later_only'


def scan(mol, frame, receptor, ligand):
    report = msm.structure.get_steric_overlaps(
        mol,
        selection=receptor,
        selection_2=ligand,
        structure_index=frame,
        radius_definition='vdw',
        overlap_threshold=puw.quantity(0.04, 'nm'),
        include_hydrogens=False,
        pbc=False,
        exclude_bonded_within=0,
        max_witnesses=5,
    )
    assert report['length_unit'] == 'nm' and report['comparison'] == '>='
    assert report['overlap_threshold_nm'] == 0.04
    assert report['status'] == 'evaluated' and report['n_pairs_unassessed'] == 0
    assert report['n_pairs_evaluated'] == len(receptor) * len(ligand)
    assert report['n_pairs_excluded'] == 0 and report['structure_index'] == frame
    assert np.isfinite(report['max_overlap_nm'])
    return report


def measure(folder, row, case, files):
    data = read(folder / 'redocking.json')
    assert sha(folder / 'redocking.json') == row['evaluation']['sha256']
    criterion = data['criterion']
    assert criterion['metric'] == 'positional_rmsd' and criterion['comparison'] == '<='
    assert criterion['cutoff'] == 2 and criterion['unit'] == 'angstrom'
    assert criterion['alignment'] == criterion['symmetry_correction'] == 'none'
    ref = data['reference']
    info = ref['declared_info']
    assert (
        info['parent_result_sha256']
        == row['result']['sha256']
        == sha(folder / 'result.json')
    )
    assert info['observed_h5msm_sha256'] == case['observed_h5msm']['sha256']
    assert info['atom_map_sha256'] == case['written_to_observed'][row['arm']]['sha256']
    written = read(files[case['writer_map'][row['arm']]['sha256']])[
        'output_to_source_atom_indices'
    ]
    reference_map = read(files[info['atom_map_sha256']])
    assert [reference_map[i] for i in info['pose_written_indices']] == info[
        'observed_atom_indices'
    ]
    with bmt.h5bdm.read(folder / 'docking.h5bdm') as archive:
        bindings = archive.verify_pose_bindings()
        mol = archive.read_molecular_system()
    assert sha(folder / 'docking.h5bdm') == row['relocated_readback']['h5bdm']['sha256']
    assert len(bindings) == len(data['poses']) == row['pose_count'] > 0
    atoms = bindings[0]['atom_indices']
    (boundary,) = {a - b for a, b in zip(atoms, written, strict=True)}
    elements = msm.get(mol, element='atom', atom_type=True)
    receptor = [i for i in range(boundary) if elements[i] != 'H']
    ligand = [atoms[i] for i in info['pose_written_indices']]
    assert len(set(ligand)) == len(ligand) == row['comparison_atom_count']
    assert (
        receptor and min(ligand) >= boundary and all(elements[i] != 'H' for i in ligand)
    )

    # Change only the mapped heavy atoms in a detached reference control.
    coords = ref['coordinates']
    assert coords['unit'] == 'angstrom'
    observed = puw.quantity(np.array([coords['value']]), 'angstrom')
    control = msm.extract(mol, structure_indices=0, copy_if_all=True)
    msm.set(control, element='atom', selection=ligand, coordinates=observed)
    measured = msm.get(control, element='atom', selection=ligand, coordinates=True)
    np.testing.assert_allclose(
        puw.get_value(measured, to_unit='angstrom'),
        [coords['value']],
        rtol=0,
        atol=1e-10,
    )
    reference = scan(control, 0, receptor, ligand)
    poses = []
    for i, (binding, pose) in enumerate(zip(bindings, data['poses'], strict=True)):
        assert binding['pose_index'] == i and binding['pose_id'] == pose['pose_id']
        assert (
            binding['atom_indices'] == atoms and binding['verified_scope'] == 'ligand'
        )
        assert pose['rank'] == pose['position'] == i + 1
        assert np.isfinite(pose['rmsd']) and pose['rmsd'] >= 0
        assert pose['recovered'] == (pose['rmsd'] <= criterion['cutoff'])
        steric = scan(mol, binding['structure_index'], receptor, ligand)
        assert steric['chemical_state_index'] == binding['chemical_state_index']
        poses.append(
            dict(
                pose_id=pose['pose_id'],
                rank=pose['rank'],
                recovered=pose['recovered'],
                rmsd=dict(value=pose['rmsd'], unit=criterion['unit']),
                steric=steric,
            )
        )
    flags = [p['recovered'] for p in poses]
    assert (
        flags[0] == row['rank_one_recovered']
        and any(flags) == row['any_returned_recovered']
    )
    return dict(
        **{k: row[k] for k in ('index', 'arm', 'seed', 'case', 'exhaustiveness')},
        outcome=outcome(flags),
        observed_control=reference,
        poses=poses,
    )


def summarize(rows):
    assert len(rows) == 24 and {r['index'] for r in rows} == set(range(24))
    summary = {}
    for case, expected in [('1HSG', 50), ('1STP', 41)]:
        group = [r for r in rows if r['case'] == case]
        controls = [r['observed_control'] for r in group]
        assert len({r['n_overlaps'] for r in controls}) == 1
        assert np.ptp([r['max_overlap_nm'] for r in controls]) < 1e-10
        all_poses = [p for row in group for p in row['poses']]
        assert len(all_poses) == expected
        record = dict(
            observed_pairs=controls[0]['n_overlaps'],
            observed_peak_nm=controls[0]['max_overlap_nm'],
            searches={},
            poses={},
        )
        for effort in (1, 8):
            block = [r for r in group if r['exhaustiveness'] == effort]
            assert len(block) == len({(r['arm'], r['seed']) for r in block}) == 6
            record['searches'][str(effort)] = {
                key: sum(row['outcome'] == key for row in block)
                for key in ('first', 'later_only', 'absent_from_returned_set')
            }
        for key, flags in [('recovered', True), ('missed', False)]:
            reports = [p['steric'] for p in all_poses if p['recovered'] == flags]
            record['poses'][key] = dict(
                count=len(reports),
                with_overlap=sum(r['n_overlaps'] > 0 for r in reports),
                total_pairs=sum(r['n_pairs_evaluated'] for r in reports),
                max_overlap_nm=max(
                    (r['max_overlap_nm'] for r in reports), default=None
                ),
            )
        summary[case] = record
    return summary


def review(base):
    manifest = base / 'manifest.json'
    assert sha(manifest) == MANIFEST
    files = {}
    for name, item in read(manifest)['files'].items():
        path = base / name
        assert sha(path) == item['sha256'], name
        files[item['sha256']] = path
    ledger = read(base / 'records/saved_panel_comparison_2026-12-01.json')
    registration = read(files[ledger['registration']['sha256']])
    rows = []
    for row in ledger['rows']:
        assert row['status'] == 'completed_evaluated'
        registered = registration['rows'][row['index']]
        assert all(
            row[key] == registered[key]
            for key in ('case', 'arm', 'seed', 'exhaustiveness')
        )
        folder = base / 'rows' / f'{row["index"]:03}'
        rows.append(measure(folder, row, registration['cases'][row['case']], files))
    return dict(
        manifest_sha256=MANIFEST,
        bindingmt=bmt.__version__,
        molsysmt=msm.__version__,
        length_unit='nm',
        summary=summarize(rows),
        rows=rows,
    )


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Verification requires assertions.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    result = review(args.base)
    with args.output.open('x') as stream:
        json.dump(result, stream, allow_nan=False)
    print(json.dumps(result['summary'], indent=2))
