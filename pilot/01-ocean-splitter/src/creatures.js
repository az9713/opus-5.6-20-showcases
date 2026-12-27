import * as T from 'three';
import { COMMON } from './glsl.js';
import { Builder, noise3 } from './props.js';
const V3 = (x, y, z) => new T.Vector3(x, y, z), interp = (K, t) => { for (let i = 1; i < K.length; i++) if (t <= K[i][0]) { const a = K[i - 1], b = K[i]; let u = (t - a[0]) / (b[0] - a[0]); return a[1] + (b[1] - a[1]) * u * u * (3 - 2 * u) * .5 + (b[1] - a[1]) * u * .5; } return K.at(-1)[1]; };
// humpback whale, 12 m, nose toward +x
const TOP = [[0, .06], [.05, .30], [.14, .55], [.24, .86], [.36, 1.12], [.48, 1.20], [.60, 1.08], [.74, .74], [.88, .42], [1, .24]], BOT = [[0, .10], [.04, .52], [.10, .88], [.20, 1.25], [.32, 1.42], [.46, 1.22], [.60, .90], [.74, .58], [.88, .34], [1, .2]], WID = [[0, .16], [.04, .56], [.12, .92], [.22, 1.22], [.36, 1.44], [.50, 1.32], [.62, 1.05], [.76, .62], [.88, .30], [1, .13]];
export function makeWhale(U, scene) {
  const B = new Builder(), id = new T.Matrix4();
  B.grid(110, 56, (t, v) => { const a = v * Math.PI * 2, c = Math.cos(a), s = Math.sin(a), w = interp(WID, t), h = c > 0 ? interp(TOP, t) : interp(BOT, t); const jaw = t < .24 ? .10 * Math.sin(t / .24 * Math.PI) * Math.exp(-(((c + .02) / .18) ** 2)) : 0; const pl = c < -.05 && t < .56 ? .030 * Math.sin(a * 34) * Math.min(1, (.56 - t) * 8) * Math.min(1, t * 14) * Math.min(1, (-c - .05) * 4) : 0;
    const p = 1.0 / Math.pow(Math.abs(c) ** 2.2 + Math.abs(s) ** 2.2, 1 / 2.2), kn = t < .2 && c > .3 ? .03 * Math.max(0, noise3(t * 60, a * 6, 1)) : 0, k = p + pl + kn - jaw; return [6 - 12 * t, h * c * k + (t < .2 ? -.10 * (1 - t / .2) : 0), w * s * k]; }, [0, 0, 0], 0, [1, 1], id, true);
  const fin = (root, tip, back, ch, th, bend, nm, knob) => B.grid(26, 16, (u, v) => { const a = v * Math.PI * 2, w = ch * Math.pow(Math.sin(Math.min(u * .92 + .16, 1) * Math.PI * .5 + (u > .5 ? (u - .5) * 1.25 : 0)), .8) * (1 - .15 * u), p = root.clone().lerp(tip, u).addScaledVector(back, bend * u * u); p.addScaledVector(back, -Math.cos(a) * w * .5 * (1 + (Math.cos(a) > 0 ? knob * Math.sin(u * 32) : 0))); p.addScaledVector(nm, Math.sin(a) * th * w * (1 - u * .4)); return [p.x, p.y, p.z]; }, [1, 0, 0], nm === undefined ? 0 : 1, [1, 1], id);
  for (const s of [-1, 1]) { fin(V3(2.55, -.55, s * 1.15), V3(1.1, -2.1, s * 4.3), V3(-1, 0, 0), 1.05, .10, .5, V3(0, .9, s * .42).normalize(), .09);
    B.grid(20, 14, (u, v) => { const a = v * Math.PI * 2, le = -5.6 - 1.35 * Math.pow(u, 1.3), te = -6.55 - .75 * Math.sin(u * 2.6) * .55 - .65 * u - (u < .12 ? -.25 * (1 - u / .12) : 0) + .05 * Math.sin(u * 26), c = Math.cos(a) * .5 + .5; return [le + (te - le) * c, .02 + .16 * u + Math.sin(a) * .10 * (1 - u * .8) * (1 - .4 * c), s * u * 2.25]; }, [2, 0, 0], 1, [1, 1], id); }
  B.grid(8, 12, (u, v) => { const a = v * Math.PI * 2; return [-2.1 - u * .55 + Math.cos(a) * .55 * (1 - u * .8), .95 + u * .48, Math.sin(a) * .10 * (1 - u)]; }, [3, 0, 0], 1, [1, 1], id);
  const g = B.geometry(), u = { ...U, uBob: { value: 0 }, uCurl: { value: 0 }, uFl: { value: 1 } };
  const m = new T.Mesh(g, new T.ShaderMaterial({ uniforms: u, side: T.DoubleSide, vertexShader: COMMON + `
    attribute vec3 color,uvm; uniform float uBob,uCurl; varying vec3 vP,vN,vL; varying vec3 vK; varying vec2 vUv;
    vec3 bend(vec3 p){ float k=uvm.z>0.5&&color.x<1.5&&color.x>0.5?1.0:0.0; if(k>0.5){ float s=sign(p.z),r=max(abs(p.z)-1.1,0.0); p.y+=sin(uBob*0.5-r*0.4)*r*0.22; }
      float b=(6.0-p.x)/12.0; p.y+=sin(uBob-b*3.4)*0.62*b*b*1.3; float a=uCurl*(p.x)*0.10; float cx=p.x; p.x=cx*cos(a*0.5)-p.y*sin(a)*0.6; p.y+=cx*sin(a)*0.55; return p; }
    void main(){ vec3 p=bend(position); vec3 t=normalize(abs(normal.y)<0.9?cross(normal,vec3(0,1,0)):cross(normal,vec3(1,0,0))),b=cross(normal,t); vec3 pt=bend(position+t*0.05)-p,pb=bend(position+b*0.05)-p; vec3 n=normalize(cross(pt,pb)); if(dot(n,normal)<0.0)n=-n;
      vL=position; vK=color; vUv=uvm.xy; vec4 w=modelMatrix*vec4(p,1.0); vP=w.xyz; vN=mat3(modelMatrix)*n; gl_Position=projectionMatrix*viewMatrix*w; }`,
    fragmentShader: COMMON + `varying vec3 vP,vN,vL; varying vec3 vK; varying vec2 vUv; uniform float uFl;
    void main(){ vec3 N=normalize(vN),V=uCam-vP; float d=length(V); V/=d; if(dot(N,V)<0.0&&vK.x>0.5)N=-N; float t=(6.0-vL.x)/12.0; vec4 n1=texture(uNoise,vL.xz*0.12+vL.y*0.09),n2=texture(uNoise,vec2(vL.x*0.5,vL.y*0.5+vL.z*0.3));
      vec3 dark=mix(vec3(0.012,0.024,0.036),vec3(0.035,0.058,0.075),n1.r),pale=mix(vec3(0.46,0.53,0.52),vec3(0.68,0.72,0.68),n2.r); vec3 a=dark;
      if(vK.x<0.5){ float edge=-0.10-0.42*smoothstep(0.10,0.0,t)+(n1.r-0.5)*0.75-0.55*smoothstep(0.42,0.75,t); float b=smoothstep(0.10,-0.16,vL.y-edge); float an=atan(vL.z,-vL.y); float pl=0.5+0.5*sin(an*34.0); a=mix(dark,pale*(0.22+0.78*smoothstep(0.15,0.60,pl)),b*(t<0.58?1.0:0.85)); float mouth=exp(-pow((vL.y+0.02+0.22*smoothstep(0.0,0.24,t)*t*4.0)/0.035,2.0))*step(t,0.23); a*=1.0-0.75*mouth; float eye=length(vec2(vL.x-3.05,vL.y+0.33)); a=mix(a,vec3(0.005),1.0-smoothstep(0.07,0.10,eye)); a=mix(a,vec3(0.55,0.58,0.52),smoothstep(0.62,0.75,n2.b)*smoothstep(0.16,0.0,t)*0.8); }
      else { float w=vK.x<1.5?smoothstep(0.40,0.60,n1.g+0.18*step(0.0,-vN.y)+0.05):smoothstep(0.55,0.68,n1.g+0.2*step(vN.y,0.0)); a=mix(dark,pale*0.9,w*step(vK.x,2.5)); }
      a=mix(a,vec3(0.45,0.50,0.48),smoothstep(0.68,0.76,texture(uNoise,vL.xy*0.33+vL.z*0.21).r)*0.45);
      vec3 c=shade(vP,N,V,a*1.05,0.55,0.25,0.75+0.25*N.y); c+=a*waterGlow(-V,10.0)*0.3+a*vec3(0.02,0.08,0.08); if(uUnder<0.5)c=airFog(c,vP); gl_FragColor=vec4(c,1.0); }` }));
  m.frustumCulled = false; scene.add(m); return { mesh: m, u };
}
// fish: thousands of instances; the vertex shader computes the schools
export function makeFish(U, scene, n = 2600) {
  const B = new Builder(), id = new T.Matrix4();
  B.grid(8, 6, (t, v) => { const a = v * 6.2832, h = .17 * Math.sin(Math.min(t * 1.08 + .04, 1) * Math.PI) ** .75 + .012; return [.5 - t * .86, Math.cos(a) * h, Math.sin(a) * h * .42]; }, [0, 0, 0], 0, [1, 1], id, true);
  B.grid(2, 2, (u, v) => [-.34 - u * .22, (v - .5) * (.06 + u * .34) * (1), 0], [1, 0, 0], 0, [1, 1], id); B.grid(2, 1, (u, v) => [.1 - u * .28, .13 + v * .09 * (1 - u * .5), 0], [1, 0, 0], 0, [1, 1], id);
  const src = B.geometry(), g = new T.InstancedBufferGeometry(); for (const k in src.attributes) g.setAttribute(k, src.attributes[k]); g.setIndex(src.index); const s = new Float32Array(n); for (let i = 0; i < n; i++) s[i] = i; g.setAttribute('iid', new T.InstancedBufferAttribute(s, 1)); g.instanceCount = n;
  const m = new T.Mesh(g, new T.ShaderMaterial({ uniforms: U, side: T.DoubleSide, vertexShader: COMMON + `
    attribute float iid; attribute vec3 color; varying vec3 vP,vN,vC,vL;
    void main(){ float sc=iid<900.0?0.0:floor((iid-900.0)/90.0)+1.0; vec3 h=hash3(sc*3.7+1.0),q=hash3(iid*1.37+5.0); float sd=mod(sc,2.0)<0.5?-1.0:1.0;
      float big=sc<0.5?1.0:0.0; float t=uCamT+mod(h.x*170.0+uTime*(1.2+h.y)*sd+sc*13.0-uCamT,170.0)-55.0; float y=mix(5.0,31.0,h.z); if(big>0.5){ t=uCamT+25.0+6.0*sin(uTime*0.05); y=19.0; }
      float an=q.x*6.2831+uTime*(0.32+0.2*q.y)*(big>0.5?1.0:1.6); float r=(big>0.5?7.5:3.2)*sqrt(0.12+q.y); vec3 o=vec3(cos(an)*r*1.4,(q.z-0.5)*(big>0.5?15.0:3.4)+0.6*sin(uTime+iid),sin(an)*r*0.8); vec3 dr=normalize(vec3(-sin(an)*1.4,0.25*cos(uTime+iid),cos(an)*0.8)); if(big<0.5){ o=vec3((q.x-0.5)*9.0+sin(uTime*0.7+q.y*6.0)*0.6,(q.z-0.5)*2.8,(q.y-0.5)*4.0); dr=normalize(vec3(sd,0.12*sin(uTime*0.8+iid),0.25*sin(uTime*0.5+sc))); }
      float hw=uUnder>0.5?mix(6.0,34.0,h.y):waterHalf(t,y,sd); float s=sd*(hw+(big>0.5?8.5:3.0+3.5*h.y)+o.z); if(uUnder>0.5&&big>0.5) s-=0.0;
      vec2 c=toXZ(t+o.x,s+waterMid(t)); vec3 p=vec3(c.x,y+o.y,c.y); vec3 f=vec3(uD.x*dr.x-uD.y*dr.z,dr.y,uD.y*dr.x+uD.x*dr.z); vec3 rt=normalize(cross(f,vec3(0,1,0))),up=cross(rt,f);
      vec3 l=position; float sz=mix(0.34,0.62,q.z)*(big>0.5?1.5:0.85); l.z+=sin(uTime*11.0+iid-l.x*5.0)*0.09*(0.5-l.x); p+=(f*l.x+up*l.y+rt*l.z)*sz; vN=f*normal.x+up*normal.y+rt*normal.z; vP=p; vL=position;
      float k=h.y; vC=big>0.5?vec3(0.05,0.12,0.15):k<0.35?vec3(0.85,0.55,0.05):k<0.6?vec3(0.75,0.24,0.06):vec3(0.22,0.38,0.42); if(p.y<bedH(p.x,p.z)+0.4||p.y>38.5) p.y=-500.0; gl_Position=projectionMatrix*viewMatrix*vec4(p,1.0); }`,
    fragmentShader: COMMON + `varying vec3 vP,vN,vC,vL; void main(){ vec3 N=normalize(vN),V=normalize(uCam-vP); if(dot(N,V)<0.0)N=-N; vec3 a=mix(vC,vec3(0.5,0.6,0.58),smoothstep(0.02,-0.12,vL.y)*0.7); a*=1.0-0.5*smoothstep(0.03,0.01,abs(length(vL.xy-vec2(0.36,0.03))-0.0)); float d=max(SEA-vP.y,0.0); vec3 L=mix(vec3(0.05,0.30,0.34),vec3(0.55,1.0,0.95),exp(-d*0.05)); vec3 c=a*L*(0.45+0.75*max(N.y,0.0)+0.3*caustic(vP.xz)); c+=pow(max(dot(reflect(-V,N),uSun),0.0),12.0)*L*0.7; gl_FragColor=vec4(c,1.0); }` }));
  m.frustumCulled = false; scene.add(m); return m;
}
// tentacle: a tube along a curve that JavaScript moves, with two rows of suckers
const RN = 72, RS = 18, SK = 90;
export class Tentacle {
  constructor(U, scene) {
    const n = (RN + 1) * (RS + 1), ix = []; this.pos = new Float32Array(n * 3); this.nor = new Float32Array(n * 3); this.uv = new Float32Array(n * 2);
    for (let i = 0; i < RN; i++) for (let j = 0; j < RS; j++) { const a = i * (RS + 1) + j, c = a + RS + 1; ix.push(a, a + 1, c, a + 1, c + 1, c); }
    for (let i = 0; i <= RN; i++) for (let j = 0; j <= RS; j++) { this.uv[(i * (RS + 1) + j) * 2] = i / RN; this.uv[(i * (RS + 1) + j) * 2 + 1] = j / RS; }
    const g = new T.BufferGeometry(); g.setAttribute('position', this.pa = new T.BufferAttribute(this.pos, 3)); g.setAttribute('normal', this.na = new T.BufferAttribute(this.nor, 3)); g.setAttribute('uv', new T.BufferAttribute(this.uv, 2)); g.setIndex(ix);
    const vs = I => `varying vec3 vP,vN; varying vec2 vUv; void main(){ ${I ? 'mat4 m=instanceMatrix;' : 'mat4 m=mat4(1.0);'} vec4 w=m*vec4(position,1.0); vP=w.xyz; vN=mat3(m)*normal; vUv=uv; gl_Position=projectionMatrix*viewMatrix*w; }`;
    this.mesh = new T.Mesh(g, new T.ShaderMaterial({ uniforms: U, side: T.BackSide, vertexShader: vs(0), fragmentShader: COMMON + `varying vec3 vP,vN; varying vec2 vUv; void main(){ vec3 N=normalize(vN),V=normalize(uCam-vP); float un=cos(vUv.y*6.2832); vec4 n=texture(uNoise,vec2(vUv.x*3.0,vUv.y)),k=texture(uFoam,vec2(vUv.x*5.0,vUv.y*1.0)),n2=texture(uNoise,vec2(vUv.x*9.0,vUv.y*2.0));
      vec3 a=mix(vec3(0.075,0.030,0.135),vec3(0.20,0.055,0.20),n.r); a=mix(a,vec3(0.03,0.02,0.09),smoothstep(0.5,0.7,n2.b)*0.7); a=mix(a,vec3(0.20,0.07,0.20),k.g*0.25); a=mix(a,vec3(0.24,0.15,0.23),smoothstep(0.35,0.85,un)*0.75); float h=n2.r*0.6+k.g*0.4; vec3 dx=dFdx(vP),dy=dFdy(vP),c1=cross(dy,N),c2=cross(N,dx); float det=dot(dx,c1); N=normalize(abs(det)*N-sign(det)*(dFdx(h)*c1+dFdy(h)*c2)*0.10);
      gl_FragColor=vec4(airFog(shade(vP,N,V,a*1.1,0.40,0.45,0.8),vP),1.0); }` }));
    const sB = new Builder(); sB.grid(18, 9, (u, v) => { const a = u * 6.2832, b = v * Math.PI * 1.35 - .5, r = 1 - .34 + .34 * Math.cos(b); return [Math.cos(a) * r, .45 * Math.sin(b) + .15, Math.sin(a) * r]; }, [0, 0, 0], 0, [1, 1], new T.Matrix4(), true); sB.grid(18, 3, (u, v) => { const a = u * 6.2832, r = .46 * v; return [Math.cos(a) * r, .02 + .22 * v * v, Math.sin(a) * r]; }, [0, 0, 0], 0, [1, 1], new T.Matrix4());
    const sg = sB.geometry(); sg.setAttribute('uv', new T.Float32BufferAttribute(new Float32Array(sg.attributes.position.count * 2), 2));
    this.suck = new T.InstancedMesh(sg, new T.ShaderMaterial({ uniforms: U, side: T.DoubleSide, vertexShader: vs(1), fragmentShader: COMMON + `varying vec3 vP,vN; varying vec2 vUv; void main(){ vec3 N=normalize(vN),V=normalize(uCam-vP); if(dot(N,V)<0.0)N=-N; vec3 a=vec3(0.80,0.70,0.70)*(0.75+0.4*texture(uNoise,vP.xz*0.7+vP.y).r); vec3 c=shade(vP,N,V,a,0.45,0.35,0.9); gl_FragColor=vec4(airFog(c,vP),1.0); }` }), SK * 2);
    for (const m of [this.mesh, this.suck]) { m.frustumCulled = false; m.visible = false; scene.add(m); }
    this.tip = V3(0, 0, 0);
  }
  // pts: control points root -> tip, r0: radius at the root, under: direction the suckers look to
  update(pts, r0, under) {
    const C = new T.CatmullRomCurve3(pts), P = [], F = []; for (let i = 0; i <= RN; i++) P.push(C.getPoint(i / RN)); this.tip.copy(P[RN]); const rad = u => r0 * (Math.pow(1 - u, .72) * .93 + .07) * (u > .985 ? .6 : 1);
    let len = 0; const acc = [0]; for (let i = 0; i <= RN; i++) { const d = P[Math.min(i + 1, RN)].clone().sub(P[Math.max(i - 1, 0)]).normalize(); let n = i ? F[i - 1][0].clone() : under.clone(); n.lerp(under, .12); n.addScaledVector(d, -n.dot(d)).normalize(); F.push([n, V3().crossVectors(d, n)]); if (i) { len += P[i].distanceTo(P[i - 1]); acc.push(len); } }
    for (let i = 0; i <= RN; i++) { const r = rad(i / RN), [n, b] = F[i]; for (let j = 0; j <= RS; j++) { const a = j / RS * Math.PI * 2, c = Math.cos(a), s = Math.sin(a), k = r * (c > .55 ? .90 : 1), q = (i * (RS + 1) + j) * 3; for (const [o, e] of [[0, 'x'], [1, 'y'], [2, 'z']]) { this.pos[q + o] = P[i][e] + (n[e] * c + b[e] * s) * k; this.nor[q + o] = n[e] * c + b[e] * s; } } }
    this.pa.needsUpdate = this.na.needsUpdate = true; const M = new T.Matrix4(); let d = r0 * .3, k = 0, i = 0;
    while (k < SK) { while (i < RN && acc[i + 1] < d) i++; if (i >= RN - 1) break; const f = (d - acc[i]) / (acc[i + 1] - acc[i]), u = (i + f) / RN, r = rad(u), [n, b] = F[i], p = P[i].clone().lerp(P[i + 1], f), t = P[i + 1].clone().sub(P[i]).normalize(); for (const s of [-1, 1]) { const o = n.clone().multiplyScalar(.84).addScaledVector(b, s * .36).normalize(), z = r * .33, q = p.clone().addScaledVector(o, r * .86), x = V3().crossVectors(o, t).normalize(), y = V3().crossVectors(x, o); M.makeBasis(x.multiplyScalar(z), o.multiplyScalar(z), y.multiplyScalar(z)).setPosition(q); this.suck.setMatrixAt(k * 2 + (s > 0 ? 1 : 0), M); } d += r * .70; k++; }
    this.suck.count = k * 2; this.suck.instanceMatrix.needsUpdate = true;
  }
  set visible(v) { this.mesh.visible = this.suck.visible = v; }
}
