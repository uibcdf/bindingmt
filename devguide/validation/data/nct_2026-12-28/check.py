"""Establish one physical NCT axis, then evaluate both paired arms offline."""

import argparse
import json
import sys
from pathlib import Path

import molsysmt as msm
import numpy as np
import pyunitwizard as puw
from sample import MAPS, MODES, PREVIOUS, SEEDS, digest, inputs

import bindingmt as bmt

# The reviewed SMILES IDX remark lists one-based SMILES indices in serial order.
# Use its heavy skeleton in query order across the two different protonation states.
SKELETON = '[#6]~[#7]1~[#6]~[#6]~[#6]~[#6]~1~[#6]1~[#6]~[#6]~[#6]~[#7]~[#6]~1'
ORDER = [6, 2, 3, 1, 5, 4, 7, 12, 8, 11, 9, 10]
RAW_SHA = {
    1: 'e18dac21d09e90fef6f2372a6cf58c8f8a0b53fe05568e9e6531568e91cd1e28',
    8: '42216f53bb56299c611bfb797bdd702bd042d6dc7d3a21e79f735347916ecc98',
}


def atoms(system, key):
    values = msm.get(system, element='atom', **{key: True})
    if key == 'partial_charge' and puw.is_quantity(values):
        values = puw.get_value(values, to_unit='elementary_charge')
    return np.asarray(values)


def xyz(system):
    return msm.get(system, element='atom', coordinates=True)


def angstrom(quantity):
    return puw.get_value(quantity, to_unit='angstrom')


def labels(system):
    return list(
        zip(
            *(
                atoms(system, k)
                for k in ('chain_id', 'group_id', 'group_name', 'atom_name')
            ),
            strict=True,
        )
    )


def sdf(path, charged):
    system = msm.convert(
        str(path),
        to_form='molsysmt.MolSys',
        stereo_engine='rdkit',
        discard_properties=True,
    )
    types = atoms(system, 'atom_type').tolist()
    assert sorted(types) == ['C'] * 10 + ['H'] * (15 if charged else 0) + ['N'] * 2
    charges = [0] * len(types)
    charges[1] = int(charged)
    assert atoms(system, 'formal_charge').tolist() == charges
    cip = [None] * len(types)
    cip[0 if charged else 7] = 'S'
    if charged:
        cip[1] = 'R'
    for spatial in (False, True):
        result = msm.physchem.get_cip_stereochemistry(
            str(path), from_coordinates=spatial
        )
        assert list(result['atom_stereochemistry']) == cip
    # The native SDF retains Kekule orders. Obtain explicit aromatic metadata
    # on a separate copy and verify the indexed atoms before matching.
    graph = msm.convert(
        msm.convert(system, to_form='rdkit.Mol'), to_form='molsysmt.MolSys'
    )
    for field in ('atom_type', 'formal_charge'):
        np.testing.assert_array_equal(atoms(graph, field), atoms(system, field))
    np.testing.assert_allclose(
        angstrom(xyz(graph)), angstrom(xyz(system)), atol=1e-8, rtol=0
    )
    matches = msm.chemical_states.get_substructure_matches(
        graph, patterns=SKELETON, assume_complete_connectivity=True
    )['matches'][0]
    assert matches.shape == (1, 12)
    assert sorted(matches[0]) == list(range(12))
    return system, matches[0][np.array(ORDER) - 1].tolist()


