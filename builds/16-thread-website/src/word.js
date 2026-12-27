// footer: the name is wound from thread. Threads follow the letter outline at equal distances; the pointer heats a grid and the threads leave the letter there.
import { ctx, COL } from './gl.js';
function contours(text, W, H, font, fs, step) {
  const c = document.createElement('canvas'); c.width = W; c.height = H; const x = c.getContext('2d', { willReadFrequently: true }); x.font = `700 ${fs}px ${font}`; x.letterSpacing = `${-fs * .035}px`; x.textAlign = 'center'; x.fillText(text, W / 2 - fs * .017, H * .5 + fs * .345);
  const A = x.getImageData(0, 0, W, H).data, I = 1e9, f = new Float64Array(W * H), z = new Float64Array(Math.max(W, H) + 1), v = new Int32Array(Math.max(W, H)), tmp = new Float64Array(Math.max(W, H));
  for (let i = 0; i < W * H; i++) f[i] = A[i * 4 + 3] > 127 ? I : 0; // squared distance to the outside
  const dt = (o, n, s) => { let k = 0; v[0] = 0; z[0] = -I * 9; z[1] = I * 9; const g = i => f[o + i * s]; for (let q = 1; q < n; q++) { let r; do { const p = v[k]; r = (g(q) + q * q - g(p) - p * p) / (2 * q - 2 * p); } while (r <= z[k] && --k > -1); k++; v[k] = q; z[k] = r; z[k + 1] = I * 9; } k = 0; for (let q = 0; q < n; q++) { while (z[k + 1] < q) k++; tmp[q] = (q - v[k]) ** 2 + g(v[k]); } for (let q = 0; q < n; q++) f[o + q * s] = tmp[q]; };
  for (let i = 0; i < W; i++) dt(i, H, W); for (let j = 0; j < H; j++) dt(j * W, W, 1); for (let i = 0; i < W * H; i++) f[i] = Math.sqrt(f[i]);
  const out = [];
  for (let lv = 0; lv < 12; lv++) {
    const T = step * (lv + .5), E = new Map(), key = (i, j, d) => (j * W + i) * 2 + d, S = [], pt = k => { const d = k % 2, m = (k - d) / 2, i = m % W, j = (m - i) / W, a = f[m], b = f[m + (d ? W : 1)], t = (T - a) / (b - a || 1); return d ? [i, j + t] : [i + t, j]; };
    for (let j = 0; j < H - 1; j++) for (let i = 0; i < W - 1; i++) { const m = j * W + i, q = (f[m] > T) | (f[m + 1] > T) << 1 | (f[m + W + 1] > T) << 2 | (f[m + W] > T) << 3; if (!q || q === 15) continue; const t = key(i, j, 0), r = key(i + 1, j, 1), b = key(i, j + 1, 0), l = key(i, j, 1); const g = { 1: [[l, t]], 2: [[t, r]], 3: [[l, r]], 4: [[r, b]], 5: [[l, t], [r, b]], 6: [[t, b]], 7: [[l, b]], 8: [[b, l]], 9: [[b, t]], 10: [[t, r], [b, l]], 11: [[b, r]], 12: [[r, l]], 13: [[r, t]], 14: [[t, l]] }[q]; for (const s of g) S.push(s); }
    for (const [a, b] of S) { (E.get(a) || E.set(a, []).get(a)).push(b); (E.get(b) || E.set(b, []).get(b)).push(a); }
    const seen = new Set(); for (const s of E.keys()) { if (seen.has(s)) continue; let k = s, P = []; while (k !== undefined && !seen.has(k)) { seen.add(k); P.push(pt(k)); k = E.get(k).find(n => !seen.has(n)); } if (P.length > 14) out.push([lv, P]); }
  }
  return out;
}
const VS = `
layout(location=0) in vec4 aP; layout(location=1) in vec4 aT;
uniform vec2 uR; uniform vec4 uM; uniform float uT,uW,uSh; uniform sampler2D uHeat; out float vF,vS,vH; flat out float vI; 
vec2 go(vec2 p,float s,float id){ vec2 uv=p/uR; float h=texture(uHeat,uv).r; h=h*h*(3.-2.*h); 
  vec2 a=vec2(sin(s*.021+id*1.9+uT*.6)+.6*sin(s*.047-id*2.7-uT*.4),cos(s*.018+id*2.3-uT*.5)+.6*sin(s*.043+id*1.3+uT*.7)); 
  p+=a*h*uM.w*(.45+.75*fract(id*.618)); p.y+=h*uM.w*.35; p.y+=sin(p.x*.006+uT*.6)*2.; return p; }
void main(){ vec2 p=aP.xy*uM.z+uM.xy, t=aT.xy; float s=aP.z*uM.z, id=aP.w; vec2 a=go(p-t*1.5,s-1.5,id), b=go(p+t*1.5,s+1.5,id), T=normalize(b-a+1e-4), n=vec2(-T.y,T.x); vec2 q=(a+b)*.5;
  vH=texture(uHeat,p/uR).r; q+=n*aT.z*uW*(uSh>.5?1.7:1.); if(uSh>.5) q+=vec2(3.,6.)*(1.+vH*2.); vF=aT.z; vS=s; vI=id; 
  gl_Position=vec4(q.x/uR.x*2.-1.,1.-q.y/uR.y*2.,(uSh>.5?.95:.5+.4*sin(s*.02+id*2.)*vH),1); }`;
