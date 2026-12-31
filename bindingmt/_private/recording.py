"""Optional Recorda scope for synchronous BindingMT decisions."""

import sys

from depdigest import dep_digest

from bindingmt._private.smonitor import ArgumentError, LibraryNotFoundError
from bindingmt._version import __version__


@dep_digest('recorda')
def _recording_provider():
    import recorda

    return recorda


def record_decision(
    name, profile, requested, compute, summarize, *, inputs, parameters
):
    """Execute once and leave journal ownership and selection to Recorda."""
    provider = _recording_provider() if requested else sys.modules.get('recorda')
    boundary = getattr(provider, 'call', None)
    if not callable(boundary):
        if requested:
            raise LibraryNotFoundError(
                library='recorda',
                message=f'{name} requires recorda.call for an explicit record.',
            )
        return compute()
    with boundary(
        'bindingmt.' + name,
        profile=profile,
        return_recorda=requested,
        inputs=inputs(),
        parameters=parameters,
        implementation=dict(package='bindingmt', version=__version__),
    ) as call:
        try:
            report = compute()
        except Exception as exc:
            if call.captures_outputs:
                try:
                    rejection = dict(error_type=type(exc).__name__)
                    if isinstance(exc, ArgumentError):
                        rejection['argument'] = exc.extra.get('arg_name')
                    call.output('rejection', rejection, structured=True)
                except Exception:
                    exc.add_note('Recorda could not store the decision rejection.')
            raise
        if call.captures_outputs:
            call.output('decision', summarize(report), structured=True)
    return call.result(report)
