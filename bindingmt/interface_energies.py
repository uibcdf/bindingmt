"""Assign a mapped nonbonded interaction to two partners at fixed coordinates."""

from math import fsum
from numbers import Integral

import numpy as np
from argdigest import arg_digest

from bindingmt._private.interface_context import _integer, admit_axes
from bindingmt._private.interface_records import _digest, _require
from bindingmt._private.molsysmt_compat import compose_atom_maps
from bindingmt._private.serialization import json_copy
from bindingmt._private.smonitor import signal

_METHOD = 'bindingmt.interface_energies@1'
_PROVIDER = 'molsysmt.non_bonded_partition_energies@1'
_TERMS = ('coulomb_kj_mol', 'lennard_jones_kj_mol', 'total_kj_mol')
_LABELS = ('group_id', 'group_name', 'chain_index', 'chain_id')
_UNIT = 'kJ/mol'
_SHARED_DIGESTS = ('atom_map_sha256', 'coordinates_nm_sha256', 'system_sha256')


def _check(condition, reason):
    _require(condition, 'model', reason)


def _verified(identity, frame, state):
    if not isinstance(identity, dict) or identity.get('status') != 'verified':
        return False
    observed, expected = identity.get('observed'), identity.get('expected')
    return (
        identity.get('schema') == 'molsysmt.openmm_parameterization_verification@1'
        and identity.get('structure_index') == frame
        and identity.get('chemical_state_index') == state
        and identity.get('changed_fields') == []
        and isinstance(observed, dict)
        and observed == expected
        and all(
            isinstance(observed.get(key), str) and len(observed[key]) == 64
            for key in (*_SHARED_DIGESTS, 'chemistry_sha256', 'recipe_sha256')
        )
    )


def _same_model(result, identity):
    return all(result.get(key) == identity['observed'][key] for key in _SHARED_DIGESTS)


def _inventory(msm, system, participants, frame, source_id):
    names, axes, n = admit_axes(msm, system, participants, frame, source_id)
    _require(
        sum(map(len, axes)) == n,
        'participants',
        'Assign every prepared atom, including hydrogens, to exactly one partner.',
    )
    state = msm.get(
        system, structure_indices=[frame], structure_chemical_state_index=True
    )
    _require(
        state is not None and len(state) == 1 and isinstance(state[0], Integral),
        'structure_index',
        'The structure must have an assigned chemical state.',
    )
    data = msm.get(
        system,
        element='atom',
        structure_indices=[frame],
        chemical_state='structure',
        atom_index=True,
        atom_type=True,
        atom_name=True,
        formal_charge=True,
        group_index=True,
        output_type='dictionary',
        **dict.fromkeys(_LABELS, True),
    )
    _check(
        list(data['atom_index']) == list(range(n)),
        'Require the complete original atom axis.',
    )
    sides = []
    seen = set()
    for name, atoms in zip(names, axes, strict=True):
        by_group = {}
        hydrogens = []
        for i in atoms:
            g = int(data['group_index'][i])
            by_group.setdefault(g, []).append(i)
            if data['atom_type'][i] in ('H', 'D', 'T'):
                hydrogens.append(i)
        _require(
            seen.isdisjoint(by_group),
            'participants',
            'Keep each group entirely within one partner.',
        )
        seen.update(by_group)
        groups = []
        for g, members in sorted(by_group.items()):
            labels = {key: data[key][members[0]] for key in _LABELS}
            _check(
                all(v is not None for v in labels.values()),
                'Require group and chain identifiers.',
            )
            labels['chain_index'] = int(labels['chain_index'])
            inventory = [
                (
                    str(data['atom_name'][i]),
                    str(data['atom_type'][i]),
                    None if data['formal_charge'] is None else data['formal_charge'][i],
                )
                for i in sorted(members)
            ]
            groups.append(
                dict(
                    group_index=g,
                    **labels,
                    atom_indices=members,
                    composition_sha256=_digest(dict(atoms=inventory)),
                    totals=None,
                )
            )
        sides.append(
            dict(
                name=name,
                atom_indices=atoms,
                hydrogen_atom_indices=hydrogens,
                groups=groups,
            )
        )
    return sides, int(state[0]), n


