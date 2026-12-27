import * as T from 'three';
const v = (x = 0) => ({ value: x });
// Uniforms that all materials share
export const U = {
  uTime: v(), uCam: v(new T.Vector3()), uSun: v(new T.Vector3(.4, .6, .2)), uSunC: v(new T.Vector3()), uSkyZ: v(new T.Vector3()), uSkyH: v(new T.Vector3()), uGlow: v(new T.Vector3()), uBnc: v(new T.Vector3()), uAmb: v(1), uCloud: v(.4), uDisc: v(1), uStars: v(0),
  uFogD: v(.002), uFogY: v(18), uFogC: v(new T.Vector3()), uFogG: v(.6), uMist: v(0), uWet: v(0), uRain: v(0), uWind: v(1), uSeed: v(new T.Vector2()), uFr: v(0),
  uH: v(null), uW: v(800), uNs: v(null), uVis: v(null), uInst: v(null), uList: v(null),
  uSh0: v(null), uSh1: v(null), uSh2: v(null), uShM: v([0, 1, 2].map(() => new T.Matrix4())), uShS: v(new T.Vector4()), uTaps: v(8), uSunSz: v(.0093),
  uEnv: v(null), uEnvP: v(new T.Vector3()), uCarM: v(new T.Matrix4()), uCarI: v(new T.Matrix4()), uCarP: v(new T.Matrix4()), uHead: v(0), uTail: v(0), uTrk: v(null), uTrkS: v(64), uGC: v(null), uGN: v(null), uPC: v(null), uPN: v(null), uIC: v(null), uIN: v(null),
};
export const CM = `precision highp float; precision highp int; precision highp sampler2D; precision highp sampler2DArray; precision highp sampler3D; precision highp samplerCube;
#define PI 3.14159265
uniform float uTime,uW,uFr,uWet,uRain,uWind; uniform vec3 uCam; uniform sampler2D uH,uNs; uniform vec2 uSeed;
float sat(float x){ return clamp(x,0.,1.); } float lum(vec3 c){ return dot(c,vec3(.2126,.7152,.0722)); }
float h11(float p){ p=fract(p*.1031); p*=p+33.33; p*=p+p; return fract(p); }
float h21(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
vec3 h23(vec2 p){ vec3 q=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973)); q+=dot(q,q.yxz+33.33); return fract((q.xxy+q.yzz)*q.zyx); }
float ign(vec2 p){ return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715)))); }
vec4 ns(vec2 p){ return texture(uNs,p); }
vec4 ter(vec2 p){ return textureLod(uH,p/uW+.5,0.); }
float rut(float d){ float a=abs(d); float r=(a-.84)/.23,m=a/.34; return -.060*exp(-r*r)+.022*exp(-m*m)+.05*smoothstep(2.5,3.4,a); }
float gnd(vec2 p){ vec4 t=ter(p); return t.r+rut(t.g); }
`;
// surface description -> G-buffer / probe / shadow
const SF = `struct S{ vec3 a; vec3 n; float r,m,t,ao,e,k; }; // colour, world normal, roughness, metal, light through, ambient occlusion, emission, kind (0 forest, .4 car part, .7 leather or cloth, 1 paint)
vec2 octE(vec3 n){ n/=abs(n.x)+abs(n.y)+abs(n.z); vec2 s=vec2(n.x>=0.?1.:-1.,n.z>=0.?1.:-1.); return n.y>=0.?n.xz:(1.-abs(n.zx))*s; }
`;
export const LIGHT = `uniform vec3 uSun,uSunC,uSkyZ,uSkyH,uGlow,uBnc,uFogC; uniform float uAmb,uCloud,uDisc,uStars,uFogD,uFogY,uFogG,uMist;
vec3 sky(vec3 d,float disc){ float y=max(d.y,0.),m=max(dot(d,uSun),0.); vec3 c=mix(uSkyH,uSkyZ,1.-exp(-y*3.2)); c+=uGlow*(.22*pow(m,4.)+.55*pow(m,24.)+1.6*pow(m,220.));
  if(d.y>0.){ vec2 p=d.xz/(d.y+.22); float n=ns(p*.045+uTime*.0006).r*.68+ns(p*.15+.3).g*.42; float cl=smoothstep(.62-uCloud*.32,.86-uCloud*.22,n)*smoothstep(0.,.16,d.y); c=mix(c,uSkyH*1.35+uGlow*(.25+.8*pow(m,6.)),cl*.75); if(uStars>0.){ vec3 q=d*190.; vec3 i=floor(q); float r=h21(i.xy+i.z*17.3); c+=uStars*step(.992,r)*smoothstep(.45,.1,length(fract(q)-.5))*(1.-cl); } disc*=1.-cl*.9; }
  return c+uSunC*disc*uDisc*smoothstep(.99955,.9998,m); }
`;
export const SHADOW = `uniform sampler2D uSh0,uSh1,uSh2; uniform mat4 uShM[3]; uniform vec4 uShS; uniform float uTaps,uSunSz; // uShS: width in m of the three maps, 1/size
#define TAPS(S,W,T,DZ,R0) { float bl=0.,bn=0.; float mb=min(.55,R0*W*200.); for(int i=0;i<5;i++){ float h=(float(i)+nz)*2.39996,r=sqrt((float(i)+.5)/5.); float z=textureLod(S,q.xy+vec2(cos(h),sin(h))*r*(.42/W),0.).r; if(z<q.z-.0002){ bl+=z; bn++; } } if(bn<.5) return 1.; float pen=clamp((q.z-bl/bn)*DZ*uSunSz*.62,R0,.6)/W; float s=0.; int n=int(uTaps); for(int i=0;i<n;i++){ float h=(float(i)+nz)*2.39996+1.7,r=sqrt((float(i)+.5)/uTaps); s+=step(q.z,textureLod(S,q.xy+vec2(cos(h),sin(h))*r*pen,0.).r); } return s/uTaps; }
float shadow(vec3 p,vec3 n,float nz){ float c=1.-sat(dot(n,uSun)); nz*=6.2832; vec3 q=(uShM[0]*vec4(p+n*(.012+.03*c)+uSun*.012,1.)).xyz; if(all(lessThan(abs(q.xy-.5),vec2(.485)))) TAPS(uSh0,uShS.x,0,300.,.012) q=(uShM[1]*vec4(p+n*(.04+.08*c)+uSun*.05,1.)).xyz; if(all(lessThan(abs(q.xy-.5),vec2(.49)))) TAPS(uSh1,uShS.y,1,300.,.045) q=(uShM[2]*vec4(p+n*.3+uSun*.4,1.)).xyz; float s=0.; for(int i=0;i<4;i++){ float h=(float(i)+nz)*2.39996; s+=step(q.z,textureLod(uSh2,q.xy+vec2(cos(h),sin(h))*.35/uShS.z,0.).r); } return s*.25; }
float shFar(vec3 p){ vec3 q=(uShM[1]*vec4(p,1.)).xyz; if(all(lessThan(abs(q.xy-.5),vec2(.49)))) return step(q.z,textureLod(uSh1,q.xy,0.).r); q=(uShM[2]*vec4(p,1.)).xyz; return step(q.z,textureLod(uSh2,q.xy,0.).r); }
`;
export const INST = `uniform sampler2D uInst,uList; uniform int uBase; struct I{ vec3 p; float s; float yaw; vec2 ln; float sd; float tn; float f; };
I inst(){ int l=uBase+gl_InstanceID; vec2 L=texelFetch(uList,ivec2(l&1023,l>>10),0).xy; int k=int(L.x+.5)*2; vec4 a=texelFetch(uInst,ivec2(k&1023,k>>10),0),b=texelFetch(uInst,ivec2((k&1023)+1,k>>10),0); I i; i.p=a.xyz; i.s=a.w; i.yaw=b.x; i.ln=(vec2(mod(b.y,64.),floor(b.y/64.))-31.5)/63.; i.sd=b.z; i.tn=b.w; i.f=L.y; return i; }
vec3 sway(vec3 w,float h,float fl,float sd){ float t=uTime,g=.6+.4*sin(t*.7+w.x*.05+w.z*.03); float a=uWind*g*.0011*h*h/(1.+h*.05); vec3 d=vec3(a,0.,a*.4)*(1.+.5*sin(t*1.3+sd*6.3)); vec3 q=w*1.7; d+=uWind*fl*.035*vec3(sin(t*2.7+q.x+q.y),sin(t*3.3+q.z*1.3+sd*9.),sin(t*2.2+q.y*1.4+q.x)); return d; }
vec3 rotY(vec3 p,float a){ float c=cos(a),s=sin(a); return vec3(c*p.x+s*p.z,p.y,c*p.z-s*p.x); }
`;
/* mk({ v, f, ... }): v = declarations + "vec3 vert(out vec3 n)" that returns the world position; f = declarations + "void surf(inout S s)".
   Result: { g: G-buffer material, p: probe material (simple light), d: depth for the shadow maps } */
