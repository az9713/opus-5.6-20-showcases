// Shared shader code: light of the dusk room, street lamps from a baked map, one soft shadow, the speed colours.
export const COMMON = `
precision highp float; precision highp int; precision highp sampler2D;
uniform vec3 uCam; uniform vec4 uBox; uniform vec2 uRes; uniform sampler2D uMap,uSh; uniform mat4 uShM; uniform float uEnv,uRev,uTime,uMir,uGrey,uHi; uniform vec2 uRC;
const vec3 KEY=normalize(vec3(-0.62,0.52,-0.42)); const vec3 LAMP=vec3(1.0,0.56,0.24); const float WY=-4.0;
float h21(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
float vn(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.0-2.0*f); return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y); }
float fbm(vec2 p){ float a=0.0,w=0.5; for(int i=0;i<4;i++){ a+=w*vn(p); p=p*2.03+17.1; w*=0.5; } return a; }
vec4 lmap(vec2 p){ return textureLod(uMap,(p-uBox.xy)/uBox.zw,0.0); }
float rise(float r){ return smoothstep(0.0,1.0,clamp((uRev-r)/260.0,0.0,1.0)); }
vec3 speedCol(float v){ float k=v*3.6; vec3 a=vec3(1.0,0.055,0.03),b=vec3(1.0,0.42,0.045),c=vec3(0.50,0.76,1.0); return k<11.0?mix(a,b,smoothstep(1.5,11.0,k)):mix(b,c,smoothstep(11.0,23.0,k)); }
vec3 skyc(vec3 d){ float h=clamp(d.y,0.0,1.0); vec3 c=mix(vec3(0.17,0.105,0.15),vec3(0.028,0.045,0.095),pow(h,0.45)); float s=max(dot(d,normalize(vec3(-0.8,0.12,-0.5))),0.0); return (c*0.8+vec3(0.75,0.28,0.13)*pow(s,6.0)*0.4)*uEnv; }
`;
export const FRAG = COMMON + `
float shadow(vec3 P,vec3 N){ vec4 q=uShM*vec4(P+N*0.6,1.0); vec3 c=q.xyz*0.5+0.5; vec2 e=abs(c.xy-0.5); if(max(e.x,e.y)>0.495||c.z>1.0) return 1.0; float a=h21(gl_FragCoord.xy)*6.2832,s=0.0; vec2 px=1.0/vec2(textureSize(uSh,0)); mat2 R=mat2(cos(a),sin(a),-sin(a),cos(a));
  for(int i=0;i<12;i++){ float r=sqrt((float(i)+0.5)/12.0)*2.6,t=float(i)*2.39996; vec2 o=R*vec2(cos(t),sin(t))*r*px; s+=step(c.z-0.0012,textureLod(uSh,c.xy+o,0.0).r); } return mix(s/12.0,1.0,smoothstep(0.42,0.495,max(e.x,e.y))); }
vec3 lit(vec3 alb,vec3 N,vec3 P,vec2 lp,float ao){ vec4 m=lmap(lp); float up=N.y*0.5+0.5; vec3 amb=mix(vec3(0.020,0.016,0.024),vec3(0.036,0.053,0.108),up)*ao; float sh=shadow(P,N); vec3 key=vec3(0.205,0.098,0.082)*max(dot(N,KEY),0.0)*sh; float hh=max(P.y,0.0); vec3 lamp=LAMP*m.r*1.15*exp(-hh/8.0)*(N.y>0.5?1.0:0.8); return alb*((amb*1.35+key*mix(1.9,1.0,uEnv))*uEnv+lamp*smoothstep(0.30,0.80,uEnv)); }
#define MCLIP if(uMir>0.5&&wP.y<WY+0.02) discard;
`;
export const MIRV = `vec4 clipPos(vec3 P){ if(uMir>0.5) P.y=2.0*WY-P.y; return projectionMatrix*viewMatrix*vec4(P,1.0); }`;
export const FSQ_VS = `varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.0,1.0); }`;