def _indices(sides, requested, budget):
    ax = [{g['group_index']: i for i, g in enumerate(s['groups'])} for s in sides]
    size = len(ax[0]) * len(ax[1])
    _require(
        size <= min(1_000_000, budget),
        'max_group_pairs',
        f'The complete partition requires {size} cells, including any omitted from the report.',
    )
    if requested is None:
        return [[i, j] for i in ax[0] for j in ax[1]], None
    _require(
        isinstance(requested, (list, tuple)),
        'group_pairs',
        'Supply an ordered sequence of original group pairs.',
    )
    pairs = []
    seen = set()
    for row in requested:
        _require(
            isinstance(row, (list, tuple))
            and len(row) == 2
            and all(
                isinstance(g, Integral) and not isinstance(g, bool) and g in side
                for g, side in zip(row, ax, strict=True)
            )
            and tuple(row) not in seen,
            'group_pairs',
            'Supply distinct group pairs in participant order.',
        )
        seen.add(tuple(row))
        pairs.append(list(map(int, row)))
    return pairs, np.array(
        [ax[0][i] * len(ax[1]) + ax[1][j] for i, j in pairs], dtype=int
    )


def _mapped_source(msm, system, model, frame, state, n):
    meta = model.get('report')
    _check(
        isinstance(meta, dict)
        and meta.get('schema') == 'molsysmt.openmm_parameterization@1',
        'Use the complete MolSysMT build_parameterized_system result.',
    )
    _check(
        meta.get('structure_index') == frame
        and meta.get('chemical_state_index') == state,
        'Model and prepared structure or chemical state differ.',
    )
    _check(
        meta.get('omitted_atom_indices') is not None
        and not len(meta['omitted_atom_indices']),
        'The model must retain all prepared atoms.',
    )
    verify = getattr(msm.third_party.openmm, 'verify_parameterized_system', None)
    if verify is None:
        raise RuntimeError('MolSysMT #749 is required to verify the prepared model.')
    identity = verify(system, model)
    _check(
        _verified(identity, frame, state),
        f'The prepared model could not be verified ({identity.get("reason")}).',
    )
    mapping = compose_atom_maps([meta['atom_map']])
    inverse = list(map(int, mapping['output_to_source_atom_indices']))
    _check(
        mapping['n_source_atoms'] == mapping['n_output_atoms'] == n
        and sorted(inverse) == list(range(n)),
        'Require a bijective prepared atom to particle map.',
    )
    return inverse, identity


def _validate_provider(result, partitions, identity, frame, state, n):
    _check(
        result['schema'] == _PROVIDER
        and result['axis'] == 'prepared_atom_index'
        and result['energy_unit'] == _UNIT
        and result['shape'] == list(map(len, partitions))
        and result['selection'] == partitions[0]
        and result['selection_2'] == partitions[1],
        'Require the exact requested residue partitions and kJ/mol units.',
    )
    _check(
        result['structure_index'] == frame
        and result['chemical_state_index'] == state
        and result['n_particles'] == n
        and _same_model(result, identity),
        'The provider evaluated a different mapped structure.',
    )
    a, b = ({i for group in side for i in group} for side in partitions)
    coverage = result['coverage']
    _check(coverage['n_pairs'] == len(a) * len(b), 'Inconsistent crossed pair count.')
    if result['status'] != 'evaluated':
        _check(
            result['status'] == 'unevaluated'
            and result['reason']
            and result['energies'] is result['totals'] is None,
            'Do not consume partial or unsupported energies.',
        )
        return
    _check(
        all(
            type(coverage[k]) is int and coverage[k] >= 0
            for k in (
                'n_pairs',
                'n_excluded',
                'n_modified',
                'n_outside_cutoff',
                'n_evaluated',
                'n_unassessed',
            )
        )
        and coverage['n_unassessed'] == 0
        and coverage['n_evaluated']
        + coverage['n_excluded']
        + coverage['n_outside_cutoff']
        == coverage['n_pairs']
        and 0 <= coverage['n_modified'] <= coverage['n_evaluated'],
        'The interaction does not cover the complete Cartesian product.',
    )
    seen = set()
    for key, count in [
        ('excluded_pairs', 'n_excluded'),
        ('exception_pairs', 'n_modified'),
    ]:
        rows = result[key]
        unique = {tuple(row) for row in rows}
        _check(
            len(rows) == len(unique) == coverage[count]
            and seen.isdisjoint(unique)
            and all(i in a and j in b for i, j in unique),
            'Inconsistent crossed exclusion or modified exception inventory.',
        )
        seen.update(unique)
    _check(
        result['recipe']['non_bonded_method'] in ('no_cutoff', 'cutoff_nonperiodic'),
        'Unsupported nonbonded interaction method.',
    )


