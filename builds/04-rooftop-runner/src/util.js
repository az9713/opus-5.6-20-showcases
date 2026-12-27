import * as T from 'three';
export const clamp = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, mix = (a, b, k) => a + (b - a) * k, ss = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
export const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z);
export function RNG(s) { const r = () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; r.r = (a, b) => a + (b - a) * r(); r.i = (a, b) => Math.floor(r.r(a, b + 1)); r.p = a => a[Math.floor(r() * a.length)]; return r; }
// Collects quads and lofts with a material number and a colour per vertex.
export class Geo {
  constructor() { this.p = []; this.n = []; this.u = []; this.s = []; this.c = []; this.i = []; }
  get nv() { return this.p.length / 3; }
  quad(P, n, U, s, c) { const b = this.nv; for (let k = 0; k < 4; k++) { this.p.push(...P[k]); this.n.push(...n); this.u.push(...U[k]); this.s.push(...s); this.c.push(...c); } this.i.push(b, b + 1, b + 2, b, b + 2, b + 3); }
  // box with metre coordinates on each side; m: {s style, bay, fh, seed, c colour, t style of the top}
  box(x0, x1, y0, y1, z0, z1, m, f = 'xXzZT') {
    const bay = m.bay || 2.2, fh = m.fh || 2.4, H = y1 - y0, ff = m.nf ? H / m.nf : H / Math.max(1, Math.round(H / fh)), side = (w, P, n) => { const b = w / Math.max(1, Math.round(w / bay)); this.quad(P, n, [[0, 0], [w, 0], [w, H], [0, H]], [m.s || 0, m.a || 0, m.b || 0, m.seed || 0], m.c); };
    if (f.includes('X')) side(z1 - z0, [[x1, y0, z1], [x1, y0, z0], [x1, y1, z0], [x1, y1, z1]], [1, 0, 0]);
    if (f.includes('x')) side(z1 - z0, [[x0, y0, z0], [x0, y0, z1], [x0, y1, z1], [x0, y1, z0]], [-1, 0, 0]);
    if (f.includes('Z')) side(x1 - x0, [[x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]], [0, 0, 1]);
    if (f.includes('z')) side(x1 - x0, [[x1, y0, z0], [x0, y0, z0], [x0, y1, z0], [x1, y1, z0]], [0, 0, -1]);
    if (f.includes('T')) this.quad([[x0, y1, z1], [x1, y1, z1], [x1, y1, z0], [x0, y1, z0]], [0, 1, 0], [[x0, z1], [x1, z1], [x1, z0], [x0, z0]], [m.t ?? m.s, m.a || 0, m.b || 0, m.seed || 0], m.tc || m.c);
    if (f.includes('B')) this.quad([[x0, y0, z0], [x1, y0, z0], [x1, y0, z1], [x0, y0, z1]], [0, -1, 0], [[x0, z0], [x1, z0], [x1, z1], [x0, z1]], [m.s, m.a || 0, m.b || 0, m.seed || 0], m.c);
  }
  // four-sided bar between two points
  bar(p, q, r, s, c) { const d = V(q[0] - p[0], q[1] - p[1], q[2] - p[2]), l = d.length(); d.divideScalar(l); const a = V(0, 1, 0); if (Math.abs(d.y) > .9) a.set(1, 0, 0); const e = V().crossVectors(d, a).normalize(), f = V().crossVectors(e, d); const P = (o, x, y) => [0, 1, 2].map(i => o[i] + (e.getComponent(i) * x + f.getComponent(i) * y) * r); for (const [x0, y0, x1, y1, n] of [[-1, -1, 1, -1, f.clone().negate()], [1, -1, 1, 1, e], [1, 1, -1, 1, f], [-1, 1, -1, -1, e.clone().negate()]]) this.quad([P(p, x0, y0), P(p, x1, y1), P(q, x1, y1), P(q, x0, y0)], n.toArray(), [[0, 0], [r * 2, 0], [r * 2, l], [0, l]], s, c); }
  // surface from rings: R[i][j]=[x,y,z]; smooth normals; closed around j
  loft(R, s, c, cap = true) {
    const I = R.length, J = R[0].length, a = V(), d = V(), n = V(); let vol = 0; { const cs = R.map(r => { const m = [0, 0, 0]; for (const q of r) for (let k = 0; k < 3; k++) m[k] += q[k] / J; return m; }); for (let i = 0; i < I - 1; i++) for (let j = 0; j < J; j++) { const p = R[i][j], q = R[i][(j + 1) % J], w = R[i + 1][j], c = cs[i]; a.set(q[0] - p[0], q[1] - p[1], q[2] - p[2]); d.set(w[0] - p[0], w[1] - p[1], w[2] - p[2]); n.crossVectors(a, d); vol += n.x * (p[0] - c[0]) + n.y * (p[1] - c[1]) + n.z * (p[2] - c[2]); } } if (vol < 0) R = R.map(r => [...r].reverse());
    const b = this.nv, g = (i, j) => R[clamp(i, 0, I - 1)][(j + J) % J];
    for (let i = 0; i < I; i++) for (let j = 0; j <= J; j++) { const q = g(i, j), l = g(i, j - 1), r = g(i, j + 1), u = g(i - 1, j), w = g(i + 1, j); a.set(r[0] - l[0], r[1] - l[1], r[2] - l[2]); d.set(w[0] - u[0], w[1] - u[1], w[2] - u[2]); n.crossVectors(a, d).normalize(); this.p.push(...q); this.n.push(n.x, n.y, n.z); this.u.push(i / (I - 1), j / J); this.s.push(...s); this.c.push(...c); }
    for (let i = 0; i < I - 1; i++) for (let j = 0; j < J; j++) { const q = b + i * (J + 1) + j; this.i.push(q, q + 1, q + J + 1, q + 1, q + J + 2, q + J + 1); }
    if (cap) for (const [i, f] of [[0, 1], [I - 1, 0]]) { const o = this.nv, m = [0, 0, 0]; for (const q of R[i]) for (let k = 0; k < 3; k++) m[k] += q[k] / J; const e = R[i ? I - 2 : 1], w = [0, 0, 0]; for (const q of e) for (let k = 0; k < 3; k++) w[k] += q[k] / J; n.set(m[0] - w[0], m[1] - w[1], m[2] - w[2]).normalize(); for (const q of [m, ...R[i]]) { this.p.push(...q); this.n.push(n.x, n.y, n.z); this.u.push(i ? 1 : 0, 0); this.s.push(...s); this.c.push(...c); } for (let j = 0; j < J; j++) f ? this.i.push(o, o + 1 + (j + 1) % J, o + 1 + j) : this.i.push(o, o + 1 + j, o + 1 + (j + 1) % J); }
  }
  tube(P, r, s, c, J = 8) { // round bar through points
    const R = [], u = V(), d = V(), a = V(), b = V(); P.forEach((p, i) => { const q = P[Math.max(i - 1, 0)], w = P[Math.min(i + 1, P.length - 1)]; d.set(w[0] - q[0], w[1] - q[1], w[2] - q[2]).normalize(); u.set(0, 1, 0); if (Math.abs(d.y) > .9) u.set(1, 0, 0); a.crossVectors(d, u).normalize(); b.crossVectors(a, d); const rr = Array.isArray(r) ? r[i] : r, l = []; for (let j = 0; j < J; j++) { const h = j / J * 6.2832, x = Math.cos(h) * rr, y = Math.sin(h) * rr; l.push([p[0] + a.x * x + b.x * y, p[1] + a.y * x + b.y * y, p[2] + a.z * x + b.z * y]); } R.push(l); }); this.loft(R, s, c);
  }
  cyl(x, y0, y1, z, r0, r1, s, c, J = 14) { const ring = (y, r) => Array.from({ length: J }, (_, j) => [x + Math.cos(j / J * 6.2832) * r, y, z - Math.sin(j / J * 6.2832) * r]); const b = this.nv; this.loft([ring(y0, r0), ring(y1, Math.max(r1, .001))], s, c); for (let k = b; k < this.nv; k++) { const f = this.u[k * 2]; if (k < b + 2 * (J + 1)) { this.u[k * 2] = this.u[k * 2 + 1] * r0 * 6.28; this.u[k * 2 + 1] = f * (y1 - y0); } } }
  build() { const g = new T.BufferGeometry(), f = (n, a, k) => g.setAttribute(n, new T.Float32BufferAttribute(a, k)); f('position', this.p, 3); f('normal', this.n, 3); f('uv', this.u, 2); f('st', this.s, 4); f('col', this.c, 3); g.setIndex(this.nv > 65535 ? new T.Uint32BufferAttribute(this.i, 1) : new T.Uint16BufferAttribute(this.i, 1)); g.computeBoundingSphere(); return g; }
}
export const triGeo = new T.BufferGeometry(); triGeo.setAttribute('position', new T.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3));
