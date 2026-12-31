"""Check the four 7LA9 cap assignments on independent H5MSM copies."""

import argparse
import json
from hashlib import sha256
from pathlib import Path

import molsysmt as msm
import numpy as np
import pyunitwizard as puw


def assignments(system):
    for chain in ('C', 'E'):
        for cap, residue, end, anchor, group, termini in (
            ('ACE', 'THR', 60, 'N', 0, ('ACE', 'carboxylate')),
            ('NME', 'LEU', 164, 'C', 1, ('ammonium', 'NME')),
        ):
            spec = msm.physchem.get_peptide_chemical_template(
                [residue], *termini, hydrogen_policy='explicit_caps'
            )
            template = spec['template']
            atoms = msm.select(system, f'chain_id=="{chain}" and group_name=="{cap}"')
            target = f'chain_id=="{chain}" and group_name=="{residue}" and group_id=="{end}" and atom_name=="{anchor}"'
            pairs = msm.topology.get_atom_name_correspondence(
                template,
                selection=f'group_index=={group}',
                reference_molecular_system=system,
                reference_selection=atoms,
            )
            context = msm.topology.get_atom_name_correspondence(
                template,
                selection=f'group_index=={1 - group} and atom_name=="{anchor}"',
                reference_molecular_system=system,
                reference_selection=target,
            )
            assert pairs.shape == (6, 2) and context.shape == (1, 2)
            lookup = dict(np.vstack([pairs, context]).tolist())
            link = [lookup[i] for i in spec['report']['cap_bond_pairs'][0]]
            yield (
                (chain, cap, link),
                dict(
                    template=template,
                    template_provenance=spec['template_provenance'],
                    selection=atoms,
                    atom_correspondence=pairs,
                    context_atom_correspondence=context,
                ),
            )


def check(source, dest):
    original = msm.h5msm.read(str(source))
    coords = puw.get_value(msm.get(original, coordinates=True), to_unit='nm')
    bonds = original.chemical_states.get_bonds().copy()
    system = original
    plan = list(assignments(original))
    assert len({i for _, opt in plan for i in opt['selection']}) == 24
    info = []
    for (chain, cap, link), options in plan:
        before = msm.physchem.assess_chemical_template(system, **options)
        assert before['status'] == 'compatible'
        applied = msm.physchem.apply_chemical_template(system, **options)
        assert not applied['report']['added_bonds']
        system = applied['molecular_system']
        info.append(
            dict(
                chain=chain,
                cap=cap,
                link=link,
                assignments=len(before['assigned_fields']),
            )
        )
    assert original.chemical_states.get_bonds().equals(bonds)
    msm.convert(system, to_form=dest)
    restored = msm.h5msm.read(str(dest))
    for copy in (system, restored):
        np.testing.assert_array_equal(
            coords, puw.get_value(msm.get(copy, coordinates=True), to_unit='nm')
        )
        for key in ('atom_name', 'atom_id', 'group_index', 'chain_id'):
            np.testing.assert_array_equal(
                *[msm.get(s, element='atom', **{key: True}) for s in (original, copy)]
            )
        history = copy.chemical_states.get_preparation_history()
        new = copy.chemical_states.get_bonds()
        assert len(new) == len(bonds)
        assert (
            len(history) == len(original.chemical_states.get_preparation_history()) + 4
        )
        for ((_, _, link), options), record in zip(plan, history[-4:], strict=True):
            for field in ('atom_correspondence', 'context_atom_correspondence'):
                np.testing.assert_array_equal(options[field], record['report'][field])
            check = msm.physchem.assess_chemical_template(copy, **options)
            assert check['status'] == 'compatible' and not check['assigned_fields']
            row = new[(new.atom1_index == link[0]) & (new.atom2_index == link[1])]
            assert row.bond_order.item() == 1 and row.is_conjugated.item()
            fields = msm.physchem.get_chemical_readiness(
                copy, selection=options['selection']
            )['fields']
            assert all(
                fields[k]['status'] == 'present'
                for k in (
                    'formal_charge',
                    'n_explicit_hydrogens',
                    'n_implicit_hydrogens',
                    'atom_is_aromatic',
                    'bond_is_aromatic',
                    'bond_order',
                )
            )
    coverage = restored.chemical_states.get(connectivity_completeness=True)
    assert coverage == 'partial', coverage
    fields = msm.physchem.get_chemical_readiness(restored)['fields']
    return dict(
        atoms=coords.shape[1],
        caps=info,
        connectivity=coverage,
        readiness={k: f['status'] for k, f in fields.items()},
        admitted=False,
    )


def run(root, out):
    manifest = (root / 'SHA256SUMS').read_bytes()
    assert (
        sha256(manifest).hexdigest()
        == 'd014f98455ae89d5ebda0726fe3305a6ede43bf10a79641ae4a6e6dc954bbd53'
    )
    out.mkdir()
    records = {}
    for name in ['tp-phi-60', 'tp-phi-120', 'tp-caps', 'initial-caps']:
        source = root / 'protein' / f'{name}.h5msm'
        digest = sha256(source.read_bytes()).hexdigest()
        assert any(
            r.startswith(digest + '  ') and r.endswith('protein/' + source.name)
            for r in manifest.decode().splitlines()
        )
        records[name] = dict(sha256=digest, **check(source, out / source.name))
        assert sha256(source.read_bytes()).hexdigest() == digest
        print(name, records[name])
    (out / 'receipt.json').write_text(json.dumps(records, indent=2) + '\n')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep checks enabled.')
    parser = argparse.ArgumentParser()
    parser.add_argument('archive', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    run(args.archive, args.output)
