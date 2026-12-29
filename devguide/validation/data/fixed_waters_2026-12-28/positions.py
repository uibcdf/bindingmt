"""Check 7LA9 oxygen positions after BRD4 fits and refuse the raw docking input."""

import argparse
import json
import runpy
from itertools import combinations
from pathlib import Path

import molsysmt as msm
import numpy as np
from pyunitwizard.record import QuantityRecord

import bindingmt as bmt
from bindingmt import pyunitwizard as puw

HERE = Path(__file__).resolve().parent
REF = runpy.run_path(str(HERE.parent / 'openplbind_7la9_2026-12-27/reference.py'))
PIN = '93333fa67b8a4d5da1902080e2fe353d1715ed74cf6290372a497017df0f70e4'
CHAINS = 'ABCDEF'
RESIDUES = (
    '81TRP 82PRO 83PHE 85GLN 86PRO 87VAL 88ASP 91LYS 92LEU 94LEU 140ASN 146ILE'.split()
)
PAIRS = list(combinations(CHAINS, 2))


def inputs(source):
    original = REF['checked'](
        HERE.parent / 'openplbind_7la9_solvent_2026-12-28/tyr97.json', PIN
    )
    assert (
        original['source_sha256'] == REF['SOURCE']['revision']
        and original['frame'] == 0
    )
    fields = ('chain_id', 'group_id', 'group_name', 'atom_name')
    atoms = list(
        zip(
            *(msm.get(source, element='atom', **{key: True}) for key in fields),
            strict=True,
        )
    )
    waters = {}
    for dimer in original['assemblies'].values():
        screen = dimer['screens'][0]
        assert np.isclose(REF['angstrom'](screen, 'cutoff'), 3.0)
        for triple in screen['triples']:
            ty, water, ligand = [dimer['atoms'][str(i)] for i in triple]
            for label, residue in zip(
                (ty, water, ligand), ('TYR', 'HOH', 'XR7'), strict=True
            ):
                assert atoms[label['source_index']] == (
                    label['chain'],
                    label['group'],
                    residue,
                    label['name'],
                )
            assert (
                ty['name'] == 'OH' and ty['group'] == '97' and ty['chain'] not in waters
            )
            assert water['name'] == 'O' and ligand['name'] in ('O02', 'O08')
            waters[ty['chain']] = water
    assert (
        sorted(waters) == list(CHAINS)
        and len({w['source_index'] for w in waters.values()}) == 6
    )
    return atoms, waters


def anchors(atoms, names):
    axes = {}
    expected = [(residue, name) for residue in RESIDUES for name in names]
    for chain in CHAINS:
        rows = [
            (i, (number + group, name))
            for i, (c, number, group, name) in enumerate(atoms)
            if c == chain and number + group in RESIDUES and name in names
        ]
        assert [label for i, label in rows] == expected, chain
        axes[chain] = [i for i, label in rows]
    return axes


def lengths(values, field):
    q = puw.quantity(np.round(values, 6), 'angstrom')
    return QuantityRecord.from_quantity(q, field='7LA9.' + field).to_dict()


def compare(source, axes, waters):
    fitted = {}
    rmsds = []
    for chain, axis in axes.items():
        fit = msm.structure.least_rmsd_fit(
            source,
            selection_fit=axis,
            structure_indices=0,
            reference_molecular_system=source,
            reference_selection_fit=axes['C'],
            reference_structure_index=0,
            precision='double',
            num_threads=1,
            use_gpu=False,
            return_report=True,
        )
        report = fit['report']
        assert report['schema'] == 'molsysmt.rigid_fit@1' and report['status'] == 'ok'
        assert report['atom_correspondence'] == [
            [i, j] for i, j in zip(axis, axes['C'], strict=True)
        ]
        assert len(report['group_correspondence']) == len(RESIDUES)
        assert waters[chain]['source_index'] in report['moving_atom_indices']
        (transform,) = report['transforms']
        rmsds.append(
            puw.get_value(
                puw.quantity(transform['rmsd'], transform['length_unit']),
                to_unit='angstrom',
            )
        )
        fitted[chain] = fit['molecular_system']
    distances = []
    for left, right in PAIRS:
        q = msm.structure.get_distances(
            fitted[left],
            selection=[waters[left]['source_index']],
            structure_indices=0,
            molecular_system_2=fitted[right],
            selection_2=[waters[right]['source_index']],
            structure_indices_2=0,
            pairs=True,
            pbc=False,
            num_threads=1,
            use_gpu=False,
        )
        distances.append(np.asarray(puw.get_value(q, to_unit='angstrom')).item())
    assert np.isfinite(rmsds + distances).all() and rmsds[2] < 1e-8
    return dict(
        n_atoms=len(axes['C']),
        rmsd=lengths(rmsds, 'fit_rmsd'),
        oxygen=lengths(distances, 'oxygen_separation'),
    )


def run(cif):
    source, _ = REF['recipe']['read_assembly'](cif)
    atoms, waters = inputs(source)
    # These are observations. Never supply a connectivity assumption or repair them.
    try:
        bmt.prepare_receptor(
            source,
            selection="chain_id in ['C','E']",
            fixed_waters=[waters[c]['source_index'] for c in 'CE'],
        )
    except msm.StructuralInconsistencyError as error:
        assert 'connectivity declared complete' in str(error)
    else:
        raise AssertionError('Raw oxygen observations reached receptor preparation.')
    return dict(
        source=REF['SOURCE']['revision'],
        observations=PIN,
        chains=list(CHAINS),
        reference='C',
        residues=RESIDUES,
        waters={c: waters[c] for c in CHAINS},
        pairs=[a + b for a, b in PAIRS],
        backbone=compare(source, anchors(atoms, ('N', 'CA', 'C', 'O')), waters),
        ca=compare(source, anchors(atoms, ('CA',)), waters),
    )


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cif', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    result = run(args.cif)
    with args.output.open('x') as stream:
        print(json.dumps(result, indent=2, allow_nan=False), file=stream)
    for name in ['backbone', 'ca']:
        print(name, result[name]['oxygen']['values'])
