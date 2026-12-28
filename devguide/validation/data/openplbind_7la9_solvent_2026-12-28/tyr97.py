"""Check the Tyr97 observation in the three author dimers of the same 7LA9 crystal."""

import argparse
import json
import runpy
from pathlib import Path

import molsysmt as msm
import numpy as np

import bindingmt as bmt
from bindingmt import pyunitwizard as puw

HERE = Path(__file__).resolve().parent
STUDY = runpy.run_path(str(HERE / 'solvent.py'))
REF = STUDY['REF']
DIMERS = {'1': ('AD', 'G'), '2': ('BF', 'O'), '3': ('CE', 'R')}
PRIMARY = '5b323e1dad57f13d687b160bd9639a08f86a04582940533c8606e0e5fe903fa0'


def shared_water(protein, ligand):
    """Keep each Tyr OH, water O and XR7 O triple in this assembly."""
    return sorted((i, w, j) for w, i in protein for other, j in ligand if w == other)


def observe(src, assembly, number, original):
    model, report = assembly['molecular_system'], assembly['report']
    chains, ligand = DIMERS[number]
    assert (
        report['assembly_id'] == number
        and len(report['operations']) == 1
        and report['operations'][0]['is_identity']
    )
    mapping = {}
    for copy in report['chain_copies']:
        assert copy['source_chain_id'] == copy['output_chain_id']
        for i, j in copy['atom_correspondence'].tolist():
            assert j not in mapping
            mapping[j] = i
    assert sorted(mapping) == list(range(len(mapping))) and len(
        set(mapping.values())
    ) == len(mapping)
    indices = [mapping[i] for i in range(len(mapping))]
    for key in (
        'atom_id',
        'atom_name',
        'group_name',
        'group_id',
        'chain_id',
        'atom_type',
    ):
        old, new = [
            np.asarray(msm.get(obj, element='atom', **{key: True}))
            for obj in (src, model)
        ]
        np.testing.assert_array_equal(old[indices], new)
    old, new = [
        puw.get_value(msm.get(obj, coordinates=True), to_unit='angstrom')
        for obj in (src, model)
    ]
    np.testing.assert_allclose(old[:, indices], new, rtol=0, atol=1e-9)
    assert not any(msm.get(model, element='atom', alternate_location=True) or [])

    def select(query):
        return list(map(int, msm.select(model, query)))

    tyrosine = 'group_name=="TYR" and group_id=="97"'
    tyr = select(tyrosine)
    oh = select(tyrosine + ' and atom_name=="OH"')
    xr7 = select('group_name=="XR7"')
    ends = select('group_name=="XR7" and (atom_name=="O02" or atom_name=="O08")')
    water = select('group_type=="water"')
    labels, names, groups, elements = [
        msm.get(model, element='atom', **{key: True})
        for key in ('chain_id', 'atom_name', 'group_id', 'atom_type')
    ]
    assert len(tyr) == 24 and sorted(labels[i] for i in oh) == list(chains)
    assert len(xr7) == 61 and {labels[i] for i in xr7} == {ligand}
    assert sorted(names[i] for i in ends) == ['O02', 'O08']
    assert water and all(elements[i] == 'O' for i in water + oh + ends)
    (occ,) = msm.get(model, element='atom', occupancy=True)
    assert np.all(occ[tyr + xr7 + water] == 1)

    raw = {}
    source_id = f'RCSB:PDB:7LA9:assembly-{number}:model-1'

    def measure(key, axis, partner, limit):
        interface = bmt.calculate_interface_contacts(
            model,
            participants=dict([axis, partner]),
            cutoff=puw.quantity(limit, 'angstrom'),
            source_id=source_id,
            structure_index=0,
            max_dense_pairs=len(axis[1]) * len(partner[1]),
        )
        raw[key] = interface.to_dict()
        calc = bmt.BindingInterface.from_dict(
            raw[key], experimental=True
        ).contact_calculation
        assert calc['context']['source_id'] == source_id
        pairs = calc['local_pairs']
        assert len(set(map(tuple, pairs))) == len(pairs)
        return dict(
            zip(map(tuple, pairs), REF['angstrom'](calc, 'distances'), strict=True)
        ), calc['cutoff']

    direct, _ = measure('direct', ('protein', tyr), ('ligand', xr7), 4.0)
    screens = []
    used = set(oh + ends)
    for limit in (3.0, 3.5):
        left, cutoff = measure(f'tyr-{limit}', ('water', water), ('protein', oh), limit)
        right, _ = measure(f'xr7-{limit}', ('water', water), ('ligand', ends), limit)
        if number == '3':
            screen = original['screens'][STUDY['CUTOFFS'].index(limit)]
            for role, current, target in [
                ('protein', left, oh),
                ('ligand', right, ends),
            ]:
                pairs = original['contacts'][role]['pairs']
                expected = {
                    tuple(pairs[r])
                    for r in screen['pair_rows'][role]
                    if pairs[r][1] in target
                }
                # Additional protein-facing waters can lie outside the ten-group scope.
                assert expected == {
                    p for p in current if p[0] in original['oxygen_indices']
                }
        triples = shared_water(left, right)
        if number == '3':
            assert {w for _, w, _ in triples} == {1858, 1891}
        used.update(w for _, w, _ in triples)
        screens.append(
            dict(
                cutoff=cutoff,
                triples=triples,
                distances=STUDY['portable_distances'](
                    np.array(
                        [[left[w, i], right[w, j]] for i, w, j in triples]
                    ).reshape(-1, 2)
                ),
            )
        )
    used.update(i for pair in direct for i in pair)
    atoms = {
        str(i): dict(
            source_index=mapping[i],
            chain=labels[i],
            group=str(groups[i]),
            name=names[i],
        )
        for i in sorted(used)
    }
    return raw, dict(
        source=source_id,
        atoms=atoms,
        chains=list(chains),
        water_count=len(water),
        direct_pairs=sorted(direct),
        screens=screens,
    )


def compare(cif, output):
    original = REF['checked'](HERE / 'solvent.json', PRIMARY)
    src, third = REF['recipe']['read_assembly'](cif)
    records, rows = {}, {}
    for number in DIMERS:
        assembly = (
            third
            if number == '3'
            else msm.build.make_bioassembly(
                src, bioassembly=number, structure_indices=0, return_report=True
            )
        )
        records[number], rows[number] = observe(src, assembly, number, original)
    with output.open('x') as f:
        json.dump(records, f, allow_nan=False, separators=(',', ':'))
    return dict(source_sha256=REF['SOURCE']['revision'], frame=0, assemblies=rows)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cif', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    args.output.mkdir()
    result = compare(args.cif, args.output / 'interfaces.json')
    (args.output / 'tyr97.json').write_text(
        json.dumps(result, indent=2, allow_nan=False) + '\n'
    )
