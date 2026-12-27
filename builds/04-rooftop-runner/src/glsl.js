import * as T from 'three';
const f = (v = null) => ({ value: v }), rad = Math.PI / 180, az = 27 * rad, el = 15 * rad;
export const ROOF = 3.9; // all roofs lie in this plane (metres above the rail)
export const SEC = { brick: [0, 480], tunnel: [480, 760], bridge: [760, 1160], avenue: [1160, 1440], square: [1440, 1720] }, L = 1720;
export const U = { uCam: f(new T.Vector3()), uSun: f(new T.Vector3(Math.sin(az) * Math.cos(el), Math.sin(el), -Math.cos(az) * Math.cos(el))), uSunC: f(new T.Vector3(8.6, 5.75, 3.25)), uTime: f(0), uNs: f(), uSky: f(), uSign: f(), uBill: f(), uEnv: f(), uEnvP: f(new T.Vector3()), uMir: f(), uMirM: f(new T.Matrix4()), uSh0: f(), uSh1: f(), uSh2: f(), uShM: f([new T.Matrix4(), new T.Matrix4(), new T.Matrix4()]), uLo: f(0), uClipY: f(-999), uTv: f(.5), uFog: f(.0021) };
export const CV = `
precision highp float; precision highp int; precision highp sampler2DShadow;
#define PI 3.14159265
#define LOOP ${L.toFixed(1)}
#define TA ${SEC.tunnel[0].toFixed(1)}
#define TS ${SEC.square[0].toFixed(1)}
#define TB ${SEC.tunnel[1].toFixed(1)}
uniform vec3 uCam,uSun,uSunC,uEnvP; uniform float uTime,uLo,uFog,uClipY,uTv; uniform sampler2D uNs,uSky,uSign,uBill,uMir; uniform samplerCube uEnv; uniform sampler2DShadow uSh0,uSh1,uSh2; uniform mat4 uShM[3],uMirM;
float h1(float n){ return fract(sin(n*127.1)*43758.5453); }
float h2(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
vec4 h4(vec2 p){ vec4 q=fract(vec4(p.xyxy)*vec4(.1031,.1030,.0973,.1099)); q+=dot(q,q.wzxy+33.33); return fract((q.xxyz+q.yzzw)*q.zywx); }
vec3 hazeC(vec3 d){ float c=max(dot(normalize(vec3(d.x,d.y*.5,d.z)),uSun),0.); return vec3(.50,.50,.53)+vec3(.50,.32,.15)*pow(c,3.)*.75+vec3(1.1,.72,.38)*pow(c,16.)*.5; }
float sOf(float z){ return mod(-z,LOOP); }
float inTun(float z,float k){ float s=sOf(z); return smoothstep(TA-k,TA+k,s)*smoothstep(TB+k,TB-k,s); }
// share of the line of sight that is outside the tunnel
float openPath(vec3 P){ float a=sOf(uCam.z),b=a+(uCam.z-P.z),lo=min(a,b),hi=max(a,b); float o=max(min(hi,TB)-max(lo,TA),0.)+max(min(hi,TB+LOOP)-max(lo,TA+LOOP),0.); return 1.-o/max(hi-lo,1e-3); }
float fogT(vec3 P){ vec3 r=P-uCam; float d=length(r); d=d*mix(.5,1.,openPath(P)); return exp(-pow(uFog*d*mix(1.,.55,smoothstep(10.,90.,P.y)),1.2)); }
vec3 fog(vec3 c,vec3 P){ vec3 d=normalize(P-uCam); return mix(hazeC(d)*mix(.55,1.,openPath(P)),c,fogT(P)); }

#ifdef FRAG
float ign(vec2 p){ return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715)))); }
float shT(sampler2DShadow s,vec3 c,float r,int n){ float a=ign(gl_FragCoord.xy)*6.2832,o=0.; for(int i=0;i<n;i++){ float k=sqrt((float(i)+.5)/float(n))*r,h=float(i)*2.39996+a; o+=texture(s,vec3(c.xy+vec2(cos(h),sin(h))*k,c.z)); } return o/float(n); }
bool inb(vec3 c){ return all(greaterThan(c.xy,vec2(.015)))&&all(lessThan(c.xy,vec2(.985)))&&c.z<1.; }
float shadow(vec3 P,vec3 N){ float nl=dot(N,uSun); if(nl<=-.15) return 0.; float t=inTun(P.z,.5); if(t>.99&&sOf(P.z)<TB-70.) return 0.; float k=1.6-clamp(nl,0.,1.); vec3 c=(uShM[0]*vec4(P+N*.03*k,1.)).xyz; if(uLo<.5&&inb(c)) return shT(uSh0,c,.0016,9);
  c=(uShM[1]*vec4(P+N*.10*k,1.)).xyz; if(inb(c)) return shT(uSh1,c,.0012,uLo>.5?3:7); c=(uShM[2]*vec4(P+N*.45*k,1.)).xyz; if(inb(c)) return shT(uSh2,c,.0008,4); return 1.; }
vec3 ambient(vec3 P,vec3 N){ float u=N.y*.5+.5,t=inTun(P.z,9.); vec3 s=mix(vec3(.50,.47,.47),vec3(.50,.66,.98),smoothstep(.35,1.,u)),g=vec3(.36,.27,.19); vec3 a=mix(g,s,smoothstep(0.,.75,u))*mix(.42,1.,smoothstep(-2.,16.,P.y)); a+=vec3(.42,.26,.13)*max(dot(N.xz,-normalize(uSun.xz)),0.)*.55; a+=vec3(.22,.17,.12)*max(-N.x,0.)*.35;
  float sq=smoothstep(TS-6.,TS+20.,sOf(P.z))*smoothstep(LOOP-4.,LOOP-50.,sOf(P.z)); a+=vec3(.60,.50,.44)*sq*smoothstep(10.,4.,P.y)*(.5+.5*smoothstep(4.,8.,abs(P.x))); // light of the screens
  if(t>0.){ vec3 q=vec3(-P.x*.05,1.,0.); float rg=.5+.5*cos(sOf(P.z)*6.28318/14.); float far=smoothstep(60.,0.,TB-sOf(P.z)); vec3 b=vec3(.76,.82,.85)*(.52+.95*max(dot(N,normalize(q))*.6+.4,0.))*(.78+.4*rg)+vec3(1.,.72,.42)*max(-N.z,0.)*far*.9; a=mix(a,b,t); } return a; }
vec3 envC(vec3 P,vec3 R,float l){ vec3 d=normalize(P+R*14.-uEnvP); return textureLod(uEnv,vec3(-d.x,d.yz),l).rgb; }
// V: from the camera to the point; er: strength of the reflection
vec3 lit(vec3 P,vec3 N,vec3 V,vec3 a,float r,float f0,float ao,float sh,float er){
  float nl=max(dot(N,uSun),0.),nv=max(-dot(N,V),.02); vec3 H=normalize(uSun-V); float nh=max(dot(N,H),0.),vh=max(dot(uSun,H),0.),r4=max(r*r*r*r,.0006),d=nh*nh*(r4-1.)+1.,F=f0+(1.-f0)*pow(1.-vh,5.),sp=min(r4/(PI*d*d),40.)*F*.25/max(mix(nl,1.,r)*mix(nv,1.,r),.08);
  vec3 c=a*(uSunC*nl*sh*.60+ambient(P,N)*ao)+uSunC*nl*sh*sp; float Fe=f0+(max(1.-r,f0)-f0)*pow(1.-nv,5.); if(er>0.&&uLo<.5) c+=envC(P,reflect(V,N),r*6.)*Fe*er*ao; return c; }
vec3 bumpN(vec3 N,vec3 P,float h){ vec3 dx=dFdx(P),dy=dFdy(P); float hx=dFdx(h),hy=dFdy(h); vec3 a=cross(dy,N),b=cross(N,dx); float d=dot(dx,a); return normalize(abs(d)*N-sign(d)*(hx*a+hy*b)); }
float I1(float x,float p,float h){ float k=floor(x/p); return k*2.*h+clamp(x-k*p-(p*.5-h),0.,2.*h); }
float pul(float x,float p,float h,float w){ return (I1(x+w*.5,p,h)-I1(x-w*.5,p,h))/w; } // filtered row of bars: period p, half width h
float rect(vec2 p,vec2 c,vec2 h,vec2 w){ vec2 q=clamp((h-abs(p-c))/w+.5,0.,1.); return q.x*q.y; }
vec4 ns(vec2 u){ return texture2D(uNs,u); }
vec4 atl(vec4 r,vec2 q){ return texture2D(uSign,vec2((r.x+q.x*r.z)/2048.,1.-(r.y+(1.-q.y)*r.w)/2048.)); } // r: x y w h in pixels
#endif
`;
export const C = '\n#define FRAG\n' + CV;
// One material: a lit version and a version for the shadow maps. vert() can change position and normal before the model matrix.
export function mk({ vary = '', attrs = '', vert = '', frag, cut = '', uni = {}, side = T.FrontSide, trans, blend, shadowSide = T.DoubleSide }) {
  const u = { ...U, ...uni }, VS = CV + `${attrs} ${vary} varying vec3 vP,vN; ${vert.includes('void vert') ? vert : `void vert(inout vec3 p,inout vec3 n,inout mat4 M){ ${vert} }`}
  void main(){ vec3 p=position,n=normal; mat4 M=modelMatrix;
  #ifdef USE_INSTANCING
   M=M*instanceMatrix;
  #endif
  vert(p,n,M); vec4 w=M*vec4(p,1.); vP=w.xyz; vN=mat3(M)*(n/max(vec3(dot(M[0].xyz,M[0].xyz),dot(M[1].xyz,M[1].xyz),dot(M[2].xyz,M[2].xyz)),1e-9)); gl_Position=projectionMatrix*viewMatrix*w; }`;
  const m = new T.ShaderMaterial({ uniforms: u, vertexShader: VS, fragmentShader: C + vary + `varying vec3 vP,vN; ` + frag, side, ...(trans ? { transparent: true, depthWrite: false } : {}), ...(blend || {}) });
  m.dm = new T.ShaderMaterial({ uniforms: u, vertexShader: VS, fragmentShader: `precision highp float; uniform sampler2D uNs; ${cut.head || ''} ${vary} varying vec3 vP,vN; void main(){ ${cut.body || cut} gl_FragColor=vec4(1.); }`, side: shadowSide, colorWrite: false }); return m;
}
