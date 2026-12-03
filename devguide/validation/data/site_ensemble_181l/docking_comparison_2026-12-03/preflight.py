"""Admit the registered 181L comparison inputs without running Vina."""

import argparse
import json
import sys
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import molsysmt as msm
import numpy as np
import pyunitwizard as puw
from vina import Vina

import bindingmt as bmt
from bmt_test_support.qualify_chemical_templates import (
    load_181l_benzene,
)
from bmt_test_support.qualify_named_types import CHARGE, HYDROGEN, TYPING

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'docking_pair_2026-12-03'))
from run_pair import (  # noqa: E402
    coordinates,
    digest,
    prepare_ligand_and_box,
    prepare_occurrence,
    write,
)

SPEC = json.loads((HERE / 'prescription.json').read_bytes())


def prepare_p_xylene(archive_path, scratch):
    declaration = SPEC['ligands']['p-xylene']
    assert digest(archive_path) == declaration['archive_sha256']
    with ZipFile(archive_path) as archive:
        payload = archive.read(declaration['member'])
    assert sha256(payload).hexdigest() == declaration['source_sha256']
    crystal = scratch / '187L.cif'
    crystal.write_bytes(payload)
    source = msm.convert(crystal, to_form='molsysmt.MolSys')
    indices = msm.select(source, selection="group_name=='PXY'")
    observed = msm.extract(source, selection=indices)
    names, elements = msm.get(observed, element='atom', atom_name=True, atom_type=True)
    assert list(names) == declaration['source_atom_names']
    assert set(elements) == {'C'} and msm.get(observed, n_structures=True) == 1

    smiles = 'smiles:' + declaration['template_smiles']
    rdkit_mol = msm.convert(smiles, to_form='rdkit.Mol')
    template = msm.convert(rdkit_mol, to_form='molsysmt.MolSys')
    source_to_template = np.asarray(declaration['template_indices_in_source_order'])
    assert sorted(source_to_template) == list(range(len(indices)))
    source_edges = msm.get(observed, element='bond', bonded_atom_pairs=True)
    template_edges = msm.get(template, element='bond', bonded_atom_pairs=True)
    assert {tuple(sorted(source_to_template[pair])) for pair in source_edges} == {
        tuple(sorted(pair)) for pair in template_edges
    }
    ordered_template = msm.permute_atoms(template, source_to_template)
    topology, geometry = msm.convert(
        observed, to_form=['molsysmt.Topology', 'molsysmt.Structures']
    )
    chemistry = msm.convert(ordered_template, to_form='molsysmt.ChemicalStates')
    applied = msm.convert([topology, geometry, chemistry], to_form='molsysmt.MolSys')
    assert msm.get(applied, element='atom', atom_name=True) == list(names)
    np.testing.assert_array_equal(coordinates(applied), coordinates(observed))
    prepared = bmt.prepare_ligand(
        applied,
        selection='all',
        state_id=declaration['state_id'],
        hydrogen_options={**HYDROGEN, 'attribute_policy': 'intersection'},
        charge_options=CHARGE,
        typing_options=TYPING,
        active_torsion_bonds=[],
    )
    return observed, prepared, [int(index) for index in indices]


def ligand_admission(observed, prepared, source_indices, name):
    declaration = SPEC['ligands'][name]
    molecular_system = prepared.to_molecular_system()
    assert prepared.n_atoms == declaration['heavy_atom_count']
    order = list(range(prepared.n_atoms))
    assert prepared.metadata['retained_atom_indices'] == order
    assert list(prepared.pdbqt_atom_indices) == order
    assert prepared.state_id == declaration['state_id']
    np.testing.assert_array_equal(coordinates(molecular_system), coordinates(observed))
    formal_charges = msm.get(molecular_system, element='atom', formal_charge=True)
    assert all(charge == 0 for charge in formal_charges)
    assert sum(formal_charges) == declaration['formal_charge_e']
    charge = bmt.audit_preparation_charges(prepared)
    assert charge['assessment'] == 'consistent' and abs(charge['total_charge']) < 1e-8
    pdbqt = prepared.to_pdbqt()
    Vina(cpu=1, verbosity=0).set_ligand_from_string(pdbqt)
    pdbqt_sha256 = sha256(pdbqt.encode('utf-8')).hexdigest()
    return {
        'state_id': prepared.state_id,
        'source_atom_indices': source_indices,
        'written_atom_indices': order,
        'atoms': prepared.n_atoms,
        'partial_charge_total_e': charge['total_charge'],
        'pdbqt_sha256': pdbqt_sha256,
        'vina_parser_admitted': True,
    }


