"""Search Domain panel widget for MolSysViewer."""

from __future__ import annotations

from typing import Any

import pyunitwizard as puw

from bindingmt._private.smonitor import ViewerActionError, ViewerStateError

from .._scene import sync_scene_state
from ..adapters.shapes import render_search_domain, set_search_domain_visibility
from ..runtime import ensure_runtime, record_event
from ._base import _PANEL_CSS, _DockingPanel

_ESM = """
export function render({ model, el }) {
  const initialState = {
    has_domain: false,
    center: [0, 0, 0],
    lengths: [0, 0, 0],
    volume: 0,
    visible: true,
    status: "idle",
  };
  let state = initialState;

  el.innerHTML = `
    <div class="bmt-panel bmt-domain-panel">
      <div class="bmt-props" id="bmt-props">
        <p class="bmt-note">No search domain loaded.</p>
      </div>
      <p class="bmt-note" id="bmt-box-description" hidden>The displayed box is an approximation of the search domain.</p>
      <div class="bmt-actions">
        <button type="button" id="bmt-domain-toggle" class="bmt-domain-action">Render Search Domain</button>
        <button type="button" id="bmt-domain-refresh">Refresh</button>
      </div>
      <p class="bmt-status" id="bmt-status" role="status" aria-atomic="true"></p>
    </div>
  `;

  const propsEl = el.querySelector("#bmt-props");
  const description = el.querySelector("#bmt-box-description");
  const toggleBtn = el.querySelector("#bmt-domain-toggle");
  const statusEl = el.querySelector("#bmt-status");

  function applyState(s) {
    state = { ...initialState, ...s };
    const supported = state.length_unit === 'angstrom' && state.volume_unit === 'angstrom**3';
    let error = state.error ?? '';
    toggleBtn.disabled = !state.has_domain || !supported;
    toggleBtn.textContent = !state.has_domain || !state.domain_available ? "Render Search Domain" :
      state.visible ? "Hide Search Domain" : "Show Search Domain";
    description.hidden = toggleBtn.disabled || !state.box_is_approximation;
    if (state.has_domain && !supported) {
      propsEl.textContent = 'Unsupported search-domain display units.';
      error = 'Expected angstrom and angstrom**3.';
    } else if (!state.has_domain) {
      propsEl.innerHTML = '<p class="bmt-note">No search domain loaded.</p>';
    } else {
      propsEl.innerHTML = `
        <dl>
          <div class="bmt-prop-row">
            <dt>Center (Å)</dt>
            <dd class="bmt-value">(${state.center[0].toFixed(2)}, ${state.center[1].toFixed(2)}, ${state.center[2].toFixed(2)})</dd>
          </div>
          <div class="bmt-prop-row">
            <dt>Size (Å)</dt>
            <dd class="bmt-value">${state.lengths[0].toFixed(2)} × ${state.lengths[1].toFixed(2)} × ${state.lengths[2].toFixed(2)}</dd>
          </div>
          <div class="bmt-prop-row">
            <dt>Volume (Å³)</dt>
            <dd class="bmt-value">${state.volume.toFixed(1)}</dd>
          </div>
        </dl>
      `;
    }
    statusEl.textContent = error;
    statusEl.classList.toggle('bmt-status--error', Boolean(error));
  }

  toggleBtn.addEventListener("click", () => {
    model.send({ type: "action", id: state.domain_available ? "toggle_domain" : "render_domain", payload: {} });
  });
  el.querySelector("#bmt-domain-refresh").addEventListener("click", () => {
    model.send({ type: "action", id: "refresh", payload: {} });
  });

  const onMessage = (msg) => {
    if (msg?.type === "state") applyState(msg.state);
  };
  const onState = () => applyState(model.get("domain") ?? {});
  model.on("msg:custom", onMessage);
  model.on("change:domain", onState);

  model.send({ type: "query", id: "viewer.context" });
  applyState(model.get("domain") ?? state);
  return () => {
    model.off("msg:custom", onMessage);
    model.off("change:domain", onState);
  };
}
"""

_CSS = """
.bmt-domain-panel .bmt-prop-row {
  display: grid;
  grid-template-columns: minmax(0, 6rem) minmax(0, 1fr);
  gap: 6px;
  padding: 4px 0;
  border-bottom: 1px solid var(--bmt-border);
  overflow-wrap: anywhere;
}
.bmt-domain-panel dt { color: var(--bmt-muted); }
.bmt-domain-panel .bmt-value { font-variant-numeric: tabular-nums; }
.bmt-domain-panel .bmt-domain-action:not(:disabled) {
  border-color: rgba(165, 180, 252, .42);
  background: rgba(129, 140, 248, .18);
}
.bmt-domain-panel .bmt-domain-action:hover:not(:disabled) {
  background: rgba(129, 140, 248, .28);
}
"""


class SearchDomainPanel(_DockingPanel):
    """Panel widget displaying search domain geometry and bounding box controls."""

    _esm: str = _ESM
    _css: str = _PANEL_CSS + _CSS
    _state_key = 'domain'

    def _handle_action(
        self, view: Any, action_id: str, payload: dict[str, Any]
    ) -> None:
        runtime = ensure_runtime(view)

        sync_scene_state(view)
        if action_id == 'toggle_domain':
            new_vis = not runtime.domain_visible
            set_search_domain_visibility(view, new_vis)
            record_event(view, 'panel_toggle_domain', visible=new_vis)
        elif action_id == 'render_domain':
            domain = runtime.search_domain
            if domain is None:
                raise ViewerStateError(
                    resource='search domain', operation='render_domain'
                )
            render_search_domain(view, domain)
            record_event(view, 'panel_render_domain')
        elif action_id != 'refresh':
            raise ViewerActionError(
                panel='search domain', action_id=action_id, operation='panel_action'
            )

    def _build_state(self, runtime: Any, view: Any) -> dict[str, Any]:
        controls = sync_scene_state(view, include_interactions=False)
        domain = runtime.search_domain
        if domain is None:
            return {
                'has_domain': False,
                'box_is_approximation': False,
                'center': [0.0, 0.0, 0.0],
                'lengths': [0.0, 0.0, 0.0],
                'volume': 0.0,
                'visible': runtime.domain_visible,
                'status': 'idle',
                'error': None,
                'length_unit': 'angstrom',
                'volume_unit': 'angstrom**3',
                **controls,
            }

        box = (
            domain.as_box_approximation()
            if hasattr(domain, 'as_box_approximation')
            else domain
        )
        c_ang = [
            float(x) for x in puw.get_value(puw.convert(box.center, to_unit='angstrom'))
        ]
        l_ang = [
            float(x)
            for x in puw.get_value(puw.convert(box.lengths, to_unit='angstrom'))
        ]
        v_ang = float(puw.get_value(puw.convert(box.volume, to_unit='angstrom**3')))

        return {
            'has_domain': True,
            'box_is_approximation': box is not domain,
            'center': c_ang,
            'lengths': l_ang,
            'volume': v_ang,
            'visible': runtime.domain_visible,
            'status': 'idle',
            'error': None,
            'length_unit': 'angstrom',
            'volume_unit': 'angstrom**3',
            **controls,
        }
