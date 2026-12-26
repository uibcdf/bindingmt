import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import path from 'node:path';
const [archive, python] = process.argv.slice(2);
const read = file => JSON.parse(readFileSync(file, 'utf8'));
const py = read(python);
const remaining = new Set(Object.keys(py.checks));
assert.equal(remaining.size, 6);
function table(name, {state, score}) {
  const expected = py.checks[name];
  assert.equal(state.frame, 0);
  assert.equal(state.frame, expected.frame);
  assert.equal(state.active, expected.pose_id);
  assert.equal(state.position, expected.position);
  assert.equal(state.rows.length, expected.original);
  assert.equal(state.rows.filter(r => r.mapped).length, expected.mapped);
  const active = state.rows.filter(r => r.active);
  assert.equal(active.length, 1);
  assert.equal(active[0].id, expected.pose_id);
  assert(active[0].mapped);
  for (const row of state.rows) {
    assert.equal(row.id, 'pose_' + row.rank);
    assert(row.hasScores);
  }
  if (score) assert(score.focusVisibleBeforeEnter && score.focused && score.values);
}
for (const name of ['3ptb-reordered', '3ptb-retained']) {
  const receipt = read(path.join(archive, 'qt-' + name, 'receipt.json'));
  assert(remaining.delete(name));
  assert.deepEqual(receipt.errors, []);
  for (const t of [receipt.firstTable, receipt.reopenedTable]) table(name, t);
  assert(receipt.firstTable.score);
  const negatives = receipt.qtReviews.slice(2);
  assert.deepEqual(negatives.map(r => r.session), name === '3ptb-reordered' ? ['wrong-version', 'wrong-association'] : []);
  assert(negatives.every(r => r.livePreviewPreserved));
  const counts = py.checks[name].counts;
  for (const [key, n] of Object.entries(counts))
    assert(receipt.interactions.stored.includes(key + ' · ' + n + ' observations'));
  console.log(name, counts);
}
const multi = read(path.join(archive, 'qt-181l/receipt.json'));
assert.deepEqual(multi.errors, []);
assert.deepEqual(multi.refusals.map(r => r.entry), [null, '-not-an-entry']);
for (const item of multi.qtReviews) {
  assert(remaining.delete(item.entry) && item.oldIframeRemoved);
  table(item.entry, item.table);
  const counts = py.checks[item.entry].counts;
  const inventory = item.savedInteractions.inventory;
  for (const [key, n] of Object.entries(counts))
    assert(inventory.includes(key + ' · ' + n + ' observations'));
  if (!Object.keys(counts).length) assert(inventory.includes('Stored analyses (0)'));
  console.log(item.entry, counts);
}
assert.equal(remaining.size, 0);
console.log('All six archived desktop observations agree with the installed Python receiver.');
