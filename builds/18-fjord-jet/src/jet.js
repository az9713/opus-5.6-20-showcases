import * as T from 'three';
import { grid, mirrorX, merge, curve, clamp, mix, ss } from './util.js';
import { COMMON } from './glsl.js';
// Jet space: nose = -z, up = +y, right = +x, metres. Parts: 0 body, 1 wing, 2 fin, 3 nozzle metal, 4 dark, 5 gold frame, 6 suit, 7 helmet, 8 intake, 9 engine glow
const TAU = Math.PI * 2;
const top = curve([[-8.2, -.04], [-7.9, .11], [-7.2, .33], [-6.4, .54], [-5.5, .72], [-4.2, .86], [-2.6, 1.04], [-1, 1.08], [1, .98], [3, .80], [5, .56], [6.3, .42]]);
const bot = curve([[-8.2, -.11], [-7.9, -.27], [-7.2, -.50], [-6.4, -.68], [-5, -.82], [-3, -.86], [0, -.88], [3, -.74], [5, -.60], [6.3, -.48]]);
const wid = curve([[-8.2, .03], [-7.9, .22], [-7.2, .50], [-6.4, .72], [-5.5, .90], [-4.2, 1.06], [-2.6, 1.36], [-1, 1.66], [1, 1.80], [3, 1.76], [5, 1.58], [6.3, 1.40]]);
const shp = curve([[-8.9, 2], [-7.5, 1.9], [-6, 1.55], [-3, 1.45], [2, 1.7], [6.3, 2.2]]);
const smax = (a, b, k) => { const h = clamp(.5 + .5 * (a - b) / k); return mix(b, a, h) + k * h * (1 - h); };
function body(x, y, z) { const w = wid(z), t = top(z), b = bot(z), a = shp(z), X = Math.abs(x), yy = y - .02, h = yy > 0 ? t : -b; let f = 1 - Math.pow(Math.pow(X / w, a) + Math.pow(Math.abs(yy) / Math.max(h, .02), 2), .5); f *= Math.max(Math.min(h, w), .02);
  const nr = .72 * ss(-2.5, 2.2, z) + .001, n = nr - Math.hypot(X - .84, y - .03); f = smax(f, n, .34 * ss(-2, 1, z) + .01);  const sp = (.40 * ss(-2.9, -1.2, z) * (1 - .55 * ss(1, 5.8, z)) + .001) - Math.hypot(x, (y - top(z) + .22) * .9); f = smax(f, sp, .16); const sr = .50 * ss(-3.4, -1.6, z) * (1 - ss(.5, 4.5, z)) + .001; f = smax(f, sr - Math.hypot((X - 1.18) * .85, y - .26), .16); return f; }
