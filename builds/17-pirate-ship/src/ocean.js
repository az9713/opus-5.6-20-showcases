// FFT ocean on the GPU: JONSWAP wind sea + swell, 3 cascades, choppy displacement, foam map that stays and fades.
import * as T from 'three'; import { Passes, HF, FF } from './util.js'; import { WAVES, HULL } from './glsl.js';
export const LS = [389, 67.3, 12.1], SEAS = { 1: { U: 8, f: 30e3, sw: .8, chop: 1.0 }, 2: { U: 13.5, f: 50e3, sw: 1.7, chop: 1.15 }, 3: { U: 21, f: 75e3, sw: 4.7, chop: 1.3 } };
const H = `precision highp float; precision highp int; precision highp sampler2D;\n#define PI 3.14159265\n`;
export class Ocean {
  constructor(R, U, N, foamRes) {
    this.R = R; this.U = U; this.N = N; this.P = new Passes(R); const f = v => ({ value: v }); const rt = (n, o, c) => new T.WebGLRenderTarget(n, n, { ...o, count: c, wrapS: T.RepeatWrapping, wrapT: T.RepeatWrapping });
    this.h0 = rt(N, FF, 3); this.a = rt(N, FF, 6); this.b = rt(N, FF, 6); this.maps = rt(N, { ...HF, minFilter: T.LinearMipmapLinearFilter, generateMipmaps: true }, 6); for (const t of this.maps.textures) t.anisotropy = 8;
    this.sea = { U: 15, f: 130e3, sw: 2.3, chop: 1.05, dir: .35, swDir: 2.6, seed: 17 };
    const k3 = LS.map((L, i) => new T.Vector3(L, i ? 2 * Math.PI / LS[i] * 6 : 0, i < 2 ? 2 * Math.PI / LS[i + 1] * 6 : 1e9));
    this.mInit = this.P.mat(H + `layout(location=0) out vec4 o0; layout(location=1) out vec4 o1; layout(location=2) out vec4 o2; uniform int N; uniform vec3 uB[3]; uniform float uBst,uU,uF,uSw,uDir,uSwDir,uSeed;
      uvec3 pcg(uvec3 v){ v=v*1664525u+1013904223u; v.x+=v.y*v.z; v.y+=v.z*v.x; v.z+=v.x*v.y; v^=v>>16u; v.x+=v.y*v.z; v.y+=v.z*v.x; v.z+=v.x*v.y; return v; }
      vec2 gauss(ivec2 n,int c){ uvec3 h=pcg(uvec3(uint(n.x+4096),uint(n.y+4096),uint(c)*977u+uint(uSeed))); float a=(float(h.x>>8)+.5)/16777216.,b=(float(h.y>>8)+.5)/16777216.; return sqrt(-2.*log(a))*vec2(cos(6.2831853*b),sin(6.2831853*b)); }
      float wrap(float a){ return atan(sin(a),cos(a)); }
      float D(float th,float be){ float c=1./cosh(be*th); return be*.5/tanh(be*PI)*c*c; }
      float psi(vec2 k){ float l=length(k); if(l<1e-5) return 0.; float w=sqrt(9.81*l),wp=22.*pow(9.81*9.81/(uU*uF),.3333),al=.076*pow(uU*uU/(uF*9.81),.22),sg=w<=wp?.07:.09,r=exp(-(w-wp)*(w-wp)/(2.*sg*sg*wp*wp)); float S=al*9.81*9.81/pow(w,5.)*exp(-1.25*pow(wp/w,4.))*pow(3.3,r); float th=atan(k.y,k.x); float be=w<.95*wp?2.4:max(2.4*pow(w/wp,-.7),.75); float J=9.81/(2.*w)/l; float p=S*J*D(wrap(th-uDir),be);
        float kp=2.*PI/82.,g=exp(-.5*pow((l-kp)/(kp*.22),2.))/(kp*.22*2.5066); p+=uSw*uSw/16.*g/l*D(wrap(th-uSwDir),3.2); p*=1.+uBst*smoothstep(.10,.24,l)*smoothstep(1.9,.6,l); return p*exp(-l*l*.0001); }
      vec2 h(ivec2 n,int c){ vec2 k=2.*PI*vec2(n)/uB[c].x; float l=length(k); if(l<uB[c].y||l>=uB[c].z) return vec2(0.); float dk=2.*PI/uB[c].x; return gauss(n,c)*.70710678*sqrt(psi(k)*dk*dk*.5); }
      vec4 g(int c){ ivec2 n=ivec2(gl_FragCoord.xy); n-=N*ivec2(greaterThanEqual(n,ivec2(N/2))); vec2 b=h(-n,c); return vec4(h(n,c),b.x,-b.y); }
      void main(){ o0=g(0); o1=g(1); o2=g(2); }`, { N: f(N), uB: f(k3), uBst: f(1.5), uU: f(0), uF: f(0), uSw: f(0), uDir: f(0), uSwDir: f(0), uSeed: f(0) });
    const O6 = [0, 1, 2, 3, 4, 5].map(i => `layout(location=${i}) out vec4 o${i};`).join('');
    this.mSpec = this.P.mat(H + O6 + `uniform sampler2D a0,a1,a2; uniform int N; uniform vec3 uB[3]; uniform float t; vec2 cm(vec2 a,vec2 b){ return vec2(a.x*b.x-a.y*b.y,a.x*b.y+a.y*b.x); } vec2 I(vec2 a){ return vec2(-a.y,a.x); }
      void go(sampler2D s,float L,out vec4 A,out vec4 B){ ivec2 q=ivec2(gl_FragCoord.xy),n=q-N*ivec2(greaterThanEqual(q,ivec2(N/2))); vec2 k=2.*PI*vec2(n)/L; float l=max(length(k),1e-5),w=sqrt(9.81*l)*t; vec4 z=texelFetch(s,q,0); vec2 e=vec2(cos(w),-sin(w)); vec2 h=cm(z.xy,e)+cm(z.zw,vec2(e.x,-e.y)); vec2 ih=I(h);
        vec2 Dx=ih*k.x/l,Dz=ih*k.y/l,Dxz=-h*k.x*k.y/l,Sx=ih*k.x,Sz=ih*k.y,Xx=-h*k.x*k.x/l,Zz=-h*k.y*k.y/l; A=vec4(Dx+I(Dz),h+I(Dxz)); B=vec4(Sx+I(Sz),Xx+I(Zz)); }
      void main(){ go(a0,uB[0].x,o0,o1); go(a1,uB[1].x,o2,o3); go(a2,uB[2].x,o4,o5); }`, { a0: f(this.h0.textures[0]), a1: f(this.h0.textures[1]), a2: f(this.h0.textures[2]), N: f(N), uB: f(k3), t: f(0) });
    const T6 = [0, 1, 2, 3, 4, 5].map(i => `uniform sampler2D s${i};`).join(''), fu = () => Object.fromEntries([0, 1, 2, 3, 4, 5].map(i => ['s' + i, f(null)]));
    const fft = v => this.P.mat(H + O6 + T6 + `uniform int N,S; void main(){ ivec2 q=ivec2(gl_FragCoord.xy); int i=q.${v ? 'y' : 'x'},h=S/2,e=(i/S)*h+(i%h),d=e+N/2; float a=6.283185307*float(i%S)/float(S); vec2 w=vec2(cos(a),sin(a)); ivec2 E=${v ? 'ivec2(q.x,e)' : 'ivec2(e,q.y)'},D=${v ? 'ivec2(q.x,d)' : 'ivec2(d,q.y)'}; vec4 z; ` + [0, 1, 2, 3, 4, 5].map(k => `z=texelFetch(s${k},D,0); o${k}=texelFetch(s${k},E,0)+vec4(w.x*z.x-w.y*z.y,w.x*z.y+w.y*z.x,w.x*z.z-w.y*z.w,w.x*z.w+w.y*z.z);`).join('') + `}`, { ...fu(), N: f(N), S: f(2) });
    this.fx = fft(0); this.fy = fft(1);
    this.mOut = this.P.mat(H + O6 + T6 + `uniform float ch; void main(){ ivec2 q=ivec2(gl_FragCoord.xy); vec4 a,b; ` + [0, 2, 4].map(k => `a=texelFetch(s${k},q,0); b=texelFetch(s${k + 1},q,0); o${k}=vec4(a.x*ch,a.z,a.y*ch,a.w*ch); o${k + 1}=vec4(b.xy,b.zw*ch);`).join('') + `}`, { ...fu(), ch: f(1) });
    for (let i = 0; i < 3; i++) { U['uD' + i].value = this.maps.textures[i * 2]; U['uS' + i].value = this.maps.textures[i * 2 + 1]; } U.uTexel.value.set(LS[0] / N, LS[1] / N, LS[2] / N);
    // heights at the hull points, with the choppy shift inverted
    this.pts = Array.from({ length: 64 }, () => new T.Vector2()); this.rs = new T.WebGLRenderTarget(64, 1, FF); this.buf = new Float32Array(256);
    this.mS = this.P.mat(H + WAVES + `uniform vec2 uP[64]; out vec4 o; void main(){ vec2 P=uP[int(gl_FragCoord.x)],p=P; vec3 d; for(int i=0;i<4;i++){ d=dispLod(p,1.5); p=P-d.xz; } d=dispLod(p,1.5); o=vec4(d.y,d.xz,0.); }`, { ...U, uP: f(this.pts) });
    // foam maps: near (fine) and far (coarse), fixed to the water particles
    const fr = n => [0, 1].map(() => new T.WebGLRenderTarget(n, n, { ...HF, wrapS: T.RepeatWrapping, wrapT: T.RepeatWrapping, minFilter: T.LinearMipmapLinearFilter, generateMipmaps: true })); this.fm = [{ S: 240, r: fr(foamRes), k: 0 }, { S: 1500, r: fr(1024), k: 0 }]; for (const m of this.fm) for (const r of m.r) r.texture.anisotropy = 8;
    this.mF = this.P.mat(H + WAVES + HULL + `uniform sampler2D pv,uLace; uniform float S,res,dt,rst; uniform vec2 C,Cp; uniform vec4 uWk; out vec4 o; void main(){ vec2 uv=gl_FragCoord.xy/res,p=uv*S; p+=floor((C-p)/S+.5)*S; vec4 f=texture(pv,uv)*.6; float e=1./res; f+=(texture(pv,uv+vec2(e,0))+texture(pv,uv-vec2(e,0))+texture(pv,uv+vec2(0,e))+texture(pv,uv-vec2(0,e)))*.1; vec2 q=abs(p-Cp); if(max(q.x,q.y)>S*.5-S*e*1.5||rst>.5) f=vec4(0.);
        float lod=max(log2(S/res/uTexel.z),0.); vec4 a=vec4(0.); float xz=0.; vec3 D=vec3(0.); ` + [0, 1, 2].map(i => `{ float l=max(log2(S/res/uTexel[${i}]),0.); a+=textureLod(uS${i},p/${LS[i].toFixed(1)},l); vec4 d=textureLod(uD${i},p/${LS[i].toFixed(1)},l); D+=d.xyz; xz+=d.w; }`).join('') + `
        float J=(1.+a.z)*(1.+a.w)-xz*xz; float br=clamp((uFoamJ-J)*1.7,0.,1.); float far=S>1000.?1.:0.;
        vec3 L=(uShipInv*vec4(p.x+D.x,D.y,p.y+D.z,1.)).xyz; float hb=halfB(L.x,clamp(L.y,-2.8,3.2)),dd=abs(L.z)-hb; float n=texture(uLace,p*.045).b*.6+texture(uLace,p*.16).b*.4; float sp=uWk.x;
        float ct=0.; if(far<.5&&L.x<24.&&L.x>-40.){ float bow=smoothstep(6.,17.,L.x)*smoothstep(21.5,19.,L.x); float side=smoothstep(-21.,-18.,L.x)*smoothstep(20.,18.,L.x); ct=side*exp(-max(dd,0.)/.55)*.55+bow*exp(-max(dd-.1,0.)/(.7+1.1*uWk.y))*(.75+.6*uWk.y);
          float back=18.5-L.x; float arm=abs(abs(L.z)-(halfB(clamp(L.x,-18.,18.),0.)*.9+max(back,0.)*.15+.4)); ct+=step(0.,back)*exp(-arm*arm/(.35+back*.05))*exp(-back/16.)*.8; float st=smoothstep(-17.2,-19.,L.x)*smoothstep(-31.,-20.,L.x); ct+=st*smoothstep(4.6,2.,abs(L.z))*.85; ct*=smoothstep(.35,.75,n+.18)*clamp(sp*.22,0.,1.3); }
        float in1=max(br,min(ct,1.));
        f.r=max(f.r*exp(-dt/1.5),0.)+in1*dt*5.5; f.r=min(f.r,1.15); f.g=f.g*exp(-dt/9.)+f.r*dt*.55; f.g=min(f.g,.85); f.b=f.b*exp(-dt/5.)+ct*dt*2.; f.b=min(f.b,1.); o=f; }`, { ...U, pv: f(null), S: f(0), res: f(0), dt: f(0), rst: f(1), C: f(new T.Vector2()), Cp: f(new T.Vector2()), uWk: U.uWk });
    this.reset = true; this.c0 = new T.Vector2();
  }
  setSea(o) { Object.assign(this.sea, o); const u = this.mInit.uniforms, s = this.sea; u.uU.value = s.U; u.uF.value = s.f; u.uSw.value = s.sw; u.uDir.value = s.dir; u.uSwDir.value = s.swDir; u.uSeed.value = s.seed; this.U.uChop.value = s.chop; this.mOut.uniforms.ch.value = s.chop; this.P.run(this.mInit, this.h0); }
  update(t) { const { P, N } = this; this.mSpec.uniforms.t.value = t; P.run(this.mSpec, this.a); let s = this.a, d = this.b; for (const m of [this.fx, this.fy]) for (let S = 2; S <= N; S *= 2) { for (let i = 0; i < 6; i++) m.uniforms['s' + i].value = s.textures[i]; m.uniforms.S.value = S; P.run(m, d); [s, d] = [d, s]; } for (let i = 0; i < 6; i++) this.mOut.uniforms['s' + i].value = s.textures[i]; P.run(this.mOut, this.maps); }
  sampleDraw(xz) { for (let i = 0; i < xz.length; i++) this.pts[i].set(xz[i][0], xz[i][1]); this.P.run(this.mS, this.rs); }
  sampleSync(xz) { this.sampleDraw(xz); this.R.readRenderTargetPixels(this.rs, 0, 0, 64, 1, this.buf); return this.buf; }
  foam(dt, cx, cz) { const u = this.mF.uniforms; for (const m of this.fm) { u.pv.value = m.r[m.k].texture; m.k ^= 1; u.S.value = m.S; u.res.value = m.r[0].width; u.dt.value = dt; u.rst.value = this.reset ? 1 : 0; u.C.value.set(cx, cz); u.Cp.value.copy(this.c0); this.P.run(this.mF, m.r[m.k]); } this.reset = false; this.c0.set(cx, cz); this.U.uF0.value = this.fm[0].r[this.fm[0].k].texture; this.U.uF1.value = this.fm[1].r[this.fm[1].k].texture; this.U.uFC.value.set(cx, cz); }
}
