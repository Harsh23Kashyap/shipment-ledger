import fs from 'node:fs';
import assert from 'node:assert/strict';
import {replay} from './web/replay.mjs';
const rows = JSON.parse(fs.readFileSync(new URL('./analysis/replay-fixtures.json', import.meta.url)));
for (const row of rows) {
  const got = replay(row.world, row.orders);
  for (const key of ['profit','normalized_reward','service']) assert.ok(Math.abs(got[key]-row[key]) <= 1e-9 * Math.max(1,Math.abs(row[key])),key);
}
assert.equal(replay({demand:[2,2],lead:[0,0],p:4,h:1},[3,0]).profit,11);
assert.equal(replay({demand:[0,0,2],lead:[2,0,0],p:4,h:1},[2,0,0]).profit,8);
assert.equal(replay({demand:[2,2],lead:[-1,1],p:4,h:1},[3,3]).profit,0);
assert.throws(()=>replay({demand:[1],lead:[0],p:1,h:1},[-1]));
console.log(`Retrospective arithmetic: ${rows.length} source-scored fixtures and three hand controls passed`);
