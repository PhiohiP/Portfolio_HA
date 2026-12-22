// The browser simulation must agree with Python within 3 points, averaged over four random fleets.
import { check } from '../site/sim.js';
import { TABLE } from '../site/results.js';
let bad = 0;
for (const [o, r, a] of [
  ['10-2', 4, 2],
  ['10-2', 2, 4],
  ['10-1', 4, 2],
  ['10-3', 3, 4],
  ['polar', 4, 2],
]) {
  const js = [7, 11, 23, 42].reduce((s, k) => s + check(o, r, a, 15, k), 0) / 4;
  const py = TABLE.find(t => t[0] == o && t[1] == r && t[2] == a)[3];
  console.log(o, r, a, 'browser', js.toFixed(3), 'python', py);
  if (Math.abs(js - py) > 0.03) bad++;
}
process.exit(bad ? 1 : 0);
