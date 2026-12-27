import * as T from 'three';
export function rng(s) { return () => { s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
const SR = rng(7), NN = 32, ND = new Float32Array(NN ** 3); for (let i = 0; i < ND.length; i++) ND[i] = SR();
const w = v => ((v % NN) + NN) % NN;
export function noise(x, y, z) { const a = Math.floor(x), b = Math.floor(y), c = Math.floor(z), s = v => v * v * (3 - 2 * v), u = s(x - a), v = s(y - b), k = s(z - c), g = (i, j, l) => ND[w(a + i) + NN * (w(b + j) + NN * w(c + l))], m = (p, q, t) => p + (q - p) * t; return m(m(m(g(0, 0, 0), g(1, 0, 0), u), m(g(0, 1, 0), g(1, 1, 0), u), v), m(m(g(0, 0, 1), g(1, 0, 1), u), m(g(0, 1, 1), g(1, 1, 1), u), v), k); }
export const fbm = (x, y, z) => noise(x, y, z) * .55 + noise(x * 2.1 + 5, y * 2.1, z * 2.1) * .28 + noise(x * 4.3, y * 4.3 + 9, z * 4.3) * .17;
export function noise3DTexture() { // 128^3, 4 texels for each lattice cell with a smooth interpolation: soft and fast
  const S = 128, d = new Uint8Array(S ** 3); let n = 0; const lat = new Float32Array(NN ** 3); lat.set(ND); const f = [], q = []; for (let i = 0; i < S; i++) { const t = i / 4; f.push(Math.floor(t)); const r = t - Math.floor(t); q.push(r * r * (3 - 2 * r)); }
  for (let z = 0; z < S; z++) for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { const a = f[x], b = f[y], c = f[z], A = (a + 1) % NN, B = ((b + 1) % NN) * NN, C = ((c + 1) % NN) * NN * NN, b0 = b * NN, c0 = c * NN * NN, u = q[x], v = q[y], k = q[z];
    const l = (p, r, t) => p + (r - p) * t; d[n++] = 255 * l(l(l(lat[a + b0 + c0], lat[A + b0 + c0], u), l(lat[a + B + c0], lat[A + B + c0], u), v), l(l(lat[a + b0 + C], lat[A + b0 + C], u), l(lat[a + B + C], lat[A + B + C], u), v), k); }
  const t = new T.Data3DTexture(d, S, S, S); t.format = T.RedFormat; t.type = T.UnsignedByteType; t.minFilter = t.magFilter = T.LinearFilter; t.wrapS = t.wrapT = t.wrapR = T.RepeatWrapping; t.unpackAlignment = 1; t.needsUpdate = true; return t;
}
// surface nets: mesh from a distance function f(x,y,z) inside a box
export function nets(f, lo, hi, step) {
  const n = lo.map((l, i) => Math.ceil((hi[i] - l) / step) + 1), [nx, ny, nz] = n, g = new Float32Array(nx * ny * nz), id = (i, j, k) => i + nx * (j + ny * k), P = i => lo[0] + i * step, Q = j => lo[1] + j * step, S = k => lo[2] + k * step;
  for (let k = 0; k < nz; k++) for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) g[id(i, j, k)] = f(P(i), Q(j), S(k));
  const vi = new Int32Array(g.length).fill(-1), pos = [], ix = []; const E = [[0, 1], [2, 3], [4, 5], [6, 7], [0, 2], [1, 3], [4, 6], [5, 7], [0, 4], [1, 5], [2, 6], [3, 7]];
  for (let k = 0; k < nz - 1; k++) for (let j = 0; j < ny - 1; j++) for (let i = 0; i < nx - 1; i++) { const c = []; let m = 0; for (let q = 0; q < 8; q++) { c[q] = g[id(i + (q & 1), j + (q >> 1 & 1), k + (q >> 2))]; if (c[q] < 0) m |= 1 << q; } if (!m || m === 255) continue; let s = [0, 0, 0], e = 0; for (const [a, b] of E) if ((c[a] < 0) !== (c[b] < 0)) { const t = c[a] / (c[a] - c[b]); e++; for (let d = 0; d < 3; d++) { const p = a >> d & 1, r = b >> d & 1; s[d] += p + (r - p) * t; } } vi[id(i, j, k)] = pos.length / 3; pos.push(P(i) + s[0] / e * step, Q(j) + s[1] / e * step, S(k) + s[2] / e * step); }
  const quad = (a, b, c, d, fl) => { if (a < 0 || b < 0 || c < 0 || d < 0) return; fl ? ix.push(a, b, c, a, c, d) : ix.push(a, c, b, a, d, c); };
  for (let k = 1; k < nz - 1; k++) for (let j = 1; j < ny - 1; j++) for (let i = 1; i < nx - 1; i++) { const o = g[id(i, j, k)] < 0; if (o !== g[id(i + 1, j, k)] < 0) quad(vi[id(i, j - 1, k - 1)], vi[id(i, j, k - 1)], vi[id(i, j, k)], vi[id(i, j - 1, k)], o); if (o !== g[id(i, j + 1, k)] < 0) quad(vi[id(i - 1, j, k - 1)], vi[id(i - 1, j, k)], vi[id(i, j, k)], vi[id(i, j, k - 1)], o); if (o !== g[id(i, j, k + 1)] < 0) quad(vi[id(i - 1, j - 1, k)], vi[id(i, j - 1, k)], vi[id(i, j, k)], vi[id(i - 1, j, k)], o); }
  const G = new T.BufferGeometry(); G.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); G.setIndex(ix); G.computeVertexNormals(); return G;
}
// distance helpers for nets
const cl = (x, a, b) => Math.min(b, Math.max(a, x));
export const capsule = (x, y, z, a, b, ra, rb) => { const bx = b[0] - a[0], by = b[1] - a[1], bz = b[2] - a[2], px = x - a[0], py = y - a[1], pz = z - a[2], t = cl((px * bx + py * by + pz * bz) / (bx * bx + by * by + bz * bz), 0, 1); return Math.hypot(px - bx * t, py - by * t, pz - bz * t) - (ra + (rb - ra) * t); };
export const ell = (x, y, z, c, r) => { const a = (x - c[0]), b = (y - c[1]), d = (z - c[2]), k0 = Math.hypot(a / r[0], b / r[1], d / r[2]), k1 = Math.hypot(a / r[0] ** 2, b / r[1] ** 2, d / r[2] ** 2); return k1 < 1e-6 ? -Math.min(...r) : k0 * (k0 - 1) / k1; };
export const smin = (a, b, k) => { const h = Math.max(k - Math.abs(a - b), 0) / k; return Math.min(a, b) - h * h * k * .25; };
// Geo: one merged mesh with colour, anchor (for growth) and material numbers
const M4 = new T.Matrix4(), N3 = new T.Matrix3(), VV = new T.Vector3();
export class Geo {
  constructor() { this.p = []; this.n = []; this.c = []; this.a = []; this.m = []; this.i = []; }
  add(g, { at = [0, 0, 0], rot = [0, 0, 0], sc = 1, col = [1, 1, 1], anc = null, rnd = 0, sway = 0, gloss = .1, emi = 0, kind = 0, mat = null, colf = null, ancf = null } = {}) {
    const s = Array.isArray(sc) ? sc : [sc, sc, sc]; const M = mat || M4.compose(new T.Vector3(...at), new T.Quaternion().setFromEuler(new T.Euler(...rot)), new T.Vector3(...s)); N3.getNormalMatrix(M); const P = g.attributes.position, Q = g.attributes.normal, o = this.p.length / 3, A = anc || [at[0], 0, at[2]];
    for (let i = 0; i < P.count; i++) { VV.fromBufferAttribute(P, i).applyMatrix4(M); this.p.push(VV.x, VV.y, VV.z); const cc = colf ? colf(VV, i) : col; VV.fromBufferAttribute(Q, i).applyMatrix3(N3).normalize(); this.n.push(VV.x, VV.y, VV.z); this.c.push(cc[0], cc[1], cc[2]); const an = ancf ? ancf(this.p[this.p.length - 3]) : A; this.a.push(an[0], an[1], an[2], rnd); this.m.push(sway, gloss, emi, kind); }
    if (g.index) for (let i = 0; i < g.index.count; i++) this.i.push(o + g.index.getX(i)); else for (let i = 0; i < P.count; i++) this.i.push(o + i); return this;
  }
  get verts() { return this.p.length / 3; }
  build() { const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(this.p, 3)); g.setAttribute('normal', new T.Float32BufferAttribute(this.n, 3)); g.setAttribute('aCol', new T.Float32BufferAttribute(this.c, 3)); g.setAttribute('aAnc', new T.Float32BufferAttribute(this.a, 4)); g.setAttribute('aMat', new T.Float32BufferAttribute(this.m, 4)); g.setIndex(this.i); return g; }
}
export const tube = (pts, rad, seg = 24, rs = 8) => { // tapered tube: rad(t) or number
  const c = new T.CatmullRomCurve3(pts.map(p => new T.Vector3(...p))), g = new T.TubeGeometry(c, seg, 1, rs, false), P = g.attributes.position; if (typeof rad === 'number') { const r = rad; rad = () => r; } for (let i = 0; i <= seg; i++) { const o = c.getPointAt(i / seg), r = rad(i / seg); for (let j = 0; j <= rs; j++) { const k = i * (rs + 1) + j; P.setXYZ(k, o.x + (P.getX(k) - o.x) * r, o.y + (P.getY(k) - o.y) * r, o.z + (P.getZ(k) - o.z) * r); } } return g; };
