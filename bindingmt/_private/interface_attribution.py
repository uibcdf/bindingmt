"""Optional portable attribution after a completed interface comparison."""

from depdigest import dep_digest, is_installed

from bindingmt._private.interface_records import _digest
from bindingmt._private.serialization import json_copy
from bindingmt._private.smonitor.warnings import AttributionWarning, warn

_TARGET = 'bindingmt.measure_interface_changes'
_SHRAKE_RUPLEY = dict(
    id='bindingmt:shrake-rupley:1973',
    type='article',
    title='Environment and exposure to solvent of protein atoms. Lysozyme and insulin',
    authors=['Shrake, A.', 'Rupley, J. A.'],
    journal='Journal of Molecular Biology',
    year=1973,
    doi='10.1016/0022-2836(73)90011-9',
)


@dep_digest('ackredit')
def _load_provider():
    import ackredit

    return ackredit


def _track(provider, report):
    method = report['method']
    comparison = report['comparison']['method']
    context = dict(
        reference_id=report['reference_id'],
        measurement_sha256=_digest(report),
        **method['producer'],
        cutoff_nm=comparison['cutoff_nm'],
        same_axis_chain_ids=comparison['same_axis_chain_ids'],
        orientation_atom_names=comparison['orientation_atom_names'],
        contacts=comparison['contacts'],
        fit=comparison['fit'],
        surface=method['definition'],
        radius_model=method['attribution']['radius_model'],
        surface_frame=method['surface_frame'],
        region=method['region'],
        delta=method['delta'],
        probe_radius=method['probe_radius'],
        n_sphere_points=method['n_sphere_points'],
        reduction=method['reduction'],
        distance_method=method['distances'],
        hydrogens=method['hydrogens'],
        pbc=method['pbc'],
        region_status=report['region_status'],
        n_reference_pairs=len(report['reference_group_pairs']),
    )
    items = [(_SHRAKE_RUPLEY, 'scientific_criterion')]
    for name in ('BindingMT', 'MolSysMT'):
        version = method['producer'][name.lower() + '_version']
        item = dict(
            id=f'bindingmt:software:{name}:{version}',
            type='software',
            title=name,
            version=version,
        )
        items.append((item, 'executed_software'))
    with provider.capture(_TARGET, context=json_copy(context, 'context')) as run:
        with provider.scope(_TARGET):
            for item, role in items:
                provider.register_item(**json_copy(item, 'item'))
                provider.track_item(
                    item['id'],
                    used_by=_TARGET,
                    roles=[role],
                    context=json_copy(context, 'context'),
                )
    return json_copy(run.attribution.to_dict(), 'attribution')


def track_changes(report):
    """Borrow the caller's session and isolate optional failures from science."""
    try:
        if not is_installed('ackredit'):
            return dict(status='unavailable', attribution=None)
        provider = _load_provider()
        return dict(
            status='tracked',
            provider_version=provider.__version__,
            attribution=_track(provider, report),
        )
    except Exception as error:
        diagnostic = AttributionWarning(extra={'error_type': type(error).__name__})
        try:
            warn(diagnostic)
        except AttributionWarning:
            # The host promoted the same catalog event under a strict filter.
            pass
        return dict(
            status='failed',
            diagnostic=diagnostic.code,
            error_type=type(error).__name__,
            attribution=None,
        )
