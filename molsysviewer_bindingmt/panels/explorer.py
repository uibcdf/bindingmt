"""Docking Explorer panel widget for MolSysViewer."""

from __future__ import annotations

from collections.abc import Mapping
from numbers import Integral
from typing import Any

from bindingmt._private.smonitor import ViewerActionError, ViewerPosePositionError

from .._presentation import pose_record
from .._scene import saved_pose_frames, sync_scene_state
from ..adapters.complex import set_active_pose, set_reference_visibility
from ..adapters.shapes import set_search_domain_visibility
from ..runtime import ensure_runtime, record_event
from ._base import _PANEL_CSS, _DockingPanel

_ESM = """
export function render({ model, el }) {
  const initialState = {
    result_loaded: false,
    ranking_score_name: null,
    n_poses: 0,
    active_index: null,
    poses: [],
    domain_visible: true,
    reference_visible: true,
    has_reference: false,
    has_domain: false,
    comparison_note: "RMSD unavailable: no recorded comparison is bound.",
    status: "idle",
    error: null,
  };
  const compactUnits = new Map([
    ["kilocalorie / mole", "kcal/mol"],
    ["kilojoule / mole", "kJ/mol"],
  ]);
  let state = initialState;
  let rowsKey = null;
  let inspectedButton = null;

  el.innerHTML = `
    <div class="bmt-panel bmt-explorer-panel">
      <div class="bmt-actions" id="bmt-pose-navigation" role="group" aria-label="Pose navigation" hidden>
        <button type="button" id="bmt-prev" title="Previous pose">Previous</button>
        <label class="bmt-pose-display">
          <span>Pose position</span>
          <input class="bmt-input" type="number" id="bmt-pose-input" min="1" step="1">
        </label>
        <button type="button" id="bmt-next" title="Next pose">Next</button>
        <span class="bmt-count" id="bmt-pose-count">0 poses</span>
      </div>
      <p class="bmt-status bmt-status--error" id="bmt-position-feedback" role="status"></p>
      <p class="bmt-status" id="bmt-status" role="status" aria-atomic="true"></p>

      <section class="bmt-inspector" aria-label="Active pose" id="bmt-active-pose" hidden>
        <strong>Active pose</strong>
        <dl class="bmt-pose-identity" aria-live="polite" aria-atomic="true">
          <div><dt>Position</dt><dd id="bmt-active-position"></dd></div>
          <div><dt>Pose ID</dt><dd id="bmt-active-id"></dd></div>
          <div><dt>Rank</dt><dd id="bmt-active-rank"></dd></div>
        </dl>
        <section class="bmt-coverage" aria-label="Saved interaction coverage" hidden>
          <p class="bmt-note" id="bmt-interaction-note"></p>
          <ul id="bmt-interaction-analyses"></ul>
        </section>
      </section>

      <p class="bmt-empty bmt-inspector" id="bmt-empty" tabindex="-1" hidden></p>
      <div class="bmt-table-container" role="region" aria-label="Docking poses" tabindex="0" hidden>
        <table class="bmt-table" id="bmt-table">
          <thead>
            <tr>
              <th scope="col">Position</th>
              <th scope="col">Pose ID</th>
              <th scope="col">Rank</th>
              <th scope="col">Scores</th>
            </tr>
          </thead>
          <tbody id="bmt-tbody"></tbody>
        </table>
      </div>

      <section class="bmt-inspector" aria-label="Pose score details" id="bmt-score-inspector" hidden>
        <div class="bmt-inspector-heading">
          <strong id="bmt-score-heading" tabindex="-1"></strong>
          <button type="button" id="bmt-score-close" aria-label="Close score details">Close</button>
        </div>
        <div id="bmt-score-values"></div>
      </section>

      <section class="bmt-view-controls" aria-label="Scene display">
        <div class="bmt-actions">
          <button type="button" id="bmt-toggle-box">Show Search Domain</button>
          <button type="button" id="bmt-toggle-ref">Show Reference</button>
          <button type="button" id="bmt-refresh">Refresh</button>
        </div>
        <p class="bmt-note" id="bmt-view-availability"></p>
        <p class="bmt-note" id="bmt-comparison-note"></p>
      </section>
    </div>
  `;

  const countEl = el.querySelector("#bmt-pose-count");
  const navigation = el.querySelector("#bmt-pose-navigation");
  const prevBtn = el.querySelector("#bmt-prev");
  const nextBtn = el.querySelector("#bmt-next");
  const poseInput = el.querySelector("#bmt-pose-input");
  const positionFeedback = el.querySelector("#bmt-position-feedback");
  const activePose = el.querySelector("#bmt-active-pose");
  const activePosition = el.querySelector("#bmt-active-position");
  const activeId = el.querySelector("#bmt-active-id");
  const activeRank = el.querySelector("#bmt-active-rank");
  const emptyEl = el.querySelector("#bmt-empty");
  const tableRegion = el.querySelector(".bmt-table-container");
  const tbodyEl = el.querySelector("#bmt-tbody");
  const scoreInspector = el.querySelector("#bmt-score-inspector");
  const scoreHeading = el.querySelector("#bmt-score-heading");
  const scoreValues = el.querySelector("#bmt-score-values");
  const toggleBoxBtn = el.querySelector("#bmt-toggle-box");
  const toggleRefBtn = el.querySelector("#bmt-toggle-ref");
  const statusEl = el.querySelector("#bmt-status");
  const refreshBtn = el.querySelector("#bmt-refresh");
  const comparisonEl = el.querySelector("#bmt-comparison-note");
  const viewAvailability = el.querySelector("#bmt-view-availability");
  const interactionCoverage = el.querySelector(".bmt-coverage");
  const interactionNote = el.querySelector("#bmt-interaction-note");
  const interactionAnalyses = el.querySelector("#bmt-interaction-analyses");

  function showPositionFeedback(message) {
    positionFeedback.textContent = message;
    if (message) poseInput.setAttribute("aria-invalid", "true");
    else poseInput.removeAttribute("aria-invalid");
  }

  function closeScores(restoreFocus = false) {
    const trigger = inspectedButton;
    inspectedButton = null;
    trigger?.setAttribute("aria-expanded", "false");
    scoreInspector.hidden = true;
    scoreValues.replaceChildren();
    if (restoreFocus) trigger?.focus();
  }

  function showScores(pose, trigger) {
    if (trigger === inspectedButton) {
      closeScores(true);
      return;
    }
    closeScores();
    inspectedButton = trigger;
    trigger.setAttribute("aria-expanded", "true");
    scoreHeading.textContent = `Scores for pose at position ${pose.position}`;
    for (const score of pose.scores) {
      const details = document.createElement("details");
      const summary = document.createElement("summary");
      summary.textContent = `${score.name} = ${score.value} (${score.unit ?? 'unit unknown'})`;
      details.appendChild(summary);
      if (score.definition) {
        const definition = score.definition;
        const fields = document.createElement("dl");
        fields.className = "bmt-score-definition";
        for (const [label, value] of [
          ["Method", definition.method], ["Version", definition.method_version],
          ["Component", definition.component], ["Kind", definition.kind],
          ["Preferred direction", definition.preferred_direction ?? "Undeclared"],
          ["Schema version", definition.schema_version],
          ["Comparison context", JSON.stringify(definition.context)],
        ]) {
          const term = document.createElement("dt");
          const description = document.createElement("dd");
          term.textContent = label;
          description.textContent = value;
          fields.append(term, description);
        }
        details.appendChild(fields);
      } else {
        const note = document.createElement("p");
        note.className = "bmt-note";
        note.textContent = "Score meaning undeclared.";
        details.appendChild(note);
      }
      scoreValues.appendChild(details);
    }
    scoreInspector.hidden = false;
    scoreHeading.focus();
  }

  function createRow(pose) {
    const row = document.createElement("tr");
    row.className = "bmt-row";
    row.dataset.index = pose.index;
    const position = row.insertCell();
    if (pose.geometry_available !== false) {
      const button = document.createElement("button");
      button.type = "button";
      button.className = "bmt-pose-action";
      button.textContent = pose.position;
      button.setAttribute("aria-label", "Show pose at position " + pose.position);
      position.appendChild(button);
      row.addEventListener("click", event => {
        if (!event.target.closest(".bmt-score-action")) {
          model.send({ type: "action", id: "set_pose", payload: { index: pose.index } });
        }
      });
    } else {
      row.classList.add("bmt-row--unavailable");
      position.title = pose.geometry_reason;
      position.textContent = pose.position;
      const unavailable = document.createElement("small");
      unavailable.className = "bmt-pose-unavailable";
      unavailable.textContent = "Geometry unavailable";
      position.appendChild(unavailable);
    }
    const poseId = row.insertCell();
    poseId.className = "bmt-pose-id";
    poseId.textContent = pose.pose_id ?? "Unavailable";
    row.insertCell().textContent = pose.rank ?? "Unassigned";

    const scores = row.insertCell();
    if (!pose.scores.length) {
      scores.textContent = "Unavailable";
      return row;
    }
    const lead = pose.scores.find(score => score.name === state.ranking_score_name)
      ?? (pose.scores.length === 1 ? pose.scores[0] : null);
    const unit = compactUnits.get(lead?.unit) ?? lead?.unit ?? "unit unknown";
    const action = document.createElement("button");
    action.type = "button";
    action.className = "bmt-score-action";
    action.textContent = lead
      ? `${lead.name} = ${lead.value.toFixed(2)} (${unit})`
      : `${pose.scores.length} named scores`;
    action.setAttribute("aria-label",
      `${action.textContent}. Inspect scores for pose at position ${pose.position}`);
    action.setAttribute("aria-expanded", "false");
    action.addEventListener("click", () => showScores(pose, action));
    scores.appendChild(action);
    return row;
  }

  function updateRows(poses, focused) {
    const key = JSON.stringify([state.ranking_score_name, poses]);
    if (key !== rowsKey) {
      rowsKey = key;
      const focusInRows = tbodyEl.contains(focused);
      const focusInInspector = scoreInspector.contains(focused);
      const oldAction = focusInInspector ? inspectedButton : focused;
      const actionClass = oldAction?.classList.contains("bmt-score-action")
        ? ".bmt-score-action" : ".bmt-pose-action";
      const rowIndex = oldAction?.closest("tr")?.dataset.index;
      closeScores();
      const rows = document.createDocumentFragment();
      for (const pose of poses) rows.appendChild(createRow(pose));
      tbodyEl.replaceChildren(rows);
      if (focusInRows || focusInInspector) {
        const target = tbodyEl.querySelector(`[data-index="${rowIndex}"] ${actionClass}`);
        (target ?? (poses.length ? tableRegion : emptyEl)).focus({ preventScroll: true });
      }
    }
    for (const row of tbodyEl.rows) {
      const current = Number(row.dataset.index) === state.active_index;
      row.classList.toggle("bmt-row--active", current);
      const control = row.querySelector(".bmt-pose-action");
      if (current) control?.setAttribute("aria-current", "true");
      else control?.removeAttribute("aria-current");
    }
  }

  function applyState(s) {
    const previousIndex = state.active_index;
    const focused = el.ownerDocument.activeElement;
    state = { ...initialState, ...s };

    countEl.textContent = `${state.n_poses} pose${state.n_poses === 1 ? '' : 's'}`;
    poseInput.max = state.n_poses || 1;
    const poses = state.poses ?? [];
    navigation.hidden = poses.length === 0;
    tableRegion.hidden = poses.length === 0;
    emptyEl.hidden = poses.length !== 0;
    emptyEl.textContent = state.result_loaded
      ? "This docking result contains no poses."
      : "No docking result loaded. Open an H5BDM file or display a docking result.";
    const selected = poses[state.active_index];
    activePose.hidden = !selected;
    for (const [field, value] of [
      [activePosition, selected?.position ?? ""],
      [activeId, selected?.pose_id ?? "Unavailable"],
      [activeRank, selected?.rank ?? "Unassigned"],
    ]) {
      if (field.textContent !== String(value)) field.textContent = value;
    }
    const limitedGeometry = poses.some(p => p.geometry_available !== undefined);
    const availablePoses = poses.filter(p => p.geometry_available !== false);
    poseInput.disabled = !state.n_poses || (limitedGeometry && availablePoses.length <= 1);
    if (focused !== poseInput || poseInput.disabled || previousIndex !== state.active_index || state.status === "error") {
      poseInput.value = state.active_index === null ? '' : state.active_index + 1;
      showPositionFeedback("");
    }

    prevBtn.disabled = state.active_index === null || !availablePoses.some(p => p.index < state.active_index);
    nextBtn.disabled = state.active_index === null || !availablePoses.some(p => p.index > state.active_index);
    toggleRefBtn.disabled = !state.reference_available;
    toggleRefBtn.title = state.reference_reason ?? '';
    toggleBoxBtn.disabled = !state.domain_available;
    toggleBoxBtn.title = state.domain_reason ?? '';
    viewAvailability.textContent = state.n_poses ? [
      toggleBoxBtn.disabled ? (state.has_domain
        ? "Use Search Domain to display the saved box." : "No search domain is loaded.") : null,
      toggleRefBtn.disabled ? "No reference ligand is displayed in this scene." : null,
    ].filter(Boolean).join(" ") : "";
    comparisonEl.textContent = state.n_poses ? state.comparison_note : "";
    interactionNote.textContent = state.saved_geometry_note ?? (limitedGeometry
      ? (state.interaction_geometry_available
        ? `Geometry is loaded for position ${state.active_index + 1}. Other poses remain listed.`
        : (state.interaction_geometry_reason ?? ""))
      : '');
    interactionAnalyses.replaceChildren();
    if (limitedGeometry) {
      (state.interaction_analyses ?? []).forEach(analysis => {
        const line = document.createElement('li');
        const coverage = !analysis.available ? 'unavailable'
          : (!analysis.evaluated ? 'not evaluated'
          : `evaluated, ${analysis.n_occurrences} observation${analysis.n_occurrences === 1 ? '' : 's'}`);
        line.textContent = `${analysis.name}: ${coverage}`;
        interactionAnalyses.appendChild(line);
      });
    }
    interactionCoverage.hidden = !interactionNote.textContent && !interactionAnalyses.childElementCount;
    interactionAnalyses.hidden = !interactionAnalyses.childElementCount;

    toggleBoxBtn.textContent = state.domain_available && state.domain_visible ? "Hide Search Domain" : "Show Search Domain";
    toggleRefBtn.textContent = state.reference_available && state.reference_visible ? "Hide Reference" : "Show Reference";

    updateRows(poses, focused);
    if (!poses.length && navigation.contains(focused)) emptyEl.focus({ preventScroll: true });

    if (state.status === "error" && state.error) {
      statusEl.textContent = `Error: ${state.error}`;
      statusEl.className = "bmt-status bmt-status--error";
    } else {
      statusEl.textContent = "";
      statusEl.className = "bmt-status";
    }
  }

  prevBtn.addEventListener("click", () => {
    model.send({ type: "action", id: "prev_pose", payload: {} });
  });

  nextBtn.addEventListener("click", () => {
    model.send({ type: "action", id: "next_pose", payload: {} });
  });
  el.querySelector("#bmt-score-close").addEventListener("click", () => closeScores(true));

  poseInput.addEventListener("change", () => {
    const val = Number(poseInput.value);
    if (!Number.isInteger(val) || val < 1 || val > state.n_poses) {
      showPositionFeedback("Enter a pose position from 1 to " + state.n_poses + ".");
      return;
    }
    if (state.poses?.[val - 1]?.geometry_available === false) {
      showPositionFeedback("Pose " + val + " has no saved geometry.");
      return;
    }
    showPositionFeedback("");
    model.send({ type: "action", id: "set_pose", payload: { index: val - 1 } });
  });

  toggleBoxBtn.addEventListener("click", () => {
    model.send({ type: "action", id: "toggle_search_domain", payload: {} });
  });

  toggleRefBtn.addEventListener("click", () => {
    model.send({ type: "action", id: "toggle_reference", payload: {} });
  });
  refreshBtn.addEventListener("click", () => {
    model.send({ type: "action", id: "refresh", payload: {} });
  });

  const onMessage = (msg) => {
    if (msg?.type === "state") applyState(msg.state);
  };
  model.on("msg:custom", onMessage);
  const onState = () => applyState(model.get("explorer") ?? {});
  model.on("change:explorer", onState);

  model.send({ type: "query", id: "viewer.context" });
  applyState(model.get("explorer") ?? state);
  return () => {
    model.off("msg:custom", onMessage);
    model.off("change:explorer", onState);
  };
}
"""

