"""Measure a supplied series of two-chain structures on one original atom axis."""

from dataclasses import dataclass

from argdigest import arg_digest
from depdigest import dep_digest

from bindingmt._private.interface_burial import area_values
from bindingmt._private.interface_records import _require
from bindingmt._private.serialization import json_copy
from bindingmt._private.smonitor import signal
from bindingmt.interface_changes import measure_interface_changes


def _occurrences(source_id, declarations, count):
    _require(
        isinstance(source_id, str) and source_id.strip(),
        'source_id',
        'Name the input series.',
    )
    if not declarations:
        return [
            dict(occurrence_id=f'{source_id}/{i}', structure_index=i)
            for i in range(count)
        ]
    _require(
        len(declarations) == count,
        'occurrences',
        'Declare one occurrence per input structure.',
    )
    indexed = {}
    used = set()
    for row in json_copy(declarations, 'occurrences'):
        _require(
            isinstance(row, dict)
            and set(row) <= {'structure_index', 'occurrence_id', 'metadata'}
            and isinstance(row.get('metadata', {}), dict),
            'occurrences',
            'Use occurrence_id, structure_index and optional JSON metadata.',
        )
        key = row.get('occurrence_id')
        index = row.get('structure_index')
        _require(
            isinstance(key, str)
            and key.strip()
            and key not in used
            and type(index) is int
            and 0 <= index < count
            and index not in indexed,
            'occurrences',
            'Require distinct nonempty IDs and the complete original structure axis.',
        )
        used.add(key)
        indexed[index] = row
    return [indexed[i] for i in range(count)]


def _row(occurrence, changes):
    key = occurrence['occurrence_id']
    model = changes['comparison']['models'][key]
    result = changes['measurements'][key]
    diff = model['vs_reference']
    orientation = model['orientation']
    surface = result['surface']
    values = surface and surface['values']
    delta = surface and surface['delta']
    return dict(
        occurrence_id=key,
        structure_index=occurrence['structure_index'],
        is_reference=key == changes['reference_id'],
        status=result['status'],
        reason=result['reason']['code'] if result['reason'] else None,
        n_contacts=len(model['contacts']['pairs']) if diff is not None else None,
        n_lost=len(diff['lost']) if diff is not None else None,
        n_gained=len(diff['gained']) if diff is not None else None,
        contact_retention=diff['retention']['value'] if diff is not None else None,
        b_after_fit_a_rmsd_nm=orientation['B_after_fit_A']['rmsd_nm']
        if orientation
        else None,
        a_after_fit_b_rmsd_nm=orientation['A_after_fit_B']['rmsd_nm']
        if orientation
        else None,
        mean_side_burial_nm2=float(area_values(values['mean_side']))
        if values
        else None,
        delta_mean_side_burial_nm2=float(area_values(delta['mean_side']))
        if delta
        else None,
    )


def _persistence(changes):
    """Include reference-only losses while counting proposals exactly once."""
    comparison = changes['comparison']
    base = changes['reference_id']
    assessed = [key for key in comparison['all_models']['evaluated_ids'] if key != base]
    pairs = []
    for item in comparison['all_models']['support']:
        present = [key for key in item['present_ids'] if key != base]
        # The same-axis comparator admits whole maps only.
        _require(
            not item['unassessable_ids'],
            'molecular_system',
            'Require complete group maps.',
        )
        pairs.append(
            dict(
                group_pair=item['pair'],
                in_reference=base in item['present_ids'],
                present_ids=present,
                numerator=len(present),
                denominator=len(assessed),
                fraction=len(present) / len(assessed) if assessed else None,
            )
        )
    return dict(
        evaluated_ids=assessed,
        unavailable_ids=comparison['all_models']['unavailable_ids'],
        pairs=pairs,
    )


