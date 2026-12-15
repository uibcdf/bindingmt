"""Receive MolSysMT AMBER partner projection and polar-only OBC2 on p-xylene."""

import argparse
import json
from copy import deepcopy
from hashlib import sha256
from math import fsum, isfinite
from pathlib import Path

import molsysmt as msm
import numpy as np

from bindingmt.free_energy import MMGBSAResult, estimate_mm_gbsa

MM = msm.molecular_mechanics
PARTNERS = ('receptor', 'ligand')
ROLES = ('complex', *PARTNERS)
ORDER = [3, 0, 2, 1]
AXES = ('source_to_output_atom_indices', 'output_to_source_atom_indices')
TERMS = ('mm', 'polar_gb', 'ace', 'gbsa', 'total')
UNIT = 'kJ/mol'


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def save(path, obj):
    with path.open('x') as file:
        json.dump(obj, file, indent=2, allow_nan=False)
        file.write('\n')
    return {'id': path.name, 'sha256': sha256(path.read_bytes()).hexdigest()}


def inverse(axis):
    """Reverse the declared correspondence using its two supplied axes."""
    return {
        'schema': 'molsysmt.atom_map@1',
        'n_source_atoms': axis['n_output_atoms'],
        'n_output_atoms': axis['n_source_atoms'],
        AXES[0]: axis[AXES[1]],
        AXES[1]: axis[AXES[0]],
    }


def derive(carrier, parent_path, maps, destination, permuted=False):
    compose = msm.element.atom.compose_atom_maps
    parent_map = maps['complex']
    if permuted:
        count = msm.get(carrier, n_atoms=True)
        indices = [*range(17, count), *range(17)]
        change = msm.permute_atoms(carrier, indices, return_report=True)
        carrier = change['molecular_system']
        undo = inverse(
            dict(change['report'], n_source_atoms=count, n_output_atoms=count)
        )
        parent_map = compose([undo, parent_map])
        try:
            MM.import_amber_model(
                carrier, parent_path, maps['complex'], structure_indices=ORDER
            )
        except msm.StructuralInconsistencyError:
            pass
        else:
            raise ValueError('Accepted a stale map on a shifted carrier.')
    parent = MM.import_amber_model(
        carrier, parent_path, parent_map, structure_indices=ORDER
    )
    original = deepcopy(parent['report'])
    expected = {role: compose([parent_map, maps[role]]) for role in PARTNERS}
    roles = PARTNERS[::-1] if permuted else PARTNERS
    selections = [expected[role][AXES[1]][::-1].tolist() for role in roles]
    result = MM.derive_amber_partner_models(
        carrier, parent, *selections, output_directory=destination
    )
    summary = result['report']
    require(
        parent['report'] == original
        and summary['source_system_sha256'] == original['system_sha256']
        and summary['source_atom_map_sha256'] == original['atom_map_sha256']
        and summary['structure_indices'] == ORDER
        and summary['chemical_state_index'] == 0,
        'Parent or derivation scope changed.',
    )
    models = {'complex': parent}
    for role, model, check in zip(
        roles, result['models'], summary['inheritance'], strict=True
    ):
        path = Path(model['source_filename'])
        require(
            path.parent == destination.absolute()
            and sha256(path.read_bytes()).hexdigest()
            == model['report']['topology_sha256'],
            'Wrong derived topology.',
        )
        require(
            check['inherited'] and not check['differences'],
            'Partner inheritance failed.',
        )
        require(
            check['checked']['bonded_terms']['improper']
            == {'receptor': 516, 'ligand': 6}[role],
            'Unexpected improper count.',
        )
        for key in AXES:
            require(
                np.array_equal(model['atom_map'][key], expected[role][key]),
                'Wrong carrier axis.',
            )
        relative = compose([inverse(parent_map), model['atom_map']])
        for key in AXES:
            require(
                np.array_equal(relative[key], maps[role][key]), 'Wrong complex axis.'
            )
        models[role] = model
    return models, summary


def polar_values(carrier, model):
    context = msm.convert(
        model['system'], to_form='openmm.Context', platform='Reference'
    )
    for index in ORDER:
        xyz = msm.get(
            carrier,
            element='atom',
            selection=model['atom_map'][AXES[1]],
            structure_indices=[index],
            coordinates=True,
        )
        msm.set(context, element='atom', coordinates=xyz)
        quantity = MM.get_potential_energy(
            context, force_groups=[model['report']['gbsa_group']]
        )
        yield msm.pyunitwizard.get_value(quantity, to_unit=UNIT, value_type=float)


def companions(models):
    original = {role: deepcopy(model['report']) for role, model in models.items()}
    polar = {role: MM.get_amber_polar_model(model) for role, model in models.items()}
    for role, model in polar.items():
        src = original[role]
        report = model['report']
        expected = deepcopy(src)
        expected.update(
            schema='molsysmt.amber_obc2_polar_model@1',
            system_sha256=report['system_sha256'],
            source_system_sha256=src['system_sha256'],
        )
        expected['effective'].update(
            surface_model=None, surface_area_energy_kj_per_mol_nm2=0.0
        )
        require(
            report == expected
            and src == models[role]['report']
            and report['system_sha256'] != src['system_sha256']
            and model['system'] is not models[role]['system']
            and all(
                np.array_equal(model['atom_map'][key], models[role]['atom_map'][key])
                for key in AXES
            ),
            'Unexpected polar companion or mutation of source.',
        )
    for cohort in (models, polar):
        for role in PARTNERS:
            check = MM.compare_amber_parameter_inheritance(
                cohort['complex'], cohort[role]
            )
            require(
                check['inherited'] and not check['differences'],
                'Inheritance failed after cloning.',
            )
    return polar


