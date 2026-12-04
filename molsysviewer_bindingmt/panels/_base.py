"""Docking-owned panel refresh and subscription lifetime."""

from numbers import Integral
from sys import is_finalizing
from typing import Any

from molsysviewer.addons import AddonPanelWidget
from smonitor.integrations import context_extra

from bindingmt._private.smonitor import signal

from ..runtime import ensure_runtime

_PANEL_CSS = """
.bmt-panel {
  --bmt-border: rgba(255, 255, 255, .10);
  --bmt-muted: rgba(244, 244, 245, .72);
  --bmt-accent: #a5b4fc;
  display: grid;
  gap: 8px;
  min-width: 0;
  color: #f4f4f5;
  color-scheme: dark;
  font: inherit;
  font-size: 12px;
  line-height: 1.45;
}
.bmt-panel :is(p, dl, dd) { margin: 0; }
.bmt-panel [hidden] { display: none; }
.bmt-panel .bmt-actions:not([hidden]) {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px;
  min-width: 0;
}
.bmt-panel :is(button, input) {
  box-sizing: border-box;
  min-width: 0;
  min-height: 26px;
  max-width: 100%;
  color: inherit;
  font: inherit;
  border: 1px solid var(--bmt-border);
  border-radius: 6px;
}
.bmt-panel button {
  padding: 4px 8px;
  background: rgba(255, 255, 255, .06);
  font-size: 11px;
  font-weight: 600;
  cursor: pointer;
}
.bmt-panel button:hover:not(:disabled) { background: rgba(255, 255, 255, .12); }
.bmt-panel button:disabled, .bmt-panel input:disabled { opacity: .5; }
.bmt-panel button:disabled { cursor: default; }
.bmt-panel input { background: rgba(0, 0, 0, .28); }
.bmt-panel :focus-visible {
  outline: 2px solid var(--bmt-accent);
  outline-offset: 1px;
}
.bmt-panel :is(.bmt-note, .bmt-status) {
  color: var(--bmt-muted);
  font-size: 11px;
  overflow-wrap: anywhere;
}
.bmt-panel .bmt-note:empty { display: none; }
.bmt-panel .bmt-status:empty {
  position: absolute;
  width: 1px;
  height: 1px;
  overflow: hidden;
  clip-path: inset(50%);
}
.bmt-panel .bmt-status--error { color: #fca5a5; }
.bmt-panel input[aria-invalid="true"] { border-color: #fca5a5; }
"""


class _DockingPanel(AddonPanelWidget):
    _state_key: str
    _bound_view: Any = None
    _frame_subscription: bool = False

    def on_mount(self, view: Any) -> None:
        if self._bound_view is not view:
            self._detach()
            self._bound_view = view
            ensure_runtime(view)._panels.add(self)
            if callable(getattr(view, 'on_frame_change', None)) and callable(
                getattr(view, 'off_frame_change', None)
            ):
                view.on_frame_change(self._frame_changed)
                self._frame_subscription = True
        self._refresh()

    def _detach(self) -> None:
        view = self._bound_view
        if view is not None:
            if self._frame_subscription:
                view.off_frame_change(self._frame_changed)
            ensure_runtime(view)._panels.discard(self)
        self._bound_view = None
        self._frame_subscription = False

    def on_unmount(self, view: Any) -> None:
        self._detach()

    def close(self) -> None:
        self._detach()
        super().close()

    def __del__(self) -> None:
        # The inherited finalizer calls close(), whose viewer API needs imports.
        if not is_finalizing():
            super().__del__()

    def _frame_changed(self, event: dict[str, Any]) -> None:
        if self._bound_view is None:
            return
        index = event.get('frame')
        if event.get('event') != 'frame_changed' or isinstance(index, bool):
            return
        if isinstance(index, Integral):
            runtime = ensure_runtime(self._bound_view)
            if runtime.result is not None and runtime.interaction_binding is None:
                runtime.active_pose_rank = int(index) + 1
            self._refresh()

    def handle_action(self, view: Any, action_id: str, payload: dict[str, Any]) -> None:
        try:
            self._apply_action(view, action_id, payload)
            self._refresh(view=view)
        except Exception as exc:
            self._refresh(exc, view=view)

    @signal(
        tags=['addon', 'viewer', 'action'],
        extra_factory=lambda args, kwargs: context_extra(
            provider='molsysviewer', operation='panel_action'
        ),
    )
    def _apply_action(self, view: Any, action_id: str, payload: dict[str, Any]) -> None:
        self._handle_action(view, action_id, payload)

    @signal(
        tags=['addon', 'viewer', 'inspection'],
        extra_factory=lambda args, kwargs: context_extra(
            provider='molsysviewer', operation='read_panel_state'
        ),
    )
    def _read_state(self, view: Any) -> dict[str, Any]:
        return self._build_state(ensure_runtime(view), view)

    def _refresh(
        self, error: Exception | str | None = None, *, view: Any = None
    ) -> None:
        view = self._bound_view if view is None else view
        if view is None:
            return
        try:
            state = self._read_state(view)
        except Exception as exc:
            state = dict(getattr(self, '_last_state', {}))
            state.update(domain_available=False, reference_available=False)
            if ensure_runtime(view).interaction_binding is not None:
                state.update(
                    interaction_geometry_available=False,
                    interaction_geometry_reason=str(exc),
                    interaction_analyses=[],
                )
                if 'poses' in state:
                    state['poses'] = [
                        {
                            **row,
                            'geometry_available': False,
                            'geometry_reason': str(exc),
                        }
                        for row in state['poses']
                    ]
            error = exc if error is None else error
        state['error_code'] = None
        if error is not None:
            state.update(
                status='error',
                error=str(error),
                error_code=getattr(error, 'code', None),
            )
        self._last_state = state
        self.set_state({self._state_key: state})
        self.push_state(state)