def _attribute(report, result, indices):
    arrays = {}
    tol = result['reference_tolerance']
    atol, rtol = tol['atol_kj_mol'], tol['rtol']
    _check(0 <= atol <= 1e-5 and 0 <= rtol <= 1e-9, 'Unexpected reference tolerance.')

    def close(a, b):
        return np.allclose(a, b, atol=atol, rtol=rtol)

    for term in _TERMS:
        values = np.asarray(result['energies'][term])
        _check(
            values.dtype.kind in 'iuf'
            and list(values.shape) == result['shape']
            and np.isfinite(values).all(),
            'Require a finite matrix for every energy term.',
        )
        arrays[term] = values
    _check(
        close(arrays[_TERMS[0]] + arrays[_TERMS[1]], arrays[_TERMS[2]]),
        'Coulomb and Lennard-Jones must sum to the reported energy in every cell.',
    )
    for index, side in enumerate(report['sides']):
        for group in side['groups']:
            group['totals'] = {}
        for term, values in arrays.items():
            sums = values.sum(axis=1 - index)
            _check(
                close(fsum(sums), result['totals'][term]),
                'Partner sums disagree with the provider total.',
            )
            for group, value in zip(side['groups'], sums, strict=True):
                group['totals'][term] = float(value)
    report.update(
        totals=result['totals'], reported_totals={}, remainder={}, energies={}
    )
    for term, values in arrays.items():
        flat = values.ravel()
        if indices is None:
            selected, rest = flat, 0.0
        else:
            mask = np.ones(flat.size, dtype=bool)
            mask[indices] = False
            selected, rest = flat[indices], fsum(flat[mask])
        subtotal = fsum(selected)
        _check(
            close(subtotal + rest, result['totals'][term]),
            'The pair projection does not close.',
        )
        report['energies'][term] = selected.tolist()
        report['reported_totals'][term] = subtotal
        report['remainder'][term] = rest


@signal(tags=['api', 'interface', 'energy'])
@arg_digest(config='bindingmt._argdigest')
def measure_interface_energies(
    molecular_system,
    *,
    model,
    participants,
    source_id,
    structure_index=0,
    max_group_pairs=65536,
    group_pairs=None,
):
    """Measure signed Coulomb and Lennard-Jones contributions at fixed coordinates.

    Provide the full MolSysMT build_parameterized_system result and two named
    disjoint selections covering all prepared atoms including hydrogens. The
    order of participants defines the axes. max_group_pairs bounds the full
    Cartesian residue product before evaluation. Optional group_pairs selects
    original group index pairs to report in the supplied order. Each side's
    residue totals cover the entire other side. Count the interface only once.

    The JSON report uses kJ/mol and keeps unreported contributions separate.
    The force recipe determines the physical cutoff. Values describe the
    parameterized nonbonded interaction at this geometry. They do not estimate
    binding free energies, enthalpies, mutation effects or admission.
    """
    import molsysmt as msm

    from bindingmt import __version__

    structure_index = _integer(structure_index, 'structure_index')
    sides, state, n = _inventory(
        msm, molecular_system, participants, structure_index, source_id
    )
    pairs, indices = _indices(sides, group_pairs, max_group_pairs)
    inverse, identity = _mapped_source(
        msm, molecular_system, model, structure_index, state, n
    )
    partitions = [[g['atom_indices'] for g in side['groups']] for side in sides]
    measure = getattr(
        msm.molecular_mechanics, 'get_non_bonded_partition_energies', None
    )
    if measure is None:
        raise RuntimeError('MolSysMT #748 is required for partition energies.')
    # Retain independent copies for the axis check even if the provider reorders its input.
    result = measure(model, *[[atoms.copy() for atoms in axis] for axis in partitions])
    _validate_provider(result, partitions, identity, structure_index, state, n)
    provider = {
        k: v
        for k, v in result.items()
        if k not in ('energies', 'selection', 'selection_2')
    }
    report = dict(
        method=_METHOD,
        schema_version='0.1',
        source_id=source_id,
        structure_index=structure_index,
        chemical_state_index=state,
        unit=_UNIT,
        status=result['status'],
        reason=result['reason'],
        sides=sides,
        software=dict(bindingmt=__version__, molsysmt=msm.__version__),
        provider=provider,
        model_identity=identity,
        particle_to_atom_indices=inverse,
        group_pairs=pairs,
        energies=None,
        totals=None,
        reported_totals=None,
        remainder=None,
        coverage=dict(
            n_group_pairs=len(partitions[0]) * len(partitions[1]),
            n_reported_pairs=len(pairs),
            max_group_pairs=max_group_pairs,
            n_atoms=n,
            n_hydrogens=sum(len(s['hydrogen_atom_indices']) for s in sides),
            mode='complete' if indices is None else 'explicit',
            **result['coverage'],
        ),
    )
    if result['status'] == 'evaluated':
        _attribute(report, result, indices)
    report['content_sha256'] = _digest(report)
    return json_copy(report, 'report')
