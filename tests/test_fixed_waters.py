"""Fixed-water receptor decisions, independent of any PDB example."""

import json
from hashlib import sha256

import molsysmt as msm
import numpy as np
import pytest
import pyunitwizard as puw
from molsysmt.native import Structures

import bindingmt as bmt
from bindingmt._private.smonitor import ArgumentError
from bmt_test_support.ligand_stage_fixtures import CHARGE, HYDROGEN, methanol_source

OPTIONS = dict(
    charge_options=CHARGE,
    typing_options={'typing_scheme': 'autodock4', 'method': 'chemical_environment'},
)
BASE = [3, 4, 5, 6, 7, 8]


@pytest.fixture(scope='module')
def source():
    """Three waters surrounding methanol without residue or chain labels."""
    graph = msm.convert(
        msm.convert('smiles:O', to_form='rdkit.Mol'), to_form='molsysmt.MolSys'
    )

    def water(x):
        pose = Structures(coordinates=puw.quantity([[[x, 0, 0]]], 'angstrom'))
        return msm.convert([graph, pose], to_form='molsysmt.MolSys')

    parts = []
    for n, part in enumerate([water(-3), methanol_source(), water(4), water(7)]):
        modeled = msm.build.add_missing_hydrogens(part, **HYDROGEN, return_report=True)[
            'molecular_system'
        ]
        ids = [str(n * 10 + i + 1) for i in range(msm.get(modeled, n_atoms=True))]
        msm.set(modeled, element='atom', atom_id=ids)
        parts.append(modeled)
    return msm.merge(parts)


def test_oxygen_or_complete_selection_tracks_noncontiguous_waters(source):
    requested = np.array([12, 0])
    base = np.array(BASE)
    wet = bmt.prepare_receptor(
        source, selection=base, fixed_waters=requested, **OPTIONS
    )
    requested[:] = 9
    base[:] = 9
    assert wet.metadata['selection'] == BASE
    whole = bmt.prepare_receptor(
        source, selection=BASE, fixed_waters=[0, 1, 2, 12, 13, 14], **OPTIONS
    )
    assert wet.to_pdbqt() == whole.to_pdbqt()
    assert wet.n_atoms == 9
    assert wet.metadata['retained_atom_indices'] == [0, 1, 2, 3, 4, 8, 9, 10, 11]
    assert wet.atom_types == ['OA', 'HD', 'HD', 'C', 'OA', 'HD', 'OA', 'HD', 'HD']
    record = wet.metadata['fixed_waters']
    assert record['recognition']['method'] == 'explicit_water_graph'
    assert record['requested_atom_indices'] == [0, 12]
    assert record['sites'] == [
        dict(
            input_atom_indices=[0, 1, 2],
            selected_atom_indices=[0, 1, 2],
            prepared_atom_indices=[0, 1, 2],
            pdbqt_serials=[1, 2, 3],
            oxygen_atom_id='1',
        ),
        dict(
            input_atom_indices=[12, 13, 14],
            selected_atom_indices=[9, 10, 11],
            prepared_atom_indices=[6, 7, 8],
            pdbqt_serials=[7, 8, 9],
            oxygen_atom_id='31',
        ),
    ]
    assert whole.metadata['fixed_waters']['sites'] == record['sites']
    before = msm.get(source, element='atom', coordinates=True)
    np.testing.assert_array_equal(
        puw.get_value(wet.coordinates, to_unit='nm'),
        puw.get_value(before, to_unit='nm')[0, [0, 1, 2, 3, 4, 8, 12, 13, 14]],
    )
    assert bmt.audit_preparation_charges(wet)['assessment'] == 'consistent'
    exported = json.loads(json.dumps(wet.to_dict(), allow_nan=False))
    assert exported['metadata']['fixed_waters'] == record
    exported['metadata']['fixed_waters']['sites'][0]['input_atom_indices'][0] = 99
    assert record['sites'][0]['input_atom_indices'][0] == 0


def test_default_preserves_existing_selection_and_needs_no_water_recognition(
    source, monkeypatch
):
    def forbidden(*args, **kwargs):
        pytest.fail('Water recognition must be opt-in.')

    monkeypatch.setattr(msm.physchem, 'get_water_sites', forbidden)
    dry = bmt.prepare_receptor(source, selection=BASE, **OPTIONS)
    legacy = bmt.prepare_receptor(source, selection='all', fixed_waters=None, **OPTIONS)
    assert (dry.n_atoms, legacy.n_atoms) == (3, 12)
    assert all('fixed_waters' not in item.metadata for item in (dry, legacy))