function radius(ph, z, carve) { const c = Math.cos(ph), s = Math.sin(ph); let r = 2.6; const f = r => { let v = body(c * r, s * r - .06, z); if (carve) { const q = 1 - Math.hypot(c * r / .53, (s * r - .06 - 1.12) / .62, (z + 4.35) / 1.50); if (q > 0) v = Math.min(v, -q * .5); } return v; }; while (r > .02 && f(r) < 0) r -= .025; let a = r, b = r + .025; for (let i = 0; i < 9; i++) { const m = (a + b) / 2; f(m) < 0 ? b = m : a = m; } return a; }
const zs = u => -8.2 + 14.5 * (u < .5 ? u * .96 : .48 + (u - .5) * 1.04);
function fuselage() { return grid(210, 144, (u, v) => { const end = u > .995, z = zs(Math.min(u, .995)), ph = v * TAU + Math.PI * 1.5, r = end ? .02 : u < .001 ? .004 : radius(ph, z, true); return [Math.cos(ph) * r, Math.sin(ph) * r - .06, z]; }, { id: 0, wrap: true }); }
// lifting surface between a root and a tip chord. a.. = [x,y,z]
function wing(RL, RT, TL, TT, tr, tt, { u0 = 0, u1 = 1, v0 = 0, v1 = 1, id = 1 } = {}) {
  const m = 40, n = 14, th = u => 1.35 * Math.sqrt(Math.max(u, 0)) * (1 - u) * (1 + .4 * u) + .10 * u * (1 - u) + .012;
  return grid(n + 2, m, (s, w) => { const k = Math.round(s * (n + 2)), cap = k === 0 || k === n + 2, v = mix(v0, v1, clamp((k - 1) / n)), up = w < .5, q = up ? 1 - w * 2 : w * 2 - 1, u = mix(u0, u1, 1 - (1 - q) ** 1 * 1), uu = mix(u0, u1, q * q * (q < 1 ? 1 : 1)); void u;
    const L = [0, 1, 2].map(i => mix(RL[i], TL[i], v)), R = [0, 1, 2].map(i => mix(RT[i], TT[i], v)), t = mix(tr, tt, v) * th(uu) * (cap ? 0 : 1) * (up ? 1 : -1); const p = [0, 1, 2].map(i => mix(L[i], R[i], uu)); const dx = TL[0] - RL[0], dy = TL[1] - RL[1], l = Math.hypot(dx, dy); return [p[0] - dy / l * t, p[1] + dx / l * t, p[2]]; }, { id, uv: (s, w) => [mix(u0, u1, (w < .5 ? 1 - w * 2 : w * 2 - 1) ** 2), mix(v0, v1, clamp((s * (n + 2) - 1) / n))] });
}
export const W = { RL: [1.35, .08, -2.3], RT: [1.35, .08, 4.0], TL: [6.15, -.06, 2.25], TT: [6.15, -.06, 3.75] };
const S = { RL: [1.35, .05, 4.1], RT: [1.35, .05, 7.0], TL: [4.35, -.02, 6.55], TT: [4.35, -.02, 7.75] };
const F = { RL: [1.28, .52, 2.2], RT: [1.28, .52, 5.95], TL: [2.50, 3.50, 4.45], TT: [2.50, 3.50, 6.50] };
const all = o => [o.RL, o.RT, o.TL, o.TT];
function intake() {
  const cx = curve([[-3.3, 1.66], [0, 1.44], [3.6, 1.0]]), hx = curve([[-3.3, .52], [0, .56], [3.6, .45]]), cy = curve([[-3.3, -.30], [0, -.22], [3.6, -.05]]), hy = curve([[-3.3, .47], [0, .50], [3.6, .40]]);
  const ring = (z, v, k, rake) => { const a = v * TAU, c = Math.cos(a), s = Math.sin(a), p = .32, x = Math.sign(c) * Math.abs(c) ** p, y = Math.sign(s) * Math.abs(s) ** p, X = cx(z) + x * (hx(z) - k) + y * .10, Y = cy(z) + y * (hy(z) - k); return [X, Y, z + rake * ((.2 - Y) * .62 + (X - 1.6) * .55)]; };
  return [grid(44, 72, (u, v) => { const z = mix(-3.1, 3.4, u); return ring(z, v, 0, 1 - ss(0, .45, u)); }, { id: 8, wrap: true }), grid(3, 72, (u, v) => ring(-3.1, v, .055 * u, 1), { id: 5, wrap: true, orient: false }), (() => { const g = grid(14, 72, (u, v) => ring(mix(-3.1, -.6, u), v, .055 + .06 * u, 1 - u), { id: 4, wrap: true }); const n = g.attributes.normal; for (let i = 0; i < n.count; i++) n.setXYZ(i, -n.getX(i), -n.getY(i), -n.getZ(i)); return g; })(), grid(1, 72, (u, v) => { const p = ring(-.7, v, .12, 0); return [mix(p[0], 1.4, u), mix(p[1], -.25, u), -.7]; }, { id: 4, orient: false })];
}
function nozzle() {
  const c = [.84, .03], rp = curve([[0, .74], [.25, .78], [.7, .77], [1.15, .70], [1.55, .60]]), N = 22;
  return [grid(22, N * 8, (u, v) => { const z = u * 1.55, a = v * TAU, f = Math.abs((v * N) % 1 - .5) * 2, r = rp(z) - (.028 * ss(.80, 1, f)) - .02 * ss(.92, 1, Math.abs(((z * 2.1) % 1) - .5) * 2); return [c[0] + Math.cos(a) * r, c[1] + Math.sin(a) * r, 5.85 + z * 1.36]; }, { id: 3, wrap: true }), grid(8, 64, (u, v) => { const a = v * TAU, r = mix(.585, .62, u); return [c[0] + Math.cos(a) * r, c[1] + Math.sin(a) * r, 7.9 - u * .75]; }, { id: 4, wrap: true, orient: false }), grid(8, 64, (u, v) => { const a = v * TAU, r = .62 * u; return [c[0] + Math.cos(a) * r, c[1] + Math.sin(a) * r, 7.25]; }, { id: 9, orient: false })];
}
const rim = a => { const x = .57 * Math.cos(a), z = -4.35 + 1.62 * Math.sin(a); let y = 1.5; while (y > 0 && body(x, y, z) < 0) y -= .01; return [x, y + .015, z]; };
function cockpit() {
  const out = []; const tube = (f, r, n, id, closed = true) => grid(n, 10, (u, v) => { const a = u * TAU, p = f(a), q = f(a + .02), t = new T.Vector3(q[0] - p[0], q[1] - p[1], q[2] - p[2]).normalize(), o = new T.Vector3(0, 1, 0).cross(t).normalize(), b = t.clone().cross(o), s = v * TAU; return [p[0] + (o.x * Math.cos(s) + b.x * Math.sin(s)) * r, p[1] + (o.y * Math.cos(s) + b.y * Math.sin(s)) * r, p[2] + (o.z * Math.cos(s) + b.z * Math.sin(s)) * r]; }, { id, wrap: true });
  out.push(tube(rim, .062, 120, 5));
  const el = (c, r, id, f) => grid(24, 24, (u, v) => { const a = u * Math.PI, b = v * TAU, p = [Math.sin(a) * Math.cos(b), Math.cos(a), Math.sin(a) * Math.sin(b)]; if (f) f(p); return [c[0] + p[0] * r[0], c[1] + p[1] * r[1], c[2] + p[2] * r[2]]; }, { id, wrap: true });
  const box = (c, r, id, p = .3) => el(c, r, id, q => { for (let i = 0; i < 3; i++) q[i] = Math.sign(q[i]) * Math.abs(q[i]) ** p; });
  out.push(el([0, 1.32, -4.28], [.185, .205, .22], 7), el([0, .90, -4.15], [.27, .28, .20], 6), el([.25, .96, -4.2], [.10, .12, .12], 6), el([-.25, .96, -4.2], [.10, .12, .12], 6), el([.27, .78, -4.42], [.07, .07, .22], 6), el([-.27, .78, -4.42], [.07, .07, .22], 6));
  out.push(box([0, 1.10, -3.78], [.22, .40, .09], 4), box([0, 1.38, -3.80], [.13, .10, .08], 4), box([0, .80, -5.12], [.34, .17, .18], 4), box([0, 1.01, -5.10], [.10, .07, .02], 9), box([0, 1.16, -3.35], [.30, .06, .28], 4)); return out;
}
export function canopyGeo() { return grid(48, 24, (u, v) => { const a = u * TAU, r = rim(a), s = v * Math.PI / 2, k = Math.cos(s) ** .85, y0 = .92 + .10 * 0; return [r[0] * k, mix(y0, r[1], Math.cos(s)) + .80 * Math.sin(s), -4.35 + (r[2] + 4.35) * k + .12 * Math.sin(s)]; }, { id: 0 }); }
const PAINT = `
const vec3 BLUE=vec3(0.007,0.006,0.215),GOLD=vec3(0.66,0.315,0.018),WHITE=vec3(0.72,0.68,0.67);
float ln(float x,float w){ float f=fwidth(x)+1e-5; return (1.0-smoothstep(w,w+f,abs(x)))*min(1.0,w/f*1.5+0.25); }
float seg(vec2 p,vec2 a,vec2 b){ vec2 d=b-a; float h=clamp(dot(p-a,d)/dot(d,d),0.0,1.0); return length(p-a-d*h); }
float edge(float x){ return clamp(x/(fwidth(x)+1e-5)+0.5,0.0,1.0); }
`;
export function makeJet(U) {
  const root = new T.Group(), mv = {}; const fold = (o, L) => { const g = L.map(x => x); return [...g, ...g.map(mirrorX)]; };
  const mat = new T.ShaderMaterial({
    side: T.DoubleSide, uniforms: { ...U, uThr: U.uThr }, vertexShader: `attribute float aM; varying vec3 vP,vN,vO,vNo; varying vec2 vU; varying float vM; void main(){ vec4 w=modelMatrix*vec4(position,1.0); vP=w.xyz; vN=mat3(modelMatrix)*normal; vNo=normal; vO=position; vU=uv; vM=aM; gl_Position=projectionMatrix*viewMatrix*w; }`,
    fragmentShader: COMMON + PAINT + `varying vec3 vP,vN,vO,vNo; varying vec2 vU; varying float vM; uniform float uThr;
    void main(){ if(uClip>0.5&&vP.y<-0.05) discard;
      vec3 N=normalize(vN),V=normalize(uCam-vP); if(dot(N,V)<0.0) N=-N; int m=int(vM+0.5); vec3 q=vO; float ax=abs(q.x); vec3 a=BLUE; float gloss=1.0,rough=0.12,metal=0.0,ao=1.0; vec3 em=vec3(0.0); float pl=0.0;
      if(m==0||m==8){
        float yb=mix(0.02,0.16,smoothstep(-6.0,-2.0,q.z)); float hw=mix(0.15,0.055,smoothstep(-6.0,-2.0,q.z)); float bt=hw-abs(q.y-yb); float under=-0.66-q.y; float wh=max(edge(bt),0.0);
        float nose=1.0-smoothstep(-6.25,-5.75,q.z+max(q.y,0.0)*0.9-0.25*ax); 
        if(m==0){ a=mix(BLUE,WHITE,edge(max(bt,-0.0+(-5.95-q.z-q.y*1.2)*0.4))); a=mix(a,GOLD,ln(bt+0.022,0.012)*step(-5.8,q.z)*step(q.z,3.0)); a=mix(a,WHITE,edge(under)*smoothstep(4.0,1.0,q.z)); a=mix(a,WHITE*0.95,nose);
          pl=max(pl,ln(q.z+7.15,0.008)); pl=max(pl,ln(q.z+2.45,0.008)*step(0.1,q.y)); pl=max(pl,ln(q.z-0.9,0.008)); pl=max(pl,ln(q.z-3.4,0.008)); pl=max(pl,ln(ax-0.62,0.007)*step(-2.45,q.z)*step(q.z,5.0)*step(0.3,q.y)); pl=max(pl,ln(q.z-5.4,0.010)); pl=max(pl,ln(ax-0.06,0.006)*step(1.0,q.z)*step(q.z,5.4)*step(0.2,q.y));
          vec2 g=vec2(ax-0.95,q.z+0.55); if(q.y>0.3&&abs(g.x+g.y*0.3)<0.15&&abs(g.y)<0.32){ a=vec3(0.02,0.02,0.05); rough=0.5; gloss=0.3; }
          if(q.y>0.35&&length(vec2(q.x/0.51,(q.z+4.35)/1.50))<1.0){ a=vec3(0.035,0.035,0.045); rough=0.7; gloss=0.15; ao=0.35+0.4*smoothstep(0.5,1.1,q.y); }
        } else { float zz=q.z-(0.2-q.y)*0.62-(ax-1.6)*0.55; a=mix(BLUE,WHITE,edge(-2.86-zz)); a=mix(a,GOLD,ln(zz+2.86,0.014)); float sw=-0.52+0.16*(q.z+3.0)*0.5-q.y; a=mix(a,WHITE,edge(min(sw,1.6-q.z))); pl=max(pl,ln(q.z+1.2,0.008)); pl=max(pl,ln(q.z-0.3,0.008)); }
      } else if(m==1||m==10){ // panel layout from chord (x) and span (y)
        float st=step(5.0,float(m)),cr=mix(6.3,2.9,st),ct=mix(1.5,1.2,st),cl=mix(cr,ct,vU.y),te=(1.0-vU.x)*cl,le=vU.x*cl,tip=(1.0-vU.y)*mix(4.8,3.0,st);
        float d=min(min(te-0.42,le-0.16),tip-0.50); a=mix(WHITE,BLUE,edge(d)); a=mix(a,GOLD,ln(d,0.020)); pl=max(pl,ln(vU.x-0.78,0.0016)); pl=max(pl,ln(vU.y-0.36,0.0014)*step(vU.x,0.78)); pl=max(pl,ln(vU.x-0.40,0.0013)*step(vU.y,0.9)*step(0.1,vU.y));
      } else if(m==2){ vec2 c=vec2(q.z-(4.02+(q.y-0.52)*0.475),q.y-2.02); a=mix(BLUE,GOLD,edge(q.y-3.02-(q.z-5.5)*0.10)); a=mix(a,WHITE,edge(0.085-abs(q.y-1.30-(q.z-4.0)*0.07)));
        c=vec2(q.z-4.72,(q.y-2.12)*1.08); float r=length(c); float ring=edge(0.125-abs(r-0.335)); float sp=abs(fract(atan(c.y,c.x)/6.2831853*10.0+0.5)-0.5)*r*0.62; a=mix(a,GOLD,ring*(1.0-0.85*(1.0-edge(sp-0.012)))); pl=max(pl,ln(vU.x-0.74,0.0022));
      } else if(m==3){ float u=(q.z-5.85)/2.11; float pt=fract(vU.y*22.0); a=mix(vec3(0.30,0.23,0.19),vec3(0.10,0.09,0.11),smoothstep(0.15,0.9,u)); a*=0.8+0.4*hash1(floor(vU.y*22.0)); a=mix(a,vec3(0.42,0.30,0.20),ln(u-0.42,0.02)+ln(u-0.12,0.03)); metal=0.95; rough=0.30; gloss=0.0; ao=0.55+0.45*smoothstep(0.02,0.12,min(pt,1.0-pt)); em=vec3(0.55,0.16,0.75)*smoothstep(0.75,1.0,u)*0.25*uThr;
      } else if(m==4){ a=vec3(0.020,0.020,0.026); gloss=0.12; rough=0.55; ao=0.45; if(q.z>6.0) em=vec3(0.35,0.22,1.1)*(0.4+uThr)*smoothstep(7.9,7.2,q.z);
      } else if(m==5){ a=GOLD; metal=0.55; rough=0.25; gloss=0.5; float rv=length(vec2((fract(vU.x*46.0)-0.5)*0.21,(vU.y-0.75)*0.40)); if(q.z<-2.8&&q.z>-6.0&&ax<0.70) a*=mix(0.45,1.0,smoothstep(0.018,0.030,rv)); else a=WHITE;
      } else if(m==6){ a=vec3(0.16,0.20,0.26); a=mix(a,vec3(0.04,0.35,0.36),step(0.80,q.y)*step(ax,0.10)); gloss=0.1; rough=0.6;
      } else if(m==7){ vec3 h=(q-vec3(0,1.32,-4.28))/vec3(0.185,0.205,0.22); a=mix(BLUE*1.2,WHITE,edge(0.16-abs(h.x))); float vis=edge(min(-h.z-0.25,0.42-abs(h.y+0.02))); a=mix(a,GOLD,edge(min(-h.z-0.15,0.50-abs(h.y+0.02)))); a=mix(a,vec3(0.02,0.03,0.05),vis); rough=0.08; }
      if(m==9){ if(q.z<0.0){ gl_FragColor=vec4(0.1,0.8,0.8,1.0); return; } float r=length(vec2(ax-0.84,q.y-0.03))/0.62,an=atan(q.y-0.03,ax-0.84); float sp=0.55+0.45*sin(an*24.0); vec3 c=mix(vec3(0.55,1.3,2.6),vec3(0.35,0.55,2.4),smoothstep(0.2,0.7,r)); c=mix(c,vec3(1.5,0.35,1.9)*sp,smoothstep(0.62,0.80,r)); c*=0.75+0.5*sp*smoothstep(0.1,0.4,r); c+=vec3(0.5,1.0,1.6)*exp(-r*r*16.0)*0.6; gl_FragColor=vec4(c*(0.30+0.55*uThr),1.0); return; }
      a*=1.0-0.62*pl*step(ax,20.0);
      vec3 sp3=(uShM1*vec4(vP+N*0.035,1.0)).xyz*0.5+0.5; float sh=uJetSun; if(all(lessThan(abs(sp3.xy-0.5),vec2(0.49)))) sh*=pcf(uSh1,vec3(sp3.xy,sp3.z-0.0007),1024.0);
      vec3 R=reflect(-V,N),H=normalize(V+uSun); float nl=max(dot(N,uSun),0.0),nv=max(dot(N,V),0.02),nh=max(dot(N,H),0.0),vh=max(dot(V,H),0.0);
      float wl=exp(-max(vP.y,0.0)/60.0); vec3 low=mix(vec3(0.10,0.09,0.09),vec3(0.03,0.40,0.42),clamp(-R.y*3.0+0.2,0.0,1.0)); vec3 hill=mix(vec3(0.075,0.080,0.085),vec3(0.20,0.15,0.17),clamp(R.y*3.0,0.0,1.0)); float hz=0.12+0.10*texture(uNoise,vec2(atan(R.z,R.x)*0.35,0.3)).r;
      vec3 en=R.y<0.0?mix(hill,low,smoothstep(0.0,-0.08,R.y)):mix(hill,sky(R,rough*7.0),smoothstep(hz-0.03-rough*0.3,hz+0.03+rough*0.3,R.y));
      float b2=0.13+rough*0.2,d2=nh*nh*(b2*b2-1.0)+1.0,D2=b2*b2/(PI*d2*d2); float al=rough*rough,dd=nh*nh*(al*al-1.0)+1.0,D=al*al/(PI*dd*dd); vec3 F0=mix(vec3(0.105),a,metal); vec3 F=F0+(1.0-F0)*pow(1.0-nv,5.0)*(gloss*0.42+metal*0.5); vec3 Fs=F0+(1.0-F0)*pow(1.0-vh,5.0);
      vec3 c=a*(1.0-metal)*(SUNC*nl*sh+ambient(N,vP)*1.25*ao); c+=vec3(1.0,0.78,0.70)*D2*0.030*SUNC*nl*sh*gloss; c+=en*F*ao*(gloss+metal)*mix(0.65,1.0,sh)+Fs*D*0.25*SUNC*nl*sh*(gloss+metal)*0.8; c+=em;
      c+=vec3(0.55,0.25,1.0)*uThr*0.30*exp(-length(vec3(ax-0.84,q.y,q.z-8.4))*1.3)*a;
      gl_FragColor=vec4(mix(c,haze(c,vP),0.35),1.0); }`
  });
  const w0 = wing(...all(W), .19, .05, { u1: .775 }), wc = wing(...all(W), .19, .05, { u0: .785, v0: .10, v1: .86 }), wt = wing(...all(W), .19, .05, { u0: .775, v0: .865 }), wr = wing(...all(W), .19, .05, { u0: .775, v1: .095 });
  const f0 = wing(...all(F), .13, .05, { u1: .735, id: 2 }), fr = wing(...all(F), .13, .05, { u0: .745, v0: .08, v1: .84, id: 2 }), ft = wing(...all(F), .13, .05, { u0: .735, v0: .845, id: 2 }), fb = wing(...all(F), .13, .05, { u0: .735, v1: .075, id: 2 });
  const lerx = wing([.70, .10, -5.5], [.70, .10, 1.5], [1.75, .08, -1.9], [1.75, .08, 1.5], .07, .10, { id: 0 });
  const half = [w0, wt, wr, f0, ft, fb, lerx, ...intake(), ...nozzle()];
  const st = merge([fuselage(), ...cockpit(), ...half, ...half.map(mirrorX)]); root.add(new T.Mesh(st, mat));
  const part = (g, a, b, name) => { for (const s of [1, -1]) { const o = new T.Mesh(s > 0 ? g : mirrorX(g), mat); o.matrixAutoUpdate = false; const A = new T.Vector3(...a), B = new T.Vector3(...b); if (s < 0) { A.x *= -1; B.x *= -1; } const ax = B.clone().sub(A).normalize(); if (s < 0) ax.negate(); mv[name + (s > 0 ? 'R' : 'L')] = ang => { o.matrix.makeTranslation(A.x, A.y, A.z).multiply(new T.Matrix4().makeRotationAxis(ax, ang)).multiply(new T.Matrix4().makeTranslation(-A.x, -A.y, -A.z)); o.matrixWorldNeedsUpdate = true; }; mv[name + (s > 0 ? 'R' : 'L')](0); root.add(o); } };
  const at = (o, u, v) => [0, 1, 2].map(i => mix(mix(o.RL[i], o.RT[i], u), mix(o.TL[i], o.TT[i], u), v));
  part(wc, at(W, .785, .1), at(W, .785, .86), 'ail'); part(fr, at(F, .745, .08), at(F, .745, .84), 'rud'); part(wing(...all(S), .11, .04, { id: 10 }), [1.35, .05, 5.7], [4.35, -.02, 5.7], 'stab');
  const glass = new T.Mesh(canopyGeo(), new T.ShaderMaterial({ uniforms: U, transparent: true, depthWrite: false, side: T.DoubleSide, vertexShader: `varying vec3 vP,vN; void main(){ vec4 w=modelMatrix*vec4(position,1.0); vP=w.xyz; vN=mat3(modelMatrix)*normal; gl_Position=projectionMatrix*viewMatrix*w; }`, fragmentShader: COMMON + `varying vec3 vP,vN; void main(){ vec3 N=normalize(vN),V=normalize(uCam-vP); if(dot(N,V)<0.0) N=-N; vec3 R=reflect(-V,N); float f=0.09+0.91*pow(1.0-max(dot(N,V),0.0),3.0); vec3 e=R.y<0.05?vec3(0.05,0.20,0.22):sky(R,1.0); vec3 H=normalize(V+uSun); float s=pow(max(dot(N,H),0.0),900.0)*18.0*uJetSun; gl_FragColor=vec4(e*f+vec3(1.0,0.9,0.75)*s,clamp(f*0.75+s,0.0,1.0)); }`, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor, blendSrcAlpha: T.ZeroFactor, blendDstAlpha: T.OneFactor })); glass.matrixAutoUpdate = false;
  return { root, mv, glass, mat };
}
