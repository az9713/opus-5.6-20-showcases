import * as T from 'three';
const f = (v = null) => ({ value: v });
export const U = { uCam: f(new T.Vector3()), uSun: f(new T.Vector3(.17, .56, -.81).normalize()), uSunC: f(new T.Vector3(6.1, 5.2, 3.85)), uTime: f(0), uNs: f(), uEnv: f(), uEnvP: f(new T.Vector3()), uSh0: f(), uSh1: f(), uSh2: f(), uShM: f([new T.Matrix4(), new T.Matrix4(), new T.Matrix4()]), uLo: f(0), uFog: f(.00108), uDec: f(), uAds: f(), uFlash: f(new T.Vector4(0, 0, 0, 0)), uSoft: f(1) };
export const CV = `
precision highp float; precision highp int; precision highp sampler2DShadow;
#define PI 3.14159265
uniform vec3 uCam,uSun,uSunC,uEnvP; uniform float uTime,uLo,uFog,uSoft; uniform vec4 uFlash; uniform sampler2D uNs,uDec,uAds; uniform samplerCube uEnv; uniform sampler2DShadow uSh0,uSh1,uSh2; uniform mat4 uShM[3];
float h1(float n){ return fract(sin(n*127.1)*43758.5453); }
float h2(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
vec4 h4(vec2 p){ vec4 q=fract(vec4(p.xyxy)*vec4(.1031,.1030,.0973,.1099)); q+=dot(q,q.wzxy+33.33); return fract((q.xxyz+q.yzzw)*q.zywx); }
vec3 skyBase(vec3 d){ float u=max(d.y,0.),c=max(dot(d,uSun),0.); vec3 col=mix(vec3(.86,.89,.92),vec3(.17,.33,.64),1.-exp(-u*2.1)); float g=pow(c,5.)*.42+pow(c,24.)*.75; return col+vec3(1.,.86,.64)*g; }
vec3 hazeC(vec3 d){ return skyBase(normalize(vec3(d.x,max(d.y*.35,.03),d.z)))*vec3(.80,.82,.85); }
float fogT(vec3 P){ vec3 r=P-uCam; float L=length(r),k=.0026; float a=exp(-max(uCam.y-30.,0.)*k),dy=r.y*k; float q=abs(dy)>1e-3?(1.-exp(-dy))/dy:1.; return exp(-pow(uFog*L*a*q,1.15)); }
vec3 fog(vec3 c,vec3 P){ return mix(hazeC(normalize(P-uCam)),c,fogT(P)); }

#ifdef FRAG
float ign(vec2 p){ return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715)))); }
float shT(sampler2DShadow s,vec3 c,float r,int n){ float a=ign(gl_FragCoord.xy)*6.2832,o=0.; for(int i=0;i<n;i++){ float k=sqrt((float(i)+.5)/float(n))*r,h=float(i)*2.39996+a; o+=texture(s,vec3(c.xy+vec2(cos(h),sin(h))*k,c.z)); } return o/float(n); }
bool inb(vec3 c){ return all(greaterThan(c.xy,vec2(.015)))&&all(lessThan(c.xy,vec2(.985)))&&c.z<1.; }
float shadow(vec3 P,vec3 N){ float nl=dot(N,uSun); if(nl<=-.15) return 0.; float k=1.5-clamp(nl,0.,1.); vec3 c=(uShM[0]*vec4(P+N*.07*k,1.)).xyz; if(uLo<.5&&inb(c)) return shT(uSh0,c,.0030,9);
  c=(uShM[1]*vec4(P+N*.22*k,1.)).xyz; if(inb(c)) return shT(uSh1,c,.0016,7); c=(uShM[2]*vec4(P+N*.9*k,1.)).xyz; if(inb(c)) return shT(uSh2,c,.0008,4); return 1.; }
vec3 ambient(vec3 P,vec3 N){ float o=mix(.34,.92,smoothstep(-8.,85.,P.y)),u=N.y*.5+.5; vec3 s=mix(vec3(.60,.60,.62),vec3(.86,1.06,1.42),smoothstep(.35,1.,u)); vec3 g=vec3(.50,.43,.35); vec3 a=mix(g,s,smoothstep(0.,.75,u))*o; a+=vec3(.30,.24,.17)*max(dot(N.xz,-normalize(uSun.xz)),0.)*.8*o; return a*.92; }
vec3 envC(vec3 P,vec3 R,float l){ float tx=R.x>0.?(15.-(P.x-uEnvP.x))/max(R.x,1e-3):(-15.-(P.x-uEnvP.x))/min(R.x,-1e-3); float t=clamp(max(tx,8.),8.,260.); vec3 d=P+R*t-uEnvP; return textureLod(uEnv,vec3(-d.x,d.yz),l).rgb; }
// V: from the camera to the point
vec3 lit(vec3 P,vec3 N,vec3 V,vec3 a,float r,float f0,float ao,float sh,float er){
  float nl=max(dot(N,uSun),0.),nv=max(-dot(N,V),.02); vec3 H=normalize(uSun-V); float nh=max(dot(N,H),0.),vh=max(dot(uSun,H),0.),r4=r*r*r*r; r4=max(r4,.0004); float d=nh*nh*(r4-1.)+1.; float F=f0+(1.-f0)*pow(1.-vh,5.); float sp=min(r4/(PI*d*d),60.)*F*.25/max(mix(nl,1.,r)*mix(nv,1.,r),.08);
  vec3 c=a*(uSunC*nl*sh*.62+ambient(P,N)*ao)+uSunC*nl*sh*sp;
  float Fe=f0+(max(1.-r,f0)-f0)*pow(1.-nv,5.); if(er>0.) c+=envC(P,reflect(V,N),r*6.)*Fe*er*ao;
  vec3 q=uFlash.xyz-P; float L=length(q); c+=a*vec3(1.,.52,.2)*uFlash.w*max(dot(N,q/L)*.8+.2,0.)/(1.+L*L*.012); return c; }
vec3 bumpN(vec3 N,vec3 P,float h){ vec3 dx=dFdx(P),dy=dFdy(P); float hx=dFdx(h),hy=dFdy(h); vec3 a=cross(dy,N),b=cross(N,dx); float d=dot(dx,a); return normalize(abs(d)*N-sign(d)*(hx*a+hy*b)); }
float I1(float x,float p,float h){ float k=floor(x/p); return k*2.*h+clamp(x-k*p-(p*.5-h),0.,2.*h); }
float pul(float x,float p,float h,float w){ return (I1(x+w*.5,p,h)-I1(x-w*.5,p,h))/w; }
float rect(vec2 p,vec2 c,vec2 h,vec2 w){ vec2 q=clamp((h-abs(p-c))/w+.5,0.,1.); return q.x*q.y; }
vec4 ns(vec2 u){ return texture2D(uNs,u); }
#endif
`;
export const C = '\n#define FRAG\n' + CV;
// One material: a lit version and a version for the shadow maps. vert() can change position and normal before the model matrix.
export function mk({ vary = '', attrs = '', vert = '', frag, cut = '', uni = {}, side = T.FrontSide, trans, blend }) {
  const u = { ...U, ...uni }, VS = CV + `${attrs} ${vary} varying vec3 vP,vN; ${vert.includes('void vert') ? vert : `void vert(inout vec3 p,inout vec3 n,inout mat4 M){ ${vert} }`}
  void main(){ vec3 p=position,n=normal; mat4 M=modelMatrix;
  #ifdef USE_INSTANCING
   M=M*instanceMatrix;
  #endif
  vert(p,n,M); vec4 w=M*vec4(p,1.); vP=w.xyz; vN=mat3(M)*(n/max(vec3(dot(M[0].xyz,M[0].xyz),dot(M[1].xyz,M[1].xyz),dot(M[2].xyz,M[2].xyz)),1e-9)); gl_Position=projectionMatrix*viewMatrix*w; }`;
  const m = new T.ShaderMaterial({ uniforms: u, vertexShader: VS, fragmentShader: C + vary + `varying vec3 vP,vN; ` + frag, side, ...(trans ? { transparent: true, depthWrite: false } : {}), ...(blend || {}) });
  m.dm = new T.ShaderMaterial({ uniforms: u, vertexShader: VS, fragmentShader: `precision highp float; uniform sampler2D uNs,uDec; ${vary} varying vec3 vP,vN; void main(){ ${cut} gl_FragColor=vec4(1.); }`, side: T.DoubleSide, colorWrite: false }); return m;
}
