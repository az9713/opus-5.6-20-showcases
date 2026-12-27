// Circuit geometry, racing line and speed profile. Pure module: no three.js.
import { P, G, RHO } from './physics.js';
const cl = (x, a, b) => x < a ? a : x > b ? b : x, hyp = Math.hypot;
export class Track {
  constructor(D, night) {
    const n = this.n = D.track.length / 4, A = k => { const a = new Float64Array(n); for (let i = 0; i < n; i++) a[i] = D.track[i * 4 + k] / 100; return a; }, X = this.X = A(0), Z = this.Z = A(1); this.Y = A(2); this.W = A(3); this.night = night;
    let len = 0; this.S = new Float64Array(n + 1); for (let i = 0; i < n; i++) { const j = (i + 1) % n; len += hyp(X[j] - X[i], Z[j] - Z[i]); this.S[i + 1] = len; } this.len = len; this.ds = len / n; const F = () => new Float64Array(n);
    this.TX = F(); this.TZ = F(); this.K = F(); this.GR = F(); for (let i = 0; i < n; i++) { const a = (i + n - 1) % n, b = (i + 1) % n, dx = X[b] - X[a], dz = Z[b] - Z[a], h = hyp(dx, dz); this.TX[i] = dx / h; this.TZ[i] = dz / h; this.GR[i] = (this.Y[b] - this.Y[a]) / h; }
    for (let i = 0; i < n; i++) { const a = (i + n - 2) % n, b = (i + 2) % n; this.K[i] = (this.TX[a] * this.TZ[b] - this.TZ[a] * this.TX[b]) / (4 * this.ds); }  // + = turn to the right
    // barriers: distance of the wall from the centre line at the left and right side
    const near = F(); for (let i = 0; i < n; i++) { let m = 99; for (let j = 0; j < n; j += 2) { const d = Math.min(Math.abs(i - j), n - Math.abs(i - j)); if (d > 24) m = Math.min(m, hyp(X[i] - X[j], Z[i] - Z[j])); } near[i] = m; }
    this.BL = F(); this.BR = F(); for (let i = 0; i < n; i++) { const w = this.W[i], k = this.sm(this.K, i, 12), q = night ? 1.3 : .75, s = i * this.ds, wob = .4 * Math.sin(s * .021) + .3 * Math.sin(s * .0571 + 2), m = near[i] / 2 - .6 - w, r = night ? 5 : 2.6; const o = a => cl(q + a, .35, Math.max(m, .35)); this.BL[i] = w + o(wob + cl(k * 60 - .3, 0, 1) * r); this.BR[i] = w + o(-wob + cl(-k * 60 - .3, 0, 1) * r); }
    for (const k of ['BL', 'BR']) { const a = this[k]; for (let q = 0; q < 6; q++) { const b = a.slice(); for (let i = 0; i < n; i++) a[i] = Math.min(b[i] + .0, 1e9) * .4 + (b[(i + 1) % n] + b[(i + n - 1) % n]) * .3; } }
    this.line(); this.profile();
  }
  sm(a, i, r) { let s = 0; for (let k = -r; k <= r; k++) s += a[(i + k + this.n) % this.n]; return s / (2 * r + 1); }
  // racing line: an elastic band between the kerbs
  line() {
    const { n, X, Z, TX, TZ, W } = this, O = this.O = new Float64Array(n), px = new Float64Array(n), pz = new Float64Array(n), set = i => { px[i] = X[i] - TZ[i] * O[i]; pz[i] = Z[i] + TX[i] * O[i]; }; for (let i = 0; i < n; i++) set(i);
    for (const [st, it] of [[16, 260], [8, 420], [4, 600], [2, 300]]) for (let q = 0; q < it; q++) for (let i = q % 2; i < n; i += 1) { const a = (i + n - st) % n, b = (i + st) % n, a2 = (i + n - 2 * st) % n, b2 = (i + 2 * st) % n; const tx = (4 * (px[a] + px[b]) - px[a2] - px[b2]) / 6, tz = (4 * (pz[a] + pz[b]) - pz[a2] - pz[b2]) / 6, d = (tx - X[i]) * -TZ[i] + (tz - Z[i]) * TX[i], m = W[i] - 1.15; O[i] = cl(O[i] + (d - O[i]) * .6, -m, m); set(i); }
    for (let q = 0; q < 6; q++) { const o = O.slice(); for (let i = 0; i < n; i++) O[i] = (o[(i + n - 1) % n] + 2 * o[i] + o[(i + 1) % n]) / 4; } for (let i = 0; i < n; i++) set(i);
    this.LK = new Float64Array(n); this.LX = px; this.LZ = pz; const k = 3; for (let i = 0; i < n; i++) { const a = (i + n - k) % n, b = (i + k) % n, ux = px[i] - px[a], uz = pz[i] - pz[a], vx = px[b] - px[i], vz = pz[b] - pz[i]; this.LK[i] = 2 * (ux * vz - uz * vx) / (hyp(ux, uz) * hyp(vx, vz) * hyp(ux + vx, uz + vz)); } const c = this.LK.slice(); for (let i = 0; i < n; i++) this.LK[i] = this.sm(c, i, 2);
  }
  // speed limit from the grip model, then a backward pass (brakes) and a forward pass (engine)
  profile(q = .86) {
    const { n, ds, LK, GR } = this, V = this.V = new Float64Array(n), mu = P.mu * q; const g = v => mu * (G + .5 * RHO * P.ClA * v * v / P.m) * (1 - .0011 * v);
    for (let i = 0; i < n; i++) { let v = 95; for (let k = 0; k < 30; k++) v = Math.min(95, Math.sqrt(g(v) * (1 - Math.min(.20, Math.abs(LK[i]) * 2.6)) / Math.max(Math.abs(LK[i]), 1e-5))); V[i] = v; }
    for (let r = 0; r < 2; r++) for (let i = n - 1; i >= 0; i--) { const j = (i + 1) % n, v = V[j], gy = v * v * Math.abs(LK[j]), m = g(v), a = Math.min(Math.sqrt(Math.max(m * m - gy * gy, 0)) * .80 + .5, 33) + G * GR[i] + .0011 * v * v; V[i] = Math.min(V[i], Math.sqrt(v * v + 2 * Math.max(a, 1) * ds)); }
    for (let r = 0; r < 2; r++) for (let i = 0; i < n; i++) { const j = (i + 1) % n, v = V[i], a = Math.min(P.pw * .9 / P.m / Math.max(v, 8), 14) - .0011 * v * v - G * GR[i]; V[j] = Math.min(V[j], Math.sqrt(v * v + 2 * Math.max(a, .2) * ds)); }
    let t = 0; for (let i = 0; i < n; i++) t += ds / V[i]; this.ideal = t;
  }
  lerp(a, s) { const f = ((s / this.ds) % this.n + this.n) % this.n, i = Math.floor(f), k = f - i; return a[i] * (1 - k) + a[(i + 1) % this.n] * k; }
  // point at distance s and lateral offset d (right = +)
  at(s, d = 0) { const tx = this.lerp(this.TX, s), tz = this.lerp(this.TZ, s), h = hyp(tx, tz); return { x: this.lerp(this.X, s) - tz / h * d, y: this.lerp(this.Y, s), z: this.lerp(this.Z, s) + tx / h * d, tx: tx / h, tz: tz / h, yaw: Math.atan2(tz, tx) }; }
  loc(x, z, hint = -1) { const { n, X, Z, TX, TZ, ds } = this; let b = 0, m = 1e18; const t = i => { const d = (X[i] - x) ** 2 + (Z[i] - z) ** 2; if (d < m) { m = d; b = i; } }; if (hint >= 0) for (let k = -12; k <= 12; k++) t((hint + k + n) % n); else for (let i = 0; i < n; i++) t(i); const dx = x - X[b], dz = z - Z[b], f = cl(dx * TX[b] + dz * TZ[b], -ds, ds); let s = b * ds + f; const p = this.at(s); return { i: b, s: (s + this.len) % this.len, d: (x - p.x) * -p.tz + (z - p.z) * p.tx, yaw: p.yaw, y: p.y }; }
}
