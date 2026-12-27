import * as T from 'three';
const f = v => ({ value: v }), v3 = () => f(new T.Vector3()), m4 = () => f(new T.Matrix4());
export const NL = 8;
export const U = { uTime: f(0), uD0: f(null), uD1: f(null), uD2: f(null), uS0: f(null), uS1: f(null), uS2: f(null), uTexel: v3(), uChop: f(1), uFoamJ: f(.71), uHB: f(null), uShipInv: m4(), uShip: m4(), uShipDir: f(new T.Vector4()), uWk: f(new T.Vector4()), uF0: f(null), uF1: f(null), uFC: f(new T.Vector2()),
  uCam: v3(), uRes: f(new T.Vector2()), uNz: f(null), uLace: f(null), uEnv: f(null), uProf: f(null), uKey: v3(), uKeyC: v3(), uMoon: v3(), uMoonC: v3(), uAmb: v3(), uHaze: v3(), uFog: f(1), uSky: f(1), uCov: f(.5), uFlash: f(0), uFlashD: v3(), uMtnY: f(0), uMtnO: f(new T.Vector2()), uSh: f(null), uShM: m4(), uShA: f(null), uShAM: m4(), uAmbD: v3(), uLP: f(Array.from({ length: NL }, () => new T.Vector3())), uLC: f(Array.from({ length: NL }, () => new T.Vector3())), uLamp: f(1), uWet: f(1), uSail: f(1), uBelly: f(1), uSeed: f(0), uTile: f(0), uDbg: f(0) };
