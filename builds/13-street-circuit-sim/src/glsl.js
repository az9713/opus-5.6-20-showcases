import * as T from 'three';
const f = (v = null) => ({ value: v });
export const U = { uCam: f(new T.Vector3()), uSun: f(new T.Vector3(.42, .74, .52).normalize()), uSunC: f(new T.Vector3(5.6, 5.0, 4.1)), uTime: f(0), uNs: f(), uEnv: f(), uEnvP: f(new T.Vector3()), uSh0: f(), uSh1: f(), uSh2: f(), uShM: f([new T.Matrix4(), new T.Matrix4(), new T.Matrix4()]), uLo: f(0), uFog: f(.0011), uAds: f(), uLeaf: f(), uLm: f(), uLmR: f(new T.Vector4()), uSd: f(), uSdR: f(new T.Vector4()), uCars: f(Array.from({ length: 8 }, () => new T.Vector4(0, 0, 1, 0))), uCarY: f(new Float32Array(8)), uCheap: f(0) };
export const setNight = n => { NIGHT = n; }; let NIGHT = false;
export const CV = `
precision highp float; precision highp int; precision highp sampler2DShadow;
#define PI 3.14159265
uniform vec3 uCam,uSun,uSunC,uEnvP; uniform float uTime,uLo,uFog,uCheap; uniform sampler2D uNs,uAds,uLeaf,uLm,uSd; uniform vec4 uLmR,uSdR,uCars[8]; uniform float uCarY[8]; uniform samplerCube uEnv; uniform sampler2DShadow uSh0,uSh1,uSh2; uniform mat4 uShM[3];
float h1(float n){ return fract(sin(n*127.1)*43758.5453); }
float h2(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
vec4 h4(vec2 p){ vec4 q=fract(vec4(p.xyxy)*vec4(.1031,.1030,.0973,.1099)); q+=dot(q,q.wzxy+33.33); return fract((q.xxyz+q.yzzw)*q.zywx); }
#ifdef NIGHT
vec3 skyBase(vec3 d){ float u=max(d.y,0.); return mix(vec3(.034,.033,.040),vec3(.006,.007,.011),1.-exp(-u*4.2)); }
vec3 hazeC(vec3 d){ return vec3(.042,.041,.046); }
#else
vec3 skyBase(vec3 d){ float u=max(d.y,0.),c=max(dot(d,uSun),0.); vec3 col=mix(vec3(.66,.83,1.),vec3(.13,.34,.78),1.-exp(-u*2.0)); float g=pow(c,5.)*.30+pow(c,24.)*.6; return col*1.08+vec3(1.,.90,.72)*g; }
vec3 hazeC(vec3 d){ return skyBase(normalize(vec3(d.x,max(d.y*.35,.03),d.z)))*vec3(.92,.94,.96); }
#endif
float fogT(vec3 P){ float L=length(P-uCam); return exp(-pow(uFog*L*exp(-max(P.y,0.)*.004),1.2)); }
vec3 fog(vec3 c,vec3 P){ return mix(hazeC(normalize(P-uCam)),c,fogT(P)); }
#ifdef FRAG
vec4 ns(vec2 u){ return texture2D(uNs,u); }
float ign(vec2 p){ return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715)))); }
float shT(sampler2DShadow s,vec3 c,float r,int n){ float a=ign(gl_FragCoord.xy)*6.2832,o=0.; for(int i=0;i<n;i++){ float k=sqrt((float(i)+.5)/float(n))*r,h=float(i)*2.39996+a; o+=texture(s,vec3(c.xy+vec2(cos(h),sin(h))*k,c.z)); } return o/float(n); }
bool inb(vec3 c){ return all(greaterThan(c.xy,vec2(.015)))&&all(lessThan(c.xy,vec2(.985)))&&c.z<1.; }
#ifdef NIGHT
#define SR0 .0085
#define SR1 .0055
#else
#define SR0 .0016
#define SR1 .0011
#endif
float shadow(vec3 P,vec3 N,float s0){ float nl=dot(N,uSun); if(nl<=-.15) return 0.; float k=1.5-clamp(nl,0.,1.); vec3 c=(uShM[0]*vec4(P+N*(.02+s0*3.)*k,1.)).xyz; if(uLo<.5&&inb(c)) return shT(uSh0,c,s0,8);
  c=(uShM[1]*vec4(P+N*.12*k,1.)).xyz; if(inb(c)) return shT(uSh1,c,SR1,5);
#ifndef NIGHT
  c=(uShM[2]*vec4(P+N*.7*k,1.)).xyz; if(inb(c)) return shT(uSh2,c,.0007,3);
#endif
  return 1.; }
float shadow(vec3 P,vec3 N){ return shadow(P,N,SR0); }
// darkness below and beside the cars
float carAO(vec3 P){ float o=1.; for(int i=0;i<8;i++){ vec4 c=uCars[i]; vec2 d=P.xz-c.xy; if(dot(d,d)>30.) continue; vec2 q=vec2(dot(d,c.zw),dot(d,vec2(-c.w,c.z))); float h=max(P.y-uCarY[i],0.); vec2 e=max(abs(q)-vec2(2.1,.72),0.); float r=length(e); o*=1.-.86*exp(-r*r*9.-r*1.3)*exp(-h*3.5); } return o; }
#ifdef NIGHT
// The row of floodlights is one long line light. The map gives the vector to the nearest point of the line.
vec4 lmp(vec3 P){ vec2 u=(P.xz-uLmR.xy)*uLmR.zw; return texture2D(uLm,u); }
#define LPOW 66.
vec3 LCOL=vec3(1.,.965,.90);
void lineL(vec3 P,out vec3 l,out vec3 T_,out float D,out float side){ vec4 q=lmp(P); vec3 L=vec3(q.x,q.z-P.y,q.y); D=max(length(L),1.); l=L/D; T_=length(q.xy)>.4?normalize(vec3(-q.y,0.,q.x)):vec3(1.,0.,0.); side=mix(.32,1.,smoothstep(-.35,.25,q.w)); }
#endif
vec3 ambient(vec3 P,vec3 N){
#ifdef NIGHT
  float u=N.y*.5+.5; return mix(vec3(.105,.103,.104),vec3(.085,.090,.108),u);
#else
  float u=N.y*.5+.5; vec3 s=mix(vec3(.62,.62,.62),vec3(.78,1.00,1.38),smoothstep(.35,1.,u)); vec3 a=mix(vec3(.50,.46,.40),s,smoothstep(0.,.75,u)); return a*.80;
#endif
}
vec3 envC(vec3 P,vec3 R,float l){ vec3 d=R; return textureLod(uEnv,vec3(-d.x,d.yz),l).rgb; }
float ggx(float nh,float r){ float a=max(r*r*r*r,.00012),d=nh*nh*(a-1.)+1.; return a/(PI*d*d); }
// V: from the camera to the point. er: weight of the mirror image
vec3 lit(vec3 P,vec3 N,vec3 V,vec3 a,float r,float f0,float ao,float sh,float er){
  float nv=max(-dot(N,V),.02),Fe=f0+(max(1.-r,f0)-f0)*pow(1.-nv,5.); vec3 R=reflect(V,N),c=a*ambient(P,N)*ao;
#ifdef NIGHT
  vec3 l,T_; float D,sd; lineL(P,l,T_,D,sd); float pw=LPOW*sd*exp(-D/42.);
  float dif=max(dot(N,l),0.)*.72+.17*abs(dot(N,T_))+.05*max(N.y,0.); c+=a*LCOL*pw/D*dif*mix(.10,1.,sh)*.62;
  // mirror image of the line: nearest point of the line to the mirror ray
  vec3 L0=l*D; float rt=dot(R,T_),t=(dot(R,L0)*rt-0.)/max(1.-rt*rt,.02); t=clamp(t,-70.,70.); vec3 Lq=L0+T_*t; float Dq=length(Lq); Lq/=Dq; vec3 H=normalize(Lq-V); float nh=max(dot(N,H),0.),sp=min(ggx(nh,max(r,.05)),r<.25?420.:60.);
  float pt=dot(P,T_)+t,seg=abs(fract(pt/5.2)-.5)*5.2,lm=mix(1.,smoothstep(.9,.45,seg)*3.4,smoothstep(.34,.12,r)*smoothstep(46.,20.,Dq)); float F=f0+(1.-f0)*pow(1.-max(dot(Lq,H),0.),5.);
  c+=LCOL*pw/D*sp*F*lm*.040*max(dot(N,Lq),0.)*mix(.12,1.,sh)*(.3+r);
#else
  float nl=max(dot(N,uSun),0.); vec3 H=normalize(uSun-V); float nh=max(dot(N,H),0.),vh=max(dot(uSun,H),0.),F=f0+(1.-f0)*pow(1.-vh,5.),sp=min(ggx(nh,max(r,.09)),90.)*F*.25/max(mix(nl,1.,r)*mix(nv,1.,r),.08); c+=a*uSunC*nl*sh*.60+uSunC*nl*sh*sp;
#endif
  
#ifdef NIGHT
 if(er>0.) c+=envC(P,R,r*6.5)*Fe*er*ao*2.;
#else
 if(er>0.) c+=envC(P,R,r*6.5)*Fe*er*ao;
#endif
 return c; }
vec3 bumpN(vec3 N,vec3 P,float h){ vec3 dx=dFdx(P),dy=dFdy(P); float hx=dFdx(h),hy=dFdy(h); vec3 a=cross(dy,N),b=cross(N,dx); float d=dot(dx,a); return normalize(abs(d)*N-sign(d)*(hx*a+hy*b)); }
float I1(float x,float p,float h){ float k=floor(x/p); return k*2.*h+clamp(x-k*p-(p*.5-h),0.,2.*h); }
float pul(float x,float p,float h,float w){ return (I1(x+w*.5,p,h)-I1(x-w*.5,p,h))/w; }
float rect(vec2 p,vec2 c,vec2 h,vec2 w){ vec2 q=clamp((h-abs(p-c))/w+.5,0.,1.); return q.x*q.y; }
#endif
`;
// One material: a lit version and a version for the shadow maps. vert() can change position and normal before the model matrix.
export function mk({ vary = '', attrs = '', vert = '', frag, cut = '', uni = {}, side = T.FrontSide, trans, def = {}, a2c = false }) {
  const D = (NIGHT ? '#define NIGHT\n' : ''), u = { ...U, ...uni }, VS = D + CV + `${attrs} ${vary} varying vec3 vP,vN; void vert(inout vec3 p,inout vec3 n,inout mat4 M){ ${vert} }
  void main(){ vec3 p=position,n=normal; mat4 M=modelMatrix;
  #ifdef USE_INSTANCING
   M=M*instanceMatrix;
  #endif
  vert(p,n,M); vec4 w=M*vec4(p,1.); vP=w.xyz; vN=mat3(M)*(n/max(vec3(dot(M[0].xyz,M[0].xyz),dot(M[1].xyz,M[1].xyz),dot(M[2].xyz,M[2].xyz)),1e-9)); gl_Position=projectionMatrix*viewMatrix*w; }`;
  const m = new T.ShaderMaterial({ uniforms: u, vertexShader: VS, fragmentShader: D + '#define FRAG\n' + CV + vary + `varying vec3 vP,vN; ` + frag, side, defines: def, alphaToCoverage: a2c, ...(trans ? { transparent: true, depthWrite: false } : {}) });
  m.dm = new T.ShaderMaterial({ uniforms: u, vertexShader: VS, defines: def, fragmentShader: `precision highp float; uniform sampler2D uNs,uLeaf,uAds; ${vary} varying vec3 vP,vN; void main(){ ${cut} gl_FragColor=vec4(1.); }`, side: T.DoubleSide, colorWrite: false }); return m;
}
export const isNight = () => NIGHT;