def evaluate(carrier, models, endpoint, reference):
    polar = companions(models)
    values = {role: list(polar_values(carrier, model)) for role, model in polar.items()}
    rows, errors, signed_errors = [], [], []
    for i, (frame, gold) in enumerate(
        zip(endpoint['frames'], reference['structures'], strict=True)
    ):
        require(
            frame['structure_index'] == gold['structure_index'] == ORDER[i],
            'Frame mismatch.',
        )
        roles = {}
        for role in ROLES:
            block = frame['systems'][role]
            require(
                block['unit'] == UNIT
                and endpoint['amber_evidence']['models'][role]
                == models[role]['report'],
                'The scored model differs from the polar source.',
            )
            gb = values[role][i]
            roles[role] = {**block, 'polar_gb': gb, 'ace': block['gbsa'] - gb}
            errors.extend(abs(roles[role][k] - gold['roles'][role][k]) for k in TERMS)

        def delta(source, term):
            return fsum(
                [
                    source['complex'][term],
                    -source['receptor'][term],
                    -source['ligand'][term],
                ]
            )

        signed = {term: delta(roles, term) for term in TERMS}
        signed_errors.extend(abs(signed[k] - delta(gold['roles'], k)) for k in TERMS)
        rows.append(
            dict(
                structure_index=ORDER[i],
                roles=roles,
                difference={'unit': UNIT, **signed},
            )
        )
    require(
        len(errors) == 60
        and len(signed_errors) == 20
        and all(isfinite(x) and x <= 1e-6 for x in errors + signed_errors),
        'Reference deviation.',
    )
    return dict(
        models={role: m['report'] for role, m in polar.items()},
        frames=rows,
        errors=dict(unit=UNIT, max_role=max(errors), max_signed=max(signed_errors)),
    )


def run(base, series, output):
    carrier = series / 'series.h5msm'
    parent = base / 'complex.prmtop'
    preparation = json.loads((series / 'preparation.json').read_bytes())
    reference = json.loads((series / 'reference-frames.json').read_bytes())
    require(
        reference['unit'] == UNIT
        and reference['platform'] == 'Reference'
        and sha256(carrier.read_bytes()).hexdigest() == reference['carrier_sha256']
        and sha256(parent.read_bytes()).hexdigest()
        == reference['topology_sha256']['complex']
        and sha256((series / 'preparation.json').read_bytes()).hexdigest()
        == reference['preparation_sha256'],
        'Wrong inputs.',
    )
    maps = preparation['atom_maps']
    output.mkdir()
    source = msm.h5msm.read(str(carrier))
    _, shifted = derive(source, parent, maps, output / 'shifted', permuted=True)
    save(output / 'shifted.json', shifted)
    models, summary = derive(source, parent, maps, output / 'partners')
    topologies = {
        role: Path(model['source_filename']) for role, model in models.items()
    }
    for role in PARTNERS:
        preparation['input_sha256'][role] = models[role]['report']['topology_sha256']
    preparation['evidence_refs']['parameterization'] = save(
        output / 'derivation.json',
        dict(
            original=preparation['evidence_refs']['parameterization'],
            derivation=summary,
        ),
    )
    save(output / 'preparation.json', preparation)
    result = estimate_mm_gbsa(
        carrier,
        topologies=topologies,
        preparation=preparation,
        structure_indices=ORDER,
        experimental=True,
        population='Four bound p-xylene relaxation checkpoints',
    )
    result.save(output / 'endpoint.json')
    reopened = MMGBSAResult.read(output / 'endpoint.json', experimental=True)
    require(result.to_dict() == reopened.to_dict(), 'Detached read changed the result.')
    reopened.verify_inputs(carrier, topologies=topologies)
    diagnostic = evaluate(source, models, reopened.to_dict(), reference)
    diagnostic['source_endpoint_sha256'] = sha256(
        (output / 'endpoint.json').read_bytes()
    ).hexdigest()
    diagnostic['negatives'] = {}
    for role in PARTNERS:
        negative = MM.import_amber_model(
            source,
            base / 'negative' / f'{role}.prmtop',
            models[role]['atom_map'],
            structure_indices=ORDER,
        )
        check = MM.compare_amber_parameter_inheritance(models['complex'], negative)
        require(
            not check['inherited']
            and [d['kind'] for d in check['differences']] == ['improper'] * 2,
            'Unexpected control for original partners.',
        )
        diagnostic['negatives'][role] = check['differences']
    save(output / 'diagnostic.json', diagnostic)
    print(diagnostic['errors'])
    for row in diagnostic['frames']:
        print(row['structure_index'], row['difference'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ('base', 'series', 'output'):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    run(args.base, args.series, args.output)
