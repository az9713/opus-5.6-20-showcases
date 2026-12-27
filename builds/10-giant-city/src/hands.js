import * as T from 'three'; import { mk } from './glsl.js'; import { Geo } from './util.js';
// One continuous skin per hand. A signed distance field (centimetres) is meshed with surface nets, then skinned to 17 bones.
// Rest pose: LEFT hand, back of the hand toward +z, fingers toward +y, thumb toward +x. Origin = wrist.
const V = (x, y, z) => [x, y, z], sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], add = (a, b, s = 1) => [a[0] + b[0] * s, a[1] + b[1] * s, a[2] + b[2] * s];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], len = a => Math.sqrt(a[0] * a[0] + a[1] * a[1] + a[2] * a[2]), norm = a => { const l = len(a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; }, cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const clamp = (x, a, b) => x < a ? a : x > b ? b : x, ss = (a, b, x) => { x = clamp((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); };
const hyp = (x, y, z) => Math.sqrt(x * x + y * y + z * z), hy2 = (x, y) => Math.sqrt(x * x + y * y);
const smin = (a, b, k) => { const h = Math.max(k - Math.abs(a - b), 0) / k; return Math.min(a, b) - h * h * k * 0.25; };
const FINGERS = [ // base joint, direction angle (deg, + toward the thumb), lengths, base radius
  { b: V(2.95, 9.0, .25), a: 6.5, l: [4.3, 2.65, 2.25], r: .98 },
  { b: V(.85, 9.5, .52), a: 1, l: [4.8, 3.0, 2.35], r: 1.0 },
  { b: V(-1.2, 9.0, .36), a: -5, l: [4.45, 2.8, 2.3], r: .95 },
  { b: V(-3.05, 8.0, -.02), a: -13, l: [3.5, 2.05, 2.0], r: .82 },
];
const CH = FINGERS.map(f => {
  const A = f.a * Math.PI / 180, d = [Math.sin(A), Math.cos(A), 0], lat = [Math.cos(A), -Math.sin(A), 0], bend = [0.05, 0.12, 0.2];
  let p = f.b, J = [p]; const dirs = []; let ang = 0;
  for (let i = 0; i < 3; i++) { ang += bend[i]; const q = [d[0] * Math.cos(ang), d[1] * Math.cos(ang), -Math.sin(ang)]; dirs.push(q); p = add(p, q, f.l[i]); J.push(p); }
  return { J, dirs, lat, r: f.r, l: f.l };
});
{ // thumb: carpal joint, metacarpal, proximal, distal
  const J = [V(2.1, 1.9, -.75), V(4.75, 5.1, -1.05), V(6.55, 7.95, -.95), V(7.75, 10.55, -.75)]; const dirs = [0, 1, 2].map(i => norm(sub(J[i + 1], J[i])));
  CH.push({ J, dirs, lat: norm(cross(dirs[1], norm(V(-.62, .12, .78)))), r: 1.12, l: [0, 1, 2].map(i => len(sub(J[i + 1], J[i]))), thumb: true });
}
for (const c of CH) { c.mid = [0, 1, 2].map(i => (c.J[0][i] + c.J[3][i]) / 2); c.bound = len(sub(c.J[3], c.J[0])) / 2 + 1.5; }
for (const c of CH) c.dor = c.dirs.map(d => norm(cross(c.lat, d)));
// radius along a finger, u in 0..3 (joint numbers)
const RK = [[0, 1.05], [.3, .97], [.62, .90], [.88, .935], [1, .95], [1.14, .92], [1.5, .84], [1.86, .84], [2, .845], [2.2, .80], [2.55, .755], [2.8, .66], [3, .46]];
const TK = [[0, 1.25], [.5, 1.22], [.85, 1.08], [1, 1.08], [1.25, .99], [1.6, .92], [1.9, .97], [2, .98], [2.25, .97], [2.6, .90], [2.85, .72], [3, .50]];
const rad = (K, u) => { for (let i = 1; i < K.length; i++) if (u <= K[i][0]) { const a = K[i - 1], b = K[i], t = (u - a[0]) / (b[0] - a[0]); return a[1] + (b[1] - a[1]) * t; } return K[K.length - 1][1]; };
const tmp = { d: 0, u: 0, lx: 0, dz: 0, r: 1 };
function finger(c, p) { // distance, joint coordinate, side offset, back offset
  let best = 1e9; const K = c.thumb ? TK : RK; const o0 = p[0] - c.mid[0], o1 = p[1] - c.mid[1], o2 = p[2] - c.mid[2], far = Math.sqrt(o0 * o0 + o1 * o1 + o2 * o2) - c.bound; if (far > 2.2) { tmp.u = 0; tmp.lx = 0; tmp.dz = 0; return tmp.d = far; }
  for (let i = 0; i < 3; i++) {
    const a = c.J[i], d = c.dirs[i], L = c.l[i] - (i === 2 ? .52 * c.r : 0), v0 = p[0] - a[0], v1 = p[1] - a[1], v2 = p[2] - a[2];
    const h = clamp(v0 * d[0] + v1 * d[1] + v2 * d[2], 0, L), u = i + h / c.l[i] * (i === 2 ? c.l[2] / L : 1);
    const q0 = v0 - d[0] * h, q1 = v1 - d[1] * h, q2 = v2 - d[2] * h, n = c.dor[i];
    const x = q0 * c.lat[0] + q1 * c.lat[1] + q2 * c.lat[2], z = q0 * n[0] + q1 * n[1] + q2 * n[2], ax = q0 * d[0] + q1 * d[1] + q2 * d[2];
    const R = rad(K, u) * c.r;
    // the pad is fuller on the palm side, the back of the tip is flatter
    const tip = ss(2.1, 2.5, u), zz = z > 0 ? z * (1 + .20 * tip) : z * (1.03 - .05 * tip);
    let D = Math.sqrt(x * x * .94 + zz * zz + ax * ax) - R;
    if (D < best) { best = D; tmp.u = u; tmp.lx = x / R; tmp.dz = z / R; tmp.r = R; }
  }
  // creases of the joints on the back
  tmp.d = best; return best;
}
const mkCone = (a, b, ra, rb) => { const ba = sub(b, a); return [...a, ...ba, 1 / dot(ba, ba), ra, rb - ra]; };
function cone(p, c) { const x = p[0] - c[0], y = p[1] - c[1], z = p[2] - c[2]; let h = (x * c[3] + y * c[4] + z * c[5]) * c[6]; h = h < 0 ? 0 : h > 1 ? 1 : h; return hyp(x - c[3] * h, y - c[4] * h, z - c[5] * h) - c[7] - c[8] * h; }
const ell = (p, c, r) => { const x = (p[0] - c[0]) / r[0], y = (p[1] - c[1]) / r[1], z = (p[2] - c[2]) / r[2], k = Math.sqrt(x * x + y * y + z * z); return (k - 1) * Math.min(r[0], r[1], r[2]) * (k > 1 ? 1 : .9); };
const W0 = [V(1.5, .9, .05), V(.55, .8, .22), V(-.5, .8, .15), V(-1.45, .9, -.05)], MC = W0.map((w, i) => mkCone(w, add(CH[i].J[0], [0, -.4, -.22]), 1.22, i === 3 ? .98 : 1.08)), KN = [.80, .86, .78, .68];
const E0 = V(.1, 5.2, -.55), E0r = V(3.5, 4.6, 1.15), E1 = V(2.25, 3.5, -1.15), E1r = V(1.65, 2.9, 1.25), E2 = V(-2.25, 3.4, -.85), E2r = V(1.3, 3.3, 1.2), E3 = V(-1.85, -1.9, .95), E3r = V(.92, 1.05, .85), E4 = V(2.6, -15, .5), E4r = V(1.6, 9, 1.7), E5 = V(-1.4, -17, 1.5), E5r = V(1.7, 9, 1.4);
function palm(p) {
  let d = 1e9; const y = p[1]; if (y > 14) return y - 12;
  if (y > -6) {
  for (let i = 0; i < 4; i++) d = smin(d, cone(p, MC[i]), 1.1); // metacarpals
  d = smin(d, ell(p, E0, E0r), 1.0);
  d = smin(d, ell(p, E1, E1r), 1.3); // thenar
  d = smin(d, ell(p, E2, E2r), 1.2); // hypothenar
  if (y > 5) for (let i = 0; i < 4; i++) { const e = CH[i].J[0]; d = smin(d, hyp(p[0] - e[0], (p[1] - e[1] + .1) * .82, p[2] - e[2] - .30) - KN[i], .55); }
  }
  // wrist and forearm: ellipse whose radii change along the arm
  const k = -y, rx = 2.62 + .25 * ss(1, -2, y) * 0 + 1.55 * ss(3.5, 19, k) - .25 * ss(24, 36, k), rz = 1.86 + 1.75 * ss(3, 19, k), cx = -.15 * ss(4, 18, k), cz = -.18 - .35 * ss(4, 18, k);
  const ex = (p[0] - cx) / rx, ez = (p[2] - cz) / rz, sq = Math.sqrt(Math.sqrt((ex * ex + ez * ez) ** 2 - .30 * ex * ex * ez * ez));
  let f = (sq - 1) * Math.min(rx, rz) * .95; if (y > 1.2) f = hy2(Math.max(f, 0), y - 1.2) + Math.min(f, 0); if (k > 5) f = Math.max(f, k - 5);
  f = smin(f, ell(p, E3, E3r), .7); // head of the ulna
  f = smin(f, ell(p, E4, E4r), 1.4); // brachioradialis
  f = smin(f, ell(p, E5, E5r), 1.2); // extensors
  return smin(d, f, 1.5);
}
// veins and tendons on the back: polylines in x,y; the height follows the surface
const VEINS = [
  [[-2.1, 7.6], [-1.9, 6.4], [-1.2, 5.3], [-1.0, 4.0], [-.2, 2.7], [.5, 1.2], [1.0, -1.0], [1.7, -4], [1.5, -8], [2.2, -13], [1.6, -19], [2.0, -30]],
  [[-.1, 8.2], [-.3, 6.8], [-1.2, 5.3]], [[1.9, 8.0], [1.5, 6.6], [1.7, 5.2], [1.1, 3.9], [.5, 2.6], [.5, 1.2]], [[1.5, 6.6], [.4, 5.7], [-.3, 6.8]],
  [[3.4, 4.6], [2.7, 3.2], [2.1, 1.4], [2.0, -1.0], [1.7, -4]], [[-1.0, 4.0], [-1.9, 2.6], [-1.5, .6], [-.9, -2.2], [-.7, -6.5], [.4, -10.5], [1.5, -14]], [[-.7, -6.5], [-1.9, -11], [-1.6, -17], [-2.2, -26]], [[-1.9, -11], [-3.0, -15], [-3.2, -24]],
];
const segD = (x, y, a, b) => { const bx = b[0] - a[0], by = b[1] - a[1], h = clamp(((x - a[0]) * bx + (y - a[1]) * by) / (bx * bx + by * by), 0, 1); return hy2(x - a[0] - bx * h, y - a[1] - by * h); };
function veinAt(p) { let m = 9; const wx = p[0] + .16 * Math.sin(p[1] * 1.9 + p[0]), wy = p[1] + .12 * Math.sin(p[0] * 2.3); for (const l of VEINS) for (let i = 1; i < l.length; i++) m = Math.min(m, segD(wx, wy, l[i - 1], l[i])); return m; }
function relief(p) { // height that is added on the back (cm)
  if (p[2] < -.6) return 0; const back = ss(-.3, .7, p[2]); let h = 0;
  const v = veinAt(p), wv = p[1] < -2 ? .30 : .22; h += (p[1] < -2 ? .02 : .034) * Math.exp(-(v * v) / (wv * wv));
  if (p[1] > -1 && p[1] < 10) for (let i = 0; i < 4; i++) { const e = CH[i].J[0], d = segD(p[0], p[1], [.5 - i * .42, .3], [e[0], e[1] - .7]); h += .085 * Math.exp(-(d * d) / .06) * ss(0, 2.5, p[1]) * ss(e[1] + .2, e[1] - 1.6, p[1]); }
  if (p[1] > 2 && p[1] < 9.5) for (let i = 0; i < 3; i++) { const a = CH[i].J[0], b = CH[i + 1].J[0], d = segD(p[0], p[1], [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - .1], [.35 - i * .45, 3]); h -= .13 * Math.exp(-(d * d) / .16); }
  if (p[1] < -2) for (const x of [.55, -.5]) { const d = Math.abs(p[0] - x + .02 * p[1]); h += .07 * Math.exp(-(d * d) / .06) * ss(-12, -3, p[1]); }
  return h * back;
}
function field(p) {
  const P = palm(p); let d = P;
  if (p[1] > .5) for (const c of CH) { const f = finger(c, p); d = Math.min(d, smin(P, f, c.thumb ? 1.5 : .75)); }
  return d;
}
const fieldR = p => { const d = field(p); return Math.abs(d) < .45 ? d - relief(p) : d; };

function buildHandGeometry(cell = .15) {
  const mn = [-6, -6, -4.6], mx = [10, 21, 4.2], B = 8, n = [0, 1, 2].map(i => Math.ceil((mx[i] - mn[i]) / cell / B) * B), [nx, ny, nz] = n, sx = nx + 1, sy = ny + 1;
  const F = new Float32Array(sx * sy * (nz + 1)).fill(1), id = (i, j, k) => i + sx * (j + sy * k), at = (i, j, k) => [mn[0] + i * cell, mn[1] + j * cell, mn[2] + k * cell];
  const R = B * cell * .87 + .42, act = [];
  for (let k = 0; k < nz; k += B) for (let j = 0; j < ny; j += B) for (let i = 0; i < nx; i += B) {
    const c = field(at(i + B / 2, j + B / 2, k + B / 2)); if (Math.abs(c) > R) { if (c < 0) for (let c2 = 0; c2 <= B; c2++) for (let b = 0; b <= B; b++) for (let a = 0; a <= B; a++) { const q = id(i + a, j + b, k + c2); if (F[q] === 1) F[q] = -1; } continue; }
    act.push([i, j, k]);
  }
  for (const [i, j, k] of act) for (let c = 0; c <= B; c++) for (let b = 0; b <= B; b++) for (let a = 0; a <= B; a++) { const q = id(i + a, j + b, k + c); if (F[q] === 1 || F[q] === -1) F[q] = fieldR(at(i + a, j + b, k + c)); }
  const pos = [], map = new Int32Array(F.length).fill(-1), idx = [];
  for (const [bi, bj, bk] of act) for (let k = bk; k < bk + B; k++) for (let j = bj; j < bj + B; j++) for (let i = bi; i < bi + B; i++) {
    let m = 0, x = 0, y = 0, z = 0, cnt = 0; const v = []; for (let q = 0; q < 8; q++) { const f = F[id(i + (q & 1), j + (q >> 1 & 1), k + (q >> 2))]; v.push(f); if (f < 0) m |= 1 << q; }
    if (m === 0 || m === 255) continue;
    for (let a = 0; a < 8; a++) for (let s = 0; s < 3; s++) { const b = a | 1 << s; if (b === a) continue; if ((v[a] < 0) === (v[b] < 0)) continue; const t = v[a] / (v[a] - v[b]); x += (a & 1) + (s === 0 ? t : 0); y += (a >> 1 & 1) + (s === 1 ? t : 0); z += (a >> 2) + (s === 2 ? t : 0); cnt++; }
    map[id(i, j, k)] = pos.length / 3; const o = at(i, j, k); pos.push(o[0] + x / cnt * cell, o[1] + y / cnt * cell, o[2] + z / cnt * cell);
  }
  const quad = (a, b, c, d, f) => { if (a < 0 || b < 0 || c < 0 || d < 0) return; f ? idx.push(a, b, c, a, c, d) : idx.push(a, c, b, a, d, c); };
  for (const [bi, bj, bk] of act) for (let k = bk; k < bk + B; k++) for (let j = bj; j < bj + B; j++) for (let i = bi; i < bi + B; i++) {
    if (!i || !j || !k) continue; const s = F[id(i, j, k)] < 0;
    if (s !== F[id(i + 1, j, k)] < 0) quad(map[id(i, j - 1, k - 1)], map[id(i, j, k - 1)], map[id(i, j, k)], map[id(i, j - 1, k)], s);
    if (s !== F[id(i, j + 1, k)] < 0) quad(map[id(i - 1, j, k - 1)], map[id(i, j, k - 1)], map[id(i, j, k)], map[id(i - 1, j, k)], !s);
    if (s !== F[id(i, j, k + 1)] < 0) quad(map[id(i - 1, j - 1, k)], map[id(i, j - 1, k)], map[id(i, j, k)], map[id(i - 1, j, k)], s);
  }
  // normals from the field, skin weights and the data for the shader
  const N = pos.length / 3, nor = new Float32Array(N * 3), si = new Float32Array(N * 4), sw = new Float32Array(N * 4), fa = new Float32Array(N * 4), fb = new Float32Array(N * 2), e = .07;
  for (let v = 0; v < N; v++) {
    const p = [pos[v * 3], pos[v * 3 + 1], pos[v * 3 + 2]], a = fieldR([p[0] + e, p[1] - e, p[2] - e]), b = fieldR([p[0] - e, p[1] - e, p[2] + e]), c = fieldR([p[0] - e, p[1] + e, p[2] - e]), d = fieldR([p[0] + e, p[1] + e, p[2] + e]), g = norm([a - b - c + d, -a - b + c + d, -a + b - c + d]);
    nor.set(g, v * 3);
    const W = new Float32Array(17); let sum = 0, bd = 9, bi = -1, bu = 0, bl = 0, bz = 0; const inf = [];
    for (let i = 0; i < 5; i++) { const d = p[1] > .5 ? finger(CH[i], p) : 9; inf.push([Math.exp(-Math.max(d, -.3) / .16), tmp.u]); if (d < bd) { bd = d; bi = i; bu = tmp.u; bl = tmp.lx; bz = tmp.dz; } }
    const P = palm(p), wp = Math.exp(-Math.max(P, -.1) / .3); let tot = 0; for (const q of inf) tot += q[0];
    let pw = 0;
    for (let i = 0; i < 5; i++) {
      const w = inf[i][0] / (tot + 1e-9), c = CH[i], b0 = i < 4 ? 2 + i * 3 : 14; let u = inf[i][1];
      if (u < .02) u = dot(sub(p, c.J[0]), c.dirs[0]) / c.l[0]; // in front of the joint: negative
      const hw = i < 4 ? .22 : .30, a0 = ss(-hw, hw * .9, u), a1 = ss(1 - .17, 1 + .17, u), a2 = ss(2 - .2, 2 + .2, u), gate = i < 4 ? 1 : ss(.9, .1, inf[i][0] < 1e-6 ? 9 : -Math.log(inf[i][0]) * .16);
      const G = i < 4 ? a0 * ss(1.1, .25, -Math.log(inf[i][0] + 1e-9) * .16) : a0 * gate; W[b0] += w * G * (1 - a1); W[b0 + 1] += w * G * a1 * (1 - a2); W[b0 + 2] += w * G * a1 * a2; pw += w * (1 - G);
    }
    if (p[1] <= .5) pw = 1; const fore = ss(1.3, -2.2, p[1]); W[0] += pw * fore; W[1] += pw * (1 - fore);
    const o = [...W.keys()].sort((a, b) => W[b] - W[a]).slice(0, 4); for (const q of o) sum += W[q]; o.forEach((q, i) => { si[v * 4 + i] = q; sw[v * 4 + i] = W[q] / sum; });
    fa[v * 4] = bl; fa[v * 4 + 1] = bd < .35 ? bu : -1; fa[v * 4 + 2] = bz; fa[v * 4 + 3] = bi;
    fb[v * 2] = p[2] > -.4 ? Math.exp(-(veinAt(p) ** 2) / .09) * ss(-.3, .6, p[2]) * ss(.4, 0, Math.max(0, -P) * 0) : 0;
    let cav = field(add(p, g, .55)); fb[v * 2 + 1] = clamp(cav / .55, 0, 1); // ambient occlusion: how open the space in front of the skin is
  }
  const G = new T.BufferGeometry(); G.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); G.setAttribute('normal', new T.BufferAttribute(nor, 3));
  G.setAttribute('sI', new T.BufferAttribute(si, 4)); G.setAttribute('sW', new T.BufferAttribute(sw, 4)); G.setAttribute('fA', new T.BufferAttribute(fa, 4)); G.setAttribute('fB', new T.BufferAttribute(fb, 2)); G.setIndex(idx);
  return G;
}

export const S = 36; // the giant is 36 times larger than a person
const HV = `uniform mat4 bones[17]; 
void vert(inout vec3 p,inout vec3 n,inout mat4 M){ vR=p; vRN=n; vF=fA; vB=fB; mat4 m=bones[int(sI.x+.5)]*sW.x+bones[int(sI.y+.5)]*sW.y+bones[int(sI.z+.5)]*sW.z+bones[int(sI.w+.5)]*sW.w; p=(m*vec4(p,1.)).xyz; n=normalize(mat3(m)*n); M=mat4(1.); }`;
const HF = `
vec4 tri(vec3 p,vec3 n,float s){ vec3 w=pow(abs(n),vec3(4.)); w/=w.x+w.y+w.z; return texture2D(uNs,p.zy*s)*w.x+texture2D(uNs,p.xz*s)*w.y+texture2D(uNs,p.xy*s)*w.z; }
float seg(vec2 p,vec2 a,vec2 b){ vec2 d=b-a; float h=clamp(dot(p-a,d)/dot(d,d),0.,1.); return length(p-a-d*h); }
float crv(vec2 p,vec2 a,vec2 b,vec2 c,vec2 d,vec2 e,float w){ float m=min(min(seg(p,a,b),seg(p,b,c)),min(seg(p,c,d),seg(p,d,e))); return exp(-m*m/(w*w)); }
void main(){ vec3 N=normalize(vN),V=normalize(vP-uCam),n=normalize(vRN),p=vR; float back=smoothstep(-.15,.35,n.z),pl=1.-back,u=vF.y,lx=vF.x; bool fin=u>.02;
  float px=length(fwidth(p)); vec4 f1=tri(p,n,.16),f2=tri(p,n,.42),f3=tri(p,n,.05); float fine=1.-smoothstep(.02,.09,px);
  // skin relief in cm: small cells, pores, fingerprints on the pads, folds at the joints, lines of the palm
  float h=(f1.a*.55+f2.a*.45)*.022*(.5+.5*back)+f1.g*.02; float cre=0.;
  if(fin&&vF.w<4.5){ bool th=vF.w>3.5; float j1=exp(-pow((u-1.)/.15,2.))*(th?.5:1.),j2=exp(-pow((u-2.)/.11,2.)); float wb=(f3.r-.5)*3.+.6*lx*lx*sign(u-1.5); float s=sin(u*(th?52.:62.)+wb*2.2); float k=(j1+j2)*back; cre+=k*smoothstep(.1,1.,s)*.75; 
    float a=u-.02*lx*lx; float w=.022; float pc=exp(-pow((a-1.02)/w,2.))+.7*exp(-pow((a-.965)/w,2.))+exp(-pow((a-2.0)/w,2.))+.9*exp(-pow((a-.20)/w,2.))+.5*exp(-pow((a-.245)/w,2.)); cre+=pc*pl*(th?.35:.5);
    float pr=pl*smoothstep(2.15,2.45,u)*fine; float rr=length(vec2(lx*1.0,(u-2.55)*2.6)); h+=pr*.010*sin(rr*62.+f3.r*9.); }
  vec2 q=p.xy+(tri(p,n,.006).rg-.5)*.9; if(!fin||u<.35){ float c=max(crv(q,vec2(-4.,6.7),vec2(-2.4,7.1),vec2(-.6,7.35),vec2(.9,7.9),vec2(1.9,8.7),.075),crv(q,vec2(3.7,6.7),vec2(1.9,6.3),vec2(-.2,5.5),vec2(-2.,4.6),vec2(-3.2,3.5),.07)); c=max(c,crv(q,vec2(3.7,6.6),vec2(2.3,5.7),vec2(1.15,4.2),vec2(.75,2.4),vec2(1.0,.7),.085)); c=max(c,.45*crv(q,vec2(-.4,2.),vec2(-.5,3.4),vec2(-.3,4.8),vec2(-.4,6.),vec2(-.2,7.),.05)); c=max(c,.9*max(crv(q,vec2(-2.4,-.3),vec2(-1.,.0),vec2(0.,.05),vec2(1.,0.),vec2(2.3,-.25),.06),.6*crv(q,vec2(-2.3,-.9),vec2(-1.,-.6),vec2(0.,-.55),vec2(1.,-.6),vec2(2.2,-.9),.05))); float web=smoothstep(.75,1.,f1.b)*.30; cre+=(c*.62+web*.35)*pl*smoothstep(.1,.5,-n.z); }
  h-=cre*.05;
  float nail=0.,cut=0.,lun=0.,rim=0.; if(fin&&u>2.15&&vF.z>0.){ float w=vF.w>3.5?.82:.76; float nx=lx/w,ny=(u-2.63)/.335; float rr=pow(abs(nx),3.)+pow(abs(ny),3.4); nail=1.-smoothstep(.88,1.,rr); rim=smoothstep(.78,1.,rr)*(1.-smoothstep(1.,1.6,rr)); lun=1.-smoothstep(.28,.44,length(vec2(nx*.9,ny+1.05))); cut=smoothstep(.66,.80,ny); h=mix(h,.05*(1.-nx*nx),nail)-rim*.035; }
  vec3 Nb=bumpN(N,vP,h*.36*mix(.35,1.,fine));
  vec3 base=mix(vec3(.47,.235,.150),vec3(.60,.335,.225),clamp(f3.r*1.4-.2,0.,1.)); base=mix(base,vec3(.64,.40,.27),pl*.75); float red=0.;
  if(fin) red=(exp(-pow((u-1.)/.20,2.))*.5+exp(-pow((u-2.)/.17,2.))*.45)*back+smoothstep(2.25,2.9,u)*.75; for(int i=0;i<4;i++){ vec2 k=i==0?vec2(2.95,9.1):i==1?vec2(.85,9.6):i==2?vec2(-1.2,9.1):vec2(-3.05,8.1); red+=.55*exp(-dot(p.xy-k,p.xy-k)*.8)*back; } red+=pl*.45*(smoothstep(.45,.7,f3.g)+exp(-dot(p.xy-vec2(3.,3.4),p.xy-vec2(3.,3.4))*.16)+exp(-dot(p.xy-vec2(-3.,3.),p.xy-vec2(-3.,3.))*.2));
  base=mix(base,vec3(.66,.235,.165),clamp(red,0.,1.)*.30); base*=.70+.24*f1.r; base=mix(base,base*vec3(.75,.90,.98),vB.x*.22*back); base=mix(base,base*vec3(.62,.42,.36),clamp(cre,0.,1.)*.75); base=mix(base,base*vec3(.72,.56,.46),smoothstep(.70,.80,f2.b)*.22*back);
  base=mix(base,mix(vec3(.76,.46,.38),vec3(.86,.76,.68),max(cut,lun*.5)),nail); base*=1.-.4*rim;
  float ao=mix(.42,1.,smoothstep(.05,.95,vB.y))*(1.-.35*clamp(cre,0.,1.)); float sh=shadow(vP,N),nl=dot(Nb,uSun),g=dot(N,uSun);
  // light goes farther below the skin in red
  vec3 wrap=vec3(max((nl+.34)/1.34,0.),max((nl+.16)/1.16,0.),max((nl+.10)/1.10,0.)); wrap*=wrap; vec3 ss=mix(vec3(sh),vec3(sqrt(sh),sh,sh*.92),.7); vec3 c=base*(uSunC*.62*wrap*ss*mix(ao,1.,.45)+ambient(vP,Nb)*ao);
  float thin=fin?.35+.5*smoothstep(1.,2.8,u):.08; c+=base*vec3(1.,.22,.10)*uSunC*.22*thin*pow(max(dot(V,uSun),0.),3.)*max(-g+.25,0.);
  float nv=max(-dot(Nb,V),.03); vec3 H=normalize(uSun-V); float nh=max(dot(Nb,H),0.),vh=max(dot(uSun,H),0.),fr=.028+.972*pow(1.-vh,5.); float r1=mix(.42,.2,nail),r2=mix(.27,.12,nail); float a1=r1*r1*r1*r1,a2=r2*r2*r2*r2; float d1=nh*nh*(a1-1.)+1.,d2=nh*nh*(a2-1.)+1.; float sp=a1/(PI*d1*d1)*.7+a2/(PI*d2*d2)*.3; c+=uSunC*max(nl,0.)*sh*min(sp,20.)*fr*.30*ao;
  vec3 R=reflect(V,Nb); float fe=.022+.45*pow(1.-nv,5.); c+=envC(vP,R,4.6)*fe*ao*(nail>.5?1.6:1.);
  vec3 e=uFlash.xyz-vP; float L=length(e); c+=base*vec3(1.,.5,.2)*uFlash.w*max(dot(Nb,e/L)*.8+.2,0.)/(1.+L*L*.012);
  gl_FragColor=vec4(fog(c,vP),1.); }`;
const KF = `varying vec3 vR; varying vec2 vU; varying float vKd;
float knit(vec2 u,out float m){ vec2 c=vec2(.46,.36); vec2 g=u/c; vec2 f=fract(g); float s=f.x<.5?-1.:1.; float x=abs(f.x-.5)*2.; float y=fract(g.y+x*.55); float a=1.-pow(abs(x-.5)*2.,2.6); float b=1.-pow(abs(y-.5)*2.,3.); m=a*b; return sqrt(max(m,0.)); }
void main(){ vec3 N=normalize(vN),V=normalize(vP-uCam); float m,px=length(fwidth(vU)); float fa=1.-smoothstep(.06,.28,px); float rib=vKd>.5?.5+.5*sin(vU.x*6.2832/1.38):0.; float k=knit(vU,m); vec4 nz=ns(vU*.11),nf=ns(vU*.9); float h=k*.085*fa+rib*.20+nz.r*.25+nf.g*.03*fa;
  vec3 Nb=bumpN(N,vP,h*.36); vec3 a=mix(vec3(.030,.031,.036),vec3(.055,.056,.062),nz.g)*(vKd>1.5?vec3(1.35,1.4,1.7):vec3(1.)); a*=mix(.62,.35+.85*m,fa); a*=vKd>.5?.55+.6*rib:1.; float sh=shadow(vP,N); vec3 c=lit(vP,Nb,V,a,.95,.02,mix(.75,.5+.5*m,fa),sh,0.); float nv=max(-dot(N,V),0.); c+=vec3(.10,.10,.115)*pow(1.-nv,3.)*(ambient(vP,N)*.6+uSunC*.25*sh*max(dot(N,uSun)+.3,0.))*(.6+.8*nf.r); gl_FragColor=vec4(fog(c,vP),1.); }`;
const BF = `varying vec3 vR; varying vec4 vS; void main(){ vec3 N=normalize(vN),V=normalize(vP-uCam),p=vR; vec4 n=ns(p.xz*.06),n2=ns(p.zy*.5+p.x*.3); int k=int(vS.x+.5); vec3 a; float r=.6,h=0.; if(k==0){ a=vec3(.115,.052,.024)*(.7+.6*n.r); a*=1.-.5*smoothstep(.6,.9,n2.b)*.6; h=n2.g*.05-.06*smoothstep(.72,.9,ns(p.xz*.09).b); r=.42; float st=smoothstep(.10,.0,abs(p.z+4.6-abs(p.x)*.25))+smoothstep(.10,.0,abs(p.z+4.25-abs(p.x)*.25)); a*=1.-.5*st; h-=st*.05; } else if(k==1){ a=vec3(.035,.033,.031); h=.05*step(.5,fract(p.z*2.6)); r=.8; } else if(k==2){ a=vec3(.40,.33,.22); r=.8; h=.04*sin(p.x*22.+p.z*9.); } else { a=vec3(.035,.05,.085)*(.7+.7*n2.r); r=.9; h=.02*sin((p.y+p.x*.6)*60.)*(1.-smoothstep(.01,.05,length(fwidth(p))))+n.r*.25; a*=1.+.7*smoothstep(.45,.75,ns(p.xy*.035).g); } vec3 c=lit(vP,bumpN(N,vP,h*.36),V,a,r,.04,1.,shadow(vP,N),k==0?1.:0.); gl_FragColor=vec4(fog(c,vP),1.); }`;
export class Hands {
  constructor(scene) {
    const geo = buildHandGeometry(); this.h = []; const sl = this.sleeve(-2.7, -62, 3.6, 7.4);
    for (const m of [1, -1]) { const bones = Array.from({ length: 17 }, () => new T.Matrix4()), side = m === 1 ? T.FrontSide : T.BackSide, mat = mk({ attrs: 'attribute vec4 sI,sW,fA; attribute vec2 fB;', vary: 'varying vec3 vR,vRN; varying vec4 vF; varying vec2 vB;', vert: HV, frag: HF, uni: { bones: { value: bones } }, side }); const mesh = new T.Mesh(geo, mat), sm = new T.Mesh(sl, mk({ attrs: 'attribute float kd;', vary: 'varying vec3 vR; varying vec2 vU; varying float vKd;', vert: 'vR=p; vU=uv; vKd=kd;', frag: KF.slice(KF.indexOf('float knit')) })); sm.matrixAutoUpdate = false; for (const q of [mesh, sm]) { q.frustumCulled = false; q.userData.cast = 1; scene.add(q); } this.h.push({ bones, m, mesh, sm }); }
    this.body(scene);
  }
  sleeve(y0, y1, r0, r1) { const p = [], n = [], u = [], kd = [], ix = [], A = 96, Y = 110; for (let j = 0; j <= Y; j++) { const t = j / Y, y = y0 + (y1 - y0) * Math.pow(t, 1.25), k = -y, cuff = k < 11.5; let rx = 3.30 + (r1 - 3.3) * ss(6, 34, k) + (cuff ? .42 : .75 + .35 * Math.sin(k * .9) * ss(12, 16, k)), rz = 2.75 + (r1 - 3.0) * ss(6, 34, k) + (cuff ? .42 : .75 + .35 * Math.sin(k * .9 + .8) * ss(12, 16, k)); const roll = ss(0, .10, t); rx *= .90 + .10 * roll; rz *= .90 + .10 * roll; for (let i = 0; i <= A; i++) { const h = i / A * 6.28318, c = Math.cos(h), s = Math.sin(h), w = cuff ? 0 : (.22 * Math.sin(h * 3 + k * .55) + .15 * Math.sin(h * 5 - k * .9)) * ss(12, 17, k); p.push(c * (rx + w), y + (cuff ? 0 : .15 * Math.sin(h * 2 + k)), s * (rz + w) - .25); n.push(c, 0, s); u.push(i / A * 27.6, y); kd.push(cuff ? 1 : 0); } } for (let j = 0; j < Y; j++) for (let i = 0; i < A; i++) { const q = j * (A + 1) + i; ix.push(q, q + 1, q + A + 1, q + 1, q + A + 2, q + A + 1); }
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(p, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(u, 2)); g.setAttribute('kd', new T.Float32BufferAttribute(kd, 1)); g.setIndex(ix); g.computeVertexNormals(); return g; }
  body(scene) { // boots, trousers and pullover, in cm of the giant
    const g = new Geo(), rg = (z, w, y0, y1, p = 2.4, cx = 0) => Array.from({ length: 26 }, (_, j) => { const a = j / 26 * 6.28318, c = Math.cos(a), s = Math.sin(a), e = 2 / p; return [cx + Math.sign(c) * Math.abs(c) ** e * w, (y0 + y1) / 2 + Math.sign(s) * Math.abs(s) ** e * (y1 - y0) / 2, z]; }), W = [0, 0, 0];
    g.loft([[-21.6, 1.6, 2.6, 4.2], [-21.2, 3.0, 2.2, 5.2], [-19.5, 4.4, 2, 6.2], [-16, 5.0, 2, 6.9], [-12, 5.0, 2, 7.8], [-8, 4.6, 2, 9.4], [-4, 4.2, 2, 11.6], [0, 4.0, 2, 13], [4, 4.0, 2, 13.4], [6.6, 3.7, 2, 12.6], [7.8, 2.8, 2.2, 11]].map(a => rg(...a)), [0, 0, 0, 0], W); g.loft([[-22.3, 2.6, 0, 2.5], [-21.4, 3.8, 0, 2.5], [-18, 5.3, 0, 2.5], [-12, 5.4, 0, 2.5], [-4, 4.5, 0, 2.6], [4, 4.5, 0, 2.8], [7.6, 4.0, 0, 2.8], [8.6, 2.9, 0, 2.7]].map(a => rg(...a, 4)), [1, 0, 0, 0], W);
    for (let i = 0; i < 6; i++) { const z = -11.5 + i * 1.9, y = 8.0 + i * .95, w = 2.0 + i * .08; g.tube([[-w, y - .5, z], [-w * .5, y + .35, z + .15], [w * .5, y + .35, z + 1.4], [w, y - .5, z + 1.6]], .28, [2, 0, 0, 0], W, 6); g.tube([[w, y - .5, z], [w * .5, y + .4, z + .15], [-w * .5, y + .4, z + 1.4], [-w, y - .5, z + 1.6]], .28, [2, 0, 0, 0], W, 6); }
    const leg = new Geo(); leg.loft(Array.from({ length: 34 }, (_, i) => { const t = i / 33, y = 7 + t * 88, r = 6.3 + 3.2 * ss(.25, 1, t); return Array.from({ length: 30 }, (_, j) => { const a = j / 30 * 6.28318, w = .5 * Math.sin(a * 3 + y * .22) * (1 - t * .6) + .5 * Math.sin(y * .7 + a) * ss(.25, 0, t); return [Math.cos(a) * (r + w), y, Math.sin(a) * (r * 1.05 + w) + 1]; }); }), [3, 0, 0, 0], W);
    const bm = mk({ attrs: 'attribute vec4 st;', vary: 'varying vec3 vR; varying vec4 vS;', vert: 'vR=p; vS=st;', frag: BF.slice(BF.indexOf('void main')) }), a = g.build(), b = leg.build(); this.feet = [0, 1].map(() => { const f = new T.Mesh(a, bm), l = new T.Mesh(b, bm); for (const q of [f, l]) { q.frustumCulled = false; q.userData.cast = 1; q.scale.setScalar(S / 100); scene.add(q); } return { f, l }; });
    const t = this.sleeve(0, -1, 3, 4), P = [], U = [], K = [], ix = []; for (let j = 0; j <= 24; j++) for (let i = 0; i <= 40; i++) { const v = j / 24, h = i / 40 * 6.28318, w = 17 + 4 * ss(.3, .75, v) - 9 * ss(.82, 1, v), d = 11.5 + 1.5 * ss(.3, .7, v) - 5 * ss(.82, 1, v); P.push(Math.cos(h) * w, 86 + v * 58, Math.sin(h) * d); U.push(i / 40 * 110.4, v * 58); K.push(0); } for (let j = 0; j < 24; j++) for (let i = 0; i < 40; i++) { const q = j * 41 + i; ix.push(q, q + 41, q + 1, q + 1, q + 41, q + 42); } t.setAttribute('position', new T.Float32BufferAttribute(P, 3)); t.setAttribute('uv', new T.Float32BufferAttribute(U, 2)); t.setAttribute('kd', new T.Float32BufferAttribute(K, 1)); t.setIndex(ix); t.computeVertexNormals();
    this.torso = new T.Mesh(t, this.h[0].sm.material.clone ? mk({ attrs: 'attribute float kd;', vary: 'varying vec3 vR; varying vec2 vU; varying float vKd;', vert: 'vR=p; vU=uv; vKd=kd;', frag: KF.slice(KF.indexOf('float knit')), side: T.DoubleSide }) : 0); this.torso.frustumCulled = false; this.torso.userData.cast = 1; this.torso.scale.setScalar(S / 100); scene.add(this.torso);
  }
  // q: { p wrist in camera space (metres of a person, for the right hand), f direction elbow to wrist, n direction of the back of the hand, w wrist [bend, side, twist], c finger curls, s spread, t thumb }
  set(i, q, cam) {
    const h = this.h[i], L = h.m === 1, sx = L ? -1 : 1, Y = new T.Vector3(q.f[0] * sx, q.f[1], q.f[2]).normalize(), Z = new T.Vector3(q.n[0] * sx, q.n[1], q.n[2]); Z.addScaledVector(Y, -Z.dot(Y)).normalize(); const X = new T.Vector3().crossVectors(Y, Z), M = new T.Matrix4().makeBasis(X, Y, Z).setPosition(q.p[0] * sx, q.p[1], q.p[2]); M.multiply(new T.Matrix4().makeScale(.01 * h.m, .01, .01)); M.premultiply(new T.Matrix4().makeScale(S, S, S)).premultiply(cam);
    const B = h.bones; B[0].copy(M); h.sm.matrix.copy(M); h.sm.matrixWorldNeedsUpdate = true; const rot = (P, v, ax, an) => P.clone().multiply(new T.Matrix4().makeTranslation(...v)).multiply(new T.Matrix4().makeRotationAxis(new T.Vector3(...ax), an)).multiply(new T.Matrix4().makeTranslation(-v[0], -v[1], -v[2]));
    let W = rot(M, [0, -.3, 0], [1, 0, 0], q.w[0]); W = rot(W, [0, 0, 0], [0, 0, 1], q.w[1]); if (q.w[2]) W = rot(W, [0, 0, 0], [0, 1, 0], q.w[2]); B[1].copy(W); h.W = W;
    for (let k = 0; k < 5; k++) { const c = CH[k], b0 = k < 4 ? 2 + k * 3 : 14; let P = W; if (k < 4) { const cu = q.c[k]; P = rot(P, c.J[0], [0, 0, 1], -q.s * [.9, .15, -.55, -1.25][k]); P = rot(P, c.J[0], c.lat, -cu[0]); B[b0].copy(P); P = rot(P, c.J[1], c.lat, -cu[1]); B[b0 + 1].copy(P); P = rot(P, c.J[2], c.lat, -cu[2]); B[b0 + 2].copy(P); } else { P = rot(P, c.J[0], [0, 0, 1], q.t[0]); P = rot(P, c.J[0], [0, 1, 0], q.t[3] || 0); B[14].copy(P); P = rot(P, c.J[1], c.lat, -q.t[1]); B[15].copy(P); P = rot(P, c.J[2], c.lat, -q.t[2]); B[16].copy(P); } }
  }
  joint(i, k, s, e) { const c = CH[k], b = k < 4 ? 2 + k * 3 : 14, p = add(c.J[s], c.dirs[s], c.l[s] * e); return new T.Vector3(...p).applyMatrix4(this.h[i].bones[b + s]); }
  // closes each finger until it meets the object. dist(world point) = distance to the surface in metres
  close(i, q, cam, dist, amt = 1) { const o = { ...q, c: q.c.map(a => [...a]), t: [...q.t] }; const stop = Array.from({ length: 5 }, () => [0, 0, 0]); for (let n = 0; n < 16; n++) { this.set(i, o, cam); let mv = false; for (let k = 0; k < 5; k++) for (let s = 0; s < 3; s++) { if (stop[k][s]) continue; let hit = false; for (let r = s; r < 3; r++) for (const e of [.5, .95]) if (dist(this.joint(i, k, r, e)) < .30) hit = true; if (hit) { stop[k][s] = 1; continue; } mv = true; const st = .095 * amt; if (k < 4) { if (o.c[k][s] < [1.45, 1.75, 1.15][s]) o.c[k][s] += st; } else if (s) { if (o.t[s] < 1.1) o.t[s] += st * .7; } else if (o.t[0] < .9) o.t[0] += st * .5; } if (!mv) break; } return o; }
}
const C = (i, m, r, p) => [i, m, r, p];
export const POSES = {
  rest: { p: [.30, -.36, -.40], f: [-.20, .35, -.92], n: [.45, .78, .45], w: [.10, 0, 0], c: C([.45, .6, .35], [.52, .65, .38], [.6, .68, .4], [.62, .7, .42]), s: .05, t: [.05, .25, .3] },
  open: { p: [.082, -.236, -.315], f: [-.02, .93, -.36], n: [.02, -.40, -.92], w: [-.06, .0, .0], c: C([.16, .20, .14], [.08, .14, .12], [.12, .16, .12], [.16, .18, .14]), s: .30, t: [-.34, .0, .05, .15] },
  reach: { p: [.13, -.13, -.62], f: [-.22, .30, -.93], n: [.20, .86, .46], w: [.12, 0, 0], c: C([.18, .25, .15], [.12, .22, .15], [.16, .25, .18], [.24, .3, .2]), s: .16, t: [-.18, .05, .08] },
  pinch: { p: [.186, -.046, -.29], f: [-.80, .40, -.40], n: [.30, .80, .52], w: [-.10, .0, .0], c: C([.37, .90, .22], [.50, .80, .3], [.65, .8, .4], [.8, .85, .45]), s: .02, t: [.50, .10, .16, .11] },
  grip: { p: [.16, -.15, -.56], f: [-.30, .40, -.86], n: [.35, .80, .48], w: [.05, 0, 0], c: C([.5, .6, .3], [.5, .6, .3], [.52, .6, .32], [.55, .62, .35]), s: .08, t: [.0, .1, .1] },
  fist: { p: [.14, -.12, -.52], f: [-.25, .28, -.93], n: [.25, .90, .36], w: [.06, 0, 0], c: C([1.42, 1.72, 1.0], [1.45, 1.75, 1.0], [1.47, 1.75, 1.0], [1.5, 1.72, 1.0]), s: -.04, t: [1.28, .73, 1.08, .20] },
};
const mixA = (a, b, k) => a.map((x, i) => Array.isArray(x) ? mixA(x, b[i], k) : x + ((b[i] ?? 0) - x) * k);
export function lerpPose(a, b, k) { return { p: mixA(a.p, b.p, k), f: mixA(a.f, b.f, k), n: mixA(a.n, b.n, k), w: mixA(a.w, b.w, k), c: mixA(a.c, b.c, k), s: a.s + (b.s - a.s) * k, t: mixA([...a.t, 0].slice(0, 4), b.t, k) }; }
