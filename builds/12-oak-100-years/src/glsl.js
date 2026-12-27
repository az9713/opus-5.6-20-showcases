export const COMMON = `
precision highp float; precision highp int; precision highp sampler2D;
uniform sampler2D uN,uSh; uniform mat4 uShM; uniform int uPass;
uniform float uT,uSeed,uAge,uWind,uSnow,uWet,uFlash,uCl,uFogD,uFogH,uHalo,uDisc,uCover,uStorm,uStars,uShB,uShTex,uGrass,uDry,uGold,uFresh,uFlower,uTrunkR,uMossy,uGlowW,uMistK;
uniform vec3 uEye,uL,uSun,uSunC,uZen,uHor,uGlow,uAmbT,uAmbB,uCloudL,uCloudD,uFogC;
#define PI 3.14159265
float sat(float x){ return clamp(x,0.,1.); }
float h11(float p){ p=fract(p*.1031); p*=p+33.33; p*=p+p; return fract(p); }
float h21(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
vec3 h13(float p){ vec3 q=fract(vec3(p)*vec3(.1031,.1030,.0973)); q+=dot(q,q.yzx+33.33); return fract((q.xxy+q.yzz)*q.zyx); }
vec4 h14(float p){ vec4 q=fract(vec4(p)*vec4(.1031,.1030,.0973,.1099)); q+=dot(q,q.wzxy+33.33); return fract((q.xxyz+q.yzzw)*q.zywx); }
vec4 n2(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return textureLod(uN,(i+f+.5)/256.,0.); }
float vn(vec2 p){ ivec2 i=ivec2(floor(p)); vec2 f=fract(p); f=f*f*f*(f*(f*6.-15.)+10.); float a=texelFetch(uN,i&255,0).b,b=texelFetch(uN,(i+ivec2(1,0))&255,0).b,c=texelFetch(uN,(i+ivec2(0,1))&255,0).b,d=texelFetch(uN,(i+1)&255,0).b; return mix(mix(a,b,f.x),mix(c,d,f.x),f.y); }
float n3(vec3 p){ vec3 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); vec2 r=textureLod(uN,(i.xy+vec2(37.,239.)*i.z+f.xy+.5)/256.,0.).yx; return mix(r.x,r.y,f.z); }
float fbm(vec2 p,int o){ float s=0.,a=.5; mat2 m=mat2(1.6,1.2,-1.2,1.6); for(int i=0;i<o;i++){ s+=a*n2(p).b; p=m*p+7.3; a*=.5; } return s; }
float hills(vec2 q){ float r=length(q),a=atan(q.x,-q.y); return (.42*sin(q.x*.045+1.3)*sin(q.y*.05+.4)+.16*sin(q.x*.11+q.y*.07)-.19)*smoothstep(3.,25.,r)-1.1*(1.-exp(-r*r/900.))+smoothstep(85.,270.,r)*(17.+9.*sin(a*3.+.6)+5.*sin(a*7.+2.)+2.5*sin(a*17.)); }
#define A2 vec2(-.62,2.12)
// wind in the trunk and the branches: one smooth field of the rest position, so wood and leaves stay together
vec3 windOff(vec3 p,float fl){ float h=max(p.y,0.),T=uT; float g=.62+.38*sin(T*.83+p.x*.10)+.22*sin(T*1.9+p.x*.22+p.z*.17); float s=uWind*g*.0085*h*h/(1.+h*.06); vec3 d=vec3(s,0.,s*.22);
  vec3 q=vec3(p.x*.42-T*1.25,p.y*.5,p.z*.45+T*.4); d+=uWind*min(fl,1.6)*vec3(.17*sin(q.x*2.+q.y*1.7+q.z)+.09*sin(q.x*4.3+q.z*2.),.13*sin(q.x*2.7+q.z*1.9+1.)+.07*sin(q.x*5.7+q.y*3.),.12*sin(q.x*1.7+q.y*2.3+2.)); d.y-=dot(d.xz,d.xz)/(2.*max(h,.6)); return d; }
// sky -----------------------------------------------------------
vec3 skyBase(vec3 d){ float y=max(d.y,0.); vec3 c=mix(uHor,uZen,1.-exp(-y*4.2)); float m=max(dot(d,uSun),0.); c+=uGlow*(pow(m,5.)*.28*uGlowW+pow(m,32.)*.55+pow(m,220.)*1.3)*uHalo; return c; }
float cloudD(vec2 p,int o){ vec2 w=n2(p*.7+uCl*.3).ba-.5; return fbm(p+w*.9+vec2(uCl,uCl*.22),o); }
vec3 sky(vec3 d){ vec3 c=skyBase(d); float m=max(dot(d,uSun),0.);
  if(uStars>0.){ vec3 q=d*170.; vec3 i=floor(q); vec3 r=h13(dot(i,vec3(1.,157.,113.))); float s=smoothstep(.985,1.,r.x)*smoothstep(.5,.1,length(fract(q)-.5)); c+=s*uStars*vec3(.8,.9,1.)*r.y*.5; }
  float disc=smoothstep(.99982,.99991,dot(d,uSun)); 
  if(d.y>-.02){ float k=1./(max(d.y,0.)+.10); vec2 p=d.xz*k*.95; float n=cloudD(p,6); vec2 sd=normalize(uSun.xz+1e-4)*.13; float n2_=cloudD(p+sd,4); float a=smoothstep(uCover,uCover+.24,n); float lit=sat(.5+(n-n2_)*3.4); float thick=smoothstep(uCover+.02,uCover+.42,n); vec3 cc=mix(uCloudL,uCloudD,sat(thick*.95+.25-lit*.55)); cc+=uGlow*pow(m,7.)*(1.-thick)*.8*uHalo;
    if(uStorm>0.){ float n4=cloudD(p*2.1+3.,5); cc=mix(uCloudD,uCloudL,smoothstep(.30,.72,n*.55+n4*.45+(n-n2_)*.9)); a=mix(a,1.,uStorm); }
    cc*=1.+uFlash*3.5*(.35+n); float hz=smoothstep(-.01,.13,d.y); c=mix(c,cc,a*hz*.92); disc*=1.-a*.93; }
  c+=uSunC*disc*uDisc; return c; }
float hgF(float m){ return pow(m,4.)*.55+pow(m,24.)*.9; }
vec3 fog(vec3 c,vec3 p){ vec3 v=p-uEye; float d=length(v); vec3 r=v/max(d,1e-4); float a=(p.y-uEye.y)/uFogH; float k=exp(-max(uEye.y,-2.)/uFogH)*(abs(a)<1e-3?1.:(1.-exp(-clamp(a,-20.,20.)))/a); float od=uFogD*d*k; 
  if(uMistK>0.){ vec2 q=p.xz*.045+vec2(uT*.03,0.); od*=mix(1.,.35+1.3*n2(q).b,uMistK*smoothstep(6.,30.,d)); }
  float f=1.-exp(-od); float m=max(dot(r,uSun),0.); vec3 fc=uFogC+uGlow*hgF(m)*uHalo*.62; fc*=1.+uFlash*1.6; return mix(c,fc,f); }
// light ---------------------------------------------------------
float ign(vec2 p){ return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715)))); }
#ifdef FS
float shadow(vec3 p,vec3 n){ if(uPass==1) return 1.; vec3 q=p+n*uShB*2.2+uL*uShB*1.5; vec4 s=uShM*vec4(q,1.); vec3 c=s.xyz*.5+.5; if(any(lessThan(c.xy,vec2(.004)))||any(greaterThan(c.xy,vec2(.996)))||c.z>1.) return 1.; float a=(ign(gl_FragCoord.xy)+uSeed)*6.2832; vec2 o=vec2(cos(a),sin(a))*uShTex*1.1; float z=c.z-.0002; return (step(z,texture2D(uSh,c.xy+o).r)+step(z,texture2D(uSh,c.xy-o).r))*.5; }
#endif
vec3 amb(vec3 n){ return mix(uAmbB,uAmbT,n.y*.5+.5)*(1.+uFlash*3.6); }
const vec3 FL=vec3(-.35,.62,-.70);
vec3 flashL(vec3 n){ return vec3(.62,.72,1.)*uFlash*(max(dot(n,FL),0.)*2.2+.12); }
#ifdef FS
vec3 bump(vec3 p,vec3 n,float h){ vec3 dx=dFdx(p),dy=dFdy(p); float hx=dFdx(h),hy=dFdy(h); vec3 r1=cross(dy,n),r2=cross(n,dx); float det=dot(dx,r1); vec3 g=sign(det)*(hx*r1+hy*r2); return normalize(abs(det)*n-g+1e-12*n); }
#endif
float ggx(vec3 n,vec3 v,vec3 l,float r){ vec3 h=normalize(v+l); float a=r*r,a2=a*a,nh=max(dot(n,h),0.),q=nh*nh*(a2-1.)+1.; float f=.04+.96*pow(1.-max(dot(v,h),0.),5.); return min(a2/(PI*q*q)*f*.25/max(.1,max(dot(n,l),0.)*max(dot(n,v),0.)+.05),20.)*max(dot(n,l),0.); }
// ground --------------------------------------------------------
float soilMask(vec2 q){ float r=length(q*vec2(1.,1.15)); float s=(1.-smoothstep(.42,.95,r+.35*(vn(q*4.)-.5)))*(1.-smoothstep(1.,7.,uAge)); float t=(1.-smoothstep(uTrunkR*1.3+.05,uTrunkR*2.6+.35,length(q)+.4*(vn(q*2.7)-.5)))*smoothstep(12.,35.,uAge)*.85; return max(s,t); }
float mossM(vec2 q){ float a=smoothstep(.52,.62,vn(q*7.+5.6)*.7+vn(q*19.)*.3+.10*smoothstep(.25,.8,length(q)))*smoothstep(.022,.06,length((q-vec2(.004,-.004))*vec2(1.,1.3)))*(1.-smoothstep(.6,1.2,length(q)))*(1.-smoothstep(2.,9.,uAge)); float d=length((q-A2)*vec2(1.,.8)); float b=(1.-smoothstep(.55,1.5,d+.5*(vn(q*3.)-.5)))*uMossy; return max(a,b); }
float micro(vec2 q){ float r=length(q); float near=1.-smoothstep(1.2,3.4,min(r,length(q-A2)+.4)); if(near<=0.) return 0.; float s=vn(q*13.)*.022; float b=abs(vn(q*42.+vn(q*21.)*1.7)*2.-1.); s+=(1.-b*b)*.0095; b=abs(vn(q*108.+9.)*2.-1.); s+=(1.-b*b)*.0032; s+=vn(q*260.)*.0011; s-=.022; float m=mossM(q); s=mix(s,s*.45+m*.010+m*.010*vn(q*34.)+m*.004*vn(q*90.),m); float e=smoothstep(.012,.05,min(length(q-vec2(.004,0.)),length(q-A2))); return near*mix(-.0045,s,e); }
float poolM(vec2 q){ float w=n2(q*vec2(.17,.34)+2.).b*.65+n2(q*vec2(.6,1.1)).b*.35+.16*exp(-dot((q-vec2(.6,6.2))/vec2(6.5,2.2),(q-vec2(.6,6.2))/vec2(6.5,2.2)))+.07*exp(-dot((q-vec2(-5.,2.))/vec2(4.,1.2),(q-vec2(-5.,2.))/vec2(4.,1.2))),r=length(q); return smoothstep(.52,.56,w)*uWet*(1.-smoothstep(38.,55.,r))*smoothstep(uTrunkR*2.,uTrunkR*2.+1.2,r)*smoothstep(12.,20.,uAge); }
float snowH(vec2 q){ return uSnow*(.10+.05*n2(q*.35).b+.03*n2(q*1.7).b); }
float gH(vec2 q){ return hills(q)+micro(q)+snowH(q)*smoothstep(uTrunkR*.9,uTrunkR*2.2+.2,length(q)); }
`;
export const FSQ = `void main(){ gl_Position=vec4(position.xy,0.,1.); }`;
export const OUT = `if(uPass==1){ gl_FragColor=vec4(1.); return; }`;
