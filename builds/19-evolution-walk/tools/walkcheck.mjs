// The feet must not slide: contact point of each stance, over all film frames plus sub-frames.
import { pose, X } from '../src/walker.js'; import { DUR } from '../src/timeline.js'; import { V } from '../src/walker.js';
let worst = 0, reach = 0, maxAcc = 0, bones = 0; const seen = {}; let pp = null, pv = null;
for (let i = 0; i <= DUR * 120; i++) { const q = pose(i / 120), { J, b } = q;
  J.foot.forEach((f, n) => { if (!f.stance) return; const id = n + ':' + f.k + (f.pitch < 0 ? 'b' : 'h'); const c = f.contact; seen[id] ??= c[0]; const d = Math.abs(c[0] - seen[id]); if (d > worst) { worst = d; } reach = Math.max(reach, V.len(V.sub(J.ankle[n], f.ankle))); });
  const all = [J.pelvis, J.head, ...J.knee, ...J.elbow, ...J.wrist, ...J.ankle].flat(); if (all.some(v => !isFinite(v))) throw Error('NaN at ' + i / 120);
  if (pp) { const v = all.map((a, k) => (a - pp[k]) * 120); if (pv) v.forEach((a, k) => { const ac = Math.abs(a - pv[k]) * 120; if (ac > maxAcc) { maxAcc = ac; bones = [i / 120, k]; } }); pv = v; } pp = all; }
console.log({ distance: X(DUR).toFixed(2), slide_mm: (worst * 1000).toFixed(3), ankle_miss_mm: (reach * 1000).toFixed(2), maxAcc: maxAcc.toFixed(0), at: bones });
if (worst > .001 || reach > .002) { console.log('FAIL'); process.exit(1); } console.log('PASS');
