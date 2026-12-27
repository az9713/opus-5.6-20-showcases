// sections 2 and 3: a rope of 96 threads opens like a fan; then threads break and fall until one is left.
import { ctx, COL, clamp, mix, ss } from './gl.js';
export const N = 96, BAND = ['coral', 'amber', 'leaf', 'blue', 'pink'], WIN = 8, SECOND = 27; // WIN: thread that holds; SECOND: last one to go
const rnd = i => { const x = Math.sin(i * 127.1 + 3.7) * 43758.5453; return x - Math.floor(x); };
// break time of each thread on the 0..1 scale of section 3
export const BRK = (() => {
  const o = [...Array(N).keys()].filter(i => i !== WIN && i !== SECOND).sort((a, b) => rnd(a + 50) - rnd(b + 50)); const early = [30, 48, 66], late = [88, 57]; // threads that carry labels
  const w1 = [...early, ...o.filter(i => !early.includes(i) && !late.includes(i)).slice(0, 33)], w2 = [...late, ...o.filter(i => !w1.includes(i) && !late.includes(i))], b = Array(N).fill(9);
  w1.forEach((i, k) => b[i] = .03 + .20 * k / 36); w2.forEach((i, k) => b[i] = .36 + .24 * k / 58); b[SECOND] = .80; return b;
})();
export const left = q => BRK.reduce((a, b) => a + (b > q ? 1 : 0), 0);
export const geo = (w, h) => { const m = w < 700; return { yc: h * (m ? .56 : .60), top: h * (m ? .40 : .405), bot: h * (m ? .78 : .965), x0: w * (m ? .04 : .10), x1: w * (m ? .62 : .60), th: m ? 1.15 : clamp(h / 900 * 1.95, 1.4, 3.2), R: m ? 13 : clamp(h / 900 * 23, 17, 38), tx: w * (m ? .80 : .765) }; };
const target = (i, g) => { const b = Math.floor(i / 19.2), gap = (g.bot - g.top) * .012; return g.top + (g.bot - g.top - gap * 4) * (i + .5) / N + gap * b; };
export const fanY = (i, x, open, g) => mix(g.yc, target(i, g), ss(g.x0, g.x1, x) * open);
const VS = `
layout(location=0) in vec2 aV; layout(location=1) in vec4 aI; layout(location=2) in vec4 aJ;
uniform vec2 uR; uniform vec4 uG; uniform vec4 uH; uniform float uOpen,uTip,uQ,uT,uSh,uFin,uTx; uniform vec2 uPtr; uniform float uE;
out float vF,vS,vLit,vX,vTip,vCut,vSide; flat out vec3 vC; flat out float vI,vFall;
vec3 pos(float s,out float side){
  float i=aI.x, b=aI.y, r1=aI.z, brk=aI.w; float yc=uG.x, x=s;
  float o=smoothstep(uG.y,uG.z,x)*uOpen;
  float th=2.*PI*b/5.+x*.026+uT*.25, ph=i*2.399+x*.050-uT*.3, rr=uH.y*.55*sqrt(fract(i*.61803));
  float rem=uQ>.3?mix(1.,.0,smoothstep(.34,.82,uQ)):1.; float R=uH.y*.62*rem; rr*=mix(.35,1.,rem);
  float ry=yc+R*sin(th)+rr*sin(ph), z=(R*cos(th)+rr*cos(ph))/uH.y;
  float wob=(sin(x*.0062+r1*9.+uT*.5)*3.+sin(x*.013-r1*20.-uT*.4)*1.7)*o;
  float y=mix(ry,aJ.x+wob,o); z=mix(z,(r1-.5)*.8,o);
  float t=clamp((uQ-brk)/.17,0.,1.), xb=aJ.y*uR.x; side=step(xb,x);
  if(brk<2.&&t>0.){
    float H=uR.y;
    if(side>.5){ float l=(x-xb)/uR.x; float a=(r1-.4)*1.5*t; y+=H*1.25*t*t*(.7+.6*aJ.z)+l*uR.x*a*.6+sin(l*14.+r1*6.)*34.*t; x+=(aJ.z-.3)*90.*t; }
    else { float tip=mix(xb,-60.,smoothstep(0.,1.,t)); y+=70.*t*(1.-t)*2.*smoothstep(tip-190.,tip,x)*(aJ.z-.3)*2.; }
    z+=.4;
  }
  if(brk>2.){ // the line that holds: straight, thicker, then down into the next section
    y=mix(y,yc,smoothstep(.0,.45,uFin)); z-=1.5*uFin; float k=smoothstep(.35,1.,uFin), r=uR.y*.16, s0=uTx-r, a=clamp((s-s0)/r,0.,PI*.5);
    vec2 q=vec2(min(s,s0)+r*sin(a),yc+r*(1.-cos(a))+max(0.,s-s0-r*PI*.5)); vec2 d=mix(vec2(x,y),q,k); x=d.x;y=d.y;
  }
  vec2 e=vec2(x,y)-uPtr; float g=exp(-dot(e,e)/9000.)*uE*o; y+=sign(e.y+.01)*g*26.;
  return vec3(x,y,z);
}
void main(){
  float s=aV.x*uR.x*1.12-20., sd,s2; if(aI.w>2.) s=aV.x*(uR.x*1.12+uR.y*.5*uFin)-20.; vec3 p=pos(s,sd), q=pos(s+2.,s2); if(abs(sd-s2)>.5) q=pos(s-2.,s2), q=2.*p-q;
  vec2 T=normalize(q.xy-p.xy+vec2(1e-4,0)), n=vec2(-T.y,T.x); float win=step(2.,aI.w), w=uH.x*(.8+.4*aJ.w)*(1.+win*uFin*uH.z);
  vec2 c=p.xy+n*aV.y*(w+(uSh>.5?2.5+w*.4:0.)); if(uSh>.5) c+=vec2(1.5,3.5)*(1.+win*uFin*1.5);
  vF=aV.y; vS=s; vLit=clamp(.5-p.z*.5,0.,1.); vX=s; vSide=sd; vI=aI.x; vC=aJ.w>.72?vec3(1):vec3(0);
  float t=clamp((uQ-aI.w)/.17,0.,1.); vFall=t; float xb=aJ.y*uR.x; vTip=aI.w<2.&&t>0.&&sd<.5?mix(xb,-60.,smoothstep(0.,1.,t)):uTip-aJ.z*uTx*.12*step(uTip,uR.x*1.5); vCut=w;
  gl_Position=vec4(c.x/uR.x*2.-1.,1.-c.y/uR.y*2.,clamp(p.z*.3+(uSh>.5?.9:aI.x*.0004),-1.,1.),1.);
}`;
const FS = `
in float vF,vS,vLit,vX,vTip,vCut,vSide; flat in vec3 vC; flat in float vI,vFall; out vec4 o; uniform vec3 uCol[5]; uniform float uSh,uQ,uFin; uniform vec3 uBg;
void main(){
  if(vX>vTip||(vFall>0.&&vSide>.001&&vSide<.999)) discard;
  if(uSh>.5){ float a=(1.-vF*vF); o=vec4(.03,.20,.13,.16*a*(1.-vFall)); return; }
  vec3 c=uCol[int(vI/19.2)]; float r=h1(vI*1.7), h=sqrt(max(0.,1.-vF*vF));
  c=mix(c,r>.66?c*.80:r<.25?mix(c,vec3(1),.34):c,.9);
  float win=step(2.,float(vI==8.)*3.); float tw=sin((vS/(vCut*(win>.5?3.4:5.))-vF*.55)*2.*PI), big=smoothstep(3.,7.,vCut);
  float l=mix(.70,1.14,h); l*=1.+tw*(.09+.20*big); l*=mix(1.,.84,smoothstep(.3,.95,vF)); 
  c*=l*mix(.74,1.08,smoothstep(.0,.6,vLit)); c+=.16*pow(h,4.)*smoothstep(.1,-.5,vF)*(1.+big*(1.+tw)); 
  o=vec4(c,1);
}`;
export default function fan(canvas) {
  const G = ctx(canvas); if (!G) return null; const { gl } = G, P = G.prog(VS, FS), NS = 220, v = [];
  for (let i = 0; i <= NS; i++) v.push(i / NS, -1, i / NS, 1);
  const vao = G.vao(new Float32Array(v), [[0, 2]]), inst = new Float32Array(N * 8), ib = (G.vao(inst, [[1, 4], [2, 4]], null, 1, vao), gl.getParameter(gl.ARRAY_BUFFER_BINDING));
  const col = new Float32Array(15); BAND.forEach((b, i) => col.set(COL[b], i * 3)); let key = '', e = 0;
  return {
    G, draw({ w, h, t, open, q, fin, ptr, dt, still }) {
      const g = geo(w, h);
      if (key !== w + '/' + h) { key = w + '/' + h; for (let i = 0; i < N; i++) inst.set([i, Math.floor(i / 19.2), rnd(i), BRK[i], target(i, g), .36 + .46 * rnd(i + 200), rnd(i + 300), rnd(i + 400)], i * 8); gl.bindBuffer(gl.ARRAY_BUFFER, ib); gl.bufferData(gl.ARRAY_BUFFER, inst, gl.DYNAMIC_DRAW); }
      e += ((ptr.on && !still ? 1 : 0) - e) * (1 - Math.exp(-dt * 4)); const bg = [.933, .980, .941]; G.begin([...bg, 1]);
      const U = { uR: [w, h], uG: [g.yc, g.x0, g.x1, 0], uH: [g.th, g.R, w < 700 ? 4 : 3.1, 0], uOpen: ss(.0, .95, open), uTip: open >= .999 ? w * 3 : mix(w * .10, w * 1.16, Math.pow(open, .8)), uQ: q, uT: still ? 0 : t, uFin: fin, uTx: g.tx, uPtr: [ptr.x, ptr.y], uE: e, uCol: col, uSh: 1 };
      gl.bindVertexArray(vao); gl.disable(gl.DEPTH_TEST); gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); P.use(U); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, v.length / 2, N);
      gl.disable(gl.BLEND); gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL); U.uSh = 0; P.use(U); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, v.length / 2, N);
    },
  };
}
