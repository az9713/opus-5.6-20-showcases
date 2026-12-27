import * as T from 'three';
import { COMMON } from './glsl.js';
export const rnd = (a = 1, b) => b === undefined ? Math.random() * a : a + Math.random() * (b - a);
const hh = (x, y, z) => { let h = Math.imul(x, 374761393) + Math.imul(y, 668265263) + Math.imul(z, 1274126177) | 0; h = Math.imul(h ^ h >>> 13, 1274126177); return ((h ^ h >>> 16) >>> 0) / 4294967296; };
export function noise3(x, y, z) { const i = Math.floor(x), j = Math.floor(y), k = Math.floor(z); let u = x - i, v = y - j, w = z - k; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); w = w * w * (3 - 2 * w); const L = (a, b, t) => a + (b - a) * t;
  return L(L(L(hh(i, j, k), hh(i + 1, j, k), u), L(hh(i, j + 1, k), hh(i + 1, j + 1, k), u), v), L(L(hh(i, j, k + 1), hh(i + 1, j, k + 1), u), L(hh(i, j + 1, k + 1), hh(i + 1, j + 1, k + 1), u), v), w) * 2 - 1; }
const fbm3 = (x, y, z, n = 4) => { let a = .5, s = 0; for (let i = 0; i < n; i++) { s += a * noise3(x, y, z); x *= 2.03; y *= 2.03; z *= 2.03; a *= .5; } return s; };
const MAT = { stone: 0, wood: 1, bone: 2, metal: 3, coral: 4, cloth: 5, plant: 6, rope: 7 };
const V3 = (x, y, z) => new T.Vector3(x, y, z), lerp = (a, b, t) => a + (b - a) * t;
export class Builder {
  constructor() { this.p = []; this.n = []; this.c = []; this.u = []; this.i = []; this.M = new T.Matrix4(); this.nm = new T.Matrix3(); }
  at(x, y, z, rx = 0, ry = 0, rz = 0, s = 1) { this.M.compose(V3(x, y, z), new T.Quaternion().setFromEuler(new T.Euler(rx, ry, rz, 'YXZ')), Array.isArray(s) ? V3(...s) : V3(s, s, s)); return this; }
  // grid of (nu+1)x(nv+1) points; fn(u,v) -> [x,y,z]; normals from the grid
  grid(nu, nv, fn, col, mat, uvs = [1, 1], M = this.M, flip = false) {
    const b = this.p.length / 3, P = []; for (let i = 0; i <= nu; i++) for (let j = 0; j <= nv; j++) P.push(fn(i / nu, j / nv));
    const N = new T.Matrix3().getNormalMatrix(M), t = V3(), at = (i, j) => P[i * (nv + 1) + j];
    const same = (a, b) => Math.abs(a[0] - b[0]) + Math.abs(a[1] - b[1]) + Math.abs(a[2] - b[2]) < 1e-5, wu = same(at(0, nv >> 1), at(nu, nv >> 1)), wv = same(at(nu >> 1, 0), at(nu >> 1, nv));
    for (let i = 0; i <= nu; i++) for (let j = 0; j <= nv; j++) {
      const q = at(i, j), a = at(i ? i - 1 : wu ? nu - 1 : 0, j), c = at(i < nu ? i + 1 : wu ? 1 : nu, j), d = at(i, j ? j - 1 : wv ? nv - 1 : 0), e = at(i, j < nv ? j + 1 : wv ? 1 : nv);
      const n = V3(c[0] - a[0], c[1] - a[1], c[2] - a[2]).cross(V3(e[0] - d[0], e[1] - d[1], e[2] - d[2])); if (flip) n.negate(); n.applyMatrix3(N); if (n.lengthSq() < 1e-14) n.set(0, 1, 0); n.normalize();
      t.set(...q).applyMatrix4(M); this.p.push(t.x, t.y, t.z); this.n.push(n.x, n.y, n.z); const cc = typeof col === 'function' ? col(i / nu, j / nv, q) : col; this.c.push(...cc); this.u.push(i / nu * uvs[0], j / nv * uvs[1], mat);
    }
    for (let i = 0; i < nu; i++) for (let j = 0; j < nv; j++) { const a = b + i * (nv + 1) + j, c = a + nv + 1; flip ? this.i.push(a, a + 1, c, a + 1, c + 1, c) : this.i.push(a, c, a + 1, a + 1, c, c + 1); }
    return this;
  }
  tube(pts, r, col, mat, seg = 6, uvl = 1) { // pts: array of Vector3, r: number or fn(t)
    const n = pts.length - 1, F = []; let up = Math.abs(pts[1].y - pts[0].y) > .9 * pts[0].distanceTo(pts[1]) ? V3(1, 0, 0) : V3(0, 1, 0);
    for (let i = 0; i <= n; i++) { const d = pts[Math.min(i + 1, n)].clone().sub(pts[Math.max(i - 1, 0)]).normalize(), s = V3().crossVectors(d, up).normalize(); up = V3().crossVectors(s, d).normalize(); F.push([s, up.clone()]); }
    const R = typeof r === 'function' ? r : () => r;
    const b0 = this.u.length; this.grid(n, seg, (u, v) => { const i = Math.round(u * n), a = v * Math.PI * 2, q = R(u, a), [s, w] = F[i], c = Math.cos(a) * q, d = Math.sin(a) * q; return [pts[i].x + s.x * c + w.x * d, pts[i].y + s.y * c + w.y * d, pts[i].z + s.z * c + w.z * d]; }, col, mat, [uvl, 1], new T.Matrix4());
    if (mat === 4 || mat === 6) for (let k = b0; k < this.u.length; k += 3) { const q = this.u[k]; this.u[k] = this.u[k + 1]; this.u[k + 1] = q; } return this;
  }
  box(w, h, d, col, mat, rough = .02, sub = 3) { // box with worn faces; u runs along the longest side
    const s = rnd(100); const f = (ax, sg) => this.grid(ax === 0 ? 1 : sub, ax === 0 ? sub : 1, (u, v) => { let q = ax === 0 ? [sg * w / 2, (u - .5) * h, (v - .5) * d] : ax === 1 ? [(u - .5) * w, sg * h / 2, (v - .5) * d] : [(u - .5) * w, (v - .5) * h, sg * d / 2]; const n = noise3(q[0] * 2 + s, q[1] * 2, q[2] * 2) * rough, m = noise3(q[0] * 2, q[1] * 2 + s, q[2] * 2) * rough; return [q[0] + n, q[1] + m, q[2] + n]; }, col, mat, ax === 0 ? [h, d] : ax === 1 ? [w, d] : [w, h], this.M, ax === 0 ? sg < 0 : ax === 1 ? sg > 0 : sg < 0);
    for (const a of [0, 1, 2]) for (const g of [-1, 1]) f(a, g); return this;
  }
  blob(rx, ry, rz, amp, fr, col, mat, nu = 28, nv = 18, box = 0) { // displaced ball; box>0 gives a worn block
    const s = rnd(200);
    return this.grid(nu, nv, (u, v) => { const a = u * Math.PI * 2, b = v * Math.PI; let x = Math.sin(b) * Math.cos(a), y = Math.cos(b), z = Math.sin(b) * Math.sin(a); if (box) { const k = 1 / Math.pow(Math.abs(x) ** box + Math.abs(y) ** box + Math.abs(z) ** box, 1 / box); x *= k; y *= k; z *= k; }
      const q = 1 + amp * (fbm3(x * fr * rx + s, y * fr * ry, z * fr * rz, 4) * 1.6 - .55 * Math.max(0, noise3(x * fr * 2.2 * rx, y * fr * 2.2 * ry + s, z * fr * 2.2 * rz))); return [x * rx * q, y * ry * q, z * rz * q]; }, col, mat, [4, 2], this.M, true);
  }
  geometry() { const g = new T.BufferGeometry(), f = (k, a, n) => g.setAttribute(k, new T.Float32BufferAttribute(a, n)); f('position', this.p, 3); f('normal', this.n, 3); f('color', this.c, 3); f('uvm', this.u, 3); g.setIndex(this.i); return g; }
}
const PROP_VS = COMMON + `
attribute vec3 color,uvm; varying vec3 vP,vN,vC; varying vec3 vU; uniform mat4 uLoose[24]; attribute float loose; varying float vL;
void main(){ mat4 m=loose<0.0?mat4(1.0):uLoose[int(loose+0.5)]; vec4 w=m*modelMatrix*vec4(position,1.0); vN=mat3(m)*mat3(modelMatrix)*normal; vC=color; vU=uvm; vL=loose;
  float cur=uUnder>0.5?1.0:0.35; 
  if(uvm.z>5.5&&uvm.z<6.5){ float k=uvm.y*uvm.y; w.xz+=k*cur*0.42*vec2(sin(uTime*1.3+w.x*0.9+w.z*0.7),cos(uTime*1.1+w.z*1.1)); }
  if(uvm.z>4.5&&uvm.z<5.5){ w.xyz+=vN*sin(uTime*1.5+w.y*0.5+w.z*0.4)*0.16*uvm.y; }
  vP=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`;
