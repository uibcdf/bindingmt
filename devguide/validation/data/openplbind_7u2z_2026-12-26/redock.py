"""Reopen the 7U2Z registration, run its single search or evaluate a saved result."""

import argparse
import json
from base64 import b64decode
from hashlib import file_digest
from pathlib import Path

import molsysmt as msm
import numpy as np

import bindingmt as bmt

puw = msm.pyunitwizard
DATA = Path(__file__).resolve().parents[1]


def sha(path):
    with path.open('rb') as stream:
        return file_digest(stream, 'sha256').hexdigest()


def read(path, expected=None):
    if expected is not None and sha(path) != expected:
        raise ValueError(f'Unexpected input digest for {path.name}')
    return json.loads(path.read_bytes())


def save(path, value):
    with path.open('x') as stream:
        json.dump(value, stream, indent=2, allow_nan=False)
        stream.write('\n')


def registration(folder):
    source = read(DATA / 'openplbind_7u2z_preparation_2026-11-26.json')
    search = source['search']
    plan = read(folder / 'plan.json', search['plan_sha256'])
    assert plan == search['protocol_and_bounds'] and plan['attempts'] == 1
    resolved = read(folder / 'resolved-plan.json', search['resolved_plan_sha256'])
    assert resolved['plan_sha256'] == search['plan_sha256']
    assert resolved['reference_derived']
    prior = read(
        folder / 'prior-interruption.json',
        search['interrupted_outcome']['raw_receipt_sha256'],
    )
    assert (
        prior['resource_interruption'] == 'owned_group_RSS_limit'
        and prior['group_terminal']
    )
    for role in ('receptor', 'ligand'):
        original = source['preparation'][role]
        evidence = read(folder / f'{role}-receipt.json', original['raw_receipt_sha256'])
        assert evidence['pdbqt_sha256'] == plan[f'{role}_pdbqt_sha256']
        assert sha(folder / f'{role}.pdbqt') == evidence['pdbqt_sha256']
        assert evidence['charge_audit'] == 'consistent'
        assert (
            sha(folder / f'{role}-axis.json') == evidence['pdbqt_retained_axis_sha256']
        )
        assert (
            sha(folder / f'{role}-fixed-state.h5msm') == evidence['fixed_state_sha256']
        )
    reference = folder / 'ligand-fixed-state.h5msm'
    assert sha(reference) == plan['ligand_fixed_state_sha256']
    domain = bmt.BoxRegion.from_selection(
        str(reference),
        padding=puw.quantity(plan['box_padding_angstrom'], 'angstrom'),
        name='observed L7C plus padding',
    )
    protocol = bmt.VinaProtocol(**plan['protocol'])
    assert domain.to_dict() == resolved['box']
    assert protocol.to_dict() == resolved['protocol']
    assert max(resolved['box_size_angstrom']) < plan['maximum_box_dimension_angstrom']
    return plan, domain, protocol, source


def docking_problem(folder, domain, source):
    # Raw PDBQT paths carry no BindingMT state IDs. Bind the original
    # declarations to the rank history without regenerating either payload.
    metadata = {}
    for role, key in [
        ('receptor', 'receptor_state_id'),
        ('ligand', 'partner_state_id'),
    ]:
        prep = source['preparation'][role]
        declaration = read(
            folder / f'{role}-prepared-declaration.json', prep['declaration_sha256']
        )
        assert declaration['state_id'] == f'7U2Z-dry-{role}'
        metadata[key] = declaration['state_id']
    return bmt.DockingProblem(
        receptor=str(folder / 'receptor.pdbqt'),
        partner=str(folder / 'ligand.pdbqt'),
        search_domain=domain,
        metadata=metadata,
    )


