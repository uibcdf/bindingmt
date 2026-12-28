"""Check MolSysMT #777 against the original BindingMT 7U2Z pilot and paired results."""

import argparse
import json
from hashlib import sha256
from pathlib import Path

import molsysmt as msm
import numpy as np

import bindingmt as bmt
from bindingmt import pyunitwizard as puw

BASELINE = np.column_stack([np.arange(25)] * 2)


def checked(path, digest):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != digest:
        raise ValueError(f'Changed 7U2Z input: {path.name}')
    return raw


def normalize(system):
    stereo = list(msm.get(system, element='atom', atom_stereochemistry=True))
    assert stereo[15] == 'R' and stereo.count('unspecified') == 24
    result = msm.physchem.normalize_aromatic_bond_orders(system)
    assert len(result['report']['changed_bond_indices']) == 12
    molecular_system = result['molecular_system']
    maps = msm.chemical_states.get_atom_correspondences(
        molecular_system, max_matches=256
    )
    assert maps['search_complete']
    np.testing.assert_array_equal(maps['atom_correspondences'], BASELINE[None])
    return molecular_system, maps


def prepare(inputs, output):
    if output.exists() or output.is_symlink():
        raise FileExistsError(output)
    ccd = checked(
        inputs / 'L7C.cif',
        'f022d1fec1d7a1353a330f33c7185da281bd38cfff4a5dfc6df598bd7a04d921',
    )
    original = inputs / 'ligand-fixed-state.h5msm'
    checked(
        original, 'aa5724e601c2232bbe533b2ad0507adb7e2e0f0b8441e77c5d40eaabde214a32'
    )
    fixed = msm.h5msm.read(str(original))
    coords = puw.get_value(msm.get(fixed, coordinates=True), to_unit='nm').copy()
    initial = list(msm.get(fixed, element='atom', atom_stereochemistry=True))
    assert initial[15] == 'R' and initial.count(None) == 24
    definition = msm.physchem.get_chemical_template(
        'L7C',
        source=ccd,
        method='ccd_canonical_descriptor',
        hydrogen_policy='stored_counts',
        descriptor_program='CACTVS',
    )
    assert definition['report']['status'] == 'constructed'
    template = definition['template']
    mapping = msm.topology.get_atom_name_correspondence(
        template, reference_molecular_system=fixed
    )
    np.testing.assert_array_equal(mapping, BASELINE)
    kwargs = dict(
        template=template,
        template_provenance=definition['template_provenance'],
        atom_correspondence=mapping,
    )
    audit = msm.physchem.assess_chemical_template(fixed, **kwargs)
    assert audit['status'] == 'compatible' and not audit['issues']
    prepared = msm.physchem.apply_chemical_template(fixed, **kwargs)['molecular_system']
    msm.h5msm.write(prepared, str(output))
    reopened = msm.h5msm.read(str(output))
    assert list(msm.get(fixed, element='atom', atom_stereochemistry=True)) == initial
    _, reference_maps = normalize(template)

    def verify(system):
        normalized, maps = normalize(system)
        for obj in (system, normalized):
            np.testing.assert_array_equal(
                coords, puw.get_value(msm.get(obj, coordinates=True), to_unit='nm')
            )
            np.testing.assert_array_equal(
                msm.topology.get_atom_name_correspondence(
                    obj, reference_molecular_system=fixed
                ),
                BASELINE,
            )
        assert maps['source_graph_digest'] == reference_maps['source_graph_digest']
        return normalized, maps

    verify(prepared)
    return verify(reopened)


def receive(data, inputs, output):
    pilot = data / 'candidate-results-3611a93c-20261226'
    paired = data / 'openplbind-7u2z-pairs-20261227/study'
    control = json.loads(
        checked(
            pilot / 'evaluation.json',
            '5cfdc1b3b5a8362bd6f2205df1bd7ae28f003eb9155acdc86399fa3a0979f014',
        )
    )
    study = json.loads(
        checked(
            paired / 'read-search.json',
            '4fee4c4eeb680dd5dc6e2a56a7e61b9940215acf65a57f531ee127d52425ef85',
        )
    )
    assert len(control['poses']) == 5 and control['threshold'] == 2
    assert len(study['arms']) == 8
    assert sum(len(arm['poses']) for arm in study['arms'].values()) == 34
    order = json.loads(
        checked(
            inputs / 'ligand-axis.json',
            '03483565ea55e1d41c8eb03f11371d57450fe57a484e9fae2c167113287176dd',
        )
    )
    positions = [order.index(i) for i in range(25)]
    assert (
        positions == control['ligand_positions'] and control['rmsd_unit'] == 'angstrom'
    )
    reference, maps = prepare(inputs, output)
    assert maps['source_graph_digest'] == control['comparison']['graph_digest']
    assert (
        maps['correspondence_digest'] == control['comparison']['correspondence_digest']
    )
    probe = msm.copy(reference)

    def check(saved, receipt, digest, field):
        result = bmt.DockingResult.from_dict(json.loads(checked(saved, digest)))
        assert len(result.poses) == len(receipt['poses']) > 0
        measurements = []
        for pose, previous in zip(result.poses, receipt['poses'], strict=True):
            assert (pose.rank, pose.pose_id) == (previous['rank'], previous['pose_id'])
            xyz = puw.get_value(pose.coordinates, to_unit='angstrom')
            assert xyz.shape == (26, 3)
            msm.set(
                probe,
                structure_indices=0,
                coordinates=puw.quantity(xyz[positions][None], 'angstrom'),
            )
            cip = msm.physchem.get_cip_stereochemistry(probe, from_coordinates=True)
            assert cip['atom_stereochemistry'][15] == 'R'
            answer = msm.structure.get_symmetry_corrected_rmsd(
                probe,
                reference_molecular_system=reference,
                baseline_atom_correspondence=BASELINE,
                correspondences=maps,
                max_matches=256,
                parallel=False,
                num_threads=1,
            )
            assert answer['alignment'] == answer['periodic_imaging'] == 'none'
            rmsd = float(puw.get_value(answer['rmsd'], to_unit='angstrom')[0])
            assert rmsd == previous[field]
            assert (rmsd <= control['threshold']) == previous['recovered']
            measurements.append(
                dict(
                    id=pose.pose_id,
                    rank=pose.rank,
                    rmsd=rmsd,
                    recovered=previous['recovered'],
                )
            )
        return measurements

    return dict(
        pdb='7U2Z',
        component='L7C',
        unit='angstrom',
        threshold=control['threshold'],
        correspondence=maps['correspondence_digest'],
        graph=maps['source_graph_digest'],
        pilot=check(
            pilot / 'search/result.json',
            control,
            control['result_sha256'],
            'symmetry_rmsd',
        ),
        paired={
            k: check(
                paired / 'search' / k / 'result.json',
                arm,
                arm['sha256'],
                'rmsd_angstrom',
            )
            for k, arm in study['arms'].items()
        },
    )


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data', type=Path)
    parser.add_argument('inputs', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    print(
        json.dumps(
            receive(args.data, args.inputs, args.output), indent=2, allow_nan=False
        )
    )