_CSS = """
.bmt-explorer-panel .bmt-count { margin-inline-start: auto; color: var(--bmt-muted); }
.bmt-explorer-panel .bmt-pose-display {
  display: inline-flex;
  align-items: center;
  gap: 6px;
}
.bmt-explorer-panel .bmt-input { width: 4rem; padding: 3px 6px; text-align: center; }
.bmt-explorer-panel .bmt-inspector {
  padding: 8px;
  border-radius: 8px;
  background: rgba(0, 0, 0, .18);
  overflow-wrap: anywhere;
}
.bmt-explorer-panel section.bmt-inspector:not([hidden]),
.bmt-explorer-panel .bmt-view-controls {
  display: grid;
  min-width: 0;
  gap: 6px;
}
.bmt-explorer-panel .bmt-inspector-heading {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 6px;
}
.bmt-explorer-panel .bmt-pose-identity {
  display: flex;
  flex-wrap: wrap;
  gap: 4px 12px;
}
.bmt-explorer-panel .bmt-pose-identity > div {
  display: block;
  min-width: 0;
}
.bmt-explorer-panel :is(.bmt-pose-identity, .bmt-score-definition) :is(dt, dd) {
  display: block;
  float: none;
  width: auto;
  margin: 0;
}
.bmt-explorer-panel :is(.bmt-pose-identity, .bmt-score-definition) dt {
  color: var(--bmt-muted);
  font-size: 11px;
}
.bmt-explorer-panel .bmt-pose-identity dt { white-space: nowrap; }
.bmt-explorer-panel #bmt-score-values > details { padding: 4px 0; }
.bmt-explorer-panel #bmt-score-values > details + details {
  border-top: 1px solid var(--bmt-border);
}
.bmt-explorer-panel #bmt-score-values summary {
  cursor: pointer;
  min-height: 22px;
  font-variant-numeric: tabular-nums;
}
.bmt-explorer-panel .bmt-score-definition {
  display: grid;
  grid-template-columns: minmax(0, 7rem) minmax(0, 1fr);
  gap: 2px 6px;
}
.bmt-explorer-panel .bmt-coverage {
  border-inline-start: 2px solid var(--bmt-border);
  padding-inline-start: 8px;
}
.bmt-explorer-panel .bmt-coverage ul { margin: 4px 0 0; padding-inline-start: 16px; }
.bmt-explorer-panel .bmt-table-container {
  min-width: 0;
  max-height: 14rem;
  overflow: auto;
  border: 1px solid var(--bmt-border);
  border-radius: 6px;
}
.bmt-explorer-panel .bmt-table-container:focus-visible { outline-offset: -2px; }
.bmt-explorer-panel table {
  width: 100%;
  border-collapse: collapse;
  font-size: 11px;
  font-variant-numeric: tabular-nums;
  overflow-wrap: anywhere;
}
.bmt-explorer-panel :is(th, td) { padding: 4px 6px; text-align: left; vertical-align: top; }
.bmt-explorer-panel :is(th, .bmt-pose-id) { white-space: nowrap; }
.bmt-explorer-panel th { background: rgba(255, 255, 255, .06); }
.bmt-explorer-panel td { border-top: 1px solid var(--bmt-border); }
.bmt-explorer-panel .bmt-row:not(.bmt-row--unavailable) { cursor: pointer; }
.bmt-explorer-panel .bmt-row:not(.bmt-row--unavailable, .bmt-row--active):hover {
  background: rgba(255, 255, 255, .06);
}
.bmt-explorer-panel .bmt-row--active { background: rgba(165, 180, 252, .10); }
.bmt-explorer-panel .bmt-row--active > td:first-child {
  box-shadow: inset 2px 0 var(--bmt-accent);
}
.bmt-explorer-panel .bmt-pose-action { min-width: 2rem; }
.bmt-explorer-panel .bmt-score-action { text-align: left; overflow-wrap: anywhere; }
.bmt-explorer-panel :is(.bmt-pose-unavailable, .bmt-empty) { color: var(--bmt-muted); }
.bmt-explorer-panel .bmt-pose-unavailable { display: block; }
"""