@dataclass(frozen=True, repr=False)
class InterfaceEnsembleAnalysis:
    """Detached result of analyze_interface_ensemble. All views are independent copies."""

    _data: dict

    @classmethod
    def _from_measurements(cls, source_id, occurrences, provenance, changes):
        return cls(
            dict(
                schema_version='0.1',
                source_id=source_id,
                provenance=provenance,
                occurrences=occurrences,
                reference_id=changes['reference_id'],
                rows=[_row(row, changes) for row in occurrences],
                contact_persistence=_persistence(changes),
                changes=changes,
            ),
        )

    @property
    def rows(self):
        """One row per original structure, including the explicit baseline."""
        return json_copy(self._data['rows'], 'rows')

    def summary(self):
        """Count contact coverage independently of successful surface comparisons."""
        contacts = self._data['contact_persistence']
        return dict(
            source_id=self._data['source_id'],
            reference_id=self._data['reference_id'],
            n_structures=len(self._data['rows']),
            n_proposals=len(self._data['rows']) - 1,
            n_evaluated_contacts=len(contacts['evaluated_ids']),
            n_unavailable=len(contacts['unavailable_ids']),
            n_surface_deltas=sum(
                not row['is_reference']
                and row['delta_mean_side_burial_nm2'] is not None
                for row in self._data['rows']
            ),
        )

    def get_contact_persistence(self):
        """Unweighted contact fractions among evaluated proposals, excluding the baseline."""
        return json_copy(self._data['contact_persistence'], 'contact_persistence')

    @arg_digest(config='bindingmt._argdigest')
    def get_observation(self, occurrence_id):
        """Return one input's links, contact comparison and mapped distance and area records."""
        changes = self._data['changes']
        _require(
            occurrence_id in changes['measurements'],
            'occurrence_id',
            'Choose an ID in this series.',
        )
        item = next(
            entry
            for entry in self._data['occurrences']
            if entry['occurrence_id'] == occurrence_id
        )
        return json_copy(
            dict(
                occurrence=item,
                reference_id=changes['reference_id'],
                comparison=changes['comparison']['models'][occurrence_id],
                measurement=changes['measurements'][occurrence_id],
                reference_group_pairs=changes['reference_group_pairs'],
                region=changes['region'],
            ),
            'observation',
        )

    @dep_digest('pandas')
    def to_dataframe(self):
        """Return the scalar rows as a fresh pandas table with explicit unit suffixes."""
        import pandas as pd

        return pd.DataFrame.from_records(self.rows)

    def to_dict(self):
        """Export the original per-structure evidence, occurrence links and provenance."""
        return json_copy(self._data, 'report')


@signal(tags=['api', 'interface', 'ensemble'])
@arg_digest(config='bindingmt._argdigest')
def analyze_interface_ensemble(
    molecular_system,
    *,
    source_id,
    reference_structure_index,
    same_axis_chain_ids,
    cutoff,
    probe_radius,
    n_sphere_points,
    occurrences=(),
    provenance=None,
    max_structures=32,
    max_dense_pairs=65536,
    max_surface_evaluations=20_000_000,
    max_grid_cells=8_000_000,
    track_attribution=False,
):
    """Measure an already generated series of two fixed protein partners.

    Supply one native MolSys with a common chemical state and atom axis.
    The reference is an explicit structure in that series. The caller owns
    preparation, proposals and scientific selection. Optional occurrences
    bind stable IDs and JSON metadata to original structure indices.
    Supply JSON provenance for the source series separately.

    The profile of measure_interface_changes applies to each structure.
    The structure limit bounds the entire series. Other limits are per
    structure. Contact persistence excludes the declared reference. An
    evaluated empty structure contributes to the denominator. Missing
    geometry contributes no observation. No time or population is inferred.
    """
    import molsysmt as msm

    _require(
        msm.get_form(molecular_system) == 'molsysmt.MolSys',
        'molecular_system',
        'Supply a native MolSys.',
    )
    count = msm.get(molecular_system, n_structures=True)
    _require(
        count is not None and 0 < count <= max_structures,
        'max_structures',
        'Require a nonempty series within the structure budget.',
    )
    _require(
        reference_structure_index < count,
        'reference_structure_index',
        'Choose an original structure index.',
    )
    _require(
        msm.get(molecular_system, n_chemical_states=True) == 1,
        'molecular_system',
        'Supply one chemical state across the series.',
    )
    states = msm.get(molecular_system, structure_chemical_state_index=True)
    _require(
        states is not None and list(states) == [0] * count,
        'molecular_system',
        'Require the original state association of every frame.',
    )
    axis = _occurrences(source_id, occurrences, count)
    context = json_copy(provenance, 'provenance')
    models = {}
    for item in axis:
        index = item['structure_index']
        item['chemical_state_index'] = int(states[index])
        frame = msm.extract(molecular_system, structure_indices=[index])
        models[item['occurrence_id']] = dict(molecular_system=frame)
    changes = measure_interface_changes(
        models,
        reference_id=axis[reference_structure_index]['occurrence_id'],
        same_axis_chain_ids=same_axis_chain_ids,
        cutoff=cutoff,
        probe_radius=probe_radius,
        n_sphere_points=n_sphere_points,
        max_dense_pairs=max_dense_pairs,
        max_surface_evaluations=max_surface_evaluations,
        max_grid_cells=max_grid_cells,
        track_attribution=track_attribution,
    )
    return InterfaceEnsembleAnalysis._from_measurements(
        source_id, axis, context, changes
    )