export function mk(o) {
  const un = { ...U, ...(o.u || {}), uBase: v(0) }, base = { uniforms: un, glslVersion: T.GLSL3, side: o.side ?? T.FrontSide, defines: o.d || {} };
  const vs = CM + (o.inst ? INST : '') + 'out vec3 vW,vN; out vec2 vUv2;\n' + o.v + `\nvoid main(){ vec3 n; vec3 w=vert(n); vW=w; vN=n; gl_Position=projectionMatrix*viewMatrix*vec4(w,1.); }`;
  const hd = CM + 'in vec3 vW,vN; in vec2 vUv2;\n' + SF, ini = 'S s; s.a=vec3(.5); s.n=normalize(vN); s.r=.8; s.m=0.; s.t=0.; s.ao=1.; s.e=0.; s.k=0.; ';
  const M = (fs, x = {}) => new T.ShaderMaterial({ ...base, vertexShader: vs, fragmentShader: fs, ...x });
  const g = M(hd + `layout(location=0) out vec4 o0; layout(location=1) out vec4 o1; layout(location=2) out vec4 o2;\n` + o.f + `\nvoid main(){ ${ini} surf(s); o0=vec4(sqrt(clamp(s.a,0.,1.)),s.t); o1=vec4(octE(normalize(s.n)),s.r,s.m); o2=vec4(s.ao,s.e/(1.+s.e),0.,s.k); }`);
  const p = o.noProbe ? null : M('#define PROBE\n' + hd + LIGHT + `uniform sampler2D uSh2; uniform sampler3D uVis; uniform mat4 uShM[3]; out vec4 o0;\n` + o.f + `\nvoid main(){ ${ini} surf(s); vec3 q=(uShM[2]*vec4(vW+uSun*.8,1.)).xyz; float sh=step(q.z,textureLod(uSh2,q.xy,0.).r); float vs=textureLod(uVis,vec3(vW.x/uW+.5,vW.z/uW+.5,(vW.y-ter(vW.xz).r)/32.),0.).r; vec3 n=normalize(s.n); vec3 V=normalize(vW-uCam); vec3 c=s.a*(uSunC*sh*(max(dot(n,uSun),0.)/PI+s.t*.35*(.3+pow(max(dot(V,uSun),0.),4.)))+uAmb*(mix(uSkyH,uSkyZ,.5+.5*n.y)*vs+uBnc*(.35+.65*vs))*s.ao); c+=s.a*s.e*6.; float d=length(vW-uCam); c=mix(uFogC*(.25+.75*vs)+uGlow*.3*pow(max(dot(V,uSun),0.),6.),c,exp(-d*uFogD*1.2)); o0=vec4(min(c,vec3(60.)),1.); }`);
  const d = o.noShadow ? null : M('#define SHADOWP\n' + hd + 'out vec4 o0;\n' + (o.alpha ? o.f + `\nvoid main(){ ${ini} surf(s); o0=vec4(1.); }` : 'void main(){ o0=vec4(1.); }'), { colorWrite: false, side: T.DoubleSide });
  return { g, p, d, base: un.uBase };
}