const PROP_FS = COMMON + `
varying vec3 vP,vN,vC; varying vec3 vU; varying float vL;
vec3 triN(vec3 p,vec3 n){ vec3 w=pow(abs(n),vec3(4.0)); w/=w.x+w.y+w.z; vec2 a=texture(uWN,p.zy).rg,b=texture(uWN,p.xz).rg,c=texture(uWN,p.xy).rg; return vec3(0.0,a.y,a.x)*w.x+vec3(b.x,0.0,b.y)*w.y+vec3(c.x,c.y,0.0)*w.z; }
vec4 tri(sampler2D t,vec3 p,vec3 n){ vec3 w=pow(abs(n),vec3(4.0)); w/=w.x+w.y+w.z; return texture(t,p.zy)*w.x+texture(t,p.xz)*w.y+texture(t,p.xy)*w.z; }
void main(){
  float m=floor(vU.z+0.5); float fw=1.0; vec3 N=normalize(vN),V=uCam-vP; float dist=length(V); V/=dist; if(!gl_FrontFacing&&(m==5.0||m==6.0)) N=-N;
  vec3 tp=vL<0.0?vP:vec3(vU.x,vU.y*0.7,vU.x*0.3+vL*3.0); vec3 alb=vC; float rough=0.75,wet=0.55,ao=1.0,h; vec3 g=vec3(0.0),gw=vec3(0.0);
  float fd=exp(-dist*0.02); vec4 a=tri(uNoise,tp*0.23,N),b=tri(uNoise,tp*0.95+0.3,N);
  if(m==1.0||m==7.0){ // wood and rope: grain along u
    vec2 wu=vec2(vU.y*0.30+a.r*0.03+floor(vU.x*0.31)*0.13,vU.x*0.09); vec4 w=texture(uStreak,wu),w2=texture(uStreak,wu*vec2(2.3,3.0)+0.4); float dw=(texture(uStreak,wu+vec2(0.004,0.0)).b-w.b)+0.5*(texture(uStreak,wu*vec2(2.3,3.0)+vec2(0.406,0.4)).r-w2.r);
    h=w.b*0.6+w2.r*0.5; alb*=0.55+0.95*h*w2.g*1.6; float gap=smoothstep(0.66,0.84,w.b); alb*=1.0-0.55*gap; alb=mix(alb,vec3(0.055,0.105,0.055),smoothstep(0.50,0.70,a.r+0.2*N.y)*0.75); alb=mix(alb,vec3(0.36,0.37,0.30),smoothstep(0.80,0.92,tri(uFoam,tp*0.22,N).g)*smoothstep(0.52,0.62,b.g)*0.7);
    vec3 tg=normalize(cross(N,vec3(0.13,0.2,0.97))); gw=tg*dw*1.7+triN(tp*0.35,N)*0.12; rough=0.6; wet=0.35;
  } else if(m==5.0){ // torn cloth
    vec2 q=vU.xy; float tr=texture(uNoise,q*vec2(0.11,0.13)+vC.b).r*0.75+texture(uNoise,q*0.55).g*0.35; float ed=min(min(q.x,5.0-q.x),min(q.y+0.3,4.0-q.y))*0.30; if(tr+ed*0.55<0.535+0.16*smoothstep(0.8,4.0,q.y)) discard; 
    float wv=texture(uStreak,q.yx*vec2(0.55,0.10)).r; alb*=0.25+1.1*wv; alb*=0.35+1.1*a.g*a.g*2.0; float th=smoothstep(0.52,0.75,tr+ed); alb*=0.75+0.25*th; h=wv*0.5; g=vec3(dFdx(h),dFdy(h),0.0)*0.6; rough=0.85; wet=0.2;
  } else if(m==0.0){ // stone with weed and barnacles
    vec4 bc=tri(uFoam,tp*0.30,N); float bar=smoothstep(0.55,0.85,bc.g)*smoothstep(0.47,0.60,a.g); h=a.r*0.8+a.b*0.5+b.b*0.4;
    alb*=0.45+1.25*b.r*(0.5+a.b*0.6); alb=mix(alb,mix(vec3(0.07,0.13,0.035),vec3(0.21,0.27,0.07),b.g),smoothstep(0.42,0.62,a.r+0.24*N.y)*0.85); alb=mix(alb,vec3(0.36,0.36,0.30),bar*0.55);
    g=vec3(dFdx(h),dFdy(h),0.0)*0.0; gw=triN(tp*0.16,N)*0.40+triN(tp*0.52+0.2,N)*0.40+triN(tp*1.7+0.7,N)*0.38; vec4 b2=tri(uNoise,tp*2.7,N); alb*=0.35+1.3*b2.r; alb*=0.6+0.8*tri(uNoise,tp*7.0,N).g; alb=mix(alb,vec3(0.015,0.02,0.012),smoothstep(0.42,0.28,b2.b*0.6+a.b*0.4)*0.6); ao=0.45+0.8*smoothstep(0.25,0.6,a.b*0.5+b.b*0.5); wet=0.0; rough=0.75;
  } else if(m==2.0){ h=a.b*0.4+b.r*0.4; alb*=0.7+0.5*b.r; alb=mix(alb,vec3(0.16,0.19,0.10),smoothstep(0.50,0.66,a.r)*0.7); gw=triN(tp*0.30,N)*0.4; }
  else if(m==3.0){ h=b.r+a.b*0.4; alb=mix(vec3(0.055,0.050,0.040),vec3(0.17,0.085,0.035),smoothstep(0.45,0.62,b.g)); gw=triN(tp*0.9,N)*0.5; rough=0.5; wet=0.6; }
  else { h=b.g; alb*=0.7+0.6*b.r; alb*=0.45+0.65*clamp(vU.y,0.0,1.0); gw=triN(tp*1.1,N)*0.35; wet=0.35; }
  // height -> normal through screen derivatives
  vec3 dx=dFdx(vP),dy=dFdy(vP); vec3 c1=cross(dy,N),c2=cross(N,dx); float det=dot(dx,c1); vec3 sg=sign(det)*(g.x*c1+g.y*c2)*0.16*fd; vec3 Nb=normalize(abs(det)*N-sg); gw-=N*dot(gw,N); Nb=normalize(Nb-gw*(0.35+0.65*fd));
  float bed=vP.y-bedH(vP.x,vP.z); ao*=0.35+0.65*smoothstep(-0.1,1.6,bed+0.6*max(N.y,0.0)); wet=max(wet,smoothstep(1.0,0.0,bed));
  if(uUnder>0.5) alb*=0.55; vec3 c=shade(vP,Nb,V,alb,rough,wet,ao);
  if(m==5.0||m==6.0||m==4.0){ vec3 sL=min(envCol(vP,uSun,5.0),vec3(1.4,1.25,1.0)); c+=alb*sL*max(-dot(N,uSun),0.0)*0.55; }
  c=airFog(c,vP); gl_FragColor=vec4(c,1.0);
}`;
const WOOD = [.25, .175, .10], WOOD2 = [.17, .125, .075], STONE = [.30, .285, .20], CLOTH = () => [.52, .40, .235 + rnd(.05)];
const L = (a, b, n) => Array.from({ length: n + 1 }, (_, i) => a.clone().lerp(b, i / n));
const sag = (a, b, s, n = 10) => L(a, b, n).map((p, i) => { p.y -= s * 4 * (i / n) * (1 - i / n); return p; });