@pytest.mark.parametrize(
    'request_atoms', [[], [4], [1], [0, 1], [9, 4], [12, 2], [[0], [12]]]
)
def test_no_empty_nonwater_or_partial_selection(source, request_atoms):
    with pytest.raises(ArgumentError) as exc:
        bmt.prepare_receptor(source, selection=BASE, fixed_waters=request_atoms)
    assert exc.value.extra['arg_name'] == 'fixed_waters'


@pytest.mark.parametrize('selection', ['all', BASE + [10]])
def test_base_cannot_silently_admit_extra_waters(source, selection):
    with pytest.raises(ArgumentError, match='Exclude all water atoms') as exc:
        bmt.prepare_receptor(source, selection=selection, fixed_waters=[0])
    assert exc.value.extra['arg_name'] == 'selection'


def test_provider_refusal_propagates_without_repair(source, monkeypatch):
    refusal = msm.StructuralInconsistencyError(reason='incomplete chemistry')

    def reject(system, **kwargs):
        assert msm.get(system, n_atoms=True) == 15
        assert kwargs == dict(chemical_state='structure', structure_indices=0)
        raise refusal

    monkeypatch.setattr(msm.physchem, 'get_water_sites', reject)
    with pytest.raises(msm.StructuralInconsistencyError) as exc:
        bmt.prepare_receptor(source, selection=BASE, fixed_waters=[0], **OPTIONS)
    assert exc.value is refusal


def test_a_water_oxygen_without_indexed_hydrogens_is_not_completed(source):
    # Remove both H from just one water, leaving the other two waters intact.
    partial = msm.extract(source, selection=[0, *range(3, 15)])
    assert msm.physchem.get_water_sites(partial)['water_atom_indices'].shape == (2, 3)
    with pytest.raises(ArgumentError, match='both indexed hydrogens'):
        bmt.prepare_receptor(
            partial, selection=list(range(1, 7)), fixed_waters=[0, 7], **OPTIONS
        )


@pytest.mark.parametrize('bad_index', [-1, 1, 5])
def test_projection_must_retain_the_exact_hydrogen_pair(source, monkeypatch, bad_index):
    project = msm.build.merge_nonpolar_hydrogens

    def changed(*args, **kwargs):
        result = project(*args, **kwargs)
        result['report']['source_to_output_atom_indices'][2] = bad_index
        return result

    monkeypatch.setattr(msm.build, 'merge_nonpolar_hydrogens', changed)
    with pytest.raises(ArgumentError, match='one OA and two HD'):
        bmt.prepare_receptor(source, selection=BASE, fixed_waters=[0], **OPTIONS)


def test_preassigned_receptor_and_serialized_docking_result(source):
    charged = msm.build.assign_partial_charges(source, **CHARGE)
    typed = msm.build.assign_autodock_atom_types(charged, **OPTIONS['typing_options'])
    prepared = bmt.prepare_receptor(
        typed, selection=BASE, fixed_waters=[9], state_id='one-water'
    )
    assert 'preparation_workflow' not in prepared.metadata
    assert prepared.metadata['fixed_waters']['sites'][0]['pdbqt_serials'] == [4, 5, 6]
    box = bmt.BoxRegion(
        center=puw.quantity([0, 0, 0], 'angstrom'),
        size=puw.quantity([10, 10, 10], 'angstrom'),
    )
    ligand = bmt.prepare_ligand(typed, selection=BASE)
    problem = bmt.DockingProblem(receptor=prepared, partner=ligand, search_domain=box)
    protocol = bmt.VinaProtocol(exhaustiveness=1, n_poses=1, cpu=1, seed=123)
    result = bmt.dock(problem, protocol)
    scored = bmt.score(problem, protocol, score_name='input')
    saved = bmt.DockingResult.from_dict(
        json.loads(json.dumps(result.to_dict(), allow_nan=False))
    )
    assert saved.top_pose.receptor_state_id == 'one-water'
    receptor = saved.provenance['preparation']['receptor']
    assert receptor['mode'] == 'provided'
    assert receptor['metadata']['fixed_waters'] == prepared.metadata['fixed_waters']
    context = saved.top_pose.score_definitions['vina']['context']
    assert (
        context['receptor_sha256'] == sha256(prepared.to_pdbqt().encode()).hexdigest()
    )
    prepared.metadata['fixed_waters']['sites'].clear()
    ligand.metadata['retained_atom_indices'].clear()
    evaluation = scored.metadata['scoring_history'][0]
    for record in (evaluation, result.provenance):
        recorded = record['preparation']['receptor']['metadata']
        assert recorded['fixed_waters'] == receptor['metadata']['fixed_waters']
        assert record['preparation']['partner']['metadata'][
            'retained_atom_indices'
        ] == [0, 1, 5]