def reference_axis(reference, pdb, physical, report):
    previous = PREVIOUS / 'crystals.json'
    assert (
        digest(previous)
        == 'b651a61f9a91b974855501413f735e96ea57a98de96a3778910c17ea7c4bd5ba'
    )
    audit = json.loads(previous.read_bytes())
    model = audit['models']['1UW6']
    assert digest(pdb) == model['sha256']
    crystal = msm.convert(str(pdb.resolve()), to_form='molsysmt.MolSys')
    inventory = json.loads(MAPS.read_bytes())
    rec = reference / inventory['receptor_pdbqt']
    assert digest(rec) == inventory['sha256'][rec.name]
    receptor = msm.convert(str(rec.resolve()), to_form='molsysmt.MolSys')
    deposited = labels(crystal)
    anchors = [tuple(x) for x in audit['anchors']]
    assert len(anchors) == 24
    for system, keys, axis in (
        (crystal, deposited, model['fit_indices']),
        (receptor, labels(receptor), audit['receptor_indices']),
    ):
        assert [keys[i] for i in axis] == anchors
        assert all(keys.count(key) == 1 for key in anchors)
    np.testing.assert_allclose(
        angstrom(xyz(receptor))[0, audit['receptor_indices']],
        angstrom(xyz(crystal))[0, model['fit_indices']],
        atol=1e-6,
        rtol=0,
    )

    group = [i for i, key in enumerate(deposited) if key[:3] == ('A', '1208', 'NCT')]
    assert len(group) == 12 and atoms(crystal, 'atom_id')[group].astype(
        int
    ).tolist() == list(range(33100, 33112))
    original = reference / '1uw6_ligand.sdf'
    prepared = reference / '1uw6_ligandH.sdf'
    assert (
        digest(original)
        == 'f9f9e492c8be271198ed27824c6e21aaa539c00b06612b204d3a275058fff862'
    )
    assert (
        digest(prepared)
        == 'ff2126c208addc7b4e767d2950ec9d97299ea655ef1c6fb69cb702d1f471685d'
    )
    source, ref_axis = sdf(original, False)
    partner, lig_axis = sdf(prepared, True)
    assert (
        atoms(crystal, 'atom_type')[group].tolist()
        == atoms(source, 'atom_type').tolist()
    )
    np.testing.assert_allclose(
        angstrom(xyz(crystal))[0, group], angstrom(xyz(source))[0], atol=1e-6, rtol=0
    )
    remark = 'REMARK SMILES IDX ' + ' '.join(f'{i} {j}' for j, i in enumerate(ORDER, 1))
    assert remark in physical.splitlines()
    assert report['physical_atom_serials'] == [*range(1, 13), 14]
    # Independently check the retained prepared coordinates at PDBQT precision.
    distances = msm.structure.get_distances(
        xyz(physical),
        molecular_system_2=xyz(partner),
        pbc=False,
        num_threads=1,
        use_gpu=False,
    )
    rows, cols = np.nonzero(angstrom(distances)[0] < 0.001)
    assert rows.tolist() == list(range(13)) and cols.tolist() == [*lig_axis, 13]
    elements = atoms(physical, 'atom_type').tolist()
    assert elements == atoms(partner, 'atom_type')[cols].tolist()
    assert elements == [*atoms(source, 'atom_type')[ref_axis].tolist(), 'H']
    axis = [group[i] for i in ref_axis]
    info = dict(
        entry='1UW6',
        chain='A',
        residue='NCT',
        group_id='1208',
        pdb_sha256=digest(pdb),
        sdf_sha256=digest(original),
        prepared_sdf_sha256=digest(prepared),
        receptor_sha256=digest(rec),
        crystal_anchors_sha256=digest(previous),
        physical_ligand_sha256=report['physical_sha256'],
        heavy_serials=report['physical_atom_serials'][:-1],
        query=SKELETON,
        smiles_indices=ORDER,
        prepared_indices=lig_axis,
        reference_indices=ref_axis,
        crystal_indices=axis,
        crystal_names=[str(deposited[i][-1]) for i in axis],
        crystal_serials=atoms(crystal, 'atom_id')[axis].astype(int).tolist(),
        excluded_h_serial=14,
        reference_formal_charge=0,
        prepared_formal_charge=1,
        common_carbon_cip='S',
    )
    print(info, flush=True)
    return xyz(crystal)[0, axis, :], info


