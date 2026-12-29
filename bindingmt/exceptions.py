"""Public BindingMT catalog exception identities.

Use this namespace to catch library-owned diagnostics. Provider exceptions and
native resource/process-control failures retain their own identities.
"""

from bindingmt._private.smonitor import (
    ArgumentError,
    BindingMTException,
    BindingMTViewerError,
    CapabilityMismatchError,
    FoldseekOutputError,
    LibraryNotFoundError,
    MMGBSAEvaluationError,
    MMGBSAInheritanceError,
    TemplatePlacementError,
    ViewerActionError,
    ViewerCapabilityError,
    ViewerInputMissingError,
    ViewerPoseCountError,
    ViewerPosePositionError,
    ViewerShapeOwnershipError,
    ViewerStateError,
    ViewerStructureCountError,
    WaterSiteOutputError,
)

__all__ = [
    'BindingMTException',
    'LibraryNotFoundError',
    'ArgumentError',
    'CapabilityMismatchError',
    'FoldseekOutputError',
    'MMGBSAInheritanceError',
    'MMGBSAEvaluationError',
    'TemplatePlacementError',
    'BindingMTViewerError',
    'ViewerPoseCountError',
    'ViewerStructureCountError',
    'ViewerInputMissingError',
    'ViewerPosePositionError',
    'ViewerShapeOwnershipError',
    'ViewerStateError',
    'ViewerCapabilityError',
    'ViewerActionError',
    'WaterSiteOutputError',
]
