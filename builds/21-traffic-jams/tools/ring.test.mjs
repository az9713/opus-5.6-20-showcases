// node tools/ring.test.mjs : the ring tests. The limits were written before the model and must not change.
// Source of the measured values: Sugiyama et al. 2008, New J. Phys. 10, 033001 (see REPORT.md for what could be read).
const LIMITS = {
  stopKmh: 2, stopWithinS: 600,      // 22 cars, 230 m, one car moved 0.5 m: minimum speed below 2 km/h within 10 minutes
  wave: [12, 25],                    // km/h, backward
  top: [28, 45],                     // km/h, highest speed outside the jam
  calmSpread: 2,                     // 14 cars: no stop in 10 minutes, speeds within 2 km/h of each other
  collisions: 0,                     // in all tests
  halfStep: 0.10,                    // wave speed changes less than 10 % when the time step is cut in half
};
import { Ring, KMH } from '../src/ring.js';
import crypto from 'crypto';
// Wave speed: phase of the first Fourier mode of the slowness around the ring, straight line through the last 300 s.
export function run(o = {}, T = 900) {
  const r = new Ring({ n: 22, L: 230, shift: .5, seed: 1, ...o }); const steps = Math.round(T / r.dt), every = Math.round(.5 / r.dt);
  let first = -1, coll = 0, lo = 1e9, top = 0, stops = 0, P = [], last = 0, turns = 0, spread = 0, mean = 0, mn = 0; const H = crypto.createHash('sha1');
  for (let k = 0; k < steps; k++) {
    r.step(); const t = r.t; let a = 1e9, b = 0; for (let i = 0; i < r.n; i++) { const v = r.v[i]; if (v < a) a = v; if (v > b) b = v; if (r.gap(i) < 0) coll++; if (t > T - 300) { mean += v; mn++; } }
    if (a * KMH < 2) { stops++; if (first < 0) first = t; } lo = Math.min(lo, a);
    if (t > T - 300) { top = Math.max(top, b); spread = Math.max(spread, b - a); if (k % every === 0) { let c = 0, s = 0; const vm = r.v.reduce((x, y) => x + y) / r.n; for (let i = 0; i < r.n; i++) { const p = r.x[i] / r.L * 2 * Math.PI, w = vm - r.v[i]; c += w * Math.cos(p); s += w * Math.sin(p); } let ph = Math.atan2(s, c); while (ph + turns - last > Math.PI) turns -= 2 * Math.PI; while (ph + turns - last < -Math.PI) turns += 2 * Math.PI; if (!P.length) { turns = 0; last = ph; } else last = ph + turns; P.push([t, last]); } }
    if (k % 200 === 0) H.update(Buffer.from(r.x.buffer.slice(0))).update(Buffer.from(r.v.buffer.slice(0)));
  }
  const n = P.length, mt = P.reduce((a, p) => a + p[0], 0) / n, my = P.reduce((a, p) => a + p[1], 0) / n; const sl = P.reduce((a, p) => a + (p[0] - mt) * (p[1] - my), 0) / P.reduce((a, p) => a + (p[0] - mt) ** 2, 0);
  return { first, coll, lo: lo * KMH, top: top * KMH, wave: sl * r.L / 2 / Math.PI * KMH, spread: spread * KMH, mean: mean / mn * KMH, hash: H.digest('hex').slice(0, 12), stops };
}
export const f = x => Math.round(x * 100) / 100;
if (process.argv[1].endsWith('ring.test.mjs')) {
  const out = []; const T = (name, limit, res, ok) => { out.push(ok); console.log(`| ${name} | ${limit} | ${res} | ${ok ? 'pass' : 'FAIL'} |`); };
  const a = run(), a2 = run(), h = run({ dt: .025 }), c = run({ n: 14 }, 600);
  console.log('| Test | Limit | Result | |\n|---|---|---|---|');
  T('22 cars, 230 m, one car moved 0.5 m', 'minimum speed below 2 km/h within 600 s', a.first < 0 ? 'no stop' : `first below 2 km/h after ${f(a.first)} s`, a.first >= 0 && a.first <= LIMITS.stopWithinS);
  T('Speed of the wave', '12 to 25 km/h, backward', `${f(-a.wave)} km/h ${a.wave < 0 ? 'backward' : 'FORWARD'}`, -a.wave >= LIMITS.wave[0] && -a.wave <= LIMITS.wave[1]);
  T('Highest speed outside the jam', '28 to 45 km/h', `${f(a.top)} km/h`, a.top >= LIMITS.top[0] && a.top <= LIMITS.top[1]);
  T('14 cars on the same ring', 'no stop in 600 s, speeds within 2 km/h', `lowest ${f(c.lo)} km/h, largest difference ${f(c.spread)} km/h`, c.stops === 0 && c.spread <= LIMITS.calmSpread);
  T('Collisions in all tests', '0', a.coll + a2.coll + h.coll + c.coll, a.coll + a2.coll + h.coll + c.coll === LIMITS.collisions);
  T('Same seed, two runs', 'equal', `${a.hash} ${a2.hash}`, a.hash === a2.hash);
  T('Time step cut in half', 'wave speed changes less than 10 %', `${f(-a.wave)} to ${f(-h.wave)} km/h, ${f(Math.abs(h.wave / a.wave - 1) * 100)} %`, Math.abs(h.wave / a.wave - 1) < LIMITS.halfStep);
  console.log(`${out.filter(Boolean).length} of ${out.length} passed`); process.exitCode = out.every(Boolean) ? 0 : 1;
}
