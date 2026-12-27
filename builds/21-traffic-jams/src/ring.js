// The ring road: one lane, Intelligent Driver Model (Treiber, Hennecke and Helbing 2000) with a reaction delay.
export const KMH = 3.6;
export const P0 = { v0: 40 / 3.6, T: 1.0, a: 1.0, b: 1.5, s0: 2, len: 4.5, delay: .4, dt: .05 };
export const rng = s => () => { s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
// acceleration from speed v, gap s and closing speed dv
export function idm(v, s, dv, v0, T, a, b, s0) { const q = s0 + Math.max(0, v * T + v * dv / (2 * Math.sqrt(a * b))), r = v / v0, z = q / Math.max(s, .1); return a * (1 - r * r * r * r - z * z); }
// speed at which nobody needs to accelerate, for a gap s
export function balance(s, o = P0) { let a = 0, b = o.v0; for (let i = 0; i < 50; i++) { const m = (a + b) / 2; idm(m, s, 0, o.v0, o.T, o.a, o.b, o.s0) > 0 ? a = m : b = m; } return a; }
const HN = 64;
export class Ring {
  constructor(o = {}) {
    Object.assign(this, P0, { L: 230, n: 22, shift: .5, seed: 1, steadyKmh: 9 }, o); const n = this.n; this.x = new Float64Array(n); this.v = new Float64Array(n); this.acc = new Float64Array(n); this.odo = new Float64Array(n);
    this.hs = new Float64Array(n * HN); this.hv = new Float64Array(n * HN); this.hd = new Float64Array(n * HN); this.k = 0; this.t = 0; this.steady = new Uint8Array(n); this.brake = new Float64Array(n); this.eN = 0; this.ev = new Int32Array(n).fill(-1); this.log = [];
    for (let i = 0; i < n; i++) { this.x[i] = i * this.L / n; this.v[i] = balance(this.L / n - this.len, this); } this.x[0] += this.shift; this.fill();
  }
  gap(i) { const j = (i + 1) % this.n; let d = this.x[j] - this.x[i]; if (d <= -this.L / 2 || (this.n === 1)) d += this.L; else if (d > this.L) d -= this.L; if (d < -this.len) d += this.L; return d - this.len; }
  fill() { for (let i = 0; i < this.n; i++) for (let h = 0; h < HN; h++) { const q = i * HN + h, j = (i + 1) % this.n; this.hs[q] = this.gap(i); this.hv[q] = this.v[i]; this.hd[q] = this.v[i] - this.v[j]; } }
  step() {
    const { n, dt, x, v, acc, hs, hv, hd } = this, h = this.k % HN, d = (this.k - Math.min(HN - 1, Math.round(this.delay / dt)) + HN * 4) % HN;
    for (let i = 0; i < n; i++) { const q = i * HN + h; hs[q] = this.gap(i); hv[q] = v[i]; hd[q] = v[i] - v[(i + 1) % n]; }
    for (let i = 0; i < n; i++) { const q = i * HN + d; let v0 = this.steady[i] ? Math.min(this.v0, this.steadyKmh / KMH) : this.v0; let a = idm(hv[q], hs[q], hd[q], v0, this.T, this.a, this.b, this.s0); if (this.brake[i] > 0) a = Math.min(a, -this.brake[i]); acc[i] = Math.max(-9, a); }
    for (let i = 0; i < n; i++) { let w = v[i] + acc[i] * dt; let dx; if (w < 0) { dx = acc[i] < 0 ? -v[i] * v[i] / (2 * acc[i]) : 0; w = 0; } else dx = (v[i] + w) * .5 * dt; v[i] = w; this.odo[i] += dx; x[i] += dx; if (x[i] >= this.L) x[i] -= this.L; }
    this.k++; this.t = this.k * dt;
  }
}