const FS = `
in float vF,vS,vH; flat in float vI; uniform float uSh,uW; uniform vec3 uC[6]; out vec4 o;
void main(){ if(uSh>.5){ o=vec4(0.,.05,.03,.5*(1.-vF*vF)); return; }
  float lv=floor(vI/40.); vec3 c=uC[int(mod(lv,6.))]; c*=.88+.24*h1(vI); float h=sqrt(max(0.,1.-vF*vF)), k=vS/(uW*2.6)-vF*.42, ply=abs(fract(k)-.5)*2.; 
  float s=mix(.42,1.,smoothstep(0.,.5,ply))*(.34+.78*h)*(1.-.24*vF); c=c*s*1.12+pow(h,5.)*smoothstep(.4,1.,ply)*.22; o=vec4(c,1); }`;
export default function word(canvas, text, font) {
  const G = ctx(canvas); if (!G) return null; const { gl } = G, P = G.prog(VS, FS), GW = 48, GH = 24, heat = new Float32Array(GW * GH), px = new Uint8Array(GW * GH);
  const tw = 900, th = 330, v = [], ix = []; let n = 0;
  contours(text, tw, th, font, 318, 7.8).forEach(([lv, Q], li) => {
    const m = Q.length; for (let r = 0; r < 5; r++) Q = Q.map((p, i) => { const a = Q[(i + m - 1) % m], b = Q[(i + 1) % m]; return [(a[0] + b[0] + 2 * p[0]) / 4, (a[1] + b[1] + 2 * p[1]) / 4]; });
    let s = 0; const id = lv * 40 + li % 40; for (let i = 0; i <= m; i++) { const p = Q[i % m], a = Q[(i + m - 1) % m], b = Q[(i + 1) % m], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; if (i) s += Math.hypot(p[0] - a[0], p[1] - a[1]); for (const f of [-1, 1]) v.push(p[0], p[1], s, id, (b[0] - a[0]) / l, (b[1] - a[1]) / l, f, 0); if (i) ix.push(n - 2, n - 1, n, n - 1, n + 1, n); n += 2; }
  });
  const vao = G.vao(new Float32Array(v), [[0, 4], [1, 4]], new Uint32Array(ix)), tex = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, tex); for (const [a, b] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, a, b);
  const C = new Float32Array(18);['coral', 'amber', 'lime', 'pink', 'blue', 'cream'].forEach((k, i) => C.set(COL[k], i * 3)); let lx = null, ly = 0;
  return {
    G, heat, draw({ w, h, t, ptr, dt, still }) {
      const cool = Math.exp(-dt * .75), sp = ptr.on && lx !== null ? Math.hypot(ptr.x - lx, ptr.y - ly) : 0; lx = ptr.x; ly = ptr.y; const rad = Math.max(70, w * .085);
      let hot = 0; for (let j = 0; j < GH; j++) for (let i = 0; i < GW; i++) { const k = j * GW + i, X = (i + .5) / GW * w - ptr.x, Y = (j + .5) / GH * h - ptr.y; let a = heat[k] * cool; if (sp > 0 && !still) a = Math.min(1, a + Math.exp(-(X * X + Y * Y) / (rad * rad)) * Math.min(.55, sp * .012)); if (a < .002) a = 0; heat[k] = a; px[k] = a * 255; hot = Math.max(hot, a); }
      gl.bindTexture(gl.TEXTURE_2D, tex); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1); gl.texImage2D(gl.TEXTURE_2D, 0, gl.R8, GW, GH, 0, gl.RED, gl.UNSIGNED_BYTE, px);
      const s = Math.min(w * .96 / 780, h * .98 / 300), U = { uR: [w, h], uM: [w / 2 - tw / 2 * s, h / 2 - th / 2 * s, s, Math.max(40, w * .055)], uT: still ? 0 : t, uW: 4.15 * s, uSh: 1, uHeat: 0, uC: C };
      G.begin([.030, .150, .105, 1]); gl.bindVertexArray(vao); gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); gl.disable(gl.DEPTH_TEST); P.use(U); gl.drawElements(gl.TRIANGLES, ix.length, gl.UNSIGNED_INT, 0);
      gl.disable(gl.BLEND); gl.enable(gl.DEPTH_TEST); U.uSh = 0; P.use(U); gl.drawElements(gl.TRIANGLES, ix.length, gl.UNSIGNED_INT, 0); return hot;
    },
  };
}