function ship(B, M) {
  const S = 13.5, sheer = t => 5.4 + 1.7 * t * t + (t < -.45 ? 2.1 * Math.min((-.45 - t) * 8, 1) : 0) + (t > .55 ? .9 * Math.min((t - .55) * 8, 1) : 0), keel = t => t > .72 ? 5.2 * ((t - .72) / .28) ** 2 : t < -.8 ? 1.6 * ((-.8 - t) / .2) ** 2 : 0;
  const beam = t => 4.1 * (t > 0 ? Math.pow(Math.max(1 - Math.pow(t, 2.6), 0), .62) : Math.pow(1 - .55 * Math.pow(-t, 4), 1));
  const hull = (t, v, sd, off = 0) => { const k = keel(t), y = k + (sheer(t) - k) * Math.pow(v, 1.15), f = Math.pow(Math.sin(Math.min(v * 1.25 + .02, 1) * Math.PI / 2), .62) * (1 - .10 * Math.max(v - .7, 0) / .3); return [t * S + (t > .5 ? (v - .4) * 1.6 * (t - .5) * 2 : 0), y, sd * (beam(t) * f + off)]; };
  const hole = (t, v, sd) => fbm3(t * 5.2 + sd * 9, v * 3.1, 4.7, 3) + .10 * Math.sin(t * 7 + sd);
  for (const sd of [-1, 1]) for (let j = 0; j < 17; j++) { let t = -1 + rnd(.06); while (t < .985) { const e = Math.min(t + rnd(.16, .34), .99), v0 = .03 + j / 17 * .97, v1 = v0 + .055, h = hole((t + e) / 2, v0, sd); if (h < .17 && Math.random() > .05) { const o = rnd(-.05, .07), wr = rnd(-.1, .1) * (h > .05 ? 2 : .4), c = WOOD.map(x => x * rnd(.6, 1.2)), t0 = t, t1 = e - .006;
    B.grid(6, 4, (a, b) => { const T0 = t0 + (t1 - t0) * a, q = [[v0, 0], [v0, .11], [v1, .11], [v1, 0], [v0, 0]][Math.round(b * 4)]; return hull(T0, q[0], sd, q[1] + o + wr * a * a * .6); }, c, MAT.wood, [(t1 - t0) * S, .9], M, sd < 0); } t = e; } }
  // heavy rails
  for (const sd of [-1, 1]) for (const [v, r] of [[.62, .13], [.83, .14], [1.01, .15]]) B.tube(Array.from({ length: 41 }, (_, i) => V3(...hull(-1 + i / 40 * 1.99, v, sd, .1)).applyMatrix4(M)), r, WOOD2, MAT.wood, 6, 27);
  // ribs
  for (const sd of [-1, 1]) for (let i = 0; i <= 24; i++) { const t = -.97 + i / 24 * 1.9; B.tube(Array.from({ length: 13 }, (_, k) => V3(...hull(t, .02 + k / 12 * (1.02 + (hh(i, sd, 3) > .5 ? .1 : 0)), sd, -.22)).applyMatrix4(M)), .14, WOOD2, MAT.wood, 5, 6); }
  // stern board, windows, stem, bowsprit
  B.grid(8, 8, (u, v) => { const z = (u - .5) * 2, w = .3 + v * .72; const q = hull(-1, Math.min(w, 1), 1); return [q[0] - .3 * v, q[1], q[2] * z]; }, WOOD, MAT.wood, [6, 6], M);
  B.tube([V3(-13, .1, 0), V3(-6, -.15, 0), V3(3, -.15, 0), V3(9.7, 0, 0), V3(12, 1.5, 0), V3(13.6, 4, 0), V3(14.6, 7.2, 0)].map(p => p.applyMatrix4(M)), .28, WOOD2, MAT.wood, 7, 30);
  B.tube(L(V3(12, 6.6, 0), V3(20.5, 10.4, .3), 6).map(p => p.applyMatrix4(M)), u => .26 - .14 * u, WOOD2, MAT.wood, 7, 9);
  for (let r = 0; r < 2; r++) for (let k = -2; k <= 2; k++) { const y = 4.4 + r * 2.1, z = k * 1.25; for (const [a, b, c, d] of [[0, .62, 1.0, .12], [0, -.62, 1.0, .12], [-.44, 0, .12, 1.3], [.44, 0, .12, 1.3], [0, 0, .06, 1.2]]) { const m = B.M.clone(); B.M = M.clone().multiply(new T.Matrix4().makeTranslation(-13.95 - r * .12, y + b, z + a)); B.box(.16, d, c, WOOD2, MAT.wood, .01, 2); B.M = m; } const m = B.M.clone(); B.M = M.clone().multiply(new T.Matrix4().makeTranslation(-13.86 - r * .12, y, z)); B.box(.05, 1.2, .85, [.012, .02, .025], MAT.coral, 0, 1); B.M = m; }
  for (const y of [3.2, 5.45, 7.6]) B.tube(L(V3(-13.95, y, -3.7), V3(-13.95, y, 3.7), 6).map(p => p.applyMatrix4(M)), .14, WOOD2, MAT.wood, 6, 7);
  // deck
  for (let i = 0; i < 62; i++) { const t = -.98 + i / 62 * 1.82; if (hole(t * 1.7 + 3, .3, 0) > .13) continue; const y = sheer(t) - (t < -.45 ? .9 : 1.25), b = beam(t) * .93; B.grid(3, 1, (u, v) => [t * S + v * .40, y + rnd(-.03, .03), (u - .5) * 2 * b], WOOD.map(x => x * rnd(.6, 1.1)), MAT.wood, [8, .5], M, true); }
  // masts, yards, sails, shrouds
  const P = (x, y, z) => V3(x, y, z).applyMatrix4(M), masts = [[-7.2, 14.5, -.03, .02], [.8, 19, .05, -.03], [8.4, 15.5, .10, .05]];
  const cloth = (a, b, c, d, bul) => { const k = CLOTH(); B.grid(16, 14, (u, v) => { const p = a.clone().lerp(b, u).lerp(d.clone().lerp(c, u), v), n = Math.sin(u * Math.PI) * Math.sin(Math.min(v * 1.2, 1) * Math.PI * .8) * bul + .25 * noise3(u * 5, v * 4, bul * 3) * v; return [p.x, p.y, p.z + n]; }, k, MAT.cloth, [5, 4], new T.Matrix4()); };
  masts.forEach(([x, h, lx, lz], i) => {
    const top = f => P(x + lx * h * f, 3 + (h - 3) * f, lz * h * f); B.tube(L(P(x, .4, 0), top(1), 8), u => .36 - .17 * u, WOOD2, MAT.wood, 8, h);
    const yard = (f, w, rz, ry) => { const c = V3(x + lx * h * f, 3 + (h - 3) * f, lz * h * f), d = V3(Math.sin(ry) * w, Math.sin(rz) * w, Math.cos(ry) * w); const a = c.clone().sub(d), b = c.clone().add(d); B.tube(L(a, b, 6).map(p => p.clone().applyMatrix4(M)), u => .17 - .16 * Math.abs(u - .5), WOOD2, MAT.wood, 6, w * 2); return [a, b]; };
    const [a, b] = yard(.80, 3.9, [.16, -.10, .32][i], [.5, .35, .7][i]), [c, d] = yard(.40, 5.0, [-.10, .06, -.05][i], [.45, .3, .6][i]); const m = p => p.clone().applyMatrix4(M);
    cloth(m(a), m(b), m(d), m(c), 1.1); if (i !== 1) cloth(m(c), m(d), m(d.clone().add(V3(.6, -3.6, -1))), m(c.clone().add(V3(.4, -4.2, .8))), .7);
    // shrouds with cross ropes
    for (const sd of [-1, 1]) { const tp = V3(x + lx * h * .74, 3 + (h - 3) * .74, lz * h * .74), ft = k => { const t = (x - 1.6 + k * .8) / S; return V3(...hull(t, 1, sd, .15)); }; for (let k = 0; k < 5; k++) B.tube([tp.clone().applyMatrix4(M), ft(k).applyMatrix4(M)], .035, [.13, .11, .07], MAT.rope, 4, 9); for (let r = 1; r < 13; r++) { if (hh(r, i, sd) > .82) continue; const f = r / 15, q0 = ft(0).lerp(tp, f), q1 = ft(4).lerp(tp, f); B.tube(sag(q0, q1, .06, 4).map(p => p.applyMatrix4(M)), .02, [.13, .11, .07], MAT.rope, 3, 3); } }
  });
  const tp = i => P(masts[i][0] + masts[i][2] * masts[i][1], masts[i][1] - .4, masts[i][3] * masts[i][1]);
  for (const [a, b, s] of [[tp(0), tp(1), 1.3], [tp(1), tp(2), 1.6], [tp(2), P(20, 10.2, .3), .5], [tp(1), P(12, 6.5, 0), .7], [tp(0), P(-14, 9, 0), .4], [tp(2), P(9, 4, 6), 1]]) B.tube(sag(a, b, s, 12), .035, [.13, .11, .07], MAT.rope, 4, 12);
  // jib: large torn triangle sail that hangs off the bowsprit
  { const a = tp(2), b = P(19.5, 9.9, .3), c = P(10.4, 5.2, -4.2), k = CLOTH(); B.grid(18, 16, (u, v) => { const p = a.clone().lerp(b, u * 1).lerp(c.clone().lerp(b, u), v); return [p.x + .8 * Math.sin(u * 3 + v * 2) * v, p.y - .9 * Math.sin(u * 3.1) * v, p.z + .5 * noise3(u * 4, v * 4, 2)]; }, k, MAT.cloth, [5, 4], new T.Matrix4()); }
  // loose rope ends and weed on the hull
  for (let i = 0; i < 46; i++) { const sd = i % 2 ? 1 : -1, t = rnd(-.95, .8), q = V3(...hull(t, rnd(.6, 1), sd, .22)).applyMatrix4(M), l = rnd(.8, 3.2); B.tube(L(q, q.clone().add(V3(rnd(-.3, .3), -l, rnd(-.3, .3))), 4), u => .05 * (1 - u * .6), [.07, .14, .06], MAT.plant, 4, 1); }
}
function coralFan(B, x, y, z, s, col) { const rec = (p, d, l, r, n) => { const e = p.clone().addScaledVector(d, l), m = p.clone().lerp(e, .5).add(V3(rnd(-.1, .1), 0, rnd(-.1, .1)).multiplyScalar(l)); B.tube([p, m, e], u => r * (1 - .35 * u), (u) => col.map(c => c * (1.25 - n * .14)), MAT.coral, 5, 1); if (n > 0) for (let k = 0; k < (n > 3 ? 3 : 2); k++) rec(e, d.clone().applyAxisAngle(V3(0, 0, 1).applyAxisAngle(V3(0, 1, 0), s * 7), rnd(-.75, .75)).applyAxisAngle(V3(1, 0, 0), rnd(-.35, .35)).normalize(), l * rnd(.62, .85), r * .66, n - 1); }; for (let k = 0; k < 3; k++) rec(V3(x, y, z), V3(rnd(-.6, .6), 1, rnd(-.4, .4)).normalize(), s * .34, s * .055, 5); }
function tubes(B, x, y, z, s, col) { for (let i = 0; i < 9; i++) { const a = rnd(6.28), l = s * rnd(.5, 1.1), d = V3(Math.cos(a) * .35, 1, Math.sin(a) * .35).normalize(), p = V3(x + Math.cos(a) * s * .22 * rnd(1), y - .05, z + Math.sin(a) * s * .22 * rnd(1)); const r = s * rnd(.09, .14); B.tube([0, .3, .6, .9, 1, 1, .7].map((f, k) => p.clone().addScaledVector(d, l * f)), u => r * [.7, .8, 1, 1.15, 1.12, .78, .7][Math.round(u * 6)], u => col.map(c => c * (.35 + .8 * u)), MAT.coral, 9, 1); } }
function anemone(B, x, y, z, s, col) { B.at(x, y, z).blob(s * .4, s * .22, s * .4, .1, 2, col.map(c => c * .4), MAT.coral, 12, 8); for (let i = 0; i < 46; i++) { const a = i * 2.4, r = Math.sqrt(i / 46), d = V3(Math.cos(a) * r * 1.2, 1.1 - r * .7, Math.sin(a) * r * 1.2).normalize(), p = V3(x + Math.cos(a) * r * s * .34, y + s * .14, z + Math.sin(a) * r * s * .34); B.tube([0, .33, .66, 1].map(f => { const q = p.clone().addScaledVector(d, s * .6 * f); q.y -= f * f * r * s * .18; return q; }), u => s * .032 * (1 - .6 * u), u => col.map(c => c * (.5 + .9 * u)), MAT.plant, 4, 1); } }
function kelp(B, x, y, z, s) { for (let i = 0; i < 9; i++) { const a = rnd(6.28), l = s * rnd(.6, 1.2), w = .05 * s; const c = [.09 + rnd(.05), .19 + rnd(.07), .06]; B.grid(7, 1, (v, u) => [x + Math.cos(a) * (.1 * s + v * v * l * .35) + (u - .5) * w * 2 * (1 - v * .8), y + v * l * (1 - .25 * v), z + Math.sin(a) * (.1 * s + v * v * l * .35) + (u - .5) * w], (v) => c.map(k => k * (.5 + v)), MAT.plant, [1, 1], new T.Matrix4()); const n = B.u.length / 3; for (let k = 0; k < 16; k++) { B.u[(n - 16 + k) * 3 + 1] = Math.floor(k / 2) / 7; } } }
function chain(B, pts, s) { const C = new T.CatmullRomCurve3(pts), n = Math.floor(C.getLength() / (s * 1.35)); for (let i = 0; i < n; i++) { const p = C.getPointAt((i + .5) / n), d = C.getTangentAt((i + .5) / n), q = new T.Quaternion().setFromUnitVectors(V3(1, 0, 0), d).multiply(new T.Quaternion().setFromAxisAngle(V3(1, 0, 0), i % 2 ? .35 : 1.75)), M = new T.Matrix4().compose(p, q, V3(1, 1, 1)); B.grid(16, 7, (u, v) => { const a = u * Math.PI * 2, b = v * Math.PI * 2, r = s * .17, cx = Math.cos(a), sx = Math.sin(a), R = s * .42 + r * Math.cos(b); return [cx * R + Math.sign(cx) * s * .30 * Math.min(1, Math.abs(cx) * 3), sx * R, r * Math.sin(b)]; }, [.1, .08, .06], MAT.metal, [4, 1], M, true); } }

