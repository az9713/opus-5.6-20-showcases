import * as T from 'three';
export const rng = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
export const clamp = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, mix = (a, b, t) => a + (b - a) * t, ss = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
export const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z);
const tri = new T.BufferGeometry(); tri.setAttribute('position', new T.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3));
export const triGeo = tri, FSV = `in vec3 position; void main(){ gl_Position=vec4(position.xy,0.,1.); }`;
export const HF = { type: T.HalfFloatType, minFilter: T.LinearFilter, magFilter: T.LinearFilter, depthBuffer: false }, FF = { type: T.FloatType, minFilter: T.NearestFilter, magFilter: T.NearestFilter, depthBuffer: false };
// full screen passes
export class Passes {
  constructor(R) { this.R = R; this.s = new T.Scene(); this.c = new T.Camera(); this.m = new T.Mesh(tri); this.m.frustumCulled = false; this.s.add(this.m); }
  mat(fs, uniforms, o = {}) { return new T.RawShaderMaterial({ glslVersion: T.GLSL3, vertexShader: FSV, fragmentShader: fs, uniforms, depthTest: false, depthWrite: false, ...o }); }
  run(m, rt) { this.m.material = m; this.R.setRenderTarget(rt); this.R.render(this.s, this.c); }
}
// mesh builder: position, normal, uv in metres (u = along the grain), aM = (material id, random)
const _a = V(), _b = V(), _c = V(), rnd = rng(77);
export class Geo {
  constructor() { this.P = []; this.N = []; this.U = []; this.M = []; this.I = []; }
  get n() { return this.P.length / 3; }
  surf(nu, nv, f, id, { uv, r = rnd() } = {}) { // f(u,v) -> [x,y,z]; smooth normals
    const o = this.n, p = [], N = new Float32Array((nu + 1) * (nv + 1) * 3);
    for (let i = 0; i <= nu; i++) for (let j = 0; j <= nv; j++) { const u = i / nu, v = j / nv, q = f(u, v); p.push(q[0], q[1], q[2]); this.U.push(...(uv ? uv(u, v, q) : [q[0], q[1]])); this.M.push(id, r); }
    const k = (i, j) => (i * (nv + 1) + j) * 3; for (let i = 0; i <= nu; i++) for (let j = 0; j <= nv; j++) { const a = k(Math.min(i + 1, nu), j), b = k(Math.max(i - 1, 0), j), c = k(i, Math.min(j + 1, nv)), d = k(i, Math.max(j - 1, 0)); _a.set(p[a] - p[b], p[a + 1] - p[b + 1], p[a + 2] - p[b + 2]); _b.set(p[c] - p[d], p[c + 1] - p[d + 1], p[c + 2] - p[d + 2]); _c.crossVectors(_a, _b); const l = _c.length(); if (l > 1e-9) _c.divideScalar(l); else _c.set(0, 1, 0); N.set([_c.x, _c.y, _c.z], k(i, j)); }
    for (const x of p) this.P.push(x); for (const x of N) this.N.push(x);
    for (let i = 0; i < nu; i++) for (let j = 0; j < nv; j++) { const a = o + i * (nv + 1) + j, b = a + nv + 1; this.I.push(a, b, a + 1, b, b + 1, a + 1); } return this;
  }
  quad(a, b, c, d, id, uvs, r = rnd()) { const o = this.n, n = V().crossVectors(V().subVectors(b, a), V().subVectors(d, a)).normalize(), w = a.distanceTo(b), h = a.distanceTo(d); const u = uvs || [[0, 0], [w, 0], [w, h], [0, h]]; [a, b, c, d].forEach((p, i) => { this.P.push(p.x, p.y, p.z); this.N.push(n.x, n.y, n.z); this.U.push(...u[i]); this.M.push(id, r); }); this.I.push(o, o + 1, o + 2, o, o + 2, o + 3); return this; }
  box(c, s, id, q) { // c centre, s full size
    const r = rnd(), h = [s[0] / 2, s[1] / 2, s[2] / 2], C = V(...c), ax = [V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)]; if (q) ax.forEach(v => v.applyQuaternion(q));
    for (let k = 0; k < 3; k++) for (const sg of [-1, 1]) { const a = (k + 1) % 3, b = (k + 2) % 3, L = s[a] >= s[b] ? a : b, W = L === a ? b : a, p = (i, j) => C.clone().addScaledVector(ax[k], sg * h[k]).addScaledVector(ax[L], i * h[L]).addScaledVector(ax[W], j * h[W]); const o = r * 9; const A = p(-1, -1), B = p(1, -1), D = p(1, 1), E = p(-1, 1); this.quad(A, B, D, E, id, [[o, 0], [o + s[L], 0], [o + s[L], s[W]], [o, s[W]]], r); const n = ax[k].clone().multiplyScalar(sg); for (let i = 1; i <= 4; i++) { const z = this.N.length - i * 3; this.N[z] = n.x; this.N[z + 1] = n.y; this.N[z + 2] = n.z; } } return this;
  }
  tube(pts, r, id, seg = 8, cap = true) { // r number or f(t)
    const R = typeof r === 'function' ? r : () => r, n = pts.length, F = [], up = V(0, 1, 0); let L = 0; const ls = [0]; for (let i = 1; i < n; i++) ls.push(L += pts[i].distanceTo(pts[i - 1]));
    let side = null; for (let i = 0; i < n; i++) { const d = V().subVectors(pts[Math.min(i + 1, n - 1)], pts[Math.max(i - 1, 0)]).normalize(); if (!side) side = Math.abs(d.y) > .9 ? V(1, 0, 0) : V().crossVectors(d, up).normalize(); side = side.clone().addScaledVector(d, -side.dot(d)).normalize(); F.push([side, V().crossVectors(d, side)]); }
    const o0 = rnd() * 9; this.surf(n - 1, seg, (u, v) => { const i = Math.round(u * (n - 1)), a = v * Math.PI * 2, q = R(ls[i] / L), [s, t] = F[i], p = pts[i]; return [p.x + (s.x * Math.cos(a) + t.x * Math.sin(a)) * q, p.y + (s.y * Math.cos(a) + t.y * Math.sin(a)) * q, p.z + (s.z * Math.cos(a) + t.z * Math.sin(a)) * q]; }, id, { uv: (u, v) => [o0 + ls[Math.round(u * (n - 1))], v * R(.5) * 6.28] });
    { const w = seg + 1, b = this.n - n * w; for (let i = 0; i < n; i++) { const a = (b + i * w) * 3, c = a + seg * 3; for (let k = 0; k < 3; k++) { const m = this.N[a + k] + this.N[c + k]; this.N[a + k] = this.N[c + k] = m / 2; } } }
    if (cap) for (const e of [0, n - 1]) { const o = this.n, d = V().subVectors(pts[e], pts[e ? n - 2 : 1]).normalize(), [s, t] = F[e], q = R(e ? 1 : 0), p = pts[e]; if (q < .004) continue; const rr = rnd(); for (let k = 0; k < seg; k++) { const a = k / seg * 6.2832; this.P.push(p.x + (s.x * Math.cos(a) + t.x * Math.sin(a)) * q, p.y + (s.y * Math.cos(a) + t.y * Math.sin(a)) * q, p.z + (s.z * Math.cos(a) + t.z * Math.sin(a)) * q); this.N.push(d.x, d.y, d.z); this.U.push(Math.cos(a) * q, Math.sin(a) * q); this.M.push(id, rr); } for (let k = 1; k < seg - 1; k++) this.I.push(o, o + k, o + k + 1); } return this;
  }
  cyl(a, b, r0, r1, id, seg = 10) { return this.tube([a, b], t => mix(r0, r1, t), id, seg); }
  lathe(pr, at, id, { seg = 12, q, s = 1 } = {}) { // pr: [[radius,height],...]
    const n = pr.length; let L = [0]; for (let i = 1; i < n; i++) L.push(L[i - 1] + Math.hypot(pr[i][0] - pr[i - 1][0], pr[i][1] - pr[i - 1][1])); return this.surf(n - 1, seg, (u, v) => { const p = pr[Math.round(u * (n - 1))], a = v * 6.283185; _a.set(Math.cos(a) * p[0] * s, p[1] * s, Math.sin(a) * p[0] * s); if (q) _a.applyQuaternion(q); return [at.x + _a.x, at.y + _a.y, at.z + _a.z]; }, id, { uv: (u, v) => [L[Math.round(u * (n - 1))] * s, v * 1.2] }); }
  build() { const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(this.P, 3)); g.setAttribute('normal', new T.Float32BufferAttribute(this.N, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(this.U, 2)); g.setAttribute('aM', new T.Float32BufferAttribute(this.M, 2)); g.setIndex(this.I); return g; }
}
export const spline = (p, n) => new T.CatmullRomCurve3(p.map(a => a.isVector3 ? a : V(...a)), false, 'centripetal').getPoints(n);
