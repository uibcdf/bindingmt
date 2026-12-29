"""Reopen pinned Vina searches and test site positions against three crystal models."""

import argparse
import json
import re
import sys
from hashlib import sha256
from pathlib import Path

import molsysmt as msm
import numpy as np
import pyunitwizard as puw
from pyunitwizard.record import QuantityRecord

import bindingmt as bmt
from bindingmt.water_probes import _box_position

HERE = Path(__file__).resolve().parent
BOOK = HERE.parents[3] / 'examples/binding_cases/water_probe_sites.md'
PREVIOUS = HERE.parent / 'autodock4_maps_2026-12-28'
FILES = {
    '1UW6': ('a7ebc8fa54b6d4f3a678d712d4e503be060cc80403983602a71f8e7d248ab1eb', 'NCT'),
    '1UV6': ('987278ee79cd653dc406899cc0ae41602ea8b5e1dd00cc048d8727ec85a9b3e0', 'CCE'),
    '5BP0': ('70b243c73dfc97387f2f1991ccfa2dffcc676c59055722ff44351feadcde3e93', 'FN1'),
}


def angstrom(q):
    return puw.get_value(q, to_unit='angstrom')


def length(values, field):
    return QuantityRecord.from_quantity(
        puw.quantity(np.round(values, 6), 'angstrom'),
        field='bindingmt.water_reference.' + field,
    ).to_dict()


def reopen():
    # The saved results are sufficient. Exercise the complete recipe without Vina.
    sys.modules['vina'] = None
    scope = {}
    blocks = re.findall(r'```python\n(.*?)\n```', BOOK.read_text(), re.S)
    assert len(blocks) == 3
    for block in blocks:
        exec(compile(block, str(BOOK), 'exec'), scope)
    report = scope['summary']
    old = (PREVIOUS / 'candidates.json').read_bytes()
    assert (
        sha256(old).hexdigest()
        == 'ca4ed48d8bf49e1d870d28872841992e2f32b253190b72af3abb4fe187fea583'
    )
    baseline = json.loads(old)
    assert report['poses_per_search'] == baseline['poses_per_search']
    assert report['n_overlap_clusters'] == 7
    assert [
        [[item['seed'], item['pose_id']] for item in site['members']]
        for site in report['sites']
    ] == baseline['member_seed_and_pose']
    old_centers = QuantityRecord.from_dict(baseline['centers']).to_quantity(
        field='bindingmt.water_probe.centers', unit='angstrom'
    )
    values = angstrom(scope['centers'])
    np.testing.assert_allclose(values, angstrom(old_centers), atol=1e-10, rtol=0)
    return report, puw.quantity([values], 'angstrom')


def labels(system):
    return list(
        zip(
            *(
                msm.get(system, element='atom', **{key: True})
                for key in ('chain_id', 'group_id', 'group_name', 'atom_name')
            ),
            strict=True,
        )
    )


def radial(system, center):
    point = puw.quantity([[angstrom(center)]], 'angstrom')
    return angstrom(
        msm.structure.get_distances(
            system, molecular_system_2=point, pbc=False, num_threads=1, use_gpu=False
        )
    )[0, :, 0]


def crystal(path, ligand, reference, anchors, box, submitted):
    source = msm.convert(str(path.resolve()), to_form='molsysmt.MolSys')
    assert msm.get(source, n_structures=True) == 1
    atoms = labels(source)
    assert all(atoms.count(label) == 1 for label in anchors)
    axis = [atoms.index(label) for label in anchors]
    target = list(anchors.values())
    fitted = msm.structure.least_rmsd_fit(
        source,
        selection_fit=axis,
        structure_indices=0,
        reference_molecular_system=reference,
        reference_selection_fit=target,
        reference_structure_index=0,
        precision='double',
        num_threads=1,
        use_gpu=False,
        return_report=True,
    )
    audit = fitted['report']
    assert audit['status'] == 'ok'
    assert audit['atom_correspondence'] == [
        list(p) for p in zip(axis, target, strict=True)
    ]
    (transform,) = audit['transforms']
    rmsd = float(angstrom(puw.quantity(transform['rmsd'], transform['length_unit'])))
    assert rmsd <= 1.5
    system = fitted['molecular_system']
    # The smallest sphere around the box is only an initial screen.
    nearby = radial(system, box.center)
    radius = np.linalg.norm(angstrom(box.lengths)) / 2
    candidates = [
        i
        for i, (_, _, name, atom) in enumerate(atoms)
        if (name == ligand or (name, atom) == ('HOH', 'O')) and nearby[i] <= radius
    ]
    coords = msm.get(system, element='atom', coordinates=True)[0]
    selected = [
        i for i in candidates if _box_position(coords[i], submitted) != 'outside'
    ]
    ids = [i for i in selected if atoms[i][2] == 'HOH']
    ligand_groups = sorted({atoms[i][:3] for i in selected if atoms[i][2] == ligand})
    result = dict(
        fit_rmsd=length(rmsd, 'fit_rmsd'),
        fit_indices=axis,
        ligand_groups_in_box=ligand_groups,
        waters=[
            dict(
                atom_index=i,
                chain=atoms[i][0],
                group=atoms[i][1],
                box_position=_box_position(coords[i], submitted),
            )
            for i in ids
        ],
    )
    return system, ids, result


