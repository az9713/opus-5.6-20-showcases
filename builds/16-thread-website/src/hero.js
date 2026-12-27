// hero: broad ribbons made of parallel threads. Depth test gives over/under; a second pass draws soft shadows on lower ribbons only.
import { ctx, COL } from './gl.js';
const W = 1.6; // design space: 1.6 x 1, y down, scaled to cover the screen
// [points, half width, depth 0 near..1 far, colour start, colour end, accent, threads]
const R = [
  // ground: long, quiet runs from the left edge
  [[[-.2, .02], [.3, .02], [.75, .10], [1.2, -.02], [1.8, .06]], .15, .95, 'coral', 'amber', 'pink', 38],
  [[[-.2, .24], [.25, .24], [.6, .32], [1.0, .24], [1.8, .34]], .13, .93, 'amber', 'lime', 'coral', 34],
  [[[-.2, .46], [.3, .46], [.7, .56], [1.15, .50], [1.8, .60]], .14, .94, 'green', 'leaf', 'lime', 36],
  [[[-.2, .70], [.3, .71], [.7, .80], [1.2, .74], [1.8, .84]], .14, .92, 'green', 'deep', 'lime', 36],
  [[[-.2, .95], [.4, .97], [.9, 1.03], [1.8, 1.0]], .15, .96, 'deep', 'green', 'leaf', 38],
  // middle: S-curves
  [[[-.2, .13], [.22, .13], [.5, .22], [.78, .42], [1.02, .50], [1.3, .40], [1.8, .46]], .085, .70, 'coral', 'lime', 'amber', 23],
  [[[-.2, .36], [.2, .36], [.46, .40], [.7, .58], [.9, .86], [1.1, 1.2]], .095, .62, 'green', 'coral', 'amber', 26],
  [[[.62, -.2], [.72, .02], [.98, .16], [1.18, .36], [1.24, .62], [1.42, .82], [1.8, .90]], .10, .55, 'leaf', 'deep', 'blue', 27],
  [[[.72, 1.2], [.86, .96], [1.05, .72], [1.30, .62], [1.8, .70]], .085, .48, 'amber', 'lime', 'cream', 23],
  [[[-.2, .60], [.25, .60], [.55, .70], [.84, .98], [.98, 1.25]], .075, .58, 'deep', 'leaf', 'lime', 20],
  // top: bold runs on the right
  [[[.98, -.2], [1.08, .02], [1.22, .22], [1.42, .34], [1.8, .32]], .070, .30, 'amber', 'amber', 'lime', 19],
  [[[1.8, .06], [1.50, .02], [1.32, .14], [1.20, .40], [1.06, .60], [.80, .78], [.62, 1.2]], .062, .22, 'lime', 'amber', 'cream', 17],
  [[[1.36, -.2], [1.42, .02], [1.52, .18], [1.8, .24]], .060, .14, 'pink', 'coral', 'cream', 16],
  [[[1.8, .56], [1.55, .58], [1.38, .74], [1.30, 1.2]], .065, .18, 'leaf', 'green', 'lime', 18],
];
const cr = (p, t) => { // uniform cubic B-spline: no corners
  const n = p.length - 1, i = Math.min(n - 1, Math.floor(t * n)), f = t * n - i, g = k => p[Math.max(0, Math.min(n, k))], a = g(i - 1), b = g(i), c = g(i + 1), d = g(i + 2);
  return [0, 1].map(k => (a[k] * (1 - f) ** 3 + b[k] * (3 * f ** 3 - 6 * f * f + 4) + c[k] * (-3 * f ** 3 + 3 * f * f + 3 * f + 1) + d[k] * f ** 3) / 6);
};
const NS = 150, NU = 8;
const VS = `
layout(location=0) in vec4 aP; layout(location=1) in vec4 aQ; layout(location=2) in vec2 aZ;
uniform vec2 uView, uPtr; uniform float uT, uE, uShadow, uSw; uniform vec2 uOff;
out vec2 vU; out float vS, vSn; flat out int vId; out vec2 vN, vPos; out float vW;
void main(){
  float u=aQ.x, w=aQ.y, s=aQ.z, id=aQ.w; vec2 c=aP.xy, n=aP.zw;
  float sway=.010*sin(s*3.1+uT*.32+id*1.7)+.006*sin(s*6.3-uT*.23+id*2.9);
  w*=1.+.16*sin(s*2.3+id*2.1+uT*.12);
  float ex=uShadow>.5?1.+uSw/w:1.;
  vec2 p=c+n*(sway+u*w*ex);
  vec2 d=p-uPtr; float r=length(d)+1e-4, g=exp(-r*r/.040);
  if(id<13.5){ p+=d/(r+.07)*g*.075*uE; p+=n*g*uE*.007*sin(s*17.-uT*5.+id*2.); }
  if(uShadow>.5) p+=vec2(.007,.013);
  vU=vec2(u*ex,u); vS=s; vSn=aZ.y; vId=int(id+.5); vN=n; vPos=p; vW=w;
  vec2 q=(p-uOff)*uView; gl_Position=vec4(q.x*2.-1.,1.-q.y*2.,(aZ.x+(uShadow>.5?.0015:0.))*2.-1.,1.);
}`;
const FS = `
in vec2 vU; in float vS, vSn; flat in int vId; in vec2 vN, vPos; in float vW; out vec4 o;
uniform vec3 uA[16], uB[16], uC[16]; uniform float uK[16]; uniform float uT, uShadow; uniform vec4 uDark; uniform vec2 uPtr; uniform float uE, uSw;
void main(){
  if(uShadow>.5){ float a=1.-smoothstep(0.,1.,max((abs(vU.x)-1.)*vW/uSw,0.)); o=vec4(mix(vec3(1),vec3(.16,.26,.20),a*a*.66),1); return; }
  float N=uK[vId], fid=float(vId);
  float x=(vU.x*.5+.5)*N; x+=.32*sin(vS*4.+x*.55+fid)+.16*sin(vS*9.+x*1.3); 
  float id=floor(x), f=(x-id)*2.-1., px=fwidth(x), det=1.-smoothstep(.35,.9,px);
  float r1=h2(vec2(id,fid*3.1+1.)), r2=h2(vec2(id+7.,fid*1.7)), r3=h2(vec2(id+31.,fid));
  float along=vn(vec2(vS*3.+r2*20.,id*.37+fid*5.));
  vec3 c=mix(uA[vId],uB[vId],smoothstep(.12,.88,vSn+(r1-.5)*.26+(along-.5)*.45));
  c=mix(c,uC[vId],smoothstep(.66,.74,vn(vec2(id*.31+fid*9.,vS*.8)))*.80*step(.25,r2)); c*=.93+.26*r3*r3+.16*(along-.5);
  float h=sqrt(max(0.,1.-f*f)); vec2 n2=normalize(vN), T=vec2(-n2.y,n2.x), L=normalize(vec2(-.55,-.83));
  float side=dot(n2,L), dif=.62+.40*h+.34*f*side;
  // satin sheen moves along the curve as the direction of the thread changes
  float q=dot(T,normalize(vec2(.80,.60))), sh=pow(max(0.,1.-abs(q-.35*sin(vS*1.7+fid*2.+uT*.1))),3.);
  float tw=sin((vS*78.+f*.75+r1*9.)*2.*PI), fine=1.-smoothstep(.25,.7,fwidth(vS)*78.);
  dif*=1.+.10*tw*fine*h; float groove=mix(1.,smoothstep(1.03,.66,abs(f)),.66*det);
  dif=mix(.80,dif,det); vec3 gc=c*c*.62; c=mix(gc,c*dif,groove); 
  c+=(c*.8+.12)*sh*h*h*h*.62*mix(.4,1.,det);
  float dome=vU.x; c*=1.-.30*smoothstep(.66,1.,abs(dome)); c*=1.+.16*dome*side;
  c*=.90+.22*vn(vPos*3.2+vec2(uT*.05,fid));
  // dark side for the white headline
  vec2 bd=max(vec2(vPos.x-uDark.z,uDark.y-vPos.y),0.); float m=1.-smoothstep(.0,.27,length(bd*vec2(1.,1.25))); float g=dot(c,vec3(.3,.6,.1)); vec3 dk=mix(c*.62,vec3(.03,.84,.47)*(g+.03),.42); dk*=min(1.,.36/(dot(dk,vec3(.25,.68,.07))+1e-3)*1.); c=mix(c,dk,m);
  o=vec4(pow(max(c,0.),vec3(.94)),1);
}`;
export default function hero(canvas) {
  const G = ctx(canvas); if (!G) return null; const { gl } = G, P = G.prog(VS, FS), v = [], ix = [];
  R.forEach(([p, w, z, , , , n], id) => {
    let s = 0, L = cr(p, 0); const b = v.length / 10;
    for (let i = 0; i <= NS; i++) {
      const t = i / NS, c = cr(p, t), a = cr(p, Math.max(0, t - .004)), d = cr(p, Math.min(1, t + .004)), l = Math.hypot(d[0] - a[0], d[1] - a[1]) || 1; s += Math.hypot(c[0] - L[0], c[1] - L[1]); L = c;
      for (let j = 0; j <= NU; j++) v.push(c[0], c[1], -(d[1] - a[1]) / l, (d[0] - a[0]) / l, j / NU * 2 - 1, w, s, id, z, t);
      if (i) for (let j = 0; j < NU; j++) { const k = b + (i - 1) * (NU + 1) + j; ix.push(k, k + 1, k + NU + 1, k + 1, k + NU + 2, k + NU + 1); }
    }
  });
  const vao = G.vao(new Float32Array(v), [[0, 4], [1, 4], [2, 2]], new Uint32Array(ix));
  // the thread that follows the pointer: over the wide ribbons, under the top ones
  const TN = 140, tb = new Float32Array((TN + 1) * (NU + 1) * 10), tvao = G.vao(tb, [[0, 4], [1, 4], [2, 2]], new Uint32Array(ix.slice(0, TN * NU * 6))), tbuf = gl.createBuffer(), tr = []; let arc = 0;
  gl.bindVertexArray(tvao); gl.bindBuffer(gl.ARRAY_BUFFER, tbuf); gl.bufferData(gl.ARRAY_BUFFER, tb, gl.DYNAMIC_DRAW);[[4, 0], [4, 16], [2, 32]].forEach(([n, o], l) => gl.vertexAttribPointer(l, n, gl.FLOAT, false, 40, o));
  const trail = (x, y, move) => {
    const l = tr[tr.length - 1]; if (!l) tr.push([x, y, 0]); else { const d = Math.hypot(x - l[0], y - l[1]); if (d > .4) tr.length = 0; else if (d > .010) tr.push([x, y, arc += d]); }
    while (tr.length > 3 && (arc - tr[0][2] > 1.25 || tr.length > TN)) tr.shift(); if (!move && tr.length > 3) tr.shift();
    const n = tr.length; if (n < 5 || arc - tr[0][2] < .10) return 0; let o = 0;
    for (let i = 0; i < n; i++) { const p = tr[i], a = tr[Math.max(0, i - 2)], b = tr[Math.min(n - 1, i + 2)], L = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, u = i / (n - 1), w = .0185 * Math.min(1, Math.sqrt(Math.min(u, 1 - u) * 9)) + 1e-4; for (let j = 0; j <= NU; j++) { tb.set([p[0], p[1], -(b[1] - a[1]) / L, (b[0] - a[0]) / L, j / NU * 2 - 1, w, p[2], 14, .36, u], o); o += 10; } }
    gl.bindBuffer(gl.ARRAY_BUFFER, tbuf); gl.bufferSubData(gl.ARRAY_BUFFER, 0, tb.subarray(0, o)); return (n - 1) * NU * 6;
  };
  const pal = k => { const a = new Float32Array(48); R.forEach((r, i) => a.set(COL[r[k]], i * 3)); a.set(COL[['pink', 'coral', 'cream'][k - 3]], 42); return a; }, kk = new Float32Array(16); R.forEach((r, i) => kk[i] = Math.round(r[6] * 1.25));
  kk[14] = 6;
  const U = { uA: pal(3), uB: pal(4), uC: pal(5), uK: kk };
  let px = 1.1, py = .4, e = 0, seen = false;
  return {
    G, draw({ w, h, t, ptr, dt, still, box }) {
      const a = w / h, sc = Math.max(a / W, 1), view = [sc / a, sc], off = [a < W ? (W - a / sc) * .62 : 0, (1 - 1 / sc) * .5]; // cover
      seen ||= ptr.on; const auto = !seen && !still, X = auto ? off[0] + (.62 + .30 * Math.sin(t * .31)) / view[0] : ptr.x / w / view[0] + off[0], Y = (auto ? .34 + .24 * Math.sin(t * .53 + 1) : ptr.y / h) / view[1] + off[1], k = 1 - Math.exp(-dt * 7); px += (X - px) * k; py += (Y - py) * k; e += ((ptr.on && !still ? 1 : 0) - e) * (1 - Math.exp(-dt * 3));
      G.begin([.02, .12, .08, 1]);
      Object.assign(U, { uView: view, uOff: off, uT: t, uPtr: [px, py], uE: e, uDark: [0, box[0] / h / view[1] + off[1], box[1] / w / view[0] + off[0], 0], uShadow: 0, uSw: .080 });
      gl.bindVertexArray(vao); gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL); gl.depthMask(true); gl.disable(gl.BLEND); const tn = still ? 0 : trail(px, py, auto || ptr.on); gl.bindVertexArray(vao); P.use(U); gl.drawElements(gl.TRIANGLES, ix.length, gl.UNSIGNED_INT, 0); if (tn) { gl.bindVertexArray(tvao); gl.drawElements(gl.TRIANGLES, tn, gl.UNSIGNED_INT, 0); gl.bindVertexArray(vao); }
      gl.enable(gl.BLEND); gl.blendFunc(gl.DST_COLOR, gl.ZERO); gl.depthMask(false); U.uShadow = 1; P.use(U); gl.drawElements(gl.TRIANGLES, ix.length, gl.UNSIGNED_INT, 0); if (tn) { U.uSw = .022; P.use(U); gl.bindVertexArray(tvao); gl.drawElements(gl.TRIANGLES, tn, gl.UNSIGNED_INT, 0); } gl.depthMask(true);
    },
  };
}
