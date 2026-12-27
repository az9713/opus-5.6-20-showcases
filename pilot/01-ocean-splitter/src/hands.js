import * as T from 'three';
import { COMMON } from './glsl.js';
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
  let f = (sq - 1) * Math.min(rx, rz) * .95; if (y > 1.2) f = hy2(Math.max(f, 0), y - 1.2) + Math.min(f, 0); if (k > 38) f = Math.max(f, k - 38);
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
  const v = veinAt(p), wv = p[1] < -2 ? .30 : .22; h += (p[1] < -2 ? .070 : .095) * Math.exp(-(v * v) / (wv * wv));
  if (p[1] > -1 && p[1] < 10) for (let i = 0; i < 4; i++) { const e = CH[i].J[0], d = segD(p[0], p[1], [.5 - i * .42, .3], [e[0], e[1] - .7]); h += .15 * Math.exp(-(d * d) / .055) * ss(0, 2.5, p[1]) * ss(e[1] + .2, e[1] - 1.6, p[1]); }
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

export function buildHandGeometry(cell = .16) {
  const mn = [-6, -36, -4.6], mx = [10, 21, 4.2], B = 8, n = [0, 1, 2].map(i => Math.ceil((mx[i] - mn[i]) / cell / B) * B), [nx, ny, nz] = n, sx = nx + 1, sy = ny + 1;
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
// light on the hands: canyon light in camera space plus a key light, so that the skin never goes black
const SKIN_LIGHT = `
uniform vec3 uKey; uniform mat4 uCamM; uniform float uWetA;
vec3 toW(vec3 v){ return (uCamM*vec4(v,0.0)).xyz; }
vec3 skinAmb(vec3 Nw){ 
  if(uUnder>0.5) return mix(vec3(0.03,0.11,0.12),vec3(0.20,0.38,0.34),Nw.y*0.5+0.5)*(0.75+0.5*max(dot(Nw,uSun),0.0));
  float u=Nw.y*0.5+0.5; return mix(vec3(0.15,0.20,0.17),mix(vec3(0.17,0.42,0.45),vec3(0.62,0.70,0.78),smoothstep(0.45,1.0,u)),smoothstep(0.1,0.65,u)); }
`;
const HAND_VS = COMMON + `
attribute vec4 sI,sW,fA; attribute vec2 fB; uniform mat4 bones[17]; uniform float mir;
varying vec3 vR,vN,vV,vRN; varying vec4 vF; varying vec2 vB;
void main(){
  mat4 m=bones[int(sI.x+0.5)]*sW.x+bones[int(sI.y+0.5)]*sW.y+bones[int(sI.z+0.5)]*sW.z+bones[int(sI.w+0.5)]*sW.w;
  vec4 p=m*vec4(position,1.0); vec3 n=mat3(m)*normal;
  vR=position; vRN=normal; vF=fA; vB=fB; vN=n; vV=p.xyz; gl_Position=projectionMatrix*p; }`;
const HAND_FS = COMMON + SKIN_LIGHT + `
varying vec3 vR,vN,vV,vRN; varying vec4 vF; varying vec2 vB; uniform float mir;
vec4 tri(sampler2D t,vec3 p,vec3 n){ vec3 w=pow(abs(n),vec3(4.0)); w/=w.x+w.y+w.z; return texture(t,p.zy)*w.x+texture(t,p.xz)*w.y+texture(t,p.xy)*w.z; }
float skinH(vec3 p,vec3 n){ vec4 a=tri(uNoise,p*0.135,n),b=tri(uFoam,p*0.10+0.3,n); return a.b*0.45+a.g*0.25-b.r*0.30; }
void main(){
  vec3 N=normalize(vN),V=normalize(-vV),n=normalize(vRN); vec3 p=vR; float back=smoothstep(-0.15,0.35,n.z);
  float u=vF.y,lx=vF.x; bool fin=u>0.02;
  // fine relief: pores, cross lines, joint creases
  float e=0.018; vec3 q=p; float h0=skinH(q,n); vec3 gr=vec3(skinH(q+vec3(e,0,0),n)-h0,skinH(q+vec3(0,e,0),n)-h0,skinH(q+vec3(0,0,e),n)-h0)/e; gr-=n*dot(gr,n);
  vec3 bump=gr*0.050;
  float cre=0.0,ad=0.0; 
  if(fin&&vF.w<4.5){ float th=step(3.5,vF.w); 
    float j1=exp(-pow((u-1.0)/0.13,2.0)),j2=exp(-pow((u-2.0)/0.10,2.0)); if(th>0.5){ j1*=0.5; }
    float wob=(texture(uNoise,p.xy*0.10).r-0.5)*0.7+0.35*lx*lx*sign(sin((u-1.0)*3.0)); float s=(u*26.0+wob*3.0); 
    cre=(j1+j2)*back*(0.5+0.5*sin(s*2.4)); ad=(j1+j2)*back*cos(s*2.4); 
    float pal=(exp(-pow((u-1.0)/0.03,2.0))+exp(-pow((u-2.0)/0.03,2.0))+exp(-pow((u-0.12)/0.03,2.0)))*(1.0-back); cre=max(cre*0.6,pal); }
  bump+=vec3(0.0,1.0,0.0)*ad*0.22;
  // nail plate on the back of the last segment
  float nail=0.0,cut=0.0,lun=0.0,rim=0.0;
  if(fin&&u>2.2&&vF.z>0.0){ float w=vF.w>3.5?0.80:0.74; float nx=lx/w,ny=(u-2.62)/0.335; float rr=pow(abs(nx),3.2)+pow(abs(ny),3.6); nail=1.0-smoothstep(0.86,1.0,rr); rim=smoothstep(0.80,1.0,rr)*(1.0-smoothstep(1.0,1.5,rr)); lun=1.0-smoothstep(0.30,0.42,length(vec2(nx*0.9,ny+1.05))); cut=smoothstep(0.62,0.80,ny); }
  bump*=1.0-nail;
  // water on the skin: beads and thin runs
  vec2 wu=vec2(atan(p.x,p.z+0.2)*2.6,p.y); vec4 dr=texture(uStreak,vec2(wu.x*0.055+0.13,wu.y*0.020+uTime*0.006));
  float run=smoothstep(0.80,0.93,dr.b)*smoothstep(0.45,0.6,texture(uNoise,wu*vec2(0.05,0.02)).r);
  vec4 bd=texture(uFoam,wu*0.075); float bead=smoothstep(0.66,0.86,bd.g)*smoothstep(0.58,0.70,texture(uNoise,wu*0.031).g);
  float film=clamp(run+bead*0.8,0.0,1.0)*uWetA; vec3 wg=vec3(0.0); vec2 bo=vec2(0.0035,0.0); vec2 bg=vec2(texture(uFoam,wu*0.075+bo).g-bd.g,texture(uFoam,wu*0.075+bo.yx).g-bd.g)*bead*3.0+vec2(texture(uStreak,vec2(wu.x*0.055+0.134,wu.y*0.020+uTime*0.006)).b-dr.b,0.0)*run*5.0; vec3 rT=normalize(vec3(n.z,0.0,-n.x)+1e-4); vec3 fg=(rT*bg.x+vec3(0.0,1.0,0.0)*bg.y)*uWetA; bump+=fg*1.5;
  // bump to the skinned normal (the rest frame is near the bone frame): use the screen derivative of the height
  vec3 dpx=dFdx(vV),dpy=dFdy(vV); vec3 rx=dFdx(vR),ry=dFdy(vR); float hx=dot(bump,rx),hy=dot(bump,ry); hx+=rim*0.0; 
  hx+=film*0.0; vec3 c1=cross(dpy,N),c2=cross(N,dpx); float det=dot(dpx,c1); vec3 sg=sign(det)*(hx*c1+hy*c2); vec3 Nb=normalize(abs(det)*N-sg*0.01*1.0);
  vec3 Nw=normalize(abs(det)*N-sign(det)*(wg.x*c1+wg.y*c2)*0.0011); 
  vec3 Ns=normalize(mix(Nb,Nw,film*0.8));
  // colour
  vec4 m1=tri(uNoise,p*0.034,n),m2=tri(uNoise,p*0.31,n);
  vec3 base=mix(vec3(0.330,0.130,0.086),vec3(0.45,0.215,0.150),m1.r*1.3-0.1); base=mix(base,vec3(0.60,0.30,0.21),(1.0-back)*0.75);
  float red=0.0; if(fin){ red=exp(-pow((u-1.0)/0.22,2.0))*0.45*back+exp(-pow((u-2.0)/0.18,2.0))*0.35*back+smoothstep(2.35,2.95,u)*0.65; }
  for(int i=0;i<4;i++){ vec2 k=i==0?vec2(2.95,9.1):i==1?vec2(0.85,9.6):i==2?vec2(-1.2,9.1):vec2(-3.05,8.1); red+=0.5*exp(-dot(p.xy-k,p.xy-k)*0.9)*back; }
  base=mix(base,vec3(0.56,0.17,0.12),clamp(red,0.0,1.0)*0.55); base*=0.86+0.28*m2.r; 
  base=mix(base,base*vec3(0.68,0.86,0.92),vB.x*0.42); base*=1.0-0.38*cre; base=mix(base,base*vec3(0.72,0.55,0.46),smoothstep(0.62,0.78,m2.b)*0.30);
  base=mix(base,mix(vec3(0.66,0.38,0.31),vec3(0.78,0.66,0.58),max(cut,lun*0.55)),nail); base*=1.0-0.45*rim*step(0.01,u);
  float ao=mix(0.30,1.0,smoothstep(0.05,0.95,vB.y));
  // light
  vec3 W=normalize(toW(Ns)),Wv=toW(V); vec3 Wg=normalize(toW(N)); vec3 K=normalize(uKey);
  float kn=dot(Ns,K); vec3 keyC=uUnder>0.5?vec3(0.62,0.82,0.64):vec3(1.55,1.48,1.30);
  vec3 wrap=vec3(max((kn+0.42)/1.42,0.0),max((kn+0.20)/1.20,0.0),max((kn+0.12)/1.12,0.0)); // red light goes farther below the skin
  if(uUnder>0.5){ float ca=caustic((uCam.xz+toW(vV).xz*3.0)+vR.xy*0.05); keyC*=0.7+1.6*ca; }
  vec3 c=base*(wrap*wrap*keyC*0.80*mix(ao,1.0,0.3)+skinAmb(W)*ao*0.95);
  // specular: skin oil, then the water film
  float nv=clamp(dot(Ns,V),0.03,1.0); vec3 Hv=normalize(V+K); float nh=max(dot(Ns,Hv),0.0),vh=max(dot(V,Hv),0.0); float fr=0.03+0.97*pow(1.0-vh,5.0);
  float r1=mix(0.46,0.22,nail),a1=r1*r1*r1*r1,d1=nh*nh*(a1-1.0)+1.0; float r2=0.17,a2=r2*r2*r2*r2,d2=nh*nh*(a2-1.0)+1.0;
  float wet=uWetA*mix(0.35,1.0,max(smoothstep(0.42,0.62,m1.g),film));
  float sp=min(a1/(PI*d1*d1),3.0)*0.55+min(a2/(PI*d2*d2),26.0)*0.42*wet; c+=keyC*sp*fr*max(kn,0.0)*3.4*ao;
  vec3 Rw=reflect(-Wv,W); float fe=0.028+0.75*pow(1.0-nv,4.5); c+=envCol(uCam,Rw,mix(5.5,2.2,wet))*fe*(0.35+0.85*wet)*ao*(uUnder>0.5?0.55:1.0);
  c+=vec3(0.85,0.95,0.95)*run*uWetA*pow(clamp(dot(Nw,normalize(vec3(0.2,0.75,0.6))),0.0,1.0),10.0)*0.45;
  if(uUnder>0.5) c=c*vec3(0.72,0.90,0.86)+vec3(0.0,0.010,0.014);
  gl_FragColor=vec4(c,1.0);
}`;
const BR_FS = COMMON + SKIN_LIGHT + `varying vec3 vN,vV; varying vec2 vUv;
float pat(vec2 u){ vec2 c=vec2(fract(u.x*18.0)-0.5,(u.y-0.5)*0.95); float a=atan(c.y,c.x),r=length(c); float sp=abs(fract(a/6.2831+r*4.2)-0.5)*2.0; float s=smoothstep(0.35,0.55,sp)*smoothstep(0.46,0.38,r); return max(s,smoothstep(0.36,0.42,abs(u.y-0.5))*(1.0-smoothstep(0.45,0.48,abs(u.y-0.5)))); }
void main(){ vec3 N=normalize(vN),V=normalize(-vV); float h=pat(vUv); vec3 T1=normalize(dFdx(vV)*dFdy(vUv.y)-dFdy(vV)*dFdx(vUv.y)); vec2 e=vec2(0.0012,0.02);
  vec2 g=vec2(pat(vUv+vec2(e.x,0))-pat(vUv-vec2(e.x,0)),pat(vUv+vec2(0,e.y))-pat(vUv-vec2(0,e.y))); vec3 B=cross(N,T1); N=normalize(N-T1*g.x*0.28-B*g.y*0.28);
  float gem=smoothstep(0.115,0.100,length(vec2((fract(vUv.x*9.0+0.25)-0.5)*1.0,(vUv.y-0.5)*0.32)))*step(0.5,fract(vUv.x*4.5+0.125));
  float inl=(1.0-h)*smoothstep(0.34,0.30,abs(vUv.y-0.5)); float pt=texture(uNoise,vUv*vec2(3.0,0.4)).r;
  vec3 bronze=mix(vec3(0.30,0.19,0.07),vec3(0.07,0.15,0.09),smoothstep(0.45,0.62,pt)*0.8*(1.0-h*0.7)); vec3 tq=vec3(0.03,0.30,0.27)*(0.7+0.6*pt); float dm=max(gem,inl*0.75);
  vec3 K=normalize(uKey),H=normalize(V+K); float kn=max(dot(N,K),0.0),nh=max(dot(N,H),0.0); vec3 keyC=uUnder>0.5?vec3(0.62,0.82,0.64):vec3(1.55,1.48,1.30);
  vec3 Rw=reflect(-toW(V),normalize(toW(N))); vec3 env=envCol(uCam,Rw,3.5); vec3 al=mix(bronze,tq,dm);
  vec3 c=al*(kn*keyC*0.6+skinAmb(toW(N))*0.6)+mix(bronze*1.5,vec3(0.06),dm)*(env*0.42+keyC*pow(nh,50.0)*1.6); c+=keyC*pow(nh,240.0)*dm*1.5; 
  if(uUnder>0.5) c=c*vec3(0.62,0.92,0.92)+vec3(0.0,0.02,0.026); gl_FragColor=vec4(c,1.0); }`;
const RIB_VS = `attribute float w; uniform mat4 fm; uniform float amt,ph,mir,uFree; varying vec3 vN,vV; varying vec2 vU; varying float vA;
void main(){ float s=position.x,a=position.y; // s: along 0..1, a: around the strand
  float k=w; float turns=mix(2.4,3.6,hash1(k+1.0)); float an=ph+k*2.09+s*turns*6.2831-uTime*(1.6+k*0.35);
  float y=mix(2.5,-15.0,s)+k*0.9*sin(s*6.0+uTime*1.1+k)+1.2*k; float arm=2.9+1.5*smoothstep(3.0,18.0,-y); float R=arm+0.75+0.85*sin(s*9.0+uTime*2.1+k*2.0)*1.3+uFree*2.2*(0.5+0.5*sin(k*3.0+s*4.0)); 
  vec3 c=vec3(cos(an)*R,y,sin(an)*R*0.86-0.3); vec3 tg=normalize(vec3(-sin(an)*R*turns*6.28,-17.5,cos(an)*R*0.86*turns*6.28)); vec3 up=vec3(0,1,0),sd=normalize(vec3(cos(an),0.0,sin(an)));
  vec3 bi=normalize(cross(tg,sd)); float th=(0.20+0.24*sin(s*13.0+k*4.0-uTime*3.0)*0.6)*smoothstep(0.0,0.12,s)*smoothstep(1.0,0.75,s)*amt; vec3 o=bi*cos(a)*th*1.9+sd*sin(a)*th*0.55;
  vec4 p=fm*vec4(c+o,1.0); vN=mat3(fm)*normalize(bi*cos(a)*0.3+sd*sin(a)); vV=p.xyz; vU=vec2(s,a); vA=amt; gl_Position=projectionMatrix*p; }`;
const RIB_FS = COMMON + SKIN_LIGHT + `uniform sampler2D uGrab; varying vec3 vN,vV; varying vec2 vU; varying float vA;
void main(){ if(vA<0.02) discard; vec3 N=normalize(vN),V=normalize(-vV); if(dot(N,V)<0.0)N=-N; vec2 g=texture(uWN,vU*vec2(1.6,0.10)+vec2(uTime*0.3,0.0)).rg; N=normalize(N+vec3(g*0.35,0.0));
  float nv=max(dot(N,V),0.0),F=0.04+0.9*pow(1.0-nv,3.0); vec2 uv=gl_FragCoord.xy/uRes; vec3 b=texture(uGrab,clamp(uv-N.xy*0.045,0.0,1.0)).rgb;
  vec3 c=b*vec3(0.70,0.96,0.95)+vec3(0.015,0.10,0.10); vec3 R=reflect(-toW(V),toW(N)); c=mix(c,envCol(uCam,R,1.5)+vec3(0.05,0.22,0.22),clamp(F,0.0,0.85));
  vec3 H=normalize(V+normalize(uKey)); c+=pow(max(dot(N,H),0.0),160.0)*5.0+pow(max(dot(N,normalize(V+vec3(-0.5,0.5,0.4))),0.0),60.0)*0.5; gl_FragColor=vec4(c,1.0); }`;

export class Hands {
  constructor(U, scene, ribScene) {
    this.geo = buildHandGeometry(); this.key = { value: new T.Vector3(-.35, .8, .5) }; this.camM = { value: new T.Matrix4() }; this.wet = { value: 1 }; this.h = [];
    const br = this.bracelet(), rib = this.ribbons(), sh = { uKey: this.key, uCamM: this.camM, uWetA: this.wet };
    for (const m of [1, -1]) { // 1 left, -1 right (mirrored)
      const bones = Array.from({ length: 17 }, () => new T.Matrix4()), u = { ...U, ...sh, bones: { value: bones }, mir: { value: m } }, side = m === 1 ? T.FrontSide : T.BackSide;
      const mesh = new T.Mesh(this.geo, new T.ShaderMaterial({ uniforms: u, vertexShader: HAND_VS, fragmentShader: HAND_FS, side }));
      const fm = { value: bones[0] }, amt = { value: 0 }, free = { value: 0 };
      const b = new T.Mesh(br, new T.ShaderMaterial({ uniforms: { ...U, ...sh, fm }, side: T.DoubleSide, vertexShader: `uniform mat4 fm; varying vec3 vN,vV; varying vec2 vUv; void main(){ vec4 p=fm*vec4(position,1.0); vN=mat3(fm)*normal; vV=p.xyz; vUv=uv; gl_Position=projectionMatrix*p; }`, fragmentShader: BR_FS }));
      const rb = new T.Mesh(rib, new T.ShaderMaterial({ uniforms: { ...U, ...sh, fm, amt, uFree: free, ph: { value: m === 1 ? 0 : 1.7 }, mir: { value: m } }, side: T.DoubleSide, vertexShader: COMMON + RIB_VS, fragmentShader: RIB_FS }));
      for (const q of [mesh, b, rb]) q.frustumCulled = false; scene.add(mesh, b); ribScene.add(rb); this.h.push({ bones, m, amt, free, mesh });
    }
  }
  bracelet() { // band that follows the ellipse of the wrist
    const p = [], n = [], u = [], ix = [], A = 128, prof = [[-.42, 0], [-.44, .13], [-.33, .21], [0, .24], [.33, .21], [.44, .13], [.42, 0], [0, -.04]], P = prof.length;
    for (let a = 0; a <= A; a++) for (let k = 0; k <= P; k++) { const [y, r] = prof[k % P], h = a / A * Math.PI * 2, c = Math.cos(h), s = Math.sin(h), rx = 2.80 + r, rz = 2.10 + r; p.push(c * rx, -3.0 + y + .22 * c, s * rz - .18); const nn = norm([c * rz * (r > .05 ? 1 : .2), y * 2.2, s * rx]); n.push(...nn); u.push(a / A, clamp(y / .9 + .5, 0, 1)); }
    for (let a = 0; a < A; a++) for (let k = 0; k < P; k++) { const q = a * (P + 1) + k; ix.push(q, q + 1, q + P + 1, q + 1, q + P + 2, q + P + 1); }
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(p, 3)); g.setAttribute('normal', new T.Float32BufferAttribute(n, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(u, 2)); g.setIndex(ix); return g;
  }
  ribbons() { const p = [], w = [], ix = []; for (let k = 0; k < 3; k++) { const b = p.length / 3, S = 150, A = 10; for (let s = 0; s <= S; s++) for (let a = 0; a <= A; a++) { p.push(s / S, a / A * Math.PI * 2, 0); w.push(k); } for (let s = 0; s < S; s++) for (let a = 0; a < A; a++) { const q = b + s * (A + 1) + a; ix.push(q, q + 1, q + A + 1, q + 1, q + A + 2, q + A + 1); } }
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(p, 3)); g.setAttribute('w', new T.Float32BufferAttribute(w, 1)); g.setIndex(ix); return g; }
  // pose: { p:[x,y,z] wrist in camera space (m, for the right hand), f:[x,y,z] direction elbow->wrist, n:[x,y,z] direction of the back of the hand,
  //         w:[bend back, side, twist], c:[[4 finger curls 3 joints]...], s: spread, t:[thumb in, thumb curl, thumb tip] }
  set(i, q) {
    const h = this.h[i], L = h.m === 1, sx = L ? -1 : 1; const Y = new T.Vector3(q.f[0] * sx, q.f[1], q.f[2]).normalize(), Z = new T.Vector3(q.n[0] * sx, q.n[1], q.n[2]); Z.addScaledVector(Y, -Z.dot(Y)).normalize(); const X = new T.Vector3().crossVectors(Y, Z);
    const M = new T.Matrix4().makeBasis(X, Y, Z).setPosition(q.p[0] * sx, q.p[1], q.p[2]); M.multiply(new T.Matrix4().makeScale(.01 * h.m, .01, .01)); // the right hand is the mirror image
    const B = h.bones; B[0].copy(M);
    const rot = (parent, piv, ax, an) => { const a = new T.Vector3(...ax); return parent.clone().multiply(new T.Matrix4().makeTranslation(...piv)).multiply(new T.Matrix4().makeRotationAxis(a, an)).multiply(new T.Matrix4().makeTranslation(-piv[0], -piv[1], -piv[2])); };
    let W = rot(M, [0, -.3, 0], [1, 0, 0], q.w[0]); W = rot(W, [0, 0, 0], [0, 0, 1], q.w[1]); if (q.w[2]) W = rot(W, [0, 0, 0], [0, 1, 0], q.w[2]); B[1].copy(W);
    for (let k = 0; k < 5; k++) {
      const c = CH[k], b0 = k < 4 ? 2 + k * 3 : 14; let P = W;
      if (k < 4) { const cu = q.c[k]; P = rot(P, c.J[0], [0, 0, 1], -q.s * [.9, .15, -.55, -1.25][k]); P = rot(P, c.J[0], c.lat, -cu[0]); B[b0].copy(P); P = rot(P, c.J[1], c.lat, -cu[1]); B[b0 + 1].copy(P); P = rot(P, c.J[2], c.lat, -cu[2]); B[b0 + 2].copy(P); }
      else { P = rot(P, c.J[0], [0, 0, 1], q.t[0]); P = rot(P, c.J[0], [0, 1, 0], q.t[3] || 0); B[14].copy(P); P = rot(P, c.J[1], c.lat, -q.t[1]); B[15].copy(P); P = rot(P, c.J[2], c.lat, -q.t[2]); B[16].copy(P); }
    }
  }
}
