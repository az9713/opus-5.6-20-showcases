import { WATER_SRC, WATER_UNIFORMS } from './water.js';
// Shared shader code: uniforms, the water function, sky lookup, canyon light.
export const COMMON = `
precision highp float; precision highp int;
#define PI 3.14159265
${WATER_UNIFORMS.map(n => `uniform float ${n};`).join('')}
uniform vec2 uO,uD; uniform vec3 uCam,uSun; uniform float uUnder,uCamT,uCamWet,uGlow;
uniform sampler2D uNoise,uFoam,uStreak,uWN,uSky;
uniform vec2 uRes;
const float SEA=40.0;
const vec3 SIGMA=vec3(0.150,0.0270,0.0185);
const vec3 SUNC=vec3(1.0,0.90,0.74);
${WATER_SRC}
vec2 toTS(vec2 p){ p-=uO; return vec2(dot(p,uD),dot(p,vec2(-uD.y,uD.x))); }
vec2 toXZ(float t,float s){ return uO+uD*t+vec2(-uD.y,uD.x)*s; }
float hash1(float n){ return fract(sin(n*127.1)*43758.5453); }
vec3 hash3(float n){ return fract(sin(vec3(n,n+17.3,n+41.7)*vec3(127.1,269.5,113.5))*43758.5453); }
vec3 sky(vec3 d,float lod){ vec2 uv=vec2(atan(d.x,-d.z)/(2.0*PI)+0.5,acos(clamp(d.y,-1.0,1.0))/PI); return textureLod(uSky,uv,lod).rgb; }
// colour of a lit water wall at height y, seen from the air
vec3 wallTint(float y){ float h=clamp(y/SEA,0.0,1.0); return mix(mix(vec3(0.002,0.060,0.105),vec3(0.006,0.235,0.300),smoothstep(0.0,0.6,h)),vec3(0.10,0.62,0.62),smoothstep(0.5,1.0,h)); }
// light that water scatters toward the eye along direction d (camera in the water)
vec3 waterGlow(vec3 d,float depth){
  float c=max(dot(d,uSun),0.0);
  float up=d.y*0.5+0.5;
  vec3 b=mix(vec3(0.001,0.020,0.036),vec3(0.002,0.070,0.115),smoothstep(0.20,0.85,up));
  b+=vec3(0.004,0.36,0.34)*pow(c,7.0)*0.95+vec3(0.10,0.62,0.55)*pow(c,30.0)*0.45;
  return b*mix(1.0,0.55,clamp(depth/60.0,0.0,1.0));
}
vec3 envCol(vec3 P,vec3 R,float lod){
  if(uUnder>0.5){ vec3 g=waterGlow(R,SEA-P.y); return R.y>0.55?mix(g,sky(R,lod)*vec3(0.35,0.9,0.95),0.45):g; }
  vec2 ts=toTS(P.xz); float rs=dot(R.xz,vec2(-uD.y,uD.x));
  float w=(uW+2.0-sign(rs)*ts.y)/max(abs(rs),0.02);
  float y=P.y+R.y*max(w,0.0);
  return mix(wallTint(y),sky(R,lod),smoothstep(33.0,43.0,y));
}
float caustic(vec2 p){ float a=texture(uWN,p*0.045+uTime*vec2(0.011,0.007)).b,b=texture(uWN,p*0.053-uTime*vec2(0.009,0.012)+0.37).b; float c=1.0-abs(a-b)*5.0; c=clamp(c,0.0,1.0); return c*c*c*c*c; }
uniform sampler2D uShadow; uniform mat4 uShadowM;
float shadow(vec3 P){
  vec4 q=uShadowM*vec4(P,1.0); vec3 c=q.xyz*0.5+0.5; if(any(lessThan(c.xy,vec2(0.0)))||any(greaterThan(c.xy,vec2(1.0)))) return 1.0;
  float s=0.0; for(int i=0;i<4;i++){ vec2 o=vec2(float(i&1)-0.5,float(i>>1)-0.5)*0.0011; s+=step(c.z-0.0022,textureLod(uShadow,c.xy+o,0.0).r); }
  return s*0.25;
}
// light for solid things. wet: 0 dry .. 1 water film
vec3 shade(vec3 P,vec3 N,vec3 V,vec3 alb,float rough,float wet,float ao){
  vec2 ts=toTS(P.xz); float inside=uUnder>0.5?1.0:smoothstep(-0.5,1.0,abs(ts.y-waterMid(ts.x))-uW);
  float depth=max(SEA-P.y,0.0);
  float sh=shadow(P+N*0.05);
  vec3 sunL=envCol(P,uSun,3.0); float open=uUnder>0.5?0.0:clamp(dot(sunL,vec3(0.33))*0.6,0.0,1.0)*(1.0-inside);
  vec3 sun=mix(mix(vec3(0.10,0.55,0.52)*0.8,vec3(0.06,0.34,0.34)*0.6,uUnder),SUNC*1.75,open);
  float ca=caustic(P.xz-uSun.xz/uSun.y*P.y);
  sun*=mix(1.0,0.45+1.7*ca,max(inside,0.35*(1.0-open)));
  float nl=max(dot(N,uSun),0.0);
  vec3 up=mix(vec3(0.42,0.52,0.56)*0.72,vec3(0.02,0.17,0.21),max(inside,uUnder));
  vec3 side=wallTint(P.y+9.0)*mix(vec3(0.95,0.72,0.62),vec3(0.6),uUnder);
  vec3 dn=mix(vec3(0.10,0.13,0.10),vec3(0.01,0.05,0.06),uUnder);
  float u=N.y*0.5+0.5;
  vec3 amb=mix(mix(dn,side,smoothstep(0.0,0.55,u)),up,smoothstep(0.45,1.0,u)*0.75);
  vec3 c=alb*(sun*nl*sh+amb*ao);
  vec3 Hh=normalize(V+uSun); float nv=max(dot(N,V),0.0);
  float r=mix(rough,0.16,wet*0.8),a2=r*r*r*r; float nh=max(dot(N,Hh),0.0); float dd=nh*nh*(a2-1.0)+1.0;
  float f=0.03+0.97*pow(1.0-max(dot(V,Hh),0.0),5.0);
  c+=sun*nl*sh*min(a2/(PI*dd*dd)*f*0.25/max(nv,0.15),6.0);
  float fr=0.03+0.6*pow(1.0-nv,5.0);
  c+=envCol(P,reflect(-V,N),r*7.0)*fr*mix(0.12,1.0,wet)*ao;
  return c;
}
// fog of wet air inside the canyon
vec3 airFog(vec3 c,vec3 P){
  if(uUnder>0.5) return c;
  float d=length(P-uCam); vec3 dir=(P-uCam)/max(d,0.001);
  float g=pow(max(dot(dir,normalize(vec3(uSun.x,0.12,uSun.z))),0.0),8.0);
  float f=1.0-exp(-pow(max(d-25.0,0.0)*0.0036,1.4));
  vec3 fc=mix(vec3(0.10,0.36,0.42),vec3(0.95,0.92,0.92),g*0.9+0.05);
  return mix(c,fc,f);
}
float lin(float z,float n,float f){ return n*f/(f-z*(f-n)); }
`;
export const FSQ_VS = `varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.0,1.0); }`;