class DockingExplorerPanel(_DockingPanel):
    """Panel widget for browsing candidate poses, scores, and reference comparison."""

    _esm: str = _ESM
    _css: str = _PANEL_CSS + _CSS
    _state_key = 'explorer'

    def _handle_action(
        self, view: Any, action_id: str, payload: dict[str, Any]
    ) -> None:
        runtime = ensure_runtime(view)

        sync_scene_state(view)
        if action_id == 'set_pose':
            if 'index' in payload and 'rank' not in payload:
                index = payload['index']
                if isinstance(index, bool) or not isinstance(index, Integral):
                    raise ViewerPosePositionError(
                        arg_name='index', position=index, operation='panel_action'
                    )
                position = int(index) + 1
            elif 'rank' in payload and 'index' not in payload:
                # Retain the old one-based position message for callers.
                position = payload['rank']
            else:
                raise ViewerPosePositionError(
                    arg_name='index/rank', operation='panel_action'
                )
            set_active_pose(view, position)
            record_event(view, 'panel_set_pose', index=runtime.active_pose_index)

        elif (
            action_id in ('prev_pose', 'next_pose')
            and runtime.saved_pose_frames is not None
        ):
            current = runtime.active_pose_rank
            ranks = [index + 1 for index in saved_pose_frames(view)]
            if action_id == 'prev_pose':
                rank = max((rank for rank in ranks if rank < current), default=current)
            else:
                rank = min((rank for rank in ranks if rank > current), default=current)
            if rank != current:
                set_active_pose(view, rank)
                record_event(view, f'panel_{action_id}', rank=rank)

        elif action_id == 'prev_pose':
            new_rank = max(1, runtime.active_pose_rank - 1)
            set_active_pose(view, new_rank)
            record_event(view, 'panel_prev_pose', rank=new_rank)

        elif action_id == 'next_pose':
            max_rank = len(runtime.result.poses) if runtime.result else 1
            new_rank = min(max_rank, runtime.active_pose_rank + 1)
            set_active_pose(view, new_rank)
            record_event(view, 'panel_next_pose', rank=new_rank)

        elif action_id == 'toggle_search_domain':
            new_vis = not runtime.domain_visible
            set_search_domain_visibility(view, new_vis)
            record_event(view, 'panel_toggle_search_domain', visible=new_vis)

        elif action_id == 'toggle_reference':
            new_vis = not runtime.reference_visible
            set_reference_visibility(view, new_vis)
            record_event(view, 'panel_toggle_reference', visible=new_vis)

        elif action_id != 'refresh':
            raise ViewerActionError(
                panel='docking explorer', action_id=action_id, operation='panel_action'
            )

    def _build_state(self, runtime: Any, view: Any) -> dict[str, Any]:
        controls = sync_scene_state(view)
        result = runtime.result
        poses = result.poses if result is not None else []
        policy = result.provenance.get('ranking_policy') if result is not None else None
        score_name = (
            policy.get('score_name')
            if isinstance(policy, Mapping) and isinstance(policy.get('ascending'), bool)
            else None
        )
        index = runtime.active_pose_index

        records = [pose_record(pose, idx) for idx, pose in enumerate(poses)]
        if runtime.saved_pose_frames is not None:
            frames = saved_pose_frames(view)
            if len(frames) < len(poses):
                controls['saved_geometry_note'] = (
                    f'Geometry is available for {len(frames)} of {len(poses)} saved poses.'
                )
                for record in records:
                    available = record['index'] in frames
                    record.update(
                        geometry_available=available,
                        geometry_reason=None
                        if available
                        else 'No saved geometry is loaded for this pose.',
                    )
        elif runtime.interaction_binding is not None:
            for record in records:
                available = (
                    controls['interaction_geometry_available']
                    and record['index'] == runtime.interaction_binding.pose_index
                )
                record.update(
                    geometry_available=available,
                    geometry_reason=None
                    if available
                    else 'This view has no loaded geometry for this pose.',
                )
        return {
            'result_loaded': result is not None,
            'ranking_score_name': score_name
            if isinstance(score_name, str) and score_name.strip()
            else None,
            'n_poses': len(poses),
            'active_rank': runtime.active_pose_rank,
            'active_index': index if 0 <= index < len(poses) else None,
            'poses': records,
            'domain_visible': runtime.domain_visible,
            'reference_visible': runtime.reference_visible,
            'has_reference': runtime.reference is not None,
            'has_domain': runtime.search_domain is not None,
            'comparison_note': 'RMSD unavailable: no recorded comparison is bound.',
            'status': 'idle',
            'error': None,
            **controls,
        }
