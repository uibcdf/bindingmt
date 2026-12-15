"""Check a bounded hydrogen-only preparation on one verified dry parent."""

import argparse
import json
from hashlib import sha256
from pathlib import Path

import molsysmt as msm
import numpy as np

from bindingmt.free_energy import validate_mm_gbsa_preparation

PUW = msm.pyunitwizard
MM = msm.molecular_mechanics


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def encode(value):
    if PUW.is_quantity(value):
        return dict(value=PUW.get_value(value), unit=str(PUW.get_unit(value)))
    if isinstance(value, (np.ndarray, np.generic)):
        return value.tolist()
    raise TypeError(type(value))


def xyz(system):
    return PUW.get_value(
        msm.get(system, element='atom', coordinates=True), to_unit='nm'
    )[0]


def scan(system, protein_groups):
    # Include contacts within the modeled end, even between side chain and backbone.
    terminal = (
        'group_index in [162,163]' if protein_groups == 164 else 'group_index==161'
    )
    results = {}
    for label, a, b in [
        ('end', terminal, 'all'),
        (
            'interface',
            f'group_index<{protein_groups}',
            f'group_index=={protein_groups}',
        ),
    ]:
        check = msm.structure.get_steric_overlaps(
            system,
            a,
            b,
            include_hydrogens=True,
            exclude_bonded_within=3,
            overlap_threshold='0.04 nm',
            max_witnesses=20,
        )
        require(
            check['status'] == 'evaluated' and check['n_pairs_unassessed'] == 0,
            'Incomplete steric assessment.',
        )
        results[label] = check
    return results


def run(folder, output):
    manifest = json.loads((folder / 'preparation.json').read_text())
    for ref in manifest['evidence_refs'].values():
        require(
            digest(folder / ref['id']) == ref['sha256'], 'Evidence digest mismatch.'
        )
    paths = dict(
        complex=folder / 'complex.prmtop',
        receptor=folder / 'derived/partner_1.prmtop',
        ligand=folder / 'derived/partner_2.prmtop',
    )
    parent = folder / 'carrier.h5msm'
    options = dict(topologies=paths, structure_indices=[0], experimental=True)
    admission = validate_mm_gbsa_preparation(parent, preparation=manifest, **options)
    source = msm.h5msm.read(str(parent))
    n_atoms, n_groups = msm.get(source, n_atoms=True, n_groups=True)
    require(n_groups in (163, 165), 'Unexpected protein length.')
    initial = xyz(source).copy()
    ids, names = msm.get(source, element='atom', atom_id=True, atom_name=True)
    axes = admission['carrier_atom_indices']
    require(
        axes['complex'] == list(range(n_atoms)),
        'Expected a verified identity on the complex particle axis.',
    )
    # Bind the native labels in a separate identity stage. Keep all imported stages.
    labels = dict(
        schema='molsysmt.atom_map@1',
        n_source_atoms=n_atoms,
        n_output_atoms=n_atoms,
        source_atom_ids=ids,
        source_atom_names=names,
        source_to_output_atom_indices=axes['complex'],
        output_to_source_atom_indices=axes['complex'],
    )
    labeled = msm.element.atom.compose_atom_maps(
        [labels, manifest['atom_maps']['complex']]
    )
    model = MM.import_amber_model(
        source, paths['complex'], labeled, structure_indices=[0]
    )
    expected = json.loads((folder / 'models.json').read_text())['imports']
    require(model['report'] == expected['complex'], 'Parent does not reproduce.')
    for role in ('receptor', 'ligand'):
        axis = msm.element.atom.compose_atom_maps(
            [manifest['atom_maps']['complex'], manifest['atom_maps'][role]]
        )
        partner = MM.import_amber_model(
            source, paths[role], axis, structure_indices=[0]
        )
        require(
            partner['report'] == expected[role]
            and MM.compare_amber_parameter_inheritance(model, partner)['inherited'],
            'Partner does not reproduce.',
        )

    prepared = dict(
        model,
        coordinates=msm.get(source, element='atom', coordinates=True),
        report=dict(model['report'], atom_map=model['atom_map']),
    )
    result = MM.potential_energy_minimization(
        source,
        prepared_model=prepared,
        platform='CPU',
        platform_properties={'Threads': '1'},
        method='L-BFGS',
        force_tolerance='10 kJ/(mol*nm)',
        mobile_selection='atom_type=="H"',
        return_report=True,
        max_iterations=120,
    )
    final, report = result['molecular_system'], result['report']
    hydrogen = msm.select(source, selection='atom_type=="H"')
    fixed = msm.select(source, selection='atom_type!="H"')
    require(
        np.array_equal(initial, xyz(source))
        and np.array_equal(report['mobile_atom_indices'], hydrogen)
        and np.array_equal(report['fixed_particle_indices'], fixed)
        and np.array_equal(initial[fixed], xyz(final)[fixed]),
        'Hydrogen-only permission violated.',
    )
    require(
        digest(parent) == manifest['input_sha256']['carrier'], 'Parent file changed.'
    )
    output.mkdir(parents=True)
    path = output / 'hydrogens.h5msm'
    msm.h5msm.write(final, str(path))
    reopened = msm.h5msm.read(str(path))
    require(np.array_equal(xyz(final), xyz(reopened)), 'Readback changed coordinates.')
    replay = MM.import_amber_model(
        reopened, paths['complex'], labeled, structure_indices=[0]
    )
    require(replay['report'] == expected['complex'], 'Readback changed the model.')
    manifest['input_sha256']['carrier'] = digest(path)
    verified = validate_mm_gbsa_preparation(path, preparation=manifest, **options)
    require(verified['carrier_atom_indices'] == axes, 'Readback changed the axes.')
    before, after = [scan(system, n_groups - 1) for system in (source, reopened)]
    receipt = dict(
        source_preparation_sha256=admission['preparation_sha256'],
        source_file_sha256=digest(folder / 'preparation.json'),
        carrier_sha256=digest(path),
        structure_index=0,
        chemical_state_index=0,
        n_fixed=len(fixed),
        n_mobile=len(hydrogen),
        report=report,
        before=before,
        after=after,
    )
    with (output / 'relaxation.json').open('x') as stream:
        json.dump(receipt, stream, default=encode, allow_nan=False, indent=2)
        stream.write('\n')
    print(
        folder.name,
        n_groups - 1,
        len(fixed),
        len(hydrogen),
        report['iterations'],
        report['converged'],
        report['force_rms'],
        [(k, before[k]['n_overlaps'], after[k]['n_overlaps']) for k in before],
    )


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('parent', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    run(args.parent.resolve(), args.output.resolve())