def verify_result(folder, result, plan, domain, protocol):
    status = bmt.audit_result(result.to_dict())['status']
    assert status == ('consistent' if result.poses else 'incomplete')
    record = result.provenance
    assert record['backend'] == 'vina' and record['backend_version'] == '1.2.7'
    assert record['protocol'] == protocol.to_dict()
    assert record['search_domain'] == domain.to_dict()
    assert record['seed'] == plan['protocol']['seed']
    assert len(result.poses) <= plan['protocol']['n_poses']
    for partner, role in [('receptor', 'receptor'), ('partner', 'ligand')]:
        item = record['backend_artifacts'][partner]
        assert item['sha256'] == plan[f'{role}_pdbqt_sha256']
        assert (
            b64decode(item['content_base64'], validate=True)
            == (folder / f'{role}.pdbqt').read_bytes()
        )
    for rank, pose in enumerate(result.poses, start=1):
        assert (
            pose.rank == rank
            and pose.pose_id == f'pose_{rank}'
            and pose.partner_state_id == '7U2Z-dry-ligand'
            and pose.receptor_state_id == '7U2Z-dry-receptor'
            and pose.metadata['pose_atom_order'] == 'verified_pdbqt_order'
        )


def verify_engine(source):
    import vina
    from vina import _vina_wrapper

    engine = source['engine_runtime']
    extension = Path(_vina_wrapper.__file__).resolve()
    assert vina.__version__ == '1.2.7'
    assert sha(extension) == engine['vina_extension_sha256']
    libraries = Path('/proc/self/maps').read_text().splitlines()
    for name, expected in engine['mapped_boost_sha256'].items():
        paths = {Path(row.split()[-1]) for row in libraries if row.endswith('/' + name)}
        (library,) = paths
        assert sha(library) == expected
    return dict(
        vina=vina.__version__,
        vina_extension_sha256=sha(extension),
        mapped_boost_sha256=engine['mapped_boost_sha256'],
    )


def search(folder, output):
    plan, domain, protocol, source = registration(folder)
    runtime = verify_engine(source)
    control = evaluate(folder)
    problem = docking_problem(folder, domain, source)
    output.mkdir()
    save(output / 'reference.json', control)
    save(
        output / 'requested.json',
        dict(plan=plan, runtime=runtime, recipe=sha(Path(__file__))),
    )
    result = bmt.dock(problem, protocol=protocol)
    path = output / 'result.json'
    save(path, result.to_dict())
    registration(folder)
    restored = bmt.DockingResult.from_dict(read(path))
    assert restored.to_dict() == result.to_dict()
    verify_result(folder, restored, plan, domain, protocol)
    save(
        output / 'receipt.json',
        dict(
            result_sha256=sha(path),
            plan_sha256=sha(folder / 'plan.json'),
            resolved_plan_sha256=sha(folder / 'resolved-plan.json'),
            poses=len(restored.poses),
            searches=1,
            bindingmt=bmt.__version__,
            molsysmt=msm.__version__,
            runtime=runtime,
        ),
    )


def geometry(mol, receptor, ligand, source_axis, groups, cutoff):
    contacts = msm.structure.get_contacts(
        mol,
        selection=receptor,
        selection_2=ligand,
        structure_indices=[0],
        threshold=puw.quantity(cutoff, 'angstrom'),
        pbc=False,
        cell_list=False,
        use_gpu=False,
        parallel=False,
        num_threads=1,
        output_type='pairs',
        output_indices='atom',
    )
    pairs = {(source_axis[a], source_axis[b]) for a, b in contacts[0]}
    residues = {(int(groups[a]), int(groups[b])) for a, b in contacts[0]}
    screen = msm.structure.get_steric_overlaps(
        mol,
        selection=receptor,
        selection_2=ligand,
        structure_index=0,
        radius_definition='vdw',
        overlap_threshold=puw.quantity(0.04, 'nm'),
        include_hydrogens=False,
        exclude_bonded_within=0,
        pbc=False,
        max_witnesses=5,
    )
    assert screen['status'] == 'evaluated' and screen['n_pairs_evaluated'] == 69625
    assert screen['n_pairs_unassessed'] == screen['n_pairs_excluded'] == 0
    return pairs, residues, screen