export const HEAD = `precision highp float; precision highp int; precision highp sampler2D; precision highp sampler2DShadow;\n#define PI 3.14159265\n`;
export const WAVES = `uniform sampler2D uD0,uD1,uD2,uS0,uS1,uS2; uniform vec3 uTexel; uniform float uFoamJ;
const vec3 LS=vec3(389.,67.3,12.1);
vec3 dispLod(vec2 p,float sp){ vec3 l=max(log2(sp/uTexel),0.); vec3 d=textureLod(uD0,p/LS.x,l.x).xyz+textureLod(uD1,p/LS.y,l.y).xyz; if(l.z<7.) d+=textureLod(uD2,p/LS.z,l.z).xyz; return d; }
`;
export const HULL = `uniform sampler2D uHB; uniform mat4 uShipInv,uShip;
float halfB(float x,float y){ return textureLod(uHB,vec2((x+24.)/48.,(y+4.)/16.),0.).r; }
`;
export const COMMON = HEAD + `
uniform float uTime,uFog,uSky,uCov,uFlash,uMtnY,uLamp,uWet,uSeed; uniform vec3 uCam,uKey,uKeyC,uMoon,uMoonC,uAmb,uHaze,uFlashD,uAmbD; uniform vec2 uRes,uMtnO; uniform sampler2D uNz,uLace,uEnv,uProf; uniform sampler2DShadow uSh,uShA; uniform mat4 uShM,uShAM; uniform vec3 uLP[${NL}],uLC[${NL}];
float h1(float n){ return fract(sin(n*127.1)*43758.5453); } float h2(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
vec3 env(vec3 d,float lod){ return textureLod(uEnv,vec2(atan(d.z,d.x)/(2.*PI)+.5,sqrt(clamp(d.y,0.,1.))*.98+.01),lod).rgb; }
float profile(float az){ return textureLod(uProf,vec2(az/(2.*PI)+.5+uMtnY,.5),0.).r; }
// clouds: x = density, y = light edge
float cl(vec2 q,float t){ vec2 w=textureLod(uNz,q*.021+t*.0006,0.).rg-.5; float a=textureLod(uNz,q*.034+w*.10+vec2(t*.0011,t*.0004),0.).r; float b=textureLod(uNz,q*.113+w*.23+vec2(t*.0019,-t*.0006)+.37,0.).r; float c=textureLod(uNz,q*.39+w*.3+vec2(t*.003,0.),0.).r; return a*.60+b*.28+c*.12; }
vec3 skyc(vec3 d,float disc){ d.y=max(d.y,0.); float mu=dot(d,uMoon); vec2 q=d.xz/(d.y+.20)*4.2; float t=uTime*2.2+uSeed; vec2 mq=uMoon.xz/(uMoon.y+.20)*4.2; vec2 to=mq-q; to/=max(length(to),1.);
  float n=cl(q,t),n2=cl(q+to*.85,t),n3=cl(q*.45+31.,t*1.4); float dens=smoothstep(uCov-.20,uCov+.17,n), big=smoothstep(.30,.62,n3); float rim=clamp((n-n2)*3.2+.35,0.,1.3);
  float ang=acos(clamp(mu,-1.,1.)); float gl=exp(-ang*5.2)*1.25+exp(-ang*2.1)*.55; vec3 lit=uMoonC*(gl*(.35+1.0*rim)*mix(1.,.42,dens)*(.45+.75*big));
  vec3 base=uAmb*mix(.55,1.25,rim)*mix(1.15,.5,dens*(1.-.5*big))*(.55+.75*big); vec3 c=base+lit*.30; c+=uMoonC*exp(-ang*22.)*.42*(1.-dens*.55);
  float dk=smoothstep(.0238,.0210,ang); c+=disc*dk*uMoonC*(3.6+1.2*textureLod(uNz,d.xz*3.1,0.).r)*(1.-dens*.45);
  float f=max(dot(d,uFlashD),0.); c+=vec3(.62,.74,1.)*uFlash*(pow(f,7.)*.20+pow(f,60.)*.55+.012)*(.25+1.5*n*n*2.); 
  c=mix(c,uHaze*(1.+2.2*gl*.45),exp(-d.y*7.5)*.86); return c*uSky; }
vec3 hazeC(vec3 d){ vec3 e=normalize(vec3(d.x,.13,d.z)); float mu=max(dot(e,uMoon),0.); float f=max(dot(e,uFlashD),0.); return (uHaze*(1.+1.1*pow(mu,6.))+uAmb*.18+vec3(.62,.74,1.)*uFlash*(.012+.09*pow(f,6.)))*uSky; }
vec3 fog(vec3 c,vec3 P){ vec3 v=P-uCam; float L=length(v); float w=textureLod(uNz,P.xz*.0009+uTime*.0012,0.).r; float k=1.-exp(-L*uFog*.00052*(.55+.9*w)*mix(1.,.45,clamp((P.y-20.)/160.,0.,1.))); return mix(c,hazeC(v/L),k); }
float sh4(sampler2DShadow s,vec3 c,float r){ float o=0.; for(int i=0;i<6;i++){ float a=float(i)*2.4+h2(gl_FragCoord.xy+uSeed)*6.28,q=sqrt((float(i)+.5)/6.)*r; o+=texture(s,vec3(c.xy+vec2(cos(a),sin(a))*q,c.z)); } return o/6.; }
float shKey(vec3 P,vec3 N){ vec4 c=uShM*vec4(P+N*.05,1.); vec3 q=c.xyz*.5+.5; if(max(abs(q.x-.5),abs(q.y-.5))>.495) return 1.; return sh4(uSh,q-vec3(0,0,.0010),.0011); }
float shAmb(vec3 P,vec3 N,float r){ vec4 c=uShAM*vec4(P+N*.08,1.); vec3 q=c.xyz*.5+.5; if(max(abs(q.x-.5),abs(q.y-.5))>.495) return 1.; return sh4(uShA,q-vec3(0,0,.0014),r); }
float ggx(float nh,float a){ float a2=a*a,d=nh*nh*(a2-1.)+1.; return a2/(PI*d*d); }
float spec(vec3 N,vec3 V,vec3 L,float a){ vec3 H=normalize(V+L); float nl=max(dot(N,L),0.),nv=max(dot(N,V),.02),k=a*.5; return ggx(max(dot(N,H),0.),a)*nl/(4.*(nl*(1.-k)+k)*(nv*(1.-k)+k))*1.; }
vec3 amb(vec3 N){ float u=N.y*.5+.5; vec3 g=uAmb*vec3(.35,.45,.5); return (mix(g,uAmb*1.5+uMoonC*.045,u)+vec3(.6,.72,1.)*uFlash*.05)*uSky; }
vec3 lamps(vec3 P,vec3 N,vec3 V,vec3 alb,float a,float F0,float wrap){ vec3 o=vec3(0.); for(int i=0;i<${NL};i++){ vec3 l=uLP[i]-P; float d2=dot(l,l); if(d2>900.) continue; float d=sqrt(d2); l/=d; float at=uLamp/(d2+.18)*smoothstep(900.,300.,d2); float nl=(dot(N,l)+wrap)/(1.+wrap); if(nl<=0.) continue; o+=uLC[i]*at*(alb*nl/PI+F0*spec(N,V,l,a)*6.); } return o; }
vec3 lit(vec3 P,vec3 N,vec3 V,vec3 alb,float ro,float F0,float ao){ float a=ro*ro; float s=shKey(P,N); float nl=max(dot(N,uKey),0.); float va=mix(.22,1.,shAmb(P,N,.006))*ao; vec3 o=uKeyC*s*(alb*nl/PI+F0*5.*spec(N,V,uKey,max(a,.03))); o+=alb*amb(N)*va; vec3 R=reflect(-V,N); float fr=F0+(1.-F0)*pow(1.-max(dot(N,V),0.),5.)*(1.-ro); vec3 e=R.y>0.?env(R,2.+ro*6.):uAmb*.12*uSky; o+=e*fr*va*mix(.5,1.,s); o+=lamps(P,N,V,alb,max(a,.05),F0,0.)*ao; return o; }
vec3 bump(vec3 P,vec3 N,float h){ vec3 sx=dFdx(P),sy=dFdy(P); vec3 r1=cross(sy,N),r2=cross(N,sx); float det=dot(sx,r1); vec3 g=sign(det)*(dFdx(h)*r1+dFdy(h)*r2); return normalize(abs(det)*N-g+1e-12); }
`;
export const VCOMMON = COMMON.replace(/vec3 bump\(.*\n/, '').replace(/gl_FragCoord\.xy/g, 'vec2(3.)');
