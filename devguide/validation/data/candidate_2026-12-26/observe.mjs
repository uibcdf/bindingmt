// Stage the verified Sabueso #390 observer alongside this file as observe-base.mjs.
import assert from 'node:assert/strict';
import {inspectTable as inspectSavedTable} from './observe-base.mjs';

export {checkIframeRemoved, interactionsPanel} from './observe-base.mjs';

export async function inspectTable(frame, page, expected, inspectUnmapped) {
  const result = await inspectSavedTable(frame, page, expected, inspectUnmapped);
  const {rows, active, frame: renderedFrame} = result.state;
  assert.equal(renderedFrame, 0, 'The frame control must report frame zero');
  assert.equal(active, 'pose_1');
  for (const row of rows) {
    assert.equal(row.id, 'pose_' + row.rank);
    assert(row.hasScores);
  }
  if (inspectUnmapped) assert(result.score.focusVisibleBeforeEnter);

  // Measure actual text rectangles. Cell height also includes the wrapping score.
  const layout = await frame.evaluate(() => {
    const lines = cell => {
      const range = document.createRange();
      range.selectNodeContents(cell);
      const boxes = Array.from(range.getClientRects()).filter(rect => rect.width > 0);
      return new Set(boxes.map(rect => Math.round(rect.top))).size;
    };
    const table = document.querySelector('#bmt-table');
    return {
      panelWidth: document.querySelector('.bmt-explorer-panel').clientWidth,
      tableWidth: table.clientWidth,
      rankLines: lines(table.tHead.rows[0].cells[2]),
      poseIdLines: Array.from(table.tBodies[0].rows, row => lines(row.cells[1])),
    };
  });
  assert(layout.panelWidth > 0 && layout.tableWidth > 0);
  assert.equal(layout.rankLines, 1, 'Rank must remain on a single line');
  assert.deepEqual(layout.poseIdLines, rows.map(() => 1));
  return {...result, layout};
}