def check_cip(mol, *, spatial):
    labels = msm.physchem.get_cip_stereochemistry(mol, from_coordinates=spatial)
    assert list(labels['atom_indices']) == list(range(25))
    assert list(labels['atom_stereochemistry']) == [None] * 15 + ['R'] + [None] * 9
    assert list(labels['bond_stereochemistry']) == [None] * 27


def comparison_ligand(folder, fixed, source, reference, baseline):
    """Qualify a detached comparison graph for MolSysMT issue 777."""
    original = read(DATA / 'openplbind_7u2z_chemical_preflight_2026-11-26.json')
    chem = original['chemistry']['ligand']
    path = folder / 'L7C.cif'
    assert sha(path) == chem['ccd_sha256']
    application = read(
        folder / 'ligand-application.json',
        source['fixed_state']['ligand']['report_sha256'],
    )
    assert application['status'] == 'applied'
    ccd = msm.physchem.get_chemical_template(
        'L7C',
        source=path.read_bytes(),
        method='ccd_canonical_descriptor',
        hydrogen_policy='stored_counts',
        descriptor_program='CACTVS',
    )
    template = ccd['template']
    mapped = msm.topology.get_atom_name_correspondence(
        template, reference_molecular_system=reference
    )
    np.testing.assert_array_equal(mapped, baseline)
    assert [[int(i), fixed['ligand_to_original_axis'][j]] for i, j in mapped] == chem[
        'correspondence_template_to_original'
    ]
    assessment = msm.physchem.assess_chemical_template(
        reference,
        template=template,
        atom_correspondence=mapped,
        template_provenance=ccd['template_provenance'],
    )
    assert assessment['status'] == 'compatible' and not assessment['issues']
    # The CCD template supplies one R and 24 nulls. Let the provider produce
    # explicit labels and validate both representations before matching.
    check_cip(template, spatial=False)
    check_cip(reference, spatial=False)
    check_cip(reference, spatial=True)
    copy = msm.convert(
        msm.convert(reference, to_form='rdkit.Mol'), to_form='molsysmt.MolSys'
    )
    check_cip(copy, spatial=False)
    check_cip(copy, spatial=True)
    np.testing.assert_array_equal(
        msm.topology.get_atom_name_correspondence(
            copy, reference_molecular_system=reference
        ),
        baseline,
    )
    for field in (
        'atom_type',
        'formal_charge',
        'atom_is_aromatic',
        'n_implicit_hydrogens',
        'n_explicit_hydrogens',
        'n_unpaired_electrons',
        'allows_implicit_hydrogens',
    ):
        np.testing.assert_array_equal(
            *(
                msm.get(mol, element='atom', **{field: True})
                for mol in (copy, reference)
            )
        )

    def bonds(mol):
        fields = (
            'bonded_atom_pairs',
            'bond_type',
            'bond_order',
            'fractional_bond_order',
            'bond_is_aromatic',
        )
        columns = (msm.get(mol, element='bond', **{k: True}) for k in fields)
        return sorted((sorted(pair), *row) for pair, *row in zip(*columns, strict=True))

    normalized = msm.physchem.normalize_aromatic_bond_orders(reference)
    assert len(normalized['report']['bond_indices']) == 12
    assert bonds(copy) == bonds(normalized['molecular_system'])
    np.testing.assert_allclose(
        *(
            puw.get_value(msm.get(mol, coordinates=True), to_unit='nm')
            for mol in (copy, reference)
        ),
        atol=1e-12,
        rtol=0,
    )
    # Retain the exact input in the receptor frame, including roundoff.
    msm.set(
        copy, coordinates=msm.get(reference, coordinates=True), structure_indices=[0]
    )
    return copy