def comparison(sites, system, ids, cutoff):
    if not ids:
        return dict(
            status='no_oxygen_in_box',
            matches=[],
            unmatched_sites=None,
            unmatched_waters=None,
        )
    args = dict(molecular_system_2=system, selection_2=ids, pbc=False)
    nearest, d = msm.structure.get_minimum_distances(sites, as_entity=False, **args)
    reverse, _ = msm.structure.get_minimum_distances(sites, as_entity_2=False, **args)
    distances = angstrom(d)[0]
    assert np.isfinite(distances).all()
    matches = [
        dict(site=i, water=int(j))
        for i, j in enumerate(nearest[0])
        if reverse[0, j] == i and distances[i] <= float(angstrom(cutoff))
    ]
    return dict(
        status='compared',
        nearest_water=nearest[0].tolist(),
        nearest_site=reverse[0].tolist(),
        nearest_distance=length(distances, 'nearest_distance'),
        matches=matches,
        unmatched_sites=len(distances) - len(matches),
        unmatched_waters=len(ids) - len(matches),
    )


def run(input_dir, receptor, expanded, output):
    summary, sites = reopen()
    output.mkdir()
    (output / 'sites.json').write_text(json.dumps(summary, indent=2) + '\n')
    larger = bmt.summarize_water_probes(
        [
            bmt.DockingResult.from_dict(
                json.loads((expanded / f'probe-{seed}.json').read_text())
            )
            for seed in summary['seeds']
        ]
    )
    (output / 'expanded.json').write_text(json.dumps(larger, indent=2) + '\n')
    more = QuantityRecord.from_dict(larger['centers']).to_quantity(
        field='bindingmt.water_probe.centers', unit='angstrom'
    )
    more = puw.quantity([angstrom(more)], 'angstrom')
    common = summary['conditions']
    assert sha256(receptor.read_bytes()).hexdigest() == common['receptor_sha256']
    box = bmt.BoxRegion.from_dict(common['search_domain'])
    reference = msm.convert(str(receptor.resolve()), to_form='molsysmt.MolSys')
    anchors = {
        label: i
        for i, (label, d) in enumerate(
            zip(labels(reference), radial(reference, box.center), strict=True)
        )
        if label[-1] == 'CA' and d <= 10.0
    }
    assert len(anchors) == 24 and {key[0] for key in anchors} == {'A', 'B'}
    cutoff = puw.quantity(1.5, 'angstrom')
    assert all(s['box_position'] == 'inside' for s in summary['sites'])
    assert all(s['box_position'] != 'outside' for s in larger['sites'])
    interior = [
        s['site_index'] for s in larger['sites'] if s['box_position'] == 'inside'
    ]
    results = dict(
        cutoff=length(angstrom(cutoff), 'cutoff'),
        rule='mutual_nearest_inclusive',
        expanded_interior_indices=interior,
        anchors=list(anchors),
        receptor_indices=list(anchors.values()),
        models={},
    )
    original_oxygens = None
    for code, (digest, ligand) in FILES.items():
        path = input_dir / (code + '.pdb')
        assert sha256(path.read_bytes()).hexdigest() == digest
        system, ids, info = crystal(
            path, ligand, reference, anchors, box, common['backend_box']
        )
        # Compare observed positions to each other without using probe sites.
        if code == '1UW6':
            assert ids
            original_oxygens = msm.get(
                system, element='atom', selection=ids, coordinates=True
            )
        else:
            assert original_oxygens is not None
            info['against_1uw6'] = comparison(original_oxygens, system, ids, cutoff)
        check = comparison(sites, system, ids, cutoff)
        info['expanded'] = comparison(more, system, ids, cutoff)
        water_indices = [
            i for i, w in enumerate(info['waters']) if w['box_position'] == 'inside'
        ]
        observed = [ids[i] for i in water_indices]
        info['interior_water_indices'] = water_indices
        info['original_interior'] = comparison(sites, system, observed, cutoff)
        info['expanded_interior'] = comparison(
            more[:, interior, :], system, observed, cutoff
        )
        results['models'][code] = dict(sha256=digest, **info, **check)
        print(
            code,
            info['ligand_groups_in_box'],
            len(ids),
            check['matches'],
            info['expanded']['matches'],
        )
    (output / 'crystals.json').write_text(json.dumps(results, indent=2) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('input_dir', type=Path)
    parser.add_argument('receptor', type=Path)
    parser.add_argument('expanded', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    run(args.input_dir, args.receptor, args.expanded, args.output)