def validate_jobs():
    ensemble = SPEC['ensemble']
    occupations = ensemble['occurrence_ids']
    reference = ensemble['reference_occurrence_id']
    jobs = SPEC['jobs_in_execution_order']
    keys = {(job['ligand'], job['occurrence_id'], job['seed']) for job in jobs}
    assert len(jobs) == len(keys) == len({job['id'] for job in jobs}) == 28
    assert len(occupations) == len(set(occupations)) == 4 and reference in occupations
    assert len({job['seed'] for job in jobs}) == 8 and all(
        job['seed'] != 42 for job in jobs
    )
    for ligand in SPEC['ligands']:
        for block in SPEC['paired_blocks']:
            subset = [
                j for j in jobs if j['ligand'] == ligand and j['block'] == block['id']
            ]
            ensemble_keys = {
                (j['occurrence_id'], j['seed'])
                for j in subset
                if 'ensemble' in j['arms']
            }
            baseline_keys = {
                (j['occurrence_id'], j['seed'])
                for j in subset
                if 'reference_only' in j['arms']
            }
            assert len(subset) == 7
            assert ensemble_keys == {
                (occ, block['ensemble_seed']) for occ in occupations
            }
            assert baseline_keys == {
                (reference, seed) for seed in block['reference_only_seeds']
            }
            assert ensemble_keys & baseline_keys == {
                (reference, block['ensemble_seed'])
            }
    return {
        'distinct_native_jobs': len(jobs),
        'ensemble_entries': sum('ensemble' in job['arms'] for job in jobs),
        'reference_only_entries': sum('reference_only' in job['arms'] for job in jobs),
        'shared_entries': sum(len(job['arms']) == 2 for job in jobs),
    }


def preflight(ensemble_zip, crystals_zip, target):
    counts = validate_jobs()
    ensemble_spec = SPEC['ensemble']
    assert digest(ensemble_zip) == ensemble_spec['zip_sha256']
    assert version('vina') == SPEC['engine']['version']
    with TemporaryDirectory(prefix='bmt-181l-admission-') as temporary:
        scratch = Path(temporary)
        with ZipFile(ensemble_zip) as archive:
            archive.extractall(scratch)
        manifest = scratch / '181l-site-ensemble-0.1/ensemble.json'
        archive = bmt.read_site_ensemble(
            manifest,
            manifest_sha256=ensemble_spec['manifest_sha256'],
            experimental=True,
        )
        assert (
            archive['reference_occurrence_id']
            == ensemble_spec['reference_occurrence_id']
        )
        assert set(archive['occurrences']) == set(ensemble_spec['occurrence_ids'])

        observed, benzene, box = prepare_ligand_and_box()
        benzene_indices = [int(index) for index in load_181l_benzene()[2]]
        benzene_record = ligand_admission(observed, benzene, benzene_indices, 'benzene')
        context = benzene.to_molecular_system()
        correspondences = msm.chemical_states.get_atom_correspondences(
            context, selection='all', reference_molecular_system=context
        )
        benzene_record['declared_heavy_atom_correspondences'] = len(
            correspondences['atom_correspondences']
        )
        assert benzene_record['declared_heavy_atom_correspondences'] == 12

        xylene_source, xylene, xylene_indices = prepare_p_xylene(crystals_zip, scratch)
        xylene_record = ligand_admission(
            xylene_source, xylene, xylene_indices, 'p-xylene'
        )
        receptor_admission = {}
        for member in archive['members']:
            identity = member['id']
            prepared, receptor_admission[identity] = prepare_occurrence(
                manifest.parent / member['directory'],
                archive['occurrences'][identity],
                box,
            )
            pdbqt = scratch / f'{member["directory"]}.pdbqt'
            pdbqt.write_text(prepared.to_pdbqt(), encoding='utf-8')
            Vina(cpu=1, verbosity=0).set_receptor(str(pdbqt))
            receptor_admission[identity].update(
                vina_parser_admitted=True, pdbqt_sha256=digest(pdbqt)
            )
        for attr, key in (
            ('center', 'effective_center_angstrom'),
            ('lengths', 'effective_lengths_angstrom'),
        ):
            np.testing.assert_allclose(
                puw.get_value(getattr(box, attr), to_unit='angstrom'),
                SPEC['box'][key],
                atol=1e-10,
                rtol=0,
            )
    write(
        target,
        {
            'owner_issue': SPEC['owner_issue'],
            'prescription_sha256': digest(HERE / 'prescription.json'),
            'software': {
                'bindingmt': bmt.__version__,
                'molsysmt': msm.__version__,
                'rdkit': version('rdkit'),
                'vina': version('vina'),
            },
            'job_matrix': counts,
            'ligands': {'benzene': benzene_record, 'p-xylene': xylene_record},
            'occurrence_admission': receptor_admission,
            'common_box': box.to_dict(),
            'native_searches_launched': 0,
        },
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('ensemble_zip', type=Path)
    parser.add_argument('crystals_zip', type=Path)
    parser.add_argument('receipt', type=Path)
    args = parser.parse_args()
    preflight(args.ensemble_zip, args.crystals_zip, args.receipt)


if __name__ == '__main__':
    main()