export const lathe = (pts, seg = 24) => new T.LatheGeometry(pts.map(p => new T.Vector2(p[0], p[1])), seg);
export const box = (x, y, z) => new T.BoxGeometry(x, y, z);
export const cyl = (a, b, h, s = 16, open = false) => new T.CylinderGeometry(a, b, h, s, 1, open);
export const extr = (pts, depth, bevel = 0) => { const s = new T.Shape(pts.map(p => new T.Vector2(...p))); const g = new T.ExtrudeGeometry(s, { depth, bevelEnabled: bevel > 0, bevelSize: bevel, bevelThickness: bevel, bevelSegments: 2, curveSegments: 12 }); g.translate(0, 0, -depth / 2); return g; };
export function rock(seed, sc = [1, 1, 1], detail = 5, cuts = 9) { const r = rng(seed), g = new T.IcosahedronGeometry(1, detail * 3), P = g.attributes.position, pl = []; for (let i = 0; i < cuts; i++) { const v = new T.Vector3(r() * 2 - 1, r() * 1.6 - .5, r() * 2 - 1).normalize(); pl.push([v, .62 + r() * .28]); } const o = r() * 90, v = new T.Vector3();
  for (let i = 0; i < P.count; i++) { v.fromBufferAttribute(P, i); for (const [n, d] of pl) { const e = v.dot(n) - d; if (e > 0) v.addScaledVector(n, -e * .92); } const q = 1 + (fbm(v.x * 2.2 + o, v.y * 2.2, v.z * 2.2) - .5) * .34 + (noise(v.x * 9 + o, v.y * 9, v.z * 9) - .5) * .05; P.setXYZ(i, v.x * q * sc[0], v.y * q * sc[1], v.z * q * sc[2]); }
  return weld(g); }
export function weld(g) { const P = g.attributes.position, map = new Map(), pos = [], ix = []; for (let i = 0; i < P.count; i++) { const k = `${Math.round(P.getX(i) * 1e4)},${Math.round(P.getY(i) * 1e4)},${Math.round(P.getZ(i) * 1e4)}`; let id = map.get(k); if (id === undefined) { id = pos.length / 3; map.set(k, id); pos.push(P.getX(i), P.getY(i), P.getZ(i)); } ix.push(id); } const o = new T.BufferGeometry(); o.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); o.setIndex(ix); o.computeVertexNormals(); return o; }