def result(path, mode, seed, physical, incoming, baseline):
    text = 'pdbqt_text:' + path.read_bytes().decode()
    ids = None
    if mode == 'hydrated':
        projection = msm.form.string_pdbqt_text.read_hydrated_poses(text)
        report = projection['report']
        for field in (
            'physical_atom_serials',
            'physical_atom_index_to_input_row',
            'input_row_to_physical_atom_index',
        ):
            assert report[field] == incoming[field]
        ids = [pose['model_id'] for pose in report['poses']]
        for pose in report['poses']:
            assert [(s['serial'], s['branch_serials']) for s in pose['sites']] == [
                (13, [1, 7]),
                (15, [2, 14]),
            ]
        text = projection['physical_pdbqt_text']
    labels = list(msm.get(text, structure_id=True))
    assert labels == ['1', '2'] or labels == ['1']
    assert ids is None or ids == labels
    for key in ('atom_id', 'atom_name', 'atom_type', 'atom_ff_type', 'partial_charge'):
        np.testing.assert_array_equal(atoms(text, key), atoms(physical, key))
    tree = msm.form.string_pdbqt_text.get_torsion_tree(text)
    assert tree['atom_ids'][tree['branch_atom_pairs']].tolist() == [
        ['1', '7'],
        ['2', '14'],
    ]
    assert tree['torsdof'] == 2
    topology = msm.convert(text, to_form='molsysmt.MolSys', discard_torsion_tree=True)
    np.testing.assert_array_equal(atoms(topology, 'atom_id'), atoms(text, 'atom_id'))
    heavy = msm.select(topology, selection='atom_type!="H"')
    assert list(heavy) == list(range(12))
    coordinates = xyz(text)[:, heavy, :]
    assert coordinates.shape == (len(labels), 12, 3)
    poses = [
        bmt.DockingPose(coords, pose_id=f'{mode}-{seed}-{label}', rank=i)
        for i, (coords, label) in enumerate(zip(coordinates, labels, strict=True), 1)
    ]
    return bmt.DockingResult(
        poses,
        problem_info=dict(
            raw_sha256=digest(path),
            model_ids=labels,
            ligand_sha256=baseline[mode]['ligand_sha256'],
            map_report_sha256=baseline['map_report_sha256'],
        ),
        protocol_info=dict(
            scoring=baseline['scoring'],
            cpu=baseline['cpu'],
            seed=seed,
            search=baseline['search'],
            energy_range=baseline['energy_range'],
        ),
        provenance=dict(
            backend='external_vina',
            backend_version=baseline['vina'],
            preparation=dict(
                mode=mode,
                map_types=baseline[mode]['map_types'],
                scope='physical_heavy_atoms',
            ),
        ),
    )


def check(reference, pdb, raw, output, effort):
    sys.modules['vina'] = None
    baseline, physical, incoming = inputs(reference)
    coords, info = reference_axis(reference, pdb, physical, incoming)
    assert digest(raw / 'hashes.json') == RAW_SHA[effort]
    baseline['search']['exhaustiveness'] = effort
    hashes = json.loads((raw / 'hashes.json').read_bytes())
    evaluations = {}
    for mode in MODES:
        cases = evaluations[mode] = {}
        for seed in SEEDS:
            path = raw / f'{mode}-{seed}.pdbqt'
            assert digest(path) == hashes[path.name]
            if effort == 1 and seed == 123:
                assert hashes[path.name] == baseline[mode]['raw_sha256']
            poses = result(path, mode, seed, physical, incoming, baseline)
            evaluation = bmt.evaluate_redocking(
                poses,
                coords,
                rmsd_cutoff='2 angstrom',
                top_n=(1, 2),
                reference_info=info,
            )
            cases[str(seed)] = evaluation
            print(mode, seed, [row['rmsd'] for row in evaluation['poses']], flush=True)
    output.write_text(json.dumps(evaluations, indent=2, allow_nan=False) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('reference', type=Path)
    parser.add_argument('pdb', type=Path)
    parser.add_argument('raw', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--pm', action='store_true')
    parser.add_argument('--effort', type=int, choices=(1, 8), default=1)
    args = parser.parse_args()
    with puw.context(standard_units=['pm', 'fs'] if args.pm else ['nm', 'ps']):
        check(args.reference, args.pdb, args.raw, args.output, args.effort)
