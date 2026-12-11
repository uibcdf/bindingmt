"""Probe the candidate shape backend on 1YCR outside the BindingMT runtime."""

import json
from importlib.metadata import version
from pathlib import Path

import molsysmt as msm
import numpy as np
import shape_complementarity as sc
from replay import _heavy, _verify
from review_reference import _NON_TIM, _ROLES, _maps

import bindingmt as bmt

puw = bmt.pyunitwizard


def _side(system, selection):
    data = msm.get(
        system,
        element='atom',
        selection=selection,
        coordinates=True,
        atom_name=True,
        group_name=True,
        output_type='dictionary',
    )
    xyz = puw.get_value(data['coordinates'], to_unit='angstrom')[0]
    return (xyz.tolist(), list(data['atom_name']), list(data['group_name']))


def _measure(name, system, exchange=False):
    a, b = [_side(system, _ROLES[k]) for k in ('BA' if exchange else 'AB')]
    overlaps = msm.structure.get_steric_overlaps(
        system,
        _ROLES['A'],
        _ROLES['B'],
        include_hydrogens=False,
        overlap_threshold='0.04 nm',
        max_witnesses=0,
    )
    assert overlaps['status'] == 'evaluated'
    result = dict(
        case=name, overlaps=overlaps['n_overlaps'], submitted=[len(a[0]), len(b[0])]
    )
    try:
        score = sc.compute_sc(*a, *b, parallel=False)
    except ValueError as exc:
        if name != 'separated':
            raise
        result['error'] = str(exc)
    else:
        assert (score.atoms_a, score.atoms_b) == (len(a[0]), len(b[0]))
        result.update(
            sc=score.sc,
            median_distance_angstrom=score.median_distance,
            trimmed_area_angstrom2=score.trimmed_area,
            reported=[score.atoms_a, score.atoms_b],
        )
    print(json.dumps(result, allow_nan=False), flush=True)
    return result


def _move(system, displacement, selection):
    return msm.structure.translate(
        system,
        selection=selection,
        translation=puw.quantity(np.array([[displacement]]), 'nm'),
    )


def main():
    assert version('shape-complementarity') == '0.2.0'
    source = Path(msm.__file__).parent / 'data/pdb/1ycr.pdb'
    _verify(source.read_bytes(), _NON_TIM, source)
    native = _heavy(source)
    baseline = _measure('native', native)
    exchanged = _measure('exchanged', native, exchange=True)
    assert baseline['sc'] == exchanged['sc']
    _measure('translation', _move(native, [1.0, -0.5, 0.25], 'all'))
    quarter_turn = np.array([[0.0, -1.0, 0.0], [1.0, 0.0, 0.0], [0.0, 0.0, 1.0]])
    rotated = msm.structure.rotate(native, rotation=quarter_turn)
    _measure('rotation', rotated)
    joint = _move(rotated, [1.0, -0.5, 0.25], 'all')
    check = bmt.assess_interface_against_reference(
        joint,
        native,
        participants=_ROLES,
        reference_participants=_ROLES,
        source_id='joint',
        reference_id='1YCR',
        assignments=_maps(joint, native, False),
        max_dense_pairs=100_000,
    )['assignments']['fixed']
    assert check['fnat']['value'] == 1 and check['interface_rmsd']['rmsd_nm'] < 1e-10
    _measure('joint', joint)
    separated = _move(native, [12.0, 0.0, 0.0], _ROLES['B'])
    assert 'error' in _measure('separated', separated)
    perturbed = _move(native, [0.01, -0.02, 0.0], _ROLES['B'])
    _measure('perturbed', perturbed)
    _measure(
        'perturbed_rotated', msm.structure.rotate(perturbed, rotation=quarter_turn)
    )
    _measure('displaced', _move(native, [0.1, -0.2, 0.0], _ROLES['B']))
    # Put the first B contact atom 0.01 nm from its A partner.
    pairs = msm.structure.get_contacts(
        native,
        selection=_ROLES['A'],
        selection_2=_ROLES['B'],
        output_type='pairs',
        output_indices='atom',
        threshold='0.5 nm',
        pbc=False,
        use_gpu=False,
        parallel=False,
        num_threads=1,
        cell_list=False,
    )[0]
    i, j = min(map(tuple, pairs))
    coords = puw.get_value(msm.get(native, coordinates=True), to_unit='nm')[0]
    overlap = _measure(
        'overlap', _move(native, coords[i] - coords[j] + [0.01, 0.0, 0.0], _ROLES['B'])
    )
    assert overlap['overlaps'] > 0


if __name__ == '__main__':
    main()