export function makeProps(U, scene, bed) {
  const B = new Builder(), g = (x, z) => bed(x, z), S2 = (k = 1) => STONE.map(c => c * k * rnd(.8, 1.15));
  const M = new T.Matrix4().compose(V3(8.4, -.7, -30), new T.Quaternion().setFromEuler(new T.Euler(-.10, Math.PI / 2 + .09, .035, 'YXZ')), V3(1, 1, 1)); ship(B, M);
  // ruined columns: stacked worn blocks
  const col = (x, z, w, hs, ry = 0) => { let y = g(x, z) - .25; for (const h of hs) { B.at(x + rnd(-.08, .08), y + h / 2, z + rnd(-.08, .08), rnd(-.03, .03), ry + rnd(-.14, .14), rnd(-.03, .03)).blob(w * rnd(.95, 1.05), h / 2 * 1.03, w * rnd(.95, 1.05), .17, .9, S2(), MAT.stone, 60, 40, 7); y += h * .97; } return y; };
  col(-8.4, -15.3, 1.35, [1.6, 1.5, 1.45, 1.35], .3); col(-5.55, -14.6, .62, [1.55], .5); B.at(-6.6, g(-6.6, -11.8) + .35, -11.8, .06, .55, 1.5).blob(.62, 2.6, .62, .16, .9, S2(), MAT.stone, 48, 48, 7);
  col(-11, -48, 1.2, [1.4, 1.4, 1.3], 0); col(-9, -60, 1.1, [1.3, 1.2], 1); col(9, -64, 1.2, [1.4, 1.4, 1.4, 1.2, 1.2], .3); col(11, 12, 1.2, [1.5, 1.4, 1.3], .3); col(-13, 14, 1.1, [1.4, 1.4], .6); B.at(-6, .5, -55, 1.55, .5, 0).blob(1, 2.6, 1, .16, .9, S2(), MAT.stone, 48, 40, 7);
  // tall gate for the underwater view
  B.at(-67.2, 4.6, -30.5, 0, .4, -.13).blob(1.0, 5.4, .9, .16, .8, S2(.9), MAT.stone, 60, 70, 8); B.at(-69.6, 13.9, -31.4, .10, .35, -.20).blob(3.1, 1.1, 1.2, .30, .55, S2(.9), MAT.stone, 70, 40, 5); col(-73, -29, 1.1, [2.6, 2.6, 2.6, 2.6, 1.7], .1); col(-82, -56, 1.1, [2.5, 2.4, 1.4], .7);
  // boulders
  const bo = (x, z, r, c = [.33, .34, .20]) => B.at(x, g(x, z) + r * .45, z, rnd(3), rnd(6), 0).blob(r, r * .82, r * .92, .20, .9 / r, c.map(k => k * rnd(.8, 1.1)), MAT.stone, 40, 26);
  for (let i = 0; i < 70; i++) { const a = rnd(6.28), d = 8 + 130 * Math.random() ** 1.2, x = Math.cos(a) * d, z = -30 + Math.sin(a) * d; if (Math.abs(x - 8.4) < 6 && Math.abs(z + 30) < 17 || Math.abs(x) < 4) continue; bo(x, z, rnd(.3, 1.5)); }
  bo(-1.2, -33.4, .5); bo(1.4, -36, .8); bo(-3.5, -29, .35);
  // group of the whale view (camera near x=-6, z=2, looks along +x)
  bo(2.1, 3.6, .92, [.42, .52, .20]); chain(B, [[1.5, 2.2, .5], [.7, 3.0, .12], [.35, 4.0, .1], [.7, 5.0, .12], [1.7, 5.9, .12], [3.2, 6.7, .2], [5.0, 7.3, .6]].map(([x, z, h]) => V3(x, g(x, z) + h, z)), .36);
  B.at(4.2, g(4.2, .3) + .45, .3, 0, 1.2, Math.PI / 2).blob(.5, .85, .5, .10, 1.2, [.34, .40, .22], MAT.stone, 36, 26, 5); B.at(4.6, g(4.6, .4) + .2, -5.4, 0, .4, 0).blob(.6, .45, .5, .1, 1.2, S2(), MAT.stone, 30, 20, 6);
  B.tube(L(V3(5.2, -.2, -2.6), V3(5.9, 3.9, -2.2), 5), u => .24 - .10 * u, WOOD2, MAT.wood, 7, 4); B.tube(L(V3(6.0, .2, 8.6), V3(8.2, 2.2, 5.4), 5), .17, WOOD2, MAT.wood, 7, 4);
  // chain and debris at the ship
  chain(B, [[1.6, -19], [2.7, -22], [1.6, -25.5], [2.6, -29], [1.4, -33], [2, -38]].map(([x, z]) => V3(x, g(x, z) + .16, z)), .46); chain(B, [[2.4, -14.8], [3.5, -15.0], [5, -15.4], [7.5, -14.8], [9.5, -15.4]].map(([x, z]) => V3(x, g(x, z) + .16, z)), .42);
  for (let i = 0; i < 90; i++) { const x = rnd(-3, 15), z = rnd(-50, -8); if (i < 70 && x > 4.2 && x < 13 && z < -17 && z > -44) continue; if (x < 1.5 && Math.random() < .75) continue; B.at(x, g(x, z) + rnd(.03, .35), z, rnd(-.12, .12), rnd(6), rnd(-.22, .22)).box(rnd(1, 4.2), .09, rnd(.18, .42), WOOD.map(c => c * rnd(.35, .9)), MAT.wood, .04, 4); }
  for (const [x, z, s] of [[2.8, -20.5, .8], [3.4, -26, .95], [2.4, -31, .7], [3.0, -16.4, .75], [12, 5, .8], [1.8, -40, .9]]) { B.at(x, g(x, z) + s * .42, z, rnd(-.1, .1), rnd(6), rnd(-.1, .1)); const m = B.M.clone(); B.box(s, s, s, WOOD.map(c => c * .6), MAT.wood, .02, 3); for (const q of [-.42, .42]) { B.M = m.clone().multiply(new T.Matrix4().makeTranslation(0, q * s, 0)); B.box(s * 1.07, s * .14, s * 1.07, WOOD2, MAT.wood, .01, 2); } }
  // broken beams, front right in the tornado view
  for (let i = 0; i < 7; i++) B.tube(L(V3(2.6 + rnd(1), .15 + i * .1, -11.4 - rnd(1.2)), V3(6.6 + rnd(1.5), .3 + i * .10, -11.8 - rnd(1.8)), 4), .13, WOOD2.map(c => c * .6), MAT.wood, 6, 5);
  // whale skeleton that makes an arch over the path
  { const zc = -84, bone = [.55, .52, .40], sp = []; for (let i = 0; i <= 16; i++) sp.push(V3(-6 + 12 * (i / 16) * .5 + 1.5 * Math.sin(i * .25), 6.6 + 1.4 * Math.sin(i / 16 * 3), zc - 11 + i * 1.7)); B.tube(sp, (u, a) => .34 + .10 * Math.cos(u * 16 * 6.283), bone, MAT.bone, 8, 16);
    for (let i = 1; i < 15; i++) for (const sd of [-1, 1]) { if (hh(i, sd, 9) > .88) continue; const c = sp[i], w = 5.6 * Math.sin((i + 2) / 18 * Math.PI), h = c.y + .6, cut = hh(i, 5, sd) > .7 ? .72 : 1; B.tube(Array.from({ length: 15 }, (_, k) => { const f = k / 14 * cut, a = f * 2.35; return V3(c.x + sd * w * Math.sin(a) * 1.1, c.y + .1 - h * (1 - Math.cos(a)) * .60, c.z + f * 1.1); }), u => (.25 - .13 * u) * (1 + .1 * Math.sin(u * 20)), bone, MAT.bone, 7, 6); }
    B.at(-1, 1.4, zc + 20, .1, .5, .1).blob(1.6, 1.0, 3.4, .22, .6, bone, MAT.bone, 36, 26); for (const s of [-1, 1]) B.tube([V3(-1 + s * 1.6, .7, zc + 18), V3(-1 + s * 2.3, .6, zc + 22), V3(-.8 + s * 1.5, .7, zc + 26), V3(0, .9, zc + 28)], u => .30 - .14 * u, bone, MAT.bone, 7, 8); }
  // coral, sponge, anemone, weed
  const Y = [.85, .50, .03], R = [.55, .07, .06], P = [.62, .16, .30], O = [.80, .26, .05];
  tubes(B, 4.4, g(4.4, -17.6), -17.6, 1.15, Y); tubes(B, 3.0, g(3, -28.6), -28.6, 1.0, Y); tubes(B, 3.4, 0, -24, .7, [.55, .50, .08]); coralFan(B, 1.6, 0, -21.2, 1.5, R); coralFan(B, 5.0, 0, -12.8, .9, [.62, .42, .05]);
  coralFan(B, 4.6, 0, -3.8, .8, R); anemone(B, 4.9, .05, -4.8, .8, P); anemone(B, 3.6, .05, -5.8, .6, O); tubes(B, 5.6, 0, -6.4, .6, Y);
  for (let i = 0; i < 120; i++) { const a = rnd(6.28), d = 6 + 95 * Math.random(), x = Math.cos(a) * d, z = -30 + Math.sin(a) * d; if (Math.abs(x) < 3.5 && Math.random() < .8) continue; const y = g(x, z), k = Math.random(), s = rnd(.4, 1.3); k < .22 ? coralFan(B, x, y, z, s, [R, P, O, [.5, .42, .08]][i % 4]) : k < .42 ? tubes(B, x, y, z, s * .8, [Y, O, [.4, .2, .5]][i % 3]) : k < .62 ? anemone(B, x, y, z, s * .8, [P, O, [.25, .55, .35]][i % 3]) : kelp(B, x, y - .05, z, s * 1.5); }
  // shells and a starfish or crab near the path
  for (let i = 0; i < 26; i++) { const x = rnd(-9, 5), z = rnd(-60, 10), c = [[.55, .22, .10], [.5, .45, .35], [.45, .12, .12]][i % 3]; for (let k = 0; k < 5; k++) { const a = k * 1.2566 + i; B.tube([0, .5, 1].map(f => V3(x + Math.cos(a) * f * .16, g(x, z) + .04 - f * .02, z + Math.sin(a) * f * .16)), u => .035 * (1.1 - u), c, MAT.coral, 5, 1); } }
  const nStatic = B.p.length / 3;
  // loose things that the tornado and the splash can move: 24 rigid parts, geometry around the origin
  const loose = [], L0 = []; for (let i = 0; i < 24; i++) { const b0 = B.p.length / 3; B.M.identity(); const k = i % 4; if (k < 2) B.box(rnd(1.2, 2.8), .09, rnd(.2, .4), WOOD.map(c => c * rnd(.6, 1.1)), MAT.wood, .04, 4); else if (k === 2) B.box(.62, .62, .62, WOOD, MAT.wood, .03, 3); else B.blob(.42, .26, .34, .45, 2.4, S2(.45), MAT.stone, 16, 10); L0.push([b0, B.p.length / 3]); }
  const geo = B.geometry(), la = new Float32Array(B.p.length / 3).fill(-1); L0.forEach(([a, b], i) => la.fill(i, a, b)); geo.setAttribute('loose', new T.BufferAttribute(la, 1));
  const mats = Array.from({ length: 24 }, () => new T.Matrix4());
  const mesh = new T.Mesh(geo, new T.ShaderMaterial({ uniforms: { ...U, uLoose: { value: mats } }, vertexShader: PROP_VS, fragmentShader: PROP_FS, side: T.DoubleSide })); mesh.frustumCulled = false; scene.add(mesh);
  return { mesh, mats, nStatic, tris: B.i.length / 3 };
}
export function bakeShadow(r, U, props) {
  const c = new T.OrthographicCamera(-48, 48, 48, -48, 1, 260); c.position.copy(U.uSun.value).multiplyScalar(130).add(V3(-2, 0, -32)); c.lookAt(-2, 0, -32); c.updateMatrixWorld(); c.updateProjectionMatrix();
  const rt = new T.WebGLRenderTarget(4096, 4096, { depthTexture: new T.DepthTexture(4096, 4096, T.UnsignedIntType) }), s = new T.Scene(), g = props.mesh.geometry.clone(); s.add(new T.Mesh(g, new T.ShaderMaterial({ side: T.DoubleSide, vertexShader: `attribute float loose; attribute vec3 uvm; varying vec3 vU; void main(){ vU=uvm; gl_Position=loose<0.0?projectionMatrix*viewMatrix*vec4(position,1.0):vec4(2.0,2.0,2.0,1.0); }`, fragmentShader: `varying vec3 vU; void main(){ gl_FragColor=vec4(1.0); }` })));
  s.children[0].frustumCulled = false; r.setRenderTarget(rt); r.clear(); r.render(s, c); r.setRenderTarget(null); g.dispose();
  U.uShadow.value = rt.depthTexture; U.uShadowM.value.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse);
}
