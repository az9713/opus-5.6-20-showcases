// Runs the ring and the city with a fixed time step. One message for each picture step (1/20 s of real time).
import { Ring, KMH } from './ring.js'; import { City, DT } from './city.js';
export const RN = 40, F = 8; // room for ring cars, numbers for one car: x y z dirx dirz speed flags generation
let ring, city, D, C, RC = [0, 0], S = { mode: 'ring', rs: 1, cs: 1 }, av = [], avL = 0, warm = 0, warmTo = 0, fdT = 0, fdN = 0, you = 0;
const R = 230 / 2 / Math.PI, set = {};
const mkRing = (n, shift = .5) => { const o = {}; for (const k of ['delay', 'T', 'a']) if (set[k] !== undefined) o[k] = set[k]; ring = new Ring({ n, L: 230, shift, ...o }); ring.ev = new Int32Array(n).fill(-1); ring.E = []; ring.ring0 = 0; ring.fm = 0; applySteady(); };
const pct = () => set.steady > 1 ? set.steady : 0; // steady: 0 off, 1 one car, more = percentage
function applySteady() {
  if (ring) { ring.steady.fill(0); const n = !set.steady ? 0 : Math.max(1, Math.round(ring.n * pct() / 100)); for (let i = 0; i < n; i++) ring.steady[Math.round(i * ring.n / n) % ring.n] = 1; }
  if (city) { const p = city.steadyPct = pct(); for (let i = 0; i < city.max; i++) city.steady[i] = (Math.imul(i + 1, 2654435761) >>> 0) % 100 < p ? 1 : 0; oneSteady(); }
}
function oneSteady() { if (set.steady !== 1) return; for (let i = 0; i < city.max; i++) if (city.el[i] >= 0 && city.steady[i]) return; for (let i = 0; i < city.max; i++) if (city.el[i] >= 0) { city.steady[i] = 1; return; } }
function ringEvents() { const r = ring; for (let i = 0; i < r.n; i++) { if (r.ev[i] < 0) { if (r.v[i] < .4) { const j = (i + 1) % r.n, p = r.v[j] < 1.2 ? r.ev[j] : -1, P = p >= 0 ? r.E[p] : null; r.ev[i] = r.E.length; const a = r.x[i] / R; r.E.push({ p, t: r.t, x: RC[0] + Math.cos(a) * R, z: RC[1] - Math.sin(a) * R, k: P ? P.k : r.brake[i] > 0 ? 3 : 0, d: P ? P.d + 1 : 0, i }); if (r.E.length > 60000) r.E = [], r.ev.fill(-1); if (P ? P.k === 3 : r.brake[i] > 0) you++; } } else if (r.v[i] > 1.4) r.ev[i] = -1; } }
function stepRing() { ring.step(); ringEvents(); let m = 0; for (let i = 0; i < ring.n; i++) m += ring.v[i]; ring.fm += m / ring.n; ring.fn = (ring.fn || 0) + 1; }
let e0 = 0, H = []; function stepCity() { city.step(); for (; e0 < city.eN; e0++) if (city.eK[e0 % city.EM] === 3) you++; }
function pack() {
  const B = new Float32Array((RN + city.max) * F); for (let i = 0; i < ring.n; i++) { const a = ring.x[i] / R, q = i * F; B[q] = RC[0] + Math.cos(a) * R; B[q + 1] = 0; B[q + 2] = RC[1] - Math.sin(a) * R; const b = a - 2.25 / R; B[q] = RC[0] + Math.cos(b) * R; B[q + 2] = RC[1] - Math.sin(b) * R; B[q + 3] = -Math.sin(b); B[q + 4] = -Math.cos(b); B[q + 5] = ring.v[i]; B[q + 6] = (ring.acc[i] < -.6 ? 1 : 0) + (ring.steady[i] ? 2 : 0) + (ring.brake[i] ? 4 : 0); B[q + 7] = 1; }
  if (S.city) for (let i = 0; i < city.max; i++) { if (city.el[i] < 0) continue; const q = (RN + i) * F, dx = (city.px[i] - city.rx[i]) / 4.5, dz = (city.pz[i] - city.rz[i]) / 4.5; B[q] = (city.px[i] + city.rx[i]) / 2; B[q + 1] = city.py[i]; B[q + 2] = (city.pz[i] + city.rz[i]) / 2; B[q + 3] = dx; B[q + 4] = dz; B[q + 5] = city.v[i]; B[q + 6] = (city.ac[i] < -.6 || city.v[i] < .3 ? 1 : 0) + (city.steady[i] ? 2 : 0) + (city.brake[i] ? 4 : 0); B[q + 7] = city.gen[i]; }
  return B;
}
function avenue() { const o = []; for (let q = 0; q < av.length; q++) { const e = city.edges[D.avenue[q]]; for (let l = 0; l < e.n; l++) for (let i = city.E[e.l0 + l].tail; i >= 0; i = city.ah[i]) o.push(av[q] + city.x[i], city.v[i]); } return o; }
let ringST = 0, cityST = 0;
function fdPoint() { if (fdT < 200) return null; const o = [fdN / fdT / city.allM * 1000, city.flowM / city.flowT / city.allM * 3600, city.t]; city.flowM = city.flowT = 0; fdN = fdT = 0; return o; }
let later = null; function warmStep() { if (later && warm * DT >= later[0]) { city.target = later[1]; later = null; } city.step(); warm++; fdN += city.N; fdT++; const p = fdPoint(); if (p) H.push({ cfd: p }); if (city.t - cityST >= 2) { cityST = city.t; H.push({ cst: avenue(), t: city.t }); } }
function warmDone() { e0 = city.eN; postMessage({ k: 'warm', H }); H = []; }
function tick() {
  const m = { k: 'tick' };
  for (let i = 0; i < S.rs; i++) stepRing(); if (S.city) for (let i = 0; i < S.cs; i++) stepCity();
  if (ring.t - ringST >= 1) { ringST = ring.t; const o = []; for (let i = 0; i < ring.n; i++) o.push(ring.x[i], ring.v[i]); m.rst = o; m.rt = ring.t; }
  if (S.city && city.t - cityST >= 2) { cityST = city.t; m.cst = avenue(); m.ct = city.t; }
  if (ring.fn >= 200) { const v = ring.fm / ring.fn, k = ring.n / .23; m.rfd = [k, k * v * KMH, ring.t]; ring.fm = ring.fn = 0; }
  if (S.city) { fdN += city.N * S.cs; fdT += S.cs; m.cfd = fdPoint(); oneSteady(); }
  let s = 0, n = 0, w = 0; if (S.city) for (let i = 0; i < city.max; i++) if (city.el[i] >= 0) { n++; s += city.v[i]; w += city.v[i] < .5; } let rl = 99, rm = 0, rh = 0; for (let i = 0; i < ring.n; i++) { rl = Math.min(rl, ring.v[i]); rh = Math.max(rh, ring.v[i]); rm += ring.v[i]; }
  m.s = { rt: ring.t, rl: rl * KMH, rh: rh * KMH, rm: rm / ring.n * KMH, rn: ring.n, ct: city.t, n, v: n ? s / n * KMH : 0, w: n ? w / n : 0, you, warm: warm / Math.max(1, warmTo) }; const B = pack(); m.b = B; m.sig = S.city ? city.J.map(J => J.s && city.signals ? J.p + (J.u < J.len ? 0 : J.u < J.len + 3 ? .25 : .5) : -1) : null; postMessage(m, [B.buffer]);
}
function idle() { if (warm >= warmTo) return; const t = performance.now(); while (warm < warmTo && performance.now() - t < 24) warmStep(); if (warm >= warmTo) warmDone(); else setTimeout(idle, 12); }
function trace(id) { // walk back through the chain of stops
  const o = []; let root, now, me; if (id < RN) { let e = ring.ev[id]; if (e < 0) return postMessage({ k: 'trace', id, none: 1 }); now = ring.t; let c = 0, x = e; while (x >= 0) { c++; root = x; x = ring.E[x].p; } const stepn = Math.max(1, Math.floor(c / 90)); x = e; for (let i = 0; x >= 0; i++, x = ring.E[x].p) if (i % stepn === 0 || ring.E[x].p < 0) o.push(ring.E[x].x, 0, ring.E[x].z, ring.E[x].t); const Q = ring.E[root]; postMessage({ k: 'trace', id, p: o, n: ring.E[e].d, kind: Q.k, t0: Q.t, now, car: Q.i, ring: 1, v: ring.v[Q.i] * KMH }); return; }
  const i = id - RN, e = city.ev[i]; if (city.el[i] < 0 || e < 0) return postMessage({ k: 'trace', id, none: 1 }); let x = e, c = 0, r = e; const EM = city.EM, ok = q => q >= 0 && city.eN - q < EM; while (ok(x)) { r = x; c++; x = city.eP[x % EM]; } const sn = Math.max(1, Math.floor(c / 90)); x = e; for (let j = 0; ok(x); j++) { const q = x % EM, p = city.eP[q]; if (j % sn === 0 || !ok(p)) o.push(city.eX[q * 3], city.eX[q * 3 + 1], city.eX[q * 3 + 2], city.eT[q]); x = p; }
  const q = r % EM, s = city.eS[q]; postMessage({ k: 'trace', id, p: o, n: city.eD[e % EM], kind: city.eK[q], t0: city.eT[q], now: city.t, car: s + RN, gone: city.el[s] < 0 || city.born[s] > city.eT[q], v: city.v[s] * KMH });
}
self.onmessage = ({ data: m }) => {
  if (m.k === 'init') { D = m.D; RC = D.ring; const o = m.o || {}; Object.assign(set, o.set || {}); city = new City(D, { target: m.n, ...(o.city || {}) }); avL = 0; for (const e of D.avenue) { av.push(avL); avL += city.edges[e].L + 14; } mkRing(o.rn || 22); if (o.ringT) while (ring.t < o.ringT) stepRing(); later = m.later || null; warmTo = Math.round((m.warm || 0) / DT); postMessage({ k: 'ready', avL, lane: city.allM }); if (m.sync) { while (warm < warmTo) warmStep(); warmDone(); } else idle(); }
  else if (m.k === 'tick') { Object.assign(S, m.S); if (S.city) { if (warm < warmTo) { warmTo = warm; warmDone(); } } tick(); }
  else if (m.k === 'set') { set[m.p] = m.v; if (m.p === 'steady') return applySteady(); if (m.p === 'rn') { ringST = 0; return mkRing(m.v); } if (m.p === 'target') { city.target = m.v; return; } if (m.p === 'delay' || m.p === 'T' || m.p === 'a') { ring[m.p] = m.v; city[m.p] = m.v; } else city[m.p] = m.v; }
  else if (m.k === 'brake') { if (m.v && !m.hold) you = 0; if (m.id < RN) { if (m.id < ring.n) ring.brake[m.id] = m.v; } else city.brake[m.id - RN] = m.v; }
  else if (m.k === 'again') { mkRing(m.n || ring.n); ringST = 0; } else if (m.k === 'trace') trace(m.id);
};
