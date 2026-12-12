"""Score deposited A/B pairs without reading the held-out affinity table."""

import argparse
import json
from hashlib import sha256
from pathlib import Path

import elastnetmt as enm
import molsysmt as msm
import numpy as np
import pyunitwizard as puw
from mechanical_response import (
    _WINDOWS,
    _axes,
    _check_spectrum,
    _credit,
    _load,
    _model,
    _node_rows,
    _scan,
    _sha,
)
from response_examples import measure

from bindingmt._private.interface_burial import area_values

_PDB = {
    '1a22': '2badf46c7244ca4edb10d4517701b02544a56ebd8bbc9c8e32593135f0c3d389',
    '1a4y': '1fd8cdb265fb40162a96e83e498c47971ff041dc50d3447eda2d85c5974c3d80',
}


def _input(path):
    assert sha256(path.read_bytes()).hexdigest() == _PDB[path.stem]
    original = msm.convert(str(path), to_form='molsysmt.MolSys')
    selection = (
        'chain_id in ["A","B"] and group_type == "amino acid" and atom_type != "H"'
    )
    selected = msm.select(original, selection=selection)
    system = msm.extract(original, selection=selected)
    assert (
        msm.get(system, n_structures=True) == 1 and msm.get(system, n_chains=True) == 2
    )
    coords = msm.get(original, element='atom', selection=selected, coordinates=True)
    np.testing.assert_array_equal(
        puw.get_value(msm.get(system, coordinates=True), to_unit='nm'),
        puw.get_value(coords, to_unit='nm'),
    )
    groups = msm.get(
        system,
        element='group',
        group_index=True,
        chain_id=True,
        group_id=True,
        output_type='dictionary',
    )
    seq = msm.convert(system, to_form='string:amino_acids_1')
    assert len(seq) == len(groups['group_index'])
    identities = [
        dict(
            group_index=int(g),
            chain_id=str(chain),
            group_id=str(author),
            amino_acid=str(aa),
        )
        for g, chain, author, aa in zip(
            groups['group_index'],
            groups['chain_id'],
            groups['group_id'],
            seq,
            strict=True,
        )
    ]
    print(
        path.stem,
        len(selected),
        len(identities),
        identities[0],
        identities[-1],
        flush=True,
    )
    return system, list(map(int, selected)), identities


def evaluate(folder, key):
    system, selected, identities = _input(folder / 'inputs' / f'{key}.pdb')
    origin = dict(
        pdb=key.upper(), source_sha256=_PDB[key], original_atom_indices=selected
    )
    report = measure(system, key, 0, 960, origin)
    ref = report['changes']
    groups = np.asarray(ref['reference_group_pairs'], dtype=int)
    assert len(groups) > 0
    values = ref['measurements'][ref['reference_id']]['surface']['values']
    burial = {
        g: float(loss)
        for role in 'AB'
        for g, loss in zip(
            ref['region'][role]['group_indices'],
            area_values(values[f'region_loss_{role}']),
            strict=True,
        )
    }
    output = dict(identities=identities, baseline=report, networks={})
    for cutoff in (12, 15):
        model = _model(system, cutoff)
        ca, group_ids, _, pairs, coords = _axes(model, groups)
        assert len(ca) == len(identities)
        np.testing.assert_array_equal(group_ids, [x['group_index'] for x in identities])
        gradient, directions, lengths = _load(coords, pairs)
        state = _check_spectrum(model)
        print(cutoff, len(groups), state, flush=True)
        row = dict(
            network=state,
            cutoff_angstrom=cutoff,
            atom_indices=ca.tolist(),
            coordinates_sha256_nm=_sha(coords),
            node_pairs=pairs.tolist(),
            group_pairs=groups.tolist(),
            nodes=_node_rows(model, groups, burial),
            reference_distances_nm=lengths.tolist(),
        )
        if state['status'] == 'evaluated':
            row['baseline_credit'] = _credit(model.last_attribution)
            row['windows'] = {
                str(k): _scan(model, gradient, directions, pairs, k) for k in _WINDOWS
            }
        output['networks'][str(cutoff)] = row
    return output


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('key', choices=_PDB)
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError('Enable Python assertions for the study.')
    with enm.attribution():
        data = evaluate(args.folder, args.key)
    with (args.folder / f'{args.key}.json').open('x') as stream:
        json.dump(data, stream, sort_keys=True, allow_nan=False, separators=(',', ':'))
        stream.write('\n')