def evaluate(folder, saved=None):
    plan, domain, protocol, source = registration(folder)
    fixed = read(
        folder / 'fixed-state.json', source['fixed_state']['raw_receipt_sha256']
    )
    wet = read(DATA / 'openplbind_7u2z_water_context_2026-11-26.json')
    (original,) = (v for v in wet['saved_views'] if v['role'] == 'assembly-2-observed')
    assert sha(folder / 'observed.h5msm') == original['sha256']
    assembly = msm.h5msm.read(str(folder / 'observed.h5msm'))
    axis = read(folder / 'observed-axis.json', original['atom_map_sha256'])[
        'output_to_original_atom_indices'
    ]
    assert len(set(axis)) == len(axis) == msm.get(assembly, n_atoms=True)
    inverse = {a: i for i, a in enumerate(axis)}
    ligand = [inverse[a] for a in fixed['ligand_to_original_axis']]
    receptor = sorted(
        map(int, msm.select(assembly, 'chain_id=="B" and group_type=="amino acid"'))
    )
    assert len(receptor) == 2785 and len(set(ligand)) == 25 and ligand == sorted(ligand)
    assert not set(receptor).intersection(ligand)
    reference = msm.h5msm.read(str(folder / 'ligand-fixed-state.h5msm'))
    order = read(folder / 'ligand-axis.json')
    positions = [order.index(i) for i in range(25)]
    assert len(set(order)) == len(order) == 26
    prep = source['preparation']['ligand']
    declaration = read(
        folder / 'ligand-prepared-declaration.json', prep['declaration_sha256']
    )
    names = list(msm.get(reference, element='atom', atom_name=True))
    assert (
        declaration['torsion_dof'] == 0
        and [declaration['atom_names'][i] for i in positions] == names
    )
    assert (
        list(msm.get(assembly, element='atom', selection=ligand, atom_name=True))
        == names
    )
    observed = msm.get(assembly, element='atom', selection=ligand, coordinates=True)
    initial = msm.get(reference, element='atom', coordinates=True)
    np.testing.assert_array_equal(
        puw.get_value(observed, to_unit='nm'), puw.get_value(initial, to_unit='nm')
    )
    archive = read(DATA / 'openplbind_case_receiving_2026-11-26.json')[
        'site_interface_7u2z'
    ]
    assert sha(folder / 'interface.json') == archive['files']['interface.json']
    interface = bmt.BindingInterface.read(folder / 'interface.json', experimental=True)
    groups = msm.get(assembly, element='atom', group_index=True)
    cutoff = plan['direct_contact_cutoff_angstrom']
    pairs, residues, control = geometry(
        assembly, receptor, ligand, axis, groups, cutoff
    )
    assert pairs == {tuple(p) for p in interface.contact_calculation['source_pairs']}
    assert len(pairs) == 45 and len(residues) == 11
    baseline = np.column_stack((np.arange(25), np.arange(25)))
    reference = comparison_ligand(folder, fixed, source, reference, baseline)

    def compare(probe, mappings=None):
        return msm.structure.get_symmetry_corrected_rmsd(
            probe,
            selection='all',
            reference_molecular_system=reference,
            baseline_atom_correspondence=baseline,
            correspondences=mappings,
            max_matches=256,
            parallel=False,
            num_threads=1,
        )

    identical = compare(msm.copy(reference))
    assert puw.get_value(identical['rmsd'], to_unit='angstrom')[0] == 0
    maps = identical['correspondences']
    assert (
        maps['search_complete']
        and maps['search_scope'] == 'all_chemical_correspondences'
    )
    np.testing.assert_array_equal(maps['atom_correspondences'], baseline[None, :, :])
    shifted = msm.structure.translate(
        reference, translation=puw.quantity([3.0, 0.0, 0.0], 'angstrom')
    )
    displaced = compare(shifted, maps)
    assert displaced['alignment'] == displaced['periodic_imaging'] == 'none'
    moved = float(puw.get_value(displaced['rmsd'], to_unit='angstrom')[0])
    np.testing.assert_allclose(moved, 3.0, atol=1e-10, rtol=0)
    assert moved > plan['recovery_cutoff_angstrom']
    report = dict(
        pdb='7U2Z',
        input_state_ids=docking_problem(folder, domain, source).metadata,
        recipe_sha256=sha(Path(__file__)),
        plan_sha256=sha(folder / 'plan.json'),
        bindingmt=bmt.__version__,
        molsysmt=msm.__version__,
        reference_pairs=[list(pair) for pair in sorted(pairs)],
        reference_group_pairs=[list(pair) for pair in sorted(residues)],
        observed_overlaps=control,
        comparison=dict(
            ccd_sha256=sha(folder / 'L7C.cif'),
            declared_aromatic_bonds=12,
            graph_digest=maps['source_graph_digest'],
            correspondence_digest=maps['correspondence_digest'],
            method=maps['method'],
            software=identical['software'],
            self_rmsd_angstrom=0,
            translated_rmsd_angstrom=moved,
            complete=True,
            matches=1,
            cip={'C6': 'R'},
        ),
        ligand_positions=positions,
        alignment='none',
        rmsd_unit='angstrom',
        threshold=plan['recovery_cutoff_angstrom'],
        contact_cutoff_angstrom=cutoff,
        new_searches=0,
    )
    if saved is None:
        return report
    receipt = read(saved / 'receipt.json')
    assert receipt['searches'] == 1
    assert read(saved / 'reference.json') == report
    engine = source['engine_runtime']
    assert receipt['runtime'] == dict(
        vina='1.2.7',
        vina_extension_sha256=engine['vina_extension_sha256'],
        mapped_boost_sha256=engine['mapped_boost_sha256'],
    )
    assert read(saved / 'requested.json') == dict(
        plan=plan, runtime=receipt['runtime'], recipe=sha(Path(__file__))
    )
    assert receipt['plan_sha256'] == report['plan_sha256']
    assert receipt['resolved_plan_sha256'] == sha(folder / 'resolved-plan.json')
    data = read(saved / 'result.json', receipt['result_sha256'])
    result = bmt.DockingResult.from_dict(data)
    assert result.to_dict() == data and len(result.poses) == receipt['poses']
    verify_result(folder, result, plan, domain, protocol)
    probe = msm.copy(reference)
    placed = msm.copy(assembly)
    rows = []
    for pose in result.poses:
        values = puw.get_value(pose.coordinates, to_unit='angstrom')
        assert values.shape == (26, 3) and np.isfinite(values).all()
        coords = puw.quantity(values[positions][None, :, :], 'angstrom')
        msm.set(probe, coordinates=coords, structure_indices=[0])
        check_cip(probe, spatial=True)
        msm.set(placed, selection=ligand, coordinates=coords, structure_indices=[0])
        answer = compare(probe, maps)
        assert answer['alignment'] == 'none' and answer['periodic_imaging'] == 'none'
        rmsd = float(puw.get_value(answer['rmsd'], to_unit='angstrom')[0])
        raw = float(puw.get_value(answer['raw_rmsd'], to_unit='angstrom')[0])
        assert 0 <= rmsd <= raw + 1e-10
        current, group_pairs, screen = geometry(
            placed, receptor, ligand, axis, groups, cutoff
        )
        rows.append(
            dict(
                pose_id=pose.pose_id,
                rank=pose.rank,
                scores=dict(pose.scores),
                positional_rmsd=raw,
                symmetry_rmsd=rmsd,
                recovered=rmsd <= report['threshold'],
                correspondence=int(answer['correspondence_indices'][0]),
                direct_pairs=sorted(current),
                direct_groups=sorted(group_pairs),
                recovered_pairs=len(current & pairs),
                recovered_groups=len(group_pairs & residues),
                overlaps=screen,
            )
        )
    report.update(
        poses=rows,
        result_sha256=receipt['result_sha256'],
        first=rows[0]['recovered'] if rows else None,
        any_returned=any(r['recovered'] for r in rows) if rows else None,
    )
    return report


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Verification requires assertions.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('inputs', type=Path)
    parser.add_argument('output', type=Path)
    action = parser.add_mutually_exclusive_group()
    action.add_argument('--search', action='store_true')
    action.add_argument('--evaluate', type=Path)
    args = parser.parse_args()
    if args.search:
        search(args.inputs, args.output)
    else:
        save(args.output, evaluate(args.inputs, args.evaluate))
