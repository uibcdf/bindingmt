"""Produce the two observed-chain L99A controls. No relaxation or scoring."""

import argparse
import json
import os
import shutil
import subprocess
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

import molsysmt as msm
import numpy as np

DATA = Path(__file__).resolve().parents[1]
REFERENCES = DATA / 'free_energy_lysozyme_2026-12-02' / 'crystals.json'
# Template atom order, specified before calling the provider. Positions are zero based.
TEMPLATES = {
    '181L': ('BNZ', 'c1ccccc1', 'C1 C2 C3 C4 C5 C6', 6),
    '187L': ('PXY', 'Cc1ccc(C)cc1', "C1' C1 C2 C3 C4 C4' C5 C6", 10),
}
PROTEIN = 'molecule_type=="protein"'
MM = msm.molecular_mechanics
PUW = msm.pyunitwizard
AXES = ('source_to_output_atom_indices', 'output_to_source_atom_indices')


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def encode(value):
    if isinstance(value, (np.ndarray, np.generic)):
        return value.tolist()
    raise TypeError(type(value))


def save(path, data):
    with path.open('x') as stream:
        json.dump(data, stream, default=encode, allow_nan=False, indent=2)
        stream.write('\n')
    return {'id': path.name, 'sha256': digest(path)}


def xyz(s):
    coords = msm.get(s, element='atom', coordinates=True)
    (positions,) = PUW.get_value(coords, to_unit='nm')
    require(np.isfinite(positions).all(), 'Invalid coordinates.')
    return positions


def edges(s):
    return {tuple(sorted(e)) for e in msm.chemical_states.get_bondgraph(s).edges}


def names(s):
    return list(msm.get(s, element='atom', atom_name=True))


def elements(s):
    return list(msm.get(s, element='atom', atom_type=True))


def fixed_ligand(observed, pdb):
    ccd, smiles, labels, count = TEMPLATES[pdb]
    labels = labels.split()
    observed_names = names(observed)
    pairs = [[i, observed_names.index(name)] for i, name in enumerate(labels)]
    normalized = msm.physchem.normalize_aromatic_bond_orders(observed)
    ring = normalized['report']
    require(len(ring['bond_indices']) == 6, 'Expected a declared aromatic ring.')
    applied = msm.physchem.apply_chemical_template(
        normalized['molecular_system'],
        template=msm.convert(smiles, to_form='molsysmt.MolSys'),
        atom_correspondence=pairs,
        template_provenance=dict(
            identity=ccd,
            version='1',
            source_uri='smiles:' + smiles,
            checksum='sha256:' + sha256(smiles.encode()).hexdigest(),
            hydrogen_policy='stored_counts',
        ),
    )
    added = msm.build.add_missing_hydrogens(
        applied['molecular_system'],
        pH=None,
        engine='RDKit',
        mode='fixed_chemical_state',
        return_report=True,
    )
    ligand, report = added['molecular_system'], added['report']
    n = len(labels)
    require(
        report['n_added_hydrogens'] == count
        and elements(ligand) == ['C'] * n + ['H'] * count
        and list(msm.get(ligand, element='atom', formal_charge=True))
        == [0] * (n + count)
        and names(ligand)[:n] == names(observed)
        and np.array_equal(xyz(ligand)[:n], xyz(observed)),
        'Ligand chemistry or heavy atom identity changed.',
    )
    return ligand, dict(
        ccd=ccd,
        smiles=smiles,
        template_atom_names=labels,
        template_to_observed_pairs=pairs,
        observed_ring_pairs=ring['bonded_atom_pairs'],
        original_ring_orders=ring['original_bond_orders'],
        representation=ring['method'],
        template_report=applied['report'],
        hydrogen_addition=report,
    )


