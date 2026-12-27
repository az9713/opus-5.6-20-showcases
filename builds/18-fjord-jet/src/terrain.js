import * as T from 'three';
import { n3, fbm, ridge, hash, clamp, mix, ss, rng } from './util.js';
import { COMMON, CLIP } from './glsl.js';
// The world is a ring-shaped fjord. th = angle on the ring, d = distance from the centre line (+ outside, - inside).
export const R0 = 1400, TAU = Math.PI * 2, CIRC = TAU * R0, DEG = Math.PI / 180;
export const pos = (th, d, y = 0) => new T.Vector3((R0 + d) * Math.cos(th), y, (R0 + d) * Math.sin(th));
export const polar = p => { const r = Math.hypot(p.x, p.z); return [Math.atan2(p.z, p.x), r - R0]; };
const wrapD = a => ((a % 360) + 540) % 360 - 180;
const inR = (a, l, h, e = 4) => { const m = (l + h) / 2, w = (h - l) / 2, x = Math.abs(wrapD(a - m)); return 1 - ss(w - e, w + e, x); };
const CL = { 1: [[-73, -53], [-31, -6], [60, 80], [118, 150], [198, 232], [262, 278]], [-1]: [[-74, -51], [-27, 22], [74, 108], [150, 192], [214, 250]] };
export const cliff = (th, s) => { const a = th / DEG; let c = 0; for (const [l, h] of CL[s]) c = Math.max(c, inR(a, l, h, 2.6)); return c; };
export const ARCH = -61 * DEG, FALL = -19 * DEG;
const NT = 4096, SECT = 64, STEP = NT / SECT, NJ = 82, MT = 1024, MJ = 60;
export function halfW(th, s) { const c = Math.cos(th), k = Math.sin(th); let w = 128 + 62 * n3(c * 4.1 + 3 * s, k * 4.1, 7.7 * s) + 26 * n3(c * 15, k * 15, 3.1 * s) + 7 * n3(c * 70, k * 70, 2 * s) + 2.2 * n3(c * 260, k * 260, s); const a = Math.abs(wrapD(th / DEG + 61)); w = mix(w, 88 + 8 * n3(c * 30, k * 30, s), 1 - ss(4, 11, a)); return w; }
function cols(u, y, w, seed) {
  const n = Math.round(CIRC / w); w = CIRC / n; const x = u / w; let k = Math.floor(x); const H = i => hash((i % n + n) % n, seed), b = i => i + (H(i) - .5) * .62; if (x < b(k)) k--; else if (x >= b(k + 1)) k++;
  const l = b(k), r = b(k + 1), t = (x - l) / (r - l) * 2 - 1, h = H(k + 9000), brk = Math.floor((y + h * 90) / (34 + 40 * h)), off = hash((k % n + n) % n * 31 + brk, seed + 9), t2 = t * t;
  return [off * .55 + (1 - t2 * t2) * .45, 1 - Math.abs(t)];
}
const mountain = (x, z, s) => { const m = ridge(x / 900 + 3.3, z / 900, .5, 6), a = Math.abs(wrapD(Math.atan2(z, x) / DEG)); const open = s > 0 ? mix(.30, 1, ss(38, 88, a)) : 1; return (s > 0 ? 560 : 520) * open * (.25 + 1.05 * m) + 20 * fbm(x / 90, .2, z / 90, 4); };
export function makeTerrain(U) {
  const near = {}, mount = {}, prof = new Float32Array(NJ);
  for (const s of [1, -1]) {
    const n = NT * NJ, P = new Float32Array(n * 3), A = new Float32Array(n * 4);
    for (let i = 0; i < NT; i++) {
      const th = i / NT * TAU, ct = Math.cos(th), st = Math.sin(th), u = th * R0, X = ct * R0, Z = st * R0, W = halfW(th, s), cr = cliff(th, s), c = ss(.12, .88, cr + .22 * n3(X / 60, 2, Z / 60)); const ca = 1 - ss(3, 9, Math.abs(wrapD(th / DEG + 61)));
      const H = 112 + 95 * n3(X / 260, s * 5, Z / 260) + 16 * n3(X / 45, s * 3, Z / 45) + 6 * n3(X / 14, s, Z / 14) + 22 * ca, fr = th - FALL, notch = s > 0 ? Math.exp(-((fr * R0 / 14) ** 2)) : 0;
      const hill = 36 + 36 * n3(X / 210, s * 9, Z / 210), bw = 15 + 9 * n3(X / 80, s * 4, Z / 80);
      for (let j = 0; j < NJ; j++) {
        let d, y, e = 1, rock = c, w = 0; if (j < 10) { const q = j / 10; d = (W - 14) * q; y = mix(-26, -7, q ** 3); y = mix(y, mix(-26, -20, q), c); }
        else {
          const q = (j - 10) / (NJ - 11), a = -14 + 250 * q ** 1.75, dF = W + a; let yF = a < 0 ? a * .5 : a < bw ? a * .15 : bw * .15 + (a - bw) * .26 + hill * ss(0, 1, (a - bw) / 210) + 9 * ss(0, 40, a - bw) * n3((R0 + s * dF) * ct / 38, 1, (R0 + s * dF) * st / 38); if (a > -3) yF += .5 * n3(X / 5, a / 5, Z / 5) * ss(-3, 6, a);
          const q2 = Math.min(q / .84, 1), t = ss(.84, 1, q), yC0 = -18 + (H + 18) * q2, lean = (16 + 34 * ca) * q2 + 11 * q2 * q2, big = n3(X / 62, yC0 / 190, Z / 62) * 26 + n3(X / 26, yC0 / 90, Z / 26) * 10;
          w = c * (1 - t * .8) * ss(0, .12, q); const uw = u + 5 * n3(X / 30, yC0 / 26, Z / 30) * 1, a1 = cols(uw, yC0, 12.5, 11 + s), a2 = cols(uw + 3, yC0, 4.6, 23 + s);
          const dis = big + a1[0] * 12 + a2[0] * 3 + 2.4 * n3(X / 9, yC0 / 14, Z / 9); d = mix(dF, W + lean - dis * ss(0, .1, q) + 8 + 70 * t * t + notch * 9 * ss(.02, .1, q), c); y = mix(yF, yC0 + t * (14 + 9 * n3(X / 30, 8, Z / 30)) - notch * 16 * q2 * q2 + 2.5 * n3(X / 12, yC0 / 12, Z / 12) * (1 - t), c);
          e = mix(1, (.12 + .88 * ss(0, .5, a1[1])) * (.5 + .5 * ss(0, .4, a2[1])) * mix(.72, 1.08, clamp(.5 + big / 40)), w);
        }
        const o = i * NJ + j, r = R0 + s * d; P[o * 3] = r * ct; P[o * 3 + 1] = y; P[o * 3 + 2] = r * st; A[o * 4] = e; A[o * 4 + 1] = rock; A[o * 4 + 2] = 1; A[o * 4 + 3] = ca;
      }
    }
    near[s] = { P, A, nt: NT, nj: NJ };
    const m = MT * MJ, Q = new Float32Array(m * 3), B = new Float32Array(m * 4);
    for (let i = 0; i < MT; i++) {
      const ii = i * NT / MT, o0 = ii * NJ + NJ - 2, x0 = P[o0 * 3], y0 = P[o0 * 3 + 1] - .8, z0 = P[o0 * 3 + 2], d0 = Math.abs(Math.hypot(x0, z0) - R0), ct = Math.cos(ii / NT * TAU), st = Math.sin(ii / NT * TAU), D = s > 0 ? 2500 : 1396;
      for (let j = 0; j < MJ; j++) { const a = j / (MJ - 1), d = d0 + (D - d0) * a ** 1.5, r = R0 + s * d, x = r * ct, z = r * st, k = ss(0, s > 0 ? 900 : 1000, d - d0) ** .8, o = i * MJ + j; Q[o * 3] = x; Q[o * 3 + 1] = y0 * (1 - k) + k * mountain(x, z, s) + (j ? (d - d0) * .06 * (1 - k) : 0); Q[o * 3 + 2] = z; B[o * 4] = 1; B[o * 4 + 1] = 0; B[o * 4 + 2] = 1; B[o * 4 + 3] = 0; }
    }
    mount[s] = { P: Q, A: B, nt: MT, nj: MJ };
  }
  // height table for flight, trees and long sun shadows
  const BT = 2048, BD = 640, DB = 4, H = { 1: new Float32Array(BT * BD).fill(-30), [-1]: new Float32Array(BT * BD).fill(-30) };
  for (const s of [1, -1]) for (const M of [near[s], mount[s]]) for (let i = 0; i < BT; i++) { const ii = Math.floor(i * M.nt / BT); let pd = -1, py = 0; for (let j = 0; j < M.nj; j++) { const o = (ii * M.nj + j) * 3, d = s * (Math.hypot(M.P[o], M.P[o + 2]) - R0), y = M.P[o + 1]; if (j) { const a = Math.min(pd, d), b = Math.max(pd, d); for (let k = Math.max(0, Math.ceil(a / DB)); k <= Math.min(BD - 1, Math.floor(b / DB)); k++) { const t = b - a < .01 ? 1 : (k * DB - pd) / (d - pd), h = py + (y - py) * t, q = i * BD + k; if (h > H[s][q]) H[s][q] = h; } } pd = d; py = y; } }
  const height = (x, z) => { const r = Math.hypot(x, z) - R0, s = r >= 0 ? 1 : -1, a = ((Math.atan2(z, x) / TAU + 1) % 1) * BT, d = Math.min(Math.abs(r) / DB, BD - 1.01), i = a | 0, k = d | 0, f = a - i, g = d - k, h = H[s], p = (i % BT) * BD + k, q = ((i + 1) % BT) * BD + k; return (h[p] * (1 - g) + h[p + 1] * g) * (1 - f) + (h[q] * (1 - g) + h[q + 1] * g) * f; };
  const S = U.uSun.value, sunVis = (x, y, z, k = 9) => { let v = 1; for (let t = 9; t < 1700; t *= 1.34) { const h = y + S.y * t - height(x + S.x * t, z + S.z * t); if (h < 0) { v = Math.min(v, 1 + h * k / t - .0); if (v <= 0) return 0; } } return v; };
  const norms = (M) => { const { P, nt, nj } = M, N = new Float32Array(P.length); for (let i = 0; i < nt; i++) { const a = ((i + 1) % nt) * nj, b = ((i + nt - 1) % nt) * nj; for (let j = 0; j < nj; j++) { const p = (a + j) * 3, q = (b + j) * 3, r = (i * nj + Math.min(j + 1, nj - 1)) * 3, t = (i * nj + Math.max(j - 1, 0)) * 3; const ax = P[p] - P[q], ay = P[p + 1] - P[q + 1], az = P[p + 2] - P[q + 2], bx = P[r] - P[t], by = P[r + 1] - P[t + 1], bz = P[r + 2] - P[t + 2]; let x = ay * bz - az * by, y = az * bx - ax * bz, z = ax * by - ay * bx; const l = Math.hypot(x, y, z) || 1; const o = (i * nj + j) * 3; N[o] = x / l; N[o + 1] = y / l; N[o + 2] = z / l; } } return N; };
  const mat = terrainMat(U), mesh = new T.Group(), sectors = [];
  const idx = (a, st, nj, sj, flip) => { const ix = [], row = nj; for (let i = 0; i < a; i += st) for (let j = 0; j < nj - 1; j += sj) { const J = Math.min(j + sj, nj - 1), p = i * row + j, q = (i + st) * row + j, r = i * row + J, t = (i + st) * row + J; flip ? ix.push(p, q, r, q, t, r) : ix.push(p, r, q, q, r, t); } return new T.BufferAttribute(new Uint32Array(ix), 1); };
  for (const s of [1, -1]) for (const [kind, M] of [['near', near[s]], ['mount', mount[s]]]) {
    const N = norms(M); if (s < 0) for (let i = 0; i < N.length; i++) N[i] = -N[i]; { let k = 0; for (let i = 1; i < N.length; i += 3) k += N[i]; if (k < 0) for (let i = 0; i < N.length; i++) N[i] = -N[i]; }
    for (let i = 0; i < M.nt; i++) for (let j = kind === 'near' ? 8 : 0; j < M.nj; j++) { const o = i * M.nj + j; M.A[o * 4 + 2] = kind === 'near' && (i & 1) ? -1 : sunVis(M.P[o * 3] + N[o * 3] * 4, M.P[o * 3 + 1] + N[o * 3 + 1] * 4, M.P[o * 3 + 2] + N[o * 3 + 2] * 4); }
    if (kind === 'near') for (let i = 1; i < M.nt; i += 2) for (let j = 8; j < M.nj; j++) M.A[(i * M.nj + j) * 4 + 2] = .5 * (M.A[((i - 1) * M.nj + j) * 4 + 2] + M.A[(((i + 1) % M.nt) * M.nj + j) * 4 + 2]);
    const parts = kind === 'near' ? SECT : 16, st = M.nt / parts, L0 = idx(st, 1, M.nj, 1, s > 0), L1 = idx(st, kind === 'near' ? 4 : 2, M.nj, 2, s > 0);
    for (let k = 0; k < parts; k++) {
      const n = (st + 1) * M.nj, p = new Float32Array(n * 3), q = new Float32Array(n * 3), a = new Float32Array(n * 4); for (let i = 0; i <= st; i++) { const src = ((k * st + i) % M.nt) * M.nj, dst = i * M.nj; p.set(M.P.subarray(src * 3, (src + M.nj) * 3), dst * 3); q.set(N.subarray(src * 3, (src + M.nj) * 3), dst * 3); a.set(M.A.subarray(src * 4, (src + M.nj) * 4), dst * 4); }
      const mk = ix => { const g = new T.BufferGeometry(); g.setAttribute('position', at.p); g.setAttribute('normal', at.q); g.setAttribute('aA', at.a); g.setIndex(ix); g.computeBoundingSphere(); return g; }, at = { p: new T.BufferAttribute(p, 3), q: new T.BufferAttribute(q, 3), a: new T.BufferAttribute(a, 4) };
      const g0 = mk(L0), g1 = mk(L1), m = new T.Mesh(g0, mat); mesh.add(m); sectors.push({ kind, s, th: (k + .5) / parts * TAU, m, g0, g1, c: g0.boundingSphere.center });
    }
  }
  // exact ground on the near mesh (for trees and stones)
  const ground = (th, s, a) => { const M = near[s], i = Math.floor(((th / TAU + 1) % 1) * NT) % NT, W = halfW(i / NT * TAU, s); let pd = 0, py = 0; for (let j = 10; j < NJ; j++) { const o = (i * NJ + j) * 3, d = s * (Math.hypot(M.P[o], M.P[o + 2]) - R0), y = M.P[o + 1]; if (d >= W + a && j > 10) return [py + (y - py) * clamp((W + a - pd) / (d - pd || 1)), (y - py) / Math.max(d - pd, .05), W]; pd = d; py = y; } return [height((R0 + s * (W + a)) * Math.cos(th), (R0 + s * (W + a)) * Math.sin(th)), .3, W]; };
  return { mesh, sectors, height, sunVis, ground, near, mat };
}
export const ROCK = `
vec3 rockCol(vec3 P,vec3 w,float dark,out vec3 dn,out float cav){
  vec4 rx=texture(uRock,P.zy*vec2(1.0/38.0,1.0/64.0)),rz=texture(uRock,P.xy*vec2(1.0/38.0,1.0/64.0)),ry=texture(uRock,P.xz/38.0);
  dn=w.x*vec3(0.0,rx.g*0.6,rx.r)+w.z*vec3(rz.r,rz.g*0.6,0.0)+w.y*vec3(ry.r,0.0,ry.g)*0.7; cav=w.x*rx.a+w.z*rz.a+w.y*ry.a; float h=w.x*rx.b+w.z*rz.b+w.y*ry.b;
  float st=w.x*texture(uNoise,vec2(P.z*0.0105,P.y*0.0011)).r+w.z*texture(uNoise,vec2(P.x*0.0105,P.y*0.0011)).r+w.y*0.5;
  float st2=w.x*texture(uNoise,vec2(P.z*0.034+0.3,P.y*0.0030)).g+w.z*texture(uNoise,vec2(P.x*0.034+0.3,P.y*0.0030)).g+w.y*0.5; float bl=texture(uNoise,P.xz*0.0021+P.y*0.0017).r;
  vec3 tan_=mix(vec3(0.120,0.078,0.066),vec3(0.300,0.205,0.160),clamp(h*1.15+(bl-0.5)*1.5,0.0,1.0)); vec3 dk=mix(vec3(0.034,0.038,0.066),vec3(0.112,0.108,0.148),clamp(h*1.1,0.0,1.0));
  float k=smoothstep(0.455,0.55,st+(st2-0.5)*0.40); vec3 c=mix(tan_,vec3(0.050,0.042,0.066),k*0.88); c=mix(c,dk*mix(1.0,0.6,k),dark); return c; }
`;
export function terrainMat(U, arch = false) {
  return new T.ShaderMaterial({
    uniforms: U, vertexShader: `attribute vec4 aA; varying vec3 vP,vN; varying vec4 vA; void main(){ vP=position; vN=normal; vA=aA; gl_Position=projectionMatrix*viewMatrix*vec4(position,1.0); }`,
    fragmentShader: COMMON + ROCK + `varying vec3 vP,vN; varying vec4 vA;
    void main(){ ${CLIP}
      vec3 N=normalize(vN),G=N; float L=length(vP-uCam); vec3 w=pow(abs(N),vec3(5.0)); w/=w.x+w.y+w.z; vec3 dn; float cav; vec3 rock=rockCol(vP,w,vA.w,dn,cav);
      float n1=texture(uNoise,vP.xz*0.0045).r,n2=texture(uNoise,vP.xz*0.021+0.4).g,n3=texture(uNoise,vP.xz*0.11).r,wz=texture(uNoise,vP.xz*0.05).b; float up=G.y;
      float steep=1.0-smoothstep(0.58-0.30*vA.w,0.80-0.30*vA.w,up+(n2-0.5)*(0.5+0.4*vA.w)+(n3-0.5)*0.25);
      vec3 olive=mix(vec3(0.075,0.085,0.022),vec3(0.165,0.150,0.048),smoothstep(0.35,0.65,n2)); vec3 heath=mix(vec3(0.082,0.052,0.058),vec3(0.150,0.098,0.084),smoothstep(0.35,0.65,n3)); float al=vP.y+(n1-0.5)*160.0+(n2-0.5)*50.0;
      vec3 soil=mix(olive,heath,smoothstep(40.0,190.0,al)); vec3 moss=mix(vec3(0.036,0.066,0.012),vec3(0.115,0.180,0.030),smoothstep(0.4,0.65,n3)); soil=mix(soil,moss,clamp(vA.y+vA.w,0.0,1.0)*(1.0-smoothstep(170.0,320.0,al)));
      soil*=0.72+0.5*smoothstep(0.1,0.6,wz);
      vec3 sand=mix(vec3(0.40,0.30,0.215),vec3(0.56,0.46,0.36),n3)*mix(0.72,1.05,smoothstep(0.25,0.6,texture(uNoise,vP.xz*0.23).b)); float sk=1.0-smoothstep(1.7,3.4,vP.y+(n2-0.5)*2.6); sand*=mix(0.50,1.0,smoothstep(0.05,0.75,vP.y+(n3-0.5)*0.4));
      soil=mix(soil,sand,sk); steep*=1.0-sk*(1.0-vA.y);
      vec3 a=mix(soil,rock,steep);
      float sp=texture(uNoise,vP.xz*0.0065+0.7).r; float sn=max(smoothstep(0.0,0.03,sp-0.725+min(vP.y,200.0)*0.0002),smoothstep(0.0,0.10,(vP.y+(n1-0.5)*200.0+(n2-0.5)*40.0-285.0)*0.0030+(sp-0.5)*0.5))*smoothstep(0.62,0.80,up+(al-150.0)*0.0004)*smoothstep(3.0,9.0,vP.y); a=mix(a,vec3(0.74,0.72,0.82),sn);
      float wet=(1.0-smoothstep(0.4,2.2,vP.y+(n2-0.5)*2.0))*steep; a*=1.0-0.55*wet;
      N=normalize(N+dn*mix(0.20,0.85,steep)*(1.0-sn*0.8)+vec3(n3-0.5,0.0,texture(uNoise,vP.xz*0.11+0.5).g-0.5)*(1.0-steep)*0.9);
      float ao=vA.x*mix(1.0,0.45+0.55*cav,steep*0.8); float sh=vA.z*shadow0(vP,G,1.0); float nl=max(dot(N,uSun),0.0); nl=mix(nl,sqrt(nl),0.3);
      vec3 c=a*(SUNC*nl*sh*mix(0.10,1.0,ao)+ambient(N,vP)*ao+vec3(0.16,0.09,0.05)*max(dot(N,-uSun*vec3(1,-0.3,1)),0.0)*ao);
      gl_FragColor=vec4(haze(c,vP),1.0); }`
  });
}
// a rock tower: a closed column wall
export function tower(cx, cz, r, h, seed, U, T0) {
  const nu = 150, nv = 84, P = [], A = [], ix = []; const c0 = seed * 13.7;
  for (let i = 0; i < nu; i++) { const a = i / nu * TAU, ca = Math.cos(a), sa = Math.sin(a), u = i / nu * Math.round(TAU * r / 9) * 9; for (let j = 0; j <= nv; j++) { const q = j / nv, q2 = Math.min(q / .8, 1), t = clamp((q - .8) / .2), y = -14 + (h + 14) * q2 + t * r * .22; const n = Math.round(TAU * r / 9), x = i / nu * n, k = Math.floor(x + .4 * n3(ca * 3 + c0, y / 30, sa * 3)), f = Math.abs((x - k - .5) * 2), off = hash((k % n + n) % n * 17 + Math.floor((y + 50 * hash(k, seed)) / 38), seed + 3);
      let rr = r * (1.18 - .42 * q2) + 7 * n3(ca * 1.6 + c0, y / 55, sa * 1.6) + off * 4.2 + (1 - Math.min(f, 1) ** 4) * 3.2 + 1.8 * n3(ca * r / 7, y / 10, sa * r / 7 + c0); rr *= Math.sqrt(1 - Math.min(t, .9995) ** 2 * .98 - (t >= 1 ? .02 : 0)); P.push(cx + rr * ca, y + (hash((k % n + n) % n, seed + 5) - .5) * 16 * q2 ** 3 * (1 - t), cz + rr * sa); A.push(mix(.35, 1, ss(0, .4, 1 - Math.min(f, 1))), 1, 1, 0); } }
  for (let i = 0; i < nu; i++) for (let j = 0; j < nv; j++) { const a = i * (nv + 1) + j, b = ((i + 1) % nu) * (nv + 1) + j; ix.push(a, a + 1, b, b, a + 1, b + 1); }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setAttribute('aA', new T.Float32BufferAttribute(A, 4)); g.setIndex(ix); g.computeVertexNormals(); const N = g.attributes.normal, a = g.attributes.aA; for (let i = 0; i < N.count; i++) a.setZ(i, T0.sunVis(P[i * 3] + N.getX(i) * 3, P[i * 3 + 1] + 2, P[i * 3 + 2] + N.getZ(i) * 3)); g.computeBoundingSphere(); return g;
}
// the rock arch: density field and surface nets
export const archF = (x, y, e) => { // x along the flight, y up, e across
  const top = 95 + 40 * ss(12, 84, Math.abs(e + 4)) + 17 * n3(e / 17, 4, x / 60) + 6 * n3(e / 8, 1, x / 24), hw = 17 + Math.max(100 - y, 0) * .24 + 12 * ss(30, 95, Math.abs(e)) + 6 * n3(e / 24, y / 30, 2.2);
  const wall = Math.min(hw - Math.abs(x + 7 * n3(e / 40, 0, 9)), (top - y) * .55); const ry = y > 45 ? 27 : 25, hx = e * (1 + .2 * n3(y / 14, x / 20, 4)), hole = 25 * (Math.hypot(hx / 27, (y - 45) / ry) - 1) + 5 * n3(e / 9, y / 9, x / 12) + 2 * n3(e / 4, y / 4, x / 5);
  const k = Math.min(wall, hole); if (k > 16 || k < -16) return k; const v = cols(e * 1 + 400 + (x > 0 ? 0 : 2300) + 4 * n3(e / 20, y / 16, x / 20), y, 8, 77); return k + 7 * Math.max(0, n3(e / 19, y / 24, 5 + x / 30) + .15) * Math.sin(y / 6 + 5 * n3(e / 26, y / 40, x / 22)) - 5.5 + v[0] * 5.5 - 2 * (1 - ss(0, .3, v[1])) + 3.4 * n3(x / 9, y / 13, e / 9) + 1.5 * n3(x / 4, y / 6, e / 4);
};
export function makeArch(U, T0) {
  const s = 1.7, nx = 60, ny = 88, nz = 170, x0 = -51, y0 = -10, z0 = -nz * s / 2, D = new Float32Array(nx * ny * nz), I = new Int32Array(nx * ny * nz).fill(-1), at = (i, j, k) => i + nx * (j + ny * k); for (let k = 0; k < nz; k++) for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) D[at(i, j, k)] = archF(x0 + i * s, y0 + j * s, z0 + k * s);
  const L = [], ix = [], O = [[0, 0, 0], [1, 0, 0], [0, 1, 0], [1, 1, 0], [0, 0, 1], [1, 0, 1], [0, 1, 1], [1, 1, 1]], E = [[0, 1], [2, 3], [4, 5], [6, 7], [0, 2], [1, 3], [4, 6], [5, 7], [0, 4], [1, 5], [2, 6], [3, 7]];
  for (let k = 0; k < nz - 1; k++) for (let j = 0; j < ny - 1; j++) for (let i = 0; i < nx - 1; i++) { const v = O.map(o => D[at(i + o[0], j + o[1], k + o[2])]); let m = 0; v.forEach(q => m += q > 0); if (!m || m === 8) continue; let x = 0, y = 0, z = 0, n = 0; for (const [a, b] of E) if (v[a] > 0 !== v[b] > 0) { const t = v[a] / (v[a] - v[b]); x += mix(O[a][0], O[b][0], t); y += mix(O[a][1], O[b][1], t); z += mix(O[a][2], O[b][2], t); n++; } I[at(i, j, k)] = L.length / 3; L.push(x0 + (i + x / n) * s, y0 + (j + y / n) * s, z0 + (k + z / n) * s); }
  const quad = (a, b, c, d, f) => { if (a < 0 || b < 0 || c < 0 || d < 0) return; f ? ix.push(a, b, c, a, c, d) : ix.push(a, c, b, a, d, c); };
  for (let k = 1; k < nz - 1; k++) for (let j = 1; j < ny - 1; j++) for (let i = 1; i < nx - 1; i++) { const p = D[at(i, j, k)] > 0; if (p !== D[at(i + 1, j, k)] > 0) quad(I[at(i, j - 1, k - 1)], I[at(i, j, k - 1)], I[at(i, j, k)], I[at(i, j - 1, k)], p); if (p !== D[at(i, j + 1, k)] > 0) quad(I[at(i - 1, j, k - 1)], I[at(i - 1, j, k)], I[at(i, j, k)], I[at(i, j, k - 1)], p); if (p !== D[at(i, j, k + 1)] > 0) quad(I[at(i - 1, j - 1, k)], I[at(i, j - 1, k)], I[at(i, j, k)], I[at(i - 1, j, k)], p); }
  // local (x along, y, e across) -> world
  const c = Math.cos(ARCH), q = Math.sin(ARCH), n = L.length / 3, P = new Float32Array(n * 3), A = new Float32Array(n * 4); for (let i = 0; i < n; i++) { const x = L[i * 3], y = L[i * 3 + 1], e = L[i * 3 + 2]; P[i * 3] = c * (R0 + e) - q * x; P[i * 3 + 1] = y; P[i * 3 + 2] = q * (R0 + e) + c * x; }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(P, 3)); g.setIndex(ix); g.computeVertexNormals(); const N = g.attributes.normal;
  { let k = 0; for (let i = 0; i < n; i += 7) { const nx_ = N.getX(i) * -q + N.getZ(i) * c, ne = N.getX(i) * c + N.getZ(i) * q, x = L[i * 3], y = L[i * 3 + 1], e = L[i * 3 + 2]; k += archF(x + nx_ * 2, y + N.getY(i) * 2, e + ne * 2) < 0 ? 1 : -1; } if (k < 0) { const a = g.index.array; for (let i = 0; i < a.length; i += 3) { const t = a[i]; a[i] = a[i + 1]; a[i + 1] = t; } g.computeVertexNormals(); } }
  const M = g.attributes.normal, S = U.uSun.value, sx = -S.x * q + S.z * c, se = S.x * c + S.z * q;
  for (let i = 0; i < n; i++) { const nx_ = M.getX(i) * -q + M.getZ(i) * c, ny_ = M.getY(i), ne = M.getX(i) * c + M.getZ(i) * q, x = L[i * 3], y = L[i * 3 + 1], e = L[i * 3 + 2]; let ao = 0; for (const h of [3, 7, 15]) ao += clamp(-archF(x + nx_ * h, y + ny_ * h, e + ne * h) / h * .9); let v = T0.sunVis(P[i * 3] + M.getX(i) * 4, y + 4, P[i * 3 + 2] + M.getZ(i) * 4); for (let t = 5; t < 90 && v > 0; t += 5) if (archF(x + nx_ * 3 + sx * t, y + 2 + S.y * t, e + ne * 3 + se * t) > 0) v = 0; A[i * 4] = .25 + .8 * ao / 3; A[i * 4 + 1] = 1; A[i * 4 + 2] = v; A[i * 4 + 3] = .85; }
  g.setAttribute('aA', new T.BufferAttribute(A, 4)); g.computeBoundingSphere(); return g;
}
// density of the arch at a world position (> 0 is rock)
export const archAt = p => { const c = Math.cos(ARCH), q = Math.sin(ARCH), x = -q * p.x + c * p.z, e = c * p.x + q * p.z - R0; return Math.abs(x) > 60 || Math.abs(e) > 140 ? -99 : archF(x, p.y, e); };
