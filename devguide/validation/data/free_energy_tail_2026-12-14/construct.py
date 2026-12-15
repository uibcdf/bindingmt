"""Build the full deposited sequences as a paired sensitivity control."""

import argparse
import importlib.util
import json
import os
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory

import molsysmt as msm
import numpy as np

from bindingmt.free_energy import validate_mm_gbsa_preparation

HERE = Path(__file__).resolve().parent
REGISTRY = HERE.parent / 'free_energy_lysozyme_2026-12-02' / 'crystals.json'
OBSERVED = HERE.parent / 'free_energy_parents_2026-12-14' / 'prepare.py'
PARENTS_SHA = '97a52eddaeec8c51d4018bb02503f4a27a770dc14116e017279a5a075dbae425'
PUW = msm.pyunitwizard


def recipe(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


base = recipe('observed', OBSERVED)
checks = recipe('hydrogens', HERE / 'hydrogens.py')
require = base.require


def read_crystal(crystals, pdb):
    ref = next(r for r in json.loads(REGISTRY.read_text()) if r['pdb'] == pdb)
    path = crystals / (pdb + '.cif')
    require(base.digest(path) == ref['mmcif_sha256'], 'Unexpected crystal digest.')
    raw = msm.convert(str(path), to_form='molsysmt.MolSys')
    return raw, msm.extract(raw, selection=base.PROTEIN), path, ref


def screen(carrier, hydrogens=False):
    check = msm.structure.get_steric_overlaps(
        carrier,
        'group_index in [162,163]',
        'all',
        exclude_bonded_within=3,
        include_hydrogens=hydrogens,
        overlap_threshold='0.04 nm',
    )
    require(
        check['status'] == 'evaluated' and check['n_pairs_unassessed'] == 0,
        'Partial steric coverage.',
    )
    return {
        key: check[key]
        for key in (
            'n_overlaps',
            'n_pairs_evaluated',
            'n_pairs_excluded',
            'max_overlap_nm',
            'witnesses',
            'witnesses_truncated',
        )
    }


def reconstruct(path, protein, donors):
    deposited = msm.convert(str(path), to_form='mmcif.PdbxContainers.DataContainer')
    missing = msm.build.get_missing_residues(deposited)
    require(missing == {(0, 162): ['ASN', 'LEU']}, 'Unexpected missing residues.')
    transfers = {}
    for pdb, (donor, ref) in donors.items():
        candidate = msm.build.get_missing_residue_coordinates_from_template(
            protein,
            missing,
            donor,
            flank_size=2,
            template_source=ref,
            max_alignments=1024,
        )
        report = candidate['report']
        require(
            report['alignment_region']['status'] == 'agreed'
            and report['status'] == 'incomplete_template',
            'Review the template inventory.',
        )
        transfers[pdb] = report
    proposal = msm.build.model_terminal_segment(
        protein,
        missing,
        max_attempts=1,
        anchor_source=dict(entry=path.stem, observed=True),
        clash_distance='0.18 nm',
    )
    require(
        proposal['report']['status'] == 'passes_geometry_screen',
        'Initial junction failed.',
    )
    added = msm.build.add_missing_residues(
        protein, missing, proposal['residue_coordinates'], return_report=True
    )
    initial = added['molecular_system']
    require(msm.get(initial, n_atoms=True) == 1306, 'Unexpected heavy atom inventory.')
    search = msm.build.sample_side_chain_rotamers(
        initial,
        group_indices=[163],
        move_existing=True,
        max_attempts=32,
        max_candidates=12,
        include_hydrogens=False,
        overlap_threshold='0.04 nm',
    )
    choices = search['report']
    require(
        choices['search_complete']
        and choices['attempts'] == len(choices['candidates']) == 8,
        'Incomplete Leu164 rotamer inventory.',
    )
    records = dict(
        templates=transfers,
        model=proposal['report'],
        insertion=added['report'],
        initial=screen(initial),
        rotamers=choices,
    )
    survivors = {}
    for row, option in zip(
        choices['candidates'], search['molecular_systems'], strict=True
    ):
        if row['contacts']['n_overlaps'] or screen(option)['n_overlaps']:
            continue
        (rotamer,) = row['rotamers']
        changed = np.flatnonzero(np.any(base.xyz(initial) != base.xyz(option), axis=1))
        require(
            row['chirality_preserved']
            and row['bond_lengths_preserved']
            and np.array_equal(changed, row['changed_atom_indices'])
            and {base.keys(option)[i] for i in changed}
            == {(163, n) for n in ['CG', 'CD1', 'CD2']},
            'Change outside the three modeled Leu164 atoms.',
        )
        survivors[rotamer['rotamer']] = option
    return records, survivors


def amber_trial(protein, parent, folder):
    # Reuse the exact SDF-based charge product without reassigning charges.
    for name in ('ligand.mol2', 'ligand.frcmod'):
        shutil.copyfile(parent / name, folder / name)
    base.export(protein, folder)
    joint = base.native(folder, 'complex')
    return screen(joint, True)


def verify_axes(raw, selected, carrier, chemistry, record, typed):
    src = chemistry['correspondence']
    labels = base.keys(selected)
    by_label = {name: i for i, name in enumerate(labels)}
    require(len(by_label) == len(labels), 'Ambiguous protein atom labels.')
    particle = base.keys(carrier)
    n = len(particle)
    nprotein = n - len(typed['gaff2'])
    require(
        nprotein == 2637 and base.names(carrier)[nprotein:] == typed['particle_names'],
        'Unexpected particle order.',
    )
    heavy = [by_label.get(key, -1) for key in particle[:nprotein]]
    require(
        sorted(i for i in heavy if i != -1) == list(range(1306)), 'Heavy atom loss.'
    )
    elements = base.elements(selected)
    require(
        [elements[i] if i != -1 else 'H' for i in heavy]
        == base.elements(carrier)[:nprotein],
        'Prepared protein element mismatch.',
    )
    # Map the observed heavy protein through insertion and export. Add the
    # ligand occurrence only after checking its separate declared axis.
    projection = base.mapping(len(base.names(raw)), src['protein_indices'])
    export = base.mapping(len(labels), heavy)
    built = msm.element.atom.compose_atom_maps(
        [projection, record['insertion']['atom_map'], export]
    )
    lig = src['ligand_indices']
    reverse = (
        built[base.AXES[1]].tolist() + lig + [-1] * (len(typed['gaff2']) - len(lig))
    )
    mapped = base.mapping(len(base.names(raw)), reverse)
    retained = src['protein_indices'] + lig
    forward = mapped[base.AXES[0]]
    final = [forward[i] for i in retained]
    require(
        min(final) >= 0 and len(set(final)) == len(retained),
        'Incomplete crystal mapping.',
    )
    change = float(np.max(np.abs(base.xyz(raw)[retained] - base.xyz(carrier)[final])))
    require(change < 1e-7, 'Observed atoms moved.')
    target = export[base.AXES[0]]
    rounding = float(np.max(abs(base.xyz(selected) - base.xyz(carrier)[target])))
    require(rounding < 5.01e-5, 'Modeled coordinates moved during PDB export.')
    graph = base.edges(carrier)
    expected = {tuple(sorted((target[i], target[j]))) for i, j in base.edges(selected)}
    subset = set(target)
    require(
        expected == {e for e in graph if set(e) <= subset},
        'Protein heavy bonds changed.',
    )
    require(
        (161, 'OXT') not in particle
        and (163, 'OXT') in particle
        and {(30, 'HD1'), (30, 'HE2'), (161, 'HZ1'), (161, 'HZ2'), (161, 'HZ3')}
        <= set(particle),
        'Unexpected terminal or protonation state.',
    )
    return dict(
        crystal_to_parent=mapped,
        heavy_to_protein=export,
        max_abs_observed_error_nm=change,
        max_abs_export_error_nm=rounding,
    )


def prepare(entry, out):
    raw, protein, record, parent, chemistry, producer = entry
    carrier, models, reports = base.check_export(out, producer['charge'])
    require(screen(carrier)['n_overlaps'] == 0, 'Heavy overlap after LEaP.')
    original = msm.h5msm.read(str(parent / 'carrier.h5msm'))
    old_report = json.loads((parent / 'models.json').read_text())['imports']['ligand']
    require(
        old_report['system_sha256'] == reports['imports']['ligand']['system_sha256'],
        'Ligand model changed.',
    )
    size = old_report['effective']['n_particles']
    np.testing.assert_array_equal(base.xyz(original)[-size:], base.xyz(carrier)[-size:])
    correspondence = verify_axes(
        raw, protein, carrier, chemistry, record, producer['charge']
    )
    details = dict(
        original=chemistry['original'],
        model='Met1 to Leu164, charged termini, HIP31',
        modeled_groups=['ASN163', 'LEU164'],
        observed_manifest_sha256=base.digest(parent / 'preparation.json'),
        correspondence=correspondence,
        reconstruction=record,
    )
    # Retain quantities with their units in provider reports.
    data = json.loads(json.dumps(details, default=checks.encode, allow_nan=False))
    protocol = dict(
        source_producer_sha256=base.digest(parent / 'producer.json'),
        charge=producer['charge'],
        inputs={p.name: base.digest(p) for p in sorted(out.iterdir()) if p.is_file()},
    )
    refs = {
        'chemical_state': base.save(out / 'chemistry.json', data),
        'parameterization': base.save(out / 'producer.json', protocol),
        'model': base.save(out / 'models.json', reports),
    }
    files = {role: Path(model['source_filename']) for role, model in models.items()}
    h5 = out / 'carrier.h5msm'
    manifest = json.loads((parent / 'preparation.json').read_text())
    manifest.update(
        input_sha256={k: base.digest(v) for k, v in dict(carrier=h5, **files).items()},
        atom_maps={role: model['atom_map'] for role, model in models.items()},
        evidence_refs=refs,
    )
    base.save(out / 'preparation.json', manifest)
    admitted = validate_mm_gbsa_preparation(
        h5,
        topologies=files,
        preparation=json.loads((out / 'preparation.json').read_text()),
        structure_indices=[0],
        experimental=True,
    )
    print(
        parent.name,
        len(base.names(carrier)),
        admitted['preparation_sha256'],
        flush=True,
    )


def run(crystals, observed, output):
    prefix = Path(os.environ['AMBERHOME']).resolve()
    executable = shutil.which(os.environ.get('TLEAP_BIN', 'tleap'))
    require(
        executable is not None
        and Path(executable).resolve() == (prefix / 'bin/tleap').resolve(),
        'Use the verified LEaP prefix.',
    )
    require(
        base.digest(observed / 'SHA256SUMS') == PARENTS_SHA, 'Wrong control receipt.'
    )
    for row in (observed / 'SHA256SUMS').read_text().splitlines():
        sha, name = row.split('  ', 1)
        require(base.digest(observed / name) == sha, 'Changed input ' + name)
    output.mkdir()
    donors = {}
    for pdb in ('4W52', '4W53', '4W54'):
        _, donor, _, ref = read_crystal(crystals, pdb)
        donors[pdb] = (donor, ref)
    candidates = {}
    inputs = {}
    for pdb in ('181L', '187L'):
        raw, protein, path, ref = read_crystal(crystals, pdb)
        parent = observed / pdb
        chemistry = json.loads((parent / 'chemistry.json').read_text())
        producer = json.loads((parent / 'producer.json').read_text())
        require(chemistry['original'] == ref, 'Unmatched source.')
        for name, sha in producer['amber_files_sha256'].items():
            if name in ('bin/teLeap', 'bin/tleap') or name.startswith('dat/leap/'):
                require(
                    base.digest(Path(os.environ['AMBERHOME']) / name) == sha,
                    'Changed LEaP inputs.',
                )
        records, choices = reconstruct(path, protein, donors)
        inputs[pdb] = (raw, records, parent, chemistry, producer)
        candidates[pdb] = choices
        print(pdb, 'heavy survivors', list(choices), flush=True)

    # Compare the same side chain placements on both crystals, with H present.
    common = sorted(set.intersection(*(set(c) for c in candidates.values())))
    require(common, 'No common heavy-atom candidate.')
    with TemporaryDirectory(dir=output) as directory:
        trials = {}
        for label in common:
            trials[label] = {}
            for pdb, choices in candidates.items():
                folder = Path(directory) / label / pdb
                folder.mkdir(parents=True)
                trials[label][pdb] = amber_trial(choices[label], observed / pdb, folder)

        def rank(label):
            cases = trials[label].values()
            return sum(c['n_overlaps'] for c in cases), max(
                c['max_overlap_nm'] for c in cases
            )

        winner = min(common, key=rank)
        require(
            sum(rank(label) == rank(winner) for label in common) == 1,
            'Tied rotamers require review.',
        )
        print(winner, rank(winner), flush=True)
        for pdb, (raw, record, parent, chemistry, producer) in inputs.items():
            record.update(selected_rotamer=winner, common_trials=trials)
            out = output / pdb
            out.mkdir()
            for path in (Path(directory) / winner / pdb).iterdir():
                if path.name not in ('ligand.mol2', 'ligand.frcmod'):
                    path.rename(out / path.name)
            prepare(
                (raw, candidates[pdb][winner], record, parent, chemistry, producer), out
            )


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('crystals', 'observed', 'output'):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    run(args.crystals.resolve(), args.observed.resolve(), args.output.resolve())
