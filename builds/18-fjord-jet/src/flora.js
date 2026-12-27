import * as T from 'three';
import { rng, n3, fbm, ss, mix, clamp } from './util.js';
import { COMMON, CLIP } from './glsl.js';
import { R0, TAU, cliff } from './terrain.js';
// conifers with three levels of detail, shore stones, grass tufts
function geo(P, N, A) { const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new T.Float32BufferAttribute(N, 3)); g.setAttribute('aT', new T.Float32BufferAttribute(A, 1)); return g; }
function tree(level, seed) {
  const r = rng(seed), P = [], N = [], A = [], tri = (a, b, c, ta, tb, tc) => { for (const [p, t] of [[a, ta], [b, tb], [c, tc]]) { P.push(...p); const l = Math.hypot(p[0], p[2]) || 1, k = t < 0 ? 1 : .75, n = [p[0] / l * k, t < 0 ? .05 : .66, p[2] / l * k]; N.push(...n); A.push(t); } };
  const ts = level ? 3 : 6; for (let i = 0; i < ts; i++) { const a = i / ts * TAU, b = (i + 1) / ts * TAU, q = .013; tri([Math.cos(a) * q, -.03, Math.sin(a) * q], [Math.cos(b) * q, -.03, Math.sin(b) * q], [0, .9, 0], -1, -1, -1); }
  if (level === 2) { for (let k = 0; k < 4; k++) { const h = .10 + k * .215, R = .185 * (1 - h) ** .8 + .02, n = 5, o = r() * 6; for (let i = 0; i < n; i++) { const a = o + i / n * TAU, b = o + (i + 1) / n * TAU, m = (a + b) / 2; tri([Math.cos(a) * R, h - .03, Math.sin(a) * R], [Math.cos(b) * R * .8, h, Math.sin(b) * R * .8], [0, h + .30, 0], .9, .7, .15); } } return geo(P, N, A); }
  const W = level ? 10 : 19; for (let w = 0; w < W; w++) {
    const q = w / W, h = .10 + .88 * q ** .93, R = (.20 * (1 - h) ** .78 + .012) * (.82 + .36 * r()), n = Math.round(mix(level ? 6 : 9, level ? 4 : 5, q)), o = r() * 6;
    for (let i = 0; i < n; i++) {
      const a = o + (i + (r() - .5) * .5) / n * TAU, c = Math.cos(a), s = Math.sin(a), L = R * (.8 + .35 * r()), dr = L * (.42 - .25 * q), at = (t, side, up = 0) => [c * L * t - s * side, h - dr * t * (1.25 - .45 * t) + up, s * L * t + c * side];
      if (level) { const wd = L * .42; tri(at(0, 0, .012), at(.62, wd), at(1, 0), .05, .65, 1); tri(at(0, 0, .012), at(1, 0), at(.62, -wd), .05, 1, .65); }
      else { const wd = L * .34, seg = 3; for (let k = 0; k < seg; k++) { const t0 = k / seg * .92, t1 = t0 + .40, ww = wd * (1 - k * .22); for (const z of [1, -1]) { const A0 = at(t0, 0, .010), B0 = at(t0 + .33, 0, .008), C0 = at(t1, z * ww, -.008); z > 0 ? tri(A0, C0, B0, .1 + t0 * .5, .55 + t1 * .5, .25 + t0 * .5) : tri(A0, B0, C0, .1 + t0 * .5, .25 + t0 * .5, .55 + t1 * .5); } } tri(at(.72, wd * .16), at(1.06, 0), at(.72, -wd * .16), .7, 1, .7); }
    }
  }
  return geo(P, N, A);
}
function stone(seed, det) { const g = new T.IcosahedronGeometry(1, det), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), k = .82 + .42 * n3(x * 1.1 + seed * 9, y * 1.1, z * 1.1) + .10 * n3(x * 3 + seed, y * 3, z * 3); p.setXYZ(i, x * k, Math.max(y * k * .72, -.4), z * k); } const m = new Map(), key = i => `${p.getX(i).toFixed(3)},${p.getY(i).toFixed(3)},${p.getZ(i).toFixed(3)}`; g.computeVertexNormals(); const n = g.attributes.normal; for (let i = 0; i < p.count; i++) { const k = key(i), v = m.get(k) || [0, 0, 0]; v[0] += n.getX(i); v[1] += n.getY(i); v[2] += n.getZ(i); m.set(k, v); } const N = []; for (let i = 0; i < p.count; i++) { const v = m.get(key(i)), l = Math.hypot(...v) || 1; N.push(v[0] / l, v[1] / l, v[2] / l); } return geo([...p.array], N, new Array(p.count).fill(0)); }
function tuft(seed) { const r = rng(seed), P = [], N = [], A = []; for (let i = 0; i < 26; i++) { const a = r() * TAU, d = r() * .5, x = Math.cos(a) * d, z = Math.sin(a) * d, b = r() * TAU, w = .055, l = .5 + r() * .7, h = .55 + r() * .75; const p = [[x - Math.cos(b) * w, -.1, z - Math.sin(b) * w], [x + Math.cos(b) * w, -.1, z + Math.sin(b) * w], [x + Math.cos(a) * l * .55, h, z + Math.sin(a) * l * .55]]; p.forEach((q, k) => { P.push(...q); N.push(Math.cos(a) * .5, .8, Math.sin(a) * .5); A.push(k === 2 ? 1 : 0); }); } return geo(P, N, A); }
const VS = `attribute float aT; varying vec3 vP,vN; varying float vT,vH; varying vec3 vO; void main(){ vec4 w=instanceMatrix*vec4(position,1.0); vP=w.xyz; vO=instanceMatrix[3].xyz; vN=normalize(mat3(instanceMatrix)*normal); vT=aT; vH=position.y; gl_Position=projectionMatrix*viewMatrix*w; }`;
export function makeFlora(U, TR) {
  const treeM = new T.ShaderMaterial({ side: T.DoubleSide, uniforms: U, vertexShader: VS, fragmentShader: COMMON + `varying vec3 vP,vN,vO; varying float vT,vH; void main(){ ${CLIP}
    float r=fract(sin(dot(vO.xz,vec2(12.99,78.23)))*43758.5),r2=fract(r*57.3); vec3 V=normalize(uCam-vP),N=normalize(vN); float n=texture(uNoise,vP.xz*0.21+vP.y*0.17).r;
    vec3 tip=mix(vec3(0.050,0.125,0.055),vec3(0.125,0.165,0.040),r2*r2); tip=mix(tip,vec3(0.030,0.105,0.080),r*0.55); vec3 a=mix(vec3(0.010,0.028,0.022),tip,smoothstep(0.0,1.0,vT+(n-0.5)*0.7)); a*=0.75+0.5*r;
    float ao=mix(0.22,1.0,smoothstep(0.0,0.9,vT))*mix(0.55,1.0,smoothstep(0.0,0.6,vH)); if(vT<-0.5){ a=vec3(0.13,0.070,0.045); ao=0.55; }
    float sh=shadow0(vP+N*0.7,N,1.0); float nl=clamp(dot(N,uSun)*0.62+0.38,0.0,1.0); float tr=pow(max(dot(-V,uSun),0.0),2.0)*2.0*max(vT,0.0);
    vec3 c=a*(SUNC*(nl+tr)*sh*ao+ambient(N,vP)*ao*1.5); gl_FragColor=vec4(haze(c,vP),1.0); }` });
  const stoneM = new T.ShaderMaterial({ uniforms: U, vertexShader: VS, fragmentShader: COMMON + `varying vec3 vP,vN,vO; varying float vT,vH; void main(){ ${CLIP}
    float r=fract(sin(dot(vO.xz,vec2(12.99,78.23)))*43758.5),r2=fract(r*57.3); vec3 N=normalize(vN); vec3 w=abs(N); w/=w.x+w.y+w.z; vec4 k=w.x*texture(uRock,vP.zy/9.0+r)+w.y*texture(uRock,vP.xz/9.0+r)+w.z*texture(uRock,vP.xy/9.0+r); float n=w.x*texture(uNoise,vP.zy*0.13).r+w.y*texture(uNoise,vP.xz*0.13).r+w.z*texture(uNoise,vP.xy*0.13).r;
    vec3 a=mix(vec3(0.17,0.12,0.12),vec3(0.44,0.38,0.42),r2); a=mix(a,vec3(0.40,0.27,0.18),step(0.72,r)*0.8); a*=0.65+0.7*n; a*=mix(0.35,1.0,smoothstep(0.1,0.7,vP.y+(n-0.5)*0.6)); N=normalize(N+vec3(k.r,0.0,k.g)*0.22);
    float ao=0.45+0.55*smoothstep(-0.35,0.35,vH); float sh=shadow0(vP,N,1.0); vec3 c=a*(SUNC*max(dot(N,uSun),0.0)*sh+ambient(N,vP)*ao); gl_FragColor=vec4(haze(c,vP),1.0); }` });
  const tuftM = new T.ShaderMaterial({ side: T.DoubleSide, uniforms: U, vertexShader: VS, fragmentShader: COMMON + `varying vec3 vP,vN,vO; varying float vT,vH; void main(){ ${CLIP}
    float r=fract(sin(dot(vO.xz,vec2(12.99,78.23)))*43758.5); vec3 a=mix(vec3(0.055,0.085,0.012),mix(vec3(0.17,0.24,0.035),vec3(0.27,0.24,0.055),r),vT); vec3 V=normalize(uCam-vP); float sh=shadow0(vP,vec3(0,1,0),1.0); vec3 c=a*(SUNC*(0.45+pow(max(dot(-V,uSun),0.0),2.0)*0.6)*sh+ambient(vec3(0,1,0),vP)*mix(0.4,1.0,vT)); gl_FragColor=vec4(haze(c,vP),1.0); }` });
  const G = [[tree(0, 5), tree(1, 5), tree(2, 5)], [tree(0, 91), tree(1, 91), tree(2, 91)]], S0 = [stone(1, 3), stone(2, 3)], S1 = [stone(1, 1), stone(2, 1)], TU = tuft(4);
  const group = new T.Group(), cells = [], r = rng(77), SE = 96, m4 = new T.Matrix4(), q = new T.Quaternion(), e = new T.Euler(), v = new T.Vector3(), sc = new T.Vector3(); let count = 0;
  for (const s of [1, -1]) for (let k = 0; k < SE; k++) {
    const T_ = [[], []], St = [[], []], Tu = []; const len = CIRCstep(SE);
    for (let i = 0; i < 520; i++) {
      const th = (k + r()) / SE * TAU, a = 13 + 330 * r() ** 1.35, c = cliff(th, s); if (c > .1 && c < .95 && a < 60) continue; const [y, sl, W] = TR.ground(th, s, a); if (y < 2.6 || sl > 1.15) continue; if (c > .5 && a < 70) continue;
      const R = R0 + s * (W + a), x = R * Math.cos(th), z = R * Math.sin(th), dn = n3(x / 55, 3, z / 55) + .5 * n3(x / 17, 8, z / 17) + .46 - a * .0030 - (y > 170 ? (y - 170) / 150 : 0); if (dn < .15 + r() * .3) continue;
      const h = (9 + 15 * r() ** 1.2) * (y > 100 ? .72 : 1) * (a < 24 ? .75 : 1), wd = h * (.85 + .5 * r()); q.setFromEuler(e.set((r() - .5) * .07, r() * TAU, (r() - .5) * .07)); T_[r() * 2 | 0].push(m4.compose(v.set(x, y - .5, z), q, sc.set(wd, h, wd)).clone()); count++;
    }
    for (let i = 0; i < 170; i++) { const th = (k + r()) / SE * TAU; if (cliff(th, s) > .35) continue; const cl = n3(Math.cos(th) * 60, s, Math.sin(th) * 60); if (cl < -.25 + r() * .3 - .15) continue; const a = -2 + 17 * r() ** 1.4, [y, , W] = TR.ground(th, s, a), R = R0 + s * (W + a), z = .4 + 2.9 * r() ** 2.7; q.setFromEuler(e.set((r() - .5) * .3, r() * TAU, (r() - .5) * .3)); St[r() * 2 | 0].push(m4.compose(v.set(R * Math.cos(th), y - z * .1, R * Math.sin(th)), q, sc.set(z * (1 + r() * .7), z * (.7 + .4 * r()), z)).clone()); }
    for (let i = 0; i < 420; i++) { const th = (k + r()) / SE * TAU; if (cliff(th, s) > .2) continue; const a = 9 + 34 * r() ** 1.3, [y, sl, W] = TR.ground(th, s, a); if (y < 1.9 || sl > .8) continue; const R = R0 + s * (W + a), x = R * Math.cos(th), z = R * Math.sin(th); if (n3(x / 14, 5, z / 14) < -.05) continue; const h = 1 + 1.6 * r(); q.setFromEuler(e.set(0, r() * TAU, 0)); Tu.push(m4.compose(v.set(x, y, z), q, sc.set(h * 1.25, h, h * 1.25)).clone()); }
    const th = (k + .5) / SE * TAU, cell = { th, s, tree: [], c: new T.Vector3(Math.cos(th) * (R0 + s * 200), 30, Math.sin(th) * (R0 + s * 200)), tufts: null, stones: [] };
    const inst = (g, m, L) => { const o = new T.InstancedMesh(g, m, L.length); L.forEach((x, i) => o.setMatrixAt(i, x)); o.computeBoundingSphere(); group.add(o); return o; };
    T_.forEach((L, v) => { if (!L.length) return; const o = inst(G[v][0], treeM, L); o.userData.g = G[v]; cell.tree.push(o); }); St.forEach((L, v) => { if (L.length) { const o = inst(S0[v], stoneM, L); o.userData.g = [S0[v], S1[v]]; cell.stones.push(o); } }); if (Tu.length) cell.tufts = inst(TU, tuftM, Tu); cells.push(cell);
  }
  return { group, cells, count };
}
const CIRCstep = n => TAU * R0 / n;