def charge(ligand, ccd, folder):
    # AmberTools is the parameter producer. Use the connection table, not PDB.
    commands = [
        f'antechamber -i ligand.sdf -fi mdl -o ligand.mol2 -fo mol2 -c bcc '
        f'-nc 0 -m 1 -at gaff2 -rn {ccd} -an y -seq n -s 2',
        'parmchk2 -i ligand.mol2 -f mol2 -o ligand.frcmod -s gaff2',
    ]
    with TemporaryDirectory(dir=folder) as temp:
        work = Path(temp)
        msm.convert(ligand, to_form=str(work / 'ligand.sdf'))
        for cmd in commands:
            log = folder / (cmd.split()[0] + '.log')
            with log.open('x') as out:
                subprocess.run(
                    cmd.split(),
                    cwd=work,
                    check=True,
                    stdout=out,
                    stderr=subprocess.STDOUT,
                )
            require('Warning:' not in log.read_text(), f'Inspect {log.name}.')
        require('geometry converged' in (work / 'sqm.out').read_text(), 'SQM failed.')
        require(
            'ATTN' not in (work / 'ligand.frcmod').read_text(), 'Unassigned parameter.'
        )
        for name in ('ligand.sdf', 'ligand.mol2', 'ligand.frcmod', 'sqm.in', 'sqm.out'):
            shutil.copyfile(work / name, folder / name)

    mol2 = folder / 'ligand.mol2'
    typed = msm.convert(str(mol2), to_form='molsysmt.MolSys')
    sdf = msm.convert(str(folder / 'ligand.sdf'), to_form='molsysmt.MolSys')
    types = ['ca'] * 6 + (
        ['ha'] * 6 if ccd == 'BNZ' else ['c3'] * 2 + ['ha'] * 4 + ['hc'] * 6
    )
    q = PUW.get_value(
        msm.get(str(mol2), element='atom', partial_charge=True),
        to_unit='elementary_charge',
    )
    require(
        elements(typed) == types and abs(sum(q)) < 3e-6,
        'GAFF2 types or net charge changed.',
    )
    for before, product, tolerance in ((ligand, sdf, 5.01e-6), (sdf, typed, 5.01e-5)):
        require(edges(product) == edges(ligand), 'Ligand bond graph changed.')
        require(
            np.max(abs(xyz(product) - xyz(before))) <= tolerance,
            'Ligand axis or coordinates changed.',
        )
        flags = msm.get(product, element='bond', bond_is_aromatic=True)
        pairs = msm.get(product, element='bond', bonded_atom_pairs=True)
        ring = {
            tuple(sorted(pair)) for pair, flag in zip(pairs, flags, strict=True) if flag
        }
        require(
            ring == {(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (0, 5)},
            'Aromatic ring changed.',
        )
    return dict(
        commands=commands, gaff2=types, partial_charge_e=q, particle_names=names(typed)
    )


def export(protein, folder):
    msm.set(protein, element='group', selection=[30], group_name='HIP')
    msm.convert(protein, to_form=str(folder / 'protein.pdb'))
    leap = msm.third_party.tleap.TLeap()
    leap.load_parameters(
        'leaprc.protein.ff14SB', 'leaprc.gaff2', str(folder / 'ligand.frcmod')
    )
    leap.set_global_parameter(PBRadii='mbondi2')
    leap.load_unit('prot', str(folder / 'protein.pdb'))
    leap.load_unit('lig', str(folder / 'ligand.mol2'))
    leap.save_unit('prot', str(folder / 'standalone_protein.prmtop'))
    leap.save_unit('lig', str(folder / 'standalone_ligand.prmtop'))
    leap.combine('assembly', 'prot', 'lig')
    leap.check_unit('assembly')
    leap.get_total_charge('assembly')
    leap.save_unit('assembly', str(folder / 'complex.prmtop'))
    leap.export_script(str(folder / 'parent.leap'))
    result = leap.run(strict=True, return_diagnostics=True)
    require(result['return_code'] == 0, 'LEaP failed.')


def mapping(n, outputs):
    # An explicit projection. MolSysMT checks both axes, removals and additions.
    inverse = [-1] * n
    for j, i in enumerate(outputs):
        if i != -1:
            inverse[i] = j
    direct = dict(
        schema='molsysmt.atom_map@1',
        n_source_atoms=n,
        n_output_atoms=len(outputs),
        source_to_output_atom_indices=inverse,
        output_to_source_atom_indices=outputs,
    )
    msm.element.atom.compose_atom_maps([direct])
    return direct


def keys(s):
    return list(
        zip(msm.get(s, element='atom', group_index=True), names(s), strict=True)
    )


def check_source(source, carrier, ref, ligand, typed):
    """Test the declared residue/name and template axes against the original crystal."""
    prot = list(map(int, msm.select(source, selection=PROTEIN)))
    lig = list(map(int, msm.select(source, selection='group_index==165')))
    labels = names(source)
    require(
        len(prot) == 1289 and [labels[i] for i in lig] == ref['selected_atom_names'],
        'Wrong crystal axes.',
    )
    source_names, target_names = keys(source), keys(carrier)
    lookup = {source_names[i]: i for i in prot}
    require(
        len(lookup) == len(prot) and len(set(target_names)) == len(target_names),
        'Ambiguous protein label.',
    )
    nlig = len(typed['gaff2'])
    require(
        names(carrier)[-nlig:] == typed['particle_names'],
        'Ligand export order changed.',
    )
    protein = target_names[:-nlig]
    additions = [
        key
        for key, element in zip(protein, elements(carrier)[:-nlig], strict=True)
        if key not in lookup and element != 'H'
    ]
    require(
        len(protein) == 2604 and additions == [(161, 'OXT')],
        'Unexpected protein reconstruction.',
    )
    outputs = [lookup.get(key, -1) for key in protein] + lig + [-1] * (nlig - len(lig))
    axis = mapping(len(source_names), outputs)
    forward = axis[AXES[0]]
    selected = prot + lig
    projected = [forward[i] for i in selected]
    require(
        min(projected) >= 0 and len(set(projected)) == len(selected),
        'Lost an observed atom.',
    )
    before, after = elements(source), elements(carrier)
    require(
        [before[i] for i in selected] == [after[i] for i in projected],
        'Observed elements changed.',
    )
    require(
        after[2604:] == elements(ligand) and after[:2604].count('H') == 1314,
        'Extra or missing H.',
    )
    err = float(np.max(abs(xyz(source)[selected] - xyz(carrier)[projected])))
    require(err < 1e-7, 'Crystal geometry changed.')
    require(
        np.max(abs(xyz(ligand) - xyz(carrier)[-nlig:])) < 5.52e-5,
        'Ligand pose changed.',
    )
    old = set(selected)
    new = set(projected)
    observed = {
        tuple(sorted((forward[a], forward[b])))
        for a, b in edges(source)
        if a in old and b in old
    }
    require(
        not any((a in old) != (b in old) for a, b in edges(source)),
        'Truncated a covalent bond.',
    )
    graph = edges(carrier)
    require(observed == {e for e in graph if set(e) <= new}, 'Changed observed graph.')
    require(
        {(a - 2604, b - 2604) for a, b in graph if b >= 2604} == edges(ligand),
        'Ligand graph changed.',
    )
    for j, expected in [
        (0, {'H', 'H2', 'H3'}),
        (30, {'HD1', 'HE2'}),
        (161, {'OXT', 'HZ1', 'HZ2', 'HZ3'}),
    ]:
        require(
            expected <= {name for group, name in protein if group == j},
            'Terminal or His31 chemistry changed.',
        )
    return dict(
        crystal_to_parent=axis,
        original_atom_ids=msm.get(source, element='atom', atom_id=True),
        protein_indices=prot,
        ligand_indices=lig,
        observed_bonds=len(observed),
        max_abs_observed_error_nm=err,
        introduced_atoms=outputs.count(-1),
    )


def native(folder, stem):
    files = [str(folder / (stem + ext)) for ext in ('.prmtop', '.inpcrd')]
    return msm.convert(files, to_form='molsysmt.MolSys')


def same_axis(left, right):
    require(
        keys(left) == keys(right)
        and elements(left) == elements(right)
        and edges(left) == edges(right)
        and np.array_equal(xyz(left), xyz(right))
        and list(msm.get(left, element='group', group_name=True))
        == list(msm.get(right, element='group', group_name=True)),
        'Export or H5MSM readback changed the prepared system.',
    )


def check_export(folder, typed):
    parts = ['standalone_protein', 'standalone_ligand']
    separate = [native(folder, stem) for stem in parts]
    merged = msm.merge(separate, keep_ids=True, return_report=True)
    built = native(folder, 'complex')
    same_axis(merged['molecular_system'], built)
    path = folder / 'carrier.h5msm'
    msm.h5msm.write(built, str(path))
    carrier = msm.h5msm.read(str(path))
    same_axis(carrier, built)
    n = len(keys(carrier))
    # This identity is only between the read-back AMBER particle axis and H5MSM.
    axis = mapping(n, list(range(n)))
    parent = MM.import_amber_model(
        carrier, folder / 'complex.prmtop', axis, structure_indices=[0]
    )
    effective = parent['report']['effective']
    selections = []
    reports = {}
    for i, (stem, occ) in enumerate(
        zip(parts, merged['report']['occurrences'], strict=True)
    ):
        require(occ['input_index'] == i, 'Occurrence order changed.')
        source, indices = zip(*occ['atom_correspondence'], strict=True)
        require(
            list(source) == list(range(len(names(separate[i])))), 'Invalid local order.'
        )
        idx = list(indices)
        selections.append(idx)
        standalone = MM.import_amber_model(
            carrier, folder / (stem + '.prmtop'), mapping(n, idx), structure_indices=[0]
        )
        reports[stem] = standalone['report']
        for field in ('gb_charge_e', 'gb_radius_nm', 'gb_screen'):
            np.testing.assert_array_equal(
                np.asarray(effective[field])[idx], reports[stem]['effective'][field]
            )
    q = effective['gb_charge_e']
    require(abs(sum(q) - 9) < 3e-6, 'Unexpected parent charge.')
    np.testing.assert_allclose(
        np.asarray(q)[selections[1]], typed['partial_charge_e'], rtol=0, atol=1e-8
    )
    derived = MM.derive_amber_partner_models(
        carrier, parent, *selections, output_directory=folder / 'derived'
    )
    models = {'complex': parent}
    for role, model, indices, check in zip(
        ('receptor', 'ligand'),
        derived['models'],
        selections,
        derived['report']['inheritance'],
        strict=True,
    ):
        require(
            check['inherited']
            and not check['differences']
            and list(model['atom_map'][AXES[1]]) == indices,
            'Partner inheritance or mapped axis failed.',
        )
        models[role] = model
    return (
        carrier,
        models,
        dict(
            merge=merged['report'],
            derivation=derived['report'],
            standalone=reports,
            imports={role: model['report'] for role, model in models.items()},
        ),
    )


def producer_files():
    root = Path(os.environ['AMBERHOME']).resolve()
    require(not os.environ.get('TLEAP_BIN'), 'Use the declared AmberTools prefix.')
    for program in ('antechamber', 'parmchk2', 'tleap', 'sqm'):
        require(
            Path(shutil.which(program)).resolve() == (root / 'bin' / program).resolve(),
            'Mixed AMBER prefixes.',
        )
    files = [
        'bin/teLeap',
        'bin/tleap',
        'bin/sqm',
        'dat/leap/cmd/leaprc.protein.ff14SB',
        'dat/leap/cmd/leaprc.gaff2',
        'dat/leap/parm/parm10.dat',
        'dat/leap/parm/frcmod.ff14SB',
        'dat/leap/parm/gaff2.dat',
        'dat/leap/lib/amino12.lib',
        'dat/leap/lib/aminoct12.lib',
        'dat/leap/lib/aminont12.lib',
    ]
    files += [
        'bin/wrapped_progs/' + name
        for name in ('antechamber', 'parmchk2', 'atomtype', 'bondtype', 'am1bcc')
    ]
    return {name: digest(root / name) for name in files}


def prepare(crystals, folder, pdb):
    from bindingmt.free_energy import validate_mm_gbsa_preparation

    folder.mkdir(parents=True)
    ccd = TEMPLATES[pdb][0]
    ref = next(r for r in json.loads(REFERENCES.read_text()) if r['pdb'] == pdb)
    path = crystals / (pdb + '.cif')
    require(digest(path) == ref['mmcif_sha256'], 'Wrong crystal digest.')
    source = msm.convert(str(path), to_form='molsysmt.MolSys')
    protein = msm.extract(source, selection=PROTEIN)
    ids, groups = msm.get(protein, element='group', group_id=True, group_name=True)
    sequence = ''.join(f'{i}:{name}\n' for i, name in zip(ids, groups, strict=True))
    require(
        sha256(sequence.encode()).hexdigest() == ref['ordered_group_id_and_name_sha256']
        and groups[30] == 'HIS'
        and len(groups) == 162,
        'Unexpected construct.',
    )
    ligand, hydrogenation = fixed_ligand(
        msm.extract(source, selection=f'group_name=="{ccd}"'), pdb
    )
    typed = charge(ligand, ccd, folder)
    export(protein, folder)
    contacts = [
        line
        for line in (folder / 'standalone_protein.leap.log').read_text().splitlines()
        if 'Close contact of' in line
    ]
    carrier, models, reports = check_export(folder, typed)
    source_map = check_source(source, carrier, ref, ligand, typed)
    declaration = dict(
        original=ref,
        scope='Unrelaxed observed-chain preparation control only',
        retained='Protein 1-162 and ligand 400. Omit waters, CL and HED.',
        terminal_model='No ASN163 or LEU164. NMET1 and CLYS162, charged.',
        protonation='HIP31, standard ff14SB ASP/GLU, ARG/LYS. Neutral ligand.',
        ligand=hydrogenation,
        correspondence=source_map,
    )
    protocol = dict(
        amber_files_sha256=producer_files(),
        charge=typed,
        close_contacts=contacts,
        inputs={p.name: digest(p) for p in sorted(folder.iterdir()) if p.is_file()},
    )
    refs = {
        'chemical_state': save(folder / 'chemistry.json', declaration),
        'parameterization': save(folder / 'producer.json', protocol),
        'model': save(folder / 'models.json', reports),
    }
    topologies = {
        role: Path(model['source_filename']) for role, model in models.items()
    }
    h5 = folder / 'carrier.h5msm'
    files = dict(carrier=h5, **topologies)
    manifest = dict(
        format='bindingmt.mm_gbsa_preparation',
        format_version='0.1',
        endpoint_profile='bindingmt.mm_gbsa.obc2_ace@1',
        model_format='amber_prmtop',
        chemical_state_index=0,
        input_sha256={key: digest(path) for key, path in files.items()},
        atom_maps={role: model['atom_map'] for role, model in models.items()},
        evidence_refs=refs,
    )
    save(folder / 'preparation.json', manifest)
    admission = validate_mm_gbsa_preparation(
        h5,
        topologies=topologies,
        preparation=json.loads((folder / 'preparation.json').read_text()),
        structure_indices=[0],
        experimental=True,
    )
    print(
        pdb,
        admission['preparation_sha256'],
        len(contacts),
        source_map['max_abs_observed_error_nm'],
        flush=True,
    )


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('crystals', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    args.output.mkdir()
    for entry in TEMPLATES:
        prepare(args.crystals.resolve(), args.output.resolve() / entry, entry)
