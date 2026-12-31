"""Check previously declared galectin contact triples on the two paired inventories."""

import json
import sys
from pathlib import Path

import molsysmt as msm
import numpy as np
import pyunitwizard as puw
from galectin import SEEDS, WATERS, environment, load


def check(system, axis, reference, core, name, ligand, kept, saved):
    model, start, indices = ligand
    n = len(start)
    env, order = environment(system, axis, reference, kept)
    src = {int(source): i + n for i, source in enumerate(order)}
    src.update(dict(zip(core, indices, strict=True)))
    assert 2249 in src and src[2249] < n
    assert (19261 in src) == (len(kept) == 3)
    frames = [start]
    labels = [('start', None)]
    for run, kind in [('', 'original'), ('extended', 'longer')]:
        folder = saved / run / ('gal-' + name)
        data = json.loads((folder / 'poses.json').read_bytes())
        np.testing.assert_array_equal(np.load(folder / 'reference_nm.npy'), reference)
        np.testing.assert_array_equal(data['starts'][name]['coordinates_nm'], start)
        for row in data['rows']:
            if row['waters'] == kept:
                frames.append(np.asarray(row['coordinates_nm']))
                labels.append((kind + '-' + row['treatment'], row['status']['code']))
    assert len(frames) == 5
    merged = msm.merge([model, env])
    coords = np.stack([np.vstack([xyz, reference[order]]) for xyz in frames])
    merged.structures = msm.native.Structures(coordinates=puw.quantity(coords, 'nm'))
    assert msm.get(merged, n_atoms=True) == coords.shape[1]
    # Compare the same start and endpoints to their own immobile surroundings.
    # Include explicit H on both sides, and keep the source identity of the peer.
    neighbors, distances = msm.structure.get_minimum_distances(
        merged,
        selection=list(range(n)),
        selection_2=list(range(n, coords.shape[1])),
        as_entity=False,
        pbc=False,
    )
    nearest = puw.get_value(distances, to_unit='angstrom')
    assert nearest.shape == (len(frames), n)
    elements = msm.get(merged, element='atom', atom_type=True)
    hb = msm.interactions.hbonds.get_hbonds(merged, method='baker_hubbard', pbc=False)
    np.testing.assert_array_equal(
        hb.evaluated_structure_indices, np.arange(len(frames))
    )
    sets = [set() for _ in frames]
    for i, j in zip(hb.occurrence_structures, hb.occurrence_relations, strict=True):
        parts = {
            a['role']: int(a['atom_indices'].item())
            for a in hb.relation(j)['participants']
        }
        sets[i].add(tuple(parts[k] for k in ('donor', 'hydrogen', 'acceptor')))
    results = []
    for frame, ((label, code), bonds) in enumerate(zip(labels, sets, strict=True)):

        def present(d, h, a):
            return (src[d], src[h], src[a]) in bonds

        path = [
            present(8926, 8927, 2249),
            present(8929, 8930, 8926),
            present(1104, 1115, 8929),
        ]
        arg = None
        if len(kept) == 3:
            arg = [
                present(19261, 19262, 2249),
                present(496, 507, 19261),
                present(497, 509, 19261),
            ]
        direct = None
        if name == 'amide':
            direct = [
                (src[d], src[h], 46) in bonds for d, h in ((496, 507), (497, 509))
            ]
        i = int(np.argmin(nearest[frame]))
        j = int(neighbors[frame, i])
        assert 0 <= j < len(order)
        closest = dict(
            ligand_index=i,
            ligand_element=str(elements[i]),
            environment_source=int(order[j]),
            environment_element=str(elements[n + j]),
            angstrom=float(nearest[frame, i]),
        )
        results.append(
            dict(
                model=label,
                status=code,
                trp=path,
                arg_water=arg,
                amide_direct=direct,
                closest=closest,
            )
        )
    return results


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep assertions enabled.')
    root, ph, saved, out = map(Path, sys.argv[1:])
    system, axis, reference, ligands, core = load(root, ph)
    rows = {}
    for name in SEEDS:
        for k in (3, 2):
            key = f'{name}-{k}'
            r = check(
                system, axis, reference, core, name, ligands[name], WATERS[:k], saved
            )
            print(
                key,
                [
                    (
                        x['model'],
                        all(x['trp']),
                        all(x['arg_water']) if x['arg_water'] else None,
                        x['amide_direct'],
                    )
                    for x in r
                ],
            )
            assert all(r[0]['trp'])
            assert k != 3 or all(r[0]['arg_water'])
            rows[key] = r
    out.write_text(json.dumps(rows, indent=2) + '\n')
